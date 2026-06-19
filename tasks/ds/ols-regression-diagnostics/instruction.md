# OLS Regression Diagnostics and Metrics JSON

## Problem Statement

You must synthesize a dataset, fit an ordinary least-squares regression model, run a standard set of residual diagnostics, and write all results to a JSON file named `ols_results.json`.

## Dataset Synthesis

Generate a dataset with **200 observations** and **3 continuous predictor variables** (`x1`, `x2`, `x3`) plus a continuous outcome (`y`). Use a fixed random seed of **42** so results are reproducible. The true relationship must be a known linear combination of the predictors plus Gaussian noise (choose coefficients and noise level such that the expected R-squared is in the range **0.70 – 0.99**).

## Model Fitting

Fit an OLS model with an intercept using the synthesized data. The model must include all three predictors.

## Diagnostics

After fitting, compute the following diagnostics on the model residuals:

1. **Normality of residuals** — apply the Shapiro-Wilk test to the residuals.
2. **Homoscedasticity** — apply the Breusch-Pagan test using the residuals and the model's exogenous matrix.
3. **Independence of residuals** — compute the Durbin-Watson statistic.

## Output Format

Write a file named `ols_results.json`. The JSON must have exactly the following top-level keys:

| Key | Type | Description |
|---|---|---|  
| `r_squared` | float | R-squared of the fitted model |
| `adj_r_squared` | float | Adjusted R-squared of the fitted model |
| `n_obs` | int | Number of observations |
| `n_predictors` | int | Number of predictors (excluding intercept) |
| `coefficients` | object | Map from coefficient name to its estimated value (include intercept) |
| `p_values` | object | Map from coefficient name to its p-value |
| `shapiro_stat` | float | Shapiro-Wilk test statistic on residuals |
| `shapiro_p` | float | Shapiro-Wilk p-value |
| `shapiro_normal` | bool | `true` if `shapiro_p >= 0.05`, else `false` |
| `bp_stat` | float | Breusch-Pagan LM test statistic |
| `bp_p` | float | Breusch-Pagan p-value |
| `bp_homoscedastic` | bool | `true` if `bp_p >= 0.05`, else `false` |
| `durbin_watson` | float | Durbin-Watson statistic |
| `dw_independent` | bool | `true` if Durbin-Watson is in `[1.5, 2.5]`, else `false` |

## Constraints

- The JSON file must be valid and parseable.
- All float values must be finite (no NaN or Infinity).
- `n_obs` must equal **200** and `n_predictors` must equal **3**.
- `coefficients` and `p_values` must each contain exactly **4 entries** (intercept + 3 predictors).
- R-squared must be in the range **[0.70, 0.99]**.
- Adjusted R-squared must be strictly less than R-squared.
- The Durbin-Watson statistic must be a float in the range **(0, 4)**.
