# Phase 10: Discovery Automation

## Objective

Turn the saved PL/I query catalog into an executable repository-discovery step that produces a normalized repository list.

## Inputs

- `data/raw/search/pli-queries.jsonl`

## Outputs

- discovered repositories at `data/raw/repo-lists/pli-repositories.discovered.jsonl`

## Workflow

1. Read the saved query catalog.
2. Select repository-discovery queries.
3. Convert saved queries into GitHub API-safe search terms.
4. Run GitHub repository search.
5. Normalize and deduplicate repository hits.
6. Write the discovered repositories in repo-list format.

## Current Script

The discovery script is:

- `scripts/discover_repositories.py`

## Notes

- This phase currently automates repository discovery only.
- GitHub code search is not automated here because unauthenticated API access is restricted in this environment.
- Repository results are intended as inputs to the ingestion and extraction pipeline built in earlier phases.
