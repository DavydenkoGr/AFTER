import json
from pathlib import Path
from typing import Any, Dict, List

# Determine paths relative to script location
SCRIPT_DIR = Path(__file__).resolve().parent
INPUT_DIR = SCRIPT_DIR / 'environment' / 'data'
OUTPUT_DIR = SCRIPT_DIR / 'output'

# Define the ChatML message schema constraints
VALID_ROLES = {'user', 'assistant', 'system'}

def validate_message(obj: Any, line_index: int) -> tuple[bool, List[Dict[str, Any]]]:
    """
    Validate a single message object against the ChatML schema.
    Returns (is_valid, violations_list).
    Each violation is a dict with keys: line_index, field, check, value.
    """
    violations = []

    # Check if obj is a dict
    if not isinstance(obj, dict):
        violations.append({
            'line_index': line_index,
            'field': '<parse>',
            'check': 'type_error',
            'value': None
        })
        return False, violations

    # Check for required field: role
    if 'role' not in obj:
        violations.append({
            'line_index': line_index,
            'field': 'role',
            'check': 'required',
            'value': None
        })
    else:
        role = obj['role']
        # Check role type
        if not isinstance(role, str):
            violations.append({
                'line_index': line_index,
                'field': 'role',
                'check': 'type_error',
                'value': role
            })
        # Check role enum
        elif role not in VALID_ROLES:
            violations.append({
                'line_index': line_index,
                'field': 'role',
                'check': 'enum',
                'value': role
            })

    # Check for required field: content
    if 'content' not in obj:
        violations.append({
            'line_index': line_index,
            'field': 'content',
            'check': 'required',
            'value': None
        })
    else:
        content = obj['content']
        # Check content type
        if not isinstance(content, str):
            violations.append({
                'line_index': line_index,
                'field': 'content',
                'check': 'type_error',
                'value': content
            })
        # Check content non-empty
        elif len(content) == 0:
            violations.append({
                'line_index': line_index,
                'field': 'content',
                'check': 'non_empty',
                'value': content
            })

    is_valid = len(violations) == 0
    return is_valid, violations

def process_jsonl(input_path: Path) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Read and validate JSONL file.
    Returns (valid_records, violations).
    """
    valid_records = []
    all_violations = []

    with open(input_path, 'r', encoding='utf-8') as f:
        for line_index, line in enumerate(f):
            line = line.rstrip('\n')

            # Try to parse JSON
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                all_violations.append({
                    'line_index': line_index,
                    'field': '<parse>',
                    'check': 'parse_error',
                    'value': None
                })
                continue

            # Validate the parsed object
            is_valid, violations = validate_message(obj, line_index)

            if is_valid:
                valid_records.append(obj)
            else:
                all_violations.extend(violations)

    return valid_records, all_violations

def main():
    input_file = INPUT_DIR / 'messages.jsonl'

    # Ensure output directory exists
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Process the JSONL file
    valid_records, violations = process_jsonl(input_file)

    # Sort violations by line_index
    violations.sort(key=lambda v: v['line_index'])

    # Write clean JSONL
    clean_output = OUTPUT_DIR / 'clean_messages.jsonl'
    with open(clean_output, 'w', encoding='utf-8') as f:
        for record in valid_records:
            f.write(json.dumps(record, ensure_ascii=False) + '\n')

    # Write violations JSON
    violations_output = OUTPUT_DIR / 'violations.json'
    with open(violations_output, 'w', encoding='utf-8') as f:
        json.dump(violations, f, ensure_ascii=False, indent=2)

    print(f"Processed {input_file}")
    print(f"Valid records: {len(valid_records)}")
    print(f"Violations: {len(violations)}")
    print(f"Clean output: {clean_output}")
    print(f"Violations output: {violations_output}")

if __name__ == '__main__':
    main()
