#!/usr/bin/env python3

import argparse
import json
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Merge JSONL manifests into a single file."
    )
    parser.add_argument(
        "--input",
        action="append",
        required=True,
        help="Input JSONL manifest path. Repeat for multiple inputs.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Output JSONL manifest path.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output_path = Path(args.output)
    rows: list[str] = []

    for raw_input in args.input:
        input_path = Path(raw_input)
        if not input_path.exists():
            print(f"Input file not found: {input_path}", file=sys.stderr)
            return 1
        with input_path.open("r", encoding="utf-8") as handle:
            for line_number, raw_line in enumerate(handle, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid JSON in {input_path} line {line_number}: {exc}") from exc
                rows.append(line)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(row + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
