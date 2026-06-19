"""Tests for the brand-formatting solution."""

import os
import pytest
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Pt


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

BRAND_BG = RGBColor(0x1A, 0x23, 0x7E)
BRAND_TITLE_FONT = "Georgia"
BRAND_TITLE_SIZE = Pt(36)
BRAND_TITLE_BOLD = True
BRAND_TITLE_COLOR = RGBColor(0xFF, 0xD7, 0x00)
BRAND_BODY_FONT = "Calibri"
BRAND_BODY_SIZE = Pt(18)
BRAND_BODY_COLOR = RGBColor(0xFF, 0xFF, 0xFF)

DRAFT_TITLES = [
    "Introduction to Our Product",
    "Market Analysis",
    "Financial Overview",
    "Next Steps and Roadmap",
]
DRAFT_BODIES = [
    "This slide introduces the main product features and benefits for our customers.",
    "The market has grown 15% year-over-year with strong demand in the enterprise segment.",
    "Revenue reached $4.2M in Q3, exceeding projections by 12% across all business units.",
    "We will launch version 2.0 in Q1 next year with expanded API support and new integrations.",
]


def load_output():
    return Presentation("output/formatted_deck.pptx")


def get_title_shape(slide):
    for shape in slide.shapes:
        if "title" in shape.name.lower() and shape.has_text_frame:
            return shape
    return None


def get_body_shape(slide):
    for shape in slide.shapes:
        name = shape.name.lower()
        if ("content" in name or "body" in name or "placeholder 2" in name) and shape.has_text_frame:
            return shape
    return None


def all_runs(shape):
    runs = []
    if shape is None or not shape.has_text_frame:
        return runs
    for para in shape.text_frame.paragraphs:
        runs.extend(para.runs)
    return runs


# ---------------------------------------------------------------------------
# Fixture: run solution once
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_output_file_exists():
    assert os.path.exists("output/formatted_deck.pptx")


def test_slide_count_matches_draft():
    draft = Presentation("environment/data/draft_deck.pptx")
    output = load_output()
    assert len(output.slides) == len(draft.slides)


def test_slide_count_is_four():
    output = load_output()
    assert len(output.slides) == 4


def test_background_color_slide_0():
    output = load_output()
    fill = output.slides[0].background.fill
    assert fill.fore_color.rgb == BRAND_BG


def test_background_color_all_slides():
    output = load_output()
    for i, slide in enumerate(output.slides):
        fill = slide.background.fill
        assert fill.fore_color.rgb == BRAND_BG, f"Slide {i} background mismatch"


def test_title_font_name_all_slides():
    output = load_output()
    for i, slide in enumerate(output.slides):
        shape = get_title_shape(slide)
        assert shape is not None, f"No title shape on slide {i}"
        for run in all_runs(shape):
            assert run.font.name == BRAND_TITLE_FONT, (
                f"Slide {i} title run font: expected {BRAND_TITLE_FONT}, got {run.font.name}"
            )


def test_title_font_size_all_slides():
    output = load_output()
    for i, slide in enumerate(output.slides):
        shape = get_title_shape(slide)
        assert shape is not None
        for run in all_runs(shape):
            assert run.font.size == BRAND_TITLE_SIZE, (
                f"Slide {i} title run size: expected {BRAND_TITLE_SIZE}, got {run.font.size}"
            )


def test_title_font_bold_all_slides():
    output = load_output()
    for i, slide in enumerate(output.slides):
        shape = get_title_shape(slide)
        assert shape is not None
        for run in all_runs(shape):
            assert run.font.bold is True, f"Slide {i} title run bold should be True"


def test_title_font_color_all_slides():
    output = load_output()
    for i, slide in enumerate(output.slides):
        shape = get_title_shape(slide)
        assert shape is not None
        for run in all_runs(shape):
            assert run.font.color.rgb == BRAND_TITLE_COLOR, (
                f"Slide {i} title run color: expected {BRAND_TITLE_COLOR}, got {run.font.color.rgb}"
            )


def test_body_font_name_all_slides():
    output = load_output()
    for i, slide in enumerate(output.slides):
        shape = get_body_shape(slide)
        assert shape is not None, f"No body shape on slide {i}"
        for run in all_runs(shape):
            assert run.font.name == BRAND_BODY_FONT, (
                f"Slide {i} body run font: expected {BRAND_BODY_FONT}, got {run.font.name}"
            )


