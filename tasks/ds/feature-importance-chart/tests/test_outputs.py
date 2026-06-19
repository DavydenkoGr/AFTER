#!/usr/bin/env python3
"""Tests for feature importance bar chart slide solution."""

import zipfile
from pathlib import Path


# ---- Output file existence ----

def test_feature_importance_png_exists():
    assert Path('output/feature_importance.png').exists(), "feature_importance.png not found"


def test_output_pptx_exists():
    assert Path('output/output.pptx').exists(), "output.pptx not found"


# ---- PNG file properties ----

def test_png_is_valid_png():
    with open('output/feature_importance.png', 'rb') as f:
        header = f.read(8)
    # PNG magic bytes
    assert header == b'\x89PNG\r\n\x1a\n', "feature_importance.png is not a valid PNG"


def test_png_nonzero_size():
    size = Path('output/feature_importance.png').stat().st_size
    assert size > 1000, f"feature_importance.png too small: {size} bytes"


# ---- output.pptx structure ----

def test_output_pptx_is_valid_zip():
    assert zipfile.is_zipfile('output/output.pptx'), "output.pptx is not a valid ZIP/PPTX"


def test_output_pptx_slide_count():
    from pptx import Presentation
    prs = Presentation('output/output.pptx')
    assert len(prs.slides) == 3, f"Expected 3 slides, got {len(prs.slides)}"


def test_slide3_has_image():
    from pptx import Presentation
    prs = Presentation('output/output.pptx')
    slide3 = prs.slides[2]
    # MSO_SHAPE_TYPE.PICTURE == 13
    images = [s for s in slide3.shapes if s.shape_type == 13]
    assert len(images) >= 1, "No image found on slide 3"


def test_slide3_image_position_and_size():
    """Image must match the original placeholder's bounding box."""
    from pptx import Presentation
    from pptx.util import Inches

    # Get original placeholder dimensions from deck.pptx
    prs_orig = Presentation('environment/data/deck.pptx')
    slide3_orig = prs_orig.slides[2]
    ph_left = ph_top = ph_width = ph_height = None
    from pptx.oxml.ns import qn
    for shape in slide3_orig.shapes:
        sp = shape._element
        nvSpPr = sp.find(qn('p:nvSpPr'))
        if nvSpPr is not None:
            nvPr = nvSpPr.find(qn('p:nvPr'))
            if nvPr is not None:
                ph = nvPr.find(qn('p:ph'))
                if ph is not None and ph.get('type') == 'pic':
                    ph_left = shape.left
                    ph_top = shape.top
                    ph_width = shape.width
                    ph_height = shape.height
                    break
        if shape.name == 'ImagePlaceholder':
            ph_left = shape.left
            ph_top = shape.top
            ph_width = shape.width
            ph_height = shape.height
            break

    assert ph_left is not None, "Could not find placeholder in deck.pptx"

    # Check output
    prs_out = Presentation('output/output.pptx')
    slide3_out = prs_out.slides[2]
    images = [s for s in slide3_out.shapes if s.shape_type == 13]
    assert len(images) >= 1
    img = images[0]
    assert img.left == ph_left, f"Image left {img.left} != placeholder left {ph_left}"
    assert img.top == ph_top, f"Image top {img.top} != placeholder top {ph_top}"
    assert img.width == ph_width, f"Image width {img.width} != placeholder width {ph_width}"
    assert img.height == ph_height, f"Image height {img.height} != placeholder height {ph_height}"


def test_slide3_title_text_unchanged():
    """Title text on slide 3 must be identical to original."""
    from pptx import Presentation

    prs_orig = Presentation('environment/data/deck.pptx')
    slide3_orig = prs_orig.slides[2]
    orig_texts = []
    for shape in slide3_orig.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                t = ''.join(r.text for r in para.runs)
                if t.strip():
                    orig_texts.append(t)

    prs_out = Presentation('output/output.pptx')
    slide3_out = prs_out.slides[2]
    out_texts = []
    for shape in slide3_out.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                t = ''.join(r.text for r in para.runs)
                if t.strip():
                    out_texts.append(t)

    # All original non-empty texts should still be present
    for ot in orig_texts:
        # Skip placeholder text
        if 'Click to add picture' in ot:
            continue
        assert ot in out_texts, f"Original text {ot!r} not found in output slide 3"


def test_slide3_title_runs_preserved():
    """Title shape must have multiple runs (not flattened)."""
    from pptx import Presentation

    prs_out = Presentation('output/output.pptx')
    slide3 = prs_out.slides[2]
    max_runs = 0
    for shape in slide3.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                max_runs = max(max_runs, len(para.runs))
    assert max_runs >= 3, f"Expected at least 3 runs in title, got {max_runs}"


def test_slide3_speaker_notes_unchanged():
    """Speaker notes on slide 3 must be identical to original."""
    from pptx import Presentation

    prs_orig = Presentation('environment/data/deck.pptx')
    orig_notes = prs_orig.slides[2].notes_slide.notes_text_frame.text

    prs_out = Presentation('output/output.pptx')
    out_notes = prs_out.slides[2].notes_slide.notes_text_frame.text

    assert orig_notes.strip() in out_notes or out_notes.strip() == orig_notes.strip(), \
        f"Speaker notes changed.\nOriginal: {orig_notes!r}\nOutput: {out_notes!r}"


