#!/usr/bin/env python3

import argparse
import hashlib
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
TREE_URL = "https://api.github.com/repos/mainframed/CBTTAPE/git/trees/main?recursive=1"
REPO_API_URL = "https://api.github.com/repos/mainframed/CBTTAPE"
BRANCH_API_URL = "https://api.github.com/repos/mainframed/CBTTAPE/branches/main"

STATEMENT_PATTERNS = [
    re.compile(
        r"(?im)^\s*(?:[A-Za-z_@$#][A-Za-z0-9_@$#-]*\s*:\s*)?PROC(?:EDURE)?(?:\s*\([^;\n]*\))?(?:\s+OPTIONS\s*\([^;\n]*\))?\s*;"
    ),
    re.compile(r"(?is)(?:^|;\s*)\s*(?:DCL|DECLARE)\b[\s\S]{0,200}?;"),
    re.compile(r"(?im)^\s*%INCLUDE\b.*"),
    re.compile(r"(?im)\bON\s+ENDFILE\b[^;\n]*;"),
    re.compile(r"(?im)\bPUT\s+SKIP\s+LIST\b[^;\n]*;"),
    re.compile(r"(?im)\bGET\s+LIST\b[^;\n]*;"),
    re.compile(r"(?im)\bEXEC\s+(?:SQL|CICS)\b"),
]

DISQUALIFY_PATTERNS = [
    re.compile(r"(?im)^\s*\)ATTR\b"),
    re.compile(r"(?im)^\s*\)BODY\b"),
    re.compile(r"(?im)^\s*MACRO\b"),
    re.compile(r"(?im)^\s*PANEXEC\s+CNTL\s+PROCEDURE\b"),
    re.compile(r"(?im)^\s*%NOTE\b"),
    re.compile(r"(?i)\bHigh Level Assembler Option Summary\b"),
    re.compile(r"(?i)\bz/OS XL C\+\+\b"),
    re.compile(r"(?i)\bCompiler options\b"),
    re.compile(r"(?i)\bExternal Symbol Dictionary\b"),
    re.compile(r"(?i)\bSource Statement\b"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Harvest likely PL/I candidate members from the extracted CBTTAPE GitHub mirror."
    )
    parser.add_argument(
        "--output-dir",
        default=str(ROOT / "data/extracted/candidates/cbttape"),
        help="Directory where harvested candidate files will be written.",
    )
    parser.add_argument(
        "--manifest",
        default=str(ROOT / "data/manifests/candidates-cbttape.jsonl"),
        help="Path to the harvested candidate manifest JSONL file.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Optional limit for the number of harvested candidate files.",
    )
    return parser.parse_args()


def github_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "codex-playground"})
    with urllib.request.urlopen(req, timeout=120) as response:
        return json.load(response)


def raw_text(path: str) -> str:
    url = "https://raw.githubusercontent.com/mainframed/CBTTAPE/main/" + urllib.parse.quote(path, safe="/")
    req = urllib.request.Request(url, headers={"User-Agent": "codex-playground"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return response.read().decode("utf-8", "ignore")


def is_candidate_path(path: str) -> bool:
    lower_path = path.lower()
    if not lower_path.endswith(".txt"):
        return False
    if "readme" in lower_path:
        return False
    name = Path(lower_path).stem
    return "pli" in name or "pl1" in name


def looks_like_pli_source(text: str) -> bool:
    if any(pattern.search(text) for pattern in DISQUALIFY_PATTERNS):
        return False
    return any(pattern.search(text) for pattern in STATEMENT_PATTERNS)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def line_count(text: str) -> int:
    if not text:
        return 0
    return text.count("\n") + (0 if text.endswith("\n") else 1)


def iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def candidate_row(path: str, text: str, revision: str, output_path: Path) -> dict:
    top_level = path.split("/", 1)[0]
    return {
        "source_host": "github.com",
        "repo_url": f"https://github.com/mainframed/CBTTAPE/tree/main/{top_level}",
        "repo_slug": f"mainframed/CBTTAPE/{top_level}",
        "revision": revision,
        "original_path": path,
        "candidate_path": str(output_path),
        "extension": Path(path).suffix.lower(),
        "discovery_query_id": "cbttape.pli.01",
        "extraction_reason": "cbttape_path_keyword_match",
        "content_sha256": sha256_text(text),
        "size_bytes": len(text.encode("utf-8")),
        "line_count": line_count(text),
        "collected_at": iso_now(),
    }


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def main() -> int:
    args = parse_args()
    output_dir = Path(args.output_dir)
    manifest_path = Path(args.manifest)

    github_json(REPO_API_URL)
    branch_meta = github_json(BRANCH_API_URL)
    revision = branch_meta.get("commit", {}).get("sha", "main")

    tree = github_json(TREE_URL)
    paths = [
        node["path"]
        for node in tree.get("tree", [])
        if node.get("type") == "blob" and is_candidate_path(node["path"])
    ]
    if args.limit > 0:
        paths = paths[: args.limit]

    rows: list[dict] = []
    for path in paths:
        text = raw_text(path)
        if not text.strip():
            continue
        if not looks_like_pli_source(text):
            continue
        destination = output_dir / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text, encoding="utf-8")
        rows.append(candidate_row(path, text, revision, destination))

    write_jsonl(manifest_path, rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
