import os
from docx import Document


def get_paragraphs(path):
    doc = Document(path)
    return [p.text for p in doc.paragraphs]


# ── output_true.docx: FEATUREX=True, FEATUREY=False, FEATUREZ=True ──────────

class TestOutputTrue:
    def test_file_exists(self):
        assert os.path.exists('output/output_true.docx')

    def test_intro_present(self):
        texts = get_paragraphs('output/output_true.docx')
        assert any('Introduction paragraph always visible.' in t for t in texts)

    def test_middle_present(self):
        texts = get_paragraphs('output/output_true.docx')
        assert any('Middle paragraph always visible.' in t for t in texts)

    def test_closing_present(self):
        texts = get_paragraphs('output/output_true.docx')
        assert any('Closing paragraph always visible.' in t for t in texts)

    def test_featurex_content_kept(self):
        texts = get_paragraphs('output/output_true.docx')
        assert any('Feature X content line 1.' in t for t in texts)
        assert any('Feature X content line 2.' in t for t in texts)

    def test_featurex_markers_removed(self):
        texts = get_paragraphs('output/output_true.docx')
        assert not any('{{IF_FEATUREX}}' in t for t in texts)
        assert not any('{{END_IF_FEATUREX}}' in t for t in texts)

    def test_featurey_content_removed(self):
        texts = get_paragraphs('output/output_true.docx')
        assert not any('Feature Y content' in t for t in texts)

    def test_featurey_markers_removed(self):
        texts = get_paragraphs('output/output_true.docx')
        assert not any('IF_FEATUREY' in t for t in texts)

    def test_featurez_content_kept(self):
        texts = get_paragraphs('output/output_true.docx')
        assert any('Feature Z content only line.' in t for t in texts)

    def test_featurez_markers_removed(self):
        texts = get_paragraphs('output/output_true.docx')
        assert not any('{{IF_FEATUREZ}}' in t for t in texts)
        assert not any('{{END_IF_FEATUREZ}}' in t for t in texts)

    def test_no_empty_marker_paragraphs(self):
        """Marker paragraphs must be fully removed, not just emptied."""
        texts = get_paragraphs('output/output_true.docx')
        # No paragraph should contain any IF_ or END_IF_ marker
        assert not any('IF_FEATURE' in t for t in texts)


# ── output_false.docx: FEATUREX=False, FEATUREY=True, FEATUREZ=False ────────

class TestOutputFalse:
    def test_file_exists(self):
        assert os.path.exists('output/output_false.docx')

    def test_intro_present(self):
        texts = get_paragraphs('output/output_false.docx')
        assert any('Introduction paragraph always visible.' in t for t in texts)

    def test_featurex_content_removed(self):
        texts = get_paragraphs('output/output_false.docx')
        assert not any('Feature X content' in t for t in texts)

    def test_featurex_markers_removed(self):
        texts = get_paragraphs('output/output_false.docx')
        assert not any('IF_FEATUREX' in t for t in texts)

    def test_featurey_content_kept(self):
        texts = get_paragraphs('output/output_false.docx')
        assert any('Feature Y content line 1.' in t for t in texts)
        assert any('Feature Y content line 2.' in t for t in texts)
        assert any('Feature Y content line 3.' in t for t in texts)

    def test_featurey_markers_removed(self):
        texts = get_paragraphs('output/output_false.docx')
        assert not any('{{IF_FEATUREY}}' in t for t in texts)
        assert not any('{{END_IF_FEATUREY}}' in t for t in texts)

    def test_featurez_content_removed(self):
        texts = get_paragraphs('output/output_false.docx')
        assert not any('Feature Z content' in t for t in texts)

    def test_featurez_markers_removed(self):
        texts = get_paragraphs('output/output_false.docx')
        assert not any('IF_FEATUREZ' in t for t in texts)

    def test_always_visible_paragraphs_intact(self):
        texts = get_paragraphs('output/output_false.docx')
        assert any('Another always visible paragraph.' in t for t in texts)
        assert any('Closing paragraph always visible.' in t for t in texts)


# ── output_all_true.docx ─────────────────────────────────────────────────────

