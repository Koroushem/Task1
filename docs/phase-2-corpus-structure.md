# Phase 2: Corpus Structure And Manifest Schema

## Objective

Create a repeatable on-disk structure and a fixed manifest schema for collecting, extracting, filtering, and validating PL/I source files.

## Directory Layout

The project uses the following layout:

```text
data/
  raw/
    search/
    repo-lists/
  repos/
  extracted/
    candidates/
    accepted/
    rejected/
  manifests/
  samples/
```

## Directory Purpose

### `data/raw/search/`

Stores search inputs and discovery artifacts such as:

- saved query definitions
- exported search result pages
- copied repository URLs from public search

### `data/raw/repo-lists/`

Stores normalized repository lists used as pipeline input.

Recommended formats:

- `*.txt` for plain repository URLs
- `*.jsonl` for richer records

### `data/repos/`

Stores cloned source repositories used for extraction.

Each repository should live in its own subdirectory.

### `data/extracted/candidates/`

Stores files that match broad extraction rules such as file extension or initial search criteria.

These files are not yet trusted as valid PL/I.

### `data/extracted/accepted/`

Stores files accepted by the local validation and scoring rules.

These files form the usable PL/I corpus for later training.

### `data/extracted/rejected/`

Stores files rejected by local validation when keeping a review trail is useful.

This directory is optional for large-scale runs, but the manifest should still preserve rejection reasons.

### `data/manifests/`

Stores machine-readable metadata for each stage of the pipeline.

Expected contents:

- repository inventory
- extracted candidate file inventory
- acceptance and rejection decisions
- symbol counts
- deduplication results

### `data/samples/`

Stores manually reviewed samples used for spot checks and rule tuning.

Examples:

- random accepted sample lists
- random rejected sample lists
- reviewer notes

## Manifest Files

The pipeline should use separate manifest files for separate stages instead of one overloaded file.

Recommended initial files:

- `data/manifests/repositories.jsonl`
- `data/manifests/candidates.jsonl`
- `data/manifests/accepted.jsonl`
- `data/manifests/rejected.jsonl`

## JSONL Record Shape

Each line should be a single JSON object.

All manifests should use UTF-8 text and newline-delimited JSON.

## Repository Manifest Schema

Suggested fields for `repositories.jsonl`:

- `source_host`
- `repo_url`
- `repo_slug`
- `discovery_query_id`
- `discovery_method`
- `clone_path`
- `revision`
- `collected_at`
- `status`
- `notes`

## Candidate File Manifest Schema

Suggested fields for `candidates.jsonl`:

- `source_host`
- `repo_url`
- `repo_slug`
- `revision`
- `original_path`
- `candidate_path`
- `extension`
- `discovery_query_id`
- `extraction_reason`
- `content_sha256`
- `size_bytes`
- `line_count`
- `collected_at`

## Accepted File Manifest Schema

Suggested fields for `accepted.jsonl`:

- `source_host`
- `repo_url`
- `repo_slug`
- `revision`
- `original_path`
- `accepted_path`
- `language_label`
- `file_role`
- `extension`
- `content_sha256`
- `line_count`
- `symbol_count`
- `score`
- `matched_rules`
- `rejected_rules`
- `accepted_at`

## Rejected File Manifest Schema

Suggested fields for `rejected.jsonl`:

- `source_host`
- `repo_url`
- `repo_slug`
- `revision`
- `original_path`
- `candidate_path`
- `extension`
- `content_sha256`
- `score`
- `matched_rules`
- `rejection_reasons`
- `rejected_at`

## Required Conventions

The following conventions apply to all later phases:

- Keep repository-level provenance for every file.
- Record the exact repository revision used for extraction.
- Preserve the original repository path for every extracted file.
- Use content hashes for deduplication and traceability.
- Do not rely on local filenames alone for identity.

## Initial File Role Values

The `file_role` field in accepted records should begin with one of:

- `program`
- `procedure`
- `include`
- `unknown`

This can be refined later if needed.

## Phase 2 Output

Phase 2 is complete when:

- the directory layout exists on disk
- the schema is written down
- later phases can write manifests without redefining fields
