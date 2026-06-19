import json
import sys
import pandas as pd
import pandera as pa


def to_native(value):
    """Convert numpy scalars to native Python types for JSON serialisation."""
    if pd.isna(value) if not isinstance(value, (list, dict)) else False:
        return None
    if hasattr(value, "item"):
        return value.item()
    return value


def validate_registrations(records: list[dict]) -> dict:
    if not records:
        return {"accepted": [], "rejected": []}

    df = pd.DataFrame(records)

    # Ensure expected columns exist (fill missing with None/NaN)
    for col in ["user_id", "age", "role", "email"]:
        if col not in df.columns:
            df[col] = None

    # Cast numeric columns where possible; coerce errors to NaN
    df["user_id"] = pd.to_numeric(df["user_id"], errors="coerce")
    df["age"] = pd.to_numeric(df["age"], errors="coerce")

    schema = pa.DataFrameSchema(
        {
            "user_id": pa.Column(
                int,
                checks=pa.Check.gt(0),
                nullable=False,
            ),
            "age": pa.Column(
                int,
                checks=pa.Check.in_range(18, 119),
                nullable=False,
            ),
            "role": pa.Column(
                str,
                checks=pa.Check.isin(["admin", "user", "moderator"]),
                nullable=False,
            ),
            "email": pa.Column(
                str,
                nullable=False,
            ),
        },
        coerce=True,
    )

    # Per-row validation to get exact row indices
    violations_by_row: dict[int, list[dict]] = {}

    for idx in range(len(df)):
        row = df.iloc[[idx]].reset_index(drop=True)
        try:
            schema.validate(row, lazy=True)
        except pa.errors.SchemaErrors as exc:
            for _, fc in exc.failure_cases.iterrows():
                col_name = str(fc.get("column", ""))
                check_name = str(fc.get("check", ""))
                raw_value = fc.get("failure_case")
                # to_native handles numpy scalars and NaN
                try:
                    native_value = to_native(raw_value)
                except (TypeError, ValueError):
                    native_value = None

                violation = {
                    "row_index": idx,
                    "column": col_name,
                    "check": check_name,
                    "value": native_value,
                }
                violations_by_row.setdefault(idx, []).append(violation)
        except Exception:
            # Catch-all: mark row as bad with a generic violation
            violations_by_row.setdefault(idx, []).append({
                "row_index": idx,
                "column": "unknown",
                "check": "schema_error",
                "value": None,
            })

    # Uniqueness pass for user_id (separate from per-row schema)
    # Only check rows where user_id is not NaN
    valid_uid_mask = df["user_id"].notna()
    uid_series = df.loc[valid_uid_mask, "user_id"]
    duplicated_mask = uid_series.duplicated(keep="first")
    for idx in uid_series[duplicated_mask].index:
        row_index = int(idx)
        uid_value = to_native(df.at[idx, "user_id"])
        violation = {
            "row_index": row_index,
            "column": "user_id",
            "check": "field_uniqueness",
            "value": uid_value,
        }
        violations_by_row.setdefault(row_index, []).append(violation)

    # Build accepted / rejected lists
    accepted = []
    rejected = []

    for idx, record in enumerate(records):
        if idx in violations_by_row:
            entry = dict(record)
            entry["violations"] = violations_by_row[idx]
            rejected.append(entry)
        else:
            accepted.append(dict(record))

    return {"accepted": accepted, "rejected": rejected}


if __name__ == "__main__":
    with open("../environment/data/registrations.json", "r") as f:
        data = json.load(f)

    result = validate_registrations(data)

    with open("validation_result.json", "w") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"Accepted: {len(result['accepted'])}")
    print(f"Rejected: {len(result['rejected'])}")
