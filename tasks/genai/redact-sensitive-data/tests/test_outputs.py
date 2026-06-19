import json
from pathlib import Path
import pytest
import fitz
from pptx import Presentation


def test_redacted_pdf_exists():
    """Test that redacted.pdf was created."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    pdf_path = output_dir / 'redacted.pdf'
    assert pdf_path.exists(), "redacted.pdf not found"


def test_updated_pptx_exists():
    """Test that updated.pptx was created."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    pptx_path = output_dir / 'updated.pptx'
    assert pptx_path.exists(), "updated.pptx not found"


def test_redaction_report_exists():
    """Test that redaction_report.json was created."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    report_path = output_dir / 'redaction_report.json'
    assert report_path.exists(), "redaction_report.json not found"


def test_redaction_report_valid_json():
    """Test that redaction_report.json is valid JSON."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    report_path = output_dir / 'redaction_report.json'
    with open(report_path, 'r') as f:
        report = json.load(f)
    assert isinstance(report, dict), "Report is not a dictionary"


def test_report_contains_required_fields():
    """Test that report contains all required fields."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    report_path = output_dir / 'redaction_report.json'
    with open(report_path, 'r') as f:
        report = json.load(f)

    required_fields = ['sensitive_strings', 'pdf_redactions', 'pptx_replacements', 'validation']
    for field in required_fields:
        assert field in report, f"Missing field: {field}"


def test_sensitive_strings_list():
    """Test that sensitive_strings is a non-empty list."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    report_path = output_dir / 'redaction_report.json'
    with open(report_path, 'r') as f:
        report = json.load(f)

    assert isinstance(report['sensitive_strings'], list), "sensitive_strings is not a list"
    assert len(report['sensitive_strings']) > 0, "sensitive_strings is empty"


def test_pdf_redactions_counts():
    """Test that pdf_redactions contains counts for each sensitive string."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    report_path = output_dir / 'redaction_report.json'
    with open(report_path, 'r') as f:
        report = json.load(f)

    for needle in report['sensitive_strings']:
        assert needle in report['pdf_redactions'], f"Missing redaction count for: {needle}"
        assert isinstance(report['pdf_redactions'][needle], int), \
            f"Redaction count for {needle} is not an integer"
        assert report['pdf_redactions'][needle] > 0, \
            f"No redactions recorded for {needle}"


def test_pptx_replacements_counts():
    """Test that pptx_replacements contains counts for each sensitive string."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    report_path = output_dir / 'redaction_report.json'
    with open(report_path, 'r') as f:
        report = json.load(f)

    for needle in report['sensitive_strings']:
        assert needle in report['pptx_replacements'], f"Missing replacement count for: {needle}"
        assert isinstance(report['pptx_replacements'][needle], int), \
            f"Replacement count for {needle} is not an integer"
        assert report['pptx_replacements'][needle] > 0, \
            f"No replacements recorded for {needle}"


def test_pdf_is_valid():
    """Test that redacted.pdf is a valid PDF file."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    pdf_path = output_dir / 'redacted.pdf'

    # Try to open and read the PDF
    try:
        doc = fitz.open(str(pdf_path))
        page_count = len(doc)
        doc.close()
        assert page_count > 0, "PDF has no pages"
    except Exception as e:
        pytest.fail(f"Failed to open redacted.pdf: {e}")


def test_pptx_is_valid():
    """Test that updated.pptx is a valid PPTX file."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    pptx_path = output_dir / 'updated.pptx'

    # Try to open and read the PPTX
    try:
        prs = Presentation(str(pptx_path))
        slide_count = len(prs.slides)
        assert slide_count > 0, "PPTX has no slides"
    except Exception as e:
        pytest.fail(f"Failed to open updated.pptx: {e}")


