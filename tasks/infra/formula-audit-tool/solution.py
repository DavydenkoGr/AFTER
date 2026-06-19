import json
import re
from pathlib import Path
from openpyxl import load_workbook

# Resolve paths relative to script location
SCRIPT_DIR = Path(__file__).resolve().parent
DATA_DIR = SCRIPT_DIR / 'environment' / 'data'
OUTPUT_DIR = Path.cwd()  # Current working directory is output/

def load_spec(spec_path):
    """Load specification from JSON file."""
    with open(spec_path, 'r') as f:
        spec_data = json.load(f)
    return spec_data.get('specs', [])

def extract_formulas(workbook_path):
    """Extract all formulas from workbook.

    Returns a dict: {(sheet_name, cell_address): formula_string}
    """
    wb = load_workbook(workbook_path, data_only=False)
    formulas = {}

    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                # Check if cell contains a formula
                if isinstance(cell.value, str) and cell.value.startswith('='):
                    formulas[(ws.title, cell.coordinate)] = cell.value

    wb.close()
    return formulas

def audit_formulas(spec, formulas):
    """Audit formulas against specification.

    Returns (passed_count, failed_count, failures_list)
    """
    passed = 0
    failed = 0
    failures = []

    for spec_entry in spec:
        sheet = spec_entry['sheet']
        cell = spec_entry['cell']
        expected_pattern = spec_entry['expected_pattern']

        # Get actual formula from workbook
        actual_formula = formulas.get((sheet, cell))

        # Check if formula matches pattern
        if actual_formula is None:
            # Cell not found or no formula
            failed += 1
            failures.append({
                'sheet': sheet,
                'cell': cell,
                'expected_pattern': expected_pattern,
                'actual_formula': None
            })
        else:
            # Use fullmatch to ensure entire formula matches pattern
            if re.fullmatch(expected_pattern, actual_formula):
                passed += 1
            else:
                failed += 1
                failures.append({
                    'sheet': sheet,
                    'cell': cell,
                    'expected_pattern': expected_pattern,
                    'actual_formula': actual_formula
                })

    return passed, failed, failures

def main():
    # Load specification
    spec_path = DATA_DIR / 'spec.json'
    spec = load_spec(spec_path)

    # Extract formulas from workbook
    workbook_path = DATA_DIR / 'audit.xlsx'
    formulas = extract_formulas(workbook_path)

    # Audit formulas
    passed, failed, failures = audit_formulas(spec, formulas)

    # Create report
    report = {
        'summary': {
            'total_audited': passed + failed,
            'passed': passed,
            'failed': failed
        },
        'failures': failures
    }

    # Write report to output
    output_path = OUTPUT_DIR / 'audit_report.json'
    with open(output_path, 'w') as f:
        json.dump(report, f, indent=2)

    # Validation consumes the audit report; detected formula failures are data,
    # not a solve.sh execution failure.
    exit(0)

if __name__ == '__main__':
    main()
