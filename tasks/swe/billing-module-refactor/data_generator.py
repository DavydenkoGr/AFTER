#!/usr/bin/env python3
"""Generate the initial billing.py with primitive obsession smell."""

import shutil
from pathlib import Path

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)
shutil.rmtree(_ENV_DATA / "__pycache__", ignore_errors=True)

content = '''
"""Billing module — monetary amounts passed as raw floats throughout."""

from __future__ import annotations

TAX_RATES = {"USD": 0.08, "EUR": 0.07, "GBP": 0.05}
VALID_CURRENCIES = {"USD", "EUR", "GBP", "JPY", "CAD"}


def calculate_tax(amount: float, currency: str) -> float:
    """Return the tax amount for a given monetary value."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    if amount < 0:
        raise ValueError("Amount cannot be negative")
    amount = round(amount, 2)
    rate = TAX_RATES.get(currency, 0.10)
    return round(amount * rate, 2)


def apply_discount(amount: float, discount_pct: float, currency: str) -> float:
    """Apply a percentage discount (0-100) to an amount."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    if amount < 0:
        raise ValueError("Amount cannot be negative")
    if not (0 <= discount_pct <= 100):
        raise ValueError("Discount must be between 0 and 100")
    amount = round(amount, 2)
    discounted = amount * (1 - discount_pct / 100)
    return round(discounted, 2)


def add_line_items(items: list[float], currency: str) -> float:
    """Sum a list of line item amounts."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    total = 0.0
    for item in items:
        if item < 0:
            raise ValueError("Line item cannot be negative")
        total += round(item, 2)
    return round(total, 2)


def compute_subtotal(unit_price: float, quantity: int, currency: str) -> float:
    """Compute subtotal from unit price and quantity."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    if unit_price < 0:
        raise ValueError("Amount cannot be negative")
    unit_price = round(unit_price, 2)
    return round(unit_price * quantity, 2)


def compute_total(subtotal: float, tax: float, currency: str) -> float:
    """Add subtotal and tax to get total."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    if subtotal < 0 or tax < 0:
        raise ValueError("Amount cannot be negative")
    subtotal = round(subtotal, 2)
    tax = round(tax, 2)
    return round(subtotal + tax, 2)


def apply_surcharge(amount: float, surcharge: float, currency: str) -> float:
    """Add a fixed surcharge to an amount."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    if amount < 0 or surcharge < 0:
        raise ValueError("Amount cannot be negative")
    amount = round(amount, 2)
    surcharge = round(surcharge, 2)
    return round(amount + surcharge, 2)


def split_payment(amount: float, n_parts: int, currency: str) -> list[float]:
    """Split an amount into n equal parts (last part absorbs rounding)."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    if amount < 0:
        raise ValueError("Amount cannot be negative")
    if n_parts <= 0:
        raise ValueError("n_parts must be positive")
    amount = round(amount, 2)
    part = round(amount / n_parts, 2)
    parts = [part] * (n_parts - 1)
    last = round(amount - part * (n_parts - 1), 2)
    parts.append(last)
    return parts


def convert_currency(amount: float, from_currency: str, to_currency: str, rate: float) -> float:
    """Convert amount from one currency to another using given exchange rate."""
    if from_currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {from_currency}")
    if to_currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {to_currency}")
    if amount < 0:
        raise ValueError("Amount cannot be negative")
    if rate <= 0:
        raise ValueError("Exchange rate must be positive")
    amount = round(amount, 2)
    return round(amount * rate, 2)


def format_amount(amount: float, currency: str) -> str:
    """Format a monetary amount as a string."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    if amount < 0:
        raise ValueError("Amount cannot be negative")
    amount = round(amount, 2)
    return f"{currency} {amount:.2f}"


def validate_amount(amount: float, currency: str) -> bool:
    """Return True if amount and currency are valid."""
    if currency not in VALID_CURRENCIES:
        return False
    if amount < 0:
        return False
    return True


def round_amount(amount: float, currency: str) -> float:
    """Round a monetary amount to 2 decimal places after currency check."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    if amount < 0:
        raise ValueError("Amount cannot be negative")
    return round(amount, 2)


def compute_invoice_total(line_items: list[float], discount_pct: float,
                          tax_rate: float, currency: str) -> float:
    """Compute a full invoice total: sum items, apply discount, add tax."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    for item in line_items:
        if item < 0:
            raise ValueError("Line item cannot be negative")
    if not (0 <= discount_pct <= 100):
        raise ValueError("Discount must be between 0 and 100")
    if tax_rate < 0:
        raise ValueError("Tax rate cannot be negative")
    subtotal = round(sum(round(i, 2) for i in line_items), 2)
    after_discount = round(subtotal * (1 - discount_pct / 100), 2)
    tax = round(after_discount * tax_rate, 2)
    return round(after_discount + tax, 2)
'''

with open(_ENV_DATA / 'billing.py', 'w') as f:
    f.write(content)

print('Created: environment/data/billing.py')
