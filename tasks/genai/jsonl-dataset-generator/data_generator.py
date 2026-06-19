#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

#!/usr/bin/env python3
import csv
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

# Create environment/data directory
data_dir = Path('environment/data')
data_dir.mkdir(parents=True, exist_ok=True)

# Create template.docx with placeholders
doc = Document()

# Add main document content
p1 = doc.add_paragraph()
p1.add_run('Candidate Information\n')
p1.alignment = WD_ALIGN_PARAGRAPH.CENTER

p2 = doc.add_paragraph()
p2.add_run('Name: ').bold = True
p2.add_run('{{CANDIDATE_NAME}}')

p3 = doc.add_paragraph()
p3.add_run('Position: ').bold = True
p3.add_run('{{POSITION}}')

p4 = doc.add_paragraph()
p4.add_run('Department: ').bold = True
p4.add_run('{{DEPARTMENT}}')

# Add a table with placeholders
table = doc.add_table(rows=3, cols=2)
table.style = 'Light Grid Accent 1'

# Header row
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Field'
hdr_cells[1].text = 'Value'

# Data rows with placeholders
table.rows[1].cells[0].text = 'Salary'
table.rows[1].cells[1].text = '{{SALARY}}'

table.rows[2].cells[0].text = 'Start Date'
table.rows[2].cells[1].text = '{{START_DATE}}'

# Add header with placeholder
section = doc.sections[0]
header_para = section.header.paragraphs[0]
header_para.text = 'Report for {{CANDIDATE_NAME}}'

# Add footer
footer_para = section.footer.paragraphs[0]
footer_para.text = 'Generated for {{DEPARTMENT}} Department'

# Save template
template_path = data_dir / 'template.docx'
doc.save(str(template_path))
print(f'Created {template_path}')

# Create data.csv
csv_path = data_dir / 'data.csv'
with open(csv_path, 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['CANDIDATE_NAME', 'POSITION', 'DEPARTMENT', 'SALARY', 'START_DATE'])
    writer.writerow(['John Doe', 'Senior Engineer', 'Engineering', '120000', '2024-01-15'])
    writer.writerow(['Jane Smith', 'Product Manager', 'Product', '110000', '2024-02-01'])
    writer.writerow(['Bob Johnson', 'Data Scientist', 'Analytics', '115000', '2024-01-20'])

print(f'Created {csv_path}')
print('Data generator completed successfully')


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
