import re
from docx import Document


def replace_in_paragraph(para, data):
    """Replace all {{KEY}} placeholders in a paragraph using data dict.
    Works at paragraph level to handle split runs.
    """
    full_text = para.text
    pattern = r'\{\{([A-Z_]+)\}\}'
    matches = re.findall(pattern, full_text)

    if not matches:
        return

    new_text = full_text
    for key in matches:
        placeholder = '{{' + key + '}}'
        if key in data:
            new_text = new_text.replace(placeholder, str(data[key]))

    if new_text != full_text:
        runs = para.runs
        if runs:
            runs[0].text = new_text
            for run in runs[1:]:
                run.text = ''
        else:
            para.add_run(new_text)


def fill_report(template_path, sections_data, output_path):
    """Fill placeholders in each section's header and footer independently.

    Args:
        template_path: Path to the input .docx template.
        sections_data: List of dicts, one per section, mapping placeholder keys to values.
        output_path: Path to save the filled .docx.
    """
    doc = Document(template_path)

    for i, section in enumerate(doc.sections):
        if i >= len(sections_data):
            break
        data = sections_data[i]

        # Process header paragraphs
        for para in section.header.paragraphs:
            replace_in_paragraph(para, data)

        # Process footer paragraphs
        for para in section.footer.paragraphs:
            replace_in_paragraph(para, data)

    doc.save(output_path)


if __name__ == '__main__':
    sections_data = [
        {"SECTION_TITLE": "Introduction", "PAGE_AUTHOR": "Alice", "DEPT": "Research"},
        {"SECTION_TITLE": "Methodology", "PAGE_AUTHOR": "Bob",   "DEPT": "Engineering"},
        {"SECTION_TITLE": "Results",     "PAGE_AUTHOR": "Carol", "DEPT": "Analytics"},
    ]

    fill_report('../environment/data/template.docx', sections_data, 'output.docx')
    print("Report filled and saved to output.docx")
