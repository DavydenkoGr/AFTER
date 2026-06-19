"""Artifact-based tests for filled Word template outputs."""

import json
from pathlib import Path

from docx import Document

TASK_ROOT = Path(__file__).resolve().parents[1]
OUT = TASK_ROOT / "output"
EXPECTED = {
    "filled_splits.docx": ["John", "Doe"],
    "filled_table.docx": ["Jane Smith", "Engineering", "Nested Data"],
    "filled_header.docx": ["Acme Corp"],
    "filled_footer.docx": ["Confidential", "Page 1"],
    "filled_simple.docx": ["Alice", "Johnson", "Tech Inc", "12345"],
}
KNOWN_PLACEHOLDERS = {
    "filled_splits.docx": ["FIRST_NAME", "LAST_NAME"],
    "filled_table.docx": ["EMPLOYEE_NAME", "DEPARTMENT", "NESTED_VALUE"],
    "filled_header.docx": ["COMPANY_NAME"],
    "filled_footer.docx": ["FOOTER_TEXT", "PAGE_NUMBER"],
    "filled_simple.docx": ["FIRST_NAME", "LAST_NAME", "COMPANY_NAME", "USER_ID"],
}


def collect_text(path: Path) -> str:
    doc = Document(path)
    chunks = []
    chunks.extend(paragraph.text for paragraph in doc.paragraphs)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                chunks.append(cell.text)
                for nested in cell.tables:
                    for nested_row in nested.rows:
                        for nested_cell in nested_row.cells:
                            chunks.append(nested_cell.text)
    for section in doc.sections:
        chunks.extend(paragraph.text for paragraph in section.header.paragraphs)
        chunks.extend(paragraph.text for paragraph in section.footer.paragraphs)
    return "\n".join(chunks)


def results() -> dict:
    return json.loads((OUT / "fill_results.json").read_text(encoding="utf-8"))


def test_all_expected_output_files_exist_and_are_valid_docx():
    for name in EXPECTED:
        path = OUT / name
        assert path.exists(), name
        assert Document(path) is not None


def test_fill_results_json_reports_all_successes():
    data = results()
    assert "results" in data
    records = {item["output"]: item for item in data["results"]}
    assert set(records) == set(EXPECTED)
    for item in records.values():
        assert item["status"] == "success"
        assert item["error"] is None


def test_expected_values_appear_in_each_output_document():
    for name, values in EXPECTED.items():
        text = collect_text(OUT / name)
        for value in values:
            assert value in text, f"{value!r} missing from {name}"


def test_known_placeholders_are_removed_from_outputs():
    for name, keys in KNOWN_PLACEHOLDERS.items():
        text = collect_text(OUT / name)
        for key in keys:
            assert "{{" + key + "}}" not in text, f"{key} still present in {name}"
