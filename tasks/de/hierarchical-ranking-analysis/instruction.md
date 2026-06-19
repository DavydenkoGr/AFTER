# Hierarchical Ranking with Running Aggregate and Statistical Inference

## Problem Statement

You are given a CSV file of sales transactions containing date, region, salesperson, and transaction amount. Your task is to:

1. **Load and aggregate**: Import the CSV into a relational database and use window functions to compute running regional sales totals and rank salespersons within each region by cumulative performance.

2. **Extract top performers**: Identify the top-ranked salesperson in each region based on cumulative sales.

3. **Statistical comparison**: Compare transaction amounts between top-ranked salespersons and all other salespersons. Determine whether the difference in mean transaction amounts is statistically significant.

4. **Report results**: Provide p-value, effect size, test method used, and normality assumption check results.

## Input Format

**File**: `environment/data/sales.csv`

**Columns**:
- `date`: Transaction date (ISO format, e.g., "2024-01-15")
- `region`: Geographic region (string, e.g., "North", "South")
- `salesperson`: Name of the salesperson (string)
- `amount`: Transaction amount in dollars (float)

**Constraints**:
- CSV has a header row.
- At least 50 transactions across at least 2 regions.
- Each region has at least 2 salespersons.
- All amounts are positive.

## Output Format

**File**: `results.json`

A JSON object with the following structure:

```json
{
  "top_ranked_salespersons": [
    {"region": "North", "salesperson": "Alice", "cumulative_sales": 15000.0},
    {"region": "South", "salesperson": "Bob", "cumulative_sales": 12000.0}
  ],
  "statistical_test": {
    "test_name": "ttest_ind" or "mannwhitneyu",
    "p_value": 0.0234,
    "effect_size": 0.75,
    "effect_size_name": "Cohen's d" or "Cliff's delta",
    "top_ranked_mean": 450.5,
    "other_mean": 320.3,
    "top_ranked_n": 25,
    "other_n": 95
  },
  "normality_checks": {
    "top_ranked_shapiro_p": 0.156,
    "other_shapiro_p": 0.032,
    "top_ranked_normal": true,
    "other_normal": true,
    "normality_threshold": 0.05
  },
  "test_justification": "Both groups approximately normal (p > 0.05); parametric t-test used."
}
```

## Detailed Requirements

### Step 1: Database Setup and Window Functions
- Load the CSV into SQLite.
- Create a table with appropriate schema.
- Use SQL window functions (`ROW_NUMBER()` OVER PARTITION BY region, `SUM()` OVER) to compute:
  - Running cumulative sales per salesperson within each region (ordered by date).
  - Rank of each salesperson within their region by cumulative sales.

### Step 2: Extract Top Performers
- Query the database to find the salesperson with the highest cumulative sales in each region.
- Return region, salesperson name, and cumulative sales amount.

### Step 3: Statistical Testing
- Extract all transaction amounts for top-ranked salespersons (across all regions).
- Extract all transaction amounts for all other salespersons.
- **Normality check**: Apply Shapiro-Wilk test to both groups. Use α = 0.05.
- **Test selection**:
  - If both groups are approximately normal (p ≥ 0.05), use an independent samples t-test (Welch's, unequal variance).
  - If either group is non-normal (p < 0.05), use Mann-Whitney U test.
- **Effect size**:
  - For t-test: Compute Cohen's d using pooled standard deviation.
  - For Mann-Whitney U: Compute Cliff's delta.
- **Report**: p-value (two-tailed), effect size, test name, and both group means and sample sizes.

### Step 4: Justification
- Provide a brief text explanation of why the chosen test was appropriate based on normality results.

## Constraints and Edge Cases

- Handle ties in cumulative sales (use `ROW_NUMBER()` to pick the first by date order).
- Ensure all floating-point values are rounded to 2 decimal places in output.
- If a region has only one salesperson, that person is automatically top-ranked.
- The statistical test must be two-tailed.
- All p-values and effect sizes must be computed correctly; do not hard-code them.

## Success Criteria

- The database query correctly ranks salespersons by cumulative sales within each region.
- Top-ranked salespersons are correctly identified.
- Normality tests are performed and results are accurate.
- The appropriate statistical test is selected based on normality.
- Effect size is computed and reported.
- All results are written to `results.json` in valid JSON format.
- The solution runs without errors and completes in under 10 seconds.
