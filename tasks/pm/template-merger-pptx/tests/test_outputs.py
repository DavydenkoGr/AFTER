#!/usr/bin/env python3
"""Test suite for Template Merger task."""

import json
from pathlib import Path
from docx import Document
from pptx import Presentation
import re

# ============================================================================
# Fixtures
# ============================================================================

# ============================================================================
# Test functions
# ============================================================================

def test_output_files_exist():
    """Test that all required output files are created."""
    output_dir = Path(__file__).parent.parent / 'output'
    assert (output_dir / 'filled_presentation.pptx').exists(), "filled_presentation.pptx not found"
    assert (output_dir / 'extraction_report.json').exists(), "extraction_report.json not found"


def test_extraction_report_is_valid_json():
    """Test that extraction_report.json is valid JSON."""
    output_dir = Path(__file__).parent.parent / 'output'
    report_path = output_dir / 'extraction_report.json'

    with open(report_path, 'r') as f:
        report = json.load(f)

    assert isinstance(report, dict), "Report should be a dictionary"


def test_extraction_report_has_required_fields():
    """Test that extraction_report.json has all required fields."""
    output_dir = Path(__file__).parent.parent / 'output'
    report_path = output_dir / 'extraction_report.json'

    with open(report_path, 'r') as f:
        report = json.load(f)

    required_fields = [
        'extracted_placeholders',
        'replaced_placeholders',
        'validation_status',
        'error_message'
    ]

    for field in required_fields:
        assert field in report, f"Missing required field: {field}"


def test_extracted_placeholders_is_dict():
    """Test that extracted_placeholders is a dictionary."""
    output_dir = Path(__file__).parent.parent / 'output'
    report_path = output_dir / 'extraction_report.json'

    with open(report_path, 'r') as f:
        report = json.load(f)

    assert isinstance(report['extracted_placeholders'], dict), \
        "extracted_placeholders should be a dictionary"


def test_replaced_placeholders_is_list():
    """Test that replaced_placeholders is a list."""
    output_dir = Path(__file__).parent.parent / 'output'
    report_path = output_dir / 'extraction_report.json'

    with open(report_path, 'r') as f:
        report = json.load(f)

    assert isinstance(report['replaced_placeholders'], list), \
        "replaced_placeholders should be a list"


def test_validation_status_is_success_or_failure():
    """Test that validation_status is either 'success' or 'failure'."""
    output_dir = Path(__file__).parent.parent / 'output'
    report_path = output_dir / 'extraction_report.json'

    with open(report_path, 'r') as f:
        report = json.load(f)

    assert report['validation_status'] in ['success', 'failure'], \
        "validation_status must be 'success' or 'failure'"


def test_error_message_is_string():
    """Test that error_message is a string."""
    output_dir = Path(__file__).parent.parent / 'output'
    report_path = output_dir / 'extraction_report.json'

    with open(report_path, 'r') as f:
        report = json.load(f)

    assert isinstance(report['error_message'], str), \
        "error_message should be a string"


def test_filled_pptx_opens_without_error():
    """Test that the filled PPTX file opens without errors."""
    output_dir = Path(__file__).parent.parent / 'output'
    pptx_path = output_dir / 'filled_presentation.pptx'

    # Should not raise an exception
    prs = Presentation(str(pptx_path))
    assert prs is not None, "Failed to open PPTX"


def test_filled_pptx_has_slides():
    """Test that the filled PPTX has at least one slide."""
    output_dir = Path(__file__).parent.parent / 'output'
    pptx_path = output_dir / 'filled_presentation.pptx'

    prs = Presentation(str(pptx_path))
    assert len(prs.slides) > 0, "PPTX should have at least one slide"


def test_placeholders_extracted_from_word():
    """Test that placeholders were extracted from the Word document."""
    output_dir = Path(__file__).parent.parent / 'output'
    report_path = output_dir / 'extraction_report.json'

    with open(report_path, 'r') as f:
        report = json.load(f)

    extracted = report['extracted_placeholders']
    assert len(extracted) > 0, "Should extract at least one placeholder from Word document"


def test_extracted_placeholders_have_valid_keys():
    """Test that extracted placeholder keys match the expected pattern."""
    output_dir = Path(__file__).parent.parent / 'output'
    report_path = output_dir / 'extraction_report.json'

    with open(report_path, 'r') as f:
        report = json.load(f)

    extracted = report['extracted_placeholders']
    pattern = re.compile(r'^[A-Z0-9_]+$')

    for key in extracted.keys():
        assert pattern.match(key), f"Invalid placeholder key: {key}"