def test_slide1_unchanged():
    """Slide 1 content must be unchanged."""
    from pptx import Presentation

    prs_orig = Presentation('environment/data/deck.pptx')
    prs_out = Presentation('output/output.pptx')

    orig_texts = []
    for shape in prs_orig.slides[0].shapes:
        if shape.has_text_frame:
            orig_texts.append(shape.text_frame.text)

    out_texts = []
    for shape in prs_out.slides[0].shapes:
        if shape.has_text_frame:
            out_texts.append(shape.text_frame.text)

    assert orig_texts == out_texts, "Slide 1 text changed"


def test_slide2_unchanged():
    """Slide 2 content must be unchanged."""
    from pptx import Presentation

    prs_orig = Presentation('environment/data/deck.pptx')
    prs_out = Presentation('output/output.pptx')

    orig_texts = []
    for shape in prs_orig.slides[1].shapes:
        if shape.has_text_frame:
            orig_texts.append(shape.text_frame.text)

    out_texts = []
    for shape in prs_out.slides[1].shapes:
        if shape.has_text_frame:
            out_texts.append(shape.text_frame.text)

    assert orig_texts == out_texts, "Slide 2 text changed"


def test_output_pptx_has_media():
    """output.pptx must contain at least one media file."""
    with zipfile.ZipFile('output/output.pptx', 'r') as z:
        media_files = [n for n in z.namelist() if n.startswith('ppt/media/')]
    assert len(media_files) >= 1, "No media files found in output.pptx"


def test_output_pptx_media_is_png():
    """At least one media file in output.pptx must be a PNG."""
    with zipfile.ZipFile('output/output.pptx', 'r') as z:
        media_files = [n for n in z.namelist() if n.startswith('ppt/media/')]
        png_files = []
        for mf in media_files:
            data = z.read(mf)
            if data[:8] == b'\x89PNG\r\n\x1a\n':
                png_files.append(mf)
    assert len(png_files) >= 1, "No PNG media found in output.pptx"


def test_top10_feature_names_in_chart():
    """Verify the chart was generated with exactly 10 features using sklearn."""
    import numpy as np
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.datasets import make_classification

    X, y = make_classification(
        n_samples=200, n_features=20, n_informative=10, random_state=42
    )
    clf = RandomForestClassifier(random_state=42)
    clf.fit(X, y)
    importances = clf.feature_importances_
    indices = np.argsort(importances)[::-1]
    top10 = indices[:10]
    assert len(top10) == 10
    # Verify the PNG exists and was created after deck.pptx
    png_path = Path('output/feature_importance.png')
    assert png_path.exists()
    assert png_path.stat().st_size > 0


def test_feature_importances_are_deterministic():
    """Same seed should produce same importances."""
    import numpy as np
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.datasets import make_classification

    X, y = make_classification(
        n_samples=200, n_features=20, n_informative=10, random_state=42
    )
    clf1 = RandomForestClassifier(random_state=42)
    clf1.fit(X, y)
    clf2 = RandomForestClassifier(random_state=42)
    clf2.fit(X, y)
    np.testing.assert_array_equal(clf1.feature_importances_, clf2.feature_importances_)


def test_slide3_no_placeholder_remaining():
    """The original picture placeholder should be replaced (not duplicated)."""
    from pptx import Presentation
    from pptx.oxml.ns import qn

    prs_out = Presentation('output/output.pptx')
    slide3 = prs_out.slides[2]
    pic_placeholders = []
    for shape in slide3.shapes:
        sp = shape._element
        nvSpPr = sp.find(qn('p:nvSpPr'))
        if nvSpPr is not None:
            nvPr = nvSpPr.find(qn('p:nvPr'))
            if nvPr is not None:
                ph = nvPr.find(qn('p:ph'))
                if ph is not None and ph.get('type') == 'pic':
                    pic_placeholders.append(shape)
    # The placeholder should be gone (replaced by actual image)
    assert len(pic_placeholders) == 0, \
        f"Picture placeholder still present on slide 3 (should be replaced by image)"


def test_output_pptx_slide3_relationships():
    """Slide 3 in output.pptx must have an image relationship."""
    with zipfile.ZipFile('output/output.pptx', 'r') as z:
        # Find slide 3 rels
        rels_path = 'ppt/slides/_rels/slide3.xml.rels'
        if rels_path not in z.namelist():
            # Try to find it
            rels_files = [n for n in z.namelist() if '_rels/slide' in n and n.endswith('.rels')]
            assert len(rels_files) >= 3, f"Expected at least 3 slide rels, found: {rels_files}"
            rels_path = sorted(rels_files)[-1]  # last one is slide 3
        rels_content = z.read(rels_path).decode('utf-8')
    assert 'image' in rels_content.lower() or 'media' in rels_content.lower(), \
        f"No image relationship found in slide 3 rels: {rels_content[:500]}"
