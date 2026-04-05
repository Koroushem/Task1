# Phase 4: Repository Ingestion

## Objective

Turn the normalized repository list into local cloned repositories and a machine-readable repository manifest.

## Inputs

- `data/raw/repo-lists/pli-repositories.jsonl`

## Outputs

- cloned repositories under `data/repos/`
- repository manifest at `data/manifests/repositories.jsonl`

## Workflow

1. Read repository records from the normalized repo list.
2. Validate required fields.
3. Clone each repository into `data/repos/`.
4. Capture the checked-out revision.
5. Write one repository manifest record per repository.

## Current Script

The ingestion script is:

- `scripts/ingest_repositories.py`

## Record Status Values

The repository manifest currently uses these `status` values:

- `cloned`
- `failed`
- `skipped`

## Notes

- The script is intentionally idempotent for already-cloned repositories.
- Later phases will read the manifest rather than rediscovering clone paths.
