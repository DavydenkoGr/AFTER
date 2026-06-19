#!/usr/bin/env python3
"""Extract and validate AcroForm fields from PDF."""

import json
import re
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
import pandera as pa
from pandera import Column, Check, DataFrameSchema
from pypdf import PdfReader

# Resolve paths relative to this script
ROOT = Path(__file__).resolve().parent
INPUT_DIR = ROOT / 'environment' / 'data'
OUTPUT_DIR = ROOT / 'output'

def extract_form_fields(pdf_path: Path) -> Dict[str, Any]:
    """Extract all AcroForm field values from a PDF.

    Uses pypdf's get_fields() to retrieve field names and values.
    """
    reader = PdfReader(pdf_path)
    fields = reader.get_fields()

    if not fields:
        return {}

    # Extract values from fields dictionary
    extracted_values = {}
    for field_name, field_obj in fields.items():
        if isinstance(field_obj, dict) and '/V' in field_obj:
            extracted_values[field_name] = field_obj['/V']

    return extracted_values

def validate_email(value: str) -> bool:
    """Check if value is a valid email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, str(value)))

def build_schema() -> DataFrameSchema:
    """Build a pandera schema for form field validation.

    Defines:
    - user_id: positive integer
    - email: valid email format
    - age: integer between 0 and 150
    - status: one of {active, inactive, pending}
    - score: float between 0 and 100
    """
    schema = DataFrameSchema(
        {
            "user_id": Column(
                int,
                checks=[
                    Check.gt(0, error="user_id must be positive"),
                ],
                nullable=False,
            ),
            "email": Column(
                str,
                checks=[
                    Check(
                        validate_email,
                        error="email must be in valid format (user@domain.ext)",
                    ),
                ],
                nullable=False,
            ),
            "age": Column(
                int,
                checks=[
                    Check.in_range(0, 150, error="age must be between 0 and 150"),
                ],
                nullable=False,
            ),
            "status": Column(
                str,
                checks=[
                    Check.isin(
                        ["active", "inactive", "pending"],
                        error="status must be one of: active, inactive, pending",
                    ),
                ],
                nullable=False,
            ),
            "score": Column(
                float,
                checks=[
                    Check.in_range(0.0, 100.0, error="score must be between 0 and 100"),
                ],
                nullable=False,
            ),
        },
        strict=False,  # Allow extra columns
    )
    return schema

def to_native(value: Any) -> Any:
    """Convert numpy/pandas types to native Python types for JSON serialization."""
    if pd.isna(value):
        return None
    if hasattr(value, "item"):
        return value.item()
    return value

def validate_and_report(df: pd.DataFrame, schema: DataFrameSchema) -> List[Dict[str, Any]]:
    """Validate DataFrame against schema and collect violations.

    Validates row-by-row to preserve exact row indices.
    Returns a list of violation dictionaries.
    """
    violations = []

    for idx in range(len(df)):
        row = df.iloc[[idx]].reset_index(drop=True)
        try:
            schema.validate(row, lazy=True)
        except pa.errors.SchemaErrors as exc:
            for _, failure_case in exc.failure_cases.iterrows():
                column = str(failure_case.get("column", ""))
                check = str(failure_case.get("check", ""))
                actual_value = to_native(failure_case.get("failure_case"))

                # Map check type to human-readable description
                check_type = "check_failed"
                expected = check

                if "greater_than" in check.lower():
                    check_type = "range_check"
                    expected = "value > 0"
                elif "in_range" in check.lower():
                    check_type = "range_check"
                    expected = check
                elif "isin" in check.lower():
                    check_type = "enum_check"
                    expected = check
                elif "type" in check.lower():
                    check_type = "type_check"
                    expected = check
                else:
                    check_type = "format_check"
                    expected = check

                violations.append(
                    {
                        "row_index": idx,
                        "field_name": column,
                        "check_type": check_type,
                        "expected": expected,
                        "actual_value": actual_value,
                    }
                )

    return violations

def main():
    """Main entry point: extract, validate, and report."""
    pdf_path = INPUT_DIR / 'form-template.pdf'

    if not pdf_path.exists():
        print(f"Error: PDF not found at {pdf_path}")
        violations = []
    else:
        # Extract form fields from PDF
        extracted_fields = extract_form_fields(pdf_path)

        if not extracted_fields:
            print("Warning: No form fields extracted from PDF")
            violations = []
        else:
            # Convert to DataFrame (single row)
            df = pd.DataFrame([extracted_fields])

            # Attempt type conversions for validation
            # user_id should be int
            if "user_id" in df.columns:
                try:
                    df["user_id"] = pd.to_numeric(df["user_id"], errors="coerce")
                except Exception:
                    pass

            # age should be int
            if "age" in df.columns:
                try:
                    df["age"] = pd.to_numeric(df["age"], errors="coerce")
                except Exception:
                    pass

            # score should be float
            if "score" in df.columns:
                try:
                    df["score"] = pd.to_numeric(df["score"], errors="coerce")
                except Exception:
                    pass

            # Build schema and validate
            schema = build_schema()
            violations = validate_and_report(df, schema)

    # Ensure output directory exists
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Write violations to JSON
    output_path = OUTPUT_DIR / 'violations.json'
    with open(output_path, 'w') as f:
        json.dump(violations, f, ensure_ascii=False, indent=2)

    print(f"Validation complete. {len(violations)} violation(s) found.")
    print(f"Report written to {output_path}")

if __name__ == "__main__":
    main()