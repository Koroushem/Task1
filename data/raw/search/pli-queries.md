# PL/I Discovery Queries

These queries are intended for repository discovery. They are designed to find candidate repositories that likely contain PL/I source.

Use them primarily in GitHub Web code search. If a query needs to be used in an API or CLI that does not support the same syntax, use the simplified fallback versions from the JSONL catalog.

## General PL/I

### `pli.general.01`

High-confidence standalone PL/I program query:

```text
(path:/.*\.(?:pli|pl1)$/)
AND content:/\b(?:DCL|DECLARE)\b/
AND content:/\bPROC(?:EDURE)?\b/
AND content:/\b(?:FIXED\s+BIN|CHAR(?:ACTER)?\s+VARYING|OPTIONS\s*\(\s*MAIN\s*\)|ENTRY|BASED|CONTROLLED)\b/
NOT content:/\b(?:use\s+strict|use\s+warnings|my\s+\$|our\s+\$|sub\s+[A-Za-z_]|elsif\b|unless\b|package\s+[A-Za-z_])\b/
NOT content:/^\s*#!/
```

### `pli.general.02`

Alternative PL/I control-flow and I/O query:

```text
(path:/.*\.(?:pli|pl1)$/)
AND content:/\b(?:PUT\s+SKIP\s+LIST|GET\s+LIST|ON\s+ENDFILE|SELECT\s*;|WHEN\s*\(|OTHERWISE\b)\b/
AND content:/\b(?:DCL|DECLARE|PROC(?:EDURE)?)\b/
NOT content:/\b(?:print\s+|sub\s+|my\s+\$|use\s+strict)\b/
```

## Embedded SQL / CICS / IMS

### `pli.domain.01`

PL/I with embedded SQL or CICS:

```text
(path:/.*\.(?:pli|pl1)$/)
AND content:/\bEXEC\s+(?:SQL|CICS)\b/
AND content:/\b(?:DCL|DECLARE|PROC(?:EDURE)?)\b/
NOT content:/\b(?:Java|C#|perl)\b/
```

### `pli.domain.02`

PL/I with IMS-style markers:

```text
(path:/.*\.(?:pli|pl1)$/)
AND content:/\bCALL\s+PLITDLI\b|\bPCB\b|\bSSA\b/
AND content:/\b(?:DCL|DECLARE|BASED|FIXED\s+BIN)\b/
```

## Include-Like PL/I

### `pli.include.01`

Declaration-heavy include and member query:

```text
(path:/.*(?:\.(?:inc|incl)\.(?:pli|pl1)|\.(?:pli|pl1)\.(?:inc|incl)|\.(?:pli|pl1))$/)
AND content:/\b(?:DCL|DECLARE|ENTRY|BASED|CONTROLLED|STATIC|EXTERNAL)\b/
NOT content:/\b(?:use\s+strict|sub\s+|my\s+\$)\b/
```

## Repository Seeds

### `pli.repo.01`

Repository seed query:

```text
(mainframe OR "z/OS" OR MVS OR IMS OR CICS OR DB2) ("PL/I" OR PL1 OR PLI)
```

### `pli.repo.02`

IBM-oriented repository seed query:

```text
org:IBM ("PL/I" OR "Enterprise PL/I" OR PL1 OR PLI) ("z/OS" OR mainframe OR IMS OR CICS OR DB2)
```

## Usage Notes

- Start with `pli.general.01` and `pli.general.02`.
- Add domain-specific queries if the initial corpus is too small.
- Use include-oriented queries to increase symbol coverage.
- Save repository URLs, not just file URLs.
- Track the query ID that produced each repository candidate.
