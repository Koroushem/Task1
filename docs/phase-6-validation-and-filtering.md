# Phase 6: Validation And Filtering

## Objective

Score extracted candidate files with PL/I-specific heuristics, split them into accepted and rejected sets, and record symbol counts for accepted files.

## Inputs

- `data/manifests/candidates.jsonl`

## Outputs

- accepted files under `data/extracted/accepted/`
- rejected files under `data/extracted/rejected/`
- accepted manifest at `data/manifests/accepted.jsonl`
- rejected manifest at `data/manifests/rejected.jsonl`

## Workflow

1. Read candidate file records.
2. Score each file with positive PL/I syntax rules and negative anti-Perl rules.
3. Count identifier-like symbols.
4. Accept files that pass the score threshold and minimum-signal rules.
5. Copy accepted and rejected files into separate output directories.
6. Write accepted and rejected manifests.

## Current Script

The validation script is:

- `scripts/validate_candidate_files.py`

## Initial Acceptance Rules

Positive signals include:

- `DCL` or `DECLARE`
- `PROC` or `PROCEDURE`
- `FIXED BIN`
- `CHAR VARYING`
- `ENTRY`
- `BASED`
- `CONTROLLED`
- `%INCLUDE`
- `PUT SKIP LIST`
- `GET LIST`
- `ON ENDFILE`
- `SELECT;`
- `WHEN(`
- `EXEC SQL`
- `EXEC CICS`
- `CALL PLITDLI`

Negative signals include:

- `use strict`
- `use warnings`
- `my $`
- `our $`
- `sub`
- `elsif`
- `unless`
- shebang

## Initial Threshold

The current implementation accepts a file when all of the following are true:

- score is at least `5`
- at least `2` positive rule categories matched
- symbol count is at least `1`

## Notes

- This is a heuristic filter, not a formal parser.
- Thresholds and rules should be tuned later using manual samples.