def test_replaced_placeholders_have_valid_format():
    """Test that replaced placeholders are in {{KEY}} format."""
    output_dir = Path(__file__).parent.parent / 'output'
    report_path = output_dir / 'extraction_report.json'

    with open(report_path, 'r') as f:
        report = json.load(f)

    replaced = report['replaced_placeholders']
    pattern = re.compile(r'^\{\{[A-Z0-9_]+\}\}$')

    for placeholder in replaced:
        assert pattern.match(placeholder), f"Invalid placeholder format: {placeholder}"


def test_no_template_markers_in_pptx():
    """Test that no {{KEY}} patterns remain in the output PPTX."""
    output_dir = Path(__file__).parent.parent / 'output'
    pptx_path = output_dir / 'filled_presentation.pptx'

    prs = Presentation(str(pptx_path))
    pattern = re.compile(r'\{\{[A-Z0-9_]+\}\}')

    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    full_text = ''.join(run.text for run in para.runs)
                    assert not pattern.search(full_text), \
                        f"Found unreplaced placeholder in shape: {full_text}"


def test_validation_status_success():
    """Test that validation status is 'success'."""
    output_dir = Path(__file__).parent.parent / 'output'
    report_path = output_dir / 'extraction_report.json'

    with open(report_path, 'r') as f:
        report = json.load(f)

    assert report['validation_status'] == 'success', \
        f"Validation failed: {report['error_message']}"


def test_extracted_keys_match_replaced_keys():
    """Test that all extracted keys appear in replaced placeholders."""
    output_dir = Path(__file__).parent.parent / 'output'
    report_path = output_dir / 'extraction_report.json'

    with open(report_path, 'r') as f:
        report = json.load(f)

    extracted_keys = set(report['extracted_placeholders'].keys())
    replaced_placeholders = report['replaced_placeholders']

    # Extract keys from {{KEY}} format
    replaced_keys = set()
    pattern = re.compile(r'\{\{([A-Z0-9_]+)\}\}')
    for placeholder in replaced_placeholders:
        match = pattern.search(placeholder)
        if match:
            replaced_keys.add(match.group(1))

    assert extracted_keys == replaced_keys, \
        f"Extracted keys {extracted_keys} don't match replaced keys {replaced_keys}"


def test_pptx_slide_count_preserved():
    """Test that the number of slides is preserved."""
    output_dir = Path(__file__).parent.parent / 'output'
    data_dir = Path(__file__).parent.parent / 'environment' / 'data'

    original_prs = Presentation(str(data_dir / 'presentation.pptx'))
    filled_prs = Presentation(str(output_dir / 'filled_presentation.pptx'))

    assert len(filled_prs.slides) == len(original_prs.slides), \
        "Number of slides should be preserved"


def test_word_document_has_placeholders():
    """Test that the input Word document contains placeholders."""
    data_dir = Path(__file__).parent.parent / 'environment' / 'data'
    doc = Document(str(data_dir / 'template.docx'))

    pattern = re.compile(r'\{\{[A-Z0-9_]+\}\}')
    found_placeholder = False

    for para in doc.paragraphs:
        if pattern.search(para.text):
            found_placeholder = True
            break

    assert found_placeholder, "Input Word document should contain at least one placeholder"


def test_pptx_has_placeholder_shapes():
    """Test that the input PPTX contains placeholder shapes."""
    data_dir = Path(__file__).parent.parent / 'environment' / 'data'
    prs = Presentation(str(data_dir / 'presentation.pptx'))

    pattern = re.compile(r'\{\{[A-Z0-9_]+\}\}')
    found_placeholder = False

    for slide in prs.slides:
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    full_text = ''.join(run.text for run in para.runs)
                    if pattern.search(full_text):
                        found_placeholder = True
                        break

    assert found_placeholder, "Input PPTX should contain at least one placeholder shape"


def test_report_error_message_empty_on_success():
    """Test that error_message is empty when validation succeeds."""
    output_dir = Path(__file__).parent.parent / 'output'
    report_path = output_dir / 'extraction_report.json'

    with open(report_path, 'r') as f:
        report = json.load(f)

    if report['validation_status'] == 'success':
        assert report['error_message'] == '', \
            "error_message should be empty when validation succeeds"
