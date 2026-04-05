#!/usr/bin/env python3

import argparse
import hashlib
import json
import re
import sys
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ARCHIVES = ["COV260", "COV276", "COV281", "COV282", "COV284", "COV285", "COV286", "COV290", "COV293", "COV294"]
ARCHIVE_URL_TEMPLATE = "https://www.cbttape.org/ftp/cov/{archive}.zip"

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
        description="Download CBT Overflow archives, extract XMI members, and harvest likely PL/I candidates."
    )
    parser.add_argument(
        "--archives-dir",
        default=str(ROOT / "data/raw/archives/cbttape-overflow"),
        help="Directory where overflow ZIP archives will be stored.",
    )
    parser.add_argument(
        "--extract-dir",
        default=str(ROOT / "data/raw/extracted/cbttape-overflow"),
        help="Directory where intermediate XMI files will be written.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(ROOT / "data/extracted/candidates/cbttape-overflow"),
        help="Directory where harvested candidate files will be written.",
    )
    parser.add_argument(
        "--manifest",
        default=str(ROOT / "data/manifests/candidates-cbttape-overflow.jsonl"),
        help="Path to the harvested candidate manifest JSONL file.",
    )
    parser.add_argument(
        "--archives",
        nargs="+",
        default=DEFAULT_ARCHIVES,
        help="Archive stems to download and inspect, for example COV276 COV290.",
    )
    return parser.parse_args()


def ensure_xmi_reader() -> object:
    try:
        from xmi import XMIT
    except ImportError as exc:  # pragma: no cover - import failure path
        raise RuntimeError(
            "xmi-reader is required. Install it with `python3 -m pip install --target /tmp/xmi-reader xmi-reader` "
            "and run with `PYTHONPATH=/tmp/xmi-stub:/tmp/xmi-reader`."
        ) from exc
    return XMIT


def iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def download_archive(archive: str, destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        return destination
    url = ARCHIVE_URL_TEMPLATE.format(archive=archive)
    req = urllib.request.Request(url, headers={"User-Agent": "codex-playground"})
    with urllib.request.urlopen(req, timeout=120) as response:
        destination.write_bytes(response.read())
    return destination


def unzip_xmi(zip_path: Path, extract_dir: Path) -> Path:
    extract_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as archive:
        members = archive.namelist()
        if len(members) != 1:
            raise ValueError(f"Expected a single XMI payload in {zip_path}, found {members}")
        inner_name = members[0]
        target = extract_dir / inner_name
        if not target.exists():
            target.write_bytes(archive.read(inner_name))
        return target


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def line_count(text: str) -> int:
    if not text:
        return 0
    return text.count("\n") + (0 if text.endswith("\n") else 1)


def looks_like_pli_source(text: str) -> bool:
    if any(pattern.search(text) for pattern in DISQUALIFY_PATTERNS):
        return False
    return any(pattern.search(text) for pattern in STATEMENT_PATTERNS)


def decode_text(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", "ignore")
    return str(value)


def candidate_row(archive: str, dsn: str, member: str, text: str, output_path: Path) -> dict:
    return {
        "source_host": "cbttape.org",
        "repo_url": ARCHIVE_URL_TEMPLATE.format(archive=archive),
        "repo_slug": f"cbttape-overflow/{archive}",
        "revision": archive,
        "original_path": f"{dsn}/{member}.txt",
        "candidate_path": str(output_path),
        "extension": ".txt",
        "discovery_query_id": "cbttape_overflow.pli.01",
        "extraction_reason": "cbttape_overflow_xmi_content_filter",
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


def harvest_archive(XMIT: object, archive: str, archives_dir: Path, extract_dir: Path, output_dir: Path) -> list[dict]:
    zip_path = download_archive(archive, archives_dir / f"{archive}.zip")
    xmi_path = unzip_xmi(zip_path, extract_dir / archive)
    obj = XMIT(filename=str(xmi_path))
    obj.open()

    rows: list[dict] = []
    for dsn, meta in obj.xmit.get("file", {}).items():
        for member, member_meta in meta.get("members", {}).items():
            text = decode_text(member_meta.get("text")).strip()
            if not text:
                continue
            if not looks_like_pli_source(text):
                continue
            destination = output_dir / archive / dsn.replace("/", "_") / f"{member}.txt"
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(text + "\n", encoding="utf-8")
            rows.append(candidate_row(archive, dsn, member, text, destination))
    return rows


def main() -> int:
    args = parse_args()
    XMIT = ensure_xmi_reader()
    archives_dir = Path(args.archives_dir)
    extract_dir = Path(args.extract_dir)
    output_dir = Path(args.output_dir)
    manifest_path = Path(args.manifest)

    rows: list[dict] = []
    for archive in args.archives:
        rows.extend(harvest_archive(XMIT, archive, archives_dir, extract_dir, output_dir))

    write_jsonl(manifest_path, rows)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
