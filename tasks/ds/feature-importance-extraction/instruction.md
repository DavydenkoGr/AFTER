# Extract and Rank Feature Importance from a PDF Model Report

## Problem Statement

You are given a PDF file `environment/data/model_report.pdf` that contains a model evaluation report. Somewhere in the report there is a **feature importance table** with at least the columns `Feature` and `Importance`. The PDF uses a multi-column page layout, which means naive text extraction may serialize columns in the wrong order and corrupt table rows. You must extract the table correctly, clean it, and produce a ranked output.

## Input

- `environment/data/model_report.pdf` — a multi-page PDF report. The feature importance table appears on one of the pages. The table may contain:
  - A header row with column names including `Feature` and `Importance`.
  - Data rows with feature names and numeric importance scores (stored as strings in the PDF).
  - Empty rows or footnote rows (rows where the importance value is non-numeric or blank) that must be discarded.

## Output

Write a CSV file named `top10_features.csv` containing exactly the **top 10 features** ranked by importance score in **descending order**. The CSV must include at minimum the columns `Feature` and `Importance`. The `Importance` column must contain **float** values (not strings).

## Constraints

- The output CSV must have **exactly 10 rows** (excluding the header).
- The `Importance` column dtype must be float (not object/string).
- Rows are ordered from highest importance to lowest.
- Discard any row where the importance value cannot be converted to a number.
- If the table spans multiple pages, combine all parts before ranking.

## Notes

- Layout-aware table extraction is required; simple line-by-line text reading will not correctly reconstruct the table rows due to the multi-column page layout.
- Numeric columns read from the PDF will initially be strings and must be explicitly cast.
