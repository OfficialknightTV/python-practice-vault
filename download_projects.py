#!/usr/bin/env python3
"""Download public GitHub Python projects for code-reading practice.

Uses GitHub repository search and git. No third-party dependencies required.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

TOPICS = {
    "beginner": ["python beginner stars:>20", "python cli stars:>50", "python tutorial stars:>30"],
    "intermediate": ["language:Python topic:automation stars:>100", "language:Python topic:api stars:>100", "language:Python topic:testing stars:>50"],
    "advanced": ["language:Python topic:fastapi stars:>200", "language:Python topic:django stars:>200", "language:Python topic:asyncio stars:>50", "language:Python topic:devtools stars:>50"],
    "data": ["language:Python topic:data-science stars:>200", "language:Python topic:machine-learning stars:>200"],
}


def github_search(query: str, page: int) -> list[dict]:
    url = "https://api.github.com/search/repositories?q=" + quote(query) + f"&sort=stars&order=desc&per_page=100&page={page}"
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "python-practice-vault"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(url, headers=headers)
    with urlopen(request, timeout=30) as response:
        return json.load(response).get("items", [])


def clone(repo: dict, directory: Path) -> tuple[str, str]:
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / repo["full_name"].replace("/", "__")
    if target.exists():
        return "skipped", "directory already exists"
    result = subprocess.run(["git", "clone", "--depth", "1", repo["clone_url"], str(target)], text=True, capture_output=True)
    if result.returncode:
        return "failed", (result.stderr or result.stdout).strip().replace("\n", " ")[:500]
    return "cloned", ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--level", choices=[*TOPICS, "all"], default="all")
    parser.add_argument("--per-topic", type=int, default=10, help="Repositories to select per search query")
    parser.add_argument("--max-total", type=int, default=60, help="Hard cap across the run")
    parser.add_argument("--destination", type=Path, default=Path("projects"))
    parser.add_argument("--dry-run", action="store_true", help="Create manifest rows without cloning")
    args = parser.parse_args()
    if args.per_topic < 1 or args.max_total < 1:
        parser.error("counts must be positive")
    if not shutil_which("git") and not args.dry_run:
        parser.error("Git is required for cloning. Install Git or use --dry-run.")

    base = Path(__file__).resolve().parent
    destination = (base / args.destination).resolve() if not args.destination.is_absolute() else args.destination
    destination.mkdir(parents=True, exist_ok=True)
    manifest_path = base / "projects-manifest.csv"
    existing = set()
    if manifest_path.exists():
        with manifest_path.open(newline="", encoding="utf-8") as f:
            existing = {row["full_name"] for row in csv.DictReader(f) if row.get("full_name")}

    levels = TOPICS if args.level == "all" else {args.level: TOPICS[args.level]}
    selected: list[tuple[str, dict]] = []
    for level, queries in levels.items():
        for query in queries:
            try:
                items = github_search(query, 1)
            except (HTTPError, URLError) as error:
                code = getattr(error, "code", None)
                print(f"GitHub search failed ({code or 'network'}): {query}", file=sys.stderr)
                if code == 403:
                    print("Wait for the API limit or set GITHUB_TOKEN, then re-run.", file=sys.stderr)
                elif code is None:
                    print("Check your internet connection, then re-run.", file=sys.stderr)
                continue
            count = 0
            for repo in items:
                if repo["full_name"] in existing or any(repo["full_name"] == r["full_name"] for _, r in selected):
                    continue
                if repo.get("archived") or repo.get("fork") or repo.get("size", 0) > 500_000:
                    continue
                selected.append((level, repo)); count += 1
                if count >= args.per_topic or len(selected) >= args.max_total:
                    break
            time.sleep(1)
            if len(selected) >= args.max_total:
                break
        if len(selected) >= args.max_total:
            break

    fields = ["level", "full_name", "html_url", "description", "stars", "language", "license", "topic_query", "status", "note"]
    write_header = not manifest_path.exists() or manifest_path.stat().st_size == 0
    with manifest_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if write_header: writer.writeheader()
        for level, repo in selected:
            status, note = ("planned", "dry run") if args.dry_run else clone(repo, destination / level)
            writer.writerow({"level": level, "full_name": repo["full_name"], "html_url": repo["html_url"], "description": repo.get("description") or "", "stars": repo.get("stargazers_count", 0), "language": repo.get("language") or "", "license": (repo.get("license") or {}).get("spdx_id", "NOASSERTION"), "topic_query": "GitHub search", "status": status, "note": note})
            print(f"{status:7} {repo['full_name']}")
    print(f"\nRecorded {len(selected)} repositories in {manifest_path}")
    return 0


def shutil_which(name: str) -> str | None:
    # Kept local to avoid a dependency; PATH lookup works on Windows, macOS, and Linux.
    for folder in os.getenv("PATH", "").split(os.pathsep):
        candidate = Path(folder) / (name + (".exe" if os.name == "nt" else ""))
        if candidate.exists(): return str(candidate)
    return None


if __name__ == "__main__":
    raise SystemExit(main())
