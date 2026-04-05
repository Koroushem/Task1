# Phase 7: Deduplication

## Objective

Remove exact duplicate accepted files using content hashes while preserving provenance in the manifest.

## Inputs

- `data/manifests/accepted.jsonl`

## Outputs

- deduplicated files under `data/extracted/deduplicated/`
- deduplicated manifest at `data/manifests/deduplicated.jsonl`

## Workflow

1. Read accepted file records.
2. Group records by `content_sha256`.
3. Keep the first record for each unique hash.
4. Mark additional records with the same hash as duplicates.
5. Copy unique files into the deduplicated output directory.
6. Write a deduplicated manifest that includes duplicate provenance.

## Current Script

The deduplication script is:

- `scripts/deduplicate_accepted_files.py`

## Notes

- This phase removes exact duplicates only.
- Near-duplicate detection is intentionally out of scope for now.
- Duplicate provenance is preserved in a `duplicate_sources` field.
