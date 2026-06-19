# Pandera Check Reference

## Built-in Checks

### Numeric checks

| Check | Description | Example |
|-------|-------------|---------|
| `pa.Check.gt(n)` | Greater than n | `pa.Check.gt(0)` |
| `pa.Check.ge(n)` | Greater than or equal to n | `pa.Check.ge(0.01)` |
| `pa.Check.lt(n)` | Less than n | `pa.Check.lt(100000)` |
| `pa.Check.le(n)` | Less than or equal to n | `pa.Check.le(100000)` |
| `pa.Check.in_range(min, max)` | Value in [min, max] | `pa.Check.in_range(0.01, 100000)` |
| `pa.Check.eq(val)` | Exactly equal to val | `pa.Check.eq(42)` |
| `pa.Check.ne(val)` | Not equal to val | `pa.Check.ne(0)` |

### String checks

| Check | Description | Example |
|-------|-------------|---------|
| `pa.Check.isin(values)` | Value is in allowed set | `pa.Check.isin(["RUB", "USD", "EUR"])` |
| `pa.Check.notin(values)` | Value is not in disallowed set | `pa.Check.notin(["INVALID"])` |
| `pa.Check.str_matches(pattern)` | Regex match | `pa.Check.str_matches(r"^\d{4}-\d{2}-\d{2}$")` |
| `pa.Check.str_length(min, max)` | String length in range | `pa.Check.str_length(1, 255)` |
| `pa.Check.str_contains(substr)` | Contains substring | `pa.Check.str_contains("@")` |

### Column-level options

```python
pa.Column(
    dtype=int,           # expected dtype (int, float, str, bool, etc.)
    checks=[...],        # list of Check objects
    nullable=False,      # if True, NaN/None values are allowed
    unique=True,         # all values must be unique
    required=True,       # column must exist in DataFrame
    coerce=False,        # if True, attempt to coerce dtype before checking
)
```

## Validation modes

### Eager mode (default)

```python
schema.validate(df)  # raises SchemaError on FIRST failure
```

### Lazy mode

```python
try:
    schema.validate(df, lazy=True)  # collects ALL failures
except pa.errors.SchemaErrors as e:
    print(e.failure_cases)  # DataFrame of all failures
```

**Caveat:** Lazy mode on the full DataFrame does not reliably report per-row indices.
For accurate row-level tracking, validate one row at a time.

### Row-by-row pattern

```python
for idx in range(len(df)):
    row = df.iloc[[idx]].reset_index(drop=True)
    try:
        schema.validate(row, lazy=True)
    except pa.errors.SchemaErrors as e:
        for _, fc in e.failure_cases.iterrows():
            col = fc.get("column", fc.get("schema_context", ""))
            check = str(fc.get("check", ""))
            val = fc.get("failure_case", None)
            # ... record violation
```

## Uniqueness check workaround

Pandera's `unique=True` does not fire in single-row validation (each row is trivially unique).
Check duplicates separately:

```python
dup_mask = df["transaction_id"].duplicated(keep="first")
for idx in df[dup_mask].index:
    violations.append({
        "row_index": int(idx),
        "column": "transaction_id",
        "check": "field_uniqueness",
        "value": int(df.at[idx, "transaction_id"]),
    })
```
