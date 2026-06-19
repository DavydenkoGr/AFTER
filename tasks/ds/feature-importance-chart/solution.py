#!/usr/bin/env python3
"""Feature Importance Bar Chart Slide solution."""

import io
import copy
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.datasets import make_classification
from pptx import Presentation
from pptx.util import Inches, Emu
from pptx.oxml.ns import qn
from lxml import etree


def train_and_get_importances():
    """Train RandomForest and return top-10 (feature_name, importance) pairs."""
    X, y = make_classification(
        n_samples=200,
        n_features=20,
        n_informative=10,
        random_state=42
    )
    feature_names = [f"feature_{i}" for i in range(20)]
    clf = RandomForestClassifier(random_state=42)
    clf.fit(X, y)
    importances = clf.feature_importances_
    # Sort descending
    indices = np.argsort(importances)[::-1]
    top10_names = [feature_names[i] for i in indices[:10]]
    top10_vals = [importances[i] for i in indices[:10]]
    return top10_names, top10_vals


def save_bar_chart(names, values, path="feature_importance.png"):
    """Save a horizontal bar chart of feature importances."""
    fig, ax = plt.subplots(figsize=(8, 6))
    y_pos = range(len(names))
    # Reverse so highest importance is at top
    ax.barh(list(reversed(names)), list(reversed(values)), color='steelblue')
    ax.set_xlabel('Importance')
    ax.set_title('Top-10 Feature Importances')
    ax.set_xlim(0, max(values) * 1.15)
    plt.tight_layout()
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"Saved: {path}")


def insert_image_into_placeholder(slide, image_path):
    """
    Find the picture placeholder on the slide and replace it with the image,
    preserving the placeholder's position and size.
    """
    # Find the placeholder shape (type 'pic' or named 'ImagePlaceholder')
    ph_shape = None
    ph_left = ph_top = ph_width = ph_height = None

    for shape in slide.shapes:
        name = shape.name
        # Check if it's our picture placeholder
        sp = shape._element
        nvSpPr = sp.find(qn('p:nvSpPr'))
        if nvSpPr is not None:
            nvPr = nvSpPr.find(qn('p:nvPr'))
            if nvPr is not None:
                ph = nvPr.find(qn('p:ph'))
                if ph is not None and ph.get('type') == 'pic':
                    ph_shape = shape
                    ph_left = shape.left
                    ph_top = shape.top
                    ph_width = shape.width
                    ph_height = shape.height
                    break
        if name == 'ImagePlaceholder':
            ph_shape = shape
            ph_left = shape.left
            ph_top = shape.top
            ph_width = shape.width
            ph_height = shape.height
            break

    if ph_shape is None:
        raise ValueError("No picture placeholder found on slide 3")

    # Get the spTree
    spTree = slide.shapes._spTree

    # Find the z-order index of the placeholder
    ph_elem = ph_shape._element
    children = list(spTree)
    ph_index = children.index(ph_elem)

    # Remove the placeholder element
    spTree.remove(ph_elem)

    # Add the image at the same position and size
    pic = slide.shapes.add_picture(
        image_path,
        ph_left, ph_top,
        ph_width, ph_height
    )

    # Move the picture element to the original z-order position
    pic_elem = pic._element
    spTree.remove(pic_elem)
    # Insert at the original index (adjusted since we removed one element)
    spTree.insert(ph_index, pic_elem)

    return pic


def preserve_title_runs(slide):
    """Return info about title shape runs for validation."""
    for shape in slide.shapes:
        if shape.has_text_frame:
            tf = shape.text_frame
            for para in tf.paragraphs:
                runs = para.runs
                if len(runs) > 1:
                    return shape, [r.text for r in runs]
    return None, []


def main():
    # Step 1: Train model and get top-10 importances
    top10_names, top10_vals = train_and_get_importances()
    print(f"Top-10 features: {top10_names}")

    # Step 2: Save bar chart
    save_bar_chart(top10_names, top10_vals, "feature_importance.png")

    # Step 3: Open deck and modify slide 3
    prs = Presentation("../environment/data/deck.pptx")
    assert len(prs.slides) == 3, f"Expected 3 slides, got {len(prs.slides)}"

    slide3 = prs.slides[2]  # 0-indexed

    # Record original title text and runs before modification
    original_title_info = {}
    for shape in slide3.shapes:
        if shape.has_text_frame:
            tf = shape.text_frame
            for para in tf.paragraphs:
                if len(para.runs) > 1:
                    original_title_info['shape_name'] = shape.name
                    original_title_info['runs'] = [r.text for r in para.runs]
                    original_title_info['full_text'] = ''.join(r.text for r in para.runs)
                    break

    # Record original speaker notes
    notes_slide = slide3.notes_slide
    original_notes = notes_slide.notes_text_frame.text

    # Step 4: Insert image into placeholder
    insert_image_into_placeholder(slide3, "feature_importance.png")

    # Step 5: Verify title runs are still intact (do NOT use shape.text = ...)
    for shape in slide3.shapes:
        if shape.has_text_frame and shape.name == original_title_info.get('shape_name'):
            tf = shape.text_frame
            for para in tf.paragraphs:
                runs = para.runs
                if len(runs) > 1:
                    current_text = ''.join(r.text for r in runs)
                    assert current_text == original_title_info['full_text'], \
                        f"Title text changed: {current_text!r} != {original_title_info['full_text']!r}"
                    break

    # Step 6: Save output
    prs.save("output.pptx")
    print("Saved: output.pptx")

    # Step 7: Validate by reopening
    prs2 = Presentation("output.pptx")
    assert len(prs2.slides) == 3, "output.pptx should have 3 slides"
    slide3_check = prs2.slides[2]

    # Check speaker notes preserved
    notes_check = slide3_check.notes_slide.notes_text_frame.text
    assert original_notes in notes_check or notes_check == original_notes, \
        f"Speaker notes changed: {notes_check!r}"

    # Check image is present
    has_image = any(
        shape.shape_type == 13  # MSO_SHAPE_TYPE.PICTURE
        for shape in slide3_check.shapes
    )
    assert has_image, "No image found on slide 3 of output.pptx"

    print("Validation passed.")


if __name__ == "__main__":
    main()
