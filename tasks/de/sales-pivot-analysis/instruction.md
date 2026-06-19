# sales-pivot-analysis

## Scenario

the new Excel file should contain four new pivot tables and five different sheets:

1. "Population by State"
This sheet contains a pivot table with the following structure:
Rows: STATE
Values: Sum of POPULATION_2023

2. "Earners by State"
This sheet contains a pivot table with the following structure:
Rows: STATE
Values: Sum of EARNERS

3. "Regions by State"
This sheet contains a pivot table with the following structure:
Rows: STATE
Values: Count (number of SA2 regions)

4. "State Income Quartile"
This sheet contains a pivot table with the following structure:
Rows: STATE
Columns: Quarter. Use the terms "Q1", "Q2", "Q3" and "Q4" as the quartiles based on MEDIAN_INCOME ranges across all regions.
Values: Sum of EARNERS

5. "SourceData"
This sheet contains a regular table with the original data
enriched with the following columns:

- Quarter - Use the terms "Q1", "Q2", "Q3 and "Q4" as the Quarters and base them on MEDIAN_INCOME quartile range
- Total - EARNERS × MEDIAN_INCOME

Save the final results in `demographic_analysis.xlsx`

This is a ProcMem task instance: solve the local artifact in this repository,
not the full upstream benchmark environment.

## Source And Adaptation

This task is a local distilled fixture derived from `SkillsBench` source row `sales-pivot-analysis`. The source link is recorded as `https://github.com/benchflow-ai/skillsbench/blob/main/tasks/sales-pivot-analysis/instruction.md`. It preserves the procedural pattern used for ProcMem measurement, but it is not a full upstream benchmark harness.

Preserved from the source task:

- assembling the requested artifact from visible structured inputs
- preserving schema, grain, joins, and derived-field invariants
- validating the final artifact through deterministic checks

Removed or simplified for this local fixture:

- External service, network, or source-checkout requirements at evaluation time
- Heavyweight upstream harness setup and non-essential repository history
- Private, oversized, or runtime-specific data not needed for the local verifier

## Inputs

- `environment/data/income.xlsx` - visible task input
- `environment/data/population.pdf` - visible task input

## Required Work

- Inspect the visible local fixture.
- Apply the smallest change that satisfies the preserved behavioral invariant.
- Write the expected outputs in the exact paths and schemas listed below.

## Deliverables

- `demographic_analysis.xlsx`

## Constraints

- Work only inside the visible task workspace and the output paths listed above.
- Do not modify `source_artifacts/`, `tests/`, `.ground_truth*`, or task metadata.
- Do not use network access, Docker, GPU services, or external APIs at runtime.
- Keep the solution deterministic and local to this fixture.

## Validation Focus

The verifier checks the expected artifacts and the preserved behavioral invariants described above. It is deterministic and runs without network access.
