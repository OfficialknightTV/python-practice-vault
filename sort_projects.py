#!/usr/bin/env python3
"""
Python Project Sorter V4

Preserves the original downloader category and classifies each
repository by learning difficulty:

    basic
    intermediate
    advanced

Classification considers:
- project size
- Python codebase size
- project structure
- tests
- dependencies
- practical technologies
- advanced architecture
- advanced subject matter

Repository size alone does NOT make a project advanced.

Default mode is preview.
Use --apply to move repositories.
"""

from __future__ import annotations

import argparse
import csv
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent


# ---------------------------------------------------------------------------
# Signals
# ---------------------------------------------------------------------------

# These are useful technologies but NOT advanced by themselves.
INTERMEDIATE_TERMS = {
    "flask",
    "django",
    "fastapi",
    "api",
    "rest",
    "database",
    "sqlite",
    "postgresql",
    "sqlalchemy",
    "testing",
    "pytest",
    "automation",
    "scraper",
    "web app",
    "requests",
    "numpy",
    "pandas",
    "json",
    "csv",
    "cli",
}

# These represent subjects that can genuinely require advanced knowledge.
ADVANCED_SUBJECTS = {
    "machine learning",
    "deep learning",
    "neural network",
    "neural networks",
    "transformer",
    "computer vision",
    "reinforcement learning",
    "natural language processing",
    "nlp",
}

# These represent architecture / engineering complexity.
ADVANCED_ARCHITECTURE = {
    "distributed systems",
    "distributed system",
    "microservice",
    "microservices",
    "kubernetes",
    "terraform",
    "compiler",
    "celery",
    "grpc",
}

# Async/networking is advanced only when combined with meaningful complexity.
ADVANCED_TECHNOLOGY = {
    "asyncio",
    "asynchronous",
    "websocket",
    "websockets",
}


# ---------------------------------------------------------------------------
# Inspection
# ---------------------------------------------------------------------------

def count_project(repo: Path) -> tuple[int, int, int]:
    """
    Return:
        python_files
        total_files
        directories
    """

    python_files = 0
    total_files = 0
    directories = 0

    try:
        for item in repo.rglob("*"):
            try:
                if item.is_dir():
                    directories += 1

                elif item.is_file():
                    total_files += 1

                    if item.suffix.lower() == ".py":
                        python_files += 1

            except OSError:
                continue

    except OSError:
        pass

    return python_files, total_files, directories


def read_project_text(repo: Path) -> str:
    """Read common project metadata/configuration."""

    filenames = (
        "README.md",
        "README.rst",
        "README.txt",
        "readme.md",
        "pyproject.toml",
        "requirements.txt",
        "requirements-dev.txt",
        "setup.py",
        "setup.cfg",
        "tox.ini",
        "pytest.ini",
    )

    parts: list[str] = []

    for name in filenames:

        file = repo / name

        if not file.is_file():
            continue

        try:
            parts.append(
                file.read_text(
                    encoding="utf-8",
                    errors="ignore",
                )[:40_000]
            )

        except OSError:
            pass

    return "\n".join(parts).lower()


def has_tests(repo: Path) -> bool:
    """Detect common test layouts."""

    try:

        for item in repo.rglob("*"):

            if item.is_dir():
                if item.name.lower() in {"test", "tests"}:
                    return True

            elif item.is_file():

                if item.name.startswith("test_"):
                    return True

                if item.name.endswith("_test.py"):
                    return True

    except OSError:
        pass

    return False


def dependency_count(repo: Path) -> int:
    """Count rough dependencies from requirements files."""

    count = 0

    filenames = (
        "requirements.txt",
        "requirements-dev.txt",
    )

    for name in filenames:

        file = repo / name

        if not file.is_file():
            continue

        try:

            for line in file.read_text(
                encoding="utf-8",
                errors="ignore",
            ).splitlines():

                line = line.strip()

                if not line:
                    continue

                if line.startswith("#"):
                    continue

                count += 1

        except OSError:
            pass

    return count


# ---------------------------------------------------------------------------
# Classification
# ---------------------------------------------------------------------------

