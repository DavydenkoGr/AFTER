# A/B Test Analysis Report with Effect Sizes

## Problem Statement

You are given two datasets representing per-user conversion revenue (in dollars) for a **control group** and a **treatment group** from an A/B experiment. Your task is to perform a rigorous statistical analysis and produce a Markdown report summarizing the findings.

## Input

No external input files are required. You must generate the data internally using the following seeded random procedure:

- **Control group** (`n=120`): drawn from a log-normal distribution with underlying normal parameters `mu=3.5, sigma=1.2`, using `numpy` random seed `42`.
- **Treatment group** (`n=110`): drawn from a log-normal distribution with underlying normal parameters `mu=3.8, sigma=1.4`, using `numpy` random seed `99`.

Both arrays represent raw revenue values (positive floats).

## Analysis Requirements

Perform the following steps **in order**:

1. **Descriptive statistics** for each group: mean, median, standard deviation, and interquartile range.

2. **Normality check**: Apply a normality test to each group. Based on the result (p-value threshold: 0.05), determine whether the data in each group can be treated as approximately normal.

3. **Variance homogeneity check**: Apply a variance equality test to the two groups. Based on the result (p-value threshold: 0.05), determine whether variances are equal.

4. **Test selection and execution**:
   - If **both** groups pass normality: use a two-sample t-test that accounts for potentially unequal variances (Welch variant).
   - Otherwise: use the appropriate non-parametric two-sample test.

5. **Effect size**:
   - If Welch t-test was used: compute Cohen's d using the pooled standard deviation formula.
   - If the non-parametric test was used: compute Cliff's delta from the test statistic.

6. **95% Confidence interval** for the difference in means (treatment minus control):
   - If parametric: use the t-distribution-based interval.
   - If non-parametric: use bootstrap resampling (at least 9999 resamples).

7. **Recommendation**: Based on the p-value (threshold 0.05) and effect size magnitude, write a one-sentence recommendation on whether to roll out the treatment.

## Output

Write a file named `ab_test_report.md`. The file must be valid Markdown and must contain **all** of the following sections and fields (exact section headers as shown):

```
# A/B Test Analysis Report

## Descriptive Statistics

| Metric | Control | Treatment |
|---|---|---|
| N | ... | ... |
| Mean | ... | ... |
| Median | ... | ... |
| Std Dev | ... | ... |
| IQR | ... | ... |

## Assumption Checks

- Shapiro-Wilk p-value (Control): ...
- Shapiro-Wilk p-value (Treatment): ...
- Levene p-value: ...
- Normality assumption: PASSED or FAILED
- Equal variance assumption: PASSED or FAILED

## Statistical Test

- Test used: ...
- Test statistic: ...
- p-value: ...

## Effect Size

- Measure: ...
- Value: ...
- Magnitude: Small, Medium, or Large

## Confidence Interval (95%)

- Method: ...
- CI for difference (Treatment - Control): [..., ...]

## Recommendation

...
```

## Constraints

- All numeric values in the report must be rounded to **4 decimal places**.
- The `Normality assumption` line must say `PASSED` only if **both** groups individually pass normality (p >= 0.05); otherwise `FAILED`.
- The `Equal variance assumption` line must say `PASSED` if the variance test p-value >= 0.05; otherwise `FAILED`.
- Effect size magnitude thresholds: for Cohen's d — Small < 0.5, Medium < 0.8, Large >= 0.8; for Cliff's delta (absolute value) — Small < 0.33, Medium < 0.47, Large >= 0.47.
- The CI values must appear on the same line, formatted as `[lower, upper]` with 4 decimal places each.
- The `Recommendation` section must contain the word `roll out` or `do not roll out` (case-insensitive).
