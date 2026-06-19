import json
import unicodedata
from decimal import Decimal, InvalidOperation
from datetime import datetime

# ---------------------------------------------------------------------------
# Two inline data sources with deliberate mismatches
# ---------------------------------------------------------------------------

# Left source: CRM CSV export simulation
# Mismatches injected:
#   record 2: revenue formatted differently ($1,250.00 vs 1250.50)
#   record 4: close_date format mismatch AND value mismatch (different month)
#   record 6: rep_name casing/whitespace mismatch
#   record 8: region mismatch (unicode + casing)
#   record 10: revenue mismatch (negative formatting)
crm_data = [
    {"record_id": 1,  "revenue": "$5,000.00",   "close_date": "01/15/2024", "rep_name": "Alice Johnson",       "region": "North"},
    {"record_id": 2,  "revenue": "$1,250.00",   "close_date": "02/20/2024", "rep_name": "Bob Smith",           "region": "South"},
    {"record_id": 3,  "revenue": "$8,750.50",   "close_date": "03/05/2024", "rep_name": "Carol White",         "region": "East"},
    {"record_id": 4,  "revenue": "$3,300.00",   "close_date": "04/10/2024", "rep_name": "David Brown",         "region": "West"},
    {"record_id": 5,  "revenue": "$12,000.00",  "close_date": "05/22/2024", "rep_name": "Eva Martinez",        "region": "North"},
    {"record_id": 6,  "revenue": "$6,500.00",   "close_date": "06/30/2024", "rep_name": "FRANK  LEE",          "region": "South"},
    {"record_id": 7,  "revenue": "$9,999.99",   "close_date": "07/14/2024", "rep_name": "Grace Kim",           "region": "East"},
    {"record_id": 8,  "revenue": "$4,200.00",   "close_date": "08/08/2024", "rep_name": "Henry Zhang",         "region": "West"},
    {"record_id": 9,  "revenue": "$7,800.00",   "close_date": "09/17/2024", "rep_name": "Iris Patel",          "region": "North"},
    {"record_id": 10, "revenue": "($500.00)",   "close_date": "10/31/2024", "rep_name": "Jack Wilson",         "region": "South"},
]

# Right source: Excel summary simulation
excel_data = [
    {"record_id": 1,  "revenue": "5000.00",      "close_date": "2024-01-15", "rep_name": "Alice Johnson",       "region": "North"},
    {"record_id": 2,  "revenue": "1250.50",      "close_date": "2024-02-20", "rep_name": "Bob Smith",           "region": "South"},   # revenue mismatch
    {"record_id": 3,  "revenue": "8750.50",      "close_date": "2024-03-05", "rep_name": "Carol White",         "region": "East"},
    {"record_id": 4,  "revenue": "3300.00",      "close_date": "2024-05-10", "rep_name": "David Brown",         "region": "West"},   # date mismatch (month 4 vs 5)
    {"record_id": 5,  "revenue": "12000.00",     "close_date": "2024-05-22", "rep_name": "Eva Martinez",        "region": "North"},
    {"record_id": 6,  "revenue": "6500.00",      "close_date": "2024-06-30", "rep_name": "Frank Lee",           "region": "South"},   # rep_name mismatch
    {"record_id": 7,  "revenue": "9999.99",      "close_date": "2024-07-14", "rep_name": "Grace Kim",           "region": "East"},
    {"record_id": 8,  "revenue": "4200.00",      "close_date": "2024-08-08", "rep_name": "Henry Zhang",         "region": "WEST"},   # region mismatch (casing)
    {"record_id": 9,  "revenue": "7800.00",      "close_date": "2024-09-17", "rep_name": "Iris Patel",          "region": "North"},
    {"record_id": 10, "revenue": "-500.00",      "close_date": "2024-10-31", "rep_name": "Jack Wilson",         "region": "South"},
]

# ---------------------------------------------------------------------------
# Normalization helpers
# ---------------------------------------------------------------------------

def normalize_money(value: str) -> Decimal:
    """Strip currency symbols, commas, spaces; handle parentheses as negative."""
    s = str(value).strip()
    negative = False
    if s.startswith('(') and s.endswith(')'):
        negative = True
        s = s[1:-1]
    # Remove currency symbols and thousands separators
    for ch in ('$', '£', '€', ',', ' '):
        s = s.replace(ch, '')
    if s.startswith('-'):
        negative = True
        s = s[1:]
    try:
        result = Decimal(s)
    except InvalidOperation:
        raise ValueError(f"Cannot parse money value: {value!r}")
    return -result if negative else result


def normalize_date(value: str) -> str:
    """Parse various date formats and return ISO 8601 YYYY-MM-DD."""
    s = str(value).strip()
    for fmt in ("%m/%d/%Y", "%Y-%m-%d", "%d-%m-%Y", "%m-%d-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            continue
    raise ValueError(f"Cannot parse date value: {value!r}")


def normalize_text(value: str) -> str:
    """NFKC normalize, collapse whitespace, strip."""
    s = unicodedata.normalize('NFKC', str(value))
    # Collapse runs of whitespace
    parts = s.split()
    return ' '.join(parts)


# ---------------------------------------------------------------------------
# Normalize both sources
# ---------------------------------------------------------------------------

def normalize_record(rec: dict, source_label: str, row_idx: int) -> dict:
    return {
        "record_id": int(rec["record_id"]),
        "revenue": normalize_money(rec["revenue"]),
        "close_date": normalize_date(rec["close_date"]),
        "rep_name": normalize_text(rec["rep_name"]),
        "region": normalize_text(rec["region"]),
        "_source": f"{source_label}:row:{row_idx}",
    }


crm_normalized = {}
for i, rec in enumerate(crm_data):
    n = normalize_record(rec, "crm", i)
    crm_normalized[n["record_id"]] = n

excel_normalized = {}
for i, rec in enumerate(excel_data):
    n = normalize_record(rec, "excel", i)
    excel_normalized[n["record_id"]] = n

# ---------------------------------------------------------------------------
# Compare field by field
# ---------------------------------------------------------------------------

FIELDS = ["revenue", "close_date", "rep_name", "region"]

diff_ledger = []
clean_records = []

all_ids = sorted(set(crm_normalized) | set(excel_normalized))

for rid in all_ids:
    left = crm_normalized.get(rid)
    right = excel_normalized.get(rid)
    if left is None or right is None:
        continue  # skip records not present in both

    record_diffs = []
    for field in FIELDS:
        lv = left[field]
        rv = right[field]
        # Compare: Decimal for revenue, string for others
        if lv != rv:
            record_diffs.append({
                "record_id": rid,
                "field": field,
                "left_value": str(lv),
                "right_value": str(rv),
                "difference": f"{field} differs: left={lv!r} right={rv!r}",
                "left_source": left["_source"],
                "right_source": right["_source"],
            })

    if record_diffs:
        diff_ledger.extend(record_diffs)
    else:
        clean_records.append(rid)

# ---------------------------------------------------------------------------
# Write outputs
# ---------------------------------------------------------------------------

with open("diff_ledger.json", "w", encoding="utf-8") as f:
    json.dump(diff_ledger, f, ensure_ascii=False, indent=2)

with open("clean_records.json", "w", encoding="utf-8") as f:
    json.dump(clean_records, f, ensure_ascii=False, indent=2)

print(f"diff_ledger.json: {len(diff_ledger)} mismatch(es)")
print(f"clean_records.json: {len(clean_records)} clean record(s)")
