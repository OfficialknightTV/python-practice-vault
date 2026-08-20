#!/usr/bin/env python3

"""
Python Practice Vault - Dependency Manager V6

Purpose:
    Manage Python dependencies and isolated .venv environments
    for Intermediate and Advanced learning repositories.

Rules:
    - Basic repositories are NOT dependency-managed.
    - Intermediate repositories may be dependency-managed.
    - Advanced repositories may be dependency-managed.
    - Scanning never installs anything.
    - Checking never installs anything.
    - Installation always asks for confirmation.
    - Each repository gets its own .venv.
    - Existing .venv folders are never overwritten without confirmation.
    - Source repositories are never moved, renamed, or deleted.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent

SORTED_ROOT = ROOT / "sorted-projects"
LOG_ROOT = ROOT / "dependency-logs"
REPORT_ROOT = ROOT / "dependency-reports"

HISTORY_FILE = LOG_ROOT / "installation_history.csv"

# Basic intentionally excluded.
ELIGIBLE_LEVELS = ("intermediate", "advanced")

DEPENDENCY_FILES = (
    "requirements.txt",
    "requirements-dev.txt",
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "Pipfile",
)

VENV_NAMES = (
    ".venv",
    "venv",
)

PYTHON_TIMEOUT = 300


# ============================================================
# GENERAL HELPERS
# ============================================================

def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def pause() -> None:
    input("\nPress Enter to continue...")


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def ask_yes_no(question: str, default: bool = False) -> bool:

    suffix = "[Y/n]" if default else "[y/N]"

    while True:

        answer = input(f"{question} {suffix}: ").strip().lower()

        if not answer:
            return default

        if answer in {"y", "yes"}:
            return True

        if answer in {"n", "no"}:
            return False

        print("Please enter Y or N.")


def run_command(
    command: list[str],
    cwd: Path | None = None,
    timeout: int = PYTHON_TIMEOUT,
) -> tuple[int, str]:

    try:

        result = subprocess.run(
            command,
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
            timeout=timeout,
        )

        output = (
            (result.stdout or "")
            + (result.stderr or "")
        ).strip()

        return result.returncode, output

    except subprocess.TimeoutExpired:

        return 124, "Command timed out."

    except OSError as exc:

        return 1, str(exc)


# ============================================================
# REPOSITORY DISCOVERY
# ============================================================

def discover_projects() -> list[dict]:

    projects: list[dict] = []

    if not SORTED_ROOT.is_dir():
        return projects

    for level in ELIGIBLE_LEVELS:

        level_root = SORTED_ROOT / level

        if not level_root.is_dir():
            continue

        try:
            categories = sorted(level_root.iterdir())
        except OSError:
            continue

        for category in categories:

            if not category.is_dir():
                continue

            try:
                repositories = sorted(category.iterdir())
            except OSError:
                continue

            for repo in repositories:

                if not repo.is_dir():
                    continue

                dependency = detect_dependency(repo)

                projects.append(
                    {
                        "repository": repo.name,
                        "level": level,
                        "source_category": category.name,
                        "path": repo,
                        "dependency": dependency,
                        "venv": find_venv(repo),
                    }
                )

    return projects


def discover_all_projects() -> list[dict]:

    projects: list[dict] = []

    if not SORTED_ROOT.is_dir():
        return projects

    for level in ("basic", "intermediate", "advanced"):

        level_root = SORTED_ROOT / level

        if not level_root.is_dir():
            continue

        try:
            categories = sorted(level_root.iterdir())
        except OSError:
            continue

        for category in categories:

            if not category.is_dir():
                continue

            try:
                repositories = sorted(category.iterdir())
            except OSError:
                continue

            for repo in repositories:

                if not repo.is_dir():
                    continue

                projects.append(
                    {
                        "repository": repo.name,
                        "level": level,
                        "source_category": category.name,
                        "path": repo,
                        "dependency": detect_dependency(repo),
                        "venv": find_venv(repo),
                    }
                )

    return projects


# ============================================================
# DEPENDENCY DETECTION
# ============================================================

def detect_dependency(repo: Path) -> str | None:

    # Priority order matters.
    priority = [
        "requirements.txt",
        "requirements-dev.txt",
        "pyproject.toml",
        "setup.py",
        "setup.cfg",
        "Pipfile",
    ]

    for filename in priority:

        if (repo / filename).is_file():
            return filename

    return None


def find_venv(repo: Path) -> Path | None:

    for name in VENV_NAMES:

        candidate = repo / name

        if candidate.is_dir():
            return candidate

    return None


def has_python(repo: Path) -> bool:

    return any(repo.rglob("*.py"))


# ============================================================
# VENV STATUS
# ============================================================

def venv_python(venv: Path) -> Path:

    if os.name == "nt":
        return venv / "Scripts" / "python.exe"

    return venv / "bin" / "python"


def environment_status(project: dict) -> str:

    venv = project["venv"]

    if not venv:
        return "MISSING"

    python = venv_python(venv)

    if not python.is_file():
        return "BROKEN"

    return "READY"


# ============================================================
# DISPLAY
# ============================================================

def print_header(title: str) -> None:

    print()
    print("=" * 70)
    print(title)
    print("=" * 70)
    print()


def print_project(project: dict, number: int | None = None) -> None:

    prefix = f"[{number:03d}] " if number else ""

    dependency = project["dependency"] or "NONE"
    status = environment_status(project)

    print(
        f"{prefix}{project['repository']}"
    )

    print(
        f"     Level:       {project['level']}"
    )

    print(
        f"     Dependency:  {dependency}"
    )

    print(
        f"     Environment: {status}"
    )


# ============================================================
# SCAN
# ============================================================

def scan_repositories() -> None:

    print_header("REPOSITORY SCAN")

    all_projects = discover_all_projects()
    eligible = discover_projects()

    if not all_projects:

        print("No repositories found.")
        print(f"Expected location: {SORTED_ROOT}")
        pause()
        return

    basic = [
        p for p in all_projects
        if p["level"] == "basic"
    ]

    requirements = [
        p for p in eligible
        if p["dependency"] == "requirements.txt"
    ]

    pyprojects = [
        p for p in eligible
        if p["dependency"] == "pyproject.toml"
    ]

    setups = [
        p for p in eligible
        if p["dependency"] in {"setup.py", "setup.cfg"}
    ]

    pipfiles = [
        p for p in eligible
        if p["dependency"] == "Pipfile"
    ]

    none = [
        p for p in eligible
        if p["dependency"] is None
    ]

    ready = [
        p for p in eligible
        if environment_status(p) == "READY"
    ]

    broken = [
        p for p in eligible
        if environment_status(p) == "BROKEN"
    ]

    missing = [
        p for p in eligible
        if environment_status(p) == "MISSING"
    ]

    for index, project in enumerate(all_projects, 1):

        print_project(project, index)

    print()
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)

    print(f"Repositories total:       {len(all_projects)}")
    print(f"Basic:                    {len(basic)}")
    print(f"Intermediate/Advanced:   {len(eligible)}")
    print()
    print(f"requirements.txt:        {len(requirements)}")
    print(f"pyproject.toml:           {len(pyprojects)}")
    print(f"setup.py/cfg:             {len(setups)}")
    print(f"Pipfile:                  {len(pipfiles)}")
    print(f"No dependencies:          {len(none)}")
    print()
    print(f"READY:                    {len(ready)}")
    print(f"BROKEN:                   {len(broken)}")
    print(f"MISSING:                  {len(missing)}")
    print()
    print("Basic repositories are intentionally excluded from .venv management.")

    pause()


# ============================================================
# SELECT LEVEL
# ============================================================

def select_level() -> str | None:

    print()
    print("Select learning level:")
    print()
    print("1. Intermediate")
    print("2. Advanced")
    print("0. Back")
    print()

    choice = input("Select option: ").strip()

    if choice == "1":
        return "intermediate"

    if choice == "2":
        return "advanced"

    return None


def projects_for_level(level: str) -> list[dict]:

    return [
        p
        for p in discover_projects()
        if p["level"] == level
    ]


# ============================================================
# SELECT PROJECT
# ============================================================

def choose_project(
    projects: list[dict],
    title: str = "SELECT REPOSITORY",
) -> dict | None:

    if not projects:

        print_header(title)
        print("No eligible repositories found.")
        pause()
        return None

    print_header(title)

    for index, project in enumerate(projects, 1):

        dependency = project["dependency"] or "NONE"
        status = environment_status(project)

        print(
            f"{index:03d}. {project['repository']}"
        )

        print(
            f"     Level: {project['level']} | "
            f"Dependency: {dependency} | "
            f"Environment: {status}"
        )

    print()
    print("0. Back")
    print()

    while True:

        choice = input("Select repository: ").strip()

        if choice == "0":
            return None

        try:
            index = int(choice) - 1

            if 0 <= index < len(projects):
                return projects[index]

        except ValueError:
            pass

        print("Invalid selection.")


# ============================================================
# VENV CREATION
# ============================================================

def create_venv(project: dict) -> bool:

    repo = project["path"]

    existing = find_venv(repo)

    if existing:

        print()
        print(f"Environment already exists:")
        print(existing)

        return True

    print()
    print(f"Creating .venv for:")
    print(project["repository"])
    print()

    command = [
        sys.executable,
        "-m",
        "venv",
        ".venv",
    ]

    code, output = run_command(
        command,
        cwd=repo,
        timeout=600,
    )

    if code != 0:

        print()
        print("FAILED: Could not create .venv.")
        print(output)

        return False

    project["venv"] = repo / ".venv"

    print("SUCCESS: .venv created.")

    return True


# ============================================================
# PIP INSTALLATION
# ============================================================

def upgrade_pip(project: dict) -> bool:

    venv = find_venv(project["path"])

    if not venv:

        return False

    python = venv_python(venv)

    print("Updating pip...")

    code, output = run_command(
        [
            str(python),
            "-m",
            "pip",
            "install",
            "--upgrade",
            "pip",
        ],
        cwd=project["path"],
        timeout=600,
    )

    if code != 0:

        print()
        print("WARNING: pip update failed.")
        print(output)

        return False

    return True


def install_dependencies(project: dict) -> bool:

    dependency = project["dependency"]

    if not dependency:

        print()
        print("No dependency definition detected.")
        print("Nothing will be installed.")

        return False

    venv = find_venv(project["path"])

    if not venv:

        print("Environment does not exist.")
        return False

    python = venv_python(venv)

    if not python.is_file():

        print("Environment is broken.")
        return False

    print()
    print(f"Installing from: {dependency}")
    print()

    if dependency in {
        "requirements.txt",
        "requirements-dev.txt",
    }:

        command = [
            str(python),
            "-m",
            "pip",
            "install",
            "-r",
            dependency,
        ]

    elif dependency == "pyproject.toml":

        command = [
            str(python),
            "-m",
            "pip",
            "install",
            ".",
        ]

    elif dependency in {"setup.py", "setup.cfg"}:

        command = [
            str(python),
            "-m",
            "pip",
            "install",
            ".",
        ]

    elif dependency == "Pipfile":

        print(
            "Pipfile detected. Pipenv is required for this project."
        )

        command = [
            str(python),
            "-m",
            "pip",
            "install",
            "pipenv",
        ]

    else:

        return False

    code, output = run_command(
        command,
        cwd=project["path"],
        timeout=1800,
    )

    if output:
        print(output)

    return code == 0


# ============================================================
# SETUP ONE
# ============================================================

def setup_project(project: dict) -> bool:

    print_header(
        f"SETUP: {project['repository']}"
    )

    print(f"Level:       {project['level']}")
    print(f"Dependency:  {project['dependency'] or 'NONE'}")
    print(f"Environment: {environment_status(project)}")
    print()

    if not project["dependency"]:

        print("No dependency definition detected.")
        print()
        print(
            "This repository does not currently provide "
            "a standard dependency file."
        )

        if ask_yes_no(
            "Create an empty .venv anyway?"
        ):

            if create_venv(project):

                print()
                print("Empty environment created.")

                record_history(
                    project,
                    "CREATE_EMPTY_VENV",
                    "SUCCESS",
                )

                return True

        return False

    if find_venv(project["path"]):

        print("A .venv already exists.")

        if not ask_yes_no(
            "Install/update dependencies in this existing environment?"
        ):
            print("Cancelled.")
            return False

    else:

        if not ask_yes_no(
            "Create .venv and install dependencies?"
        ):
            print("Cancelled.")
            return False

        if not create_venv(project):

            record_history(
                project,
                "CREATE_VENV",
                "FAILED",
            )

            return False

    upgrade_pip(project)

    success = install_dependencies(project)

    record_history(
        project,
        "INSTALL",
        "SUCCESS" if success else "FAILED",
    )

    if success:

        print()
        print("=" * 70)
        print("INSTALLATION SUCCESSFUL")
        print("=" * 70)

    else:

        print()
        print("=" * 70)
        print("INSTALLATION FAILED")
        print("=" * 70)

    return success


# ============================================================
# SETUP SELECTED
# ============================================================

def setup_selected() -> None:

    level = select_level()

    if not level:
        return

    projects = projects_for_level(level)

    if not projects:

        print()
        print(f"No eligible repositories for {level}.")
        pause()
        return

    print_header(
        f"{level.upper()} REPOSITORIES"
    )

    for index, project in enumerate(projects, 1):

        print(
            f"{index:03d}. "
            f"{project['repository']} | "
            f"{project['dependency'] or 'NONE'} | "
            f"{environment_status(project)}"
        )

    print()
    print("Enter repository numbers separated by commas.")
    print("Example: 1,4,7")
    print("Enter ALL to select everything.")
    print("Enter 0 to cancel.")
    print()

    choice = input("Selection: ").strip().lower()

    if choice == "0":
        return

    if choice == "all":

        selected = projects

    else:

        selected = []

        try:

            numbers = [
                int(x.strip())
                for x in choice.split(",")
            ]

            for number in numbers:

                if 1 <= number <= len(projects):
                    selected.append(projects[number - 1])

        except ValueError:

            print("Invalid selection.")
            pause()
            return

    if not selected:

        print("No valid repositories selected.")
        pause()
        return

    print()
    print(f"Repositories selected: {len(selected)}")
    print()

    if not ask_yes_no(
        "Proceed with setup? This may download packages."
    ):

        print("Cancelled.")
        pause()
        return

    successful = 0
    failed = 0
    skipped = 0

    for index, project in enumerate(selected, 1):

        print()
        print("=" * 70)
        print(
            f"[{index}/{len(selected)}] "
            f"{project['repository']}"
        )
        print("=" * 70)

        if setup_project(project):
            successful += 1
        else:
            failed += 1

    print()
    print("=" * 70)
    print("BATCH SETUP COMPLETE")
    print("=" * 70)

    print(f"Successful: {successful}")
    print(f"Failed:     {failed}")
    print(f"Skipped:    {skipped}")

    pause()


# ============================================================
# CHECK ONE
# ============================================================

def check_project(project: dict) -> str:

    status = environment_status(project)

    print_project(project)

    if status == "READY":

        python = venv_python(project["venv"])

        code, output = run_command(
            [
                str(python),
                "--version",
            ],
            cwd=project["path"],
        )

        if code == 0:
            print(f"     Python: {output}")
        else:
            print("     Python: CHECK FAILED")

    return status


def check_one() -> None:

    level = select_level()

    if not level:
        return

    project = choose_project(
        projects_for_level(level),
        f"CHECK {level.upper()} ENVIRONMENT",
    )

    if not project:
        return

    print_header("ENVIRONMENT CHECK")

    status = check_project(project)

    print()
    print(f"Final status: {status}")

    pause()


# ============================================================
# CHECK ALL
# ============================================================

def check_all() -> None:

    print_header(
        "CHECK ALL INTERMEDIATE + ADVANCED ENVIRONMENTS"
    )

    projects = discover_projects()

    ready = 0
    broken = 0
    missing = 0

    for index, project in enumerate(projects, 1):

        status = environment_status(project)

        print(
            f"[{index:03d}/{len(projects):03d}] "
            f"{project['repository']:<55} "
            f"{status}"
        )

        if status == "READY":
            ready += 1
        elif status == "BROKEN":
            broken += 1
        else:
            missing += 1

    print()
    print("=" * 70)
    print("CHECK SUMMARY")
    print("=" * 70)

    print(f"Repositories checked: {len(projects)}")
    print(f"READY:               {ready}")
    print(f"BROKEN:              {broken}")
    print(f"MISSING:             {missing}")

    pause()


# ============================================================
# REPAIR
# ============================================================

def repair_project(project: dict) -> bool:

    print_header(
        f"REPAIR: {project['repository']}"
    )

    status = environment_status(project)

    print(f"Current status: {status}")

    if status == "READY":

        print()
        print("Environment is already READY.")

        if not ask_yes_no(
            "Reinstall dependencies anyway?"
        ):
            return False

        return install_dependencies(project)

    if status == "BROKEN":

        venv = find_venv(project["path"])

        if venv:

            print()
            print(f"Broken environment: {venv}")

            if not ask_yes_no(
                "Delete the broken .venv?"
            ):
                return False

            shutil.rmtree(venv)

    if not ask_yes_no(
        "Create a fresh .venv and install dependencies?"
    ):
        return False

    if not create_venv(project):
        return False

    upgrade_pip(project)

    return install_dependencies(project)


def repair_one() -> None:

    level = select_level()

    if not level:
        return

    project = choose_project(
        projects_for_level(level),
        f"REPAIR {level.upper()} ENVIRONMENT",
    )

    if not project:
        return

    success = repair_project(project)

    record_history(
        project,
        "REPAIR",
        "SUCCESS" if success else "FAILED",
    )

    pause()


def repair_all() -> None:

    projects = discover_projects()

    failed = [
        p for p in projects
        if environment_status(p) in {"BROKEN", "MISSING"}
        and p["dependency"]
    ]

    print_header("REPAIR ALL FAILED / MISSING ENVIRONMENTS")

    print(
        f"Eligible environments to repair: {len(failed)}"
    )

    if not failed:
        print("Nothing to repair.")
        pause()
        return

    if not ask_yes_no(
        "Proceed? This may download a large amount of data."
    ):
        print("Cancelled.")
        pause()
        return

    successful = 0
    failures = 0

    for index, project in enumerate(failed, 1):

        print()
        print(
            f"[{index}/{len(failed)}] "
            f"{project['repository']}"
        )

        success = repair_project(project)

        if success:
            successful += 1
        else:
            failures += 1

        record_history(
            project,
            "REPAIR",
            "SUCCESS" if success else "FAILED",
        )

    print()
    print("=" * 70)
    print("REPAIR COMPLETE")
    print("=" * 70)

    print(f"Successful: {successful}")
    print(f"Failed:     {failures}")

    pause()


# ============================================================
# REMOVE VENV
# ============================================================

def remove_venv(project: dict) -> bool:

    venv = find_venv(project["path"])

    if not venv:

        print("No .venv found.")
        return False

    print()
    print(f"Environment:")
    print(venv)
    print()

    if not ask_yes_no(
        "DELETE this .venv?"
    ):
        print("Cancelled.")
        return False

    try:

        shutil.rmtree(venv)

        record_history(
            project,
            "REMOVE_VENV",
            "SUCCESS",
        )

        print("Environment removed.")

        return True

    except OSError as exc:

        print(f"Failed: {exc}")

        record_history(
            project,
            "REMOVE_VENV",
            "FAILED",
        )

        return False


def remove_one() -> None:

    level = select_level()

    if not level:
        return

    project = choose_project(
        projects_for_level(level),
        f"REMOVE {level.upper()} .VENV",
    )

    if not project:
        return

    remove_venv(project)

    pause()


def remove_selected() -> None:

    level = select_level()

    if not level:
        return

    projects = projects_for_level(level)

    if not projects:
        print("No eligible repositories.")
        pause()
        return

    print_header(
        f"REMOVE SELECTED {level.upper()} .VENVS"
    )

    for index, project in enumerate(projects, 1):

        print(
            f"{index:03d}. "
            f"{project['repository']} | "
            f"{environment_status(project)}"
        )

    print()
    print("Example: 1,3,7")
    print()

    choice = input("Selection: ").strip()

    try:

        numbers = [
            int(x.strip())
            for x in choice.split(",")
        ]

    except ValueError:

        print("Invalid selection.")
        pause()
        return

    selected = [
        projects[n - 1]
        for n in numbers
        if 1 <= n <= len(projects)
    ]

    if not selected:
        print("Nothing selected.")
        pause()
        return

    print()
    print(f"Selected: {len(selected)} .venv(s)")

    if not ask_yes_no(
        "DELETE all selected .venv folders?"
    ):
        print("Cancelled.")
        pause()
        return

    for project in selected:

        venv = find_venv(project["path"])

        if not venv:
            continue

        try:

            shutil.rmtree(venv)

            record_history(
                project,
                "REMOVE_VENV",
                "SUCCESS",
            )

            print(
                f"[REMOVED] {project['repository']}"
            )

        except OSError as exc:

            print(
                f"[FAILED] "
                f"{project['repository']}: {exc}"
            )

    pause()


# ============================================================
# REQUIREMENTS SNAPSHOTS
# ============================================================

def create_snapshot(project: dict) -> bool:

    venv = find_venv(project["path"])

    if not venv:

        return False

    python = venv_python(venv)

    if not python.is_file():
        return False

    snapshot_dir = project["path"] / "dependency-snapshots"

    snapshot_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    filename = (
        datetime.now().strftime(
            "requirements-%Y%m%d-%H%M%S.txt"
        )
    )

    destination = snapshot_dir / filename

    code, output = run_command(
        [
            str(python),
            "-m",
            "pip",
            "freeze",
        ],
        cwd=project["path"],
        timeout=600,
    )

    if code != 0:
        return False

    destination.write_text(
        output + "\n",
        encoding="utf-8",
    )

    return True


def snapshots_all() -> None:

    print_header(
        "CREATE / UPDATE REQUIREMENTS SNAPSHOTS"
    )

    projects = discover_projects()

    successful = 0

    for project in projects:

        if environment_status(project) != "READY":
            continue

        if create_snapshot(project):

            print(
                f"[SNAPSHOT] {project['repository']}"
            )

            successful += 1

    print()
    print(f"Snapshots created: {successful}")

    pause()


# ============================================================
# REPORT
# ============================================================

def export_report() -> None:

    REPORT_ROOT.mkdir(
        parents=True,
        exist_ok=True,
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d-%H%M%S"
    )

    csv_file = (
        REPORT_ROOT
        / f"dependency-report-{timestamp}.csv"
    )

    projects = discover_all_projects()

    fields = [
        "repository",
        "level",
        "source_category",
        "dependency",
        "environment",
        "path",
    ]

    with csv_file.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=fields,
        )

        writer.writeheader()

        for project in projects:

            writer.writerow(
                {
                    "repository": project["repository"],
                    "level": project["level"],
                    "source_category": project["source_category"],
                    "dependency": project["dependency"] or "NONE",
                    "environment": environment_status(project),
                    "path": str(project["path"]),
                }
            )

    print_header("DEPENDENCY REPORT")

    print(f"Report created:")
    print(csv_file)

    pause()


# ============================================================
# HISTORY
# ============================================================

def record_history(
    project: dict,
    action: str,
    result: str,
) -> None:

    LOG_ROOT.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_exists = HISTORY_FILE.is_file()

    with HISTORY_FILE.open(
        "a",
        newline="",
        encoding="utf-8",
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=[
                "timestamp",
                "repository",
                "level",
                "action",
                "result",
            ],
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow(
            {
                "timestamp": now(),
                "repository": project["repository"],
                "level": project["level"],
                "action": action,
                "result": result,
            }
        )


def view_history() -> None:

    print_header("INSTALLATION HISTORY")

    if not HISTORY_FILE.is_file():

        print("No installation history yet.")
        pause()
        return

    try:

        with HISTORY_FILE.open(
            newline="",
            encoding="utf-8",
        ) as f:

            reader = csv.DictReader(f)

            rows = list(reader)

    except OSError as exc:

        print(f"Could not read history: {exc}")
        pause()
        return

    if not rows:

        print("History is empty.")
        pause()
        return

    for row in rows[-50:]:

        print(
            f"{row['timestamp']} | "
            f"{row['level']} | "
            f"{row['repository']} | "
            f"{row['action']} | "
            f"{row['result']}"
        )

    pause()


# ============================================================
# PIP CACHE
# ============================================================

def pip_cache_info() -> None:

    print_header("PIP CACHE")

    code, output = run_command(
        [
            sys.executable,
            "-m",
            "pip",
            "cache",
            "info",
        ],
        timeout=60,
    )

    print(output)

    pause()


def clear_pip_cache() -> None:

    print_header("CLEAR PIP CACHE")

    print(
        "Clearing the pip cache can free disk space."
    )

    if not ask_yes_no(
        "Clear the pip cache?"
    ):
        print("Cancelled.")
        pause()
        return

    code, output = run_command(
        [
            sys.executable,
            "-m",
            "pip",
            "cache",
            "purge",
        ],
        timeout=300,
    )

    print(output)

    pause()


# ============================================================
# DISK USAGE
# ============================================================

def directory_size(path: Path) -> int:

    total = 0

    try:

        for item in path.rglob("*"):

            if item.is_file():

                try:
                    total += item.stat().st_size
                except OSError:
                    pass

    except OSError:
        pass

    return total


def format_size(size: int) -> str:

    units = [
        "B",
        "KB",
        "MB",
        "GB",
        "TB",
    ]

    value = float(size)

    for unit in units:

        if value < 1024:
            return f"{value:.2f} {unit}"

        value /= 1024

    return f"{value:.2f} PB"


def show_venv_usage() -> None:

    print_header(".VENV DISK USAGE")

    projects = discover_projects()

    rows = []

    for project in projects:

        venv = find_venv(project["path"])

        if not venv:
            continue

        size = directory_size(venv)

        rows.append(
            (
                size,
                project["repository"],
                project["level"],
            )
        )

    rows.sort(
        reverse=True
    )

    total = 0

    for size, repository, level in rows:

        total += size

        print(
            f"{format_size(size):>12} | "
            f"{level:<12} | "
            f"{repository}"
        )

    print()
    print("=" * 70)
    print(f"Total .venv usage: {format_size(total)}")

    pause()


# ============================================================
# MENU
# ============================================================

def print_menu() -> None:

    print_header(
        "PYTHON PRACTICE VAULT\nDEPENDENCY MANAGER V6"
    )

    projects = discover_all_projects()
    eligible = discover_projects()

    print(
        f"Repositories detected: {len(projects)}"
    )

    print(
        f"Dependency-managed:     {len(eligible)}"
    )

    print(
        f"Vault: {ROOT}"
    )

    print()

    print("1.  Scan / Analyze ALL repositories")
    print("2.  Install dependencies for ALL repositories")
    print("3.  Setup ONE repository")
    print("4.  Setup SELECTED repositories")
    print("5.  Check ALL environments")
    print("6.  Check ONE environment")
    print("7.  Repair ONE environment")
    print("8.  Repair ALL failed/missing environments")
    print("9.  Remove ONE .venv")
    print("10. Remove SELECTED .venvs")
    print("11. Create/update requirements snapshots")
    print("12. Export dependency report")
    print("13. View installation history")
    print("14. Show pip cache")
    print("15. Clear pip cache")
    print("16. Show .venv disk usage")
    print()
    print("0.  Back")
    print()


# ============================================================
# INSTALL ALL
# ============================================================

def install_all() -> None:

    print_header(
        "INSTALL DEPENDENCIES FOR ALL ELIGIBLE REPOSITORIES"
    )

    projects = [
        p
        for p in discover_projects()
        if p["dependency"]
    ]

    print(
        f"Repositories with detectable dependencies: "
        f"{len(projects)}"
    )

    print()
    print(
        "This operation may download a LARGE amount of data "
        "and create many .venv folders."
    )

    print()

    if not ask_yes_no(
        "Do you want to continue?"
    ):

        print("Cancelled.")
        pause()
        return

    successful = 0
    failed = 0
    skipped = 0

    for index, project in enumerate(projects, 1):

        print()
        print("=" * 70)
        print(
            f"[{index}/{len(projects)}] "
            f"{project['repository']}"
        )
        print("=" * 70)

        if find_venv(project["path"]):

            print(".venv already exists.")

            if not ask_yes_no(
                "Install/update dependencies in this environment?",
                default=False,
            ):

                print("Skipped.")
                skipped += 1
                continue

        else:

            if not create_venv(project):

                failed += 1
                continue

        upgrade_pip(project)

        success = install_dependencies(project)

        record_history(
            project,
            "INSTALL_ALL",
            "SUCCESS" if success else "FAILED",
        )

        if success:
            successful += 1
        else:
            failed += 1

    print()
    print("=" * 70)
    print("INSTALL ALL COMPLETE")
    print("=" * 70)

    print(f"Successful: {successful}")
    print(f"Failed:     {failed}")
    print(f"Skipped:    {skipped}")

    pause()


# ============================================================
# MAIN
# ============================================================

def main() -> int:

    parser = argparse.ArgumentParser(
        description="Python Practice Vault Dependency Manager V6"
    )

    parser.add_argument(
        "--scan",
        action="store_true",
        help="Run repository scan and exit.",
    )

    args = parser.parse_args()

    if args.scan:

        scan_repositories()
        return 0

    while True:

        clear_screen()

        print_menu()

        choice = input(
            "Select option: "
        ).strip()

        if choice == "1":
            scan_repositories()

        elif choice == "2":
            install_all()

        elif choice == "3":

            level = select_level()

            if level:

                project = choose_project(
                    projects_for_level(level),
                    f"SETUP {level.upper()} REPOSITORY",
                )

                if project:
                    setup_project(project)
                    pause()

        elif choice == "4":
            setup_selected()

        elif choice == "5":
            check_all()

        elif choice == "6":
            check_one()

        elif choice == "7":
            repair_one()

        elif choice == "8":
            repair_all()

        elif choice == "9":
            remove_one()

        elif choice == "10":
            remove_selected()

        elif choice == "11":
            snapshots_all()

        elif choice == "12":
            export_report()

        elif choice == "13":
            view_history()

        elif choice == "14":
            pip_cache_info()

        elif choice == "15":
            clear_pip_cache()

        elif choice == "16":
            show_venv_usage()

        elif choice == "0":
            print("Exiting.")
            return 0

        else:
            print("Invalid option.")
            time.sleep(1)


if __name__ == "__main__":
    raise SystemExit(main())