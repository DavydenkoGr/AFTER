# Reconcile Presentation Edits Back to Source Spreadsheet

## Problem Statement

A presentation slide deck contains a summary table that was originally generated from an Excel source workbook. The presentation table has been edited with corrections and possibly new rows. Your task is to update the Excel workbook to match the presentation table, ensuring that:

1. All cell values in the presentation table are reflected in the corresponding Excel cells
2. If the presentation table has more rows than the Excel table, new rows are appended to the Excel sheet
3. The Excel table definition (its `.ref` boundary) is extended to include any new rows
4. Formulas and named ranges remain valid after the update
5. The workbook structure and formatting are preserved

## Input Files

- **source.xlsx**: The original Excel workbook containing a table named "SummaryTable" with columns: Item, Q1, Q2, Q3, Total. The table includes formulas in the Total column (sum of Q1:Q3) and a Grand Total row at the bottom with SUM formulas.
- **edited_deck.pptx**: A presentation containing a slide with a table shape. The table on slide 1 is the edited version of the summary table from the Excel workbook. It may contain:
  - Updated cell values (corrections to existing rows)
  - Additional rows beyond what exists in the Excel table
  - The same column structure as the Excel table

## Output Files

- **reconciled.xlsx**: The updated Excel workbook with:
  - All values from the presentation table copied to the corresponding cells in the Excel table
  - New rows appended if the presentation table has more data rows than the Excel table
  - The table `.ref` boundary updated to include all rows (both original and new)
  - All formulas recalculated and valid
  - Original formatting and structure preserved

## Constraints

1. The presentation table is located on slide 1 (index 0) and is the first table shape on that slide
2. The Excel table is named "SummaryTable" and located on the "Summary" sheet
3. The presentation table has the same column order as the Excel table
4. The presentation table includes a header row followed by data rows and a Grand Total row
5. The Excel table's Total column (column D) contains formulas that sum Q1, Q2, Q3 for each item row
6. The Grand Total row (last row) contains SUM formulas for each quarter column
7. New rows inserted into Excel should follow the same formula pattern as existing item rows
8. The task must preserve all existing formulas, styles, and named ranges

## Validation

The reconciled workbook must:
- Be a valid Excel file that opens without errors
- Have the same table name and sheet structure as the original
- Contain all values from the presentation table in the correct cells
- Have valid formulas in the Total column and Grand Total row
- Have the table `.ref` correctly updated to include all rows
