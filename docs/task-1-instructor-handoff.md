# Task 1 Handoff: PL/I Data Engineering

## Task Scope

The assigned task was to find a scalable way to identify and collect Mainframe-specific source code for future usage in a Keras model, with the option to limit the work to one language and with `PL/I` preferred.

The explicit target was:

- at least `1000` files
- at least `10000` symbols
- a query or list of queries, or another practical way to grab the code in a reasonable amount of time

This repository completes that work for `PL/I`.

Public repository URL:

- [https://github.com/Koroushem/Task1](https://github.com/Koroushem/Task1)

## Final Result

The canonical corpus summary is stored in [data/manifests/corpus-summary.json](../data/manifests/corpus-summary.json).

Current result:

- `5747` deduplicated `PL/I` files
- `6920356` total symbols
- `28` source origins

This exceeds the requested threshold.

## Where To Find The Expected Deliverables

### 1. Query / list of queries

The PL/I discovery query set is here:

- [data/raw/search/pli-queries.md](../data/raw/search/pli-queries.md)
- [data/raw/search/pli-queries.jsonl](../data/raw/search/pli-queries.jsonl)

These queries cover:

- general `PL/I`
- include-like `PL/I`
- embedded `SQL` / `CICS` / `IMS`
- repository seed queries

### 2. Discovery and collection pipeline

Pipeline scripts are in [scripts](../scripts):

- [discover_repositories.py](../scripts/discover_repositories.py)
- [ingest_repositories.py](../scripts/ingest_repositories.py)
- [extract_candidate_files.py](../scripts/extract_candidate_files.py)
- [validate_candidate_files.py](../scripts/validate_candidate_files.py)
- [deduplicate_accepted_files.py](../scripts/deduplicate_accepted_files.py)
- [summarize_corpus.py](../scripts/summarize_corpus.py)
- [sample_quality_review.py](../scripts/sample_quality_review.py)
- [run_pipeline.py](../scripts/run_pipeline.py)

Archive-oriented extensions:

- [harvest_cbttape_candidates.py](../scripts/harvest_cbttape_candidates.py)
- [harvest_cbt_overflow.py](../scripts/harvest_cbt_overflow.py)
- [merge_jsonl_manifests.py](../scripts/merge_jsonl_manifests.py)

### 3. Canonical outputs

The canonical outputs are in [data/manifests](../data/manifests):

- [repositories.jsonl](../data/manifests/repositories.jsonl)
- [candidates.jsonl](../data/manifests/candidates.jsonl)
- [accepted.jsonl](../data/manifests/accepted.jsonl)
- [rejected.jsonl](../data/manifests/rejected.jsonl)
- [deduplicated.jsonl](../data/manifests/deduplicated.jsonl)
- [corpus-summary.json](../data/manifests/corpus-summary.json)
- [quality-summary.json](../data/manifests/quality-summary.json)

Additional candidate manifests from archive harvesting:

- [candidates-cbttape.jsonl](../data/manifests/candidates-cbttape.jsonl)
- [candidates-cbttape-overflow.jsonl](../data/manifests/candidates-cbttape-overflow.jsonl)

### 4. Training preparation

The training handoff artifacts are in [training](../training):

- [training/README.md](../training/README.md)
- [training/manifest.json](../training/manifest.json)
- [training/metadata.json](../training/metadata.json)

Training-readiness status files are in [model-artifacts](../model-artifacts):

- [training-readiness.json](../model-artifacts/training-readiness.json)
- [evaluation-readiness.json](../model-artifacts/evaluation-readiness.json)
- [prediction-readiness.json](../model-artifacts/prediction-readiness.json)

## What Was Done

1. Defined the PL/I dataset scope and folder structure.
2. Prepared a reusable PL/I query catalog.
3. Implemented repository discovery, ingestion, extraction, validation, deduplication, and summarization.
4. Added archive harvesting for CBT mirror and CBT Overflow sources to improve source coverage.
5. Ran the pipeline and generated canonical manifests.
6. Prepared the dataset in a training-handoff format for the later Keras stage.

## What Was Tested

The pipeline was tested locally and on public sources.

Reference test outputs are in the local workspace under `test-output/`, but the main canonical evidence is already reflected in the manifests above.

Examples of tested outputs:

- live PL/I acceptance sample: `test-output/live-tight-v2/accepted.jsonl`
- CBT mirror cleaned sample: `test-output/cbttape-tight-v2/accepted.jsonl`
- CBT Overflow extraction sample: `test-output/cov/accepted.jsonl`

## Important Caveat

The task is completed against the written thresholds and deliverable, but the corpus is still dominated by one historical source, `dancrossnyc/multics`.

That means:

- the data-engineering deliverable is complete
- the corpus is usable for the next stage
- but further balancing would still improve final training quality

## Out Of Scope For This Task

The following are later project stages and are not completed here:

- final multi-label Keras training
- final classifier evaluation against the full baseline corpus
- IntelliJ IDEA or Zowe Explorer integration
