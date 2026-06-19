"""Apply brand formatting from brand_reference.pptx to every slide in draft_deck.pptx.
Output: formatted_deck.pptx
"""

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Pt

# ── 1. Read brand reference ───────────────────────────────────────────────────

ref = Presentation("../environment/data/brand_reference.pptx")
ref_slide = ref.slides[0]

# Extract background fill color
ref_bg = ref_slide.background.fill
ref_bg_color = ref_bg.fore_color.rgb  # RGBColor

# Extract title and body font properties from reference shapes
ref_title_props = None
ref_body_props = None

for shape in ref_slide.shapes:
    if not shape.has_text_frame:
        continue
    name_lower = shape.name.lower()
    is_title = "title" in name_lower
    is_body = "content" in name_lower or "body" in name_lower or "placeholder 2" in name_lower

    for para in shape.text_frame.paragraphs:
        for run in para.runs:
            if run.text.strip() == "":
                continue
            props = {
                "name": run.font.name,
                "size": run.font.size,
                "bold": run.font.bold,
                "color": run.font.color.rgb if run.font.color and run.font.color.type is not None else None,
            }
            if is_title and ref_title_props is None:
                ref_title_props = props
            elif is_body and ref_body_props is None:
                ref_body_props = props

# Fallbacks in case detection missed something
if ref_title_props is None:
    ref_title_props = {"name": "Georgia", "size": Pt(36), "bold": True, "color": RGBColor(0xFF, 0xD7, 0x00)}
if ref_body_props is None:
    ref_body_props = {"name": "Calibri", "size": Pt(18), "bold": False, "color": RGBColor(0xFF, 0xFF, 0xFF)}

print(f"Reference background color: {ref_bg_color}")
print(f"Reference title props: {ref_title_props}")
print(f"Reference body props: {ref_body_props}")

# ── 2. Open draft and apply formatting ───────────────────────────────────────

draft = Presentation("../environment/data/draft_deck.pptx")

for slide in draft.slides:
    # Apply background
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = ref_bg_color

    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        name_lower = shape.name.lower()
        is_title = "title" in name_lower
        is_body = (
            "content" in name_lower
            or "body" in name_lower
            or "placeholder 2" in name_lower
        )

        if not (is_title or is_body):
            continue

        props = ref_title_props if is_title else ref_body_props

        for para in shape.text_frame.paragraphs:
            for run in para.runs:
                # Preserve text, update formatting
                if props["name"] is not None:
                    run.font.name = props["name"]
                if props["size"] is not None:
                    run.font.size = props["size"]
                if props["bold"] is not None:
                    run.font.bold = props["bold"]
                if props["color"] is not None:
                    run.font.color.rgb = props["color"]

draft.save("formatted_deck.pptx")
print("Saved formatted_deck.pptx")
