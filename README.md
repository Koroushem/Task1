# Mainframe PL/I Data Engineering Pipeline

This repository contains the completed data-engineering work for collecting `PL/I` source code for future use in a Keras-based language-classification model.

Public repository URL:

- [https://github.com/Koroushem/Task1](https://github.com/Koroushem/Task1)

## Result

The current canonical corpus summary is in [data/manifests/corpus-summary.json](data/manifests/corpus-summary.json).

Current outcome:

- `5747` deduplicated `PL/I` files
- `6920356` total symbols
- `28` source origins

This exceeds the original task threshold of at least `1000` files and `10000` symbols for one mainframe-specific language.

## Where To Start

- Instructor-facing handoff: [docs/task-1-instructor-handoff.md](docs/task-1-instructor-handoff.md)
- Email draft: [docs/email-draft-to-uladzislau-kalesnikau.md](docs/email-draft-to-uladzislau-kalesnikau.md)
- Query catalog: [data/raw/search/pli-queries.md](data/raw/search/pli-queries.md)
- Canonical manifests: [data/manifests](data/manifests)
- Training handoff: [training/README.md](training/README.md)

## Main Pipeline Scripts

- Discovery: [scripts/discover_repositories.py](scripts/discover_repositories.py)
- Ingestion: [scripts/ingest_repositories.py](scripts/ingest_repositories.py)
- Candidate extraction: [scripts/extract_candidate_files.py](scripts/extract_candidate_files.py)
- Validation/filtering: [scripts/validate_candidate_files.py](scripts/validate_candidate_files.py)
- Deduplication: [scripts/deduplicate_accepted_files.py](scripts/deduplicate_accepted_files.py)
- Corpus summary: [scripts/summarize_corpus.py](scripts/summarize_corpus.py)
- Quality sampling: [scripts/sample_quality_review.py](scripts/sample_quality_review.py)
- CBT mirror harvesting: [scripts/harvest_cbttape_candidates.py](scripts/harvest_cbttape_candidates.py)
- CBT Overflow harvesting: [scripts/harvest_cbt_overflow.py](scripts/harvest_cbt_overflow.py)
- End-to-end orchestration: [scripts/run_pipeline.py](scripts/run_pipeline.py)

## Scope Boundary

This repository completes the `data-engineering` task for `PL/I`.

The following are prepared but not completed here:

- final multi-label Keras training
- classifier evaluation against the baseline corpus
- IntelliJ IDEA or Zowe Explorer integration
