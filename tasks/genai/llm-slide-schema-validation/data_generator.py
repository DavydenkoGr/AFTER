#!/usr/bin/env python3
"""Generate llm_output_deck.pptx directly into environment/data/."""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

def add_text_box(slide, text, left, top, width, height, font_size=14):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    return txBox

def add_split_run_paragraph(slide, prefix, suffix, left, top, width, height):
    """Add a text box where the field label is split across two runs."""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r1 = p.add_run()
    r1.text = prefix
    r1.font.size = Pt(14)
    r2 = p.add_run()
    r2.text = suffix
    r2.font.size = Pt(14)
    return txBox

prs = Presentation()
blank_layout = prs.slide_layouts[6]  # blank layout

L = Inches(1)
T = Inches(1)
W = Inches(8)
H = Inches(0.5)

# Slide 0: All fields present (conforming)
slide0 = prs.slides.add_slide(blank_layout)
add_text_box(slide0, "Summary: The model performed well on all benchmarks.", L, T, W, H)
add_text_box(slide0, "Confidence: 0.92", L, T + Inches(0.6), W, H)
add_text_box(slide0, "Sources: arxiv.org/abs/2301.00001, internal dataset v3", L, T + Inches(1.2), W, H)

# Slide 1: Missing 'Confidence:' field
slide1 = prs.slides.add_slide(blank_layout)
add_text_box(slide1, "Summary: Results were inconclusive due to data drift.", L, T, W, H)
add_text_box(slide1, "Sources: internal report Q2-2024", L, T + Inches(0.6), W, H)
# No Confidence field

# Slide 2: Missing 'Summary:' and 'Sources:'
slide2 = prs.slides.add_slide(blank_layout)
add_text_box(slide2, "Confidence: 0.45", L, T, W, H)
add_text_box(slide2, "Some unrelated text about the experiment setup.", L, T + Inches(0.6), W, H)
# No Summary or Sources

# Slide 3: All fields present, but 'Summary:' label is split across runs
slide3 = prs.slides.add_slide(blank_layout)
# Split 'Summary:' across two runs: 'Sum' + 'mary: The output was validated.'
add_split_run_paragraph(slide3, "Sum", "mary: The output was validated.", L, T, W, H)
add_text_box(slide3, "Confidence: 0.88", L, T + Inches(0.6), W, H)
add_text_box(slide3, "Sources: paper_xyz.pdf, dataset_abc", L, T + Inches(1.2), W, H)

output_path = _ENV_DATA / "llm_output_deck.pptx"
prs.save(str(output_path))
print(f"Created: {output_path}")
print("  Slide 0: conforming (all fields present)")
print("  Slide 1: missing Confidence:")
print("  Slide 2: missing Summary: and Sources:")
print("  Slide 3: conforming (Summary: split across runs, but all fields present)")