def test_pdf_no_sensitive_strings():
    """Test that sensitive strings are not found in redacted PDF."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    report_path = output_dir / 'redaction_report.json'
    pdf_path = output_dir / 'redacted.pdf'

    with open(report_path, 'r') as f:
        report = json.load(f)

    doc = fitz.open(str(pdf_path))
    for page in doc:
        extracted_text = page.get_text()
        for needle in report['sensitive_strings']:
            assert needle not in extracted_text, \
                f"Sensitive string '{needle}' still found in PDF"
    doc.close()


def test_pptx_no_sensitive_strings():
    """Test that sensitive strings are not found in updated PPTX."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    report_path = output_dir / 'redaction_report.json'
    pptx_path = output_dir / 'updated.pptx'

    with open(report_path, 'r') as f:
        report = json.load(f)

    prs = Presentation(str(pptx_path))
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                for needle in report['sensitive_strings']:
                    assert needle not in shape.text, \
                        f"Sensitive string '{needle}' still found in slide text"

        if slide.has_notes_slide:
            notes_text = slide.notes_slide.notes_text_frame.text
            for needle in report['sensitive_strings']:
                assert needle not in notes_text, \
                    f"Sensitive string '{needle}' still found in speaker notes"


def test_pptx_contains_redacted_placeholder():
    """Test that PPTX contains [REDACTED] placeholders."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    pptx_path = output_dir / 'updated.pptx'

    prs = Presentation(str(pptx_path))
    found_placeholder = False
    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame and '[REDACTED]' in shape.text:
                found_placeholder = True
                break
        if found_placeholder:
            break

    assert found_placeholder, "No [REDACTED] placeholders found in PPTX"


def test_validation_field_structure():
    """Test that validation field has correct structure."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    report_path = output_dir / 'redaction_report.json'
    with open(report_path, 'r') as f:
        report = json.load(f)

    validation = report['validation']
    assert 'pdf' in validation, "Missing 'pdf' in validation"
    assert 'pptx' in validation, "Missing 'pptx' in validation"
    assert 'status' in validation['pdf'], "Missing 'status' in PDF validation"
    assert 'status' in validation['pptx'], "Missing 'status' in PPTX validation"


def test_validation_passes():
    """Test that validation passes (all strings redacted/replaced)."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    report_path = output_dir / 'redaction_report.json'
    with open(report_path, 'r') as f:
        report = json.load(f)

    pdf_status = report['validation']['pdf']['status']
    pptx_status = report['validation']['pptx']['status']

    assert 'PASS' in pdf_status, f"PDF validation failed: {pdf_status}"
    assert 'PASS' in pptx_status, f"PPTX validation failed: {pptx_status}"


def test_redaction_counts_match_expectations():
    """Test that redaction counts are reasonable (at least 1 per string)."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    report_path = output_dir / 'redaction_report.json'
    with open(report_path, 'r') as f:
        report = json.load(f)

    for needle, count in report['pdf_redactions'].items():
        assert count >= 1, f"Expected at least 1 redaction for '{needle}', got {count}"


def test_replacement_counts_match_expectations():
    """Test that replacement counts are reasonable (at least 1 per string)."""
    output_dir = Path(__file__).resolve().parent.parent / 'output'
    report_path = output_dir / 'redaction_report.json'
    with open(report_path, 'r') as f:
        report = json.load(f)

    for needle, count in report['pptx_replacements'].items():
        assert count >= 1, f"Expected at least 1 replacement for '{needle}', got {count}"


def test_pdf_page_count_preserved():
    """Test that redacted PDF has the same page count as original."""
    data_dir = Path(__file__).resolve().parent.parent / 'environment' / 'data'
    output_dir = Path(__file__).resolve().parent.parent / 'output'

    original_pdf = data_dir / 'sensitive.pdf'
    redacted_pdf = output_dir / 'redacted.pdf'

    doc_orig = fitz.open(str(original_pdf))
    doc_redacted = fitz.open(str(redacted_pdf))

    orig_pages = len(doc_orig)
    redacted_pages = len(doc_redacted)

    doc_orig.close()
    doc_redacted.close()

    assert orig_pages == redacted_pages, \
        f"Page count mismatch: original {orig_pages}, redacted {redacted_pages}"


def test_pptx_slide_count_preserved():
    """Test that updated PPTX has the same slide count as original."""
    data_dir = Path(__file__).resolve().parent.parent / 'environment' / 'data'
    output_dir = Path(__file__).resolve().parent.parent / 'output'

    original_pptx = data_dir / 'presentation.pptx'
    updated_pptx = output_dir / 'updated.pptx'

    prs_orig = Presentation(str(original_pptx))
    prs_updated = Presentation(str(updated_pptx))

    orig_slides = len(prs_orig.slides)
    updated_slides = len(prs_updated.slides)

    assert orig_slides == updated_slides, \
        f"Slide count mismatch: original {orig_slides}, updated {updated_slides}"
