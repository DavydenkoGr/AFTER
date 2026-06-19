"""Tests for pm/pdf/edit-pdf (PDF form filling + selective redaction).

Adapted from upstream SkillsBench: tasks/edit-pdf/tests/test_outputs.py.
Local adjustments versus upstream:
- Output path is `output/output.pdf` (cwd == task root).
- Today's date is pinned to 2026-05-11 (matches solution.py FIXED_TODAY)
  so the test is deterministic and not dependent on wall-clock.
- The OCR fallback was removed — PyMuPDF text extraction is sufficient
  for the deterministic reference solver. (Upstream's OCR fallback existed
  for LLM-produced PDFs that may render text as images.)
"""

from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import pytest
from pypdf import PdfReader

OUTPUT_PDF = Path("output/output.pdf")
EXPECTED_TODAY = date(2026, 5, 11)


def _extract_text(path: Path) -> str:
    reader = PdfReader(str(path))
    parts = []
    for p in reader.pages:
        t = p.extract_text() or ""
        parts.append(t)
    return "\n".join(parts)


def _normalize_for_ocr(text: str) -> str:
    """Collapse single-letter splits that some PDF text extractors emit
    (e.g. 'J inya' -> 'Jinya'). Mirrors upstream's helper so tests stay
    tolerant of small extraction artifacts."""
    normalized = re.sub(r"(\b\w) (\w\b)", r"\1\2", text)
    for _ in range(5):
        n = re.sub(r"(\b\w) (\w)", r"\1\2", normalized)
        n = re.sub(r"(\w) (\w\b)", r"\1\2", n)
        if n == normalized:
            break
        normalized = n
    return normalized


def _contains(text: str, search: str) -> bool:
    if search in text:
        return True
    if search in _normalize_for_ocr(text):
        return True
    if search.replace(" ", "") in text.replace(" ", ""):
        return True
    return False


def _count_flex(text: str, search: str) -> int:
    if text.count(search):
        return text.count(search)
    n = _normalize_for_ocr(text).count(search)
    if n:
        return n
    pattern = r"\s*".join(re.escape(c) for c in search if c != " ")
    return len(re.findall(pattern, text, re.IGNORECASE))


@pytest.fixture(scope="module")
def pdf_text() -> str:
    assert OUTPUT_PDF.exists(), f"Missing output file: {OUTPUT_PDF}"
    raw = _extract_text(OUTPUT_PDF)
    return re.sub(r"[ \t]+", " ", raw)


def test_form_student_name(pdf_text):
    assert _contains(pdf_text, "Jinya Jiang"), "Student name 'Jinya Jiang' not found"


def test_redact_student_id(pdf_text):
    assert not re.search(r"\bA\d{8}\b", pdf_text), "Full student PID should be redacted"
    assert "5678" in pdf_text, "Last 4 digits (5678) not found"


def test_form_school_email(pdf_text):
    assert _contains(pdf_text, "jiang@ucsd.edu"), (
        "School email 'jiang@ucsd.edu' not found"
    )


def test_form_date_of_birth(pdf_text):
    assert "2004/06/18" in pdf_text, "Correct DOB (2004/06/18) not found"


def test_form_phone_number(pdf_text):
    assert re.search(r"\(253\)\s*798-6666", pdf_text), "Phone number not found"


def test_form_appeal_reason(pdf_text):
    required = ["health insurance", "waiver", "coverage", "Spring 2026", "Jan", "June"]
    missing = [t for t in required if not _contains(pdf_text, t)]
    assert not missing, f"Appeal reason missing: {missing}"


def test_signature_added(pdf_text):
    count = _count_flex(pdf_text, "Jinya Jiang")
    assert count >= 2, (
        f"Signature not found (name should appear at least twice, found {count})"
    )


def test_todays_date_added(pdf_text):
    """Today's date is pinned to FIXED_TODAY."""
    today = EXPECTED_TODAY
    patterns = [
        today.isoformat(),
        today.strftime("%Y/%m/%d"),
        today.strftime("%m/%d/%Y"),
        today.strftime("%d/%m/%Y"),
    ]
    assert any(p in pdf_text for p in patterns), (
        f"Pinned today's date not found. Expected one of: {patterns}"
    )


def test_labels_not_covered(pdf_text):
    required_labels = [
        "STUDENT NAME",
        "STUDENT PID",
        "UCSD E-MAIL",
        "DATE OF BIRTH",
        "PHONE NUMBER",
        "Reason for appeal",
    ]
    missing = [lbl for lbl in required_labels if not _contains(pdf_text, lbl)]
    assert not missing, f"Form labels covered/removed: {missing}"
