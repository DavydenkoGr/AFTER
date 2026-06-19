#!/usr/bin/env python3
"""Behavioral tests for the refactored billing.py.

All assertions are on observable outputs only: return values, raised exceptions,
and string content of output. No implementation details are tested.
"""


import pytest


@pytest.fixture(scope="session")
def billing():
    """Import billing module fresh after solution rewrites it."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("billing", "output/billing.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------------------
# calculate_tax
# ---------------------------------------------------------------------------

def test_calculate_tax_usd_returns_float(billing):
    result = billing.calculate_tax(100.0, "USD")
    assert isinstance(result, float)

def test_calculate_tax_usd_value(billing):
    assert billing.calculate_tax(100.0, "USD") == 8.0

def test_calculate_tax_eur_value(billing):
    assert billing.calculate_tax(200.0, "EUR") == 14.0

def test_calculate_tax_gbp_value(billing):
    assert billing.calculate_tax(100.0, "GBP") == 5.0

def test_calculate_tax_invalid_currency_raises(billing):
    with pytest.raises(ValueError):
        billing.calculate_tax(100.0, "XYZ")

def test_calculate_tax_negative_raises(billing):
    with pytest.raises(ValueError):
        billing.calculate_tax(-10.0, "USD")

def test_calculate_tax_rounded_to_two_places(billing):
    result = billing.calculate_tax(100.0, "USD")
    assert result == round(result, 2)


# ---------------------------------------------------------------------------
# apply_discount
# ---------------------------------------------------------------------------

def test_apply_discount_basic(billing):
    result = billing.apply_discount(100.0, 10.0, "USD")
    assert isinstance(result, float)
    assert result == 90.0

def test_apply_discount_zero_pct(billing):
    assert billing.apply_discount(50.0, 0.0, "EUR") == 50.0

def test_apply_discount_full_pct(billing):
    assert billing.apply_discount(50.0, 100.0, "USD") == 0.0

def test_apply_discount_invalid_pct_raises(billing):
    with pytest.raises(ValueError):
        billing.apply_discount(100.0, 110.0, "USD")

def test_apply_discount_negative_pct_raises(billing):
    with pytest.raises(ValueError):
        billing.apply_discount(100.0, -5.0, "USD")

def test_apply_discount_negative_amount_raises(billing):
    with pytest.raises(ValueError):
        billing.apply_discount(-10.0, 10.0, "USD")

def test_apply_discount_invalid_currency_raises(billing):
    with pytest.raises(ValueError):
        billing.apply_discount(100.0, 10.0, "ZZZ")

def test_apply_discount_result_rounded(billing):
    result = billing.apply_discount(33.33, 10.0, "USD")
    assert result == round(result, 2)


# ---------------------------------------------------------------------------
# add_line_items
# ---------------------------------------------------------------------------

def test_add_line_items_basic(billing):
    result = billing.add_line_items([10.0, 20.0, 30.0], "USD")
    assert isinstance(result, float)
    assert result == 60.0

def test_add_line_items_empty(billing):
    assert billing.add_line_items([], "USD") == 0.0

def test_add_line_items_negative_item_raises(billing):
    with pytest.raises(ValueError):
        billing.add_line_items([10.0, -5.0], "USD")

def test_add_line_items_invalid_currency_raises(billing):
    with pytest.raises(ValueError):
        billing.add_line_items([10.0], "ABC")

def test_add_line_items_result_rounded(billing):
    result = billing.add_line_items([1.005, 2.005], "USD")
    assert result == round(result, 2)


# ---------------------------------------------------------------------------
# compute_subtotal
# ---------------------------------------------------------------------------

def test_compute_subtotal_basic(billing):
    result = billing.compute_subtotal(9.99, 3, "USD")
    assert isinstance(result, float)
    assert result == round(9.99 * 3, 2)

def test_compute_subtotal_negative_price_raises(billing):
    with pytest.raises(ValueError):
        billing.compute_subtotal(-1.0, 3, "USD")

def test_compute_subtotal_invalid_currency_raises(billing):
    with pytest.raises(ValueError):
        billing.compute_subtotal(10.0, 2, "XXX")

def test_compute_subtotal_result_rounded(billing):
    result = billing.compute_subtotal(9.99, 3, "USD")
    assert result == round(result, 2)


# ---------------------------------------------------------------------------
# compute_total
# ---------------------------------------------------------------------------

def test_compute_total_basic(billing):
    result = billing.compute_total(100.0, 8.0, "USD")
    assert isinstance(result, float)
    assert result == 108.0

def test_compute_total_negative_subtotal_raises(billing):
    with pytest.raises(ValueError):
        billing.compute_total(-1.0, 8.0, "USD")

def test_compute_total_negative_tax_raises(billing):
    with pytest.raises(ValueError):
        billing.compute_total(100.0, -1.0, "USD")

def test_compute_total_invalid_currency_raises(billing):
    with pytest.raises(ValueError):
        billing.compute_total(100.0, 8.0, "QQQ")

def test_compute_total_result_rounded(billing):
    result = billing.compute_total(100.0, 8.0, "USD")
    assert result == round(result, 2)


# ---------------------------------------------------------------------------
# apply_surcharge
# ---------------------------------------------------------------------------

def test_apply_surcharge_basic(billing):
    result = billing.apply_surcharge(50.0, 5.0, "GBP")
    assert isinstance(result, float)
    assert result == 55.0

def test_apply_surcharge_negative_amount_raises(billing):
    with pytest.raises(ValueError):
        billing.apply_surcharge(-10.0, 5.0, "USD")

def test_apply_surcharge_negative_surcharge_raises(billing):
    with pytest.raises(ValueError):
        billing.apply_surcharge(100.0, -5.0, "USD")

def test_apply_surcharge_invalid_currency_raises(billing):
    with pytest.raises(ValueError):
        billing.apply_surcharge(50.0, 5.0, "ZZZ")


# ---------------------------------------------------------------------------
# split_payment
# ---------------------------------------------------------------------------

def test_split_payment_even(billing):
    parts = billing.split_payment(90.0, 3, "USD")
    assert isinstance(parts, list)
    assert len(parts) == 3
    assert all(isinstance(p, float) for p in parts)
    assert abs(sum(parts) - 90.0) < 0.01

def test_split_payment_uneven_sum(billing):
    parts = billing.split_payment(10.0, 3, "USD")
    assert len(parts) == 3
    assert abs(sum(parts) - 10.0) < 0.01

def test_split_payment_single_part(billing):
    parts = billing.split_payment(42.42, 1, "USD")
    assert len(parts) == 1
    assert parts[0] == 42.42

def test_split_payment_invalid_n_raises(billing):
    with pytest.raises(ValueError):
        billing.split_payment(100.0, 0, "USD")

def test_split_payment_negative_amount_raises(billing):
    with pytest.raises(ValueError):
        billing.split_payment(-10.0, 3, "USD")

def test_split_payment_invalid_currency_raises(billing):
    with pytest.raises(ValueError):
        billing.split_payment(100.0, 2, "ZZZ")

def test_split_payment_all_parts_rounded(billing):
    parts = billing.split_payment(10.0, 3, "USD")
    for p in parts:
        assert p == round(p, 2)


# ---------------------------------------------------------------------------
# convert_currency
# ---------------------------------------------------------------------------

def test_convert_currency_basic(billing):
    result = billing.convert_currency(100.0, "USD", "EUR", 0.85)
    assert isinstance(result, float)
    assert result == 85.0

def test_convert_currency_invalid_rate_raises(billing):
    with pytest.raises(ValueError):
        billing.convert_currency(100.0, "USD", "EUR", -1.0)

def test_convert_currency_zero_rate_raises(billing):
    with pytest.raises(ValueError):
        billing.convert_currency(100.0, "USD", "EUR", 0.0)

def test_convert_currency_invalid_from_raises(billing):
    with pytest.raises(ValueError):
        billing.convert_currency(100.0, "ZZZ", "EUR", 1.0)

def test_convert_currency_invalid_to_raises(billing):
    with pytest.raises(ValueError):
        billing.convert_currency(100.0, "USD", "ZZZ", 1.0)

def test_convert_currency_negative_amount_raises(billing):
    with pytest.raises(ValueError):
        billing.convert_currency(-10.0, "USD", "EUR", 0.85)

def test_convert_currency_result_rounded(billing):
    result = billing.convert_currency(100.0, "USD", "EUR", 0.856789)
    assert result == round(result, 2)


# ---------------------------------------------------------------------------
# format_amount
# ---------------------------------------------------------------------------

def test_format_amount_returns_string(billing):
    result = billing.format_amount(42.5, "USD")
    assert isinstance(result, str)

def test_format_amount_contains_currency(billing):
    result = billing.format_amount(42.5, "USD")
    assert "USD" in result

def test_format_amount_contains_two_decimal_value(billing):
    result = billing.format_amount(42.5, "USD")
    assert "42.50" in result

def test_format_amount_invalid_currency_raises(billing):
    with pytest.raises(ValueError):
        billing.format_amount(10.0, "INVALID")

def test_format_amount_negative_raises(billing):
    with pytest.raises(ValueError):
        billing.format_amount(-5.0, "USD")


# ---------------------------------------------------------------------------
# validate_amount
# ---------------------------------------------------------------------------

def test_validate_amount_valid(billing):
    assert billing.validate_amount(10.0, "USD") is True

def test_validate_amount_zero_valid(billing):
    assert billing.validate_amount(0.0, "USD") is True

def test_validate_amount_negative_returns_false(billing):
    assert billing.validate_amount(-1.0, "USD") is False

def test_validate_amount_bad_currency_returns_false(billing):
    assert billing.validate_amount(10.0, "XYZ") is False

def test_validate_amount_returns_bool(billing):
    result = billing.validate_amount(10.0, "USD")
    assert isinstance(result, bool)


# ---------------------------------------------------------------------------
# round_amount
# ---------------------------------------------------------------------------

def test_round_amount_basic(billing):
    result = billing.round_amount(3.14159, "USD")
    assert isinstance(result, float)
    assert result == round(3.14159, 2)

def test_round_amount_already_rounded(billing):
    assert billing.round_amount(3.14, "USD") == 3.14

def test_round_amount_negative_raises(billing):
    with pytest.raises(ValueError):
        billing.round_amount(-0.01, "USD")

def test_round_amount_invalid_currency_raises(billing):
    with pytest.raises(ValueError):
        billing.round_amount(3.14, "ZZZ")


# ---------------------------------------------------------------------------
# compute_invoice_total
# ---------------------------------------------------------------------------

def test_compute_invoice_total_basic(billing):
    # items=[100, 50], discount=10%, tax_rate=0.08
    # subtotal=150, after_discount=135, tax=10.80, total=145.80
    result = billing.compute_invoice_total([100.0, 50.0], 10.0, 0.08, "USD")
    assert isinstance(result, float)
    assert result == 145.80

def test_compute_invoice_total_no_discount(billing):
    result = billing.compute_invoice_total([200.0], 0.0, 0.07, "EUR")
    assert result == 214.0

def test_compute_invoice_total_invalid_currency_raises(billing):
    with pytest.raises(ValueError):
        billing.compute_invoice_total([100.0], 0.0, 0.08, "XXX")

def test_compute_invoice_total_negative_item_raises(billing):
    with pytest.raises(ValueError):
        billing.compute_invoice_total([100.0, -10.0], 0.0, 0.08, "USD")

def test_compute_invoice_total_invalid_discount_raises(billing):
    with pytest.raises(ValueError):
        billing.compute_invoice_total([100.0], 110.0, 0.08, "USD")

def test_compute_invoice_total_negative_tax_rate_raises(billing):
    with pytest.raises(ValueError):
        billing.compute_invoice_total([100.0], 0.0, -0.01, "USD")

def test_compute_invoice_total_result_rounded(billing):
    result = billing.compute_invoice_total([100.0, 50.0], 10.0, 0.08, "USD")
    assert result == round(result, 2)

def test_compute_invoice_total_full_discount(billing):
    result = billing.compute_invoice_total([100.0], 100.0, 0.08, "USD")
    assert result == 0.0


# ---------------------------------------------------------------------------
# Cross-function consistency checks
# ---------------------------------------------------------------------------

def test_tax_plus_subtotal_equals_total(billing):
    subtotal = 100.0
    tax = billing.calculate_tax(subtotal, "USD")
    total = billing.compute_total(subtotal, tax, "USD")
    assert total == round(subtotal + tax, 2)

def test_split_payment_parts_sum_to_original(billing):
    original = 100.0
    parts = billing.split_payment(original, 7, "USD")
    assert len(parts) == 7
    assert abs(sum(parts) - original) < 0.01

def test_add_line_items_matches_compute_subtotal(billing):
    # 3 units at 10.00 each
    subtotal = billing.compute_subtotal(10.0, 3, "USD")
    line_sum = billing.add_line_items([10.0, 10.0, 10.0], "USD")
    assert subtotal == line_sum
