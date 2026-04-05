# Phase 3: PL/I Repository Discovery

## Objective

Define a repeatable set of discovery queries and a normalized repository-list format for finding public repositories that are likely to contain PL/I source.

## Discovery Strategy

Repository discovery is split into two layers:

- high-precision code search queries for manual or semi-manual discovery
- normalized repository lists used as machine-readable input for cloning and extraction

The goal of this phase is to find candidate repositories, not to label files as valid PL/I yet.

## Search Principles

- Use extension filters, but never rely on them alone.
- Combine core PL/I syntax markers with extension filters.
- Add negative filters to reduce Perl and shell false positives.
- Keep separate queries for general PL/I and special subtypes such as embedded `SQL`, `CICS`, and `IMS`.
- Save every query with a stable identifier so repository provenance can include the query source.

## Query Catalog

The query catalog is stored in:

- `data/raw/search/pli-queries.md`
- `data/raw/search/pli-queries.jsonl`

## Query Types

### General PL/I program discovery

Targets files that look like standalone PL/I source.

### Include and declaration discovery

Targets include-like members and declaration-heavy files that may be useful for symbol extraction.

### Embedded SQL and transaction processing discovery

Targets PL/I files with `EXEC SQL`, `EXEC CICS`, or `IMS`-style usage.

### Seed repository discovery

Targets repository search terms rather than code search terms.

This is useful when code search result volume is low or noisy.

## Normalized Repository List

The normalized repository list is stored in:

- `data/raw/repo-lists/pli-repositories.jsonl`

Each line represents one candidate repository.

## Repository Record Fields

Each repository record should contain:

- `source_host`
- `repo_url`
- `repo_slug`
- `discovery_query_id`
- `discovery_method`
- `notes`

## Phase 3 Completion Criteria

Phase 3 is complete when:

- a concrete PL/I discovery query set exists on disk
- the query set is organized by purpose
- a normalized repository-list template exists on disk
- later phases can ingest repository candidates without redefining search inputs
