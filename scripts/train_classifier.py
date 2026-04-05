#!/usr/bin/env python3

import argparse
import importlib.util
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train the classifier in a TensorFlow/Keras environment, or validate readiness with --dry-run."
    )
    parser.add_argument(
        "--training-root",
        default=str(ROOT / "training"),
        help="Path to the exported training root.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(ROOT / "model-artifacts"),
        help="Directory where model artifacts would be written.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate dataset and environment wiring without running training.",
    )
    return parser.parse_args()


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_training_export(training_root: Path) -> dict:
    manifest = load_json(training_root / "manifest.json")
    metadata = load_json(training_root / "metadata.json")
    train_split = Path(manifest["splits"]["train"])
    validation_split = Path(manifest["splits"]["validation"])
    if not train_split.exists():
        raise FileNotFoundError(f"Missing train split: {train_split}")
    if not validation_split.exists():
        raise FileNotFoundError(f"Missing validation split: {validation_split}")
    return {
        "manifest": manifest,
        "metadata": metadata,
        "train_count": sum(1 for _ in train_split.open("r", encoding="utf-8")),
        "validation_count": sum(1 for _ in validation_split.open("r", encoding="utf-8")),
    }


def write_readiness_report(output_dir: Path, report: dict) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "training-readiness.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    args = parse_args()
    training_root = Path(args.training_root)
    output_dir = Path(args.output_dir)
    info = validate_training_export(training_root)

    labels = info["manifest"]["labels"]
    tensorflow_available = bool(importlib.util.find_spec("tensorflow"))
    keras_available = bool(importlib.util.find_spec("keras"))
    blockers: list[str] = []
    if len(labels) < 2:
        blockers.append("need_multilanguage_baseline_corpus")
    if not tensorflow_available:
        blockers.append("tensorflow_not_installed")
    if not keras_available:
        blockers.append("keras_not_installed")

    if args.dry_run:
        write_readiness_report(
            output_dir,
            {
                "status": "ready" if not blockers else "blocked",
                "labels": labels,
                "train_count": info["train_count"],
                "validation_count": info["validation_count"],
                "blockers": blockers,
                "output_dir": str(output_dir),
            },
        )
        return 0

    if blockers:
        print(
            "Cannot run real training in this environment. "
            f"Blockers: {', '.join(blockers)}",
            file=sys.stderr,
        )
        return 1

    import tensorflow as tf  # pragma: no cover

    raise NotImplementedError(
        "Real training should be executed in a TensorFlow environment after merging the PL/I export with the baseline corpus."
    )


if __name__ == "__main__":
    raise SystemExit(main())
