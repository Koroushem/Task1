#!/usr/bin/env python3

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


SUPPORTED_SUFFIXES = (
    ".inc",
    ".pli",
    ".pl1",
    ".inc.pli",
    ".incl.pli",
    ".inc.pl1",
    ".incl.pl1",
    ".pli.inc",
    ".pli.incl",
    ".pl1.inc",
    ".pl1.incl",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract PL/I candidate files from cloned repositories."
    )
    parser.add_argument(
        "--input",
        default="data/manifests/repositories.jsonl",
        help="Path to the repository manifest JSONL file.",
    )
    parser.add_argument(
        "--output-dir",
        default="data/extracted/candidates",
        help="Directory where candidate files will be copied.",
    )
    parser.add_argument(
        "--manifest",
        default="data/manifests/candidates.jsonl",
        help="Path to the candidate file manifest JSONL file.",
    )
    return parser.parse_args()


def iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            line = raw_line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
    return rows


def is_candidate_file(path: Path) -> bool:
    lower_name = path.name.lower()
    return any(lower_name.endswith(suffix) for suffix in SUPPORTED_SUFFIXES)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_repo_segment(repo_slug: str) -> str:
    return repo_slug.replace("/", "__")


def safe_relative_segment(relative_path: Path) -> str:
    return "__".join(relative_path.parts)


def copy_candidate_file(source_path: Path, target_path: Path) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_path, target_path)


def line_count(data: bytes) -> int:
    if not data:
        return 0
    return data.count(b"\n") + (0 if data.endswith(b"\n") else 1)


def build_record(repo_row: dict, source_path: Path, candidate_path: Path, data: bytes) -> dict:
    clone_path = Path(repo_row["clone_path"])
    relative_path = source_path.relative_to(clone_path)
    return {
        "source_host": repo_row["source_host"],
        "repo_url": repo_row["repo_url"],
        "repo_slug": repo_row["repo_slug"],
        "revision": repo_row.get("revision", ""),
        "original_path": str(relative_path),
        "candidate_path": str(candidate_path),
        "extension": source_path.suffix.lower(),
        "discovery_query_id": repo_row.get("discovery_query_id", ""),
        "extraction_reason": "filename_suffix_match",
        "content_sha256": sha256_bytes(data),
        "size_bytes": len(data),
        "line_count": line_count(data),
        "collected_at": iso_now(),
    }


def iter_repo_files(repo_row: dict) -> list[Path]:
    if repo_row.get("status") not in {"cloned", "skipped"}:
        return []
    clone_path = Path(repo_row["clone_path"])
    if not clone_path.exists():
        return []
    return [path for path in clone_path.rglob("*") if path.is_file() and is_candidate_file(path)]


def write_manifest(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    manifest_path = Path(args.manifest)

    if not input_path.exists():
        print(f"Input file not found: {input_path}", file=sys.stderr)
        return 1

    repo_rows = load_jsonl(input_path)
    output_dir.mkdir(parents=True, exist_ok=True)

    manifest_rows: list[dict] = []
    for repo_row in repo_rows:
        for source_path in iter_repo_files(repo_row):
            data = source_path.read_bytes()
            clone_path = Path(repo_row["clone_path"])
            relative_path = source_path.relative_to(clone_path)
            candidate_path = (
                output_dir / safe_repo_segment(repo_row["repo_slug"]) / safe_relative_segment(relative_path)
            )
            copy_candidate_file(source_path, candidate_path)
            manifest_rows.append(build_record(repo_row, source_path, candidate_path, data))

    write_manifest(manifest_path, manifest_rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
