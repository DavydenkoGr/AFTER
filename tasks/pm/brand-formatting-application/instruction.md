# Apply Brand Formatting from a Reference Slide to a Draft Deck

## Problem Statement

You are given two PowerPoint files:

1. **`environment/data/brand_reference.pptx`** — a single-slide deck that defines the brand standard. It contains:
   - A title placeholder with a specific font family, font size, bold setting, and font color.
   - A body/content placeholder with a specific font family, font color, and font size.
   - A slide background with a solid fill color.

2. **`environment/data/draft_deck.pptx`** — a multi-slide deck (at least 3 slides) whose slides have different (non-brand) formatting but contain real text content that must be preserved.

## Your Task

Produce a file named **`formatted_deck.pptx`** by transferring the brand formatting from the reference slide to every slide in the draft deck. Specifically:

- **Background**: Every slide in the output must have the same solid background fill color as the reference slide.
- **Title placeholder runs**: Every run inside every title placeholder on every slide must have its font family, font size, bold setting, and font color updated to match the reference title font properties.
- **Body placeholder runs**: Every run inside every body/content placeholder on every slide must have its font family, font color, and font size updated to match the reference body font properties.
- **Text content**: All text content (the actual characters) must remain exactly as in the original draft deck — no text may be added, removed, or altered.

## Input Files

| File | Description |
|------|-------------|
| `environment/data/brand_reference.pptx` | Single-slide brand reference deck |
| `environment/data/draft_deck.pptx` | Multi-slide draft deck to be reformatted |

## Output File

| File | Description |
|------|-------------|
| `formatted_deck.pptx` | Draft deck with brand formatting applied to every slide |

## Constraints

- The output deck must have the same number of slides as the draft deck.
- The text content of every shape must be identical to the draft deck's text content.
- Formatting must be applied at the run level (not paragraph or shape level alone) so that individual runs carry the correct font properties.
- The background fill must be a solid color matching the reference slide's background RGB values exactly.
- Font family names, font sizes (in points), bold flags, and RGB color values must all match the reference exactly when the saved file is reopened and inspected.
- Do not alter speaker notes, slide order, or any shapes that are not title or body placeholders.
