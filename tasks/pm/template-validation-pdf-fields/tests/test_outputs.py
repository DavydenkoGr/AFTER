#!/usr/bin/env python3
import json
from pathlib import Path
import pytest

def test_validation_report_exists():
    """Test that validation report file is created."""
    report_path = Path('output/validation_report.json')
    assert report_path.exists(), "validation_report.json not found in output/"

def test_validation_report_valid_json():
    """Test that validation report is valid JSON."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)
    assert isinstance(report, dict), "Report should be a dictionary"

def test_report_has_required_keys():
    """Test that report contains all required top-level keys."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    required_keys = ['matched_fields', 'type_mismatches', 'missing_fields', 'orphaned_fields', 'summary']
    for key in required_keys:
        assert key in report, f"Missing required key: {key}"

def test_matched_fields_structure():
    """Test that matched_fields have correct structure."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    for field in report['matched_fields']:
        assert 'placeholder_name' in field
        assert 'pdf_field_name' in field
        assert 'field_type' in field
        assert 'compatible' in field
        assert isinstance(field['compatible'], bool)

def test_type_mismatches_structure():
    """Test that type_mismatches have correct structure."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    for mismatch in report['type_mismatches']:
        assert 'placeholder_name' in mismatch
        assert 'pdf_field_name' in mismatch
        assert 'expected_type' in mismatch
        assert 'actual_type' in mismatch
        assert 'reason' in mismatch

def test_missing_fields_structure():
    """Test that missing_fields have correct structure."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    for field in report['missing_fields']:
        assert 'placeholder_name' in field
        assert 'reason' in field

def test_orphaned_fields_structure():
    """Test that orphaned_fields have correct structure."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    for field in report['orphaned_fields']:
        assert 'pdf_field_name' in field
        assert 'field_type' in field
        assert 'reason' in field

def test_summary_structure():
    """Test that summary has correct structure and values."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    summary = report['summary']
    required_keys = [
        'total_docx_placeholders', 'total_pdf_fields', 'matched_count',
        'mismatch_count', 'missing_count', 'orphaned_count', 'validation_passed'
    ]
    for key in required_keys:
        assert key in summary, f"Missing summary key: {key}"

    # Verify counts are non-negative integers
    for key in ['total_docx_placeholders', 'total_pdf_fields', 'matched_count',
                'mismatch_count', 'missing_count', 'orphaned_count']:
        assert isinstance(summary[key], int), f"{key} should be integer"
        assert summary[key] >= 0, f"{key} should be non-negative"

    assert isinstance(summary['validation_passed'], bool)

def test_counts_consistency():
    """Test that summary counts are internally consistent."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    summary = report['summary']

    # matched_count + missing_count should equal total_docx_placeholders
    assert summary['matched_count'] + summary['missing_count'] == summary['total_docx_placeholders'], \
        "matched_count + missing_count should equal total_docx_placeholders"

    # Verify list lengths match counts
    assert len(report['matched_fields']) == summary['matched_count']
    assert len(report['type_mismatches']) == summary['mismatch_count']
    assert len(report['missing_fields']) == summary['missing_count']
    assert len(report['orphaned_fields']) == summary['orphaned_count']

def test_validation_passed_logic():
    """Test that validation_passed is true only when all checks pass."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    summary = report['summary']

    # Validation should pass only if no mismatches, missing, or orphaned fields
    expected_passed = (
        summary['mismatch_count'] == 0 and
        summary['missing_count'] == 0 and
        summary['orphaned_count'] == 0
    )

    assert summary['validation_passed'] == expected_passed, \
        "validation_passed should be true only when all checks pass"

def test_placeholder_names_lowercase():
    """Test that placeholder names are normalized to lowercase."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    for field in report['matched_fields']:
        assert field['placeholder_name'] == field['placeholder_name'].lower(), \
            "Placeholder names should be lowercase"

    for field in report['missing_fields']:
        assert field['placeholder_name'] == field['placeholder_name'].lower(), \
            "Placeholder names should be lowercase"

    for mismatch in report['type_mismatches']:
        assert mismatch['placeholder_name'] == mismatch['placeholder_name'].lower(), \
            "Placeholder names should be lowercase"

