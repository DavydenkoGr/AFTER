import json
import unicodedata
from decimal import Decimal, InvalidOperation
from datetime import datetime
import re
import pandas as pd


def normalize_invoice_id(val: str) -> str:
    """Strip whitespace and casefold."""
    if pd.isna(val):
        return ""
    return str(val).strip().casefold()


def normalize_due_date(val: str) -> str:
    """Parse date string to ISO 8601 (YYYY-MM-DD). Return 'INVALID' if unparseable."""
    if pd.isna(val):
        return "INVALID"
    s = str(val).strip()
    formats = [
        "%Y-%m-%d",
        "%m/%d/%Y",
        "%d/%m/%Y",
        "%B %d %Y",
        "%B %d, %Y",
        "%d-%b-%Y",
        "%b %d %Y",
        "%b %d, %Y",
        "%d %B %Y",
        "%d %b %Y",
        "%Y/%m/%d",
        "%m-%d-%Y",
        "%d.%m.%Y",
        "%Y.%m.%d",
        "%-m/%-d/%Y",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            continue
    # Try pandas as fallback
    try:
        return pd.to_datetime(s, dayfirst=False).date().isoformat()
    except Exception:
        pass
    return "INVALID"


def normalize_amount(val: str) -> str:
    """Strip currency symbols, commas; handle parentheses as negative; cast to Decimal.
    Returns plain decimal string or 'INVALID'."""
    if pd.isna(val):
        return "INVALID"
    s = str(val).strip()
    # Check for parentheses-as-negative: (123.45)
    negative = False
    if s.startswith("(") and s.endswith(")"):
        negative = True
        s = s[1:-1].strip()
    # Strip currency symbols
    s = re.sub(r"[$\u20ac\xa3\xa5\u20b9]", "", s)
    # Strip commas (thousands separators)
    s = s.replace(",", "")
    s = s.strip()
    if negative:
        s = "-" + s
    try:
        d = Decimal(s)
        return str(d)
    except InvalidOperation:
        return "INVALID"


def normalize_vendor_name(val: str) -> str:
    """NFKC normalize, collapse whitespace, strip."""
    if pd.isna(val):
        return ""
    s = str(val)
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def reconcile_invoices(left_df: pd.DataFrame, right_df: pd.DataFrame) -> list:
    """Compare invoice records from two sources and return a list of diff records."""
    # Work on copies
    left = left_df.copy()
    right = right_df.copy()

    # Normalize join key
    left["_norm_id"] = left["invoice_id"].apply(normalize_invoice_id)
    right["_norm_id"] = right["invoice_id"].apply(normalize_invoice_id)

    # Join on normalized ID
    merged = pd.merge(left, right, on="_norm_id", suffixes=("_left", "_right"))

    diffs = []

    for _, row in merged.iterrows():
        record_id = row["_norm_id"]

        # Compare amount
        left_amount = normalize_amount(row["amount_left"])
        right_amount = normalize_amount(row["amount_right"])
        if left_amount != right_amount:
            diffs.append({
                "record_id": record_id,
                "field": "amount",
                "left_value": left_amount,
                "right_value": right_amount,
                "difference": f"amount mismatch: {left_amount} vs {right_amount}",
            })

        # Compare due_date
        left_date = normalize_due_date(row["due_date_left"])
        right_date = normalize_due_date(row["due_date_right"])
        if left_date != right_date:
            diffs.append({
                "record_id": record_id,
                "field": "due_date",
                "left_value": left_date,
                "right_value": right_date,
                "difference": f"due_date mismatch: {left_date} vs {right_date}",
            })

        # Compare vendor_name (case-insensitive after NFKC + whitespace normalization)
        left_vendor = normalize_vendor_name(row["vendor_name_left"])
        right_vendor = normalize_vendor_name(row["vendor_name_right"])
        # Use casefold for comparison to handle case differences like 'Acme Corp' vs 'ACME CORP'
        if left_vendor.casefold() != right_vendor.casefold():
            diffs.append({
                "record_id": record_id,
                "field": "vendor_name",
                "left_value": left_vendor,
                "right_value": right_vendor,
                "difference": f"vendor_name mismatch: {left_vendor} vs {right_vendor}",
            })

    # Sort by record_id then field
    diffs.sort(key=lambda d: (d["record_id"], d["field"]))

    return diffs


if __name__ == "__main__":
    left_df = pd.read_csv("../environment/data/left_invoices.csv", dtype=str)
    right_df = pd.read_csv("../environment/data/right_invoices.csv", dtype=str)

    diffs = reconcile_invoices(left_df, right_df)

    with open("diffs.json", "w", encoding="utf-8") as f:
        json.dump(diffs, f, ensure_ascii=False, indent=2)

    print(f"Wrote {len(diffs)} diff records to diffs.json")
