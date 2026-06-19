# Regression Residuals Workbook with Formula-Driven Diagnostics

## Problem Statement

You must generate synthetic data, fit a linear regression model, and produce an Excel workbook (`regression_residuals.xlsx`) that contains both raw data and **formula-driven** diagnostic cells — not Python-computed values written as numbers.

## Data Generation

Generate 50 observations of synthetic data using a fixed random seed (seed = 42):
- `X`: 50 values uniformly distributed in [0, 10]
- `y`: `2.5 * X + 1.0 + noise`, where noise is drawn from a normal distribution with mean 0 and standard deviation 1.5

Fit a simple linear regression (one feature) to predict `y` from `X`. Compute:
- **predictions**: the model's fitted values for each observation
- **residuals**: `y - predictions` for each observation

## Workbook Structure

Write a single sheet named `Residuals` with the following layout:

### Header Row (Row 1)
- A1: `Actual`
- B1: `Predicted`
- C1: `Residual`
- D1: `Outlier_Flag`

### Data Rows (Rows 2 through 51, i.e., n=50 rows)
- Column A: actual `y` values (numeric)
- Column B: predicted values (numeric)
- Column C: residual values (numeric)
- Column D: **formula** in each row — an IF/STDEV formula that evaluates to `1` if the absolute value of that row's residual exceeds 2 standard deviations of all residuals (C2:C51), and `0` otherwise. Each cell must contain a formula string starting with `=`.

### Summary Cells
Write the following in the `Residuals` sheet:
- **E1**: the label `RMSE`
- **E2**: a formula computing RMSE using `SQRT` and `SUMXMY2` over the actual values (A2:A51) and predicted values (B2:B51), divided by n=50. The formula must be a string starting with `=`.
- **F1**: the label `MAE`
- **F2**: a formula computing MAE using `SUMPRODUCT` and `ABS` over the residuals (C2:C51), divided by n=50. The formula must be a string starting with `=`.

## Requirements

1. All cells in column D (D2:D51) must contain Excel formula strings (starting with `=`), not plain numeric values.
2. E2 must contain an Excel formula string (starting with `=`) using `SQRT` and `SUMXMY2`.
3. F2 must contain an Excel formula string (starting with `=`) using `SUMPRODUCT` and `ABS`.
4. The workbook must be saved as `regression_residuals.xlsx`.
5. When the workbook is reopened without cached-value mode, all formula cells must still read as formula strings.

## Output

- File: `regression_residuals.xlsx`
- One sheet: `Residuals`
- 52 rows total (1 header + 50 data rows + summary labels in row 1 of columns E/F, formulas in row 2 of columns E/F)
- Columns A–D have headers in row 1 and data/formulas in rows 2–51
- Columns E–F have labels in row 1 and formula strings in row 2
