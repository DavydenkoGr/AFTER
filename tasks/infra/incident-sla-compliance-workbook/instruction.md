# Incident Response SLA Compliance Workbook

## Problem Statement

Create an Excel workbook (`incident_sla.xlsx`) that tracks IT incidents and automatically flags SLA breaches. The workbook must contain two sheets: **SLA_Targets** and **Incidents**.

## Sheet 1: SLA_Targets

This sheet maps severity levels to their maximum allowed resolution time in hours:

| Severity | Target_Hours |
|----------|--------------|
| P1       | 4            |
| P2       | 8            |
| P3       | 24           |
| P4       | 72           |

The data must occupy rows 1–5 (row 1 = header, rows 2–5 = data). Column A = Severity, Column B = Target_Hours.

## Sheet 2: Incidents

This sheet must have the following columns (row 1 = header):

| Column | Header           | Content |
|--------|------------------|---------|
| A      | ID               | Incident identifier (e.g. INC-001) |
| B      | Severity         | Severity level (P1/P2/P3/P4) |
| C      | Open_Time        | Datetime the incident was opened |
| D      | Close_Time       | Datetime the incident was closed |
| E      | Resolution_Hours | Formula computing hours between Open_Time and Close_Time |
| F      | SLA_Breach       | Formula returning "YES" or "NO" based on breach detection |

Populate **exactly 8 data rows** (rows 2–9) with realistic incident data covering all four severity levels (at least one of each). Include a mix of breached and non-breached incidents (at least 2 of each).

### Resolution_Hours Formula

Column E must contain a formula that computes the difference between Close_Time and Open_Time expressed in hours (multiply the date difference by 24).

### SLA_Breach Formula

Column F must contain a formula that:
1. Looks up the severity in column B against the SLA_Targets sheet to find the target hours.
2. Compares the resolution hours (column E) against that target.
3. Returns the text `"YES"` if the resolution time exceeds the target, otherwise `"NO"`.

The formula must reference the SLA_Targets sheet directly (not hardcoded thresholds).

## Data Validation

Apply a data validation rule to the Severity column (B2:B9) that restricts input to the list: `P1,P2,P3,P4`. The validation must be a list type and must be stored in the workbook file.

## Output

Save the workbook as `incident_sla.xlsx`.

## Constraints

- The SLA_Targets sheet must be the first sheet; Incidents must be the second sheet.
- All Resolution_Hours cells (E2:E9) must contain formulas (strings starting with `=`), not plain numeric values.
- All SLA_Breach cells (F2:F9) must contain formulas (strings starting with `=`), not plain text.
- The SLA_Breach formulas must reference `SLA_Targets` by name.
- The data validation on B2:B9 must be preserved in the saved file.
- Open_Time and Close_Time values must be actual datetime objects (not strings) so that the resolution formula produces a numeric result.
- The workbook must be openable with `data_only=False` without errors.
