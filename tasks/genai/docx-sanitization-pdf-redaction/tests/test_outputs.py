import json
from pathlib import Path
import pytest

TASK_ROOT = Path(__file__).resolve().parent.parent
OUTPUT = TASK_ROOT / 'output'


# ── Helper: load sensitive values ─────────────────────────────────────────
@pytest.fixture(scope='session')
def sensitive():
    with open(TASK_ROOT / 'environment' / 'data' / 'sensitive_values.json') as f:
        return json.load(f)


@pytest.fixture(scope='session')
def report():
    with open(OUTPUT / 'verification_report.json') as f:
        return json.load(f)


# ══════════════════════════════════════════════════════════════════════════
# Output file existence tests
# ══════════════════════════════════════════════════════════════════════════

def test_sanitized_docx_exists():
    assert (OUTPUT / 'sanitized.docx').exists(), 'sanitized.docx not found in output/'


def test_redacted_pdf_exists():
    assert (OUTPUT / 'redacted.pdf').exists(), 'redacted.pdf not found in output/'


def test_verification_report_exists():
    assert (OUTPUT / 'verification_report.json').exists(), 'verification_report.json not found in output/'


def test_pptx_exists():
    assert (OUTPUT / 'redaction_summary.pptx').exists(), 'redaction_summary.pptx not found in output/'


# ══════════════════════════════════════════════════════════════════════════
# Verification report content tests
# ══════════════════════════════════════════════════════════════════════════

def test_report_docx_clean_flag(report):
    assert report['docx_clean'] is True, f'docx_clean should be True, got {report["docx_clean"]}'


def test_report_pdf_clean_flag(report):
    assert report['pdf_clean'] is True, f'pdf_clean should be True, got {report["pdf_clean"]}'


def test_report_docx_redacted_count(report):
    assert report['docx_redacted_count'] >= 3, (
        f'Expected at least 3 [REDACTED] occurrences, got {report["docx_redacted_count"]}'
    )


def test_report_pdf_pages(report):
    assert report['pdf_pages'] >= 2, (
        f'Expected at least 2 pages in redacted PDF, got {report["pdf_pages"]}'
    )


def test_report_has_all_keys(report):
    for key in ('docx_clean', 'pdf_clean', 'docx_redacted_count', 'pdf_pages'):
        assert key in report, f'Missing key {key!r} in verification_report.json'


# ══════════════════════════════════════════════════════════════════════════
# DOCX content tests (via python-docx)
# ══════════════════════════════════════════════════════════════════════════

@pytest.fixture(scope='session')
def docx_all_text():
    from docx import Document
    doc = Document(str(OUTPUT / 'sanitized.docx'))
    texts = []
    for para in doc.paragraphs:
        texts.append(para.text)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    texts.append(para.text)
    for section in doc.sections:
        for para in section.header.paragraphs:
            texts.append(para.text)
        for para in section.footer.paragraphs:
            texts.append(para.text)
    return ' '.join(texts)


def test_docx_no_full_name(docx_all_text, sensitive):
    assert sensitive['FULL_NAME'] not in docx_all_text, (
        f'Real FULL_NAME found in sanitized.docx text'
    )


def test_docx_no_ssn(docx_all_text, sensitive):
    assert sensitive['SSN'] not in docx_all_text, (
        f'Real SSN found in sanitized.docx text'
    )


def test_docx_no_account_no(docx_all_text, sensitive):
    assert sensitive['ACCOUNT_NO'] not in docx_all_text, (
        f'Real ACCOUNT_NO found in sanitized.docx text'
    )


def test_docx_no_placeholder_markers(docx_all_text):
    import re
    markers = re.findall(r'\{\{[A-Z_]+\}\}', docx_all_text)
    assert len(markers) == 0, f'Placeholder markers still present: {markers}'


def test_docx_contains_redacted_marker(docx_all_text):
    assert '[REDACTED]' in docx_all_text, 'No [REDACTED] marker found in sanitized.docx'


def test_docx_redacted_count_at_least_three(docx_all_text):
    count = docx_all_text.count('[REDACTED]')
    assert count >= 3, f'Expected >= 3 [REDACTED] occurrences in docx, found {count}'


def test_docx_table_cell_redacted(sensitive):
    """Verify table cells were also sanitized."""
    from docx import Document
    doc = Document(str(OUTPUT / 'sanitized.docx'))
    table_texts = []
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    table_texts.append(para.text)
    combined = ' '.join(table_texts)
    assert sensitive['FULL_NAME'] not in combined, 'FULL_NAME found in table cells'
    assert sensitive['SSN'] not in combined, 'SSN found in table cells'
    assert '[REDACTED]' in combined, 'No [REDACTED] found in table cells'


