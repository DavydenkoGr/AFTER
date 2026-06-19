import re
from pathlib import Path

TASK_ROOT = Path(__file__).resolve().parent.parent
OUTPUT = TASK_ROOT / 'output'


# ── Helper: expected employees (mirrors the generated input fixture) ───────────────────
EXPECTED_EMPLOYEES = [
    {'name': 'Alice Johnson', 'department': 'Engineering', 'salary': 95000, 'hire_date': '2019-03-15'},
    {'name': 'Bob Martinez', 'department': 'Marketing', 'salary': 72000, 'hire_date': '2020-07-01'},
    {'name': 'Carol White', 'department': 'Finance', 'salary': 88500, 'hire_date': '2018-11-20'},
    {'name': 'David Lee', 'department': 'Engineering', 'salary': 102000, 'hire_date': '2017-05-10'},
    {'name': 'Eva Brown', 'department': 'HR', 'salary': 65000, 'hire_date': '2021-01-25'},
    {'name': 'Frank Davis', 'department': 'Marketing', 'salary': 78000, 'hire_date': '2019-09-30'},
]


def safe_name(name):
    return name.replace(' ', '_')


# ── Test 1: All Word documents exist ─────────────────────────────────────────
def test_word_docs_exist():
    for emp in EXPECTED_EMPLOYEES:
        p = OUTPUT / f"{safe_name(emp['name'])}_report.docx"
        assert p.exists(), f"Missing Word doc: {p.name}"


# ── Test 2: All PDF files exist ───────────────────────────────────────────────
def test_pdf_files_exist():
    for emp in EXPECTED_EMPLOYEES:
        p = OUTPUT / f"{safe_name(emp['name'])}_report.pdf"
        assert p.exists(), f"Missing PDF: {p.name}"


# ── Test 3: summary.txt exists ────────────────────────────────────────────────
def test_summary_txt_exists():
    assert (OUTPUT / 'summary.txt').exists()


# ── Test 4: summary.txt has correct number of lines ──────────────────────────
def test_summary_txt_line_count():
    lines = (OUTPUT / 'summary.txt').read_text(encoding='utf-8').strip().splitlines()
    assert len(lines) == len(EXPECTED_EMPLOYEES)


# ── Test 5: summary.txt contains correct names and departments ────────────────
def test_summary_txt_content():
    text = (OUTPUT / 'summary.txt').read_text(encoding='utf-8')
    for emp in EXPECTED_EMPLOYEES:
        assert emp['name'] in text, f"Name {emp['name']} missing from summary.txt"
        assert emp['department'] in text, f"Dept {emp['department']} missing from summary.txt"


# ── Test 6: summary.txt pipe-delimited format ─────────────────────────────────
def test_summary_txt_format():
    lines = (OUTPUT / 'summary.txt').read_text(encoding='utf-8').strip().splitlines()
    for line in lines:
        parts = line.split('|')
        assert len(parts) == 4, f"Expected 4 pipe-separated fields, got: {line}"


# ── Test 7: Word docs contain correct employee name ───────────────────────────
def test_word_doc_contains_name():
    from docx import Document
    for emp in EXPECTED_EMPLOYEES:
        path = OUTPUT / f"{safe_name(emp['name'])}_report.docx"
        doc = Document(str(path))
        full_text = ' '.join(p.text for p in doc.paragraphs)
        assert emp['name'] in full_text, f"Name not found in {path.name}: {full_text!r}"


# ── Test 8: Word docs contain correct department ──────────────────────────────
def test_word_doc_contains_department():
    from docx import Document
    for emp in EXPECTED_EMPLOYEES:
        path = OUTPUT / f"{safe_name(emp['name'])}_report.docx"
        doc = Document(str(path))
        full_text = ' '.join(p.text for p in doc.paragraphs)
        assert emp['department'] in full_text, f"Dept not found in {path.name}"


# ── Test 9: Word docs contain salary value ────────────────────────────────────
def test_word_doc_contains_salary():
    from docx import Document
    for emp in EXPECTED_EMPLOYEES:
        path = OUTPUT / f"{safe_name(emp['name'])}_report.docx"
        doc = Document(str(path))
        full_text = ' '.join(p.text for p in doc.paragraphs)
        assert str(emp['salary']) in full_text or str(int(emp['salary'])) in full_text, \
            f"Salary {emp['salary']} not found in {path.name}"


# ── Test 10: Word docs have no remaining placeholders ─────────────────────────
def test_word_doc_no_placeholders():
    from docx import Document
    for emp in EXPECTED_EMPLOYEES:
        path = OUTPUT / f"{safe_name(emp['name'])}_report.docx"
        doc = Document(str(path))
        full_text = ' '.join(p.text for p in doc.paragraphs)
        assert '{{' not in full_text, f"Unreplaced placeholder in {path.name}: {full_text!r}"
        assert '}}' not in full_text, f"Unreplaced placeholder in {path.name}: {full_text!r}"


