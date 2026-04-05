#!/usr/bin/env python3

import argparse
import json
import random
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create deterministic review samples from accepted and rejected manifests."
    )
    parser.add_argument(
        "--accepted-input",
        default="data/manifests/accepted.jsonl",
        help="Path to the accepted manifest JSONL file.",
    )
    parser.add_argument(
        "--rejected-input",
        default="data/manifests/rejected.jsonl",
        help="Path to the rejected manifest JSONL file.",
    )
    parser.add_argument(
        "--accepted-output",
        default="data/samples/accepted-sample.jsonl",
        help="Path to the accepted review sample JSONL file.",
    )
    parser.add_argument(
        "--rejected-output",
        default="data/samples/rejected-sample.jsonl",
        help="Path to the rejected review sample JSONL file.",
    )
    parser.add_argument(
        "--summary-output",
        default="data/manifests/quality-summary.json",
        help="Path to the quality summary JSON file.",
    )
    parser.add_argument(
        "--sample-size",
        type=int,
        default=10,
        help="Maximum number of rows to sample from each manifest.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Deterministic random seed for sampling.",
    )
    return parser.parse_args()


def load_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    if not path.exists():
        return rows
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


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def main() -> int:
    args = parse_args()
    accepted_rows = load_jsonl(Path(args.accepted_input))
    rejected_rows = load_jsonl(Path(args.rejected_input))

    rng = random.Random(args.seed)
    accepted_sample = (
        rng.sample(accepted_rows, min(args.sample_size, len(accepted_rows)))
        if accepted_rows
        else []
    )
    rejected_sample = (
        rng.sample(rejected_rows, min(args.sample_size, len(rejected_rows)))
        if rejected_rows
        else []
    )

    write_jsonl(Path(args.accepted_output), accepted_sample)
    write_jsonl(Path(args.rejected_output), rejected_sample)

    total = len(accepted_rows) + len(rejected_rows)
    summary = {
        "accepted_count": len(accepted_rows),
        "rejected_count": len(rejected_rows),
        "accepted_sample_count": len(accepted_sample),
        "rejected_sample_count": len(rejected_sample),
        "sample_size_requested": args.sample_size,
        "sampling_seed": args.seed,
        "acceptance_ratio": (len(accepted_rows) / total) if total else 0,
    }

    summary_path = Path(args.summary_output)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
