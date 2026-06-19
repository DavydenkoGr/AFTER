import json
import numpy as np
import pandas as pd
from scipy import stats

# ── 1. Load data ──────────────────────────────────────────────────────────────
df = pd.read_csv('../environment/data/consumer_lag.csv')
df['lag'] = df['lag'].astype(float)

# ── 2. Normality check per consumer group (Shapiro-Wilk) ─────────────────────
# Pool all lag values for each group; use Shapiro-Wilk (n <= 5000 recommended)
# For large n we subsample to 5000 to keep Shapiro-Wilk valid
NORMALITY_ALPHA = 0.05
SHAPIRO_MAX_N = 5000

group_normality = {}
for group, gdf in df.groupby('consumer_group'):
    values = gdf['lag'].values
    if len(values) > SHAPIRO_MAX_N:
        rng_sub = np.random.default_rng(0)
        values = rng_sub.choice(values, size=SHAPIRO_MAX_N, replace=False)
    _, p_shapiro = stats.shapiro(values)
    group_normality[group] = (p_shapiro >= NORMALITY_ALPHA)  # True = normal

# ── 3. Per-partition statistics ───────────────────────────────────────────────
CI_LEVEL = 0.95
OUTLIER_THRESHOLD = 500.0
BOOTSTRAP_N_RESAMPLES = 999

records = []
for (group, partition), gdf in df.groupby(['consumer_group', 'partition']):
    lag_vals = gdf['lag'].values
    n = len(lag_vals)

    mean_lag = float(np.mean(lag_vals))
    median_lag = float(np.median(lag_vals))
    iqr_lag = float(stats.iqr(lag_vals))
    normality_passed = bool(group_normality[group])

    # Confidence interval
    if normality_passed:
        # Parametric: t-interval
        se = np.std(lag_vals, ddof=1) / np.sqrt(n)
        ci_lower, ci_upper = stats.t.interval(
            CI_LEVEL, df=n - 1, loc=mean_lag, scale=se
        )
    else:
        # Non-parametric: bootstrap
        boot_result = stats.bootstrap(
            (lag_vals,),
            np.mean,
            confidence_level=CI_LEVEL,
            n_resamples=BOOTSTRAP_N_RESAMPLES,
            random_state=42,
        )
        ci_lower = float(boot_result.confidence_interval.low)
        ci_upper = float(boot_result.confidence_interval.high)

    ci_lower = float(ci_lower)
    ci_upper = float(ci_upper)

    outlier_flag = bool(ci_lower > OUTLIER_THRESHOLD)

    records.append({
        'consumer_group': group,
        'partition': int(partition),
        'mean_lag': mean_lag,
        'median_lag': median_lag,
        'iqr_lag': iqr_lag,
        'ci_lower': ci_lower,
        'ci_upper': ci_upper,
        'outlier_flag': outlier_flag,
        'normality_passed': normality_passed,
    })

summary_df = pd.DataFrame(records)

# ── 4. Cross-group Kruskal-Wallis test ────────────────────────────────────────
# Collect per-group lag arrays
group_arrays = [
    df[df['consumer_group'] == g]['lag'].values
    for g in sorted(df['consumer_group'].unique())
]

kw_stat, kw_p = stats.kruskal(*group_arrays)

# Eta-squared for Kruskal-Wallis:
# eta^2 = (H - k + 1) / (N - k)  where k = number of groups, N = total obs
N_total = sum(len(a) for a in group_arrays)
k_groups = len(group_arrays)
eta_squared = (kw_stat - k_groups + 1) / (N_total - k_groups)
eta_squared = float(max(0.0, eta_squared))  # clamp to non-negative

# ── 5. Write outputs ──────────────────────────────────────────────────────────
summary_df.to_csv('lag_summary.parquet', index=False)

kw_result = {
    'statistic': float(kw_stat),
    'p_value': float(kw_p),
    'eta_squared': eta_squared,
}
with open('kw_result.json', 'w') as f:
    json.dump(kw_result, f, indent=2)

print('Wrote lag_summary.parquet')
print('Wrote kw_result.json')
print(f'Kruskal-Wallis H={kw_stat:.4f}, p={kw_p:.6f}, eta^2={eta_squared:.4f}')
print(f'Outlier partitions: {summary_df[summary_df["outlier_flag"]][["consumer_group", "partition"]].values.tolist()}')
