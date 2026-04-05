# Phase 5: Candidate File Extraction

## Objective

Extract broad PL/I candidate files from cloned repositories and record file-level metadata for later validation.

## Inputs

- `data/manifests/repositories.jsonl`

## Outputs

- copied candidate files under `data/extracted/candidates/`
- candidate file manifest at `data/manifests/candidates.jsonl`

## Workflow

1. Read cloned repository records from the repository manifest.
2. Skip repositories that were not cloned successfully.
3. Find files with PL/I-oriented filename patterns.
4. Copy those files into `data/extracted/candidates/`.
5. Write one manifest record per extracted candidate file.

## Current Script

The extraction script is:

- `scripts/extract_candidate_files.py`

## Initial Extraction Rules

The initial extraction step is intentionally broad.

It currently includes files whose names end with one of:

- `.pli`
- `.pl1`
- `.inc.pli`
- `.incl.pli`
- `.inc.pl1`
- `.incl.pl1`
- `.pli.inc`
- `.pli.incl`
- `.pl1.inc`
- `.pl1.incl`

## Notes

- This phase does not decide whether a file is valid PL/I.
- False positives are expected at this stage.
- Final acceptance happens in the later scoring and filtering phase.
