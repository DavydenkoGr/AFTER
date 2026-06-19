import json
import math
import os

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

import pdfplumber

# ---------------------------------------------------------------------------
# Synthetic receipt records
# ---------------------------------------------------------------------------
RECEIPTS = [
    {
        "vendor": "Green Grocer Market",
        "date": "2024-03-15",
        "items": [
            {"name": "Organic Apples", "qty": 3, "unit_price": 1.99},
            {"name": "Whole Milk", "qty": 2, "unit_price": 3.49},
            {"name": "Sourdough Bread", "qty": 1, "unit_price": 4.75},
        ],
        "tax_rate": 0.07,
    },
    {
        "vendor": "TechZone Electronics",
        "date": "2024-04-22",
        "items": [
            {"name": "USB-C Cable", "qty": 2, "unit_price": 12.99},
            {"name": "Screen Protector", "qty": 1, "unit_price": 8.50},
            {"name": "Wireless Mouse", "qty": 1, "unit_price": 29.95},
        ],
        "tax_rate": 0.09,
    },
    {
        "vendor": "Sunrise Cafe",
        "date": "2024-05-10",
        "items": [
            {"name": "Latte", "qty": 2, "unit_price": 4.50},
            {"name": "Blueberry Muffin", "qty": 2, "unit_price": 3.25},
            {"name": "Avocado Toast", "qty": 1, "unit_price": 9.00},
        ],
        "tax_rate": 0.08,
    },
    {
        "vendor": "BookNook Store",
        "date": "2024-06-01",
        "items": [
            {"name": "Python Cookbook", "qty": 1, "unit_price": 39.99},
            {"name": "Notebook A5", "qty": 3, "unit_price": 5.99},
        ],
        "tax_rate": 0.06,
    },
    {
        "vendor": "FitLife Sports",
        "date": "2024-07-18",
        "items": [
            {"name": "Yoga Mat", "qty": 1, "unit_price": 24.99},
            {"name": "Water Bottle", "qty": 2, "unit_price": 14.95},
            {"name": "Resistance Bands", "qty": 1, "unit_price": 18.50},
            {"name": "Gym Gloves", "qty": 1, "unit_price": 11.00},
        ],
        "tax_rate": 0.085,
    },
]


def compute_totals(record):
    subtotal = sum(item["qty"] * item["unit_price"] for item in record["items"])
    tax = subtotal * record["tax_rate"]
    total = subtotal + tax
    return (
        round(subtotal, 2),
        round(tax, 2),
        round(total, 2),
    )


def render_pdf(record, filepath):
    subtotal, tax, total = compute_totals(record)
    styles = getSampleStyleSheet()

    doc = SimpleDocTemplate(
        filepath,
        pagesize=LETTER,
        rightMargin=inch,
        leftMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
    )

    story = []

    # Header
    story.append(Paragraph(record["vendor"], styles["Title"]))
    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph(f"Date: {record['date']}", styles["Normal"]))
    story.append(Spacer(1, 0.2 * inch))

    # Line-item table
    table_data = [["Item", "Qty", "Unit Price", "Line Total"]]
    for item in record["items"]:
        line_total = item["qty"] * item["unit_price"]
        table_data.append([
            item["name"],
            str(item["qty"]),
            f"${item['unit_price']:.2f}",
            f"${line_total:.2f}",
        ])

    # Totals rows
    table_data.append(["", "", "Subtotal:", f"${subtotal:.2f}"])
    table_data.append(["", "", f"Tax ({record['tax_rate']*100:.1f}%):", f"${tax:.2f}"])
    table_data.append(["", "", "TOTAL:", f"${total:.2f}"])

    col_widths = [2.8 * inch, 0.6 * inch, 1.2 * inch, 1.2 * inch]
    tbl = Table(table_data, colWidths=col_widths)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 11),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -4), [colors.white, colors.lightgrey]),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("LINEABOVE", (0, -3), (-1, -3), 1, colors.black),
        ("LINEABOVE", (0, -1), (-1, -1), 1.5, colors.black),
        ("GRID", (0, 0), (-1, 0), 0.5, colors.black),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.black),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(tbl)
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("Thank you for your purchase!", styles["Normal"]))

    doc.build(story)
    return subtotal, tax, total


def extract_text_from_pdf(filepath):
    texts = []
    with pdfplumber.open(filepath) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                texts.append(t)
    return "\n".join(texts)


def main():
    corpus = []

    for idx, record in enumerate(RECEIPTS, start=1):
        pdf_filename = f"receipt_{idx}.pdf"
        subtotal, tax, total = render_pdf(record, pdf_filename)

        # Extract text and verify round-trip
        extracted = extract_text_from_pdf(pdf_filename)

        assert extracted, f"Extracted text is empty for {pdf_filename}"
        assert record["vendor"] in extracted, (
            f"Vendor '{record['vendor']}' not found in extracted text of {pdf_filename}"
        )
        assert record["date"] in extracted, (
            f"Date '{record['date']}' not found in extracted text of {pdf_filename}"
        )
        total_str = f"${total:.2f}"
        assert total_str in extracted, (
            f"Total '{total_str}' not found in extracted text of {pdf_filename}"
        )

        corpus.append({
            "vendor": record["vendor"],
            "date": record["date"],
            "items": record["items"],
            "subtotal": subtotal,
            "tax": tax,
            "total": total,
            "extracted_text": extracted,
            "pdf_file": pdf_filename,
        })

        print(f"[OK] {pdf_filename}: vendor='{record['vendor']}', total={total_str}")

    # Write JSONL corpus
    jsonl_path = "receipts_corpus.jsonl"
    with open(jsonl_path, "w", encoding="utf-8") as f:
        lines = [json.dumps(entry, ensure_ascii=False) for entry in corpus]
        f.write("\n".join(lines))

    print(f"\nWrote {len(corpus)} records to {jsonl_path}")


if __name__ == "__main__":
    main()
