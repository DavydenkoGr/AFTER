#!/usr/bin/env python3
import json
from pathlib import Path
import pytest

def test_output_file_exists():
    """Test that dataset.jsonl was created."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'
    assert output_file.exists(), f'{output_file} does not exist'

def test_jsonl_file_not_empty():
    """Test that dataset.jsonl is not empty."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'
    content = output_file.read_text()
    assert len(content) > 0, 'dataset.jsonl is empty'

def test_jsonl_line_count():
    """Test that dataset.jsonl has correct number of lines (3 data rows)."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'
    lines = output_file.read_text().strip().split('\n')
    # Should have 3 records from CSV
    assert len(lines) == 3, f'Expected 3 lines, got {len(lines)}'

def test_jsonl_lines_are_valid_json():
    """Test that every line in dataset.jsonl is valid JSON."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'
    with open(output_file, 'r') as f:
        for line_num, line in enumerate(f, start=1):
            try:
                json.loads(line)
            except json.JSONDecodeError as e:
                pytest.fail(f'Line {line_num} is not valid JSON: {e}')

def test_jsonl_record_schema():
    """Test that each record has required schema fields."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'
    required_fields = {'document_id', 'fields', 'filled_text', 'metadata'}

    with open(output_file, 'r') as f:
        for line_num, line in enumerate(f, start=1):
            record = json.loads(line)
            assert isinstance(record, dict), f'Line {line_num}: record is not a dict'
            for field in required_fields:
                assert field in record, f'Line {line_num}: missing field {field}'

def test_document_id_format():
    """Test that document_id follows expected format."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'

    with open(output_file, 'r') as f:
        for line_num, line in enumerate(f, start=1):
            record = json.loads(line)
            doc_id = record['document_id']
            assert isinstance(doc_id, str), f'Line {line_num}: document_id is not a string'
            assert doc_id.startswith('row_'), f'Line {line_num}: document_id does not start with row_'

def test_fields_is_dict():
    """Test that fields is a dictionary."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'

    with open(output_file, 'r') as f:
        for line_num, line in enumerate(f, start=1):
            record = json.loads(line)
            assert isinstance(record['fields'], dict), f'Line {line_num}: fields is not a dict'

def test_filled_text_is_string():
    """Test that filled_text is a non-empty string."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'

    with open(output_file, 'r') as f:
        for line_num, line in enumerate(f, start=1):
            record = json.loads(line)
            assert isinstance(record['filled_text'], str), f'Line {line_num}: filled_text is not a string'
            assert len(record['filled_text']) > 0, f'Line {line_num}: filled_text is empty'

def test_metadata_structure():
    """Test that metadata has required subfields."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'
    required_meta_fields = {'row_number', 'placeholder_count', 'char_count'}

    with open(output_file, 'r') as f:
        for line_num, line in enumerate(f, start=1):
            record = json.loads(line)
            metadata = record['metadata']
            assert isinstance(metadata, dict), f'Line {line_num}: metadata is not a dict'
            for field in required_meta_fields:
                assert field in metadata, f'Line {line_num}: metadata missing {field}'

def test_metadata_row_number_correct():
    """Test that row_number in metadata is correct."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'

    with open(output_file, 'r') as f:
        for expected_row, line in enumerate(f, start=1):
            record = json.loads(line)
            assert record['metadata']['row_number'] == expected_row, \
                f'Line {expected_row}: row_number is {record["metadata"]["row_number"]}, expected {expected_row}'

def test_placeholder_count_is_positive():
    """Test that placeholder_count is a positive integer."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'

    with open(output_file, 'r') as f:
        for line_num, line in enumerate(f, start=1):
            record = json.loads(line)
            count = record['metadata']['placeholder_count']
            assert isinstance(count, int), f'Line {line_num}: placeholder_count is not an int'
            assert count > 0, f'Line {line_num}: placeholder_count is not positive'

def test_char_count_matches_filled_text():
    """Test that char_count matches actual filled_text length."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'

    with open(output_file, 'r') as f:
        for line_num, line in enumerate(f, start=1):
            record = json.loads(line)
            expected_count = len(record['filled_text'])
            actual_count = record['metadata']['char_count']
            assert actual_count == expected_count, \
                f'Line {line_num}: char_count {actual_count} != len(filled_text) {expected_count}'

