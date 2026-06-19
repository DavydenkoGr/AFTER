#!/usr/bin/env python3
"""Generate brand_reference.pptx and draft_deck.pptx in environment/data/."""
import os
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

# ── Brand Reference Deck ──────────────────────────────────────────────────────
# One slide: title + body, specific brand fonts/colors, brand background

ref = Presentation()
ref.slide_width = Inches(10)
ref.slide_height = Inches(7.5)

blank_layout = ref.slide_layouts[6]  # blank
slide_ref = ref.slides.add_slide(blank_layout)

# Set background: brand color = deep navy #1A237E
bg = slide_ref.background
fill = bg.fill
fill.solid()
fill.fore_color.rgb = RGBColor(0x1A, 0x23, 0x7E)

# Add title text box
title_box = slide_ref.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(1.2))
tf = title_box.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
run = p.add_run()
run.text = "Brand Title Sample"
run.font.name = "Georgia"
run.font.size = Pt(36)
run.font.bold = True
run.font.color.rgb = RGBColor(0xFF, 0xD7, 0x00)  # gold

# Mark as title placeholder via shape name convention
title_box.name = "Title 1"

# Add body text box
body_box = slide_ref.shapes.add_textbox(Inches(0.5), Inches(1.8), Inches(9), Inches(5))
tf2 = body_box.text_frame
tf2.word_wrap = True
p2 = tf2.paragraphs[0]
run2 = p2.add_run()
run2.text = "Brand body text sample line one."
run2.font.name = "Calibri"
run2.font.size = Pt(18)
run2.font.bold = False
run2.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)  # white

body_box.name = "Content Placeholder 2"

ref.save(_ENV_DATA / "brand_reference.pptx")
print("Created brand_reference.pptx")

# ── Draft Deck ────────────────────────────────────────────────────────────────
# 4 slides, each with a title and body shape, using non-brand fonts/colors

draft = Presentation()
draft.slide_width = Inches(10)
draft.slide_height = Inches(7.5)

slide_data = [
    {
        "title": "Introduction to Our Product",
        "body": "This slide introduces the main product features and benefits for our customers.",
    },
    {
        "title": "Market Analysis",
        "body": "The market has grown 15% year-over-year with strong demand in the enterprise segment.",
    },
    {
        "title": "Financial Overview",
        "body": "Revenue reached $4.2M in Q3, exceeding projections by 12% across all business units.",
    },
    {
        "title": "Next Steps and Roadmap",
        "body": "We will launch version 2.0 in Q1 next year with expanded API support and new integrations.",
    },
]

bg_colors = [
    RGBColor(0xFF, 0xFF, 0xFF),  # white
    RGBColor(0xF5, 0xF5, 0xF5),  # light gray
    RGBColor(0xFF, 0xF0, 0xE0),  # light orange
    RGBColor(0xE0, 0xF0, 0xFF),  # light blue
]

title_fonts = ["Arial", "Times New Roman", "Verdana", "Trebuchet MS"]
body_fonts = ["Tahoma", "Courier New", "Palatino Linotype", "Comic Sans MS"]
title_colors = [
    RGBColor(0x00, 0x00, 0x00),
    RGBColor(0x33, 0x33, 0x33),
    RGBColor(0x66, 0x00, 0x00),
    RGBColor(0x00, 0x33, 0x66),
]
body_colors = [
    RGBColor(0x44, 0x44, 0x44),
    RGBColor(0x22, 0x22, 0x22),
    RGBColor(0x55, 0x00, 0x00),
    RGBColor(0x00, 0x22, 0x44),
]

blank_layout = draft.slide_layouts[6]

for i, data in enumerate(slide_data):
    sl = draft.slides.add_slide(blank_layout)

    # Background
    bg = sl.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = bg_colors[i]

    # Title box
    tb = sl.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(1.2))
    tb.name = "Title 1"
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    # Multiple runs to test run-level editing
    words = data["title"].split()
    mid = max(1, len(words) // 2)
    run_a = p.add_run()
    run_a.text = " ".join(words[:mid]) + " "
    run_a.font.name = title_fonts[i]
    run_a.font.size = Pt(28)
    run_a.font.bold = False
    run_a.font.color.rgb = title_colors[i]
    run_b = p.add_run()
    run_b.text = " ".join(words[mid:])
    run_b.font.name = title_fonts[i]
    run_b.font.size = Pt(28)
    run_b.font.bold = False
    run_b.font.color.rgb = title_colors[i]

    # Body box
    bb = sl.shapes.add_textbox(Inches(0.5), Inches(1.8), Inches(9), Inches(5))
    bb.name = "Content Placeholder 2"
    tf2 = bb.text_frame
    tf2.word_wrap = True
    p2 = tf2.paragraphs[0]
    run_c = p2.add_run()
    run_c.text = data["body"]
    run_c.font.name = body_fonts[i]
    run_c.font.size = Pt(14)
    run_c.font.bold = False
    run_c.font.color.rgb = body_colors[i]

draft.save(_ENV_DATA / "draft_deck.pptx")
print("Created draft_deck.pptx")