# ── Test 11: PDF files are valid (non-empty, parseable) ───────────────────────
def test_pdf_files_valid():
    import fitz
    for emp in EXPECTED_EMPLOYEES:
        path = OUTPUT / f"{safe_name(emp['name'])}_report.pdf"
        doc = fitz.open(str(path))
        assert doc.page_count >= 1, f"PDF has no pages: {path.name}"
        doc.close()


# ── Test 12: PDF text does NOT contain full employee name (redacted) ──────────
def test_pdf_name_redacted():
    import pdfplumber
    for emp in EXPECTED_EMPLOYEES:
        path = OUTPUT / f"{safe_name(emp['name'])}_report.pdf"
        with pdfplumber.open(str(path)) as pdf:
            all_text = ''.join(
                page.extract_text() or '' for page in pdf.pages
            )
        assert emp['name'] not in all_text, \
            f"Full name '{emp['name']}' still present in redacted PDF {path.name}. Text: {all_text!r}"


# ── Test 13: PDF text does NOT contain salary figure (redacted) ───────────────
def test_pdf_salary_redacted():
    import pdfplumber
    for emp in EXPECTED_EMPLOYEES:
        path = OUTPUT / f"{safe_name(emp['name'])}_report.pdf"
        with pdfplumber.open(str(path)) as pdf:
            all_text = ''.join(
                page.extract_text() or '' for page in pdf.pages
            )
        salary_str = str(emp['salary'])
        int_salary_str = str(int(emp['salary']))
        assert salary_str not in all_text and int_salary_str not in all_text, \
            f"Salary '{emp['salary']}' still present in redacted PDF {path.name}. Text: {all_text!r}"


# ── Test 14: PDF text DOES contain department name (not redacted) ─────────────
def test_pdf_department_present():
    import pdfplumber
    for emp in EXPECTED_EMPLOYEES:
        path = OUTPUT / f"{safe_name(emp['name'])}_report.pdf"
        with pdfplumber.open(str(path)) as pdf:
            all_text = ''.join(
                page.extract_text() or '' for page in pdf.pages
            )
        assert emp['department'] in all_text, \
            f"Department '{emp['department']}' missing from PDF {path.name}. Text: {all_text!r}"


# ── Test 15: PDF redaction is true (fitz re-extraction also shows absence) ────
def test_pdf_fitz_reextraction_name_absent():
    import fitz
    for emp in EXPECTED_EMPLOYEES:
        path = OUTPUT / f"{safe_name(emp['name'])}_report.pdf"
        doc = fitz.open(str(path))
        all_text = ''.join(page.get_text() for page in doc)
        doc.close()
        assert emp['name'] not in all_text, \
            f"Name '{emp['name']}' found via fitz in {path.name} — redaction may be overlay only"


# ── Test 16: PDF redaction is true (fitz re-extraction salary absent) ─────────
def test_pdf_fitz_reextraction_salary_absent():
    import fitz
    for emp in EXPECTED_EMPLOYEES:
        path = OUTPUT / f"{safe_name(emp['name'])}_report.pdf"
        doc = fitz.open(str(path))
        all_text = ''.join(page.get_text() for page in doc)
        doc.close()
        salary_str = str(emp['salary'])
        int_salary_str = str(int(emp['salary']))
        assert salary_str not in all_text and int_salary_str not in all_text, \
            f"Salary '{emp['salary']}' found via fitz in {path.name} — redaction may be overlay only"


# ── Test 17: Word doc hire_date is present ────────────────────────────────────
def test_word_doc_contains_hire_date():
    from docx import Document
    for emp in EXPECTED_EMPLOYEES:
        path = OUTPUT / f"{safe_name(emp['name'])}_report.docx"
        doc = Document(str(path))
        full_text = ' '.join(p.text for p in doc.paragraphs)
        # hire_date may be stored as date object or string; check year at minimum
        year = emp['hire_date'][:4]
        assert year in full_text, f"Hire date year {year} not found in {path.name}"


# ── Test 18: Each employee's Word doc is distinct ─────────────────────────────
def test_word_docs_are_distinct():
    from docx import Document
    texts = []
    for emp in EXPECTED_EMPLOYEES:
        path = OUTPUT / f"{safe_name(emp['name'])}_report.docx"
        doc = Document(str(path))
        texts.append(' '.join(p.text for p in doc.paragraphs))
    # All texts should be unique
    assert len(set(texts)) == len(texts), "Some Word docs have identical content"


# ── Test 19: summary.txt order matches Excel row order ────────────────────────
def test_summary_txt_order():
    lines = (OUTPUT / 'summary.txt').read_text(encoding='utf-8').strip().splitlines()
    for i, (line, emp) in enumerate(zip(lines, EXPECTED_EMPLOYEES)):
        assert line.startswith(emp['name']), \
            f"Row {i}: expected name '{emp['name']}', got line: {line!r}"


# ── Test 20: PDF files are non-trivially sized (not empty/stub) ───────────────
def test_pdf_files_nontrivial_size():
    for emp in EXPECTED_EMPLOYEES:
        path = OUTPUT / f"{safe_name(emp['name'])}_report.pdf"
        size = path.stat().st_size
        assert size > 1000, f"PDF {path.name} is suspiciously small: {size} bytes"
