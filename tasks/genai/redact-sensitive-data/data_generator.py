#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

import json
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

# Create data directory
data_dir = Path('environment/data')
data_dir.mkdir(parents=True, exist_ok=True)

# Define sensitive strings to embed
sensitive_strings = [
    "Alice Johnson",
    "bob.smith@example.com",
    "ID-2024-5678"
]

# Generate PDF with sensitive content
pdf_path = data_dir / 'sensitive.pdf'
c = canvas.Canvas(str(pdf_path), pagesize=letter)
width, height = letter

# Page 1
c.setFont("Helvetica", 12)
c.drawString(100, height - 100, "Confidential Report")
c.setFont("Helvetica", 10)
c.drawString(100, height - 150, f"Author: {sensitive_strings[0]}")
c.drawString(100, height - 180, f"Contact: {sensitive_strings[1]}")
c.drawString(100, height - 210, f"Reference: {sensitive_strings[2]}")
c.drawString(100, height - 240, "This document contains sensitive information.")
c.drawString(100, height - 270, f"Please contact {sensitive_strings[0]} for details.")

# Page 2
c.showPage()
c.setFont("Helvetica", 12)
c.drawString(100, height - 100, "Additional Information")
c.setFont("Helvetica", 10)
c.drawString(100, height - 150, f"Assigned to: {sensitive_strings[0]}")
c.drawString(100, height - 180, f"Email: {sensitive_strings[1]}")
c.drawString(100, height - 210, f"Case ID: {sensitive_strings[2]}")

c.save()
print(f"Created {pdf_path}")

# Generate PPTX with sensitive content
pptx_path = data_dir / 'presentation.pptx'
prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(7.5)

# Slide 1: Title and content
slide1 = prs.slides.add_slide(prs.slide_layouts[1])
title1 = slide1.shapes.title
body1 = slide1.placeholders[1]

title1.text = "Confidential Briefing"
tf1 = body1.text_frame
tf1.clear()
p1 = tf1.paragraphs[0]
p1.text = f"Prepared by: {sensitive_strings[0]}"
p2 = tf1.add_paragraph()
p2.text = f"Contact: {sensitive_strings[1]}"
p3 = tf1.add_paragraph()
p3.text = f"Document ID: {sensitive_strings[2]}"

# Add speaker notes to slide 1
notes1 = slide1.notes_slide.notes_text_frame
notes1.text = f"Discuss with {sensitive_strings[0]} before presentation. Email: {sensitive_strings[1]}"

# Slide 2: More content
slide2 = prs.slides.add_slide(prs.slide_layouts[1])
title2 = slide2.shapes.title
body2 = slide2.placeholders[1]

title2.text = "Project Details"
tf2 = body2.text_frame
tf2.clear()
p4 = tf2.paragraphs[0]
p4.text = f"Lead: {sensitive_strings[0]}"
p5 = tf2.add_paragraph()
p5.text = f"Reference: {sensitive_strings[2]}"
p6 = tf2.add_paragraph()
p6.text = f"For inquiries, contact {sensitive_strings[1]}"

# Add speaker notes to slide 2
notes2 = slide2.notes_slide.notes_text_frame
notes2.text = f"Mention that {sensitive_strings[0]} is the project lead. Case: {sensitive_strings[2]}"

prs.save(str(pptx_path))
print(f"Created {pptx_path}")

# Save sensitive strings to a reference file for the solution
ref_path = data_dir / 'sensitive_strings.json'
with open(ref_path, 'w') as f:
    json.dump({"sensitive_strings": sensitive_strings}, f)
print(f"Created {ref_path}")


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
