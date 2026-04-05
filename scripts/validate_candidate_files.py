#!/usr/bin/env python3

import argparse
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


POSITIVE_RULES = [
    ("declare", 3, re.compile(r"\b(?:DCL|DECLARE)\b", re.IGNORECASE)),
    ("procedure", 2, re.compile(r"\bPROC(?:EDURE)?\b", re.IGNORECASE)),
    ("process_stmt", 2, re.compile(r"^\s*%PROCESS\b", re.IGNORECASE | re.MULTILINE)),
    ("fixed_bin", 2, re.compile(r"\bFIXED\s+BIN\b", re.IGNORECASE)),
    ("char_varying", 2, re.compile(r"\bCHAR(?:ACTER)?(?:\s*\([^)]*\))?\s+VARYING\b", re.IGNORECASE)),
    ("entry", 2, re.compile(r"\bENTRY\b", re.IGNORECASE)),
    ("based", 2, re.compile(r"\bBASED\b", re.IGNORECASE)),
    ("controlled", 2, re.compile(r"\bCONTROLLED\b", re.IGNORECASE)),
    ("include", 2, re.compile(r"%INCLUDE", re.IGNORECASE)),
    ("put_skip_list", 2, re.compile(r"\bPUT\s+SKIP\s+LIST\b", re.IGNORECASE)),
    ("get_list", 2, re.compile(r"\bGET\s+LIST\b", re.IGNORECASE)),
    ("on_endfile", 2, re.compile(r"\bON\s+ENDFILE\b", re.IGNORECASE)),
    ("select_stmt", 2, re.compile(r"\bSELECT\s*;", re.IGNORECASE)),
    ("when_clause", 2, re.compile(r"\bWHEN\s*\(", re.IGNORECASE)),
    ("exec_sql", 2, re.compile(r"\bEXEC\s+SQL\b", re.IGNORECASE)),
    ("exec_cics", 2, re.compile(r"\bEXEC\s+CICS\b", re.IGNORECASE)),
    ("ims_call", 2, re.compile(r"\bCALL\s+PLITDLI\b|\bPCB\b|\bSSA\b", re.IGNORECASE)),
]

NEGATIVE_RULES = [
    ("perl_use_strict", -5, re.compile(r"\buse\s+strict\b", re.IGNORECASE)),
    ("perl_use_warnings", -5, re.compile(r"\buse\s+warnings\b", re.IGNORECASE)),
    ("perl_my_dollar", -5, re.compile(r"\bmy\s+\$", re.IGNORECASE)),
    ("perl_our_dollar", -5, re.compile(r"\bour\s+\$", re.IGNORECASE)),
    ("perl_sub", -5, re.compile(r"\bsub\b", re.IGNORECASE)),
    ("perl_elsif", -5, re.compile(r"\belsif\b", re.IGNORECASE)),
    ("perl_unless", -5, re.compile(r"\bunless\b", re.IGNORECASE)),
    ("shebang", -5, re.compile(r"^\s*#!", re.IGNORECASE | re.MULTILINE)),
]

STATEMENT_PATTERNS = [
    re.compile(
        r"(?im)^\s*(?:[A-Za-z_@$#][A-Za-z0-9_@$#-]*\s*:\s*)?PROC(?:EDURE)?(?:\s*\([^;\n]*\))?(?:\s+OPTIONS\s*\([^;\n]*\))?\s*;"
    ),
    re.compile(r"(?is)(?:^|;\s*)\s*(?:DCL|DECLARE)\b[\s\S]{0,200}?;"),
    re.compile(r"(?im)^\s*%INCLUDE\b.*"),
    re.compile(r"(?im)\bON\s+ENDFILE\b[^;\n]*;"),
    re.compile(r"(?im)\bPUT\s+SKIP\s+LIST\b[^;\n]*;"),
    re.compile(r"(?im)\bGET\s+LIST\b[^;\n]*;"),
    re.compile(r"(?im)\bEXEC\s+(?:SQL|CICS)\b"),
]