def test_body_font_size_all_slides():
    output = load_output()
    for i, slide in enumerate(output.slides):
        shape = get_body_shape(slide)
        assert shape is not None
        for run in all_runs(shape):
            assert run.font.size == BRAND_BODY_SIZE, (
                f"Slide {i} body run size: expected {BRAND_BODY_SIZE}, got {run.font.size}"
            )


def test_body_font_color_all_slides():
    output = load_output()
    for i, slide in enumerate(output.slides):
        shape = get_body_shape(slide)
        assert shape is not None
        for run in all_runs(shape):
            assert run.font.color.rgb == BRAND_BODY_COLOR, (
                f"Slide {i} body run color: expected {BRAND_BODY_COLOR}, got {run.font.color.rgb}"
            )


def test_title_text_content_preserved():
    output = load_output()
    for i, slide in enumerate(output.slides):
        shape = get_title_shape(slide)
        assert shape is not None
        full_text = "".join(r.text for para in shape.text_frame.paragraphs for r in para.runs)
        expected = DRAFT_TITLES[i]
        assert full_text.strip() == expected, (
            f"Slide {i} title text changed: expected '{expected}', got '{full_text.strip()}'"
        )


def test_body_text_content_preserved():
    output = load_output()
    for i, slide in enumerate(output.slides):
        shape = get_body_shape(slide)
        assert shape is not None
        full_text = "".join(r.text for para in shape.text_frame.paragraphs for r in para.runs)
        expected = DRAFT_BODIES[i]
        assert full_text.strip() == expected, (
            f"Slide {i} body text changed: expected '{expected}', got '{full_text.strip()}'"
        )


def test_title_has_multiple_runs_preserved():
    """Ensure run structure is preserved (not collapsed to one run)."""
    output = load_output()
    # The gen script creates 2 runs per title
    for i, slide in enumerate(output.slides):
        shape = get_title_shape(slide)
        assert shape is not None
        runs = all_runs(shape)
        assert len(runs) >= 2, f"Slide {i} title should have at least 2 runs, got {len(runs)}"


def test_background_not_draft_color():
    """Background must differ from the original draft backgrounds."""
    draft_bg_colors = [
        RGBColor(0xFF, 0xFF, 0xFF),
        RGBColor(0xF5, 0xF5, 0xF5),
        RGBColor(0xFF, 0xF0, 0xE0),
        RGBColor(0xE0, 0xF0, 0xFF),
    ]
    output = load_output()
    for i, slide in enumerate(output.slides):
        fill = slide.background.fill
        assert fill.fore_color.rgb != draft_bg_colors[i], (
            f"Slide {i} background was not changed from draft color"
        )


def test_title_font_not_draft_font():
    """Title font must differ from original draft fonts."""
    draft_title_fonts = ["Arial", "Times New Roman", "Verdana", "Trebuchet MS"]
    output = load_output()
    for i, slide in enumerate(output.slides):
        shape = get_title_shape(slide)
        assert shape is not None
        for run in all_runs(shape):
            assert run.font.name != draft_title_fonts[i], (
                f"Slide {i} title font was not changed from draft font '{draft_title_fonts[i]}'"
            )


def test_body_font_not_draft_font():
    """Body font must differ from original draft fonts."""
    draft_body_fonts = ["Tahoma", "Courier New", "Palatino Linotype", "Comic Sans MS"]
    output = load_output()
    for i, slide in enumerate(output.slides):
        shape = get_body_shape(slide)
        assert shape is not None
        for run in all_runs(shape):
            assert run.font.name != draft_body_fonts[i], (
                f"Slide {i} body font was not changed from draft font '{draft_body_fonts[i]}'"
            )


def test_reference_deck_unchanged():
    """brand_reference.pptx should still be readable and unchanged."""
    ref = Presentation("environment/data/brand_reference.pptx")
    assert len(ref.slides) == 1
    slide = ref.slides[0]
    fill = slide.background.fill
    assert fill.fore_color.rgb == BRAND_BG


def test_draft_deck_unchanged():
    """draft_deck.pptx should still have original fonts (solution must not modify it in place)."""
    draft = Presentation("environment/data/draft_deck.pptx")
    slide = draft.slides[0]
    shape = get_title_shape(slide)
    assert shape is not None
    runs = all_runs(shape)
    assert len(runs) > 0
    # Original title font should still be Arial on slide 0
    assert runs[0].font.name == "Arial"
