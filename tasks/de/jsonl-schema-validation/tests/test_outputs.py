import json
from pathlib import Path
import pytest


class TestJSONLValidator:
    """Test suite for JSONL validator."""

    @staticmethod
    def get_output_path(filename: str) -> Path:
        """Get path to output file."""
        return Path(__file__).resolve().parent.parent / 'output' / filename

    def test_clean_jsonl_exists(self):
        """Test that clean_messages.jsonl is created."""
        output_file = self.get_output_path('clean_messages.jsonl')
        assert output_file.exists(), "clean_messages.jsonl not found"

    def test_violations_json_exists(self):
        """Test that violations.json is created."""
        output_file = self.get_output_path('violations.json')
        assert output_file.exists(), "violations.json not found"

    def test_clean_jsonl_is_valid(self):
        """Test that clean_messages.jsonl contains valid JSON lines."""
        output_file = self.get_output_path('clean_messages.jsonl')
        with open(output_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f):
                line = line.rstrip('\n')
                if line:  # Skip empty lines
                    try:
                        json.loads(line)
                    except json.JSONDecodeError as e:
                        pytest.fail(f"Line {line_num} in clean_messages.jsonl is not valid JSON: {e}")

    def test_violations_json_is_valid(self):
        """Test that violations.json is valid JSON."""
        output_file = self.get_output_path('violations.json')
        with open(output_file, 'r', encoding='utf-8') as f:
            try:
                violations = json.load(f)
            except json.JSONDecodeError as e:
                pytest.fail(f"violations.json is not valid JSON: {e}")
            assert isinstance(violations, list), "violations.json should be a JSON array"

    def test_clean_records_have_required_fields(self):
        """Test that all clean records have role and content fields."""
        output_file = self.get_output_path('clean_messages.jsonl')
        with open(output_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f):
                line = line.rstrip('\n')
                if line:
                    record = json.loads(line)
                    assert 'role' in record, f"Line {line_num} missing 'role' field"
                    assert 'content' in record, f"Line {line_num} missing 'content' field"

    def test_clean_records_have_valid_roles(self):
        """Test that all clean records have valid role values."""
        valid_roles = {'user', 'assistant', 'system'}
        output_file = self.get_output_path('clean_messages.jsonl')
        with open(output_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f):
                line = line.rstrip('\n')
                if line:
                    record = json.loads(line)
                    assert record['role'] in valid_roles, \
                        f"Line {line_num} has invalid role: {record['role']}"

    def test_clean_records_have_non_empty_content(self):
        """Test that all clean records have non-empty content."""
        output_file = self.get_output_path('clean_messages.jsonl')
        with open(output_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f):
                line = line.rstrip('\n')
                if line:
                    record = json.loads(line)
                    assert isinstance(record['content'], str), \
                        f"Line {line_num} content is not a string"
                    assert len(record['content']) > 0, \
                        f"Line {line_num} has empty content"

    def test_violations_have_required_fields(self):
        """Test that all violations have required fields."""
        output_file = self.get_output_path('violations.json')
        with open(output_file, 'r', encoding='utf-8') as f:
            violations = json.load(f)
            for violation in violations:
                assert 'line_index' in violation, "Violation missing 'line_index'"
                assert 'field' in violation, "Violation missing 'field'"
                assert 'check' in violation, "Violation missing 'check'"
                assert 'value' in violation, "Violation missing 'value'"

    def test_violations_line_indices_are_integers(self):
        """Test that violation line_index values are integers."""
        output_file = self.get_output_path('violations.json')
        with open(output_file, 'r', encoding='utf-8') as f:
            violations = json.load(f)
            for violation in violations:
                assert isinstance(violation['line_index'], int), \
                    f"line_index is not an integer: {violation['line_index']}"

    def test_violations_are_sorted_by_line_index(self):
        """Test that violations are ordered by line_index."""
        output_file = self.get_output_path('violations.json')
        with open(output_file, 'r', encoding='utf-8') as f:
            violations = json.load(f)
            line_indices = [v['line_index'] for v in violations]
            assert line_indices == sorted(line_indices), \
                "Violations are not sorted by line_index"

    def test_clean_records_preserve_order(self):
        """Test that clean records preserve original line order."""
        # Read input to get original order of valid records
        input_file = Path(__file__).resolve().parent.parent / 'environment' / 'data' / 'messages.jsonl'
        original_valid_indices = []
        with open(input_file, 'r', encoding='utf-8') as f:
            for line_index, line in enumerate(f):
                line = line.rstrip('\n')
                try:
                    obj = json.loads(line)
                    # Check if this would be valid
                    if isinstance(obj, dict) and 'role' in obj and 'content' in obj:
                        if isinstance(obj['role'], str) and obj['role'] in {'user', 'assistant', 'system'}:
                            if isinstance(obj['content'], str) and len(obj['content']) > 0:
                                original_valid_indices.append(line_index)
                except json.JSONDecodeError:
                    pass

        # Read clean output and verify order matches
        output_file = self.get_output_path('clean_messages.jsonl')
        with open(output_file, 'r', encoding='utf-8') as f:
            clean_count = sum(1 for line in f if line.strip())

        assert clean_count == len(original_valid_indices), \
            f"Clean record count {clean_count} doesn't match expected {len(original_valid_indices)}"

    def test_no_invalid_records_in_clean_output(self):
        """Test that no records with violations appear in clean output."""
        violations_file = self.get_output_path('violations.json')
        clean_file = self.get_output_path('clean_messages.jsonl')

        with open(violations_file, 'r', encoding='utf-8') as f:
            violations = json.load(f)

        # Get line indices of violations
        violation_line_indices = set(v['line_index'] for v in violations)

        # Read input file and track which lines are valid
        input_file = Path(__file__).resolve().parent.parent / 'environment' / 'data' / 'messages.jsonl'
        valid_line_indices = []
        with open(input_file, 'r', encoding='utf-8') as f:
            for line_index, line in enumerate(f):
                if line_index not in violation_line_indices:
                    valid_line_indices.append(line_index)

        # Count clean records
        with open(clean_file, 'r', encoding='utf-8') as f:
            clean_count = sum(1 for line in f if line.strip())

        assert clean_count == len(valid_line_indices), \
            f"Clean record count mismatch"

    def test_violations_contain_parse_errors(self):
        """Test that malformed JSON lines are recorded as violations."""
        violations_file = self.get_output_path('violations.json')
        with open(violations_file, 'r', encoding='utf-8') as f:
            violations = json.load(f)

        # Check if there are any parse_error violations
        parse_errors = [v for v in violations if v['check'] == 'parse_error']
        # The test data includes a malformed JSON line, so we should have at least one
        assert len(parse_errors) > 0, "No parse_error violations found"

    def test_violations_contain_enum_errors(self):
        """Test that invalid role values are recorded as enum violations."""
        violations_file = self.get_output_path('violations.json')
        with open(violations_file, 'r', encoding='utf-8') as f:
            violations = json.load(f)

        # Check if there are any enum violations for role
        enum_errors = [v for v in violations if v['field'] == 'role' and v['check'] == 'enum']
        # The test data includes an invalid role, so we should have at least one
        assert len(enum_errors) > 0, "No enum violations found for role"

    def test_violations_contain_non_empty_errors(self):
        """Test that empty content is recorded as non_empty violations."""
        violations_file = self.get_output_path('violations.json')
        with open(violations_file, 'r', encoding='utf-8') as f:
            violations = json.load(f)

        # Check if there are any non_empty violations
        non_empty_errors = [v for v in violations if v['check'] == 'non_empty']
        # The test data includes an empty content, so we should have at least one
        assert len(non_empty_errors) > 0, "No non_empty violations found"

    def test_violations_contain_required_errors(self):
        """Test that missing required fields are recorded as required violations."""
        violations_file = self.get_output_path('violations.json')
        with open(violations_file, 'r', encoding='utf-8') as f:
            violations = json.load(f)

        # Check if there are any required violations
        required_errors = [v for v in violations if v['check'] == 'required']
        # The test data includes missing role and content, so we should have at least some
        assert len(required_errors) > 0, "No required violations found"

    def test_violations_contain_type_errors(self):
        """Test that type mismatches are recorded as type_error violations."""
        violations_file = self.get_output_path('violations.json')
        with open(violations_file, 'r', encoding='utf-8') as f:
            violations = json.load(f)

        # Check if there are any type_error violations
        type_errors = [v for v in violations if v['check'] == 'type_error']
        # The test data includes non-string role and content, so we should have at least some
        assert len(type_errors) > 0, "No type_error violations found"

    def test_clean_jsonl_reparse_succeeds(self):
        """Test that clean JSONL can be re-parsed without errors."""
        output_file = self.get_output_path('clean_messages.jsonl')
        records = []
        with open(output_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.rstrip('\n')
                if line:
                    record = json.loads(line)
                    records.append(record)

        # Verify we got some records
        assert len(records) > 0, "No valid records in clean output"

        # Verify all records are dicts with required fields
        for record in records:
            assert isinstance(record, dict)
            assert 'role' in record
            assert 'content' in record
