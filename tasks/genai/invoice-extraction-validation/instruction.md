# Structured Invoice Extraction with Validation and Retry

## Problem Statement

Build a pipeline that extracts structured invoice data from raw unstructured invoice text, validates the extracted data against a schema, and automatically retries with a repair pass when validation fails.

## What to Build

Your program (`solution.py`) must:

1. **Define a data model** for an `Invoice` with the following fields:
   - `id` (string): invoice identifier
   - `date` (string): invoice date in YYYY-MM-DD format
   - `vendor` (string): vendor/supplier name
   - `line_items` (list of objects, each with `description` string and `unit_price` float and `quantity` int)
   - `total` (float): total invoice amount

2. **Write an extraction prompt** that instructs a language model to extract these fields from raw invoice text and return them as a JSON object matching the schema. The prompt must:
   - Clearly delimit the raw invoice text from the instructions
   - Specify the exact JSON schema the model must follow
   - State what to do when a field is absent (use `null`)

3. **Implement a mock LLM** (no real API calls) with the following deterministic behavior:
   - **First call**: returns a malformed/invalid JSON response (e.g., missing required fields, wrong types, or invalid JSON syntax)
   - **Second call**: returns a valid JSON response matching the schema
   - The mock must track how many times it has been called

4. **Build a driver** that:
   - Calls the mock LLM with the extraction prompt
   - Attempts to validate the response against the Invoice data model
   - On validation failure, constructs a critique-and-revise prompt that includes the original text, the failed response, and a description of the validation error, then calls the LLM again
   - On success (first or second attempt), stores the validated Invoice object
   - Raises an error if both attempts fail

5. **Write the result** to `output.json` as a JSON object.

## Input

No input files. The raw invoice text is hardcoded in your solution:

```
INVOICE #INV-2024-0042
Date: March 15, 2024
Vendor: Acme Supplies Co.

Items:
- Widget A x3 @ $25.00 each
- Gadget B x1 @ $150.00 each

Total Due: $225.00
```

## Output

Write `output.json` containing the extracted invoice as a JSON object with exactly these top-level keys: `id`, `date`, `vendor`, `line_items`, `total`.

Each element of `line_items` must have exactly these keys: `description`, `unit_price`, `quantity`.

Expected values:
- `id`: `"INV-2024-0042"`
- `date`: `"2024-03-15"`
- `vendor`: `"Acme Supplies Co."`
- `line_items`: two items — Widget A (quantity 3, unit_price 25.0) and Gadget B (quantity 1, unit_price 150.0)
- `total`: `225.0`

## Constraints

- No real network calls or external API usage
- The mock LLM must be called exactly twice (first call returns invalid data, second call returns valid data)
- Validation must use a Pydantic `BaseModel` (not manual dict checking)
- The retry must use a critique-and-revise prompt pattern (not simply re-calling with the original prompt)
- Both the extraction prompt and the critique-and-revise prompt must be constructed as strings and passed to the mock LLM
- `output.json` must be valid JSON parseable by `json.loads`
