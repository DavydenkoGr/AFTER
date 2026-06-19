# Template Filler with Validation Test Suite

## Problem Statement

You must implement a robust Word document template filler that replaces placeholders with values from a data dictionary. The implementation must handle Word's "split placeholder" problem, where placeholders like `{{FIRST_NAME}}` are split across multiple XML runs due to formatting or spell-check.

You will then write a comprehensive pytest suite that validates the implementation against various template structures and edge cases.

## Input Files

The following template files are provided:

- **environment/data/template_with_splits.docx**: A Word document with intentionally split placeholders `{{FIRST_NAME}}` and `{{LAST_NAME}}` across multiple runs
- **environment/data/template_with_table.docx**: A Word document containing placeholders in nested table cells
- **environment/data/template_with_header.docx**: A Word document with a placeholder in the header section
- **environment/data/simple_template.docx**: A basic template with unsplit placeholders for baseline testing
- **environment/data/template_with_footer.docx**: A Word document with a placeholder in the footer section

## Output Files

Your solution must produce:

- **filled_splits.docx**: Output from filling `environment/data/template_with_splits.docx` with sample data
- **filled_table.docx**: Output from filling `environment/data/template_with_table.docx` with sample data
- **filled_header.docx**: Output from filling `environment/data/template_with_header.docx` with sample data
- **filled_simple.docx**: Output from filling `environment/data/simple_template.docx` with sample data
- **filled_footer.docx**: Output from filling `environment/data/template_with_footer.docx` with sample data
- **fill_results.json**: A JSON file containing metadata about the fill operations (number of placeholders replaced, success/failure status for each template)

## Function Signature

Implement a function with this signature:

```python
def fill_template(doc_path: str, data_dict: dict) -> Document:
    """
    Fill a Word document template with placeholder replacement.

    Args:
        doc_path: Path to the template .docx file
        data_dict: Dictionary mapping placeholder keys (without braces) to values

    Returns:
        A Document object with placeholders replaced

    Raises:
        FileNotFoundError: If the template file does not exist
        ValueError: If data_dict is not a valid dictionary
    """
```

## Requirements

1. **Split Placeholder Handling**: Correctly replace placeholders that are split across multiple XML runs (the core challenge)
2. **Paragraph-Level Processing**: Use paragraph-level text reconstruction, not run-level replacement
3. **Table Support**: Handle placeholders in regular tables and nested tables recursively
4. **Header/Footer Support**: Process placeholders in document headers and footers
5. **Placeholder Format**: Recognize placeholders in the format `{{KEY_NAME}}` where KEY_NAME contains uppercase letters and underscores
6. **Missing Keys**: If a placeholder key is not in the data dictionary, leave the placeholder unchanged
7. **Non-Placeholder Text**: Text that does not match the placeholder pattern should pass through unchanged
8. **Formatting Preservation**: Preserve the formatting of the first run when rebuilding paragraphs

## Constraints

- All placeholders use the format `{{UPPERCASE_WITH_UNDERSCORES}}`
- Data values are converted to strings before insertion
- The solution must work with python-docx library
- All output documents must be valid .docx files
- The fill_results.json must contain a "results" key with a list of operation records

## Testing Requirements

Your test suite must include:

1. **Split Placeholder Tests**: Verify that split placeholders are correctly replaced
2. **Table Tests**: Verify nested table placeholder replacement
3. **Header/Footer Tests**: Verify header and footer placeholder replacement
4. **Missing Key Tests**: Verify behavior when placeholder keys are absent from data
5. **Edge Case Tests**: Non-existent placeholders, empty data dict, special characters in values
6. **Property-Based Tests**: Round-trip consistency using hypothesis (fill a template and verify the output contains the expected values)
7. **Error Handling Tests**: Invalid file paths, malformed data, corrupted templates
8. **Parametrized Tests**: Multiple scenarios with different data and templates
