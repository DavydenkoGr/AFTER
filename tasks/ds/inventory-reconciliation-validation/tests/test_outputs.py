import json
import csv
from pathlib import Path


def test_clean_transactions_file_exists():
    """Test that clean_transactions.csv is created."""
    output_dir = Path(__file__).parent.parent / 'output'
    assert (output_dir / 'clean_transactions.csv').exists()


def test_violations_file_exists():
    """Test that violations.json is created."""
    output_dir = Path(__file__).parent.parent / 'output'
    assert (output_dir / 'violations.json').exists()


def test_clean_transactions_csv_format():
    """Test that clean_transactions.csv has correct columns."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'clean_transactions.csv', 'r') as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames
        assert headers == ['location_id', 'sku', 'quantity', 'timestamp', 'running_balance']
        rows = list(reader)
        assert len(rows) > 0, "clean_transactions.csv should not be empty"


def test_violations_json_format():
    """Test that violations.json is valid JSON with correct structure."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'violations.json', 'r') as f:
        violations = json.load(f)

    assert isinstance(violations, list)
    for v in violations:
        assert 'row_index' in v
        assert 'violation_type' in v
        assert 'details' in v
        assert isinstance(v['row_index'], int)
        assert v['violation_type'] in ['schema_violation', 'negative_balance', 'closing_balance_mismatch']


def test_running_balance_computed():
    """Test that running_balance is computed correctly."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'clean_transactions.csv', 'r') as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    # Group by location_id, sku and verify running balance is cumulative
    by_group = {}
    for row in rows:
        key = (row['location_id'], row['sku'])
        if key not in by_group:
            by_group[key] = []
        by_group[key].append(row)

    for (loc, sku), group_rows in by_group.items():
        cumulative = 0
        for row in group_rows:
            cumulative += int(row['quantity'])
            assert int(row['running_balance']) == cumulative, \
                f"Running balance mismatch for {loc}/{sku}: expected {cumulative}, got {row['running_balance']}"


def test_negative_balance_violations_flagged():
    """Test that negative balance violations are detected."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'violations.json', 'r') as f:
        violations = json.load(f)

    negative_violations = [v for v in violations if v['violation_type'] == 'negative_balance']
    assert len(negative_violations) > 0, "Should have detected negative balance violations"

    for v in negative_violations:
        assert v['running_balance'] < 0
        assert 'location_id' in v
        assert 'sku' in v


def test_schema_violations_flagged():
    """Test that schema violations (zero quantity, invalid location, invalid sku) are detected."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'violations.json', 'r') as f:
        violations = json.load(f)

    schema_violations = [v for v in violations if v['violation_type'] == 'schema_violation']
    assert len(schema_violations) > 0, "Should have detected schema violations"


def test_closing_balance_mismatch_violations():
    """Test that closing balance mismatches are detected."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'violations.json', 'r') as f:
        violations = json.load(f)

    mismatch_violations = [v for v in violations if v['violation_type'] == 'closing_balance_mismatch']
    # Based on test data, LOC1/CD1234 should have a mismatch
    assert len(mismatch_violations) > 0, "Should have detected closing balance mismatches"

    for v in mismatch_violations:
        assert 'computed_closing_balance' in v
        assert 'expected_closing_balance' in v
        assert v['computed_closing_balance'] != v['expected_closing_balance']


def test_no_violated_rows_in_clean_transactions():
    """Test that rows with violations are not in clean_transactions.csv."""
    output_dir = Path(__file__).parent.parent / 'output'

    with open(output_dir / 'violations.json', 'r') as f:
        violations = json.load(f)

    violated_indices = set(v['row_index'] for v in violations)

    # Load original transactions to map row indices
    data_dir = Path(__file__).parent.parent / 'environment' / 'data'
    with open(data_dir / 'transactions.csv', 'r') as f:
        reader = csv.DictReader(f)
        original_rows = list(reader)

    # Load clean transactions
    with open(output_dir / 'clean_transactions.csv', 'r') as f:
        reader = csv.DictReader(f)
        clean_rows = list(reader)

    # For each clean row, find its original index and verify it's not in violated_indices
    clean_count = 0
    for clean_row in clean_rows:
        # Find matching original row
        for orig_idx, orig_row in enumerate(original_rows):
            if (orig_row['location_id'] == clean_row['location_id'] and
                orig_row['sku'] == clean_row['sku'] and
                orig_row['quantity'] == clean_row['quantity'] and
                orig_row['timestamp'] == clean_row['timestamp']):
                assert orig_idx not in violated_indices, \
                    f"Row {orig_idx} appears in clean_transactions but has violations"
                clean_count += 1
                break


