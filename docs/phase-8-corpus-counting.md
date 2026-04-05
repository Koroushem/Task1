# Phase 8: Corpus Counting

## Objective

Produce dataset-level counts and summary statistics for the deduplicated PL/I corpus.

## Inputs

- `data/manifests/deduplicated.jsonl`

## Outputs

- corpus summary report at `data/manifests/corpus-summary.json`

## Workflow

1. Read deduplicated file records.
2. Count total unique files.
3. Sum total symbols across unique files.
4. Count files by role and extension.
5. Count unique repositories represented in the corpus.
6. Record duplicate totals preserved from earlier phases.

## Current Script

The counting script is:

- `scripts/summarize_corpus.py`

## Notes

- This phase reports on the current corpus state; it does not modify file selection.
- The `1000` file and `10000` symbol goals are measured against the deduplicated corpus.
