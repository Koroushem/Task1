#!/usr/bin/env python3

import argparse
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Evaluate a trained classifier, or validate evaluation inputs with --dry-run."
    )
    parser.add_argument(
        "--training-root",
        default=str(ROOT / "training"),
        help="Path to the exported training root.",
    )
    parser.add_argument(
        "--model-dir",
        default=str(ROOT / "model-artifacts"),
        help="Directory where model artifacts are expected.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate inputs without running model evaluation.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    training_root = Path(args.training_root)
    model_dir = Path(args.model_dir)
    validation_split = training_root / "splits" / "validation.jsonl"
    if not validation_split.exists():
        print(f"Missing validation split: {validation_split}", file=sys.stderr)
        return 1

    if args.dry_run:
        report = {
            "status": "ready" if model_dir.exists() else "blocked",
            "validation_split": str(validation_split),
            "model_dir": str(model_dir),
            "blockers": [] if model_dir.exists() else ["model_artifacts_missing"],
        }
        model_dir.mkdir(parents=True, exist_ok=True)
        (model_dir / "evaluation-readiness.json").write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        return 0

    raise NotImplementedError(
        "Real evaluation requires a trained model artifact, which is not produced in this workspace."
    )


if __name__ == "__main__":
    raise SystemExit(main())
