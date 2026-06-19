#!/usr/bin/env python3
"""Tests for the PDF redaction solution."""

import os
import fitz  # PyMuPDF


INPUT_PDF = "environment/data/draft_report.pdf"
OUTPUT_PDF = "output/redacted_report.pdf"

PII_NEEDLES = [
    "Dr. Eleanor Voss",
    "Marcus Thibodeau",
    "Priya Nandakumar",
    "evoss@dataintel.internal",
    "m.thibodeau@dataintel.internal",
    "p.nandakumar@dataintel.internal",
    "PROJECT-X7749-ALPHA",
]


# ── Output file existence ────────────────────────────────────────────────────

def test_output_file_exists():
    """redacted_report.pdf must be created."""
    assert os.path.exists(OUTPUT_PDF), "redacted_report.pdf was not created"


def test_output_file_nonempty():
    """redacted_report.pdf must not be empty."""
    assert os.path.getsize(OUTPUT_PDF) > 0, "redacted_report.pdf is empty"


# ── Valid PDF ────────────────────────────────────────────────────────────────

def test_output_is_valid_pdf():
    """The output must be openable as a PDF without errors."""
    doc = fitz.open(OUTPUT_PDF)
    assert doc.page_count > 0
    doc.close()


# ── Page count preserved ─────────────────────────────────────────────────────

def test_page_count_matches_original():
    """Redacted PDF must have the same number of pages as the original."""
    orig = fitz.open(INPUT_PDF)
    orig_pages = orig.page_count
    orig.close()

    redacted = fitz.open(OUTPUT_PDF)
    redacted_pages = redacted.page_count
    redacted.close()

    assert redacted_pages == orig_pages, (
        f"Page count changed: original={orig_pages}, redacted={redacted_pages}"
    )


def test_page_count_is_four():
    """The generated report has exactly 4 pages."""
    doc = fitz.open(OUTPUT_PDF)
    assert doc.page_count == 4
    doc.close()


# ── PII removal — individual needles ────────────────────────────────────────

def _full_text(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text


def test_name_eleanor_voss_removed():
    text = _full_text(OUTPUT_PDF)
    assert "Dr. Eleanor Voss" not in text


def test_name_marcus_thibodeau_removed():
    text = _full_text(OUTPUT_PDF)
    assert "Marcus Thibodeau" not in text


def test_name_priya_nandakumar_removed():
    text = _full_text(OUTPUT_PDF)
    assert "Priya Nandakumar" not in text


def test_email_evoss_removed():
    text = _full_text(OUTPUT_PDF)
    assert "evoss@dataintel.internal" not in text


def test_email_thibodeau_removed():
    text = _full_text(OUTPUT_PDF)
    assert "m.thibodeau@dataintel.internal" not in text


def test_email_nandakumar_removed():
    text = _full_text(OUTPUT_PDF)
    assert "p.nandakumar@dataintel.internal" not in text


def test_project_code_removed():
    text = _full_text(OUTPUT_PDF)
    assert "PROJECT-X7749-ALPHA" not in text


# ── PII removal — per-page checks ────────────────────────────────────────────

def test_no_pii_on_any_page():
    """No PII needle should appear on any individual page."""
    doc = fitz.open(OUTPUT_PDF)
    violations = []
    for page_num, page in enumerate(doc, start=1):
        text = page.get_text()
        for needle in PII_NEEDLES:
            if needle in text:
                violations.append((page_num, needle))
    doc.close()
    assert violations == [], f"PII found on pages: {violations}"


# ── Metadata stripped ────────────────────────────────────────────────────────

def test_metadata_author_cleared():
    """Author metadata field must be empty or absent."""
    doc = fitz.open(OUTPUT_PDF)
    meta = doc.metadata
    doc.close()
    author = meta.get("author", "") or ""
    assert author.strip() == "", f"Author metadata not cleared: '{author}'"


def test_metadata_title_cleared():
    """Title metadata field must be empty or absent."""
    doc = fitz.open(OUTPUT_PDF)
    meta = doc.metadata
    doc.close()
    title = meta.get("title", "") or ""
    assert title.strip() == "", f"Title metadata not cleared: '{title}'"


def test_metadata_keywords_cleared():
    """Keywords metadata field must be empty or absent."""
    doc = fitz.open(OUTPUT_PDF)
    meta = doc.metadata
    doc.close()
    keywords = meta.get("keywords", "") or ""
    assert keywords.strip() == "", f"Keywords metadata not cleared: '{keywords}'"


def test_metadata_subject_cleared():
    """Subject metadata field must be empty or absent."""
    doc = fitz.open(OUTPUT_PDF)
    meta = doc.metadata
    doc.close()
    subject = meta.get("subject", "") or ""
    assert subject.strip() == "", f"Subject metadata not cleared: '{subject}'"


# ── Non-PII content preserved ────────────────────────────────────────────────

def test_non_pii_content_preserved():
    """Report body text unrelated to PII must still be present."""
    text = _full_text(OUTPUT_PDF)
    # These strings appear in the report but are not PII
    assert "Executive Summary" in text or "Methodology" in text or "Results" in text, (
        "Non-PII section headings appear to have been removed"
    )


def test_statistical_content_preserved():
    """Statistical content (non-PII) should remain in the document."""
    text = _full_text(OUTPUT_PDF)
    # The report mentions cross-validation and bootstrap — not PII
    assert "cross-validation" in text or "bootstrap" in text or "accuracy" in text, (
        "Non-PII statistical content appears to have been removed"
    )


# ── Original PDF still contains PII (sanity check) ───────────────────────────

def test_original_still_contains_pii():
    """The original draft_report.pdf should still contain PII (not modified)."""
    text = _full_text(INPUT_PDF)
    found = [n for n in PII_NEEDLES if n in text]
    assert len(found) > 0, (
        "Original draft_report.pdf appears to have no PII — gen_files.py may have failed"
    )
