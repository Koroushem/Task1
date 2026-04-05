# Phase 11: Bulk Pipeline Execution

## Objective

Run the full PL/I collection pipeline end to end using the canonical `data/` layout.

## Inputs

- `data/raw/search/pli-queries.jsonl`
- `data/raw/repo-lists/pli-repositories.discovered.jsonl`

## Outputs

- repository manifest at `data/manifests/repositories.jsonl`
- candidate manifest at `data/manifests/candidates.jsonl`
- accepted manifest at `data/manifests/accepted.jsonl`
- rejected manifest at `data/manifests/rejected.jsonl`
- deduplicated manifest at `data/manifests/deduplicated.jsonl`
- corpus summary at `data/manifests/corpus-summary.json`
- quality summary at `data/manifests/quality-summary.json`

## Workflow

1. Discover repositories.
2. Clone repositories.
3. Extract candidate files.
4. Validate accepted and rejected files.
5. Deduplicate accepted files.
6. Summarize the corpus.
7. Generate review samples.

## Current Script

The orchestration script is:

- `scripts/run_pipeline.py`

## Notes

- This phase is the first canonical run over the `data/` directory tree.
- It does not retrain the ML model; it finishes the dataset pipeline only.