DISQUALIFY_PATTERNS = [
    re.compile(r"(?im)^\s*\)ATTR\b"),
    re.compile(r"(?im)^\s*\)BODY\b"),
    re.compile(r"(?im)^\s*MACRO\b"),
    re.compile(r"(?im)^\s*PANEXEC\s+CNTL\s+PROCEDURE\b"),
    re.compile(r"(?im)^\s*%NOTE\b"),
    re.compile(r"(?i)\bHigh Level Assembler Option Summary\b"),
    re.compile(r"(?i)\bz/OS XL C\+\+\b"),
    re.compile(r"(?i)\bCompiler options\b"),
    re.compile(r"(?i)\bExternal Symbol Dictionary\b"),
    re.compile(r"(?i)\bSource Statement\b"),
]

KEYWORDS = {
    "DCL",
    "DECLARE",
    "PROC",
    "PROCEDURE",
    "OPTIONS",
    "MAIN",
    "FIXED",
    "BIN",
    "CHAR",
    "CHARACTER",
    "VARYING",
    "ENTRY",
    "BASED",
    "CONTROLLED",
    "STATIC",
    "EXTERNAL",
    "PUT",
    "SKIP",
    "LIST",
    "GET",
    "ON",
    "ENDFILE",
    "SELECT",
    "WHEN",
    "OTHERWISE",
    "EXEC",
    "SQL",
    "CICS",
    "CALL",
    "END",
}

IDENTIFIER_RE = re.compile(r"\b[A-Za-z_][A-Za-z0-9_]*\b")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Score candidate files and split them into accepted and rejected PL/I sets."
    )
    parser.add_argument(
        "--input",
        default="data/manifests/candidates.jsonl",
        help="Path to the candidate file manifest JSONL file.",
    )
    parser.add_argument(
        "--accepted-dir",
        default="data/extracted/accepted",
        help="Directory where accepted files will be copied.",
    )
    parser.add_argument(
        "--rejected-dir",
        default="data/extracted/rejected",
        help="Directory where rejected files will be copied.",
    )
    parser.add_argument(
        "--accepted-manifest",
        default="data/manifests/accepted.jsonl",
        help="Path to the accepted manifest JSONL file.",
    )
    parser.add_argument(
        "--rejected-manifest",
        default="data/manifests/rejected.jsonl",
        help="Path to the rejected manifest JSONL file.",
    )
    return parser.parse_args()


def iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            line = raw_line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
    return rows


def score_content(text: str) -> tuple[int, list[str], list[str]]:
    score = 0
    matched_positive: list[str] = []
    matched_negative: list[str] = []
    for name, weight, pattern in POSITIVE_RULES:
        if pattern.search(text):
            score += weight
            matched_positive.append(name)
    for name, weight, pattern in NEGATIVE_RULES:
        if pattern.search(text):
            score += weight
            matched_negative.append(name)
    return score, matched_positive, matched_negative


def count_symbols(text: str) -> int:
    count = 0
    for token in IDENTIFIER_RE.findall(text):
        if token.upper() not in KEYWORDS:
            count += 1
    return count


def classify_file_role(candidate_row: dict, text: str) -> str:
    original_path = candidate_row.get("original_path", "").lower()
    name = Path(original_path).name
    if name.endswith(".inc") or name.endswith(".incl"):
        return "include"
    if any(name.endswith(suffix) for suffix in (".inc.pli", ".incl.pli", ".inc.pl1", ".incl.pl1", ".pli.inc", ".pli.incl", ".pl1.inc", ".pl1.incl")):
        return "include"
    if re.search(r"\bPROC(?:EDURE)?\b", text, re.IGNORECASE):
        return "program"
    return "unknown"


def has_pli_statement_syntax(text: str) -> bool:
    return any(pattern.search(text) for pattern in STATEMENT_PATTERNS)