class TestOutputAllTrue:
    def test_file_exists(self):
        assert os.path.exists('output/output_all_true.docx')

    def test_all_content_present(self):
        texts = get_paragraphs('output/output_all_true.docx')
        assert any('Feature X content line 1.' in t for t in texts)
        assert any('Feature Y content line 1.' in t for t in texts)
        assert any('Feature Z content only line.' in t for t in texts)

    def test_no_markers_present(self):
        texts = get_paragraphs('output/output_all_true.docx')
        assert not any('IF_FEATURE' in t for t in texts)

    def test_always_visible_present(self):
        texts = get_paragraphs('output/output_all_true.docx')
        assert any('Introduction paragraph always visible.' in t for t in texts)
        assert any('Middle paragraph always visible.' in t for t in texts)
        assert any('Closing paragraph always visible.' in t for t in texts)

    def test_paragraph_count_reasonable(self):
        """All content kept: intro + 2 featureX + middle + 3 featureY + another + 1 featureZ + closing = 10"""
        texts = [t for t in get_paragraphs('output/output_all_true.docx') if t.strip()]
        assert len(texts) == 10


# ── output_all_false.docx ────────────────────────────────────────────────────

class TestOutputAllFalse:
    def test_file_exists(self):
        assert os.path.exists('output/output_all_false.docx')

    def test_no_feature_content(self):
        texts = get_paragraphs('output/output_all_false.docx')
        assert not any('Feature X' in t for t in texts)
        assert not any('Feature Y' in t for t in texts)
        assert not any('Feature Z' in t for t in texts)

    def test_no_markers_present(self):
        texts = get_paragraphs('output/output_all_false.docx')
        assert not any('IF_FEATURE' in t for t in texts)

    def test_always_visible_present(self):
        texts = get_paragraphs('output/output_all_false.docx')
        assert any('Introduction paragraph always visible.' in t for t in texts)
        assert any('Middle paragraph always visible.' in t for t in texts)
        assert any('Another always visible paragraph.' in t for t in texts)
        assert any('Closing paragraph always visible.' in t for t in texts)

    def test_paragraph_count_exact(self):
        """Only always-visible paragraphs remain: intro + middle + another + closing = 4"""
        texts = [t for t in get_paragraphs('output/output_all_false.docx') if t.strip()]
        assert len(texts) == 4

    def test_paragraphs_are_truly_removed(self):
        """Verify paragraphs are removed at XML level, not just emptied."""
        doc = Document('output/output_all_false.docx')
        # Count non-empty paragraphs
        non_empty = [p for p in doc.paragraphs if p.text.strip()]
        assert len(non_empty) == 4
        # Also verify total paragraph count is small (no empty ghost paragraphs from markers)
        # Template had 15 paragraphs total; all_false should have at most 6 (4 content + possible blank)
        assert len(doc.paragraphs) <= 6


# ── Cross-document ordering check ────────────────────────────────────────────

class TestOrdering:
    def test_output_true_order(self):
        """Paragraphs should appear in document order."""
        texts = [t for t in get_paragraphs('output/output_true.docx') if t.strip()]
        intro_idx = next(i for i, t in enumerate(texts) if 'Introduction' in t)
        middle_idx = next(i for i, t in enumerate(texts) if 'Middle' in t)
        closing_idx = next(i for i, t in enumerate(texts) if 'Closing' in t)
        assert intro_idx < middle_idx < closing_idx

    def test_output_true_featurex_before_middle(self):
        texts = [t for t in get_paragraphs('output/output_true.docx') if t.strip()]
        fx_idx = next(i for i, t in enumerate(texts) if 'Feature X' in t)
        middle_idx = next(i for i, t in enumerate(texts) if 'Middle' in t)
        assert fx_idx < middle_idx

    def test_output_false_featurey_after_middle(self):
        texts = [t for t in get_paragraphs('output/output_false.docx') if t.strip()]
        fy_idx = next(i for i, t in enumerate(texts) if 'Feature Y' in t)
        middle_idx = next(i for i, t in enumerate(texts) if 'Middle' in t)
        assert fy_idx > middle_idx
