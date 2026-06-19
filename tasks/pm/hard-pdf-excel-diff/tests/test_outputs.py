"""Tests for pdf-excel-diff task.

Verifies correct identification of deleted and modified employee records.
Adapted from SkillsBench: tasks/pdf-excel-diff/tests/test_outputs.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

OUTPUT_FILE = Path("output/diff_report.json")
AUDIT_FILE = Path("output/diff_audit.json")
EXPECTED_FILE = Path(__file__).parent / "expected_output.json"


@pytest.fixture(scope="session", autouse=True)
def run_solution():
    """Generate data and run solution before tests."""
    pass


class TestFileExists:
    def test_output_file_exists(self):
        assert OUTPUT_FILE.exists(), f"Output file not found at {OUTPUT_FILE}"

    def test_output_file_valid_json(self):
        assert OUTPUT_FILE.exists(), "Output file does not exist"
        with open(OUTPUT_FILE) as f:
            try:
                json.load(f)
            except json.JSONDecodeError as e:
                pytest.fail(f"Output file is not valid JSON: {e}")

    def test_output_has_required_keys(self):
        assert OUTPUT_FILE.exists(), "Output file does not exist"
        with open(OUTPUT_FILE) as f:
            data = json.load(f)
        assert "deleted_employees" in data, "Missing 'deleted_employees' key"
        assert "modified_employees" in data, "Missing 'modified_employees' key"
        assert isinstance(data["deleted_employees"], list)
        assert isinstance(data["modified_employees"], list)

    def test_audit_file_exists_and_matches_counts(self):
        assert AUDIT_FILE.exists(), "Missing diff_audit.json"
        with open(OUTPUT_FILE) as f:
            output = json.load(f)
        with open(AUDIT_FILE) as f:
            audit = json.load(f)
        assert audit["deleted_count"] == len(output["deleted_employees"])
        assert audit["modified_count"] == len(output["modified_employees"])
        # Row counts must be positive ints; relative size is not part of the contract.
        assert isinstance(audit["pdf_rows"], int) and audit["pdf_rows"] > 0
        assert isinstance(audit["excel_rows"], int) and audit["excel_rows"] > 0
        assert set(audit["numeric_fields"]) == {"Salary", "Years", "Score"}
        assert audit["sort_keys"] == ["id", "field"]


class TestDeletedEmployees:
    def test_correct_deleted_count(self):
        with open(OUTPUT_FILE) as f:
            output = json.load(f)
        with open(EXPECTED_FILE) as f:
            expected = json.load(f)
        assert len(output["deleted_employees"]) == len(expected["deleted_employees"]), \
            f"Expected {len(expected['deleted_employees'])} deleted, found {len(output['deleted_employees'])}"

    def test_correct_deleted_ids(self):
        with open(OUTPUT_FILE) as f:
            output = json.load(f)
        with open(EXPECTED_FILE) as f:
            expected = json.load(f)
        output_ids = set(output["deleted_employees"])
        expected_ids = set(expected["deleted_employees"])
        missing = expected_ids - output_ids
        extra = output_ids - expected_ids
        assert not missing, f"Failed to detect deleted: {missing}"
        assert not extra, f"Incorrectly marked as deleted: {extra}"


class TestModifiedEmployees:
    def test_correct_modified_count(self):
        with open(OUTPUT_FILE) as f:
            output = json.load(f)
        with open(EXPECTED_FILE) as f:
            expected = json.load(f)
        assert len(output["modified_employees"]) == len(expected["modified_employees"]), \
            f"Expected {len(expected['modified_employees'])} modifications, found {len(output['modified_employees'])}"

    def test_modified_employee_structure(self):
        with open(OUTPUT_FILE) as f:
            output = json.load(f)
        for mod in output["modified_employees"]:
            assert "id" in mod, "Missing 'id'"
            assert "field" in mod, "Missing 'field'"
            assert "old_value" in mod, "Missing 'old_value'"
            assert "new_value" in mod, "Missing 'new_value'"

    def test_correct_modified_ids(self):
        with open(OUTPUT_FILE) as f:
            output = json.load(f)
        with open(EXPECTED_FILE) as f:
            expected = json.load(f)
        output_ids = {m["id"] for m in output["modified_employees"]}
        expected_ids = {m["id"] for m in expected["modified_employees"]}
        missing = expected_ids - output_ids
        extra = output_ids - expected_ids
        assert not missing, f"Failed to detect modifications for: {missing}"
        assert not extra, f"Incorrectly detected modifications for: {extra}"

    def test_correct_modified_fields(self):
        with open(OUTPUT_FILE) as f:
            output = json.load(f)
        with open(EXPECTED_FILE) as f:
            expected = json.load(f)
        expected_by_id = {m["id"]: m for m in expected["modified_employees"]}
        output_by_id = {m["id"]: m for m in output["modified_employees"]}
        for emp_id, exp_mod in expected_by_id.items():
            if emp_id in output_by_id:
                out_mod = output_by_id[emp_id]
                assert out_mod["field"] == exp_mod["field"], \
                    f"{emp_id}: expected field '{exp_mod['field']}', got '{out_mod['field']}'"

    def test_correct_modified_values(self):
        with open(OUTPUT_FILE) as f:
            output = json.load(f)
        with open(EXPECTED_FILE) as f:
            expected = json.load(f)
        expected_by_id = {m["id"]: m for m in expected["modified_employees"]}
        output_by_id = {m["id"]: m for m in output["modified_employees"]}
        for emp_id, exp_mod in expected_by_id.items():
            if emp_id in output_by_id:
                out_mod = output_by_id[emp_id]
                for key in ("old_value", "new_value"):
                    exp_val = exp_mod[key]
                    out_val = out_mod[key]
                    if isinstance(exp_val, (int, float)) and isinstance(out_val, (int, float)):
                        assert abs(exp_val - out_val) < 0.01, \
                            f"{emp_id} {key}: expected {exp_val}, got {out_val}"
                    else:
                        assert str(exp_val) == str(out_val), \
                            f"{emp_id} {key}: expected '{exp_val}', got '{out_val}'"


class TestIntegration:
    def test_full_comparison(self):
        with open(OUTPUT_FILE) as f:
            output = json.load(f)
        with open(EXPECTED_FILE) as f:
            expected = json.load(f)
        assert set(output["deleted_employees"]) == set(expected["deleted_employees"]), \
            "Deleted employees do not match"
        assert len(output["modified_employees"]) == len(expected["modified_employees"]), \
            "Modified count mismatch"
        expected_mods = {(m["id"], m["field"]): m for m in expected["modified_employees"]}
        output_mods = {(m["id"], m["field"]): m for m in output["modified_employees"]}
        assert set(expected_mods.keys()) == set(output_mods.keys()), \
            "Modified employee/field combinations do not match"
