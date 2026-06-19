from __future__ import annotations

import json
import shutil
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "environment" / "data"


def main():
    if DATA.exists():
        shutil.rmtree(DATA)
    DATA.mkdir(parents=True)

    con = sqlite3.connect(DATA / "legacy.db")
    con.executescript(
        """
        create table customers(cust_id text primary key, email text, country text);
        create table orders(order_id text primary key, cust_id text, created_at text, status text);
        create table order_items(order_id text, sku text, quantity int, unit_cents int);
        create table returns(order_id text, refund_cents int, returned_at text);
        create table shipments(order_id text, shipped_at text, carrier text, source_updated_at text);
        """
    )
    con.executemany(
        "insert into customers values(?,?,?)",
        [("C1", "a@example.com", "us"), ("C2", None, "DE"), ("C3", "c@example.com", "fr")],
    )
    con.executemany(
        "insert into orders values(?,?,?,?)",
        [
            ("O1", "C1", "2026-01-02", "paid"),
            ("O2", "C2", "2026-01-03", "captured"),
            ("O3", "C3", "2026-01-04", "void"),
            ("O4", "C1", "2026-01-05", "paid"),
        ],
    )
    con.executemany(
        "insert into order_items values(?,?,?,?)",
        [
            ("O1", "SKU-A", 2, 600),
            ("O2", "SKU-B", 1, 5000),
            ("O3", "SKU-C", 1, 0),
            ("O4", "SKU-D", 1, 2000),
            ("O4", "SKU-E", 3, 500),
        ],
    )
    con.executemany("insert into returns values(?,?,?)", [("O4", 500, "2026-01-07")])
    con.executemany(
        "insert into shipments values(?,?,?,?)",
        [
            ("O1", "2026-01-05", "UPS", "2026-01-05T04:00:00Z"),
            ("O2", "2026-01-06", "DHL", "2026-01-06T02:00:00Z"),
            ("O2", "2026-01-07", "DHL-EXPRESS", "2026-01-07T03:00:00Z"),
        ],
    )
    con.commit()
    con.close()

    (DATA / "schema_v2.md").write_text(
        "\n".join(
            [
                "# Schema v2 Contract",
                "",
                "Create `dim_customer(customer_id,email,country)` with non-null email and uppercase country.",
                "Use `unknown@example.invalid` for missing emails.",
                "Create `fact_order(order_id, customer_id, gross_amount_usd, refund_amount_usd, net_amount_usd, order_date, status, shipped_at, carrier)`.",
                "Compute gross from `order_items`, refunds from `returns`, and net as gross minus refunds.",
                "Map legacy status `captured` to `paid`; keep `void` as `canceled`.",
                "If multiple shipment rows exist, keep the row with the latest `source_updated_at`.",
                "Preserve all legacy orders and keep rollback safe.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (DATA / "downstream_queries.sql").write_text(
        "\n".join(
            [
                'select country, round(sum(net_amount_usd),2) as revenue from fact_order join dim_customer using(customer_id) where status="paid" group by country order by country;',
                "select count(*) as shipped_count from fact_order where shipped_at is not null;",
                'select carrier from fact_order where order_id="O2";',
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    truth = {
        "dim_customer_count": 3,
        "fact_order_count": 4,
        "paid_revenue": {"DE": 50.0, "US": 42.0},
        "shipped_count": 2,
        "fallback_email": "unknown@example.invalid",
        "normalized_countries": {"C1": "US", "C2": "DE", "C3": "FR"},
        "net_amounts": {"O1": 12.0, "O2": 50.0, "O3": 0.0, "O4": 30.0},
        "statuses": {"O2": "paid", "O3": "canceled"},
        "latest_carriers": {"O1": "UPS", "O2": "DHL-EXPRESS"},
    }
    (ROOT / "tests").mkdir(exist_ok=True)
    (ROOT / "tests" / ".ground_truth.json").write_text(json.dumps(truth, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
