# Phase 12: Training Preparation

The current corpus is ready for an initial PL/I training export.

Constraints in this environment:

- only `PL/I` is present as a label
- `TensorFlow` and `Keras` are not installed
- disk space is too low to install them safely here

What this phase does:

- exports the deduplicated PL/I corpus into stable train and validation splits
- writes split manifests and metadata

What it does not do here:

- train the final classifier

Reason:

- a useful language classifier still needs the baseline non-PL/I language corpus merged into the training set
