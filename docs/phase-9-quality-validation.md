# Phase 9: Quality Validation

## Objective

Create reviewable samples from the accepted and rejected sets so heuristic quality can be checked manually and tuned.

## Inputs

- `data/manifests/accepted.jsonl`
- `data/manifests/rejected.jsonl`

## Outputs

- accepted review sample at `data/samples/accepted-sample.jsonl`
- rejected review sample at `data/samples/rejected-sample.jsonl`
- quality summary report at `data/manifests/quality-summary.json`

## Workflow

1. Read accepted and rejected manifests.
2. Select a deterministic sample from each set.
3. Write sample files for manual inspection.
4. Produce a compact summary showing sample sizes and acceptance ratios.

## Current Script

The quality-validation script is:

- `scripts/sample_quality_review.py`

## Notes

- This phase does not change corpus membership.
- It prepares evidence for adjusting thresholds and rules in later tuning.
