#!/usr/bin/env python3

"""
Python Practice Vault - Learning System V3

Creates an offline learning layer on top of sorted repositories.

SAFE:
- Does not move repositories.
- Does not rename repositories.
- Does not delete repositories.
- Does not modify downloaded source code.
- Creates learning metadata and progress files.
- Dependency installation only happens when explicitly confirmed.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import subprocess
import sys
from datetime import datetime
from pathlib import Path


# ============================================================
# PATHS
# ============================================================

ROOT = Path(__file__).resolve().parent

SORTED_ROOT = ROOT / "sorted-projects"
LEARNING_ROOT = ROOT / "learning"
DEPENDENCY_ROOT = ROOT / "dependencies"

LEVELS = ("basic", "intermediate", "advanced")


# ============================================================
# DEPENDENCY CATALOGUE
# ============================================================

DEPENDENCY_GROUPS = {
    "base": {
        "description": "Common Python development tools.",
        "packages": {
            "pip": "pip",
            "setuptools": "setuptools",
            "wheel": "wheel",
        },
    },

    "data_science": {
        "description": "Data analysis and scientific computing.",
        "packages": {
            "numpy": "numpy",
            "pandas": "pandas",
            "matplotlib": "matplotlib",
            "seaborn": "seaborn",
            "scipy": "scipy",
            "openpyxl": "openpyxl",
            "jupyter": "jupyter",
        },
    },

    "machine_learning": {
        "description": "Machine learning development.",
        "packages": {
            "scikit-learn": "sklearn",
            "joblib": "joblib",
            "xgboost": "xgboost",
            "lightgbm": "lightgbm",
        },
    },

    "automation": {
        "description": "Automation, scraping, and utility tools.",
        "packages": {
            "requests": "requests",
            "beautifulsoup4": "bs4",
            "selenium": "selenium",
            "lxml": "lxml",
            "python-dotenv": "dotenv",
        },
    },

    "ai": {
        "description": "AI and LLM development.",
        "packages": {
            "openai": "openai",
            "anthropic": "anthropic",
            "transformers": "transformers",
            "huggingface-hub": "huggingface_hub",
            "sentence-transformers": "sentence_transformers",
            "tiktoken": "tiktoken",
        },
    },

    "web": {
        "description": "Web application development.",
        "packages": {
            "flask": "flask",
            "fastapi": "fastapi",
            "uvicorn": "uvicorn",
            "django": "django",
        },
    },
}


# ============================================================
# HELPERS
# ============================================================

def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def count_python_files(repo: Path) -> int:
    try:
        return sum(
            1
            for p in repo.rglob("*.py")
            if p.is_file()
        )
    except OSError:
        return 0


def count_directories(repo: Path) -> int:
    try:
        return sum(
            1
            for p in repo.rglob("*")
            if p.is_dir()
        )
    except OSError:
        return 0


def detect_tests(repo: Path) -> bool:
    names = {"test", "tests"}

    try:
        for p in repo.rglob("*"):
            if p.is_dir() and p.name.lower() in names:
                return True
    except OSError:
        pass

    return False


def difficulty_description(level: str) -> str:
    descriptions = {
        "basic": (
            "Focus on Python fundamentals, simple program flow, "
            "functions, modules, files, and basic problem solving."
        ),
        "intermediate": (
            "Focus on application structure, APIs, testing, "
            "automation, databases, and larger Python codebases."
        ),
        "advanced": (
            "Focus on complex architecture, asynchronous systems, "
            "AI, machine learning, distributed systems, and production code."
        ),
    }

    return descriptions.get(
        level,
        "Study the project carefully.",
    )


# ============================================================
# DEPENDENCY MANAGER
# ============================================================

def package_installed(import_name: str) -> bool:
    """
    Check whether a Python package can be imported.
    """

    try:
        return importlib.util.find_spec(import_name) is not None

    except (
        ImportError,
        ModuleNotFoundError,
        ValueError,
    ):
        return False


def dependency_status(
    group_name: str,
) -> tuple[list[str], list[str]]:
    """
    Return installed and missing packages.
    """

    group = DEPENDENCY_GROUPS[group_name]

    installed = []
    missing = []

    for package, import_name in group["packages"].items():

        if package_installed(import_name):
            installed.append(package)
        else:
            missing.append(package)

    return installed, missing


def create_dependency_files() -> None:
    """
    Create dependency catalogue files.
    """

    DEPENDENCY_ROOT.mkdir(
        parents=True,
        exist_ok=True,
    )

    all_packages = set()

    for group_name, group in DEPENDENCY_GROUPS.items():

        file_path = (
            DEPENDENCY_ROOT
            / f"{group_name}.txt"
        )

        packages = sorted(
            group["packages"]
        )

        file_path.write_text(
            "\n".join(packages) + "\n",
            encoding="utf-8",
        )

        all_packages.update(packages)

    all_file = (
        DEPENDENCY_ROOT
        / "all.txt"
    )

    all_file.write_text(
        "\n".join(sorted(all_packages)) + "\n",
        encoding="utf-8",
    )


def print_dependency_status(
    group_name: str,
) -> tuple[list[str], list[str]]:
    """
    Display dependency status.
    """

    group = DEPENDENCY_GROUPS[group_name]

    installed, missing = dependency_status(
        group_name
    )

    print()
    print("-" * 60)
    print(group_name.upper())
    print("-" * 60)
    print(group["description"])
    print()

    print(
        f"Total packages : "
        f"{len(installed) + len(missing)}"
    )

    print(
        f"Installed      : "
        f"{len(installed)}"
    )

    print(
        f"Missing        : "
        f"{len(missing)}"
    )

    print()

    if installed:

        print("INSTALLED")

        for package in installed:
            print(
                f"  [OK] {package}"
            )

        print()

    if missing:

        print("MISSING")

        for package in missing:
            print(
                f"  [ ] {package}"
            )

        print()

    return installed, missing


def install_packages(
    packages: list[str],
) -> bool:
    """
    Ask the user for confirmation and install packages.
    """

    if not packages:

        print()
        print(
            "Nothing to install."
        )

        return True

    print()
    print("=" * 60)
    print("INSTALLATION REVIEW")
    print("=" * 60)
    print()

    print("The following packages are missing:")

    for package in packages:
        print(
            f"  - {package}"
        )

    print()

    answer = input(
        f"Install {len(packages)} package(s)? [Y/N]: "
    ).strip().lower()

    if answer not in {
        "y",
        "yes",
    }:

        print()
        print(
            "Installation cancelled."
        )

        return False

    print()
    print("=" * 60)
    print("INSTALLING DEPENDENCIES")
    print("=" * 60)
    print()

    command = [
        sys.executable,
        "-m",
        "pip",
        "install",
        *packages,
    ]

    print(
        "Python interpreter:"
    )

    print(
        f"  {sys.executable}"
    )

    print()

    print(
        "Command:"
    )

    print(
        " ",
        " ".join(command),
    )

    print()

    try:

        result = subprocess.run(
            command,
            check=False,
        )

    except OSError as exc:

        print()
        print(
            f"Installation failed: {exc}"
        )

        return False

    print()

    if result.returncode == 0:

        print(
            "Installation completed successfully."
        )

        return True

    print(
        "Installation failed."
    )

    print(
        f"Exit code: {result.returncode}"
    )

    return False


def install_dependency_group(
    group_name: str,
) -> None:
    """
    Check a dependency group and ask before installing.
    """

    installed, missing = (
        print_dependency_status(
            group_name
        )
    )

    if not missing:

        print(
            "All dependencies in this group "
            "are already installed."
        )

        return

    install_packages(missing)

    print()
    print(
        "Running verification..."
    )

    _, still_missing = (
        dependency_status(
            group_name
        )
    )

    print()

    if still_missing:

        print(
            "Some packages are still missing:"
        )

        for package in still_missing:
            print(
                f"  [ ] {package}"
            )

    else:

        print(
            "All dependencies verified successfully."
        )


def check_all_dependencies() -> None:
    """
    Check every dependency group.
    """

    print()
    print("=" * 60)
    print("FULL DEPENDENCY CHECK")
    print("=" * 60)

    total_packages = 0
    total_installed = 0
    total_missing = 0

    for group_name in DEPENDENCY_GROUPS:

        installed, missing = (
            print_dependency_status(
                group_name
            )
        )

        total_installed += len(
            installed
        )

        total_missing += len(
            missing
        )

        total_packages += (
            len(installed)
            + len(missing)
        )

    print()
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print()

    print(
        f"Total packages : {total_packages}"
    )

    print(
        f"Installed      : {total_installed}"
    )

    print(
        f"Missing        : {total_missing}"
    )


def install_all_missing_dependencies() -> None:
    """
    Find every missing package and ask before installing.
    """

    all_missing = []

    print()
    print(
        "Checking all dependency groups..."
    )

    for group_name in DEPENDENCY_GROUPS:

        _, missing = (
            dependency_status(
                group_name
            )
        )

        for package in missing:

            if package not in all_missing:
                all_missing.append(package)

    all_missing = sorted(
        all_missing
    )

    print()

    if not all_missing:

        print(
            "All dependencies are already installed."
        )

        return

    install_packages(
        all_missing
    )


def export_current_environment() -> None:
    """
    Export currently installed Python packages.
    """

    output = (
        ROOT
        / "requirements-current.txt"
    )

    print()
    print(
        "Exporting current Python environment..."
    )

    try:

        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "freeze",
            ],
            capture_output=True,
            text=True,
            check=False,
        )

    except OSError as exc:

        print(
            f"Could not export environment: {exc}"
        )

        return

    if result.returncode != 0:

        print(
            "Could not run pip freeze."
        )

        return

    output.write_text(
        result.stdout,
        encoding="utf-8",
    )

    print()
    print(
        "Environment exported successfully."
    )

    print(
        f"File: {output}"
    )


def install_from_requirements() -> None:
    """
    Install dependencies from a requirements.txt file.
    """

    print()
    print("=" * 60)
    print("INSTALL FROM REQUIREMENTS.TXT")
    print("=" * 60)
    print()

    path_input = input(
        "Enter path to requirements.txt: "
    ).strip()

    if not path_input:

        print(
            "No file supplied."
        )

        return

    requirements = Path(
        path_input
    ).expanduser()

    if not requirements.is_file():

        print()
        print(
            f"File not found: {requirements}"
        )

        return

    print()
    print(
        f"Requirements file:"
    )

    print(
        f"  {requirements}"
    )

    print()

    answer = input(
        "Install the packages from this file? [Y/N]: "
    ).strip().lower()

    if answer not in {
        "y",
        "yes",
    }:

        print(
            "Installation cancelled."
        )

        return

    command = [
        sys.executable,
        "-m",
        "pip",
        "install",
        "-r",
        str(requirements),
    ]

    print()
    print(
        "Installing..."
    )

    try:

        result = subprocess.run(
            command,
            check=False,
        )

    except OSError as exc:

        print(
            f"Installation failed: {exc}"
        )

        return

    print()

    if result.returncode == 0:

        print(
            "Requirements installed successfully."
        )

    else:

        print(
            f"Installation failed "
            f"with exit code "
            f"{result.returncode}."
        )


def dependency_manager() -> None:
    """
    Interactive dependency manager.
    """

    create_dependency_files()

    while True:

        print()
        print("=" * 60)
        print(
            "PYTHON PRACTICE VAULT"
        )
        print(
            "DEPENDENCY MANAGER"
        )
        print("=" * 60)
        print()

        print(
            "1. Base Python"
        )

        print(
            "2. Data Science"
        )

        print(
            "3. Machine Learning"
        )

        print(
            "4. Automation"
        )

        print(
            "5. AI / LLM"
        )

        print(
            "6. Web Development"
        )

        print(
            "7. Check all dependencies"
        )

        print(
            "8. Install all missing dependencies"
        )

        print(
            "9. Install from requirements.txt"
        )

        print(
            "10. Export current environment"
        )

        print(
            "11. Show dependency folder"
        )

        print(
            "0. Back"
        )

        print()

        choice = input(
            "Select an option: "
        ).strip()

        groups = {
            "1": "base",
            "2": "data_science",
            "3": "machine_learning",
            "4": "automation",
            "5": "ai",
            "6": "web",
        }

        if choice in groups:

            install_dependency_group(
                groups[choice]
            )

        elif choice == "7":

            check_all_dependencies()

        elif choice == "8":

            install_all_missing_dependencies()

        elif choice == "9":

            install_from_requirements()

        elif choice == "10":

            export_current_environment()

        elif choice == "11":

            create_dependency_files()

            print()
            print(
                "Dependency catalogue:"
            )

            print(
                f"  {DEPENDENCY_ROOT}"
            )

            print()

            for path in sorted(
                DEPENDENCY_ROOT.glob("*.txt")
            ):

                print(
                    f"  - {path.name}"
                )

        elif choice == "0":

            print()
            print(
                "Returning to main system."
            )

            return

        else:

            print()
            print(
                "Invalid option."
            )


# ============================================================
# DISCOVERY
# ============================================================

def discover_projects() -> list[dict]:

    projects = []

    if not SORTED_ROOT.is_dir():
        return projects

    for level in LEVELS:

        level_root = (
            SORTED_ROOT
            / level
        )

        if not level_root.is_dir():
            continue

        try:

            source_categories = sorted(
                level_root.iterdir()
            )

        except OSError:

            continue

        for source_category in source_categories:

            if not source_category.is_dir():
                continue

            try:

                repositories = sorted(
                    source_category.iterdir()
                )

            except OSError:

                continue

            for repo in repositories:

                if not repo.is_dir():
                    continue

                projects.append(
                    {
                        "repository": repo.name,
                        "level": level,
                        "source_category": (
                            source_category.name
                        ),
                        "path": repo,
                    }
                )

    return projects


# ============================================================
# STUDY PLAN
# ============================================================

def create_study_plan(
    project: dict,
) -> str:

    repo = project["path"]
    level = project["level"]

    py_files = count_python_files(
        repo
    )

    directories = count_directories(
        repo
    )

    tests = detect_tests(
        repo
    )

    test_status = (
        "Detected"
        if tests
        else
        "Not detected"
    )

    lines = [

        "# Study Plan",
        "",

        "## Project",
        "",

        f"Repository: {project['repository']}",
        f"Learning level: {level}",
        (
            "Original source category: "
            f"{project['source_category']}"
        ),

        "",

        "---",
        "",

        "## Project Statistics",
        "",

        f"- Python files: {py_files}",
        f"- Directories: {directories}",
        f"- Tests: {test_status}",

        "",

        "---",
        "",

        "## Difficulty Guidance",
        "",

        difficulty_description(
            level
        ),

        "",

        "---",
        "",

        "# Study Sequence",
        "",

        "## 1. Orientation",
        "",

        "- [ ] Read the README",
        "- [ ] Identify what the project does",
        "- [ ] Identify the main technologies",
        "- [ ] Identify the project entry point",

        "",

        "## 2. Project Structure",
        "",

        "- [ ] Examine the top-level directories",
        "- [ ] Identify the main Python packages",
        "- [ ] Identify configuration files",
        "- [ ] Identify dependency files",

        "",

        "## 3. Code Reading",
        "",

        "- [ ] Find the main execution path",
        "- [ ] Identify important functions",
        "- [ ] Identify important classes",
        "- [ ] Follow data flow",
        "- [ ] Identify external dependencies",

        "",

        "## 4. Understanding",
        "",

        "- [ ] Explain the project in your own words",
        "- [ ] Explain the main execution flow",
        "- [ ] Explain the most important module",
        "- [ ] Identify code you do not understand",

        "",

        "## 5. Experiment",
        "",

        "- [ ] Run the project if practical",
        "- [ ] Change a small piece of code",
        "- [ ] Observe what changes",
        "- [ ] Fix something intentionally",
        "- [ ] Add a small feature",

        "",

        "## 6. Rebuild",
        "",

        "- [ ] Build a smaller version from memory",
        "- [ ] Compare your implementation with the original",
        "- [ ] Identify what you learned",

        "",

        "## 7. Completion",
        "",

        "- [ ] I can explain the project",
        "- [ ] I can explain its structure",
        "- [ ] I can explain the important code",
        "- [ ] I made at least one modification",
        "- [ ] I built or reproduced part of it",

        "",

        "---",
        "",

        "# My Assessment",
        "",

        "### What does this project teach?",
        "",
        ">",
        "",

        "### What do I understand?",
        "",
        ">",
        "",

        "### What do I not understand?",
        "",
        ">",
        "",

        "### What should I research?",
        "",
        ">",
        "",

        "### What did I build?",
        "",
        ">",
        "",
    ]

    return "\n".join(
        lines
    )


# ============================================================
# NOTES
# ============================================================

def create_notes(
    project: dict,
) -> str:

    lines = [

        f"# Notes - {project['repository']}",
        "",

        "## Project",
        "",

        f"- Repository: {project['repository']}",
        f"- Level: {project['level']}",
        (
            "- Source category: "
            f"{project['source_category']}"
        ),

        "",

        "---",
        "",

        "## Key Concepts",
        "",

        "Write the concepts you learn here.",
        "",
        "- ",

        "",

        "---",
        "",

        "## Important Code",
        "",

        (
            "Record important files, functions, "
            "classes, and patterns."
        ),

        "",

        "### File",
        "",

        "path/to/file.py",
        "",

        "### What it does",
        "",

        "Write here.",
        "",

        "### Important function",
        "",

        "function_name()",
        "",

        "### What I learned",
        "",

        "Write here.",

        "",

        "---",
        "",

        "## Questions",
        "",
        "- ",

        "",

        "---",
        "",

        "## Experiments",
        "",

        "Record changes you made and what happened.",
        "",
        "- ",

        "",

        "---",
        "",

        "## Personal Explanation",
        "",

        (
            "Explain this project as if teaching "
            "another person."
        ),

        "",

        "> ",
        "",
    ]

    return "\n".join(
        lines
    )


# ============================================================
# PROGRESS
# ============================================================

def create_progress(
    project: dict,
) -> str:

    lines = [

        "# Progress",
        "",

        f"Project: {project['repository']}",
        f"Level: {project['level']}",
        (
            "Source category: "
            f"{project['source_category']}"
        ),

        "",

        f"Created: {now()}",
        "",

        "---",
        "",

        "## Status",
        "",

        "Not started",
        "",

        "Possible statuses:",
        "",

        "- Not started",
        "- Studying",
        "- Experimenting",
        "- Rebuilding",
        "- Completed",

        "",

        "---",
        "",

        "## Checklist",
        "",

        "- [ ] Orientation",
        "- [ ] Structure understood",
        "- [ ] Main code understood",
        "- [ ] Experiment completed",
        "- [ ] Modification completed",
        "- [ ] Rebuild completed",
        "- [ ] Personal explanation written",

        "",
    ]

    return "\n".join(
        lines
    )


# ============================================================
# PROJECT METADATA
# ============================================================

def create_metadata(
    project: dict,
) -> dict:

    repo = project["path"]

    return {
        "repository": project["repository"],
        "level": project["level"],
        "source_category": (
            project["source_category"]
        ),
        "python_files": count_python_files(
            repo
        ),
        "directories": count_directories(
            repo
        ),
        "tests_detected": detect_tests(
            repo
        ),
        "source_path": str(repo),
        "created": now(),
    }


# ============================================================
# CREATE LEARNING PROJECT
# ============================================================

def create_learning_project(
    project: dict,
) -> Path:

    destination = (
        LEARNING_ROOT
        / project["level"]
        / project["source_category"]
        / project["repository"]
    )

    destination.mkdir(
        parents=True,
        exist_ok=True,
    )

    study_plan = (
        destination
        / "STUDY_PLAN.md"
    )

    notes = (
        destination
        / "NOTES.md"
    )

    progress = (
        destination
        / "PROGRESS.md"
    )

    metadata = (
        destination
        / "metadata.csv"
    )

    study_plan.write_text(
        create_study_plan(
            project
        ),
        encoding="utf-8",
    )

    notes.write_text(
        create_notes(
            project
        ),
        encoding="utf-8",
    )

    progress.write_text(
        create_progress(
            project
        ),
        encoding="utf-8",
    )

    metadata_dict = create_metadata(
        project
    )

    with metadata.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=metadata_dict.keys(),
        )

        writer.writeheader()
        writer.writerow(
            metadata_dict
        )

    return destination


# ============================================================
# SUMMARY
# ============================================================

def create_summary(
    projects: list[dict],
) -> None:

    LEARNING_ROOT.mkdir(
        parents=True,
        exist_ok=True,
    )

    summary = (
        LEARNING_ROOT
        / "LEARNING_INDEX.csv"
    )

    rows = []

    for project in projects:

        rows.append(
            {
                "repository": project["repository"],
                "level": project["level"],
                "source_category": (
                    project["source_category"]
                ),
                "path": str(
                    project["path"]
                ),
            }
        )

    with summary.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=[
                "repository",
                "level",
                "source_category",
                "path",
            ],
        )

        writer.writeheader()
        writer.writerows(
            rows
        )


# ============================================================
# MAIN
# ============================================================

def main() -> int:

    parser = argparse.ArgumentParser(
        description=(
            "Create an offline learning layer "
            "for sorted projects."
        )
    )

    parser.add_argument(
        "--refresh",
        action="store_true",
        help=(
            "Rebuild learning files "
            "for discovered projects."
        ),
    )

    parser.add_argument(
        "--dependencies",
        action="store_true",
        help=(
            "Open the dependency manager."
        ),
    )

    args = parser.parse_args()

    # --------------------------------------------------------
    # DEPENDENCY MANAGER MODE
    # --------------------------------------------------------

    if args.dependencies:

        dependency_manager()

        return 0

    # --------------------------------------------------------
    # NORMAL LEARNING SYSTEM MODE
    # --------------------------------------------------------

    projects = discover_projects()

    if not projects:

        print()
        print(
            "No sorted projects found."
        )

        print(
            f"Expected location: "
            f"{SORTED_ROOT}"
        )

        return 1

    LEARNING_ROOT.mkdir(
        parents=True,
        exist_ok=True,
    )

    print()
    print("=" * 60)
    print(
        "PYTHON PRACTICE VAULT - "
        "LEARNING SYSTEM V3"
    )
    print("=" * 60)
    print()

    print(
        f"Projects discovered: "
        f"{len(projects)}"
    )

    print(
        f"Learning directory:  "
        f"{LEARNING_ROOT}"
    )

    print()

    created = 0

    for project in projects:

        destination = (
            create_learning_project(
                project
            )
        )

        print(
            f"[CREATED] "
            f"{project['level']:12} "
            f"{project['source_category']:12} "
            f"{project['repository']}"
        )

        print(
            f"          -> "
            f"{destination}"
        )

        created += 1

    create_summary(
        projects
    )

    print()
    print("=" * 60)
    print(
        f"Learning projects created: "
        f"{created}"
    )
    print("=" * 60)
    print()

    print(
        "Learning system ready."
    )

    print()

    print(
        "Each project contains:"
    )

    print(
        "  STUDY_PLAN.md"
    )

    print(
        "  NOTES.md"
    )

    print(
        "  PROGRESS.md"
    )

    print(
        "  metadata.csv"
    )

    print()

    print(
        f"Index: "
        f"{LEARNING_ROOT / 'LEARNING_INDEX.csv'}"
    )

    print()

    print(
        "Dependency manager:"
    )

    print(
        "  python learning_system.py "
        "--dependencies"
    )

    return 0


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    raise SystemExit(
        main()
    )