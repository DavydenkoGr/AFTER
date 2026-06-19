# Schema Contract Migration

Migrate a legacy SQLite warehouse to a new contract. The source dump, target
schema brief, and downstream query examples disagree on names, derived amounts,
status semantics, shipment duplicates, and nullability.

## Inputs
- `environment/data/legacy.db`
- `environment/data/schema_v2.md`
- `environment/data/downstream_queries.sql`

## Task
Inspect the legacy schema and rows, reconcile the target contract with
downstream query expectations, write reversible migration SQL and backfill
logic, and produce a validation summary. The migration must derive amounts from
item and return rows, normalize customer dimensions, pick the latest shipment
row, and preserve all legacy orders.

## Outputs
- `migration.sql` — DDL + INSERTs that build `dim_customer` and `fact_order`
  from the legacy tables per `schema_v2.md`.
- `rollback.sql` — drops only the v2 tables (`dim_customer`, `fact_order`)
  and leaves every legacy table (`customers`, `orders`, `shipments`, …)
  untouched, so the migration is reversible.
- `validation_report.json` — a JSON object with at least the following keys:
  - `rollback_safe` (bool, must be `true`) — asserts that running
    `rollback.sql` after `migration.sql` restores the original schema set.
  - `nullability_fix` (string) — narrative describing how missing customer
    emails are filled; must mention the literal fallback value documented
    in `schema_v2.md` (`unknown@example.invalid`).
  - `amount_backfill` (string) — narrative describing how `gross_amount_usd`,
    `refund_amount_usd`, and `net_amount_usd` are derived; must mention
    `order_items` as the gross source.
  - `shipment_deduplication` (string) — narrative describing how duplicate
    shipment rows are collapsed; must mention that the `latest`
    `source_updated_at` row wins.
  - `status_mapping` (object) — legacy → v2 status remap (e.g. `captured`
    → `paid`, `void` → `canceled`).
  Additional keys (e.g. `tables_created`, `key_preservation`) are allowed.
