from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "Python-Practice-Vault-Guide.pdf"


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#D7DFE9"))
    canvas.line(1.7 * cm, 1.35 * cm, A4[0] - 1.7 * cm, 1.35 * cm)
    canvas.setFillColor(colors.HexColor("#667085"))
    canvas.setFont("Helvetica", 8)
    canvas.drawString(1.7 * cm, 0.9 * cm, "Python Practice Vault")
    canvas.drawRightString(A4[0] - 1.7 * cm, 0.9 * cm, f"Page {doc.page}")
    canvas.restoreState()


def code(text):
    return Paragraph(text.replace(" ", "&nbsp;").replace("\n", "<br/>"), styles["VaultCode"])


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="TitleCustom", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=25, leading=30, textColor=colors.HexColor("#102A43"), alignment=TA_CENTER, spaceAfter=10))
styles.add(ParagraphStyle(name="Subtitle", parent=styles["BodyText"], fontSize=11.5, leading=16, textColor=colors.HexColor("#52606D"), alignment=TA_CENTER, spaceAfter=24))
styles.add(ParagraphStyle(name="H1Custom", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=16, leading=20, textColor=colors.HexColor("#0B7285"), spaceBefore=12, spaceAfter=8))
styles.add(ParagraphStyle(name="H2Custom", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11.5, leading=15, textColor=colors.HexColor("#102A43"), spaceBefore=8, spaceAfter=4))
styles.add(ParagraphStyle(name="BodyCustom", parent=styles["BodyText"], fontSize=10.2, leading=14.5, textColor=colors.HexColor("#243B53"), spaceAfter=7))
styles.add(ParagraphStyle(name="VaultCode", parent=styles["Code"], fontName="Courier", fontSize=8.7, leading=12, textColor=colors.HexColor("#102A43"), backColor=colors.HexColor("#EEF4F8"), borderColor=colors.HexColor("#D5E2EA"), borderWidth=0.5, borderPadding=7, spaceBefore=4, spaceAfter=10))


