"""Tests for pptx-reference-formatting task.

Verifies detection, formatting, positioning of dangling titles and reference slide.
Adapted from SkillsBench: tasks/pptx-reference-formatting/tests/test_outputs.py
"""

from __future__ import annotations

import os
import zipfile
import xml.etree.ElementTree as ET
from difflib import SequenceMatcher
from pathlib import Path

import pytest

WORKSPACE = Path(os.environ.get("TASK_WORKSPACE", "/root"))
OUTPUT_PPTX = WORKSPACE / "Awesome-Agent-Papers_processed.pptx"

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}

# Ground truth titles (slides 2-6)
EXPECTED_TITLES = [
    "Foam-Agent: Towards Automated Intelligent CFD Workflows",
    "ReAct: Synergizing Reasoning and Acting in Language Models",
    "Why Do Multi-Agent LLM Systems Fail?",
    "MultiAgentBench: Evaluating the Collaboration and Competition of LLM agents",
]

# Slide dimensions (EMU)
SLIDE_WIDTH = 12192000
SLIDE_HEIGHT = 6858000

FUZZY_THRESHOLD = 0.90


def similar(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower().strip(), b.lower().strip()).ratio()


def get_slide_xml(zipf: zipfile.ZipFile, slide_num: int) -> ET.Element:
    return ET.fromstring(zipf.read(f"ppt/slides/slide{slide_num}.xml"))


def get_all_text_runs(element: ET.Element) -> list[str]:
    """Extract all text runs from an XML element."""
    texts = []
    for r in element.findall(".//a:r", NS):
        t = r.find("a:t", NS)
        if t is not None and t.text:
            texts.append(t.text)
    return texts


def find_title_shapes(slide_xml: ET.Element, expected_titles: list[str]):
    """Find shapes whose text matches one of the expected titles."""
    matches = []
    sp_tree = slide_xml.find(".//p:cSld/p:spTree", NS)
    if sp_tree is None:
        return matches

    for sp in sp_tree.findall("p:sp", NS):
        texts = get_all_text_runs(sp)
        full_text = "".join(texts).strip()
        if not full_text:
            continue
        for title in expected_titles:
            if similar(full_text, title) >= FUZZY_THRESHOLD:
                matches.append((sp, full_text, title))
                break
    return matches


@pytest.fixture(scope="module")
def pptx_zip():
    if not OUTPUT_PPTX.exists():
        pytest.fail(f"Output file not found: {OUTPUT_PPTX}")
    return zipfile.ZipFile(OUTPUT_PPTX, "r")


class TestOutputValid:
    def test_output_exists(self):
        assert OUTPUT_PPTX.exists(), f"Output not found: {OUTPUT_PPTX}"

    def test_valid_zip(self):
        assert zipfile.is_zipfile(OUTPUT_PPTX), "Output is not a valid PPTX/ZIP file"

    def test_has_slides(self, pptx_zip):
        slide_files = [n for n in pptx_zip.namelist() if n.startswith("ppt/slides/slide")]
        assert len(slide_files) >= 7, f"Expected at least 7 slides, found {len(slide_files)}"


class TestTitleDetection:
    """Verify titles are detected on slides 2-6."""

    @pytest.mark.parametrize("slide_num", [2, 3, 4, 5, 6])
    def test_slide_has_title(self, pptx_zip, slide_num):
        slide_xml = get_slide_xml(pptx_zip, slide_num)
        matches = find_title_shapes(slide_xml, EXPECTED_TITLES)
        assert len(matches) >= 1, f"No matching title found on slide {slide_num}"


