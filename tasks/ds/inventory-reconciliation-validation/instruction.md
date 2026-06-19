# Inventory Reconciliation with Running Balance and Validation Across Locations

## Problem Statement

You are given a transaction log and an inventory snapshot. Your task is to:

1. **Compute running inventory balances** for each location and SKU using cumulative sum ordered by timestamp.
2. **Validate transactions** against a schema (quantity non-zero, location_id in valid set, sku format matches pattern).
3. **Detect balance violations**: flag any transaction where the running balance goes negative, and flag any location+sku pair where the computed closing balance does not match the snapshot.
4. **Output two files**:
   - `clean_transactions.csv`: all transactions with their computed running balances, excluding rows with violations.
   - `violations.json`: a structured ledger of all violations, keyed by original row index, with violation type, details, and balance information.

## Input Files

### `environment/data/transactions.csv`
Columns: `location_id`, `sku`, `quantity`, `timestamp`
- `location_id`: string identifier for a warehouse/store location.
- `sku`: product stock-keeping unit (string, format `[A-Z]{2}[0-9]{4}`).
- `quantity`: integer (positive for inbound, negative for outbound); must be non-zero.
- `timestamp`: ISO 8601 datetime string; transactions are ordered by this within each location+sku pair.

### `environment/data/inventory_snapshot.csv`
Columns: `location_id`, `sku`, `closing_balance`
- Represents the expected final inventory balance for each location+sku pair.
- Used to validate that the running balance computed from transactions matches this snapshot.

## Output Files

### `clean_transactions.csv`
Columns: `location_id`, `sku`, `quantity`, `timestamp`, `running_balance`
- Contains only rows from the input that passed all validation checks.
- `running_balance` is the cumulative sum of `quantity` for that location+sku, ordered by timestamp, up to and including that row.
- Rows are in the same order as the input.

### `violations.json`
A JSON array of violation objects. Each object has:
- `row_index` (integer): 0-based index of the offending row in the original `environment/data/transactions.csv`.
- `violation_type` (string): one of `"schema_violation"`, `"negative_balance"`, or `"closing_balance_mismatch"`.
- `details` (string): human-readable description of the violation.
- `location_id` (string, optional): the location for this transaction.
- `sku` (string, optional): the SKU for this transaction.
- `running_balance` (number, optional): the computed running balance at this row (for balance violations).
- `expected_closing_balance` (number, optional): the snapshot value (for closing balance mismatches).
- `computed_closing_balance` (number, optional): the final running balance computed from transactions (for closing balance mismatches).

## Validation Rules

### Schema Validation (per row)
- `quantity` must not be zero.
- `location_id` must be in the set of valid locations (inferred from the snapshot file).
- `sku` must match the pattern `[A-Z]{2}[0-9]{4}` (two uppercase letters followed by four digits).

### Balance Validation
- **Negative balance**: if the running balance for any transaction goes below zero, flag that row with violation type `"negative_balance"`.
- **Closing balance mismatch**: after computing the final running balance for each location+sku pair, compare it to the snapshot. If they do not match, flag the last transaction for that location+sku pair with violation type `"closing_balance_mismatch"`.

## Constraints

- Transactions may be out of order in the input; sort by location_id and timestamp before computing running balances.
- A single row may have multiple violations; emit one violation object per violation (not per row).
- Preserve original row indices from the input CSV so violations can be traced back.
- Output files must be valid CSV and JSON respectively, with proper escaping.
- All numeric values in JSON must be native Python numbers (int or float), not strings.

## Example

**Input: transactions.csv**
```
location_id,sku,quantity,timestamp
LOC1,AB0001,10,2024-01-01T08:00:00
LOC1,AB0001,-5,2024-01-01T09:00:00
LOC1,AB0001,-10,2024-01-01T10:00:00
LOC2,CD1234,20,2024-01-01T08:00:00
```

**Input: inventory_snapshot.csv**
```
location_id,sku,closing_balance
LOC1,AB0001,-5
LOC2,CD1234,20
```

**Expected output: clean_transactions.csv**
```
location_id,sku,quantity,timestamp,running_balance
LOC1,AB0001,10,2024-01-01T08:00:00,10
LOC1,AB0001,-5,2024-01-01T09:00:00,5
LOC2,CD1234,20,2024-01-01T08:00:00,20
```

**Expected output: violations.json**
```json
[
  {
    "row_index": 2,
    "violation_type": "negative_balance",
    "details": "Running balance would go negative: 5 + (-10) = -5",
    "location_id": "LOC1",
    "sku": "AB0001",
    "running_balance": -5
  }
]
```

Note: The closing balance for LOC1/AB0001 matches the snapshot (-5), so no closing_balance_mismatch is flagged for that pair.
