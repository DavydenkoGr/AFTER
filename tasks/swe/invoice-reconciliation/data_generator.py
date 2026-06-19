#!/usr/bin/env python3
"""Generate invoice reconciliation test data.

Writes left_invoices.csv and right_invoices.csv directly to environment/data/.
"""
import csv
import random
from pathlib import Path

random.seed(42)

# Ensure environment/data/ exists
data_dir = Path("environment/data")
data_dir.mkdir(parents=True, exist_ok=True)

# Define invoice records
# Some will match perfectly, some will have discrepancies

left_records = [
    # Perfect matches (after normalization)
    {"invoice_id": "INV-001", "amount": "$1,234.56", "due_date": "2024-03-15", "vendor_name": "Acme Corp"},
    {"invoice_id": "  INV-002  ", "amount": "500.00", "due_date": "03/20/2024", "vendor_name": "Beta  Industries"},
    {"invoice_id": "INV-003", "amount": "€2,000.00", "due_date": "April 1 2024", "vendor_name": "Gamma LLC"},
    # Amount mismatch
    {"invoice_id": "INV-004", "amount": "$999.99", "due_date": "2024-04-10", "vendor_name": "Delta Co"},
    # Due date mismatch
    {"invoice_id": "INV-005", "amount": "£750.00", "due_date": "2024-05-01", "vendor_name": "Epsilon Ltd"},
    # Vendor name mismatch
    {"invoice_id": "INV-006", "amount": "300.00", "due_date": "2024-06-15", "vendor_name": "Zeta   Corp"},
    # Multiple mismatches
    {"invoice_id": "INV-007", "amount": "$1,500.00", "due_date": "2024-07-01", "vendor_name": "Eta Enterprises"},
    # Negative amount
    {"invoice_id": "INV-008", "amount": "(200.00)", "due_date": "2024-08-15", "vendor_name": "Theta Inc"},
    # Case difference in ID
    {"invoice_id": "inv-009", "amount": "$450.00", "due_date": "15-Sep-2024", "vendor_name": "Iota Group"},
    # Unicode vendor name
    {"invoice_id": "INV-010", "amount": "1000.00", "due_date": "2024-10-01", "vendor_name": "\u00c9lan Vital"},
    # Only in left (no match)
    {"invoice_id": "INV-011", "amount": "600.00", "due_date": "2024-11-01", "vendor_name": "Kappa LLC"},
    # Amount with comma
    {"invoice_id": "INV-012", "amount": "$12,345.67", "due_date": "2024-12-01", "vendor_name": "Lambda Corp"},
    # Date format variation
    {"invoice_id": "INV-013", "amount": "800.00", "due_date": "January 15 2025", "vendor_name": "Mu Partners"},
    # Whitespace in vendor
    {"invoice_id": "INV-014", "amount": "250.00", "due_date": "2025-02-28", "vendor_name": "Nu  &  Xi Corp"},
    # All three fields mismatch
    {"invoice_id": "INV-015", "amount": "$3,000.00", "due_date": "2025-03-01", "vendor_name": "Omicron Ltd"},
]

right_records = [
    # Perfect matches
    {"invoice_id": "inv-001", "amount": "1234.56", "due_date": "March 15 2024", "vendor_name": "ACME CORP"},
    {"invoice_id": "INV-002", "amount": "500.00", "due_date": "2024-03-20", "vendor_name": "Beta Industries"},
    {"invoice_id": "INV-003", "amount": "2000.00", "due_date": "04/01/2024", "vendor_name": "Gamma LLC"},
    # Amount mismatch (different value)
    {"invoice_id": "INV-004", "amount": "$1,000.00", "due_date": "2024-04-10", "vendor_name": "Delta Co"},
    # Due date mismatch
    {"invoice_id": "INV-005", "amount": "750.00", "due_date": "2024-05-15", "vendor_name": "Epsilon Ltd"},
    # Vendor name mismatch
    {"invoice_id": "INV-006", "amount": "300.00", "due_date": "2024-06-15", "vendor_name": "Zeta Corporation"},
    # Multiple mismatches
    {"invoice_id": "INV-007", "amount": "$2,000.00", "due_date": "2024-07-15", "vendor_name": "Eta Ent."},
    # Negative amount match
    {"invoice_id": "INV-008", "amount": "-200.00", "due_date": "2024-08-15", "vendor_name": "Theta Inc"},
    # Case difference in ID - should match after normalization
    {"invoice_id": "INV-009", "amount": "450.00", "due_date": "2024-09-15", "vendor_name": "Iota Group"},
    # Unicode vendor name - NFKC normalized should match
    {"invoice_id": "INV-010", "amount": "1000.00", "due_date": "2024-10-01", "vendor_name": "\u00c9lan Vital"},
    # Only in right (no match)
    {"invoice_id": "INV-099", "amount": "100.00", "due_date": "2024-11-15", "vendor_name": "Omega Corp"},
    # Amount with comma match
    {"invoice_id": "INV-012", "amount": "12345.67", "due_date": "2024-12-01", "vendor_name": "Lambda Corp"},
    # Date format variation match
    {"invoice_id": "INV-013", "amount": "800.00", "due_date": "01/15/2025", "vendor_name": "Mu Partners"},
    # Whitespace in vendor match
    {"invoice_id": "INV-014", "amount": "250.00", "due_date": "2025-02-28", "vendor_name": "Nu & Xi Corp"},
    # All three fields mismatch
    {"invoice_id": "INV-015", "amount": "$2,500.00", "due_date": "2025-03-15", "vendor_name": "Omicron Inc"},
]

def write_csv(filename, records):
    if not records:
        return
    fieldnames = ["invoice_id", "amount", "due_date", "vendor_name"]
    with open(data_dir / filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

write_csv("left_invoices.csv", left_records)
write_csv("right_invoices.csv", right_records)

print("Created: environment/data/left_invoices.csv")
print("Created: environment/data/right_invoices.csv")
