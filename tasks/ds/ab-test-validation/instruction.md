# A/B Test Validator with Statistical Reporting

## Problem Statement

You are building a statistical validation system for A/B test results. Your task is to implement a function that:

1. **Selects the appropriate statistical test** based on data characteristics:
   - For continuous data with normal distributions: independent samples t-test
   - For continuous data violating normality assumptions: Mann-Whitney U test
   - For categorical data: chi-square test of independence

2. **Validates statistical assumptions** before running parametric tests:
   - Normality via Shapiro-Wilk test
   - Equal variances via Levene's test (for t-test)

3. **Computes effect sizes** appropriate to each test:
   - Cohen's d for t-tests
   - Cliff's delta for Mann-Whitney U
   - Cramer's V for chi-square tests

4. **Returns a structured report** containing:
   - Test statistic value
   - P-value (two-tailed for continuous tests)
   - Effect size with interpretation
   - Name of the test performed
   - Boolean flag indicating whether parametric assumptions were met

## Input Format

No input files are required. Your solution will be tested with synthetic data generated during test execution.

## Output Format

Your solution must write a JSON file named `ab_test_report.json` to the output directory containing the validation results. The JSON structure must include:

```json
{
  "test_name": "<name of statistical test>",
  "test_statistic": <float>,
  "p_value": <float>,
  "effect_size": <float>,
  "effect_size_name": "<Cohen's d|Cliff's delta|Cramer's V>",
  "assumptions_met": <boolean>,
  "assumptions_details": {
    "normality_control": <boolean or null>,
    "normality_treatment": <boolean or null>,
    "equal_variances": <boolean or null>
  }
}
```

## Constraints

- Normality is assessed using Shapiro-Wilk test at α=0.05 significance level
- Equal variances are assessed using Levene's test at α=0.05 significance level
- For t-tests, use Welch's variant (unequal variances) unless equal variances are confirmed
- For Mann-Whitney U, use two-sided alternative hypothesis
- For chi-square tests, ensure expected cell counts are ≥ 5; otherwise report a warning
- Effect size interpretation: small (0.2/0.15/0.1), medium (0.5/0.33/0.3), large (0.8/0.47/0.5) depending on test type
- All p-values and effect sizes must be computed to at least 4 decimal places
- The function must handle edge cases: empty arrays, single-element arrays, and perfect separation in categorical data

## Implementation Requirements

Your solution must:

1. Implement a `validate_ab_test(control, treatment, is_categorical=False)` function that accepts:
   - `control`: array-like of control group observations
   - `treatment`: array-like of treatment group observations
   - `is_categorical`: boolean flag indicating whether data is categorical (default False)

2. Return a dictionary with keys: `test_name`, `test_statistic`, `p_value`, `effect_size`, `effect_size_name`, `assumptions_met`, `assumptions_details`

3. Write the result to `ab_test_report.json` in the output directory

4. Handle all three test paths: parametric (t-test), non-parametric (Mann-Whitney), and categorical (chi-square)
