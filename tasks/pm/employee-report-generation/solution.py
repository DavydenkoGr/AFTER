from pathlib import Path
import re
import io
from openpyxl import load_workbook
from docx import Document
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas as rl_canvas
import fitz

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'environment' / 'data'

# ── 1. Read employee data from Excel ─────────────────────────────────────────
wb = load_workbook(DATA / 'employee_roster.xlsx', data_only=True)
ws = wb['Employees']

employees = []
for row in ws.iter_rows(min_row=2, values_only=True):
    name, department, salary, hire_date = row[0], row[1], row[2], row[3]
    if name is None:
        continue
    employees.append({
        'name': str(name),
        'department': str(department),
        'salary': salary,
        'hire_date': str(hire_date),
    })

# ── 2. Placeholder replacement helper ────────────────────────────────────────
def replace_in_paragraph(para, data):
    """Replace {{KEY}} placeholders in a paragraph, handling split runs."""
    full_text = para.text
    pattern = r'\{\{([A-Z_]+)\}\}'
    if not re.search(pattern, full_text):
        return
    new_text = full_text
    for match in re.finditer(pattern, full_text):
        key = match.group(1)
        placeholder = match.group(0)
        if key in data:
            new_text = new_text.replace(placeholder, str(data[key]))
    if new_text != full_text and para.runs:
        para.runs[0].text = new_text
        for run in para.runs[1:]:
            run.text = ''

def fill_template(template_path, data):
    """Fill a Word template with data dict, return filled Document."""
    doc = Document(str(template_path))

    def process_table(table):
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    replace_in_paragraph(para, data)
                for nested in cell.tables:
                    process_table(nested)

    for para in doc.paragraphs:
        replace_in_paragraph(para, data)

    for table in doc.tables:
        process_table(table)

    for section in doc.sections:
        for para in section.header.paragraphs:
            replace_in_paragraph(para, data)
        for para in section.footer.paragraphs:
            replace_in_paragraph(para, data)

    return doc

def generate_pdf_bytes(emp):
    """Generate a PDF in memory for the employee using reportlab."""
    buf = io.BytesIO()
    c = rl_canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    y = height - 80

    c.setFont('Helvetica-Bold', 18)
    c.drawString(60, y, 'Employee Report')
    y -= 50

    c.setFont('Helvetica', 13)
    fields = [
        ('Employee Name', emp['name']),
        ('Department', emp['department']),
        ('Salary', str(emp['salary'])),
        ('Hire Date', emp['hire_date']),
    ]
    for label, value in fields:
        c.drawString(60, y, f'{label}: {value}')
        y -= 30

    y -= 20
    c.setFont('Helvetica-Oblique', 11)
    c.drawString(60, y, 'This report is confidential and for internal use only.')

    c.save()
    buf.seek(0)
    return buf.read()

def redact_pdf(pdf_bytes, needles):
    """Apply true PyMuPDF redaction for each needle string. Returns redacted bytes."""
    doc = fitz.open(stream=pdf_bytes, filetype='pdf')
    for page in doc:
        for needle in needles:
            if not needle:
                continue
            rects = page.search_for(needle)
            for rect in rects:
                page.add_redact_annot(rect, fill=(0, 0, 0))
        page.apply_redactions()
    doc.set_metadata({})
    out_buf = io.BytesIO()
    doc.save(out_buf, garbage=4, deflate=True)
    out_buf.seek(0)
    return out_buf.read()

# ── 5. Process each employee ──────────────────────────────────────────────────
summary_lines = []

for emp in employees:
    safe_name = emp['name'].replace(' ', '_')

    # 5a. Fill Word template
    data = {
        'EMPLOYEE_NAME': emp['name'],
        'DEPARTMENT': emp['department'],
        'SALARY': emp['salary'],
        'HIRE_DATE': emp['hire_date'],
    }
    filled_doc = fill_template(DATA / 'report_template.docx', data)
    docx_path = f'{safe_name}_report.docx'
    filled_doc.save(docx_path)

    # 5b. Generate PDF
    pdf_bytes = generate_pdf_bytes(emp)

    # 5c. Redact salary and full name from PDF
    salary_str = str(emp['salary'])
    # Also try integer form if salary is a float like 95000.0
    needles = [emp['name'], salary_str]
    try:
        int_salary = int(float(salary_str))
        if str(int_salary) != salary_str:
            needles.append(str(int_salary))
    except (ValueError, TypeError):
        pass

    redacted_bytes = redact_pdf(pdf_bytes, needles)
    pdf_path = f'{safe_name}_report.pdf'
    with open(pdf_path, 'wb') as f:
        f.write(redacted_bytes)

    # 5d. Summary line
    summary_lines.append(f"{emp['name']}|{emp['department']}|{emp['salary']}|{emp['hire_date']}")

# ── 6. Write summary.txt ─────────────────────────────────────────────────────
with open('summary.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(summary_lines) + '\n')

print(f'Processed {len(employees)} employees.')
print('Outputs: Word docs, PDFs, summary.txt')