def main():
    doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4, rightMargin=1.7 * cm, leftMargin=1.7 * cm, topMargin=1.55 * cm, bottomMargin=1.8 * cm)
    story = [Spacer(1, 1.5 * cm), Paragraph("How to Use Your Python Practice Vault", styles["TitleCustom"]), Paragraph("A clear route from first Python programs to real-world projects", styles["Subtitle"])]
    story += [Paragraph("What is in this folder?", styles["H1Custom"])]
    rows = [["File", "Use it for"], ["README.md", "Quick start, downloader commands, and safety rules."], ["CURRICULUM.md", "Your lessons, project ideas, milestones, and weekly rhythm."], ["download_projects.py", "Finding and shallow-cloning public GitHub projects to study."], ["learning-log.md", "Recording what you built, bugs you solved, and the next step."]]
    table = Table(rows, colWidths=[4.25 * cm, 12.65 * cm], repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B7285")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTNAME", (0, 1), (-1, -1), "Helvetica"), ("FONTSIZE", (0, 0), (-1, -1), 9.5), ("LEADING", (0, 0), (-1, -1), 13), ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#243B53")), ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7FAFC")), ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D7DFE9")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    story += [table, Spacer(1, 10), Paragraph("1. Prepare your computer", styles["H1Custom"]), Paragraph("Install Python 3.12 or newer and Git. Then open PowerShell and move into the vault folder:", styles["BodyCustom"]), code("cd C:\\Users\\muham\\OneDrive\\Documents\\apps\\python-practice-vault\npython --version\ngit --version"), Paragraph("If both version commands show a version number, you are ready.", styles["BodyCustom"]), Paragraph("2. Follow the course in order", styles["H1Custom"]), Paragraph("Open CURRICULUM.md and begin at Foundations. Work through its exercises and checkpoint before moving on. The goal is not to finish quickly - it is to write small programs yourself, understand them, and improve them.", styles["BodyCustom"]), Paragraph("Use this weekly pattern:", styles["H2Custom"]), Paragraph("Days 1-2: learn one topic and complete small exercises. Day 3: build one feature. Day 4: read a related open-source project. Day 5: test and refactor. Weekend: finish or extend your module project.", styles["BodyCustom"]), Paragraph("3. Download real projects", styles["H1Custom"]), Paragraph("Start with a small beginner batch. This creates a projects folder and a projects-manifest.csv file that records each repository, license, URL, and clone result.", styles["BodyCustom"]), code("python .\\download_projects.py --level beginner --per-topic 5"), Paragraph("When the first batch looks manageable, use a bigger but still practical selection:", styles["BodyCustom"]), code("python .\\download_projects.py --level all --per-topic 25 --max-total 200"), Paragraph("Useful options", styles["H2Custom"])]
    option_rows = [["Option", "Meaning"], ["--level beginner", "Only beginner-oriented searches. Other choices: intermediate, advanced, data, all."], ["--per-topic 5", "How many repositories to choose from every search query."], ["--max-total 200", "Safety cap for the entire run."], ["--dry-run", "See what would be selected without cloning anything."]]
    opts = Table(option_rows, colWidths=[4.25 * cm, 12.65 * cm], repeatRows=1)
    opts.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#E0F2F1")), ("TEXTCOLOR", (0,0), (-1,0), colors.HexColor("#102A43")), ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"), ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#D7DFE9")), ("BACKGROUND", (0,1), (-1,-1), colors.white), ("FONTSIZE", (0,0), (-1,-1), 9.3), ("LEADING", (0,0), (-1,-1), 12.5), ("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING", (0,0), (-1,-1), 7), ("RIGHTPADDING", (0,0), (-1,-1), 7), ("TOPPADDING", (0,0), (-1,-1), 6), ("BOTTOMPADDING", (0,0), (-1,-1), 6)]))
    story += [PageBreak(), Paragraph("Useful options", styles["H1Custom"]), opts, Paragraph("4. Study each downloaded project", styles["H1Custom"]), Paragraph("Do not try to understand a whole repository in one sitting. Use this repeatable routine:", styles["BodyCustom"])]
    steps = [["1", "Read the README. Identify what the project does and how it is structured."], ["2", "Find the entry point: often main.py, app.py, a package __main__.py, or a command in pyproject.toml."], ["3", "Trace one feature from input to output. Draw a small map in your learning log."], ["4", "Run the tests, if provided. Do not install or run unfamiliar scripts until you have inspected them."], ["5", "Make one small safe change, add a test, and explain the result in your own words."], ["6", "Rebuild a tiny part from memory in your own practice project."]]
    step_table = Table(steps, colWidths=[1.05*cm, 15.85*cm])
    step_table.setStyle(TableStyle([("BACKGROUND", (0,0), (0,-1), colors.HexColor("#0B7285")), ("TEXTCOLOR", (0,0), (0,-1), colors.white), ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"), ("BACKGROUND", (1,0), (1,-1), colors.HexColor("#F7FAFC")), ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#D7DFE9")), ("FONTSIZE", (0,0), (-1,-1), 9.5), ("LEADING", (0,0), (-1,-1), 13), ("VALIGN", (0,0), (-1,-1), "TOP"), ("ALIGN", (0,0), (0,-1), "CENTER"), ("LEFTPADDING", (0,0), (-1,-1), 7), ("RIGHTPADDING", (0,0), (-1,-1), 7), ("TOPPADDING", (0,0), (-1,-1), 6), ("BOTTOMPADDING", (0,0), (-1,-1), 6)]))
    story += [step_table, Paragraph("5. Keep a learning log", styles["H1Custom"]), Paragraph("Open learning-log.md after every session. Write what you built, what confused you, one bug and its cause, and the next smallest step. This turns mistakes into a personal reference guide.", styles["BodyCustom"]), Paragraph("6. Safety and troubleshooting", styles["H1Custom"]), Paragraph("Downloaded code is untrusted. Never paste secrets into it. Inspect requirements, setup scripts, Docker files, and network calls before running them. Use a fresh virtual environment for each project when you start executing code.", styles["BodyCustom"]), code("python -m venv .venv\n.\\.venv\\Scripts\\Activate.ps1"), Paragraph("If the downloader says GitHub search failed, confirm that you have internet access and run it again. GitHub limits unauthenticated searches; if you download many projects, set a personal GITHUB_TOKEN environment variable. The downloader does not save the token.", styles["BodyCustom"]), Paragraph("Your first session", styles["H1Custom"]), Paragraph("Read Foundations in CURRICULUM.md. Build the temperature converter or number guessing game yourself. Then run a small beginner download, choose one repository, and use the six-step study routine. Keep your first session focused: one concept, one small program, one short note.", styles["BodyCustom"])]
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(OUTPUT)


if __name__ == "__main__":
    main()
