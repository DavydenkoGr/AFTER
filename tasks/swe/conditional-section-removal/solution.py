from docx import Document
from lxml import etree


def apply_conditional_sections(doc_path, flags, output_path):
    """Process conditional {{IF_X}}...{{END_IF_X}} blocks in a Word document.

    For each feature name in flags:
    - True: remove the marker paragraphs, keep content paragraphs.
    - False: remove marker paragraphs AND all content paragraphs between them.
    """
    doc = Document(doc_path)
    body = doc.element.body

    # Collect all paragraphs in order from the document body
    # We work with the XML elements directly for safe removal
    paragraphs = doc.paragraphs

    for feature_name, should_include in flags.items():
        start_marker = '{{IF_' + feature_name + '}}'
        end_marker = '{{END_IF_' + feature_name + '}}'

        # Find marker paragraph indices
        # Re-fetch paragraphs each iteration since we may have modified the doc
        paragraphs = doc.paragraphs

        start_idx = None
        end_idx = None

        for i, para in enumerate(paragraphs):
            text = para.text.strip()
            if text == start_marker:
                start_idx = i
            elif text == end_marker and start_idx is not None:
                end_idx = i
                break

        if start_idx is None or end_idx is None:
            # Markers not found, skip
            continue

        # Collect paragraph XML elements to remove
        paras_to_remove = []

        if should_include:
            # Remove only the marker paragraphs
            paras_to_remove.append(paragraphs[start_idx]._element)
            paras_to_remove.append(paragraphs[end_idx]._element)
        else:
            # Remove all paragraphs from start_idx to end_idx inclusive
            for i in range(start_idx, end_idx + 1):
                paras_to_remove.append(paragraphs[i]._element)

        # Remove at XML level
        for elem in paras_to_remove:
            parent = elem.getparent()
            if parent is not None:
                parent.remove(elem)

    doc.save(output_path)


if __name__ == '__main__':
    # Test case 1: FEATUREX=True, FEATUREY=False, FEATUREZ=True
    apply_conditional_sections(
        '../environment/data/template.docx',
        {'FEATUREX': True, 'FEATUREY': False, 'FEATUREZ': True},
        'output_true.docx'
    )
    print('Created: output_true.docx')

    # Test case 2: FEATUREX=False, FEATUREY=True, FEATUREZ=False
    apply_conditional_sections(
        '../environment/data/template.docx',
        {'FEATUREX': False, 'FEATUREY': True, 'FEATUREZ': False},
        'output_false.docx'
    )
    print('Created: output_false.docx')

    # Test case 3: all True
    apply_conditional_sections(
        '../environment/data/template.docx',
        {'FEATUREX': True, 'FEATUREY': True, 'FEATUREZ': True},
        'output_all_true.docx'
    )
    print('Created: output_all_true.docx')

    # Test case 4: all False
    apply_conditional_sections(
        '../environment/data/template.docx',
        {'FEATUREX': False, 'FEATUREY': False, 'FEATUREZ': False},
        'output_all_false.docx'
    )
    print('Created: output_all_false.docx')
