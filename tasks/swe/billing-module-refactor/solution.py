#!/usr/bin/env python3
"""Refactor billing.py to introduce a Money value object."""

from pathlib import Path

refactored = '''
"""Billing module — monetary amounts managed via Money value object."""

from __future__ import annotations

import decimal
from decimal import Decimal, ROUND_HALF_UP

TAX_RATES = {"USD": 0.08, "EUR": 0.07, "GBP": 0.05}
VALID_CURRENCIES = {"USD", "EUR", "GBP", "JPY", "CAD"}

_TWO_PLACES = Decimal("0.01")


class Money:
    """Value object representing a monetary amount with currency."""

    __slots__ = ("_amount", "_currency")

    def __init__(self, amount: Decimal, currency: str) -> None:
        if not (isinstance(currency, str) and len(currency) == 3 and currency.isalpha() and currency.isupper()):
            raise ValueError(f"Invalid currency code: {currency!r}")
        amount = Decimal(amount).quantize(_TWO_PLACES, rounding=ROUND_HALF_UP)
        if amount < Decimal("0"):
            raise ValueError(f"Amount cannot be negative: {amount}")
        object.__setattr__(self, "_amount", amount)
        object.__setattr__(self, "_currency", currency)

    @classmethod
    def from_float(cls, value: float, currency: str) -> "Money":
        """Construct a Money from a raw float and currency string."""
        return cls(Decimal(str(value)), currency)

    @property
    def amount(self) -> Decimal:
        return self._amount

    @property
    def currency(self) -> str:
        return self._currency

    def __add__(self, other: "Money") -> "Money":
        if not isinstance(other, Money):
            return NotImplemented
        if self._currency != other._currency:
            raise ValueError(
                f"Cannot add {self._currency} and {other._currency}"
            )
        return Money(self._amount + other._amount, self._currency)

    def __sub__(self, other: "Money") -> "Money":
        if not isinstance(other, Money):
            return NotImplemented
        if self._currency != other._currency:
            raise ValueError(
                f"Cannot subtract {other._currency} from {self._currency}"
            )
        return Money(self._amount - other._amount, self._currency)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return self._amount == other._amount and self._currency == other._currency

    def __float__(self) -> float:
        return float(self._amount)

    def __repr__(self) -> str:
        return f"Money({self._amount}, {self._currency!r})"

    def __setattr__(self, name: str, value: object) -> None:
        raise AttributeError("Money is immutable")


# ---------------------------------------------------------------------------
# Public API — signatures unchanged; internally use Money
# ---------------------------------------------------------------------------

def calculate_tax(amount: float, currency: str) -> float:
    """Return the tax amount for a given monetary value."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    m = Money.from_float(amount, currency)
    rate = Decimal(str(TAX_RATES.get(currency, 0.10)))
    tax = Money(m.amount * rate, currency)
    return float(tax)


def apply_discount(amount: float, discount_pct: float, currency: str) -> float:
    """Apply a percentage discount (0-100) to an amount."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    if not (0 <= discount_pct <= 100):
        raise ValueError("Discount must be between 0 and 100")
    m = Money.from_float(amount, currency)
    factor = Decimal(str(1 - discount_pct / 100))
    discounted = Money(m.amount * factor, currency)
    return float(discounted)


def add_line_items(items: list[float], currency: str) -> float:
    """Sum a list of line item amounts."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    total = Money(Decimal("0"), currency)
    for item in items:
        total = total + Money.from_float(item, currency)
    return float(total)


def compute_subtotal(unit_price: float, quantity: int, currency: str) -> float:
    """Compute subtotal from unit price and quantity."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    m = Money.from_float(unit_price, currency)
    result = Money(m.amount * Decimal(quantity), currency)
    return float(result)


def compute_total(subtotal: float, tax: float, currency: str) -> float:
    """Add subtotal and tax to get total."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    m_sub = Money.from_float(subtotal, currency)
    m_tax = Money.from_float(tax, currency)
    return float(m_sub + m_tax)


def apply_surcharge(amount: float, surcharge: float, currency: str) -> float:
    """Add a fixed surcharge to an amount."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    m_amount = Money.from_float(amount, currency)
    m_surcharge = Money.from_float(surcharge, currency)
    return float(m_amount + m_surcharge)


def split_payment(amount: float, n_parts: int, currency: str) -> list[float]:
    """Split an amount into n equal parts (last part absorbs rounding)."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    if n_parts <= 0:
        raise ValueError("n_parts must be positive")
    m = Money.from_float(amount, currency)
    part = Money(m.amount / Decimal(n_parts), currency)
    parts = [float(part)] * (n_parts - 1)
    remainder_amount = m.amount - part.amount * Decimal(n_parts - 1)
    last = Money(remainder_amount, currency)
    parts.append(float(last))
    return parts


def convert_currency(
    amount: float, from_currency: str, to_currency: str, rate: float
) -> float:
    """Convert amount from one currency to another using given exchange rate."""
    if from_currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {from_currency}")
    if to_currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {to_currency}")
    if rate <= 0:
        raise ValueError("Exchange rate must be positive")
    m = Money.from_float(amount, from_currency)
    converted = Money(m.amount * Decimal(str(rate)), to_currency)
    return float(converted)


def format_amount(amount: float, currency: str) -> str:
    """Format a monetary amount as a string."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    m = Money.from_float(amount, currency)
    return f"{m.currency} {m.amount:.2f}"


def validate_amount(amount: float, currency: str) -> bool:
    """Return True if amount and currency are valid."""
    if currency not in VALID_CURRENCIES:
        return False
    try:
        Money.from_float(amount, currency)
        return True
    except ValueError:
        return False


def round_amount(amount: float, currency: str) -> float:
    """Round a monetary amount to 2 decimal places after currency check."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    return float(Money.from_float(amount, currency))


def compute_invoice_total(
    line_items: list[float],
    discount_pct: float,
    tax_rate: float,
    currency: str,
) -> float:
    """Compute a full invoice total: sum items, apply discount, add tax."""
    if currency not in VALID_CURRENCIES:
        raise ValueError(f"Unknown currency: {currency}")
    if not (0 <= discount_pct <= 100):
        raise ValueError("Discount must be between 0 and 100")
    if tax_rate < 0:
        raise ValueError("Tax rate cannot be negative")
    subtotal = Money(Decimal("0"), currency)
    for item in line_items:
        subtotal = subtotal + Money.from_float(item, currency)
    factor = Decimal(str(1 - discount_pct / 100))
    after_discount = Money(subtotal.amount * factor, currency)
    tax_amount = Money(after_discount.amount * Decimal(str(tax_rate)), currency)
    total = after_discount + tax_amount
    return float(total)
'''

with open('billing.py', 'w') as f:
    f.write(refactored)

print('Refactored billing.py written.')
