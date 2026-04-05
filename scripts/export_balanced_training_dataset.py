#!/usr/bin/env python3

import argparse
import json
import shutil
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export a source-balanced PL/I training subset by capping files per repository."
    )
    parser.add_argument(
        "--input",
        default=str(ROOT / "data/manifests/deduplicated.jsonl"),
        help="Path to the deduplicated manifest JSONL file.",
    )
    parser.add_argument(
        "--output-root",
        default=str(ROOT / "training-balanced"),
        help="Root directory for the balanced export.",
    )
    parser.add_argument(
        "--max-per-repo",
        type=int,
        default=200,
        help="Maximum number of files to export per repository.",
    )
    return parser.parse_args()


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def safe_repo_segment(repo_slug: str) -> str:
    return repo_slug.replace("/", "__")


def safe_relative_segment(relative_path: str) -> str:
    return "__".join(Path(relative_path).parts)


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def main() -> int:
    args = parse_args()
    rows = load_jsonl(Path(args.input))
    by_repo = defaultdict(list)
    for row in rows:
        by_repo[row["repo_slug"]].append(row)

    output_root = Path(args.output_root)
    corpus_root = output_root / "corpus" / "train" / "PL_I"
    exported_rows = []
    repo_counts = {}

    for repo_slug in sorted(by_repo):
        selected = by_repo[repo_slug][: args.max_per_repo]
        repo_counts[repo_slug] = len(selected)
        for row in selected:
            destination = (
                corpus_root
                / safe_repo_segment(repo_slug)
                / safe_relative_segment(row["original_path"])
            )
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(Path(row["deduplicated_path"]), destination)
            exported = row.copy()
            exported["exported_path"] = str(destination)
            exported_rows.append(exported)

    write_jsonl(output_root / "train.jsonl", exported_rows)
    summary = {
        "total_exported_files": len(exported_rows),
        "max_per_repo": args.max_per_repo,
        "repo_counts": repo_counts,
        "note": "Balanced single-label PL/I export. Merge with a baseline multi-language corpus before classifier training.",
    }
    (output_root / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
