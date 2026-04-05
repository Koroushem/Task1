# Phase 1: PL/I Dataset Definition

## Objective

Define the minimum acceptable dataset contract for the first mainframe-language corpus used to train a Keras source-code language classifier.

The first target language is **PL/I**.

## Why PL/I First

- PL/I is the preferred language for the initial corpus.
- It is more ambiguous in public code search than COBOL, so solving PL/I discovery first creates a stronger collection pipeline.
- The same pipeline can later be extended to COBOL, Rexx, and other mainframe languages.

## Phase 1 Success Criteria

Phase 1 is complete when the project has a fixed, written definition for what will count as a valid PL/I dataset candidate.

This definition sets the targets for later phases:

- Language scope: `PL/I` only
- Minimum accepted files: `1000`
- Minimum accepted symbols: `10000`
- Dataset priority: `precision over recall`
- Intended use: training and validating a Keras language-classification model for source files with missing or unreliable extensions

## Acceptance Rules

A file is eligible for the PL/I corpus if all of the following are true:

- It is public and can be collected in a repeatable way.
- It is source code or include-like source content that materially represents PL/I syntax.
- It contains enough signal to help a classifier learn PL/I-specific structure.
- Its origin can be tracked to a repository, path, and revision or snapshot.

## Included File Types

These file categories are in scope:

- Full PL/I program source files
- PL/I procedures and subprograms
- PL/I include files or declaration members
- PL/I files containing embedded `SQL`
- PL/I files containing embedded `CICS`
- PL/I files containing `IMS`-related constructs when the surrounding source is PL/I

## Excluded File Types

These file categories are out of scope:

- Perl or shell files that happen to match `.pl*` naming patterns
- JCL members
- Generated code with little or no meaningful PL/I syntax
- Documentation, blog posts, issue comments, or pasted snippets outside a source repository
- Binary, encoded, or non-text assets
- Trivial files with too little code to be useful for classification

## What Counts As A Symbol

For the purpose of this project, a symbol means an identifier-like source token that is not just punctuation or whitespace.

Examples:

- Variable names
- Procedure names
- Entry names
- Labels
- Declared identifiers

Keywords and punctuation do not count as symbols.

The `10000` symbol target is cumulative across the accepted PL/I corpus, not per file.

## Precision Requirement

The collection process should favor higher confidence PL/I files even if it misses some true positives.

Practical interpretation:

- It is better to keep fewer clean files than many noisy files.
- Extension alone is not enough to accept a file.
- PL/I-specific syntax must be used in later filtering.

## Metadata Requirement

Every accepted file must later be traceable with at least:

- Source host
- Repository URL
- Repository revision, commit, or snapshot identifier
- Original file path
- Local extracted path
- Language label

## Deliverables Expected From Later Phases

The later collection pipeline should produce:

- A repository candidate list
- An extracted file set
- A manifest of accepted and rejected files
- File and symbol counts for the accepted PL/I corpus

## Decisions Locked By Phase 1

The following decisions are now fixed unless intentionally revised:

- Start with `PL/I`, not multiple languages at once.
- Count both program files and include-like PL/I source.
- Use a repeatable public-source collection method.
- Optimize for corpus quality before corpus size.
- Treat public search as discovery only; final acceptance must be based on local validation.
