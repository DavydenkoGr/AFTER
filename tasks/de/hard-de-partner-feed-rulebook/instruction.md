# Partner Feed Rulebook

Reconcile partner feeds and produce a data-quality rulebook. Historical workbook
tabs define expected distributions, unit conversions, and partner overrides;
the current feed includes duplicates, unit drift, malformed categories, and
unknown units.

## Inputs
- `environment/data/current_feed.csv`
- `environment/data/historical_profile.xlsx`
- `environment/data/feed_contract.md`

## Task
Inventory sources, profile historical constraints, clean the canonical feed, and
write validation rules that catch the seeded bad records while preserving lot
identifiers and documented override decisions.

## Rules (contract reminder)

- **Dedup key.** `(partner_id, sku)`. Keep the row with the latest
  `updated_at`. Each `(partner_id, sku)` whose earlier row is discarded
  must be reported once under `rejected.duplicate_replaced` using the
  `"PARTNER:SKU"` identifier format (e.g. `"P1:SKU-1"`).
- **Unit conversion.** Multiply `quantity` by the `kg_factor` from the
  workbook `Units` tab to obtain `quantity_kg`.
- **Category normalization.** Map the raw `category` to its canonical form
  via the workbook `Categories` tab. Unknown raw categories are rejected.
- **Validation order (first hit wins).** After dedup, per row:
  1. unknown raw category → `rejected.unknown_category`
  2. unknown unit → `rejected.unknown_unit`
  3. non-positive converted quantity → `rejected.negative_quantity`
  4. converted quantity outside historical bounds → `rejected.out_of_bounds`
     (the `PartnerOverrides` tab raises the upper bound for the listed
     SKU; whenever an override is used, append `"PARTNER:SKU"` to
     `override_applied`).
- **Identifier format.** Every value inside `rejected.*` and
  `override_applied` is the `"<partner_id>:<sku>"` string.

## Outputs

- `canonical_feed.csv` — UTF-8 CSV with header
  `partner_id,sku,quantity_kg,category,lot_id`. Rows are the accepted,
  post-dedup, post-validation records, sorted by `(partner_id, sku)`
  ascending. `quantity_kg` is the converted-to-kg quantity rounded to
  5 decimal places. `category` is the canonical category.
- `quality_rules.json` — JSON object with keys:
  - `dedupe_key` (list[str]) — exactly `["partner_id", "sku"]`.
  - `unit_conversions` (object) — `{unit: kg_factor}` echoed from the
    workbook `Units` tab.
  - `valid_categories` (list[str]) — canonical category names (the
    distinct values from the workbook `Profiles` tab).
  - `positive_quantity` (bool) — `true`.
  - `bounds` (object) — `{canonical_category: {"min": …, "max": …}}`
    from the `Profiles` tab.
  - `partner_overrides` (list[str]) — `"PARTNER:SKU"` identifiers from
    the `PartnerOverrides` tab.
- `quality_report.json` — JSON object with keys:
  - `accepted_count` (int) — number of rows in `canonical_feed.csv`.
  - `rejected` (object) — buckets keyed by `negative_quantity`,
    `unknown_category`, `unknown_unit`, `duplicate_replaced`. Each value
    is a list of `"PARTNER:SKU"` identifiers. Additional buckets (e.g.
    `out_of_bounds`) are allowed.
  - `override_applied` (list[str]) — `"PARTNER:SKU"` identifiers for any
    override that was actually used during validation.