def test_fields_contain_expected_placeholders():
    """Test that fields contain expected placeholder keys."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'
    expected_keys = {'CANDIDATE_NAME', 'POSITION', 'DEPARTMENT', 'SALARY', 'START_DATE'}

    with open(output_file, 'r') as f:
        for line_num, line in enumerate(f, start=1):
            record = json.loads(line)
            fields_keys = set(record['fields'].keys())
            assert fields_keys == expected_keys, \
                f'Line {line_num}: fields keys {fields_keys} != expected {expected_keys}'

def test_first_record_has_john_doe():
    """Test that first record contains John Doe data."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'

    with open(output_file, 'r') as f:
        first_line = f.readline()
        record = json.loads(first_line)
        assert record['fields']['CANDIDATE_NAME'] == 'John Doe', \
            f'First record CANDIDATE_NAME is {record["fields"]["CANDIDATE_NAME"]}, expected John Doe'
        assert record['fields']['POSITION'] == 'Senior Engineer', \
            f'First record POSITION is {record["fields"]["POSITION"]}, expected Senior Engineer'

def test_second_record_has_jane_smith():
    """Test that second record contains Jane Smith data."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'

    with open(output_file, 'r') as f:
        lines = f.readlines()
        if len(lines) >= 2:
            record = json.loads(lines[1])
            assert record['fields']['CANDIDATE_NAME'] == 'Jane Smith', \
                f'Second record CANDIDATE_NAME is {record["fields"]["CANDIDATE_NAME"]}, expected Jane Smith'

def test_third_record_has_bob_johnson():
    """Test that third record contains Bob Johnson data."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'

    with open(output_file, 'r') as f:
        lines = f.readlines()
        if len(lines) >= 3:
            record = json.loads(lines[2])
            assert record['fields']['CANDIDATE_NAME'] == 'Bob Johnson', \
                f'Third record CANDIDATE_NAME is {record["fields"]["CANDIDATE_NAME"]}, expected Bob Johnson'

def test_filled_text_contains_candidate_names():
    """Test that filled_text contains actual candidate names (not placeholders)."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'

    with open(output_file, 'r') as f:
        record = json.loads(f.readline())
        filled_text = record['filled_text']
        # Should contain actual name, not placeholder
        assert 'John Doe' in filled_text, 'filled_text does not contain John Doe'
        assert '{{CANDIDATE_NAME}}' not in filled_text, 'filled_text still contains placeholder'

def test_jsonl_ends_with_newline():
    """Test that dataset.jsonl ends with a newline character."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'
    content = output_file.read_bytes()
    assert content.endswith(b'\n'), 'dataset.jsonl does not end with newline'

def test_all_records_have_unique_document_ids():
    """Test that all document_ids are unique."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'
    doc_ids = []

    with open(output_file, 'r') as f:
        for line in f:
            record = json.loads(line)
            doc_ids.append(record['document_id'])

    assert len(doc_ids) == len(set(doc_ids)), 'document_ids are not unique'

def test_fields_values_match_csv_data():
    """Test that field values match the CSV data."""
    output_file = Path(__file__).resolve().parent.parent / 'output' / 'dataset.jsonl'
    csv_file = Path(__file__).resolve().parent.parent / 'environment' / 'data' / 'data.csv'

    import csv
    csv_rows = []
    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        csv_rows = list(reader)

    with open(output_file, 'r') as f:
        for idx, line in enumerate(f):
            record = json.loads(line)
            csv_row = csv_rows[idx]
            for key, value in csv_row.items():
                assert record['fields'][key] == value, \
                    f'Record {idx}: fields[{key}] = {record["fields"][key]}, expected {value}'
