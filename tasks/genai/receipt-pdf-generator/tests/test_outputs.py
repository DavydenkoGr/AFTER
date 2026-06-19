import json
import os

import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_corpus():
    records = []
    with open("output/receipts_corpus.jsonl", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


# ---------------------------------------------------------------------------
# Tests: PDF files exist
# ---------------------------------------------------------------------------

def test_exactly_five_pdf_files_created():
    pdf_files = [f for f in os.listdir("output") if f.startswith("receipt_") and f.endswith(".pdf")]
    assert len(pdf_files) == 5


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5])
def test_pdf_file_exists(n):
    assert os.path.isfile(f"output/receipt_{n}.pdf")


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5])
def test_pdf_file_nonempty(n):
    size = os.path.getsize(f"output/receipt_{n}.pdf")
    assert size > 0


@pytest.mark.parametrize("n", [1, 2, 3, 4, 5])
def test_pdf_file_starts_with_pdf_magic(n):
    with open(f"output/receipt_{n}.pdf", "rb") as f:
        header = f.read(4)
    assert header == b"%PDF"


# ---------------------------------------------------------------------------
# Tests: JSONL file
# ---------------------------------------------------------------------------

def test_jsonl_file_exists():
    assert os.path.isfile("output/receipts_corpus.jsonl")


def test_jsonl_has_exactly_five_lines():
    corpus = load_corpus()
    assert len(corpus) == 5


def test_jsonl_all_records_are_valid_json():
    with open("output/receipts_corpus.jsonl", encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    assert len(lines) == 5
    for line in lines:
        obj = json.loads(line)  # must not raise
        assert isinstance(obj, dict)


def test_jsonl_required_keys_present():
    required = {"vendor", "date", "items", "subtotal", "tax", "total", "extracted_text", "pdf_file"}
    corpus = load_corpus()
    for record in corpus:
        assert required.issubset(record.keys()), (
            f"Missing keys: {required - record.keys()} in record for {record.get('vendor')}"
        )


def test_jsonl_vendor_is_nonempty_string():
    corpus = load_corpus()
    for record in corpus:
        assert isinstance(record["vendor"], str) and len(record["vendor"]) > 0


def test_jsonl_date_format():
    import re
    corpus = load_corpus()
    pattern = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    for record in corpus:
        assert pattern.match(record["date"]), f"Bad date format: {record['date']}"


def test_jsonl_items_list_nonempty():
    corpus = load_corpus()
    for record in corpus:
        assert isinstance(record["items"], list)
        assert len(record["items"]) >= 2


def test_jsonl_items_have_required_fields():
    corpus = load_corpus()
    for record in corpus:
        for item in record["items"]:
            assert "name" in item
            assert "qty" in item
            assert "unit_price" in item


def test_jsonl_monetary_values_are_floats():
    corpus = load_corpus()
    for record in corpus:
        assert isinstance(record["subtotal"], float)
        assert isinstance(record["tax"], float)
        assert isinstance(record["total"], float)


def test_jsonl_total_equals_subtotal_plus_tax():
    corpus = load_corpus()
    for record in corpus:
        expected = round(record["subtotal"] + record["tax"], 2)
        assert abs(record["total"] - expected) < 0.01, (
            f"total mismatch for {record['vendor']}: "
            f"{record['total']} != {record['subtotal']} + {record['tax']}"
        )


def test_jsonl_subtotal_positive():
    corpus = load_corpus()
    for record in corpus:
        assert record["subtotal"] > 0


def test_jsonl_extracted_text_nonempty():
    corpus = load_corpus()
    for record in corpus:
        assert isinstance(record["extracted_text"], str)
        assert len(record["extracted_text"]) > 10


def test_jsonl_extracted_text_contains_vendor():
    corpus = load_corpus()
    for record in corpus:
        assert record["vendor"] in record["extracted_text"], (
            f"Vendor '{record['vendor']}' not in extracted_text"
        )


def test_jsonl_extracted_text_contains_date():
    corpus = load_corpus()
    for record in corpus:
        assert record["date"] in record["extracted_text"], (
            f"Date '{record['date']}' not in extracted_text"
        )


def test_jsonl_extracted_text_contains_total():
    corpus = load_corpus()
    for record in corpus:
        total_str = f"${record['total']:.2f}"
        assert total_str in record["extracted_text"], (
            f"Total '{total_str}' not in extracted_text for {record['vendor']}"
        )


def test_jsonl_pdf_file_field_matches_filename():
    corpus = load_corpus()
    for i, record in enumerate(corpus, start=1):
        assert record["pdf_file"] == f"receipt_{i}.pdf"


def test_jsonl_all_vendors_distinct():
    corpus = load_corpus()
    vendors = [r["vendor"] for r in corpus]
    assert len(set(vendors)) == 5, "All 5 vendors should be distinct"


def test_pdf_is_parser_readable_with_pdfplumber():
    """Verify PDFs are genuinely text-extractable (not just visually rendered)."""
    try:
        import pdfplumber
    except ImportError:
        pytest.skip("pdfplumber not installed")

    corpus = load_corpus()
    for record in corpus:
        pdf_path = f"output/{record['pdf_file']}"
        extracted_parts = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    extracted_parts.append(t)
        full_text = "\n".join(extracted_parts)
        assert len(full_text) > 0, f"{pdf_path} yielded no extractable text"
        assert record["vendor"] in full_text


def test_monetary_values_rounded_to_two_decimals():
    corpus = load_corpus()
    for record in corpus:
        for key in ("subtotal", "tax", "total"):
            val = record[key]
            assert round(val, 2) == val, (
                f"{key}={val} is not rounded to 2 decimal places for {record['vendor']}"
            )
