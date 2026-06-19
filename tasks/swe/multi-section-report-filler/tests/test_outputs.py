import os
from docx import Document


def get_output_doc():
    return Document('output/output.docx')


# --- Basic existence and structure tests ---

def test_output_file_exists():
    assert os.path.exists('output/output.docx'), "output.docx was not created"


def test_output_is_valid_docx():
    doc = get_output_doc()
    assert doc is not None


def test_output_has_three_sections():
    doc = get_output_doc()
    assert len(doc.sections) == 3, f"Expected 3 sections, got {len(doc.sections)}"


# --- Section 1 header tests ---

def test_section1_header_contains_introduction():
    doc = get_output_doc()
    section = doc.sections[0]
    header_text = ' '.join(p.text for p in section.header.paragraphs)
    assert 'Introduction' in header_text, f"Section 1 header missing 'Introduction': '{header_text}'"


def test_section1_header_contains_research():
    doc = get_output_doc()
    section = doc.sections[0]
    header_text = ' '.join(p.text for p in section.header.paragraphs)
    assert 'Research' in header_text, f"Section 1 header missing 'Research': '{header_text}'"


def test_section1_header_full_text():
    doc = get_output_doc()
    section = doc.sections[0]
    header_text = ' '.join(p.text for p in section.header.paragraphs).strip()
    assert 'Introduction - Research' in header_text, f"Section 1 header wrong: '{header_text}'"


# --- Section 1 footer tests ---

def test_section1_footer_contains_alice():
    doc = get_output_doc()
    section = doc.sections[0]
    footer_text = ' '.join(p.text for p in section.footer.paragraphs)
    assert 'Alice' in footer_text, f"Section 1 footer missing 'Alice': '{footer_text}'"


def test_section1_footer_full_text():
    doc = get_output_doc()
    section = doc.sections[0]
    footer_text = ' '.join(p.text for p in section.footer.paragraphs).strip()
    assert 'Author: Alice' in footer_text, f"Section 1 footer wrong: '{footer_text}'"


# --- Section 2 header tests ---

def test_section2_header_contains_methodology():
    doc = get_output_doc()
    section = doc.sections[1]
    header_text = ' '.join(p.text for p in section.header.paragraphs)
    assert 'Methodology' in header_text, f"Section 2 header missing 'Methodology': '{header_text}'"


def test_section2_header_contains_engineering():
    doc = get_output_doc()
    section = doc.sections[1]
    header_text = ' '.join(p.text for p in section.header.paragraphs)
    assert 'Engineering' in header_text, f"Section 2 header missing 'Engineering': '{header_text}'"


def test_section2_header_full_text():
    doc = get_output_doc()
    section = doc.sections[1]
    header_text = ' '.join(p.text for p in section.header.paragraphs).strip()
    assert 'Methodology - Engineering' in header_text, f"Section 2 header wrong: '{header_text}'"


# --- Section 2 footer tests ---

def test_section2_footer_contains_bob():
    doc = get_output_doc()
    section = doc.sections[1]
    footer_text = ' '.join(p.text for p in section.footer.paragraphs)
    assert 'Bob' in footer_text, f"Section 2 footer missing 'Bob': '{footer_text}'"


def test_section2_footer_full_text():
    doc = get_output_doc()
    section = doc.sections[1]
    footer_text = ' '.join(p.text for p in section.footer.paragraphs).strip()
    assert 'Author: Bob' in footer_text, f"Section 2 footer wrong: '{footer_text}'"


# --- Section 3 header tests ---

def test_section3_header_contains_results():
    doc = get_output_doc()
    section = doc.sections[2]
    header_text = ' '.join(p.text for p in section.header.paragraphs)
    assert 'Results' in header_text, f"Section 3 header missing 'Results': '{header_text}'"


def test_section3_header_contains_analytics():
    doc = get_output_doc()
    section = doc.sections[2]
    header_text = ' '.join(p.text for p in section.header.paragraphs)
    assert 'Analytics' in header_text, f"Section 3 header missing 'Analytics': '{header_text}'"


def test_section3_header_full_text():
    doc = get_output_doc()
    section = doc.sections[2]
    header_text = ' '.join(p.text for p in section.header.paragraphs).strip()
    assert 'Results - Analytics' in header_text, f"Section 3 header wrong: '{header_text}'"


# --- Section 3 footer tests ---

def test_section3_footer_contains_carol():
    doc = get_output_doc()
    section = doc.sections[2]
    footer_text = ' '.join(p.text for p in section.footer.paragraphs)
    assert 'Carol' in footer_text, f"Section 3 footer missing 'Carol': '{footer_text}'"


def test_section3_footer_full_text():
    doc = get_output_doc()
    section = doc.sections[2]
    footer_text = ' '.join(p.text for p in section.footer.paragraphs).strip()
    assert 'Author: Carol' in footer_text, f"Section 3 footer wrong: '{footer_text}'"


# --- No leftover placeholders ---

def test_no_leftover_placeholders_in_headers():
    doc = get_output_doc()
    for i, section in enumerate(doc.sections):
        for para in section.header.paragraphs:
            assert '{{' not in para.text, (
                f"Section {i+1} header still has placeholder: '{para.text}'"
            )


def test_no_leftover_placeholders_in_footers():
    doc = get_output_doc()
    for i, section in enumerate(doc.sections):
        for para in section.footer.paragraphs:
            assert '{{' not in para.text, (
                f"Section {i+1} footer still has placeholder: '{para.text}'"
            )


# --- Cross-section independence: values don't bleed across sections ---

def test_section1_header_does_not_contain_methodology():
    doc = get_output_doc()
    header_text = ' '.join(p.text for p in doc.sections[0].header.paragraphs)
    assert 'Methodology' not in header_text, (
        f"Section 1 header should not contain 'Methodology': '{header_text}'"
    )


def test_section1_header_does_not_contain_results():
    doc = get_output_doc()
    header_text = ' '.join(p.text for p in doc.sections[0].header.paragraphs)
    assert 'Results' not in header_text, (
        f"Section 1 header should not contain 'Results': '{header_text}'"
    )


def test_section2_footer_does_not_contain_alice():
    doc = get_output_doc()
    footer_text = ' '.join(p.text for p in doc.sections[1].footer.paragraphs)
    assert 'Alice' not in footer_text, (
        f"Section 2 footer should not contain 'Alice': '{footer_text}'"
    )


def test_section3_footer_does_not_contain_bob():
    doc = get_output_doc()
    footer_text = ' '.join(p.text for p in doc.sections[2].footer.paragraphs)
    assert 'Bob' not in footer_text, (
        f"Section 3 footer should not contain 'Bob': '{footer_text}'"
    )
