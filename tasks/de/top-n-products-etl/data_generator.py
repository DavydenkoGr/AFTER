#!/usr/bin/env python3
"""Generate sales.csv for the Top-N Products Per Category ETL task."""
import csv
import random
from pathlib import Path

random.seed(42)

# Ensure environment/data/ exists
data_dir = Path("environment/data")
data_dir.mkdir(parents=True, exist_ok=True)

categories = {
    "Electronics": [
        ("P001", "Laptop"),
        ("P002", "Smartphone"),
        ("P003", "Tablet"),
        ("P004", "Headphones"),
        ("P005", "Smartwatch"),
    ],
    "Clothing": [
        ("P011", "T-Shirt"),
        ("P012", "Jeans"),
        ("P013", "Jacket"),
        ("P014", "Sneakers"),
    ],
    "Books": [
        ("P021", "Python Programming"),
        ("P022", "Data Science Handbook"),
        ("P023", "Clean Code"),
        ("P024", "Design Patterns"),
        ("P025", "The Pragmatic Programmer"),
    ],
    "HomeGoods": [
        ("P031", "Coffee Maker"),
        ("P032", "Blender"),
        ("P033", "Toaster"),
    ],
    "Sports": [
        ("P041", "Running Shoes"),
        ("P042", "Yoga Mat"),
        ("P043", "Dumbbells"),
        ("P044", "Resistance Bands"),
        ("P045", "Water Bottle"),
        ("P046", "Jump Rope"),
    ],
}

rows = []
sale_id = 1

for category, products in categories.items():
    for product_id, product_name in products:
        # Each product gets 3-8 sale rows
        n_sales = random.randint(3, 8)
        for _ in range(n_sales):
            quantity = random.randint(1, 50)
            unit_price = round(random.uniform(5.0, 500.0), 2)
            rows.append({
                "sale_id": sale_id,
                "category": category,
                "product_id": product_id,
                "product_name": product_name,
                "quantity": quantity,
                "unit_price": unit_price,
            })
            sale_id += 1

# Shuffle rows so they're not grouped by product
random.shuffle(rows)

with open(data_dir / "sales.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["sale_id", "category", "product_id", "product_name", "quantity", "unit_price"])
    writer.writeheader()
    writer.writerows(rows)

print(f"Created sales.csv with {len(rows)} rows")
