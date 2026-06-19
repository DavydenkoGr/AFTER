#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

#!/usr/bin/env python3
"""Generate test data: template.docx and presentation.pptx with placeholders."""

from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor
from pptx import Presentation
from pptx.util import Inches, Pt as PptPt
from pptx.enum.text import PP_ALIGN

# Create environment/data directory
data_dir = Path('environment/data')
data_dir.mkdir(parents=True, exist_ok=True)

# ============================================================================
# 1. Create template.docx with split placeholders
# ============================================================================
doc = Document()

# Add a title
title = doc.add_paragraph()
title_run = title.add_run('Employee Information Form')
title_run.bold = True
title_run.font.size = Pt(16)

# Add paragraph with split placeholder: {{NAME}}
# We'll create this by adding runs separately to simulate split placeholders
p1 = doc.add_paragraph()
p1_text = 'Employee Name: {{NAME}}'
# Split the placeholder across runs to simulate Word's behavior
run1 = p1.add_run('Employee Name: {{NA')
run2 = p1.add_run('ME}}')

# Add paragraph with {{DATE}}
p2 = doc.add_paragraph()
p2_text = 'Date: {{DATE}}'
run3 = p2.add_run('Date: {{D')
run4 = p2.add_run('ATE}}')

# Add paragraph with {{DESCRIPTION}} - longer split
p3 = doc.add_paragraph()
p3_text = 'Description: {{DESCRIPTION}}'
run5 = p3.add_run('Description: {{DESCRI')
run6 = p3.add_run('PTION}}')

# Add a table with placeholders
table = doc.add_table(rows=2, cols=2)
table.style = 'Light Grid Accent 1'

# Header row
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Field'
hdr_cells[1].text = 'Value'

# Data row with split placeholder
data_cells = table.rows[1].cells
data_cells[0].text = 'Department'
# Split placeholder in table cell
dept_para = data_cells[1].paragraphs[0]
dept_run1 = dept_para.add_run('{{DEPART')
dept_run2 = dept_para.add_run('MENT}}')

# Add another paragraph with {{LOCATION}}
p4 = doc.add_paragraph()
p4_text = 'Location: {{LOCATION}}'
run7 = p4.add_run('Location: {{LOCA')
run8 = p4.add_run('TION}}')

doc.save(data_dir / 'template.docx')
print(f"Created {data_dir / 'template.docx'}")

# ============================================================================
# 2. Create presentation.pptx with placeholder shapes
# ============================================================================
prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(7.5)

# Slide 1: Title and content
slide1 = prs.slides.add_slide(prs.slide_layouts[5])  # Blank layout

# Add title shape with placeholder
title_box = slide1.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
title_frame = title_box.text_frame
title_frame.text = 'Employee: {{NAME}}'
title_para = title_frame.paragraphs[0]
title_para.font.size = PptPt(44)
title_para.font.bold = True

# Add content shape with {{DATE}}
content_box = slide1.shapes.add_textbox(Inches(0.5), Inches(1.8), Inches(9), Inches(1))
content_frame = content_box.text_frame
content_frame.text = 'Date: {{DATE}}'
content_para = content_frame.paragraphs[0]
content_para.font.size = PptPt(24)

# Add description shape with {{DESCRIPTION}}
desc_box = slide1.shapes.add_textbox(Inches(0.5), Inches(3), Inches(9), Inches(2))
desc_frame = desc_box.text_frame
desc_frame.word_wrap = True
desc_frame.text = 'Description: {{DESCRIPTION}}'
desc_para = desc_frame.paragraphs[0]
desc_para.font.size = PptPt(18)

# Slide 2: Additional placeholders
slide2 = prs.slides.add_slide(prs.slide_layouts[5])

# Department
dept_box = slide2.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(1))
dept_frame = dept_box.text_frame
dept_frame.text = 'Department: {{DEPARTMENT}}'
dept_para = dept_frame.paragraphs[0]
dept_para.font.size = PptPt(28)

# Location
loc_box = slide2.shapes.add_textbox(Inches(0.5), Inches(2), Inches(9), Inches(1))
loc_frame = loc_box.text_frame
loc_frame.text = 'Location: {{LOCATION}}'
loc_para = loc_frame.paragraphs[0]
loc_para.font.size = PptPt(28)

prs.save(data_dir / 'presentation.pptx')
print(f"Created {data_dir / 'presentation.pptx'}")

print("\nTest data generation complete.")


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
