#!/usr/bin/env python3
"""Pytest tests for the golden-set extraction solution."""

import json
from pathlib import Path

import pytest

EXPECTED_QA = [
    ("What is the capital of France?", "Paris"),
    ("What is 2 + 2?", "4"),
    ("Who wrote Hamlet?", "William Shakespeare"),
    ("What is the speed of light?", "299,792,458 m/s"),
    ("What planet is closest to the Sun?", "Mercury"),
    ("What is the chemical symbol for water?", "H2O"),
    ("How many continents are there?", "7"),
    ("What is the largest ocean?", "Pacific Ocean"),
    ("Who painted the Mona Lisa?", "Leonardo da Vinci"),
    ("What is the boiling point of water in Celsius?", "100"),
    ("What is the tallest mountain on Earth?", "Mount Everest"),
    ("How many sides does a hexagon have?", "6"),
    ("What is the powerhouse of the cell?", "Mitochondria"),
    ("What year did World War II end?", "1945"),
    ("What is the square root of 144?", "12"),
    ("What gas do plants absorb from the atmosphere?", "Carbon dioxide"),
    ("Who developed the theory of relativity?", "Albert Einstein"),
    ("What is the largest planet in our solar system?", "Jupiter"),
    ("What is the hardest natural substance?", "Diamond"),
    ("How many bones are in the adult human body?", "206"),
    ("What is the currency of Japan?", "Yen"),
    ("Who invented the telephone?", "Alexander Graham Bell"),
    ("What is the smallest prime number?", "2"),
    ("What ocean lies between Europe and North America?", "Atlantic Ocean"),
    ("What is the chemical symbol for gold?", "Au"),
    ("How many degrees are in a right angle?", "90"),
    ("What is the longest river in the world?", "Nile"),
    ("Who was the first person to walk on the Moon?", "Neil Armstrong"),
    ("What is the freezing point of water in Fahrenheit?", "32"),
    ("What is the national language of Brazil?", "Portuguese"),
]


@pytest.fixture(scope="module")
def golden_set():
    """Load and return the parsed golden_set.json."""
    path = Path("output/golden_set.json")
    assert path.exists(), "golden_set.json was not created"
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


# ── Basic execution ──────────────────────────────────────────────────────────

def test_golden_set_file_exists():
    assert Path("output/golden_set.json").exists()


def test_golden_set_is_valid_json():
    with open("output/golden_set.json", encoding="utf-8") as fh:
        data = json.load(fh)
    assert isinstance(data, list)


# ── Record count ─────────────────────────────────────────────────────────────

def test_exactly_30_records(golden_set):
    assert len(golden_set) == 30, f"Expected 30 records, got {len(golden_set)}"


# ── Schema / field presence ──────────────────────────────────────────────────

def test_all_records_have_question_key(golden_set):
    for i, rec in enumerate(golden_set):
        assert "question" in rec, f"Record {i} missing 'question'"


def test_all_records_have_answer_key(golden_set):
    for i, rec in enumerate(golden_set):
        assert "answer" in rec, f"Record {i} missing 'answer'"


def test_all_records_have_page_key(golden_set):
    for i, rec in enumerate(golden_set):
        assert "page" in rec, f"Record {i} missing 'page'"


def test_all_records_have_exactly_three_keys(golden_set):
    for i, rec in enumerate(golden_set):
        assert set(rec.keys()) == {"question", "answer", "page"}, (
            f"Record {i} has unexpected keys: {set(rec.keys())}"
        )


# ── Value types ──────────────────────────────────────────────────────────────

def test_question_values_are_strings(golden_set):
    for i, rec in enumerate(golden_set):
        assert isinstance(rec["question"], str), f"Record {i} question is not a string"


def test_answer_values_are_strings(golden_set):
    for i, rec in enumerate(golden_set):
        assert isinstance(rec["answer"], str), f"Record {i} answer is not a string"


def test_page_values_are_integers(golden_set):
    for i, rec in enumerate(golden_set):
        assert isinstance(rec["page"], int), f"Record {i} page is not an int"


# ── No blank / whitespace values ─────────────────────────────────────────────

def test_no_empty_questions(golden_set):
    for i, rec in enumerate(golden_set):
        assert rec["question"].strip() != "", f"Record {i} has empty question"


def test_no_empty_answers(golden_set):
    for i, rec in enumerate(golden_set):
        assert rec["answer"].strip() != "", f"Record {i} has empty answer"


# ── No header rows leaked in ──────────────────────────────────────────────────

def test_no_header_rows_in_output(golden_set):
    for i, rec in enumerate(golden_set):
        assert rec["question"] != "Question", (
            f"Record {i} is a header row (question='Question')"
        )
        assert rec["answer"] != "Answer", (
            f"Record {i} is a header row (answer='Answer')"
        )


# ── Whitespace stripped ───────────────────────────────────────────────────────

def test_questions_are_stripped(golden_set):
    for i, rec in enumerate(golden_set):
        assert rec["question"] == rec["question"].strip(), (
            f"Record {i} question has leading/trailing whitespace"
        )


def test_answers_are_stripped(golden_set):
    for i, rec in enumerate(golden_set):
        assert rec["answer"] == rec["answer"].strip(), (
            f"Record {i} answer has leading/trailing whitespace"
        )


# ── Page numbers are positive ─────────────────────────────────────────────────

def test_page_numbers_are_positive(golden_set):
    for i, rec in enumerate(golden_set):
        assert rec["page"] >= 1, f"Record {i} has non-positive page number {rec['page']}"


# ── Content correctness ───────────────────────────────────────────────────────

def test_all_expected_questions_present(golden_set):
    extracted_questions = {rec["question"] for rec in golden_set}
    for q, _ in EXPECTED_QA:
        assert q in extracted_questions, f"Missing question: {q!r}"


def test_all_expected_answers_present(golden_set):
    extracted_answers = {rec["answer"] for rec in golden_set}
    for _, a in EXPECTED_QA:
        assert a in extracted_answers, f"Missing answer: {a!r}"


def test_question_answer_pairs_match(golden_set):
    qa_map = {rec["question"]: rec["answer"] for rec in golden_set}
    for q, a in EXPECTED_QA:
        assert q in qa_map, f"Question not found: {q!r}"
        assert qa_map[q] == a, (
            f"Wrong answer for {q!r}: expected {a!r}, got {qa_map[q]!r}"
        )


def test_order_preserved(golden_set):
    """Records must appear in the same order as EXPECTED_QA."""
    extracted_questions = [rec["question"] for rec in golden_set]
    expected_questions = [q for q, _ in EXPECTED_QA]
    assert extracted_questions == expected_questions, (
        "Order of records does not match expected order"
    )


# ── Multi-page coverage ───────────────────────────────────────────────────────

def test_records_span_multiple_pages(golden_set):
    pages_seen = {rec["page"] for rec in golden_set}
    assert len(pages_seen) > 1, (
        f"All records are on a single page ({pages_seen}); expected multi-page"
    )
