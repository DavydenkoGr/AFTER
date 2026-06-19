import json
import os
import pytest


OUTPUT_FILE = "output/output.json"


@pytest.fixture(scope="module")
def output_data():
    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


# ── File existence & structure ────────────────────────────────────────────────

def test_output_file_exists():
    assert os.path.isfile(OUTPUT_FILE), "output.json was not created"


def test_output_is_valid_json():
    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        content = f.read()
    data = json.loads(content)  # must not raise
    assert isinstance(data, dict)


def test_output_has_all_top_level_keys(output_data):
    required = {"id", "date", "vendor", "line_items", "total"}
    assert required == set(output_data.keys()), (
        f"Expected keys {required}, got {set(output_data.keys())}"
    )


# ── Field-level correctness ───────────────────────────────────────────────────

def test_invoice_id(output_data):
    assert output_data["id"] == "INV-2024-0042"


def test_invoice_date(output_data):
    assert output_data["date"] == "2024-03-15"


def test_invoice_vendor(output_data):
    assert output_data["vendor"] == "Acme Supplies Co."


def test_invoice_total(output_data):
    assert output_data["total"] == pytest.approx(225.0)


# ── line_items structure ──────────────────────────────────────────────────────

def test_line_items_is_list(output_data):
    assert isinstance(output_data["line_items"], list)


def test_line_items_count(output_data):
    assert len(output_data["line_items"]) == 2


def test_each_line_item_has_required_keys(output_data):
    required = {"description", "unit_price", "quantity"}
    for item in output_data["line_items"]:
        assert required == set(item.keys()), (
            f"Line item missing keys. Got: {set(item.keys())}"
        )


def test_widget_a_present(output_data):
    descriptions = [item["description"] for item in output_data["line_items"]]
    assert "Widget A" in descriptions


def test_gadget_b_present(output_data):
    descriptions = [item["description"] for item in output_data["line_items"]]
    assert "Gadget B" in descriptions


def test_widget_a_quantity(output_data):
    widget = next(i for i in output_data["line_items"] if i["description"] == "Widget A")
    assert widget["quantity"] == 3


def test_widget_a_unit_price(output_data):
    widget = next(i for i in output_data["line_items"] if i["description"] == "Widget A")
    assert widget["unit_price"] == pytest.approx(25.0)


def test_gadget_b_quantity(output_data):
    gadget = next(i for i in output_data["line_items"] if i["description"] == "Gadget B")
    assert gadget["quantity"] == 1


def test_gadget_b_unit_price(output_data):
    gadget = next(i for i in output_data["line_items"] if i["description"] == "Gadget B")
    assert gadget["unit_price"] == pytest.approx(150.0)


# ── Type correctness ──────────────────────────────────────────────────────────

def test_total_is_numeric(output_data):
    assert isinstance(output_data["total"], (int, float))


def test_unit_prices_are_numeric(output_data):
    for item in output_data["line_items"]:
        assert isinstance(item["unit_price"], (int, float)), (
            f"unit_price should be numeric, got {type(item['unit_price'])}"
        )


def test_quantities_are_integers(output_data):
    for item in output_data["line_items"]:
        assert isinstance(item["quantity"], int), (
            f"quantity should be int, got {type(item['quantity'])}"
        )


def test_id_is_string(output_data):
    assert isinstance(output_data["id"], str)


def test_date_is_string(output_data):
    assert isinstance(output_data["date"], str)


def test_vendor_is_string(output_data):
    assert isinstance(output_data["vendor"], str)


# ── Date format ───────────────────────────────────────────────────────────────

def test_date_format_is_iso(output_data):
    """Date must be YYYY-MM-DD."""
    import re
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", output_data["date"]), (
        f"Date '{output_data['date']}' is not in YYYY-MM-DD format"
    )


# ── Math sanity check ─────────────────────────────────────────────────────────

def test_line_items_sum_matches_total(output_data):
    computed = sum(
        item["unit_price"] * item["quantity"]
        for item in output_data["line_items"]
    )
    assert computed == pytest.approx(output_data["total"], rel=1e-4), (
        f"Sum of line items ({computed}) does not match total ({output_data['total']})"
    )
