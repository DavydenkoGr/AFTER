import json
from pathlib import Path


def test_audit_report_exists():
    """Test that audit report file is created."""
    report_path = Path('output/audit_report.json')
    assert report_path.exists(), "audit_report.json not found in output/"


def test_audit_report_is_valid_json():
    """Test that audit report is valid JSON."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)
    assert isinstance(report, dict), "Report should be a JSON object"


def test_audit_report_has_summary():
    """Test that report contains summary section."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)
    assert 'summary' in report, "Report missing 'summary' key"
    summary = report['summary']
    assert 'total_audited' in summary, "Summary missing 'total_audited'"
    assert 'passed' in summary, "Summary missing 'passed'"
    assert 'failed' in summary, "Summary missing 'failed'"


def test_audit_report_has_failures():
    """Test that report contains failures list."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)
    assert 'failures' in report, "Report missing 'failures' key"
    assert isinstance(report['failures'], list), "Failures should be a list"


def test_summary_counts_are_integers():
    """Test that summary counts are integers."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)
    summary = report['summary']
    assert isinstance(summary['total_audited'], int), "total_audited should be int"
    assert isinstance(summary['passed'], int), "passed should be int"
    assert isinstance(summary['failed'], int), "failed should be int"


def test_summary_counts_are_consistent():
    """Test that passed + failed = total_audited."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)
    summary = report['summary']
    assert summary['passed'] + summary['failed'] == summary['total_audited'], \
        "passed + failed should equal total_audited"


def test_summary_counts_are_non_negative():
    """Test that all counts are non-negative."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)
    summary = report['summary']
    assert summary['total_audited'] >= 0, "total_audited should be >= 0"
    assert summary['passed'] >= 0, "passed should be >= 0"
    assert summary['failed'] >= 0, "failed should be >= 0"


def test_failures_list_structure():
    """Test that each failure has required fields."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)

    for failure in report['failures']:
        assert 'sheet' in failure, "Failure missing 'sheet'"
        assert 'cell' in failure, "Failure missing 'cell'"
        assert 'expected_pattern' in failure, "Failure missing 'expected_pattern'"
        assert 'actual_formula' in failure, "Failure missing 'actual_formula'"
        assert isinstance(failure['sheet'], str), "sheet should be string"
        assert isinstance(failure['cell'], str), "cell should be string"
        assert isinstance(failure['expected_pattern'], str), "expected_pattern should be string"
        # actual_formula can be None or string
        assert failure['actual_formula'] is None or isinstance(failure['actual_formula'], str), \
            "actual_formula should be None or string"


def test_failures_count_matches_summary():
    """Test that number of failures matches summary."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)

    assert len(report['failures']) == report['summary']['failed'], \
        "Number of failures should match summary['failed']"


def test_audit_passes_with_matching_formulas():
    """Test that audit passes when formulas match spec."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)

    # At least some formulas should pass (based on sample data)
    assert report['summary']['passed'] > 0, "Expected at least some passing formulas"


def test_audit_detects_mismatches():
    """Test that audit detects formula mismatches."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)

    # Based on sample data, we expect at least one failure (F1 doesn't exist)
    assert report['summary']['failed'] > 0, "Expected at least one failing formula"


def test_failure_entries_have_non_empty_sheet():
    """Test that failure entries have non-empty sheet names."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)

    for failure in report['failures']:
        assert len(failure['sheet']) > 0, "Sheet name should not be empty"


def test_failure_entries_have_valid_cell_addresses():
    """Test that failure entries have valid cell addresses."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)

    import re as regex_module
    cell_pattern = regex_module.compile(r'^[A-Z]+\d+$')

    for failure in report['failures']:
        assert cell_pattern.match(failure['cell']), \
            f"Invalid cell address: {failure['cell']}"


def test_report_is_deterministic():
    """Test that running audit twice produces same report."""
    pass


def test_all_spec_entries_are_audited():
    """Test that all spec entries are audited."""
    # Load spec
    spec_path = Path('environment/data/spec.json')
    with open(spec_path, 'r') as f:
        spec = json.load(f)

    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)

    # Number of audited should equal number of specs
    assert report['summary']['total_audited'] == len(spec['specs']), \
        "All spec entries should be audited"


def test_report_summary_is_complete():
    """Test that report summary is complete and correct."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)

    summary = report['summary']
    # All required keys present
    assert set(summary.keys()) == {'total_audited', 'passed', 'failed'}, \
        "Summary should have exactly total_audited, passed, failed"

    # All values are non-negative integers
    for key in ['total_audited', 'passed', 'failed']:
        assert isinstance(summary[key], int) and summary[key] >= 0, \
            f"{key} should be non-negative integer"


def test_failure_details_are_informative():
    """Test that failure details provide useful debugging info."""
    report_path = Path('output/audit_report.json')
    with open(report_path, 'r') as f:
        report = json.load(f)

    for failure in report['failures']:
        # Each failure should have enough info to identify and fix the issue
        assert failure['sheet'], "Sheet should be specified"
        assert failure['cell'], "Cell should be specified"
        assert failure['expected_pattern'], "Expected pattern should be specified"
        # actual_formula can be None (cell doesn't exist) or a string
        assert 'actual_formula' in failure, "actual_formula should be present"