def classify(repo: Path) -> tuple[str, str]:

    text = read_project_text(repo)

    python_files, total_files, directories = count_project(repo)

    tests = has_tests(repo)

    dependencies = dependency_count(repo)

    score = 0

    signals: list[str] = []

    # ---------------------------------------------------------------
    # Intermediate technology
    # ---------------------------------------------------------------

    intermediate_hits = sorted(
        term
        for term in INTERMEDIATE_TERMS
        if term in text
    )

    # Common technologies have deliberately low weight.
    if intermediate_hits:
        score += min(len(intermediate_hits), 3)
        signals.extend(intermediate_hits[:3])

    # ---------------------------------------------------------------
    # Advanced subject matter
    # ---------------------------------------------------------------

    subject_hits = sorted(
        term
        for term in ADVANCED_SUBJECTS
        if term in text
    )

    if subject_hits:

        # One advanced subject is meaningful, but not automatically
        # enough to classify a tiny tutorial as an advanced project.
        score += min(len(subject_hits) * 2, 4)

        signals.extend(subject_hits[:2])

    # ---------------------------------------------------------------
    # Advanced architecture
    # ---------------------------------------------------------------

    architecture_hits = sorted(
        term
        for term in ADVANCED_ARCHITECTURE
        if term in text
    )

    architecture_score = 0

    for term in architecture_hits:

        if term in {
            "kubernetes",
            "microservice",
            "microservices",
            "distributed systems",
            "distributed system",
        }:
            architecture_score += 3

        else:
            architecture_score += 2

    score += min(architecture_score, 6)

    signals.extend(architecture_hits[:2])

    # ---------------------------------------------------------------
    # Async/networking
    # ---------------------------------------------------------------

    async_hits = sorted(
        term
        for term in ADVANCED_TECHNOLOGY
        if term in text
    )

    if async_hits:

        # Async is not enough by itself.
        # It becomes significant with a larger codebase.
        if python_files >= 30 or directories >= 30:
            score += 3
            signals.extend(async_hits[:2])

        else:
            score += 1
            signals.extend(async_hits[:1])

    # ---------------------------------------------------------------
    # Python codebase size
    # ---------------------------------------------------------------

    if python_files >= 300:

        score += 2
        signals.append(
            f"{python_files} Python files"
        )

    elif python_files >= 100:

        score += 2
        signals.append(
            f"{python_files} Python files"
        )

    elif python_files >= 40:

        score += 1
        signals.append(
            f"{python_files} Python files"
        )

    elif python_files >= 15:

        score += 1
        signals.append(
            f"{python_files} Python files"
        )

    # ---------------------------------------------------------------
    # Project structure
    # ---------------------------------------------------------------

    # Structure contributes only modestly.
    # Large does NOT equal advanced.

    if directories >= 300:

        score += 1
        signals.append(
            f"{directories} directories"
        )

    elif directories >= 100:

        score += 1
        signals.append(
            f"{directories} directories"
        )

    # ---------------------------------------------------------------
    # Tests
    # ---------------------------------------------------------------

    if tests:

        score += 1
        signals.append("tests detected")

    # ---------------------------------------------------------------
    # Dependencies
    # ---------------------------------------------------------------

    if dependencies >= 30:

        score += 1
        signals.append(
            f"{dependencies} dependencies"
        )

    elif dependencies >= 15:

        score += 1
        signals.append(
            f"{dependencies} dependencies"
        )

    # ---------------------------------------------------------------
    # Determine level
    # ---------------------------------------------------------------

    # A project needs genuine advanced evidence.
    #
    # Strong architecture:
    #     advanced
    #
    # Advanced subject + meaningful codebase:
    #     advanced
    #
    # Otherwise:
    #     intermediate

    strong_architecture = bool(
        architecture_hits
    )

    advanced_subject = bool(
        subject_hits
    )

    meaningful_codebase = (
        python_files >= 20
        or directories >= 20
        or dependencies >= 10
    )

    advanced_async = (
        bool(async_hits)
        and python_files >= 50
    )

    if (
        strong_architecture
        and meaningful_codebase
    ):

        level = "advanced"

    elif (
        advanced_subject
        and meaningful_codebase
        and score >= 5
    ):

        level = "advanced"

    elif advanced_async and score >= 6:

        level = "advanced"

    elif score >= 3:

        level = "intermediate"

    else:

        level = "basic"

    # ---------------------------------------------------------------
    # Basic projects
    # ---------------------------------------------------------------

    if level == "basic":

        if python_files:

            reason = (
                f"{python_files} Python files; "
                "limited complexity indicators"
            )

        else:

            reason = (
                "small project / "
                "limited complexity indicators"
            )

    # ---------------------------------------------------------------
    # Intermediate projects
    # ---------------------------------------------------------------

    elif level == "intermediate":

        useful = signals[:4]

        if useful:

            reason = (
                f"intermediate score {score}: "
                + ", ".join(useful)
            )

        else:

            reason = (
                "moderate project complexity"
            )

    # ---------------------------------------------------------------
    # Advanced projects
    # ---------------------------------------------------------------

    else:

        useful = signals[:5]

        reason = (
            f"advanced score {score}: "
            + ", ".join(useful)
        )

    return level, reason


