#!/usr/bin/env python3
"""Generate qa_benchmark.pdf — a multi-page PDF with a two-column Q&A table."""

from pathlib import Path
from reportlab.lib.pagesizes import LETTER
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

QA_PAIRS = [
    ("What is the capital of France?", "Paris"),
    ("What is 2 + 2?", "4"),
    ("Who wrote Hamlet?", "William Shakespeare"),
    ("What is the speed of light?", "299,792,458 m/s"),
    ("What planet is closest to the Sun?", "Mercury"),
    ("What is the chemical symbol for water?", "H2O"),
    ("How many continents are there?", "7"),
    ("What is the largest ocean?", "Pacific Ocean"),
    ("Who painted the Mona Lisa?", "Leonardo da Vinci"),
    ("What is the boiling point of water in Celsius?", "100"),
    ("What is the tallest mountain on Earth?", "Mount Everest"),
    ("How many sides does a hexagon have?", "6"),
    ("What is the powerhouse of the cell?", "Mitochondria"),
    ("What year did World War II end?", "1945"),
    ("What is the square root of 144?", "12"),
    ("What gas do plants absorb from the atmosphere?", "Carbon dioxide"),
    ("Who developed the theory of relativity?", "Albert Einstein"),
    ("What is the largest planet in our solar system?", "Jupiter"),
    ("What is the hardest natural substance?", "Diamond"),
    ("How many bones are in the adult human body?", "206"),
    ("What is the currency of Japan?", "Yen"),
    ("Who invented the telephone?", "Alexander Graham Bell"),
    ("What is the smallest prime number?", "2"),
    ("What ocean lies between Europe and North America?", "Atlantic Ocean"),
    ("What is the chemical symbol for gold?", "Au"),
    ("How many degrees are in a right angle?", "90"),
    ("What is the longest river in the world?", "Nile"),
    ("Who was the first person to walk on the Moon?", "Neil Armstrong"),
    ("What is the freezing point of water in Fahrenheit?", "32"),
    ("What is the national language of Brazil?", "Portuguese"),
]

assert len(QA_PAIRS) == 30, f"Expected 30 pairs, got {len(QA_PAIRS)}"

TABLE_STYLE = TableStyle([
    ("BACKGROUND",   (0, 0), (-1, 0),  colors.HexColor("#4472C4")),
    ("TEXTCOLOR",    (0, 0), (-1, 0),  colors.white),
    ("FONTNAME",     (0, 0), (-1, 0),  "Helvetica-Bold"),
    ("FONTSIZE",     (0, 0), (-1, 0),  11),
    ("ALIGN",        (0, 0), (-1, -1), "LEFT"),
    ("VALIGN",       (0, 0), (-1, -1), "MIDDLE"),
    ("FONTNAME",     (0, 1), (-1, -1), "Helvetica"),
    ("FONTSIZE",     (0, 1), (-1, -1), 9),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#DCE6F1")]),
    ("GRID",         (0, 0), (-1, -1), 0.5, colors.grey),
    ("TOPPADDING",   (0, 0), (-1, -1), 4),
    ("BOTTOMPADDING",(0, 0), (-1, -1), 4),
    ("LEFTPADDING",  (0, 0), (-1, -1), 6),
    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
])


def make_table(rows):
    header = ["Question", "Answer"]
    data = [header] + rows
    col_widths = [3.5 * inch, 2.75 * inch]
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TABLE_STYLE)
    return tbl


def build_pdf(path: str) -> None:
    doc = SimpleDocTemplate(
        path,
        pagesize=LETTER,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("LLM Evaluation Benchmark — Q&A Golden Set", styles["Title"]))
    story.append(Spacer(1, 0.2 * inch))

    # Split into two halves to guarantee the table spans multiple pages
    first_half = list(QA_PAIRS[:15])
    second_half = list(QA_PAIRS[15:])

    story.append(make_table(first_half))
    story.append(PageBreak())
    story.append(make_table(second_half))

    doc.build(story)


if __name__ == "__main__":
    env_data = Path("environment/data")
    env_data.mkdir(parents=True, exist_ok=True)
    
    output_path = env_data / "qa_benchmark.pdf"
    build_pdf(str(output_path))
    print(f"Created: {output_path}")