def has_disqualifying_listing(text: str) -> bool:
    return any(pattern.search(text) for pattern in DISQUALIFY_PATTERNS)


def safe_repo_segment(repo_slug: str) -> str:
    return repo_slug.replace("/", "__")


def safe_relative_segment(relative_path: str) -> str:
    return "__".join(Path(relative_path).parts)


def copy_file(source_path: Path, target_path: Path) -> None:
    target_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_path, target_path)


def write_manifest(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    accepted_dir = Path(args.accepted_dir)
    rejected_dir = Path(args.rejected_dir)
    accepted_manifest_path = Path(args.accepted_manifest)
    rejected_manifest_path = Path(args.rejected_manifest)

    if not input_path.exists():
        print(f"Input file not found: {input_path}", file=sys.stderr)
        return 1

    accepted_dir.mkdir(parents=True, exist_ok=True)
    rejected_dir.mkdir(parents=True, exist_ok=True)

    accepted_rows: list[dict] = []
    rejected_rows: list[dict] = []
    for candidate_row in load_jsonl(input_path):
        candidate_path = Path(candidate_row["candidate_path"])
        text = candidate_path.read_text(encoding="utf-8", errors="ignore")
        score, matched_positive, matched_negative = score_content(text)
        symbol_count = count_symbols(text)
        syntax_ok = has_pli_statement_syntax(text)
        disqualified_listing = has_disqualifying_listing(text)
        accepted = (
            score >= 5
            and len(matched_positive) >= 2
            and symbol_count >= 1
            and syntax_ok
            and not disqualified_listing
        )

        destination_root = accepted_dir if accepted else rejected_dir
        destination_path = (
            destination_root
            / safe_repo_segment(candidate_row["repo_slug"])
            / safe_relative_segment(candidate_row["original_path"])
        )
        copy_file(candidate_path, destination_path)

        if accepted:
            accepted_rows.append(
                {
                    "source_host": candidate_row["source_host"],
                    "repo_url": candidate_row["repo_url"],
                    "repo_slug": candidate_row["repo_slug"],
                    "revision": candidate_row.get("revision", ""),
                    "original_path": candidate_row["original_path"],
                    "accepted_path": str(destination_path),
                    "language_label": "PL/I",
                    "file_role": classify_file_role(candidate_row, text),
                    "extension": candidate_row["extension"],
                    "content_sha256": candidate_row["content_sha256"],
                    "line_count": candidate_row["line_count"],
                    "symbol_count": symbol_count,
                    "score": score,
                    "matched_rules": matched_positive,
                    "rejected_rules": matched_negative,
                    "accepted_at": iso_now(),
                }
            )
        else:
            rejection_reasons: list[str] = []
            if score < 5:
                rejection_reasons.append("score_below_threshold")
            if len(matched_positive) < 2:
                rejection_reasons.append("insufficient_positive_rules")
            if symbol_count < 1:
                rejection_reasons.append("no_symbols")
            if not syntax_ok:
                rejection_reasons.append("missing_pli_statement_syntax")
            if disqualified_listing:
                rejection_reasons.append("disqualifying_listing_or_control_syntax")
            rejected_rows.append(
                {
                    "source_host": candidate_row["source_host"],
                    "repo_url": candidate_row["repo_url"],
                    "repo_slug": candidate_row["repo_slug"],
                    "revision": candidate_row.get("revision", ""),
                    "original_path": candidate_row["original_path"],
                    "candidate_path": candidate_row["candidate_path"],
                    "extension": candidate_row["extension"],
                    "content_sha256": candidate_row["content_sha256"],
                    "score": score,
                    "matched_rules": matched_positive + matched_negative,
                    "rejection_reasons": rejection_reasons,
                    "rejected_at": iso_now(),
                }
            )

    write_manifest(accepted_manifest_path, accepted_rows)
    write_manifest(rejected_manifest_path, rejected_rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
