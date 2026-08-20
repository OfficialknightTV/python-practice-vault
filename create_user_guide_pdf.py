from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "Python-Practice-Vault-User-Guide.pdf"


# ============================================================
# PAGE FOOTER
# ============================================================

def footer(canvas, doc):
    canvas.saveState()

    canvas.setStrokeColor(colors.HexColor("#D7DFE9"))
    canvas.line(
        1.7 * cm,
        1.35 * cm,
        A4[0] - 1.7 * cm,
        1.35 * cm,
    )

    canvas.setFillColor(colors.HexColor("#667085"))
    canvas.setFont("Helvetica", 8)

    canvas.drawString(
        1.7 * cm,
        0.9 * cm,
        "Python Practice Vault",
    )

    canvas.drawRightString(
        A4[0] - 1.7 * cm,
        0.9 * cm,
        f"Page {doc.page}",
    )

    canvas.restoreState()


# ============================================================
# STYLES
# ============================================================

styles = getSampleStyleSheet()

styles.add(
    ParagraphStyle(
        name="TitleCustom",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=25,
        leading=30,
        textColor=colors.HexColor("#102A43"),
        alignment=TA_CENTER,
        spaceAfter=10,
    )
)

styles.add(
    ParagraphStyle(
        name="Subtitle",
        parent=styles["BodyText"],
        fontSize=11.5,
        leading=16,
        textColor=colors.HexColor("#52606D"),
        alignment=TA_CENTER,
        spaceAfter=24,
    )
)

styles.add(
    ParagraphStyle(
        name="H1Custom",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=20,
        textColor=colors.HexColor("#0B7285"),
        spaceBefore=12,
        spaceAfter=8,
    )
)

styles.add(
    ParagraphStyle(
        name="H2Custom",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11.5,
        leading=15,
        textColor=colors.HexColor("#102A43"),
        spaceBefore=8,
        spaceAfter=4,
    )
)

styles.add(
    ParagraphStyle(
        name="BodyCustom",
        parent=styles["BodyText"],
        fontSize=10.2,
        leading=14.5,
        textColor=colors.HexColor("#243B53"),
        spaceAfter=7,
    )
)

styles.add(
    ParagraphStyle(
        name="SmallCustom",
        parent=styles["BodyText"],
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#52606D"),
        spaceAfter=5,
    )
)

styles.add(
    ParagraphStyle(
        name="VaultCode",
        parent=styles["Code"],
        fontName="Courier",
        fontSize=8.4,
        leading=11.5,
        textColor=colors.HexColor("#102A43"),
        backColor=colors.HexColor("#EEF4F8"),
        borderColor=colors.HexColor("#D5E2EA"),
        borderWidth=0.5,
        borderPadding=7,
        spaceBefore=4,
        spaceAfter=10,
    )
)


# ============================================================
# HELPERS
# ============================================================

def code(text: str):
    escaped = (
        text
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\n", "<br/>")
    )

    # Preserve spaces without breaking the HTML.
    escaped = escaped.replace(" ", "&nbsp;")

    return Paragraph(
        escaped,
        styles["VaultCode"],
    )


def body(text: str):
    return Paragraph(
        text,
        styles["BodyCustom"],
    )


def h1(text: str):
    return Paragraph(
        text,
        styles["H1Custom"],
    )


def h2(text: str):
    return Paragraph(
        text,
        styles["H2Custom"],
    )


def small(text: str):
    return Paragraph(
        text,
        styles["SmallCustom"],
    )


def make_table(
    rows,
    widths,
    header_background="#0B7285",
):
    table = Table(
        rows,
        colWidths=widths,
        repeatRows=1,
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor(header_background),
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "FONTNAME",
                    (0, 1),
                    (-1, -1),
                    "Helvetica",
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    9.2,
                ),
                (
                    "LEADING",
                    (0, 0),
                    (-1, -1),
                    12.5,
                ),
                (
                    "TEXTCOLOR",
                    (0, 1),
                    (-1, -1),
                    colors.HexColor("#243B53"),
                ),
                (
                    "BACKGROUND",
                    (0, 1),
                    (-1, -1),
                    colors.HexColor("#F7FAFC"),
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.HexColor("#D7DFE9"),
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    7,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
            ]
        )
    )

    return table


# ============================================================
# DOCUMENT
# ============================================================

