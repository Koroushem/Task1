# Training Runbook

This directory contains the PL/I training export prepared from the corpus pipeline.

## What Is Here

- `manifest.json`: dataset and model contract
- `metadata.json`: split counts and repo split map
- `splits/train.jsonl`: exported training records
- `splits/validation.jsonl`: exported validation records
- `corpus/`: exported source files grouped by split and label

## Important Constraint

This export contains only the `PL/I` label.

Before running real classifier training, merge this export with the baseline multi-language corpus used for the existing language classifier.

## Expected Training Environment

- Python `3.9` or another TensorFlow-supported version
- `TensorFlow` installed
- `Keras` installed
- enough disk space for dependencies and model artifacts

## Local Validation Commands

```bash
python3 scripts/export_training_dataset.py
python3 scripts/train_classifier.py --dry-run
python3 scripts/evaluate_classifier.py --dry-run
python3 scripts/predict_sample.py --sample data/extracted/accepted/IBM__zopeneditor-sample/PLI__PSAM1.pli --dry-run
```

## What A Real Training Run Should Produce

- `saved_model_dir/`
- `labels.json`
- `metrics.json`
