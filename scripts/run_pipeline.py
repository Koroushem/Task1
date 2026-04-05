#!/usr/bin/env python3

import argparse
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the full PL/I data pipeline end to end."
    )
    parser.add_argument(
        "--repo-list",
        default=str(ROOT / "data/raw/repo-lists/pli-repositories.discovered.jsonl"),
        help="Path to the normalized repository list JSONL file.",
    )
    parser.add_argument(
        "--repos-dir",
        default=str(ROOT / "data/repos"),
        help="Directory for cloned repositories.",
    )
    parser.add_argument(
        "--candidates-dir",
        default=str(ROOT / "data/extracted/candidates"),
        help="Directory for extracted candidate files.",
    )
    parser.add_argument(
        "--accepted-dir",
        default=str(ROOT / "data/extracted/accepted"),
        help="Directory for accepted files.",
    )
    parser.add_argument(
        "--rejected-dir",
        default=str(ROOT / "data/extracted/rejected"),
        help="Directory for rejected files.",
    )
    parser.add_argument(
        "--deduplicated-dir",
        default=str(ROOT / "data/extracted/deduplicated"),
        help="Directory for deduplicated files.",
    )
    parser.add_argument(
        "--manifests-dir",
        default=str(ROOT / "data/manifests"),
        help="Directory for manifests.",
    )
    parser.add_argument(
        "--samples-dir",
        default=str(ROOT / "data/samples"),
        help="Directory for review samples.",
    )
    parser.add_argument(
        "--extra-candidate-manifest",
        action="append",
        default=[],
        help="Optional extra candidate manifest JSONL path to merge with repo-extracted candidates.",
    )
    return parser.parse_args()


def run_step(args: list[str]) -> None:
    result = subprocess.run(args, cwd=ROOT, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(f"Command failed with exit code {result.returncode}: {' '.join(args)}")


def main() -> int:
    args = parse_args()
    manifests_dir = Path(args.manifests_dir)
    manifests_dir.mkdir(parents=True, exist_ok=True)
    Path(args.candidates_dir).mkdir(parents=True, exist_ok=True)
    Path(args.accepted_dir).mkdir(parents=True, exist_ok=True)
    Path(args.rejected_dir).mkdir(parents=True, exist_ok=True)
    Path(args.deduplicated_dir).mkdir(parents=True, exist_ok=True)
    Path(args.samples_dir).mkdir(parents=True, exist_ok=True)

    repositories_manifest = manifests_dir / "repositories.jsonl"
    candidates_manifest = manifests_dir / "candidates.jsonl"
    accepted_manifest = manifests_dir / "accepted.jsonl"
    rejected_manifest = manifests_dir / "rejected.jsonl"
    deduplicated_manifest = manifests_dir / "deduplicated.jsonl"
    corpus_summary = manifests_dir / "corpus-summary.json"
    quality_summary = manifests_dir / "quality-summary.json"
    accepted_sample = Path(args.samples_dir) / "accepted-sample.jsonl"
    rejected_sample = Path(args.samples_dir) / "rejected-sample.jsonl"

    run_step(
        [
            sys.executable,
            str(ROOT / "scripts/ingest_repositories.py"),
            "--input",
            args.repo_list,
            "--repos-dir",
            args.repos_dir,
            "--manifest",
            str(repositories_manifest),
        ]
    )
    run_step(
        [
            sys.executable,
            str(ROOT / "scripts/extract_candidate_files.py"),
            "--input",
            str(repositories_manifest),
            "--output-dir",
            args.candidates_dir,
            "--manifest",
            str(candidates_manifest),
        ]
    )
    if args.extra_candidate_manifest:
        merge_args = [
            sys.executable,
            str(ROOT / "scripts/merge_jsonl_manifests.py"),
            "--input",
            str(candidates_manifest),
        ]
        for manifest in args.extra_candidate_manifest:
            merge_args.extend(["--input", manifest])
        merge_args.extend(["--output", str(candidates_manifest)])
        run_step(merge_args)
    run_step(
        [
            sys.executable,
            str(ROOT / "scripts/validate_candidate_files.py"),
            "--input",
            str(candidates_manifest),
            "--accepted-dir",
            args.accepted_dir,
            "--rejected-dir",
            args.rejected_dir,
            "--accepted-manifest",
            str(accepted_manifest),
            "--rejected-manifest",
            str(rejected_manifest),
        ]
    )
    run_step(
        [
            sys.executable,
            str(ROOT / "scripts/deduplicate_accepted_files.py"),
            "--input",
            str(accepted_manifest),
            "--output-dir",
            args.deduplicated_dir,
            "--manifest",
            str(deduplicated_manifest),
        ]
    )
    run_step(
        [
            sys.executable,
            str(ROOT / "scripts/summarize_corpus.py"),
            "--input",
            str(deduplicated_manifest),
            "--output",
            str(corpus_summary),
        ]
    )
    run_step(
        [
            sys.executable,
            str(ROOT / "scripts/sample_quality_review.py"),
            "--accepted-input",
            str(accepted_manifest),
            "--rejected-input",
            str(rejected_manifest),
            "--accepted-output",
            str(accepted_sample),
            "--rejected-output",
            str(rejected_sample),
            "--summary-output",
            str(quality_summary),
        ]
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
