import numpy as np
from scipy import stats

# ── 1. Generate data ──────────────────────────────────────────────────────────
rng_ctrl = np.random.default_rng(42)
control = rng_ctrl.lognormal(mean=3.5, sigma=1.2, size=120)

rng_trt = np.random.default_rng(99)
treatment = rng_trt.lognormal(mean=3.8, sigma=1.4, size=110)

# ── 2. Descriptive statistics ─────────────────────────────────────────────────
def descriptives(arr):
    return {
        'n': len(arr),
        'mean': np.mean(arr),
        'median': np.median(arr),
        'std': np.std(arr, ddof=1),
        'iqr': stats.iqr(arr),
    }

ctrl_desc = descriptives(control)
trt_desc  = descriptives(treatment)

# ── 3. Normality check (Shapiro-Wilk) ────────────────────────────────────────
sw_ctrl = stats.shapiro(control)
sw_trt  = stats.shapiro(treatment)

norm_ctrl_pass = sw_ctrl.pvalue >= 0.05
norm_trt_pass  = sw_trt.pvalue  >= 0.05
normality_pass = norm_ctrl_pass and norm_trt_pass

# ── 4. Variance homogeneity (Levene) ─────────────────────────────────────────
lev = stats.levene(control, treatment)
equal_var_pass = lev.pvalue >= 0.05

# ── 5. Test selection ─────────────────────────────────────────────────────────
if normality_pass:
    # Welch t-test
    test_result = stats.ttest_ind(control, treatment, equal_var=False)
    test_name   = "Welch t-test"
    test_stat   = test_result.statistic
    test_p      = test_result.pvalue

    # Cohen's d (pooled SD)
    n1, n2 = len(control), len(treatment)
    pooled_sd = np.sqrt(
        ((n1 - 1) * control.var(ddof=1) + (n2 - 1) * treatment.var(ddof=1))
        / (n1 + n2 - 2)
    )
    effect_name  = "Cohen's d"
    effect_value = (treatment.mean() - control.mean()) / pooled_sd

    # Magnitude thresholds for Cohen's d
    abs_d = abs(effect_value)
    if abs_d < 0.5:
        magnitude = "Small"
    elif abs_d < 0.8:
        magnitude = "Medium"
    else:
        magnitude = "Large"

    # 95% CI for difference in means using t-distribution
    diff_mean = treatment.mean() - control.mean()
    se_diff   = np.sqrt(control.var(ddof=1)/n1 + treatment.var(ddof=1)/n2)
    # Welch-Satterthwaite df
    df_num = (control.var(ddof=1)/n1 + treatment.var(ddof=1)/n2)**2
    df_den = ((control.var(ddof=1)/n1)**2/(n1-1) +
              (treatment.var(ddof=1)/n2)**2/(n2-1))
    df_ws  = df_num / df_den
    ci_lo, ci_hi = stats.t.interval(0.95, df=df_ws, loc=diff_mean, scale=se_diff)
    ci_method = "t-distribution (Welch-Satterthwaite df)"

else:
    # Mann-Whitney U
    mw = stats.mannwhitneyu(control, treatment, alternative="two-sided")
    test_name = "Mann-Whitney U"
    test_stat = mw.statistic
    test_p    = mw.pvalue

    # Cliff's delta
    n1, n2 = len(control), len(treatment)
    effect_name  = "Cliff's delta"
    effect_value = 2 * mw.statistic / (n1 * n2) - 1

    # Magnitude thresholds for Cliff's delta
    abs_cd = abs(effect_value)
    if abs_cd < 0.33:
        magnitude = "Small"
    elif abs_cd < 0.47:
        magnitude = "Medium"
    else:
        magnitude = "Large"

    # 95% CI via bootstrap
    def diff_means(ctrl_s, trt_s):
        return trt_s.mean() - ctrl_s.mean()

    boot = stats.bootstrap(
        (control, treatment),
        statistic=lambda c, t: t.mean() - c.mean(),
        confidence_level=0.95,
        n_resamples=9999,
        random_state=0,
        method='percentile',
    )
    ci_lo = boot.confidence_interval.low
    ci_hi = boot.confidence_interval.high
    ci_method = "Bootstrap percentile (9999 resamples)"

# ── 6. Recommendation ─────────────────────────────────────────────────────────
if test_p < 0.05:
    recommendation = (
        f"The treatment shows a statistically significant difference "
        f"(p={round(test_p,4)}) with a {magnitude.lower()} effect size "
        f"({effect_name}={round(effect_value,4)}); "
        "we recommend to **roll out** the treatment."
    )
else:
    recommendation = (
        f"The treatment does not show a statistically significant difference "
        f"(p={round(test_p,4)}); "
        "we recommend to **do not roll out** the treatment at this time."
    )

# ── 7. Build Markdown report ──────────────────────────────────────────────────
def r4(x):
    return round(float(x), 4)

report = f"""# A/B Test Analysis Report

## Descriptive Statistics

| Metric | Control | Treatment |
|---|---|---|
| N | {ctrl_desc['n']} | {trt_desc['n']} |
| Mean | {r4(ctrl_desc['mean'])} | {r4(trt_desc['mean'])} |
| Median | {r4(ctrl_desc['median'])} | {r4(trt_desc['median'])} |
| Std Dev | {r4(ctrl_desc['std'])} | {r4(trt_desc['std'])} |
| IQR | {r4(ctrl_desc['iqr'])} | {r4(trt_desc['iqr'])} |

## Assumption Checks

- Shapiro-Wilk p-value (Control): {r4(sw_ctrl.pvalue)}
- Shapiro-Wilk p-value (Treatment): {r4(sw_trt.pvalue)}
- Levene p-value: {r4(lev.pvalue)}
- Normality assumption: {'PASSED' if normality_pass else 'FAILED'}
- Equal variance assumption: {'PASSED' if equal_var_pass else 'FAILED'}

## Statistical Test

- Test used: {test_name}
- Test statistic: {r4(test_stat)}
- p-value: {r4(test_p)}

## Effect Size

- Measure: {effect_name}
- Value: {r4(effect_value)}
- Magnitude: {magnitude}

## Confidence Interval (95%)

- Method: {ci_method}
- CI for difference (Treatment - Control): [{r4(ci_lo)}, {r4(ci_hi)}]

## Recommendation

{recommendation}
"""

with open('ab_test_report.md', 'w') as f:
    f.write(report)

print("Report written to ab_test_report.md")
