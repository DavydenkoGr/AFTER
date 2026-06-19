import json
from typing import List, Optional
from pydantic import BaseModel, ValidationError


# ── 1. Pydantic data model ────────────────────────────────────────────────────

class LineItem(BaseModel):
    description: str
    unit_price: float
    quantity: int


class Invoice(BaseModel):
    id: str
    date: str          # YYYY-MM-DD
    vendor: str
    line_items: List[LineItem]
    total: float


# ── 2. Raw invoice text ───────────────────────────────────────────────────────

RAW_INVOICE = """
INVOICE #INV-2024-0042
Date: March 15, 2024
Vendor: Acme Supplies Co.

Items:
- Widget A x3 @ $25.00 each
- Gadget B x1 @ $150.00 each

Total Due: $225.00
"""


# ── 3. JSON schema for the prompt ─────────────────────────────────────────────

INVOICE_SCHEMA = json.dumps({
    "type": "object",
    "properties": {
        "id":         {"type": "string"},
        "date":       {"type": "string", "description": "YYYY-MM-DD"},
        "vendor":     {"type": "string"},
        "line_items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "description": {"type": "string"},
                    "unit_price":  {"type": "number"},
                    "quantity":    {"type": "integer"},
                },
                "required": ["description", "unit_price", "quantity"],
            },
        },
        "total": {"type": "number"},
    },
    "required": ["id", "date", "vendor", "line_items", "total"],
}, indent=2)


# ── 4. Prompt builders ────────────────────────────────────────────────────────

def build_extraction_prompt(raw_text: str) -> str:
    """
    Schema-first extraction prompt with delimiter framing.
    Technique: structured-extraction + JSON-schema output + delimiter framing.
    """
    return (
        "You are an invoice data extractor.\n"
        "Extract the invoice fields from the text inside <invoice> tags.\n"
        "Reply with ONE JSON object that matches the schema below and NOTHING ELSE.\n"
        "If a field is absent in the source text, use null.\n\n"
        f"Schema:\n{INVOICE_SCHEMA}\n\n"
        f"<invoice>\n{raw_text.strip()}\n</invoice>\n\n"
        "JSON output:"
    )


def build_critique_revise_prompt(raw_text: str, bad_response: str, error_msg: str) -> str:
    """
    Critique-and-revise prompt: feed the bad draft back with the validation
    error and ask for a corrected version.
    Technique: critique-and-revise.
    """
    return (
        "Your previous extraction attempt failed validation.\n"
        f"Validation error: {error_msg}\n\n"
        "Previous (invalid) response:\n"
        f"{bad_response}\n\n"
        "Problems with the previous response:\n"
        "1. It may be missing required fields (id, date, vendor, line_items, total).\n"
        "2. Field types may be wrong (unit_price must be a number, quantity must be an integer).\n"
        "3. The date must be in YYYY-MM-DD format.\n\n"
        "Now produce a corrected JSON object for the invoice below.\n"
        "Reply with ONE valid JSON object matching the schema and NOTHING ELSE.\n\n"
        f"Schema:\n{INVOICE_SCHEMA}\n\n"
        f"<invoice>\n{raw_text.strip()}\n</invoice>\n\n"
        "Corrected JSON output:"
    )


# ── 5. Mock LLM ───────────────────────────────────────────────────────────────

class MockLLM:
    """
    Deterministic mock that returns a malformed response on the first call
    and a valid response on the second call.
    """

    def __init__(self):
        self.call_count = 0

    def complete(self, prompt: str) -> str:
        self.call_count += 1

        if self.call_count == 1:
            # First call: intentionally malformed — missing 'id', wrong date format,
            # 'quantity' is a string instead of int.
            return json.dumps({
                "date": "March 15, 2024",   # wrong format
                "vendor": "Acme Supplies Co.",
                "line_items": [
                    {"description": "Widget A", "unit_price": 25.0, "quantity": "three"},
                ],
                # 'id' and 'total' are missing
            })

        # Second call: correct JSON
        return json.dumps({
            "id": "INV-2024-0042",
            "date": "2024-03-15",
            "vendor": "Acme Supplies Co.",
            "line_items": [
                {"description": "Widget A", "unit_price": 25.0, "quantity": 3},
                {"description": "Gadget B", "unit_price": 150.0, "quantity": 1},
            ],
            "total": 225.0,
        })


# ── 6. Driver with retry / repair loop ────────────────────────────────────────

def extract_invoice(raw_text: str, llm: MockLLM) -> Invoice:
    """
    1. Build extraction prompt and call LLM.
    2. Try Pydantic validation.
    3. On failure, build critique-and-revise prompt and retry once.
    4. Raise if second attempt also fails.
    """
    # --- First attempt ---
    extraction_prompt = build_extraction_prompt(raw_text)
    first_response = llm.complete(extraction_prompt)

    try:
        invoice = Invoice.model_validate_json(first_response)
        return invoice
    except (ValidationError, ValueError) as exc:
        first_error = str(exc)

    # --- Critique-and-revise (second attempt) ---
    revise_prompt = build_critique_revise_prompt(raw_text, first_response, first_error)
    second_response = llm.complete(revise_prompt)

    try:
        invoice = Invoice.model_validate_json(second_response)
        return invoice
    except (ValidationError, ValueError) as exc:
        raise RuntimeError(
            f"Invoice extraction failed after critique-and-revise pass.\n"
            f"Second response: {second_response}\n"
            f"Error: {exc}"
        ) from exc


# ── 7. Main ───────────────────────────────────────────────────────────────────

def main():
    llm = MockLLM()
    invoice = extract_invoice(RAW_INVOICE, llm)

    # Serialize to output.json
    output_path = "output.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(invoice.model_dump(), f, indent=2)

    print(f"Extracted invoice written to {output_path}")
    print(f"LLM was called {llm.call_count} time(s)")
    print(json.dumps(invoice.model_dump(), indent=2))


if __name__ == "__main__":
    main()
