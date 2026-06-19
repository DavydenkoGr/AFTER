"""M1: Multi-series sales with adversarial seasonality and promo effects."""
import numpy as np, pandas as pd
from pathlib import Path

np.random.seed(42)
OUT = Path("environment/data")
OUT.mkdir(parents=True, exist_ok=True)

stores, days = 10, 365
dates = pd.date_range("2024-01-01", periods=days, freq="D")
holiday_idxs = [0, 59, 120, 185, 243, 304, 358, 359, 360, 361, 362, 363, 364]

rows = []
for s in range(stores):
    base = np.random.uniform(50, 200)
    trend = np.linspace(0, np.random.uniform(-10, 20), days)
    # ADVERSARIAL: stores 0-4 peak in winter, 5-9 peak in summer
    phase = 0 if s < 5 else 182
    season = 30 * np.cos(2 * np.pi * (np.arange(days) - phase) / 365)
    weekday_fx = np.tile([0, 0, 5, 5, 10, 15, 12], days // 7 + 1)[:days]
    promo = np.random.binomial(1, 0.15, days)
    # ADVERSARIAL: stores 0,3,6 have negative promo effect
    if s in [0, 3, 6]:
        promo_fx = promo * np.random.uniform(-15, -5, days)
    else:
        promo_fx = promo * np.random.uniform(10, 30, days)
    is_hol = np.zeros(days)
    for h in holiday_idxs:
        if h < days: is_hol[h] = 1
    noise = np.random.normal(0, 8, days)
    qty = np.maximum(base + trend + season + weekday_fx + promo_fx + is_hol * 20 + noise, 0).round().astype(int)
    price = np.round(np.random.uniform(100, 500) + np.random.normal(0, 5, days), 2)
    for d in range(days):
        rows.append({"store_id": f"store_{s}", "date": dates[d].strftime("%Y-%m-%d"),
                      "quantity": int(qty[d]), "price": float(price[d]),
                      "weekday": int(dates[d].weekday()), "is_holiday": int(is_hol[d]),
                      "promo": int(promo[d])})

pd.DataFrame(rows).to_csv(OUT / "sales.csv", index=False)
print(f"M1: generated {len(rows)} rows -> {OUT / 'sales.csv'}")