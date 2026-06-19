import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from scipy import stats

# ── 1. Synthesize data ────────────────────────────────────────────────────────
rng = np.random.default_rng(42)
N = 500

def make_snapshots(rng, N):
    # account_balance: identical normal distributions
    ab_legacy   = rng.normal(loc=5000, scale=800, size=N)
    ab_migrated = rng.normal(loc=5000, scale=800, size=N)

    # credit_score: small mean shift in migrated
    cs_legacy   = rng.normal(loc=700, scale=50, size=N)
    cs_migrated = rng.normal(loc=715, scale=50, size=N)   # +15 shift

    # annual_income: heavy right skew (log-normal) in both
    ai_legacy   = rng.lognormal(mean=10.5, sigma=0.8, size=N)
    ai_migrated = rng.lognormal(mean=10.5, sigma=0.8, size=N)

    # days_since_last_txn: different variances
    dt_legacy   = rng.normal(loc=30, scale=5,  size=N)
    dt_migrated = rng.normal(loc=30, scale=20, size=N)   # much wider spread

    # loyalty_points: large mean shift
    lp_legacy   = rng.normal(loc=200, scale=40, size=N)
    lp_migrated = rng.normal(loc=350, scale=40, size=N)  # +150 shift

    legacy = pd.DataFrame({
        'account_balance':   ab_legacy,
        'credit_score':      cs_legacy,
        'annual_income':     ai_legacy,
        'days_since_last_txn': dt_legacy,
        'loyalty_points':    lp_legacy,
    })
    migrated = pd.DataFrame({
        'account_balance':   ab_migrated,
        'credit_score':      cs_migrated,
        'annual_income':     ai_migrated,
        'days_since_last_txn': dt_migrated,
        'loyalty_points':    lp_migrated,
    })
    return legacy, migrated

legacy_df, migrated_df = make_snapshots(rng, N)

# ── 2. Per-column statistical testing ─────────────────────────────────────────
COLUMNS = ['account_balance', 'credit_score', 'annual_income',
            'days_since_last_txn', 'loyalty_points']

results = []

for col in COLUMNS:
    a = legacy_df[col].values
    b = migrated_df[col].values

    # Normality check (Shapiro-Wilk, appropriate for n=500)
    _, p_norm_a = stats.shapiro(a)
    _, p_norm_b = stats.shapiro(b)
    both_normal = (p_norm_a > 0.05) and (p_norm_b > 0.05)

    if both_normal:
        # Parametric path
        # Equal-variance check: Levene (robust variant)
        _, p_levene = stats.levene(a, b)
        equal_var = p_levene > 0.05

        if equal_var:
            test_name = 'ttest_pooled'
            res = stats.ttest_ind(a, b, equal_var=True)
        else:
            test_name = 'ttest_welch'
            res = stats.ttest_ind(a, b, equal_var=False)

        test_stat = float(res.statistic)
        p_value   = float(res.pvalue)

        # Cohen's d (pooled SD)
        pooled_sd = np.sqrt(
            ((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1))
            / (len(a) + len(b) - 2)
        )
        effect_size      = float((a.mean() - b.mean()) / pooled_sd)
        effect_size_name = 'cohens_d'

    else:
        # Non-parametric path: Mann-Whitney U
        test_name = 'mannwhitneyu'
        res = stats.mannwhitneyu(a, b, alternative='two-sided')
        test_stat = float(res.statistic)
        p_value   = float(res.pvalue)

        # Cliff's delta: 2*U / (n1*n2) - 1
        effect_size      = float(2 * res.statistic / (len(a) * len(b)) - 1)
        effect_size_name = 'cliffs_delta'

    results.append({
        'column_name':      col,
        'test_used':        test_name,
        'test_statistic':   test_stat,
        'p_value':          p_value,
        'effect_size':      effect_size,
        'effect_size_name': effect_size_name,
        'significant':      bool(p_value < 0.05),
    })

# ── 3. Write Parquet report ───────────────────────────────────────────────────
report_df = pd.DataFrame(results)

schema = pa.schema([
    pa.field('column_name',      pa.string()),
    pa.field('test_used',        pa.string()),
    pa.field('test_statistic',   pa.float64()),
    pa.field('p_value',          pa.float64()),
    pa.field('effect_size',      pa.float64()),
    pa.field('effect_size_name', pa.string()),
    pa.field('significant',      pa.bool_()),
])

table = pa.Table.from_pandas(report_df, schema=schema, preserve_index=False)
pq.write_table(table, 'reconciliation_report.parquet')

print("Wrote reconciliation_report.parquet")
print(report_df.to_string(index=False))
