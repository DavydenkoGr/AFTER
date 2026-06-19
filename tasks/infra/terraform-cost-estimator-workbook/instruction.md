# Terraform Module Dependency Cost Estimator Workbook

## Problem Statement

Build an Excel workbook (`terraform_costs.xlsx`) that models infrastructure costs across three Terraform modules. The workbook must follow a strict financial model layout with specific formatting conventions and cross-sheet aggregation.

## Workbook Structure

### Module Sheets (3 sheets)

Create three sheets named **Compute**, **Networking**, and **Storage** (in that order). Each sheet must have the following layout:

| Row | Column A (Label) | Column B (Unit Cost) | Column C (Quantity) | Column D (Line Total) |
|-----|-----------------|---------------------|--------------------|-----------------------|
| 1   | Header: "Item"  | Header: "Unit Cost" | Header: "Quantity" | Header: "Line Total"  |
| 2   | First resource  | numeric input       | numeric input      | formula               |
| 3   | Second resource | numeric input       | numeric input      | formula               |
| 4   | Third resource  | numeric input       | numeric input      | formula               |
| 5   | "Module Total"  | (empty)             | (empty)            | formula (sum of D2:D4)|

Use the following data for each sheet:

**Compute sheet:**
- Row 2: "EC2 Instance", unit cost = 0.096, quantity = 720
- Row 3: "RDS Instance", unit cost = 0.24, quantity = 720
- Row 4: "Lambda", unit cost = 0.0000002, quantity = 1000000

**Networking sheet:**
- Row 2: "Load Balancer", unit cost = 0.025, quantity = 720
- Row 3: "Data Transfer", unit cost = 0.09, quantity = 500
- Row 4: "CloudFront", unit cost = 0.0085, quantity = 1000

**Storage sheet:**
- Row 2: "S3 Standard", unit cost = 0.023, quantity = 1000
- Row 3: "EBS Volume", unit cost = 0.10, quantity = 500
- Row 4: "Glacier", unit cost = 0.004, quantity = 2000

### Summary Sheet

Create a fourth sheet named **Summary** as the last sheet. Layout:

| Row | Column A (Module)  | Column B (Total Cost) |
|-----|-------------------|----------------------|
| 1   | "Module"          | "Total Cost"         |
| 2   | "Compute"         | cross-sheet formula  |
| 3   | "Networking"      | cross-sheet formula  |
| 4   | "Storage"         | cross-sheet formula  |
| 5   | "Grand Total"     | formula (sum of B2:B4)|

The cross-sheet formulas in B2:B4 must reference the Module Total cell (D5) from the corresponding module sheet.

## Formatting Requirements

1. **Input cells** (all numeric unit cost and quantity values in columns B and C of module sheets, rows 2–4): font color must be **blue** (RGB `0000FF`).
2. **Formula cells** (column D of module sheets rows 2–5, and column B of Summary rows 2–5): font color must be **black** (RGB `000000`).
3. **Number format**: every numeric and formula cell (not headers or label cells) must use the format string `#,##0.00;(#,##0.00);-` so that zeros display as `-`, negatives display in parentheses, and positives display with two decimal places.
4. **Header and label cells** (column A of all sheets, row 1 of all sheets) require no special formatting.

## Output

Save the workbook as `terraform_costs.xlsx`.

## Constraints

- Column D formulas in module sheets rows 2–4 must be multiplicative formulas referencing columns B and C of the same row (e.g. `=B2*C2`).
- Column D row 5 in each module sheet must be a SUM formula over D2:D4.
- Summary column B rows 2–4 must be cross-sheet reference formulas pointing to D5 of the respective module sheet.
- Summary B5 must be a SUM formula over B2:B4.
- All formula cells must store actual Excel formulas (strings beginning with `=`), not pre-computed numeric values.
- The workbook must contain exactly 4 sheets in the order: Compute, Networking, Storage, Summary.