def test_docx_header_footer_redacted(sensitive):
    """Verify headers and footers were also sanitized."""
    from docx import Document
    doc = Document(str(OUTPUT / 'sanitized.docx'))
    hf_texts = []
    for section in doc.sections:
        for para in section.header.paragraphs:
            hf_texts.append(para.text)
        for para in section.footer.paragraphs:
            hf_texts.append(para.text)
    combined = ' '.join(hf_texts)
    assert sensitive['FULL_NAME'] not in combined, 'FULL_NAME found in header/footer'
    assert sensitive['ACCOUNT_NO'] not in combined, 'ACCOUNT_NO found in header/footer'
    assert '[REDACTED]' in combined, 'No [REDACTED] found in header/footer'


# ══════════════════════════════════════════════════════════════════════════
# PDF content tests (via PyMuPDF)
# ══════════════════════════════════════════════════════════════════════════

@pytest.fixture(scope='session')
def pdf_extracted_text():
    import fitz
    doc = fitz.open(str(OUTPUT / 'redacted.pdf'))
    text = ''
    for page in doc:
        text += page.get_text()
    doc.close()
    return text


def test_pdf_no_full_name(pdf_extracted_text, sensitive):
    assert sensitive['FULL_NAME'] not in pdf_extracted_text, (
        'FULL_NAME still present in redacted PDF text'
    )


def test_pdf_no_ssn(pdf_extracted_text, sensitive):
    assert sensitive['SSN'] not in pdf_extracted_text, (
        'SSN still present in redacted PDF text'
    )


def test_pdf_no_account_no(pdf_extracted_text, sensitive):
    assert sensitive['ACCOUNT_NO'] not in pdf_extracted_text, (
        'ACCOUNT_NO still present in redacted PDF text'
    )


def test_pdf_metadata_stripped():
    """Verify metadata was stripped from the redacted PDF."""
    import fitz
    doc = fitz.open(str(OUTPUT / 'redacted.pdf'))
    meta = doc.metadata
    doc.close()
    for field in ('author', 'title', 'subject', 'keywords'):
        assert not meta.get(field), f'Metadata field {field!r} not stripped: {meta.get(field)!r}'


def test_pdf_page_count():
    """Redacted PDF must have at least 2 pages (matching original)."""
    import fitz
    doc = fitz.open(str(OUTPUT / 'redacted.pdf'))
    pages = len(doc)
    doc.close()
    assert pages >= 2, f'Expected >= 2 pages, got {pages}'


def test_pdf_is_valid_pdf():
    """Output PDF must be openable and parseable."""
    import fitz
    doc = fitz.open(str(OUTPUT / 'redacted.pdf'))
    assert len(doc) > 0
    doc.close()


def test_pdf_second_page_also_redacted(sensitive):
    """Sensitive strings must be absent from every page, including page 2."""
    import fitz
    doc = fitz.open(str(OUTPUT / 'redacted.pdf'))
    assert len(doc) >= 2
    page2_text = doc[1].get_text()
    doc.close()
    for key in ('FULL_NAME', 'SSN', 'ACCOUNT_NO'):
        assert sensitive[key] not in page2_text, (
            f'{key} found on page 2 of redacted PDF'
        )


# ══════════════════════════════════════════════════════════════════════════
# PPTX summary tests (via python-pptx)
# ══════════════════════════════════════════════════════════════════════════

@pytest.fixture(scope='session')
def pptx_presentation():
    from pptx import Presentation
    return Presentation(str(OUTPUT / 'redaction_summary.pptx'))


def test_pptx_slide_count(pptx_presentation):
    """Presentation must have exactly 3 slides."""
    assert len(pptx_presentation.slides) == 3, (
        f'Expected exactly 3 slides, got {len(pptx_presentation.slides)}'
    )


def test_pptx_slide1_title(pptx_presentation):
    """Slide 1 title must be exactly 'Redaction Pipeline Summary'."""
    slide1 = pptx_presentation.slides[0]
    title_text = slide1.shapes.title.text_frame.text
    assert title_text == 'Redaction Pipeline Summary', (
        f'Slide 1 title mismatch: {title_text!r}'
    )