def test_violation_row_indices_valid():
    """Test that all violation row_index values are valid (0-based, within range)."""
    output_dir = Path(__file__).parent.parent / 'output'
    data_dir = Path(__file__).parent.parent / 'environment' / 'data'

    with open(data_dir / 'transactions.csv', 'r') as f:
        reader = csv.DictReader(f)
        num_rows = sum(1 for _ in reader)

    with open(output_dir / 'violations.json', 'r') as f:
        violations = json.load(f)

    for v in violations:
        assert 0 <= v['row_index'] < num_rows, \
            f"Row index {v['row_index']} out of range [0, {num_rows})"


def test_json_numeric_types():
    """Test that numeric values in violations.json are native Python types, not strings."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'violations.json', 'r') as f:
        violations = json.load(f)

    for v in violations:
        assert isinstance(v['row_index'], int), f"row_index should be int, got {type(v['row_index'])}"
        if 'running_balance' in v:
            assert isinstance(v['running_balance'], (int, float)), \
                f"running_balance should be numeric, got {type(v['running_balance'])}"
        if 'computed_closing_balance' in v:
            assert isinstance(v['computed_closing_balance'], (int, float)), \
                f"computed_closing_balance should be numeric, got {type(v['computed_closing_balance'])}"
        if 'expected_closing_balance' in v:
            assert isinstance(v['expected_closing_balance'], (int, float)), \
                f"expected_closing_balance should be numeric, got {type(v['expected_closing_balance'])}"


def test_clean_transactions_running_balance_numeric():
    """Test that running_balance in clean_transactions.csv can be parsed as numeric."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'clean_transactions.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Should not raise ValueError
            int(row['running_balance'])


def test_quantity_non_zero_in_clean():
    """Test that clean transactions have non-zero quantities."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'clean_transactions.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            qty = int(row['quantity'])
            assert qty != 0, f"Clean transaction has zero quantity: {row}"


def test_clean_transactions_no_negative_balance():
    """Test that clean transactions never have negative running balance."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'clean_transactions.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            running_bal = int(row['running_balance'])
            assert running_bal >= 0, f"Clean transaction has negative running balance: {row}"


def test_violations_have_details():
    """Test that all violations have a non-empty details field."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'violations.json', 'r') as f:
        violations = json.load(f)

    for v in violations:
        assert 'details' in v
        assert isinstance(v['details'], str)
        assert len(v['details']) > 0


def test_violations_location_sku_consistency():
    """Test that violations have location_id and sku fields where applicable."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'violations.json', 'r') as f:
        violations = json.load(f)

    for v in violations:
        if v['violation_type'] in ['negative_balance', 'closing_balance_mismatch', 'schema_violation']:
            assert 'location_id' in v, f"Violation {v} missing location_id"
            assert 'sku' in v, f"Violation {v} missing sku"


def test_output_files_not_empty():
    """Test that output files are not empty."""
    output_dir = Path(__file__).parent.parent / 'output'

    clean_file = output_dir / 'clean_transactions.csv'
    assert clean_file.stat().st_size > 0, "clean_transactions.csv is empty"

    violations_file = output_dir / 'violations.json'
    assert violations_file.stat().st_size > 0, "violations.json is empty"


def test_violations_json_valid_json():
    """Test that violations.json is valid JSON (can be parsed without error)."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'violations.json', 'r') as f:
        # Should not raise json.JSONDecodeError
        json.load(f)


def test_clean_transactions_csv_valid():
    """Test that clean_transactions.csv is valid CSV (can be parsed without error)."""
    output_dir = Path(__file__).parent.parent / 'output'
    with open(output_dir / 'clean_transactions.csv', 'r') as f:
        reader = csv.DictReader(f)
        # Should not raise csv.Error
        list(reader)
