# Phase 13: Training Handoff

## Objective

Prepare the current PL/I corpus for model training in a proper Keras/TensorFlow environment and make the missing training/evaluation/inference layer explicit.

## Reality Of The Current Environment

This workspace can prepare and validate training inputs, but it is not the right place to run the final Keras training job.

Current blockers:

- only one label is available locally: `PL/I`
- `TensorFlow` and `Keras` are not installed
- disk space is too limited for a safe installation and model-training run

## What This Phase Adds

- a training manifest in `training/manifest.json`
- a dry-runnable training script: `scripts/train_classifier.py`
- a dry-runnable evaluation script: `scripts/evaluate_classifier.py`
- a dry-runnable inference script: `scripts/predict_sample.py`

## Expected Real Training Inputs

To run real classifier training, merge the PL/I export with the baseline multi-language corpus used for the existing classifier.

The merged dataset should contain at least:

- `PL/I`
- all baseline language labels that the final classifier must predict

## Expected Real Training Outputs

The training step should write:

- `saved_model_dir/`
- `labels.json`
- `metrics.json`

## What Counts As Tested Here

In this workspace, the scripts are considered tested when:

- export files and manifests are valid
- training/evaluation/inference scripts pass dry-run validation
- dataset wiring and artifact paths are verified end to end
