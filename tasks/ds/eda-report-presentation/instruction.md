# Multi-Slide EDA Report Deck from DataFrame Stats

## Problem Statement

Write a Python script (`solution.py`) that generates a PowerPoint EDA summary deck from a fixed synthetic dataset and saves it as `eda_report.pptx`.

## Dataset

Use the following fixed synthetic DataFrame (do not read from any file):

| age | salary | score | department | region |
|-----|--------|-------|------------|--------|
| 25  | 50000  | 88.5  | Engineering| North  |
| 30  | 62000  | 91.0  | Marketing  | South  |
| 22  | 45000  | 76.3  | Engineering| East   |
| 35  | 75000  | 95.2  | HR         | North  |
| 28  | 58000  | 83.7  | Marketing  | West   |
| 40  | 90000  | 89.1  | Engineering| South  |
| 33  | 67000  | 78.4  | HR         | East   |
| 27  | 53000  | 92.6  | Marketing  | North  |

Numeric columns: `age`, `salary`, `score`  
Categorical columns: `department`, `region`

## Output: `eda_report.pptx`

The deck must contain exactly **5 slides** in this order:

### Slide 1 — Title Slide
- Contains a single text box.
- The text box has exactly **two paragraphs**:
  1. First paragraph: text `"EDA Report"` — rendered as a **bold** run.
  2. Second paragraph: text `"Exploratory Data Analysis Summary"` — rendered as a **non-bold** run.
- Both runs must use font size **28 pt**.

### Slides 2–4 — One slide per numeric column (`age`, `salary`, `score`)
- Each slide contains exactly **two text boxes**:
  1. **Header box**: one paragraph, one run, text is the column name (e.g. `"age"`), bold, font size **24 pt**.
  2. **Stats box**: one paragraph per stat, each stat on its own paragraph, each paragraph has exactly one run, non-bold, font size **18 pt**. The four stats are:
     - `Mean: <value>` — rounded to 2 decimal places
     - `Std: <value>` — rounded to 2 decimal places
     - `Min: <value>` — rounded to 2 decimal places
     - `Max: <value>` — rounded to 2 decimal places

### Slide 5 — Categorical Summary Slide
- Contains exactly **two text boxes**:
  1. **Header box**: one paragraph, one run, text `"Categorical Summary"`, bold, font size **24 pt**.
  2. **Counts box**: one paragraph per value-count entry across both categorical columns, each paragraph has exactly one run, non-bold, font size **18 pt**. Format each line as `"<column> | <value>: <count>"` (e.g. `"department | Engineering: 3"`). List all entries for `department` first (sorted by value name ascending), then all entries for `region` (sorted by value name ascending).

## Formatting Requirements

- Use a **blank slide layout** (index 6) for all slides.
- All text boxes must be positioned and sized so they fit within a standard widescreen slide (13.33 in × 7.5 in).
- Per-run bold and font-size properties must survive a **save-and-reload** cycle (i.e., they must be readable from the saved `.pptx` file).
- Do **not** use `shape.text = ...` assignment to set text content; set text at the run level to preserve formatting.

## Constraints

- Exactly 5 slides total.
- Slide 1 has exactly 1 text box with exactly 2 paragraphs.
- Slides 2–4 each have exactly 2 text boxes; the stats box has exactly 4 paragraphs.
- Slide 5 has exactly 2 text boxes; the counts box has exactly 8 paragraphs (3 department values + 5 region values).
- All bold flags and font sizes must be verifiable by reopening the saved file.