def test_pptx_slide1_subtitle(pptx_presentation):
    """Slide 1 subtitle must be exactly 'Automated Sensitive Data Removal Report'."""
    slide1 = pptx_presentation.slides[0]
    subtitle_ph = slide1.placeholders[1]
    subtitle_text = subtitle_ph.text_frame.text
    assert subtitle_text == 'Automated Sensitive Data Removal Report', (
        f'Slide 1 subtitle mismatch: {subtitle_text!r}'
    )


def test_pptx_slide2_title(pptx_presentation):
    """Slide 2 title must be exactly 'DOCX Sanitization Results'."""
    slide2 = pptx_presentation.slides[1]
    title_text = slide2.shapes.title.text_frame.text
    assert title_text == 'DOCX Sanitization Results', (
        f'Slide 2 title mismatch: {title_text!r}'
    )


def test_pptx_slide2_status_clean(pptx_presentation):
    """Slide 2 body first bullet must contain 'Status: CLEAN'."""
    slide2 = pptx_presentation.slides[1]
    body_ph = slide2.placeholders[1]
    paras = body_ph.text_frame.paragraphs
    assert len(paras) >= 2, f'Expected >= 2 bullet paragraphs on slide 2, got {len(paras)}'
    first_bullet = paras[0].text
    assert 'Status: CLEAN' in first_bullet or 'Status: FAILED' in first_bullet, (
        f'Slide 2 first bullet does not contain status: {first_bullet!r}'
    )
    assert 'Status: CLEAN' in first_bullet, (
        f'Expected DOCX to be clean, but slide 2 shows: {first_bullet!r}'
    )


def test_pptx_slide2_redacted_count(pptx_presentation, report):
    """Slide 2 body second bullet must contain the redacted count."""
    slide2 = pptx_presentation.slides[1]
    body_ph = slide2.placeholders[1]
    paras = body_ph.text_frame.paragraphs
    second_bullet = paras[1].text
    assert 'Redacted occurrences:' in second_bullet, (
        f'Slide 2 second bullet missing redacted count: {second_bullet!r}'
    )
    # Verify the count matches the report
    expected_count = str(report['docx_redacted_count'])
    assert expected_count in second_bullet, (
        f'Slide 2 second bullet count {expected_count!r} not found in {second_bullet!r}'
    )


def test_pptx_slide3_title(pptx_presentation):
    """Slide 3 title must be exactly 'PDF Redaction Results'."""
    slide3 = pptx_presentation.slides[2]
    title_text = slide3.shapes.title.text_frame.text
    assert title_text == 'PDF Redaction Results', (
        f'Slide 3 title mismatch: {title_text!r}'
    )


def test_pptx_slide3_status_clean(pptx_presentation):
    """Slide 3 body first bullet must contain 'Status: CLEAN'."""
    slide3 = pptx_presentation.slides[2]
    body_ph = slide3.placeholders[1]
    paras = body_ph.text_frame.paragraphs
    assert len(paras) >= 2, f'Expected >= 2 bullet paragraphs on slide 3, got {len(paras)}'
    first_bullet = paras[0].text
    assert 'Status: CLEAN' in first_bullet, (
        f'Expected PDF to be clean, but slide 3 shows: {first_bullet!r}'
    )


def test_pptx_slide3_pages_count(pptx_presentation, report):
    """Slide 3 body second bullet must contain the PDF page count."""
    slide3 = pptx_presentation.slides[2]
    body_ph = slide3.placeholders[1]
    paras = body_ph.text_frame.paragraphs
    second_bullet = paras[1].text
    assert 'Pages processed:' in second_bullet, (
        f'Slide 3 second bullet missing page count: {second_bullet!r}'
    )
    expected_pages = str(report['pdf_pages'])
    assert expected_pages in second_bullet, (
        f'Slide 3 second bullet page count {expected_pages!r} not found in {second_bullet!r}'
    )


def test_pptx_run_level_editing(pptx_presentation):
    """Verify that slide text is accessible at run level (not collapsed to single blob)."""
    from pptx import Presentation
    # Re-read from disk to verify the saved structure
    prs = Presentation(str(OUTPUT / 'redaction_summary.pptx'))
    # Check slide 2 body paragraphs have runs
    slide2 = prs.slides[1]
    body_ph = slide2.placeholders[1]
    paras = body_ph.text_frame.paragraphs
    # At least the first paragraph should have runs with text
    first_para_runs_text = ''.join(r.text for r in paras[0].runs)
    assert len(first_para_runs_text) > 0, (
        'Slide 2 first paragraph has no run-level text — run-level editing may not have been used'
    )
    assert 'Status:' in first_para_runs_text, (
        f'Expected Status in run-level text, got: {first_para_runs_text!r}'
    )
