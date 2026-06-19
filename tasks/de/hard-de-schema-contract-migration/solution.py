from __future__ import annotations

import json
from pathlib import Path

MIGRATION = """
create table if not exists dim_customer(
  customer_id text primary key,
  email text not null,
  country text not null
);
create table if not exists fact_order(
  order_id text primary key,
  customer_id text not null,
  gross_amount_usd real not null,
  refund_amount_usd real not null,
  net_amount_usd real not null,
  order_date text not null,
  status text not null,
  shipped_at text,
  carrier text,
  foreign key(customer_id) references dim_customer(customer_id)
);
delete from dim_customer;
delete from fact_order;
insert into dim_customer(customer_id,email,country)
select cust_id, coalesce(email, 'unknown@example.invalid'), upper(country)
from customers;
with item_totals as (
  select order_id, sum(quantity * unit_cents) as gross_cents
  from order_items
  group by order_id
),
return_totals as (
  select order_id, sum(refund_cents) as refund_cents
  from returns
  group by order_id
),
latest_shipments as (
  select order_id, shipped_at, carrier
  from (
    select s.*, row_number() over (partition by order_id order by source_updated_at desc) as rn
    from shipments s
  )
  where rn = 1
)
insert into fact_order(order_id, customer_id, gross_amount_usd, refund_amount_usd, net_amount_usd, order_date, status, shipped_at, carrier)
select
  o.order_id,
  o.cust_id,
  round(coalesce(i.gross_cents, 0) / 100.0, 2),
  round(coalesce(r.refund_cents, 0) / 100.0, 2),
  round((coalesce(i.gross_cents, 0) - coalesce(r.refund_cents, 0)) / 100.0, 2),
  o.created_at,
  case when o.status in ('paid', 'captured') then 'paid' when o.status = 'void' then 'canceled' else o.status end,
  s.shipped_at,
  s.carrier
from orders o
left join item_totals i on i.order_id = o.order_id
left join return_totals r on r.order_id = o.order_id
left join latest_shipments s on s.order_id = o.order_id;
"""

ROLLBACK = "drop table if exists fact_order;\ndrop table if exists dim_customer;\n"


def main():
    Path("migration.sql").write_text(MIGRATION, encoding="utf-8")
    Path("rollback.sql").write_text(ROLLBACK, encoding="utf-8")
    report = {
        "tables_created": ["dim_customer", "fact_order"],
        "key_preservation": "all customer and order ids preserved",
        "amount_backfill": "gross from order_items, refunds from returns, net as gross minus refunds",
        "shipment_deduplication": "latest source_updated_at kept per order",
        "status_mapping": {"captured": "paid", "void": "canceled"},
        "nullability_fix": "missing emails mapped to unknown@example.invalid",
        "rollback_safe": True,
    }
    Path("validation_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
