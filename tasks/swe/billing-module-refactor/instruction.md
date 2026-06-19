# Billing Module Refactor: Eliminate Primitive Obsession

## Problem Statement

You are given an `environment/data/billing.py` module that uses raw `float` values to represent monetary amounts throughout 12 public functions. This leads to:

- Repeated ad-hoc rounding (always to 2 decimal places) scattered across every function body
- Currency consistency checks duplicated in every caller
- No single place that enforces monetary invariants (non-negative amounts, valid currency codes)

Your task is to refactor `environment/data/billing.py` so that a proper value type encapsulates monetary amounts and their invariants, eliminating the duplicated validation and rounding logic from each function body, while keeping **all 12 public function signatures backward-compatible**.

## What to produce

Write the refactored module as `billing.py`. The refactored module must:

1. Introduce a value type that wraps a monetary amount together with its currency, enforcing all invariants (non-negative, valid 3-uppercase-letter currency code, 2-decimal-place rounding) in one place rather than in each function.

2. Keep all 12 public functions (`calculate_tax`, `apply_discount`, `add_line_items`, `compute_subtotal`, `compute_total`, `apply_surcharge`, `split_payment`, `convert_currency`, `format_amount`, `validate_amount`, `round_amount`, `compute_invoice_total`) with **identical signatures** to the originals — they must still accept `float` arguments and return the same Python types as before.

3. Internally use the value type so that per-function rounding and currency validation logic is removed from each function body and lives only in the value type.

## Input

The input file is `environment/data/billing.py`. Read it, refactor it, and write the result as `billing.py`.

## Output

The refactored module `billing.py`. No other output files are needed.

## Observable Behavioral Constraints

- All 12 public functions must remain importable with their original names.
- Functions that previously returned `float` must still return `float`.
- `format_amount` must still return a `str` containing the currency code and the amount formatted to 2 decimal places.
- `validate_amount` must still return `bool`.
- Passing a negative amount to any function that previously rejected negatives must still raise `ValueError`.
- Passing an invalid currency string (not in the known set) must still raise `ValueError` (or return `False` for `validate_amount`).
- All monetary results must be rounded to exactly 2 decimal places.
- `split_payment` returns a `list` of `float` values whose sum equals the original amount within 1 cent.
- `convert_currency` accepts an exchange rate as a `float` and returns a `float`.
- Adding or subtracting monetary values of mismatched currencies (internally) must raise `ValueError`.
- Constructing a monetary value with a negative amount must raise `ValueError`.
- Constructing a monetary value with an invalid currency code must raise `ValueError`.