def build_document():

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=1.7 * cm,
        leftMargin=1.7 * cm,
        topMargin=1.55 * cm,
        bottomMargin=1.8 * cm,
        title="Python Practice Vault User Guide",
        author="Python Practice Vault",
    )

    story = []

    # ========================================================
    # COVER
    # ========================================================

    story.extend(
        [
            Spacer(1, 1.5 * cm),

            Paragraph(
                "How to Use Your<br/>Python Practice Vault",
                styles["TitleCustom"],
            ),

            Paragraph(
                "A practical route from downloaded projects "
                "to structured Python learning",
                styles["Subtitle"],
            ),

            body(
                "<b>This guide explains exactly what to type "
                "in PowerShell, what each program does, and "
                "when you should use it.</b>"
            ),

            Spacer(1, 8),

            h1("The Vault Workflow"),

            body(
                "Your vault is not just a folder containing "
                "Python projects. It is a learning system. "
                "The main workflow is:"
            ),

            code(
                "Download projects\n"
                "        ↓\n"
                "Analyze / Sort projects\n"
                "        ↓\n"
                "Create learning material\n"
                "        ↓\n"
                "Manage dependencies\n"
                "        ↓\n"
                "Create isolated .venv environments\n"
                "        ↓\n"
                "Study → Experiment → Rebuild"
            ),

            body(
                "The important principle is to keep the "
                "<b>source repositories</b> separate from "
                "your <b>learning work</b> and from "
                "<b>dependency environments</b>."
            ),

            Spacer(1, 10),

            h1("Recommended Order"),

            body(
                "<b>1.</b> Prepare Python and Git<br/>"
                "<b>2.</b> Download projects<br/>"
                "<b>3.</b> Analyze and sort projects<br/>"
                "<b>4.</b> Create the learning layer<br/>"
                "<b>5.</b> Manage dependencies for "
                "Intermediate and Advanced projects<br/>"
                "<b>6.</b> Study projects<br/>"
                "<b>7.</b> Record your progress"
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 1. WHAT IS IN THE VAULT
    # ========================================================

    story.extend(
        [
            h1("1. What Is in the Vault?"),

            body(
                "The vault contains several tools. Each one has "
                "a specific job. Do not use one tool to perform "
                "another tool's job."
            ),
        ]
    )

    rows = [
        ["Program / File", "What it does"],

        [
            "download_projects.py",
            "Finds and downloads public GitHub projects "
            "for study.",
        ],

        [
            "sort_projects.py",
            "Organizes downloaded repositories into "
            "Basic, Intermediate, and Advanced categories.",
        ],

        [
            "undo_sort.py",
            "Uses the sorting manifest to restore repositories "
            "to their original locations.",
        ],

        [
            "learning_system.py",
            "Creates a learning layer containing study plans, "
            "notes, progress files, and metadata.",
        ],

        [
            "dependency_manager.py",
            "Creates and manages isolated .venv environments "
            "and installs project dependencies.",
        ],

        [
            "README.md",
            "General vault documentation and orientation.",
        ],

        [
            "CURRICULUM.md",
            "The actual learning path, lessons, projects, "
            "and milestones.",
        ],

        [
            "learning-log.md",
            "Your personal record of what you learned, built, "
            "debugged, and changed.",
        ],
    ]

    story.extend(
        [
            make_table(
                rows,
                [5.0 * cm, 11.9 * cm],
            ),

            Spacer(1, 10),

            body(
                "Some vaults may contain additional scripts, "
                "reports, manifests, logs, or generated folders. "
                "Those files should normally be left in place "
                "unless you know what they are for."
            ),
        ]
    )

    # ========================================================
    # 2. PREPARE COMPUTER
    # ========================================================

    story.extend(
        [
            h1("2. Prepare Your Computer"),

            body(
                "Open <b>PowerShell</b>. First move into the "
                "Python Practice Vault folder."
            ),

            code(
                r"cd C:\Users\muham\OneDrive\Documents\apps\python-practice-vault"
            ),

            body("Check Python:"),

            code("python --version"),

            body("Check Git:"),

            code("git --version"),

            body(
                "If both commands return version numbers, "
                "the basic tools are available."
            ),

            h2("Check the vault"),

            code("dir"),

            body(
                "You should see your vault files and scripts. "
                "If PowerShell says that the path does not exist, "
                "you are either using the wrong path or the vault "
                "is stored somewhere else."
            ),

            h2("Useful navigation commands"),

            code(
                "pwd\n"
                "dir\n"
                "cd ..\n"
                r"cd .\python-practice-vault"
            ),

            body(
                "<b>pwd</b> shows where you currently are. "
                "<b>dir</b> lists files and folders. "
                "<b>cd ..</b> moves up one folder."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 3. DOWNLOADER
    # ========================================================

    story.extend(
        [
            h1("3. Download Real Python Projects"),

            body(
                "The downloader is used to find public GitHub "
                "repositories and download them into your vault. "
                "Do not start by downloading hundreds of projects. "
                "Start with a manageable batch."
            ),

            h2("First: see what would happen"),

            body(
                "Use <b>--dry-run</b> when you want to inspect "
                "the selection without actually downloading."
            ),

            code(
                r"python .\download_projects.py --level beginner --per-topic 5 --dry-run"
            ),

            h2("Download a small Beginner batch"),

            code(
                r"python .\download_projects.py --level beginner --per-topic 5"
            ),

            body(
                "This asks the downloader to search for "
                "beginner-oriented projects and select up to "
                "5 repositories per topic."
            ),

            h2("Download Intermediate projects"),

            code(
                r"python .\download_projects.py --level intermediate --per-topic 5"
            ),

            h2("Download Advanced projects"),

            code(
                r"python .\download_projects.py --level advanced --per-topic 5"
            ),

            h2("Download Data Science projects"),

            code(
                r"python .\download_projects.py --level data --per-topic 5"
            ),

            h2("Download from all categories"),

            code(
                r"python .\download_projects.py --level all --per-topic 25 --max-total 200"
            ),

            body(
                "The <b>--max-total</b> option is a safety limit "
                "for the entire run. It prevents an accidentally "
                "large download."
            ),
        ]
    )

    # ========================================================
    # DOWNLOADER OPTIONS
    # ========================================================

    story.extend(
        [
            h2("Downloader options"),

            make_table(
                [
                    ["Command", "Meaning"],
                    [
                        "--level beginner",
                        "Search beginner-oriented projects.",
                    ],
                    [
                        "--level intermediate",
                        "Search intermediate projects.",
                    ],
                    [
                        "--level advanced",
                        "Search advanced projects.",
                    ],
                    [
                        "--level data",
                        "Search data-related projects.",
                    ],
                    [
                        "--level all",
                        "Use all supported search categories.",
                    ],
                    [
                        "--per-topic 5",
                        "Select up to 5 repositories per search topic.",
                    ],
                    [
                        "--max-total 200",
                        "Maximum total repositories for the run.",
                    ],
                    [
                        "--dry-run",
                        "Show the planned selection without cloning.",
                    ],
                ],
                [5.0 * cm, 11.9 * cm],
                "#E0F2F1",
            ),

            h2("A sensible progression"),

            code(
                "# 1. Preview\n"
                r"python .\download_projects.py --level beginner --per-topic 5 --dry-run"
                "\n\n"
                "# 2. Download a small batch\n"
                r"python .\download_projects.py --level beginner --per-topic 5"
                "\n\n"
                "# 3. Later expand\n"
                r"python .\download_projects.py --level all --per-topic 25 --max-total 200"
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 4. SORTING
    # ========================================================

    story.extend(
        [
            h1("4. Analyze and Sort the Projects"),

            body(
                "After downloading projects, the sorting system "
                "organizes them into the vault's learning levels."
            ),

            h2("Run the sorter"),

            code(r"python .\sort_projects.py"),

            body(
                "The sorter should organize repositories under "
                "the sorted-projects structure."
            ),

            code(
                "sorted-projects\\\n"
                "├── basic\\\n"
                "├── intermediate\\\n"
                "└── advanced\\"
            ),

            body(
                "The sorter also creates a sorting manifest. "
                "The manifest records where repositories came "
                "from and where they were placed."
            ),

            h2("Why the manifest matters"),

            body(
                "The sorting manifest is the record used by "
                "the undo-sort script. Do not delete it if you "
                "may need to reverse the sorting operation."
            ),

            h2("Undo the sorting"),

            code(r"python .\undo_sort.py"),

            body(
                "The undo script reads the sorting manifest and "
                "attempts to restore repositories to their "
                "original locations."
            ),

            body(
                "<b>Important:</b> the undo operation should be "
                "used when you specifically want to reverse the "
                "sorting. It is not part of the normal daily "
                "learning workflow."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 5. LEARNING SYSTEM
    # ========================================================

    story.extend(
        [
            h1("5. Create the Learning Layer"),

            body(
                "Once projects have been sorted, the Learning "
                "System creates a separate learning layer. "
                "It does not move or rename the source repositories."
            ),

            h2("Run the Learning System"),

            code(r"python .\learning_system.py"),

            body(
                "For each repository, the system can create "
                "learning material such as:"
            ),

            make_table(
                [
                    ["File", "Purpose"],
                    [
                        "STUDY_PLAN.md",
                        "A structured sequence for studying the repository.",
                    ],
                    [
                        "NOTES.md",
                        "Your technical notes and explanations.",
                    ],
                    [
                        "PROGRESS.md",
                        "Your learning status and completion checklist.",
                    ],
                    [
                        "metadata.csv",
                        "Project information and statistics.",
                    ],
                ],
                [5.0 * cm, 11.9 * cm],
                "#0B7285",
            ),

            body(
                "The learning material is intentionally separate "
                "from the downloaded source code. This means you "
                "can study and annotate without changing the "
                "original repository."
            ),

            h2("Open the dependency manager through the Learning System"),

            code(r"python .\learning_system.py --dependencies"),

            body(
                "This launches the Dependency Manager from the "
                "Learning System."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 6. DEPENDENCY MANAGER
    # ========================================================

    story.extend(
        [
            h1("6. Dependency Manager"),

            body(
                "The Dependency Manager handles Python environments "
                "for <b>Intermediate</b> and <b>Advanced</b> projects."
            ),

            body(
                "<b>Basic repositories are intentionally excluded "
                "from dependency management.</b>"
            ),

            h2("Open it directly"),

            code(r"python .\dependency_manager.py"),

            h2("The main menu"),

            make_table(
                [
                    ["Option", "Purpose"],
                    ["1", "Scan / analyze all repositories."],
                    ["2", "Install dependencies for all eligible repositories."],
                    ["3", "Set up one repository."],
                    ["4", "Set up selected repositories."],
                    ["5", "Check all environments."],
                    ["6", "Check one environment."],
                    ["7", "Repair one environment."],
                    ["8", "Repair all failed/missing environments."],
                    ["9", "Remove one .venv."],
                    ["10", "Remove selected .venvs."],
                    ["11", "Create dependency snapshots."],
                    ["12", "Export dependency report."],
                    ["13", "View installation history."],
                    ["14", "Show pip cache."],
                    ["15", "Clear pip cache."],
                    ["16", "Show .venv disk usage."],
                ],
                [2.0 * cm, 14.9 * cm],
            ),

            h2("Recommended first action"),

            body(
                "Start with option <b>1</b>. Scanning does not "
                "install anything."
            ),

            code("1"),

            body(
                "Review how many projects are Basic, Intermediate, "
                "and Advanced, which dependency files exist, and "
                "which environments are READY, BROKEN, or MISSING."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 7. SETUP ONE
    # ========================================================

    story.extend(
        [
            h1("7. Set Up One Repository"),

            body(
                "This is the safest way to begin executing a "
                "downloaded project."
            ),

            code(r"python .\dependency_manager.py"),

            body("Choose:"),

            code("3. Setup ONE repository"),

            body("Then select:"),

            code(
                "1. Intermediate\n"
                "or\n"
                "2. Advanced"
            ),

            body(
                "Choose the repository number from the list."
            ),

            h2("What happens?"),

            body(
                "If no environment exists, the manager asks for "
                "confirmation before creating a .venv. It then "
                "updates pip and installs dependencies from the "
                "detected dependency definition."
            ),

            h2("Typical dependency files"),

            make_table(
                [
                    ["File", "Typical handling"],
                    [
                        "requirements.txt",
                        "pip install -r requirements.txt",
                    ],
                    [
                        "requirements-dev.txt",
                        "pip installs the development requirements.",
                    ],
                    [
                        "pyproject.toml",
                        "pip installs the project.",
                    ],
                    [
                        "setup.py",
                        "pip installs the project.",
                    ],
                    [
                        "setup.cfg",
                        "pip installs the project.",
                    ],
                    [
                        "Pipfile",
                        "The manager installs pipenv for the project.",
                    ],
                ],
                [5.0 * cm, 11.9 * cm],
            ),

            h2("Important"),

            body(
                "Dependency installation can download packages "
                "from the internet and can consume significant "
                "disk space. Read the project first before installing "
                "large or unfamiliar projects."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 8. BATCH INSTALL
    # ========================================================

    story.extend(
        [
            h1("8. Install Dependencies for Many Projects"),

            body(
                "Use the Dependency Manager's batch options only "
                "after you understand what the repositories contain."
            ),

            h2("Install everything eligible"),

            code(r"python .\dependency_manager.py"),

            body("Choose:"),

            code(
                "2. Install dependencies for ALL repositories"
            ),

            body(
                "The manager will show how many repositories have "
                "detectable dependencies and ask for confirmation."
            ),

            h2("Setup selected repositories"),

            code(r"python .\dependency_manager.py"),

            body("Choose:"),

            code(
                "4. Setup SELECTED repositories"
            ),

            body(
                "Select the level first, then enter repository "
                "numbers separated by commas."
            ),

            code("1,4,7"),

            body("You can also enter:"),

            code("ALL"),

            body(
                "Use batch installation carefully. One project "
                "may require hundreds of megabytes or more, and "
                "each repository receives its own isolated environment."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 9. CHECK / REPAIR
    # ========================================================

    story.extend(
        [
            h1("9. Check and Repair Environments"),

            h2("Check everything"),

            code(r"python .\dependency_manager.py"),

            body("Choose:"),

            code("5. Check ALL environments"),

            body(
                "You will see statuses such as:"
            ),

            code(
                "READY\n"
                "BROKEN\n"
                "MISSING"
            ),

            h2("Check one"),

            code("6"),

            body(
                "Then select Intermediate or Advanced and choose "
                "the repository."
            ),

            h2("Repair one"),

            code("7"),

            body(
                "Use this when a particular project's environment "
                "is broken or its dependencies need to be reinstalled."
            ),

            h2("Repair all failed or missing environments"),

            code("8"),

            body(
                "This is a batch operation. Use it only when you "
                "are comfortable with the number of environments "
                "that will be created."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 10. REMOVE VENV
    # ========================================================

    story.extend(
        [
            h1("10. Removing .venv Environments"),

            body(
                "A .venv contains installed Python packages and "
                "can become large. Removing it does not remove "
                "the source repository."
            ),

            h2("Remove one"),

            code(r"python .\dependency_manager.py"),

            body("Choose:"),

            code("9. Remove ONE .venv"),

            h2("Remove selected environments"),

            code("10"),

            body(
                "Then select repositories such as:"
            ),

            code("1,3,8"),

            body(
                "The manager asks for confirmation before deleting "
                "the selected .venv folders."
            ),

            h2("Important distinction"),

            code(
                "Source repository = your downloaded project\n"
                ".venv = installed Python environment\n"
                "Learning folder = your notes and study material"
            ),

            body(
                "Deleting a .venv does <b>not</b> mean deleting "
                "the project. You can recreate the environment later."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 11. SNAPSHOTS AND REPORTS
    # ========================================================

    story.extend(
        [
            h1("11. Snapshots, Reports, and History"),

            h2("Create dependency snapshots"),

            code(r"python .\dependency_manager.py"),

            body("Choose:"),

            code("11"),

            body(
                "This creates pip-freeze snapshots for READY "
                "environments. These are useful for recording exactly "
                "which packages were installed."
            ),

            h2("Export a dependency report"),

            code("12"),

            body(
                "The report records repository, level, dependency "
                "definition, environment status, and path."
            ),

            h2("View installation history"),

            code("13"),

            body(
                "The history records actions such as installation, "
                "repair, environment creation, and removal."
            ),

            h2("Show .venv disk usage"),

            code("16"),

            body(
                "Use this when you want to understand which projects "
                "are consuming the most storage."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 12. LEARNING ROUTINE
    # ========================================================

    story.extend(
        [
            h1("12. How to Study Each Project"),

            body(
                "Do not attempt to understand an entire repository "
                "in one sitting. Use a repeatable process."
            ),

            make_table(
                [
                    ["Step", "What to do"],
                    [
                        "1",
                        "Read the README and determine what the project does.",
                    ],
                    [
                        "2",
                        "Inspect the directory structure.",
                    ],
                    [
                        "3",
                        "Find the entry point such as main.py, app.py, "
                        "__main__.py, or the package command.",
                    ],
                    [
                        "4",
                        "Trace one feature from input to output.",
                    ],
                    [
                        "5",
                        "Identify important functions, classes, modules, "
                        "and external dependencies.",
                    ],
                    [
                        "6",
                        "Run tests if they exist.",
                    ],
                    [
                        "7",
                        "Make one small change.",
                    ],
                    [
                        "8",
                        "Observe the result and diagnose any error.",
                    ],
                    [
                        "9",
                        "Write down what you learned.",
                    ],
                    [
                        "10",
                        "Rebuild a small part from memory.",
                    ],
                ],
                [1.7 * cm, 15.2 * cm],
            ),

            h2("The objective"),

            body(
                "The goal is not to copy repositories. The goal "
                "is to use real projects as study material so that "
                "you gradually learn how real Python applications "
                "are structured."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 13. LEARNING FILES
    # ========================================================

    story.extend(
        [
            h1("13. Use the Learning Files"),

            h2("STUDY_PLAN.md"),

            body(
                "Follow this file when starting a repository. "
                "It gives you a sequence from orientation through "
                "rebuilding."
            ),

            h2("NOTES.md"),

            body(
                "Write technical explanations here. Record "
                "functions, classes, important files, concepts, "
                "questions, experiments, and your own explanation."
            ),

            h2("PROGRESS.md"),

            body(
                "Track whether you are Not Started, Studying, "
                "Experimenting, Rebuilding, or Completed."
            ),

            h2("learning-log.md"),

            body(
                "Use your general learning log to record what "
                "you built, what confused you, bugs you encountered, "
                "what caused them, and your next smallest step."
            ),

            h2("A useful note format"),

            code(
                "Project:\n"
                "What does it do?\n\n"
                "Concept learned:\n\n"
                "Important file:\n\n"
                "Important function/class:\n\n"
                "What I understand:\n\n"
                "What I don't understand:\n\n"
                "Bug encountered:\n\n"
                "Cause:\n\n"
                "What I changed:\n\n"
                "Next step:"
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 14. BASIC VS INTERMEDIATE VS ADVANCED
    # ========================================================

    story.extend(
        [
            h1("14. Understanding the Three Levels"),

            make_table(
                [
                    [
                        "Level",
                        "Main focus",
                        "Dependency management",
                    ],
                    [
                        "Basic",
                        "Python fundamentals, functions, modules, "
                        "files, control flow, and problem solving.",
                        "Excluded",
                    ],
                    [
                        "Intermediate",
                        "Applications, APIs, testing, automation, "
                        "databases, and larger codebases.",
                        "Eligible",
                    ],
                    [
                        "Advanced",
                        "Complex architecture, AI, machine learning, "
                        "async systems, distributed systems, production code.",
                        "Eligible",
                    ],
                ],
                [2.8 * cm, 9.0 * cm, 5.1 * cm],
            ),

            h2("Important rule"),

            body(
                "The dependency manager deliberately excludes "
                "<b>Basic</b> repositories. Do not treat this as "
                "an error. Basic projects are intended to remain "
                "simple."
            ),

            h2("Recommended learning progression"),

            code(
                "Basic\n"
                "  ↓\n"
                "Intermediate\n"
                "  ↓\n"
                "Advanced"
            ),

            body(
                "You can study projects from different levels, "
                "but your ability to understand them should grow "
                "with the progression."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 15. SAFETY
    # ========================================================

    story.extend(
        [
            h1("15. Safety Rules"),

            body(
                "<b>Downloaded source code should be treated as "
                "untrusted until inspected.</b>"
            ),

            make_table(
                [
                    ["Rule", "Why"],
                    [
                        "Inspect before running.",
                        "A repository can contain arbitrary code.",
                    ],
                    [
                        "Read requirements first.",
                        "Dependencies can execute installation hooks "
                        "or introduce security risks.",
                    ],
                    [
                        "Do not paste secrets into projects.",
                        "Avoid exposing API keys, passwords, tokens, "
                        "or credentials.",
                    ],
                    [
                        "Use isolated .venv environments.",
                        "Keeps project packages separated.",
                    ],
                    [
                        "Be careful with setup scripts.",
                        "Scripts can execute commands on your computer.",
                    ],
                    [
                        "Be careful with Docker files.",
                        "Containers may still interact with the host "
                        "or network depending on configuration.",
                    ],
                    [
                        "Inspect network calls.",
                        "Understand where project data is being sent.",
                    ],
                ],
                [5.0 * cm, 11.9 * cm],
            ),

            h2("Never confuse isolation with complete security"),

            body(
                "A virtual environment isolates Python packages. "
                "It does not make malicious code automatically safe."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 16. TROUBLESHOOTING
    # ========================================================

    story.extend(
        [
            h1("16. Troubleshooting"),

            h2("PowerShell says Python is not recognized"),

            code("python --version"),

            body(
                "If this fails, Python is either not installed "
                "or is not available through PATH. Verify your "
                "Python installation."
            ),

            h2("PowerShell says the script cannot be found"),

            body(
                "Check your current folder:"
            ),

            code(
                "pwd\n"
                "dir"
            ),

            body(
                "Then move to the vault:"
            ),

            code(
                r"cd C:\Users\muham\OneDrive\Documents\apps\python-practice-vault"
            ),

            h2("Downloader cannot search GitHub"),

            body(
                "Check internet access and run the downloader again. "
                "GitHub can impose limits on unauthenticated searches."
            ),

            h2("A dependency installation fails"),

            body(
                "Do not immediately delete the project. First read "
                "the error. Determine whether the problem is a missing "
                "compiler, incompatible Python version, conflicting "
                "package versions, or an unavailable dependency."
            ),

            h2("A .venv is BROKEN"),

            body(
                "Use the repair function from the Dependency Manager."
            ),

            code(
                r"python .\dependency_manager.py"
                "\n7"
            ),

            h2("You need to free disk space"),

            body(
                "Check environment usage:"
            ),

            code(
                r"python .\dependency_manager.py"
                "\n16"
            ),

            body(
                "You can remove unnecessary environments using "
                "option 9 or 10."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 17. COMPLETE COMMAND CHEATSHEET
    # ========================================================

    story.extend(
        [
            h1("17. PowerShell Command Cheatsheet"),

            body(
                "These are the commands you will use most often."
            ),

            code(
                "# Enter the vault\n"
                r"cd C:\Users\muham\OneDrive\Documents\apps\python-practice-vault"
                "\n\n"
                "# Check Python\n"
                "python --version\n\n"
                "# Check Git\n"
                "git --version\n\n"
                "# List files\n"
                "dir\n\n"
                "# Download beginner projects\n"
                r"python .\download_projects.py --level beginner --per-topic 5"
                "\n\n"
                "# Preview a download\n"
                r"python .\download_projects.py --level beginner --per-topic 5 --dry-run"
                "\n\n"
                "# Download all categories with a cap\n"
                r"python .\download_projects.py --level all --per-topic 25 --max-total 200"
                "\n\n"
                "# Sort projects\n"
                r"python .\sort_projects.py"
                "\n\n"
                "# Undo sorting\n"
                r"python .\undo_sort.py"
                "\n\n"
                "# Create learning layer\n"
                r"python .\learning_system.py"
                "\n\n"
                "# Open dependency manager\n"
                r"python .\dependency_manager.py"
                "\n\n"
                "# Open dependency manager through learning system\n"
                r"python .\learning_system.py --dependencies"
                "\n\n"
                "# Scan dependency repositories without installing\n"
                r"python .\dependency_manager.py --scan"
            ),

            body(
                "The last command is especially useful when you "
                "only want to inspect the current state."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 18. RECOMMENDED COMPLETE WORKFLOW
    # ========================================================

    story.extend(
        [
            h1("18. Your Complete Workflow"),

            body(
                "When starting from a fresh batch of downloaded "
                "projects, use this order."
            ),

            make_table(
                [
                    ["Stage", "Command / Action", "Purpose"],
                    [
                        "1",
                        r"cd ...\python-practice-vault",
                        "Enter the vault.",
                    ],
                    [
                        "2",
                        "python --version",
                        "Confirm Python.",
                    ],
                    [
                        "3",
                        r"python .\download_projects.py ...",
                        "Download study material.",
                    ],
                    [
                        "4",
                        r"python .\sort_projects.py",
                        "Organize repositories.",
                    ],
                    [
                        "5",
                        r"python .\learning_system.py",
                        "Create learning material.",
                    ],
                    [
                        "6",
                        r"python .\dependency_manager.py",
                        "Inspect environments.",
                    ],
                    [
                        "7",
                        "Option 3",
                        "Set up one repository.",
                    ],
                    [
                        "8",
                        "Open STUDY_PLAN.md",
                        "Begin studying.",
                    ],
                    [
                        "9",
                        "Edit NOTES.md",
                        "Record understanding.",
                    ],
                    [
                        "10",
                        "Edit PROGRESS.md",
                        "Track completion.",
                    ],
                ],
                [1.3 * cm, 7.0 * cm, 9.0 * cm],
            ),

            h2("Do not rush to batch installation"),

            body(
                "The safest learning workflow is to first download "
                "a small number of repositories, inspect them, choose "
                "one, create its environment, and study it properly. "
                "Once the system is working reliably, increase the "
                "number of repositories."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 19. FIRST SESSION
    # ========================================================

    story.extend(
        [
            h1("19. Your First Session"),

            body(
                "If you are starting today, do not try to use every "
                "feature at once."
            ),

            code(
                "# 1. Enter the vault\n"
                r"cd C:\Users\muham\OneDrive\Documents\apps\python-practice-vault"
                "\n\n"
                "# 2. Check Python\n"
                "python --version\n\n"
                "# 3. Preview beginner projects\n"
                r"python .\download_projects.py --level beginner --per-topic 5 --dry-run"
                "\n\n"
                "# 4. Download the batch\n"
                r"python .\download_projects.py --level beginner --per-topic 5"
                "\n\n"
                "# 5. Sort the projects\n"
                r"python .\sort_projects.py"
                "\n\n"
                "# 6. Create learning files\n"
                r"python .\learning_system.py"
                "\n\n"
                "# 7. Open the dependency manager\n"
                r"python .\dependency_manager.py"
                "\n\n"
                "# 8. Scan first\n"
                "1"
            ),

            body(
                "Then choose one repository rather than trying "
                "to execute everything."
            ),

            h2("Study it like this"),

            code(
                "README\n"
                "  ↓\n"
                "Project structure\n"
                "  ↓\n"
                "Entry point\n"
                "  ↓\n"
                "One feature\n"
                "  ↓\n"
                "Dependencies\n"
                "  ↓\n"
                "Run safely\n"
                "  ↓\n"
                "Modify\n"
                "  ↓\n"
                "Explain\n"
                "  ↓\n"
                "Rebuild"
            ),

            body(
                "That cycle is more valuable than simply collecting "
                "large numbers of repositories."
            ),

            PageBreak(),
        ]
    )

    # ========================================================
    # 20. QUICK REFERENCE
    # ========================================================

    story.extend(
        [
            h1("20. Quick Reference"),

            make_table(
                [
                    ["I want to...", "Use this"],
                    [
                        "Download projects",
                        r"python .\download_projects.py ...",
                    ],
                    [
                        "Preview downloads",
                        "Add --dry-run",
                    ],
                    [
                        "Sort projects",
                        r"python .\sort_projects.py",
                    ],
                    [
                        "Undo sorting",
                        r"python .\undo_sort.py",
                    ],
                    [
                        "Create study material",
                        r"python .\learning_system.py",
                    ],
                    [
                        "Manage dependencies",
                        r"python .\dependency_manager.py",
                    ],
                    [
                        "Scan without installing",
                        r"python .\dependency_manager.py --scan",
                    ],
                    [
                        "Set up one repository",
                        "Dependency Manager → 3",
                    ],
                    [
                        "Set up several",
                        "Dependency Manager → 4",
                    ],
                    [
                        "Check environments",
                        "Dependency Manager → 5",
                    ],
                    [
                        "Repair environment",
                        "Dependency Manager → 7 or 8",
                    ],
                    [
                        "Remove .venv",
                        "Dependency Manager → 9 or 10",
                    ],
                    [
                        "See disk usage",
                        "Dependency Manager → 16",
                    ],
                    [
                        "Study",
                        "STUDY_PLAN.md",
                    ],
                    [
                        "Take notes",
                        "NOTES.md",
                    ],
                    [
                        "Track progress",
                        "PROGRESS.md",
                    ],
                ],
                [7.0 * cm, 10.3 * cm],
            ),

            Spacer(1, 15),

            h1("The Core Principle"),

            body(
                "<b>Download less. Understand more.</b>"
            ),

            body(
                "The purpose of the Python Practice Vault is not "
                "to accumulate repositories. The repositories are "
                "raw learning material. The real progress happens "
                "when you read the code, run it safely, modify it, "
                "debug it, explain it, and eventually rebuild parts "
                "of it yourself."
            ),

            Spacer(1, 10),

            body(
                "Use the vault as a progression:"
            ),

            code(
                "Learn\n"
                "  ↓\n"
                "Practice\n"
                "  ↓\n"
                "Study real code\n"
                "  ↓\n"
                "Experiment\n"
                "  ↓\n"
                "Debug\n"
                "  ↓\n"
                "Rebuild\n"
                "  ↓\n"
                "Understand"
            ),

            Spacer(1, 15),

            small(
                "Python Practice Vault — User Guide"
            ),
        ]
    )

    doc.build(
        story,
        onFirstPage=footer,
        onLaterPages=footer,
    )


# ============================================================
# MAIN
# ============================================================

def main():
    build_document()

    print()
    print("=" * 60)
    print("PYTHON PRACTICE VAULT USER GUIDE")
    print("=" * 60)
    print()
    print("Created:")
    print(OUTPUT)
    print()


if __name__ == "__main__":
    main()