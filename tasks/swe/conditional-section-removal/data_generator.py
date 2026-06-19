#!/usr/bin/env python3
"""Generate template.docx with conditional block markers."""
from pathlib import Path
from docx import Document

_TASK_ROOT = Path(__file__).resolve().parent
_ENV_DATA = _TASK_ROOT / "environment" / "data"
_ENV_DATA.mkdir(parents=True, exist_ok=True)

def create_template():
    doc = Document()

    # Intro paragraph (always present)
    doc.add_paragraph('Introduction paragraph always visible.')

    # FEATUREX block
    doc.add_paragraph('{{IF_FEATUREX}}')
    doc.add_paragraph('Feature X content line 1.')
    doc.add_paragraph('Feature X content line 2.')
    doc.add_paragraph('{{END_IF_FEATUREX}}')

    # Middle paragraph (always present)
    doc.add_paragraph('Middle paragraph always visible.')

    # FEATUREY block
    doc.add_paragraph('{{IF_FEATUREY}}')
    doc.add_paragraph('Feature Y content line 1.')
    doc.add_paragraph('Feature Y content line 2.')
    doc.add_paragraph('Feature Y content line 3.')
    doc.add_paragraph('{{END_IF_FEATUREY}}')

    # Another always-present paragraph
    doc.add_paragraph('Another always visible paragraph.')

    # FEATUREZ block
    doc.add_paragraph('{{IF_FEATUREZ}}')
    doc.add_paragraph('Feature Z content only line.')
    doc.add_paragraph('{{END_IF_FEATUREZ}}')

    # Closing paragraph (always present)
    doc.add_paragraph('Closing paragraph always visible.')

    output_path = _ENV_DATA / 'template.docx'
    doc.save(str(output_path))
    print(f'Created: {output_path}')

if __name__ == '__main__':
    create_template()
