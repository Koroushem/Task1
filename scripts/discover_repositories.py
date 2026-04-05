#!/usr/bin/env python3

import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path


TOKEN_RE = re.compile(r'org:[A-Za-z0-9_.-]+|"(?:[^"\\\\]|\\\\.)+"|[A-Za-z0-9_./+-]+')
EMBEDDED_DATA_RE = re.compile(
    r'<script type="application/json" data-target="react-app\.embeddedData">(.+?)</script>',
    re.DOTALL,
)
STOPWORDS = {
    "OR",
    "AND",
    "NOT",
    "path",
    "PROC",
    "PROCEDURE",
    "DCL",
    "DECLARE",
    "FIXED",
    "BIN",
    "CHARACTER",
    "CHAR",
    "ENTRY",
    "BASED",
    "CONTROLLED",
    "STATIC",
    "EXTERNAL",
}
TERM_PRIORITY = [
    "PLI",
    "PL1",
    "mainframe",
    "zos",
    "IMS",
    "CICS",
    "DB2",
    "MVS",
    "Enterprise",
    "IBM",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Discover candidate repositories from the saved PL/I query catalog."
    )
    parser.add_argument(
        "--queries",
        default="data/raw/search/pli-queries.jsonl",
        help="Path to the query catalog JSONL file.",
    )
    parser.add_argument(
        "--output",
        default="data/raw/repo-lists/pli-repositories.discovered.jsonl",
        help="Path to the discovered repositories JSONL file.",
    )
    parser.add_argument(
        "--per-query",
        type=int,
        default=10,
        help="Maximum number of repositories to fetch per discovery query.",
    )
    return parser.parse_args()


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


def api_search_query(query_row: dict) -> str:
    base = query_row.get("fallback_query") or query_row.get("query") or ""
    raw_tokens = TOKEN_RE.findall(base)
    cleaned: list[str] = []
    for token in raw_tokens:
        normalized = token.strip('"')
        if normalized == "PL/I":
            normalized = "PLI"
        elif normalized == "z/OS":
            normalized = "zos"
        elif normalized.startswith("org:"):
            normalized = normalized.split(":", 1)[1]
        if normalized.upper() in STOPWORDS:
            continue
        if normalized.startswith("path:"):
            continue
        if normalized in {"(", ")"}:
            continue
        cleaned.append(normalized)

    result: list[str] = []
    for preferred in TERM_PRIORITY:
        if preferred in cleaned and preferred not in result:
            result.append(preferred)
    for token in cleaned:
        if token not in result:
            result.append(token)

    if "PLI" in result and "PL1" in result:
        result = [token for token in result if token != "PL1"]

    if not result:
        return ""
    return " ".join(result[:3])


def search_repositories(query: str, per_page: int) -> list[dict]:
    encoded_query = urllib.parse.quote(query)
    url = f"https://github.com/search?q={encoded_query}&type=repositories"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "text/html",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        html = response.read().decode("utf-8", "ignore")
    match = EMBEDDED_DATA_RE.search(html)
    if not match:
        return []
    embedded = json.loads(match.group(1))
    results = embedded.get("payload", {}).get("results", [])
    items: list[dict] = []
    for result in results[:per_page]:
        repo = result.get("repo", {}).get("repository", {})
        owner_login = repo.get("owner_login")
        name = repo.get("name")
        if not owner_login or not name:
            continue
        items.append(
            {
                "full_name": f"{owner_login}/{name}",
                "html_url": f"https://github.com/{owner_login}/{name}",
            }
        )
    return items


def normalize_repo_row(item: dict, query_row: dict) -> dict:
    return {
        "source_host": "github.com",
        "repo_url": item["html_url"] + ".git",
        "repo_slug": item["full_name"],
        "discovery_query_id": query_row["query_id"],
        "discovery_method": "github_repository_search_html",
        "notes": f"query={query_row['query_id']}",
    }


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def main() -> int:
    args = parse_args()
    query_rows = load_jsonl(Path(args.queries))
    repo_rows_by_slug: dict[str, dict] = {}

    for query_row in query_rows:
        if query_row.get("purpose") != "repository_seed_discovery":
            continue
        query = api_search_query(query_row)
        if not query:
            continue
        try:
            items = search_repositories(query, args.per_query)
        except Exception as exc:
            print(f"query {query_row['query_id']} failed: {exc}", file=sys.stderr)
            continue
        for item in items:
            normalized = normalize_repo_row(item, query_row)
            existing = repo_rows_by_slug.get(normalized["repo_slug"])
            if existing:
                existing["notes"] = existing["notes"] + f",query={query_row['query_id']}"
                continue
            repo_rows_by_slug[normalized["repo_slug"]] = normalized

    rows = [repo_rows_by_slug[key] for key in sorted(repo_rows_by_slug)]
    write_jsonl(Path(args.output), rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
