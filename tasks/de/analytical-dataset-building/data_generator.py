"""DE-E1: Generate 4 raw CSV files for DuckDB assembly task."""
import numpy as np
import pandas as pd
import json
from pathlib import Path

np.random.seed(42)
OUT = Path("environment/data")
OUT.mkdir(parents=True, exist_ok=True)

# --- users.csv ---
n_users = 200
cities = ["Moscow", "Saint Petersburg", "Kazan", "Novosibirsk", "Yekaterinburg"]
first_names = ["Alexey", "Maria", "Ivan", "Elena", "Dmitry", "Anna", "Sergey",
               "Olga", "Andrey", "Natalia", "Pavel", "Tatiana", "Mikhail", "Julia",
               "Alexander", "Ekaterina", "Nikolay", "Svetlana", "Vladimir", "Irina"]
last_names = ["Ivanov", "Petrov", "Sidorov", "Kozlov", "Novikov", "Morozov",
              "Volkov", "Sokolov", "Lebedev", "Kuznetsov"]

users = pd.DataFrame({
    "user_id": range(1, n_users + 1),
    "name": [f"{np.random.choice(first_names)} {np.random.choice(last_names)}"
             for _ in range(n_users)],
    "city": np.random.choice(cities, size=n_users, p=[0.35, 0.25, 0.15, 0.15, 0.1]),
    "registered_at": pd.date_range("2022-01-01", periods=n_users, freq="D")
                      .strftime("%Y-%m-%d"),
})
users.to_csv(OUT / "users.csv", index=False)

# --- products.csv ---
n_products = 50
categories = ["Electronics", "Clothing", "Books", "Groceries", "Sports"]
products = pd.DataFrame({
    "product_id": range(1, n_products + 1),
    "product_name": [f"Product_{i}" for i in range(1, n_products + 1)],
    "category": np.random.choice(categories, size=n_products),
    "price": np.round(np.random.uniform(100, 10000, size=n_products), 2),
})
products.to_csv(OUT / "products.csv", index=False)

# --- orders.csv ---
n_orders = 800
statuses = ["completed", "pending", "cancelled"]
status_probs = [0.60, 0.25, 0.15]

orders = pd.DataFrame({
    "order_id": range(1, n_orders + 1),
    "user_id": np.random.randint(1, n_users + 1, size=n_orders),
    "product_id": np.random.randint(1, n_products + 1, size=n_orders),
    "amount": np.round(np.random.uniform(1, 50, size=n_orders), 2),
    "discount": np.random.randint(0, 31, size=n_orders),
    "status": np.random.choice(statuses, size=n_orders, p=status_probs),
    "created_at": pd.to_datetime(
        np.random.randint(
            int(pd.Timestamp("2023-01-01").timestamp()),
            int(pd.Timestamp("2024-01-01").timestamp()),
            size=n_orders
        ),
        unit="s"
    ).strftime("%Y-%m-%d %H:%M:%S"),
})
orders.to_csv(OUT / "orders.csv", index=False)

# --- reviews.csv ---
completed_order_ids = orders[orders["status"] == "completed"]["order_id"].values
reviewed_ids = np.random.choice(completed_order_ids,
                                size=min(300, len(completed_order_ids)),
                                replace=False)
reviews = pd.DataFrame({
    "review_id": range(1, len(reviewed_ids) + 1),
    "order_id": reviewed_ids,
    "rating": np.random.randint(1, 6, size=len(reviewed_ids)),
    "text": [f"Review for order {oid}" for oid in reviewed_ids],
})
reviews.to_csv(OUT / "reviews.csv", index=False)

# --- Compute ground truth ---
completed = orders[orders["status"] == "completed"].copy()
merged = completed.merge(users, on="user_id", how="left") \
                  .merge(products, on="product_id", how="inner") \
                  .merge(reviews, on="order_id", how="left")

merged["total_with_discount"] = merged["amount"] * (1 - merged["discount"] / 100)

n_rows = len(merged)
n_users_gt = int(merged["user_id"].nunique())
total_revenue = round(float(merged["total_with_discount"].sum()), 2)
avg_rating = round(float(merged["rating"].dropna().mean()), 2)

gt = {
    "n_rows": n_rows,
    "n_users": n_users_gt,
    "total_revenue": total_revenue,
    "avg_rating": avg_rating,
}
json.dump(gt, open("tests/.ground_truth_summary.json", "w"), indent=2)

print(f"DE-E1: generated users={n_users}, orders={n_orders}, "
      f"products={n_products}, reviews={len(reviews)}")
print(f"DE-E1: ground truth: {gt}")