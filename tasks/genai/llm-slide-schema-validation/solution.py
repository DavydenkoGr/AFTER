import json
from pptx import Presentation

REQUIRED_FIELDS = ["Summary:", "Confidence:", "Sources:"]
INPUT_FILE = "../environment/data/llm_output_deck.pptx"
OUTPUT_FILE = "validation_report.json"


def get_paragraph_text(paragraph):
    """Join all runs in a paragraph to get the full text, per SKILL.md pattern."""
    return "".join(r.text for r in paragraph.runs)


def get_slide_full_text_blocks(slide):
    """Return a list of full paragraph texts from all shapes on a slide."""
    blocks = []
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        for para in shape.text_frame.paragraphs:
            full_text = get_paragraph_text(para)
            if full_text.strip():
                blocks.append(full_text)
    return blocks


def validate_slide(slide, slide_index):
    """Validate a single slide for required fields."""
    text_blocks = get_slide_full_text_blocks(slide)
    # Join all paragraph texts for searching (field label may appear anywhere in a paragraph)
    combined = "\n".join(text_blocks)
    
    missing = []
    for field in REQUIRED_FIELDS:
        if field not in combined:
            missing.append(field)
    
    status = "ok" if not missing else "fail"
    return {
        "slide_index": slide_index,
        "status": status,
        "missing_fields": missing
    }


def main():
    # Step 1: Open and validate
    prs = Presentation(INPUT_FILE)
    report = []
    for idx, slide in enumerate(prs.slides):
        result = validate_slide(slide, idx)
        report.append(result)
    
    # Step 2: Write report
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    
    # Step 3: Validation step — reopen and re-read to confirm findings (per SKILL.md)
    prs2 = Presentation(INPUT_FILE)
    confirmed_report = []
    for idx, slide in enumerate(prs2.slides):
        result = validate_slide(slide, idx)
        confirmed_report.append(result)
    
    # Ensure both passes agree
    assert report == confirmed_report, "Validation mismatch between first and second pass!"
    
    # Rewrite confirmed report
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(confirmed_report, f, indent=2)
    
    print(f"Validation complete. Report written to {OUTPUT_FILE}")
    for entry in confirmed_report:
        print(f"  Slide {entry['slide_index']}: {entry['status']} | missing={entry['missing_fields']}")


if __name__ == "__main__":
    main()
