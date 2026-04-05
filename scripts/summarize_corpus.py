#!/usr/bin/env python3

import argparse
import json
import sys
from collections import Counter
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Summarize a deduplicated PL/I corpus manifest."
    )
    parser.add_argument(
        "--input",
        default="data/manifests/deduplicated.jsonl",
        help="Path to the deduplicated manifest JSONL file.",
    )
    parser.add_argument(
        "--output",
        default="data/manifests/corpus-summary.json",
        help="Path to the corpus summary JSON file.",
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


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        print(f"Input file not found: {input_path}", file=sys.stderr)
        return 1

    rows = load_jsonl(input_path)
    file_roles = Counter(row.get("file_role", "unknown") for row in rows)
    extensions = Counter(row.get("extension", "") for row in rows)
    repo_slugs = sorted({row.get("repo_slug", "") for row in rows if row.get("repo_slug")})

    summary = {
        "language_label": "PL/I",
        "unique_file_count": len(rows),
        "total_symbol_count": sum(int(row.get("symbol_count", 0)) for row in rows),
        "total_line_count": sum(int(row.get("line_count", 0)) for row in rows),
        "unique_repository_count": len(repo_slugs),
        "repositories": repo_slugs,
        "file_role_counts": dict(sorted(file_roles.items())),
        "extension_counts": dict(sorted(extensions.items())),
        "duplicate_file_count_removed": sum(int(row.get("duplicate_count", 0)) for row in rows),
        "score_stats": {
            "min": min((int(row.get("score", 0)) for row in rows), default=0),
            "max": max((int(row.get("score", 0)) for row in rows), default=0),
            "avg": (
                sum(int(row.get("score", 0)) for row in rows) / len(rows)
                if rows
                else 0
            ),
        },
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
