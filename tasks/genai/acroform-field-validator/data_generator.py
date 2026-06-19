#!/usr/bin/env python3
"""v3 data generator.

If this task ships real input fixtures, they are written below before the
guard block. Self-generating tasks have no LLM body — the guard then
writes a sentinel marker so environment/data/ is non-empty for
validate_task.sh.
"""

#!/usr/bin/env python3
import json
from pathlib import Path
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject, ArrayObject, NameObject, TextStringObject, NumberObject

# Create environment/data directory
data_dir = Path('environment/data')
data_dir.mkdir(parents=True, exist_ok=True)

# Create a simple PDF form with AcroForm fields
writer = PdfWriter()
writer.add_blank_page(width=612, height=792)

# Get the page
page = writer.pages[0]

acro_form = DictionaryObject()
acro_form[NameObject("/Fields")] = ArrayObject()
writer._root_object[NameObject("/AcroForm")] = acro_form

fields_array = acro_form[NameObject("/Fields")]
page[NameObject("/Annots")] = ArrayObject()

# Helper function to create a text field
def create_text_field(name, rect):
    field = DictionaryObject()
    field[NameObject("/Type")] = NameObject("/Annot")
    field[NameObject("/Subtype")] = NameObject("/Widget")
    field[NameObject("/FT")] = NameObject("/Tx")
    field[NameObject("/T")] = TextStringObject(name)
    field[NameObject("/Rect")] = ArrayObject([NumberObject(x) for x in rect])
    field[NameObject("/P")] = page.indirect_reference
    field[NameObject("/Ff")] = NumberObject(0)
    return field

# Helper function to create a checkbox field
def create_checkbox_field(name, rect):
    field = DictionaryObject()
    field[NameObject("/Type")] = NameObject("/Annot")
    field[NameObject("/Subtype")] = NameObject("/Widget")
    field[NameObject("/FT")] = NameObject("/Btn")
    field[NameObject("/T")] = TextStringObject(name)
    field[NameObject("/Rect")] = ArrayObject([NumberObject(x) for x in rect])
    field[NameObject("/P")] = page.indirect_reference
    field[NameObject("/Ff")] = NumberObject(0)
    return field

# Helper function to create a choice field
def create_choice_field(name, rect, options):
    field = DictionaryObject()
    field[NameObject("/Type")] = NameObject("/Annot")
    field[NameObject("/Subtype")] = NameObject("/Widget")
    field[NameObject("/FT")] = NameObject("/Ch")
    field[NameObject("/T")] = TextStringObject(name)
    field[NameObject("/Rect")] = ArrayObject([NumberObject(x) for x in rect])
    field[NameObject("/P")] = page.indirect_reference
    field[NameObject("/Ff")] = NumberObject(0)
    field[NameObject("/Opt")] = ArrayObject([TextStringObject(opt) for opt in options])
    return field

# Add form fields
full_name_field = create_text_field("full_name", (100, 700, 400, 720))
full_name_field[NameObject("/Ff")] = NumberObject(2)  # Set required flag (bit 1)

email_field = create_text_field("email", (100, 650, 400, 670))

agree_terms_field = create_checkbox_field("agree_terms", (100, 600, 120, 620))

country_field = create_choice_field("country", (100, 550, 300, 570), ["USA", "Canada", "UK"])

for field in [full_name_field, email_field, agree_terms_field, country_field]:
    field_ref = writer._add_object(field)
    fields_array.append(field_ref)
    page[NameObject("/Annots")].append(field_ref)

# Write the PDF
with open(data_dir / 'form-template.pdf', 'wb') as f:
    writer.write(f)

print(f"Created {data_dir / 'form-template.pdf'}")


# === v3 guard: ensure environment/data/ is non-empty ===
from pathlib import Path as _SBPath
_sb_data_dir = _SBPath(__file__).parent / "environment" / "data"
_sb_data_dir.mkdir(parents=True, exist_ok=True)
if not any(_sb_data_dir.iterdir()):
    (_sb_data_dir / "_self_generating.md").write_text(
        "# Self-generating task\n\n"
        "solution.py creates inputs at runtime.\n"
    )
