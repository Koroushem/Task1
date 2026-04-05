Subject: Task 1 Update and Repository Link

Dear Mr. Kalesnikau,

I would like to send you a detailed update on the current state of Task 1.

For the Data Engineering part of the project, I completed a reproducible pipeline for collecting `PL/I` source code for future use in a Keras-based language-classification model.

The work includes:

- defining `PL/I`-oriented discovery queries and collection rules
- repository discovery and ingestion
- candidate extraction
- validation and filtering to reduce false positives
- deduplication
- corpus counting and quality sampling
- archive-based harvesting from CBT sources
- end-to-end pipeline orchestration

I also prepared the repository so that all materials are organized and reviewable.

The repository link is:

- `https://github.com/Koroushem/Task1`

The main handoff summary is here:

- `README.md`
- `docs/task-1-instructor-handoff.md`

The query catalog is here:

- `data/raw/search/pli-queries.md`
- `data/raw/search/pli-queries.jsonl`

The canonical final outputs are here:

- `data/manifests/repositories.jsonl`
- `data/manifests/candidates.jsonl`
- `data/manifests/accepted.jsonl`
- `data/manifests/rejected.jsonl`
- `data/manifests/deduplicated.jsonl`
- `data/manifests/corpus-summary.json`
- `data/manifests/quality-summary.json`

Current result:

- `5747` deduplicated `PL/I` files
- `6920356` total symbols
- `28` source origins

This exceeds the requested threshold of at least `1000` files and `10000` symbols for one language.

One important note is that the corpus is still dominated by one historical source, so it is not yet a perfectly balanced final training corpus. However, the data-engineering task itself is completed, and the collection pipeline and dataset are ready for the later training stage.

The remaining parts of the broader project, which are not part of this completed task, are:

- final Keras model training
- model evaluation
- IntelliJ IDEA / Zowe Explorer integration

Also, something came up for me on Tuesday, April 7, 2026. If everything for this task is satisfactory from your side, would it be okay if I do not show up that day? If needed, I can still come.

Best regards,
[Your Name]
