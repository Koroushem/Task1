#!/usr/bin/env python3

import argparse
import json
import shutil
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Deduplicate accepted files by content hash and write a deduplicated manifest."
    )
    parser.add_argument(
        "--input",
        default="data/manifests/accepted.jsonl",
        help="Path to the accepted manifest JSONL file.",
    )
    parser.add_argument(
        "--output-dir",
        default="data/extracted/deduplicated",
        help="Directory where deduplicated files will be copied.",
    )
    parser.add_argument(
        "--manifest",
        default="data/manifests/deduplicated.jsonl",
        help="Path to the deduplicated manifest JSONL file.",
    )
    return parser.parse_args()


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


def safe_repo_segment(repo_slug: str) -> str:
    return repo_slug.replace("/", "__")


def safe_relative_segment(relative_path: str) -> str:
    return "__".join(Path(relative_path).parts)


def copy_file(source_path: Path, target_path: Path) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_path, target_path)


def write_manifest(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def duplicate_source_row(row: dict) -> dict:
    return {
        "repo_slug": row["repo_slug"],
        "repo_url": row["repo_url"],
        "revision": row.get("revision", ""),
        "original_path": row["original_path"],
        "accepted_path": row["accepted_path"],
    }


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    output_dir = Path(args.output_dir)
    manifest_path = Path(args.manifest)

    if not input_path.exists():
        print(f"Input file not found: {input_path}", file=sys.stderr)
        return 1

    output_dir.mkdir(parents=True, exist_ok=True)
    rows = load_jsonl(input_path)

    grouped: dict[str, list[dict]] = {}
    for row in rows:
        grouped.setdefault(row["content_sha256"], []).append(row)

    deduplicated_rows: list[dict] = []
    for content_hash, group in grouped.items():
        canonical = group[0].copy()
        destination_path = (
            output_dir
            / safe_repo_segment(canonical["repo_slug"])
            / safe_relative_segment(canonical["original_path"])
        )
        copy_file(Path(canonical["accepted_path"]), destination_path)
        canonical["deduplicated_path"] = str(destination_path)
        canonical["duplicate_count"] = len(group) - 1
        canonical["duplicate_sources"] = [duplicate_source_row(row) for row in group[1:]]
        deduplicated_rows.append(canonical)

    write_manifest(manifest_path, deduplicated_rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
