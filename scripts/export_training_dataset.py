#!/usr/bin/env python3

import argparse
import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export the deduplicated PL/I corpus into stable training splits."
    )
    parser.add_argument(
        "--input",
        default=str(ROOT / "data/manifests/deduplicated.jsonl"),
        help="Path to the deduplicated manifest JSONL file.",
    )
    parser.add_argument(
        "--output-root",
        default=str(ROOT / "training"),
        help="Root directory for exported training assets.",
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


def assign_repo_splits(repo_slugs: list[str]) -> dict[str, str]:
    ordered = sorted(repo_slugs)
    if len(ordered) <= 1:
        return {slug: "train" for slug in ordered}
    if len(ordered) == 2:
        return {ordered[0]: "train", ordered[1]: "validation"}

    split_map: dict[str, str] = {}
    train_count = max(1, int(len(ordered) * 0.8))
    for index, slug in enumerate(ordered):
        split_map[slug] = "train" if index < train_count else "validation"
    return split_map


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
    output_root = Path(args.output_root)
    corpus_root = output_root / "corpus"
    splits_root = output_root / "splits"

    repo_splits = assign_repo_splits(sorted({row["repo_slug"] for row in rows}))
    split_rows: dict[str, list[dict]] = {"train": [], "validation": []}

    for row in rows:
        split = repo_splits[row["repo_slug"]]
        destination = (
            corpus_root
            / split
            / row["language_label"]
            / safe_repo_segment(row["repo_slug"])
            / safe_relative_segment(row["original_path"])
        )
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(Path(row["deduplicated_path"]), destination)

        exported = row.copy()
        exported["split"] = split
        exported["exported_path"] = str(destination)
        split_rows[split].append(exported)

    write_jsonl(splits_root / "train.jsonl", split_rows["train"])
    write_jsonl(splits_root / "validation.jsonl", split_rows["validation"])

    metadata = {
        "language_labels": ["PL/I"],
        "split_counts": {name: len(rows) for name, rows in split_rows.items()},
        "repo_split_map": repo_splits,
        "note": "Merge this PL/I export with the baseline multi-language corpus before training a classifier.",
        "training_blockers": [
            "single_label_export_only",
            "baseline_multilanguage_corpus_required_for_classifier_training",
        ],
        "expected_artifacts": {
            "training_manifest": str(output_root / "manifest.json"),
            "metadata": str(output_root / "metadata.json"),
            "train_split": str(splits_root / "train.jsonl"),
            "validation_split": str(splits_root / "validation.jsonl"),
        },
    }
    output_root.mkdir(parents=True, exist_ok=True)
    (output_root / "metadata.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    manifest = {
        "dataset_name": "pl1-corpus-export",
        "version": 1,
        "labels": ["PL/I"],
        "splits": {
            "train": str(splits_root / "train.jsonl"),
            "validation": str(splits_root / "validation.jsonl"),
        },
        "corpus_root": str(corpus_root),
        "requires_baseline_merge": True,
        "model_contract": {
            "output_artifacts": [
                "saved_model_dir",
                "labels.json",
                "metrics.json",
            ],
            "inference_input": "utf-8 source text",
            "inference_output": "sorted label probabilities",
        },
    }
    (output_root / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
