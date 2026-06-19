# Reformat dangling paper titles in a slide deck

You receive a slide deck `Awesome-Agent-Papers.pptx` whose content slides each
quote a different paper. Each paper title appears as a small "dangling" text
box (not the main slide heading). Your job is to detect those dangling titles,
restyle them consistently, reposition them, and append a `Reference` slide
listing the unique titles.

## Inputs

- `environment/data/Awesome-Agent-Papers.pptx`
- `environment/data/format_contract.json` — declares the font family, size,
  color, bold flag, reference-slide title, deterministic detection rule,
  dedupe rule, expected unique-title count, bottom-position threshold,
  and reference-slide placement.

## Task

1. Detect every dangling paper title in the deck using the rule in
   `format_contract.json.title_detection`. The expected number of unique
   titles is given by `format_contract.json.dedupe.expected_unique_count`.
2. For each detected title's text box:
   - Set font family, size, color, and bold per `format_contract.json`.
   - Resize the box to span the full slide width so the title fits on one
     line and center its paragraph alignment.
   - Reposition the box at the bottom of the slide: the top-left y
     coordinate (in EMU) must be at least
     `format_contract.json.positioning.bottom_y_fraction_min * slide_height`.
3. Deduplicate titles by the rule in `format_contract.json.dedupe`
   (collapse whitespace, drop later duplicates, preserve first-seen order).
4. Append a final slide whose title text equals
   `format_contract.json.reference_slide_title` and whose body lists each
   unique paper title as an auto-numbered bullet (arabicPeriod), in
   first-seen order, no duplicates.

## Outputs (write into `output/` using bare filenames)

### `Awesome-Agent-Papers_processed.pptx`
The full processed deck. Existing slide order and non-title content must be
preserved; only the dangling-title text boxes are restyled/repositioned and
one new `Reference` slide is appended at the end.

### `reference_audit.json`
```json
{
  "unique_titles": ["<title 1>", "<title 2>", ...],
  "title_count": <int>,
  "slides_touched": <int>,
  "font_contract": <copy of format_contract.json>,
  "output_deck": "Awesome-Agent-Papers_processed.pptx"
}
```

- `unique_titles` is the deduplicated, first-seen-order list of titles.
- `title_count == len(set(unique_titles))` and equals
  `format_contract.json.dedupe.expected_unique_count`.
- `font_contract` echoes the contract that was applied (the same JSON object).
- `slides_touched` is the number of dangling-title shapes that were
  restyled and repositioned.

Treat `environment/data/` as read-only. Do not call external services.
