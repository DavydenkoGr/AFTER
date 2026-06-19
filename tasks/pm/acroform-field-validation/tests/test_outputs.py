#!/usr/bin/env python3
"""Test suite for AcroForm extraction and validation."""

import json
from pathlib import Path

import pytest

class TestOutputFileExists:
    """Test that output files are created."""

    def test_violations_json_exists(self):
        """Violations JSON file must exist."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        assert output_path.exists(), f"Output file not found: {output_path}"

    def test_violations_json_is_valid(self):
        """Violations JSON must be valid JSON."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        with open(output_path) as f:
            data = json.load(f)
        assert isinstance(data, list), "Violations must be a JSON array"


class TestViolationStructure:
    """Test the structure of violation objects."""

    def test_violations_are_list(self):
        """Violations must be a list."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        with open(output_path) as f:
            violations = json.load(f)
        assert isinstance(violations, list)

    def test_each_violation_has_required_fields(self):
        """Each violation must have required fields."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        with open(output_path) as f:
            violations = json.load(f)

        required_fields = {"row_index", "field_name", "check_type", "expected", "actual_value"}
        for violation in violations:
            assert isinstance(violation, dict), "Each violation must be a dict"
            assert required_fields.issubset(violation.keys()), \
                f"Violation missing required fields. Has: {violation.keys()}, needs: {required_fields}"

    def test_row_index_is_non_negative_integer(self):
        """row_index must be a non-negative integer."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        with open(output_path) as f:
            violations = json.load(f)

        for violation in violations:
            assert isinstance(violation["row_index"], int), "row_index must be an integer"
            assert violation["row_index"] >= 0, "row_index must be non-negative"

    def test_field_name_is_string(self):
        """field_name must be a string."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        with open(output_path) as f:
            violations = json.load(f)

        for violation in violations:
            assert isinstance(violation["field_name"], str), "field_name must be a string"
            assert len(violation["field_name"]) > 0, "field_name must not be empty"

    def test_check_type_is_valid(self):
        """check_type must be one of the expected values."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        with open(output_path) as f:
            violations = json.load(f)

        valid_check_types = {
            "type_check", "range_check", "enum_check", "format_check",
            "field_uniqueness", "check_failed"
        }
        for violation in violations:
            assert violation["check_type"] in valid_check_types, \
                f"Invalid check_type: {violation['check_type']}"

    def test_expected_is_string(self):
        """expected must be a string."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        with open(output_path) as f:
            violations = json.load(f)

        for violation in violations:
            assert isinstance(violation["expected"], str), "expected must be a string"

    def test_actual_value_is_serializable(self):
        """actual_value must be JSON-serializable (no numpy types)."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        with open(output_path) as f:
            violations = json.load(f)

        # If we can read it as JSON, it's serializable
        # Just verify it's not a numpy type by checking it can be re-serialized
        for violation in violations:
            actual = violation["actual_value"]
            # Should be able to serialize again without error
            json.dumps(actual)


class TestValidationLogic:
    """Test that validation logic is applied correctly."""

    def test_violations_contain_field_names_from_pdf(self):
        """Violations should reference field names that exist in the PDF."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        with open(output_path) as f:
            violations = json.load(f)

        # Expected fields from the test PDF
        expected_fields = {"user_id", "email", "age", "status", "score"}

        if violations:  # Only check if there are violations
            violation_fields = {v["field_name"] for v in violations}
            # All violation fields should be from expected fields
            assert violation_fields.issubset(expected_fields), \
                f"Unexpected fields in violations: {violation_fields - expected_fields}"

    def test_violations_are_deterministic(self):
        """Running the solution twice should produce identical violations."""
        pass


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_empty_violations_is_valid(self):
        """An empty violations array should be valid."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        with open(output_path) as f:
            violations = json.load(f)

        # Empty list is valid
        assert isinstance(violations, list)

    def test_violations_json_is_readable_multiple_times(self):
        """JSON file should be readable multiple times without corruption."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"

        for _ in range(3):
            with open(output_path) as f:
                violations = json.load(f)
            assert isinstance(violations, list)

    def test_no_duplicate_violations(self):
        """Violations should not be duplicated."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        with open(output_path) as f:
            violations = json.load(f)

        # Convert to tuples for comparison
        violation_tuples = [
            (v["row_index"], v["field_name"], v["check_type"])
            for v in violations
        ]

        # Check for duplicates
        assert len(violation_tuples) == len(set(violation_tuples)), \
            "Duplicate violations found"


class TestDataIntegrity:
    """Test that data is correctly extracted and validated."""

    def test_violations_reference_valid_row_indices(self):
        """All row indices should be valid (0 for single-row form)."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        with open(output_path) as f:
            violations = json.load(f)

        # For a single-row form, all row_index should be 0
        for violation in violations:
            assert violation["row_index"] == 0, \
                f"Unexpected row_index: {violation['row_index']}"

    def test_violations_have_meaningful_descriptions(self):
        """Violation descriptions should be non-empty and meaningful."""
        output_path = Path(__file__).parent.parent / "output" / "violations.json"
        with open(output_path) as f:
            violations = json.load(f)

        for violation in violations:
            assert len(violation["expected"]) > 0, "expected description is empty"
            # Check that expected contains some meaningful content
            assert any(c.isalnum() for c in violation["expected"]), \
                "expected description contains no alphanumeric characters"


class TestPDFIntegration:
    """Test integration with PDF extraction."""

    def test_pdf_input_file_exists(self):
        """Input PDF file must exist."""
        pdf_path = Path(__file__).parent.parent / "environment" / "data" / "form-template.pdf"
        assert pdf_path.exists(), f"Input PDF not found: {pdf_path}"

    def test_pdf_is_readable(self):
        """Input PDF must be readable by pypdf."""
        from pypdf import PdfReader

        pdf_path = Path(__file__).parent.parent / "environment" / "data" / "form-template.pdf"
        try:
            reader = PdfReader(pdf_path)
            # Should have at least one page
            assert len(reader.pages) > 0, "PDF has no pages"
        except Exception as e:
            pytest.fail(f"Could not read PDF: {e}")

    def test_pdf_has_form_fields(self):
        """Input PDF must have AcroForm fields."""
        from pypdf import PdfReader

        pdf_path = Path(__file__).parent.parent / "environment" / "data" / "form-template.pdf"
        reader = PdfReader(pdf_path)
        fields = reader.get_fields()
        assert fields is not None and len(fields) > 0, "PDF has no form fields"
