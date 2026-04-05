#!/usr/bin/env python3

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run sample prediction, or validate inference wiring with --dry-run."
    )
    parser.add_argument(
        "--sample",
        required=True,
        help="Path to a source file to use for inference.",
    )
    parser.add_argument(
        "--model-dir",
        default=str(ROOT / "model-artifacts"),
        help="Directory where model artifacts are expected.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate the sample and artifact paths without running inference.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    sample_path = Path(args.sample)
    model_dir = Path(args.model_dir)

    if not sample_path.exists():
        print(f"Sample file not found: {sample_path}", file=sys.stderr)
        return 1

    if args.dry_run:
        report = {
            "status": "ready" if model_dir.exists() else "blocked",
            "sample_path": str(sample_path),
            "model_dir": str(model_dir),
            "sample_size_bytes": sample_path.stat().st_size,
            "blockers": [] if model_dir.exists() else ["model_artifacts_missing"],
        }
        model_dir.mkdir(parents=True, exist_ok=True)
        (model_dir / "prediction-readiness.json").write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        return 0

    raise NotImplementedError(
        "Real prediction requires a trained model artifact, which is not produced in this workspace."
    )


if __name__ == "__main__":
    raise SystemExit(main())
