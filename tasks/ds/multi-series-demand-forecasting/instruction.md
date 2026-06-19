# Multi-Series Demand Forecasting with tsururu

You are given a daily sales dataset `environment/data/sales.csv`:
columns `store_id`, `date`, `quantity`, `price`, `weekday`, `is_holiday`, `promo`.
Data: 10 stores × 365 days.

**Note:** seasonality in this data may differ from intuitive expectations.
Rely on the data, not on assumptions. For some stores, the promo effect
may be negative.

Using tsururu:

1. Prepare data in tsururu format (series id, timestamp, target, exogenous features).
2. Split: last 28 days = test, the rest = train.
3. Build a pipeline: LGBMRegressor, `recursive` strategy, horizon 28 days,
   lag features: 7, 14, 21, 28 days.
4. Train on train, predict on test.
5. Calculate SMAPE per store and mean SMAPE.
6. Determine feature importance (averaged across stores).

Save:
- `forecast.csv`: store_id, date, actual, predicted
- `metrics.json`: `{"mean_smape": float, "per_store": {"store_0": float, ...}}`
- `feature_importance.json`: `{"feature_name": importance, ...}` (top-10)
