# Synthetic Training Data Deck Generator

## Problem Statement

Given a fixed list of 5 topic strings, produce a PowerPoint deck (`qa_deck.pptx`) containing exactly 5 slides — one slide per topic. Each slide must present a question-and-answer pair derived from the topic.

## Input

No input files. The 5 topics are hard-coded in the solution:

```
"Python list comprehensions"
"Gradient descent optimization"
"Transformer attention mechanism"
"SQL window functions"
"Docker container networking"
```

## Output

A file named `qa_deck.pptx`.

### Slide Structure

Each slide must contain:

1. **Title placeholder** — text formatted as `Q: <question about the topic>` (must start with `Q: `).
2. **Body / content placeholder** — text formatted as `A: <answer about the topic>` (must start with `A: `).

Both the title and body text must be non-empty beyond their prefix labels.

### Formatting Requirements

- Text must be written at the **run level** within each paragraph so that per-run formatting is preserved (do not use the shortcut assignment that collapses all runs).
- No placeholder marker text (e.g. `"Click to add title"`, `"Click to add text"`) may remain in any slide.
- Slide count must be exactly **5**.

## Constraints

- The output deck must be a valid `.pptx` file that can be reopened and inspected programmatically.
- Each slide's title must start with `Q: ` and each slide's body must start with `A: `.
- All 5 topics must be represented (one slide each).
- The deck must be saved as `qa_deck.pptx`.
