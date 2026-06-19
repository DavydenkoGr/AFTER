# Feature Importance Bar Chart Slide

## Problem Statement

You are given a PowerPoint deck (`environment/data/deck.pptx`) that has exactly 3 slides. Slide 3 contains:
- A title shape with formatted runs (bold text)
- A picture placeholder (an empty image placeholder)
- Speaker notes with specific text

Your task is to:

1. Train a `RandomForestClassifier` (with `random_state=42`) on a synthetic dataset of 200 samples and 20 features (generated with `make_classification` using `random_state=42`, `n_informative=10`).
2. Compute the feature importances from the trained model. Identify the **top 10** features by importance (sorted descending by importance value).
3. Render a matplotlib horizontal bar chart of these top-10 features (feature names on y-axis, importance values on x-axis) and save it as `feature_importance.png`.
4. Open `environment/data/deck.pptx`, navigate to slide 3, and insert `feature_importance.png` into the picture placeholder on that slide. The inserted image must exactly match the placeholder's original position and size (left, top, width, height).
5. Save the modified deck as `output.pptx`.

## Input

- `environment/data/deck.pptx`: A PowerPoint file with 3 slides. Slide 3 has a title shape, a picture placeholder, and speaker notes.

## Output

- `feature_importance.png`: A PNG bar chart of the top-10 feature importances.
- `output.pptx`: The modified deck where:
  - Slide 3's picture placeholder now contains the bar chart image.
  - Slide 3's title text is **unchanged** (all runs preserved, no text flattening).
  - Slide 3's speaker notes text is **unchanged**.
  - Slides 1 and 2 are **unchanged**.

## Constraints

- The bar chart must contain exactly 10 bars.
- The inserted image in `output.pptx` must occupy the same bounding box (position and size) as the original placeholder.
- The title shape's text must remain identical to the original (character-for-character), and the run structure must be preserved (no collapsing of multiple runs into one).
- The speaker notes on slide 3 must remain identical to the original.
- `output.pptx` must have exactly 3 slides.
- Feature names must follow the pattern `feature_0`, `feature_1`, ..., `feature_19`.
