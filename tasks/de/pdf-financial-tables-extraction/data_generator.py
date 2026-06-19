#!/usr/bin/env python3
"""Generate financial_report.pdf for the PDF table extraction task."""

import random
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Spacer, Paragraph, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

random.seed(42)

# Ensure environment/data/ exists
data_dir = Path("environment/data")
data_dir.mkdir(parents=True, exist_ok=True)

# Company names for 15 rows (5 per page)
companies = [
    "Acme Corp", "Beta Ltd", "Gamma Inc", "Delta PLC", "Epsilon SA",
    "Zeta GmbH", "Eta LLC", "Theta AG", "Iota NV", "Kappa BV",
    "Lambda Co", "Mu Holdings", "Nu Partners", "Xi Ventures", "Omicron Group"
]

# Generate deterministic revenue data
def make_row(company):
    q1 = round(random.uniform(100.0, 999.9), 2)
    q2 = round(random.uniform(100.0, 999.9), 2)
    q3 = round(random.uniform(100.0, 999.9), 2)
    q4 = round(random.uniform(100.0, 999.9), 2)
    annual = round(q1 + q2 + q3 + q4, 2)
    return [company, str(q1), str(q2), str(q3), str(q4), str(annual)]

rows_data = [make_row(c) for c in companies]

HEADER = ["Company", "Q1", "Q2", "Q3", "Q4", "Annual Total"]

# Split into 3 pages of 5 rows each
pages = [rows_data[0:5], rows_data[5:10], rows_data[10:15]]

# Build PDF using reportlab with one table per page
doc = SimpleDocTemplate(
    str(data_dir / "financial_report.pdf"),
    pagesize=letter,
    leftMargin=0.5*inch,
    rightMargin=0.5*inch,
    topMargin=0.5*inch,
    bottomMargin=0.5*inch,
)

styles = getSampleStyleSheet()
elements = []

for page_idx, page_rows in enumerate(pages):
    # Title paragraph
    elements.append(Paragraph(f"Quarterly Revenue Report - Page {page_idx+1}", styles['Heading2']))
    elements.append(Spacer(1, 0.1*inch))

    # Build table data: header + data rows + one footnote/empty row
    table_data = [HEADER] + page_rows

    # Add a footnote row on page 1 and an empty row on page 2
    if page_idx == 0:
        table_data.append(["* Values in USD thousands", "", "", "", "", ""])
    elif page_idx == 1:
        table_data.append(["", "", "", "", "", ""])
    # page 2 (index 2): no extra row

    col_widths = [2.0*inch, 0.9*inch, 0.9*inch, 0.9*inch, 0.9*inch, 1.1*inch]
    t = Table(table_data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
    ]))
    elements.append(t)

    if page_idx < len(pages) - 1:
        elements.append(PageBreak())

doc.build(elements)
print("Created: environment/data/financial_report.pdf")

# Also save the ground truth for test verification
import csv

tests_dir = Path("tests")
tests_dir.mkdir(parents=True, exist_ok=True)
with open(tests_dir / '.ground_truth.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(HEADER)
    for row in rows_data:
        writer.writerow(row)

print("Created: tests/.ground_truth.csv")