# ---------------------------------------------------------------------------
# Destination
# ---------------------------------------------------------------------------

def safe_destination(
    base: Path,
    level: str,
    source_category: str,
    repo: Path,
) -> Path:

    destination = (
        base
        / level
        / source_category
        / repo.name
    )

    if not destination.exists():
        return destination

    suffix = 2

    while (
        base
        / level
        / source_category
        / f"{repo.name}-{suffix}"
    ).exists():

        suffix += 1

    return (
        base
        / level
        / source_category
        / f"{repo.name}-{suffix}"
    )


# ---------------------------------------------------------------------------
# Repository discovery
# ---------------------------------------------------------------------------

def repositories(source: Path):

    try:

        categories = sorted(
            source.iterdir()
        )

    except OSError:

        return

    for category in categories:

        if not category.is_dir():
            continue

        if category.name.startswith("."):
            continue

        for repo in sorted(
            category.iterdir()
        ):

            if not repo.is_dir():
                continue

            if repo.name.startswith("."):
                continue

            yield category.name, repo


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> int:

    parser = argparse.ArgumentParser(
        description=__doc__
    )

    parser.add_argument(
        "--source",
        type=Path,
        default=ROOT / "projects",
    )

    parser.add_argument(
        "--destination",
        type=Path,
        default=ROOT / "sorted-projects",
    )

    parser.add_argument(
        "--apply",
        action="store_true",
    )

    args = parser.parse_args()

    source = args.source.resolve()

    destination = (
        args.destination.resolve()
    )

    if not source.is_dir():

        parser.error(
            f"source folder does not exist: {source}"
        )

    if destination == source:

        parser.error(
            "destination must be outside source"
        )

    if source in destination.parents:

        parser.error(
            "destination cannot be inside source"
        )

    rows = []

    for source_category, repo in repositories(source):

        level, reason = classify(repo)

        target = safe_destination(
            destination,
            level,
            source_category,
            repo,
        )

        rows.append(
            {
                "repository": repo.name,
                "source_category": source_category,
                "level": level,
                "reason": reason,
                "source": str(repo),
                "target": str(target),
            }
        )

        print(
            f"{level:12} "
            f"{source_category:12} "
            f"{repo.name}"
        )

        print(
            f"{'':12} "
            f"{reason}"
        )

        if args.apply:

            target.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            shutil.move(
                str(repo),
                str(target),
            )

    if args.apply:

        destination.mkdir(
            parents=True,
            exist_ok=True,
        )

        manifest = (
            destination
            / "sorting-manifest.csv"
        )

        with manifest.open(
            "w",
            newline="",
            encoding="utf-8",
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=(
                    "repository",
                    "source_category",
                    "level",
                    "reason",
                    "source",
                    "target",
                ),
            )

            writer.writeheader()

            writer.writerows(rows)

        print()
        print("=" * 60)
        print(
            f"Moved {len(rows)} repositories."
        )
        print(
            f"Manifest: {manifest}"
        )
        print("=" * 60)

    else:

        print()
        print("=" * 60)
        print(
            f"Previewed {len(rows)} repositories."
        )
        print(
            "Nothing was moved."
        )
        print(
            "Use --apply only after reviewing."
        )
        print("=" * 60)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())