def test_field_types_valid():
    """Test that field types are valid values."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    valid_types = {'text', 'checkbox', 'choice', 'signature', 'button'}

    for field in report['matched_fields']:
        assert field['field_type'] in valid_types, \
            f"Invalid field type: {field['field_type']}"

    for field in report['orphaned_fields']:
        assert field['field_type'] in valid_types, \
            f"Invalid field type: {field['field_type']}"

    for mismatch in report['type_mismatches']:
        assert mismatch['expected_type'] in valid_types
        assert mismatch['actual_type'] in valid_types

def test_checkbox_detection():
    """Test that checkbox placeholders are properly detected."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    # Find any checkbox-related placeholders
    checkbox_keywords = ['agree', 'confirm', 'check', 'accept', 'consent', 'approved', 'flag', 'bool', 'checkbox']

    for field in report['matched_fields']:
        placeholder_name = field['placeholder_name'].lower()
        is_checkbox_keyword = any(kw in placeholder_name for kw in checkbox_keywords)

        if is_checkbox_keyword:
            # Should either be checkbox type or in type_mismatches
            if field['field_type'] != 'checkbox':
                # Check if it's in type_mismatches
                mismatches = [m for m in report['type_mismatches'] if m['placeholder_name'] == field['placeholder_name']]
                assert len(mismatches) > 0, \
                    f"Checkbox keyword '{placeholder_name}' should be checkbox type or in mismatches"

def test_no_duplicate_entries():
    """Test that there are no duplicate entries in any list."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    # Check matched_fields for duplicates by placeholder_name
    placeholder_names = [f['placeholder_name'] for f in report['matched_fields']]
    assert len(placeholder_names) == len(set(placeholder_names)), \
        "Duplicate entries in matched_fields"

    # Check missing_fields for duplicates
    missing_names = [f['placeholder_name'] for f in report['missing_fields']]
    assert len(missing_names) == len(set(missing_names)), \
        "Duplicate entries in missing_fields"

    # Check orphaned_fields for duplicates
    orphaned_names = [f['pdf_field_name'] for f in report['orphaned_fields']]
    assert len(orphaned_names) == len(set(orphaned_names)), \
        "Duplicate entries in orphaned_fields"

def test_matched_and_missing_no_overlap():
    """Test that matched and missing fields don't overlap."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    matched_names = {f['placeholder_name'] for f in report['matched_fields']}
    missing_names = {f['placeholder_name'] for f in report['missing_fields']}

    overlap = matched_names & missing_names
    assert len(overlap) == 0, \
        f"Placeholders cannot be both matched and missing: {overlap}"

def test_report_contains_expected_placeholders():
    """Test that report contains placeholders from generated template."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    # Expected placeholders from generated template
    expected_placeholders = {
        'candidate_name', 'department', 'start_date', 'manager_name',
        'agree_checkbox', 'template_id', 'approved_by_checkbox', 'skill_level'
    }

    all_placeholders = set()
    for field in report['matched_fields']:
        all_placeholders.add(field['placeholder_name'])
    for field in report['missing_fields']:
        all_placeholders.add(field['placeholder_name'])

    # At least some expected placeholders should be present
    assert len(all_placeholders & expected_placeholders) > 0, \
        "Report should contain some expected placeholders from template"

def test_report_contains_expected_pdf_fields():
    """Test that report accounts for PDF fields."""
    with open('output/validation_report.json', 'r') as f:
        report = json.load(f)

    summary = report['summary']

    # Should have detected some PDF fields
    assert summary['total_pdf_fields'] > 0, \
        "Report should detect PDF form fields"

    # Total PDF fields should equal matched + orphaned
    assert summary['total_pdf_fields'] == summary['matched_count'] + summary['orphaned_count'], \
        "total_pdf_fields should equal matched_count + orphaned_count"
