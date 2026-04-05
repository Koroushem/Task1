#!/usr/bin/env python3

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Optional
from urllib.parse import urlparse


@dataclass
class RepoRecord:
    source_host: str
    repo_url: str
    repo_slug: str
    discovery_query_id: str
    discovery_method: str
    notes: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Clone repositories from a JSONL repo list and write a repository manifest."
    )
    parser.add_argument(
        "--input",
        default="data/raw/repo-lists/pli-repositories.jsonl",
        help="Path to the normalized repository list JSONL file.",
    )
    parser.add_argument(
        "--repos-dir",
        default="data/repos",
        help="Directory where repositories will be cloned.",
    )
    parser.add_argument(
        "--manifest",
        default="data/manifests/repositories.jsonl",
        help="Path to the repository manifest JSONL file.",
    )
    return parser.parse_args()


def load_repo_records(path: Path) -> list[RepoRecord]:
    records: list[RepoRecord] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            line = raw_line.strip()
            if not line:
                continue
            try:
                payload = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
            missing = [
                field
                for field in (
                    "source_host",
                    "repo_url",
                    "repo_slug",
                    "discovery_query_id",
                    "discovery_method",
                )
                if not payload.get(field)
            ]
            if missing:
                raise ValueError(
                    f"Missing required fields on line {line_number}: {', '.join(missing)}"
                )
            records.append(
                RepoRecord(
                    source_host=payload["source_host"],
                    repo_url=payload["repo_url"],
                    repo_slug=payload["repo_slug"],
                    discovery_query_id=payload["discovery_query_id"],
                    discovery_method=payload["discovery_method"],
                    notes=payload.get("notes", ""),
                )
            )
    return records


def slug_to_dirname(repo_slug: str) -> str:
    return repo_slug.replace("/", "__")


def run_git(args: list[str], cwd: Optional[Path] = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd) if cwd else None,
        text=True,
        capture_output=True,
        check=False,
    )


def ensure_repo_cloned(record: RepoRecord, repos_dir: Path) -> tuple[str, Path, str]:
    clone_path = repos_dir / slug_to_dirname(record.repo_slug)
    if clone_path.exists():
        revision = current_revision(clone_path)
        return "skipped", clone_path, revision

    result = run_git(["clone", record.repo_url, str(clone_path)])
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or "git clone failed")

    revision = current_revision(clone_path)
    return "cloned", clone_path, revision


def current_revision(clone_path: Path) -> str:
    result = run_git(["rev-parse", "HEAD"], cwd=clone_path)
    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip() or result.stdout.strip() or "git rev-parse failed"
        )
    return result.stdout.strip()


def iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def manifest_record(
    record: RepoRecord,
    *,
    clone_path: Path,
    revision: str,
    status: str,
    notes: str,
) -> dict:
    return {
        "source_host": record.source_host,
        "repo_url": record.repo_url,
        "repo_slug": record.repo_slug,
        "discovery_query_id": record.discovery_query_id,
        "discovery_method": record.discovery_method,
        "clone_path": str(clone_path),
        "revision": revision,
        "collected_at": iso_now(),
        "status": status,
        "notes": notes,
    }


def write_manifest(path: Path, rows: Iterable[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def validate_repo_url(repo_url: str) -> None:
    parsed = urlparse(repo_url)
    if parsed.scheme in {"http", "https"} and parsed.netloc:
        return
    if parsed.scheme == "file" and parsed.path:
        return
    if parsed.scheme == "" and parsed.path:
        return
    raise ValueError(f"Unsupported repo_url: {repo_url}")


def main() -> int:
    args = parse_args()
    input_path = Path(args.input)
    repos_dir = Path(args.repos_dir)
    manifest_path = Path(args.manifest)

    if not input_path.exists():
        print(f"Input file not found: {input_path}", file=sys.stderr)
        return 1

    repos_dir.mkdir(parents=True, exist_ok=True)
    repo_records = load_repo_records(input_path)

    manifest_rows: list[dict] = []
    for record in repo_records:
        validate_repo_url(record.repo_url)
        try:
            status, clone_path, revision = ensure_repo_cloned(record, repos_dir)
            notes = record.notes
        except Exception as exc:  # pragma: no cover - simple pipeline error capture
            status = "failed"
            clone_path = repos_dir / slug_to_dirname(record.repo_slug)
            revision = ""
            notes = f"{record.notes} | error: {exc}".strip(" |")
        manifest_rows.append(
            manifest_record(
                record,
                clone_path=clone_path,
                revision=revision,
                status=status,
                notes=notes,
            )
        )

    write_manifest(manifest_path, manifest_rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