class TestTitleFormatting:
    """Verify title font properties: Arial 16pt #989596, no bold."""

    @pytest.mark.parametrize("slide_num", [2, 3, 4, 5, 6])
    def test_font_properties(self, pptx_zip, slide_num):
        slide_xml = get_slide_xml(pptx_zip, slide_num)
        matches = find_title_shapes(slide_xml, EXPECTED_TITLES)
        if not matches:
            pytest.skip(f"No title found on slide {slide_num}")

        sp, text, _ = matches[0]
        runs = sp.findall(".//a:r", NS)

        for run in runs:
            rpr = run.find("a:rPr", NS)
            if rpr is None:
                continue

            # Font size: 1600 (hundredths of a point = 16pt)
            sz = rpr.get("sz")
            if sz:
                assert sz == "1600", f"Slide {slide_num}: expected 16pt (1600), got {sz}"

            # Bold disabled
            b = rpr.get("b")
            if b:
                assert b in ["0", "false"], f"Slide {slide_num}: bold should be disabled"

            # Font color
            solid_fill = rpr.find("a:solidFill", NS)
            if solid_fill is not None:
                srgb = solid_fill.find("a:srgbClr", NS)
                if srgb is not None:
                    color = srgb.get("val", "").upper()
                    assert color == "989596", f"Slide {slide_num}: expected #989596, got #{color}"

            # Font face
            latin = rpr.find("a:latin", NS)
            if latin is not None:
                typeface = latin.get("typeface", "")
                assert typeface == "Arial", f"Slide {slide_num}: expected Arial, got {typeface}"


class TestTitlePosition:
    """Verify titles are at bottom-center of slides."""

    @pytest.mark.parametrize("slide_num", [2, 3, 4, 5, 6])
    def test_bottom_position(self, pptx_zip, slide_num):
        slide_xml = get_slide_xml(pptx_zip, slide_num)
        matches = find_title_shapes(slide_xml, EXPECTED_TITLES)
        if not matches:
            pytest.skip(f"No title found on slide {slide_num}")

        sp, _, _ = matches[0]
        xfrm = sp.find(".//p:spPr/a:xfrm", NS)
        if xfrm is None:
            pytest.skip(f"No transform found on slide {slide_num}")

        off = xfrm.find("a:off", NS)
        ext = xfrm.find("a:ext", NS)
        if off is None or ext is None:
            pytest.skip("Missing offset/extent")

        y = int(off.get("y", 0))
        h = int(ext.get("y", ext.get("cy", 0)))

        # Title should be in bottom 20% of slide
        bottom_threshold = SLIDE_HEIGHT * 0.80
        assert y >= bottom_threshold, \
            f"Slide {slide_num}: title y={y} not near bottom (threshold={bottom_threshold})"


class TestReferenceSlide:
    """Verify the reference slide (last slide) exists with correct content."""

    def test_reference_slide_exists(self, pptx_zip):
        """Last slide should have 'Reference' as title."""
        slide_files = sorted(
            [n for n in pptx_zip.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
        )
        last_slide = ET.fromstring(pptx_zip.read(slide_files[-1]))
        all_text = " ".join(get_all_text_runs(last_slide))
        assert "reference" in all_text.lower(), "Last slide should contain 'Reference' title"

    def test_reference_has_titles(self, pptx_zip):
        """Reference slide should list the paper titles."""
        slide_files = sorted(
            [n for n in pptx_zip.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
        )
        last_slide = ET.fromstring(pptx_zip.read(slide_files[-1]))
        all_text = " ".join(get_all_text_runs(last_slide))

        for title in EXPECTED_TITLES:
            # Fuzzy match: at least part of each title should appear
            words = title.split()[:3]
            key_phrase = " ".join(words).lower()
            assert key_phrase in all_text.lower(), \
                f"Reference slide missing title: {title}"

    def test_no_duplicate_titles(self, pptx_zip):
        """Reference slide should not have duplicate titles."""
        slide_files = sorted(
            [n for n in pptx_zip.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
        )
        last_slide = ET.fromstring(pptx_zip.read(slide_files[-1]))

        # Get text from each paragraph
        paras = last_slide.findall(".//a:p", NS)
        para_texts = []
        for p in paras:
            runs = p.findall(".//a:r", NS)
            text = "".join(r.find("a:t", NS).text or "" for r in runs if r.find("a:t", NS) is not None)
            text = text.strip()
            if len(text) > 15:  # Only consider substantial text
                para_texts.append(text.lower())

        # Check for duplicates using fuzzy matching
        seen = []
        duplicates = []
        for text in para_texts:
            for prev in seen:
                if similar(text, prev) >= FUZZY_THRESHOLD:
                    duplicates.append(text)
                    break
            else:
                seen.append(text)

        assert not duplicates, f"Duplicate titles found: {duplicates}"
