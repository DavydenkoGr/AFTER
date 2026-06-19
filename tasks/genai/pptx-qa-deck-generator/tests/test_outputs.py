import os
import pytest

OUTPUT_FILE = "output/qa_deck.pptx"


@pytest.fixture(scope="module")
def presentation():
    from pptx import Presentation
    return Presentation(OUTPUT_FILE)


# ── File-level tests ──────────────────────────────────────────────────────────

def test_output_file_exists():
    assert os.path.exists(OUTPUT_FILE), "qa_deck.pptx was not created"


def test_output_file_nonempty():
    assert os.path.getsize(OUTPUT_FILE) > 0, "qa_deck.pptx is empty"


def test_output_is_valid_pptx():
    from pptx import Presentation
    prs = Presentation(OUTPUT_FILE)  # should not raise
    assert prs is not None


# ── Slide-count tests ─────────────────────────────────────────────────────────

def test_slide_count_exactly_5(presentation):
    assert len(presentation.slides) == 5, (
        f"Expected 5 slides, got {len(presentation.slides)}"
    )


# ── Per-slide structural tests ────────────────────────────────────────────────

def _get_slide_texts(presentation):
    """Return list of (title_text, body_text) for each slide."""
    results = []
    for slide in presentation.slides:
        title_text = ""
        body_text = ""
        for ph in slide.placeholders:
            idx = ph.placeholder_format.idx
            text = ph.text_frame.text.strip() if ph.has_text_frame else ""
            if idx == 0:
                title_text = text
            elif idx == 1:
                body_text = text
        results.append((title_text, body_text))
    return results


def test_all_slides_have_nonempty_title(presentation):
    texts = _get_slide_texts(presentation)
    for i, (title, _) in enumerate(texts):
        assert title, f"Slide {i+1} has an empty title"


def test_all_slides_have_nonempty_body(presentation):
    texts = _get_slide_texts(presentation)
    for i, (_, body) in enumerate(texts):
        assert body, f"Slide {i+1} has an empty body"


def test_all_titles_start_with_q_prefix(presentation):
    texts = _get_slide_texts(presentation)
    for i, (title, _) in enumerate(texts):
        assert title.startswith("Q: "), (
            f"Slide {i+1} title does not start with 'Q: ': {title!r}"
        )


def test_all_bodies_start_with_a_prefix(presentation):
    texts = _get_slide_texts(presentation)
    for i, (_, body) in enumerate(texts):
        assert body.startswith("A: "), (
            f"Slide {i+1} body does not start with 'A: ': {body!r}"
        )


def test_titles_have_content_beyond_prefix(presentation):
    texts = _get_slide_texts(presentation)
    for i, (title, _) in enumerate(texts):
        assert len(title) > len("Q: "), (
            f"Slide {i+1} title has no content beyond 'Q: '"
        )


def test_bodies_have_content_beyond_prefix(presentation):
    texts = _get_slide_texts(presentation)
    for i, (_, body) in enumerate(texts):
        assert len(body) > len("A: "), (
            f"Slide {i+1} body has no content beyond 'A: '"
        )


# ── No placeholder marker text remains ───────────────────────────────────────

PLACEHOLDER_MARKERS = [
    "Click to add title",
    "Click to add text",
    "Click to add subtitle",
    "Click to edit",
]


def test_no_placeholder_marker_in_titles(presentation):
    texts = _get_slide_texts(presentation)
    for i, (title, _) in enumerate(texts):
        for marker in PLACEHOLDER_MARKERS:
            assert marker.lower() not in title.lower(), (
                f"Slide {i+1} title still contains placeholder marker: {marker!r}"
            )


def test_no_placeholder_marker_in_bodies(presentation):
    texts = _get_slide_texts(presentation)
    for i, (_, body) in enumerate(texts):
        for marker in PLACEHOLDER_MARKERS:
            assert marker.lower() not in body.lower(), (
                f"Slide {i+1} body still contains placeholder marker: {marker!r}"
            )


# ── Topic coverage tests ──────────────────────────────────────────────────────

EXPECTED_TOPIC_KEYWORDS = [
    "list comprehension",
    "gradient descent",
    "attention",
    "window function",
    "docker",
]


def test_all_topics_covered(presentation):
    """Each expected topic keyword must appear in at least one slide."""
    texts = _get_slide_texts(presentation)
    all_text = " ".join(
        (t + " " + b).lower() for t, b in texts
    )
    for keyword in EXPECTED_TOPIC_KEYWORDS:
        assert keyword.lower() in all_text, (
            f"Topic keyword {keyword!r} not found in any slide"
        )


def test_each_slide_unique_title(presentation):
    texts = _get_slide_texts(presentation)
    titles = [t for t, _ in texts]
    assert len(titles) == len(set(titles)), "Duplicate slide titles found"


def test_each_slide_unique_body(presentation):
    texts = _get_slide_texts(presentation)
    bodies = [b for _, b in texts]
    assert len(bodies) == len(set(bodies)), "Duplicate slide bodies found"


# ── Run-level text verification ───────────────────────────────────────────────

def test_title_text_accessible_via_runs(presentation):
    """Verify title text is accessible through paragraph runs (run-level writing)."""
    for i, slide in enumerate(presentation.slides):
        for ph in slide.placeholders:
            if ph.placeholder_format.idx == 0 and ph.has_text_frame:
                tf = ph.text_frame
                run_text = "".join(
                    r.text
                    for para in tf.paragraphs
                    for r in para.runs
                )
                assert run_text.strip(), (
                    f"Slide {i+1} title has no text accessible via runs"
                )


def test_body_text_accessible_via_runs(presentation):
    """Verify body text is accessible through paragraph runs (run-level writing)."""
    for i, slide in enumerate(presentation.slides):
        for ph in slide.placeholders:
            if ph.placeholder_format.idx == 1 and ph.has_text_frame:
                tf = ph.text_frame
                run_text = "".join(
                    r.text
                    for para in tf.paragraphs
                    for r in para.runs
                )
                assert run_text.strip(), (
                    f"Slide {i+1} body has no text accessible via runs"
                )


def test_slide_order_q_then_a(presentation):
    """Each slide's title (Q) and body (A) must be consistent in prefix."""
    texts = _get_slide_texts(presentation)
    for i, (title, body) in enumerate(texts):
        assert title.startswith("Q:"), f"Slide {i+1}: title should start with Q:"
        assert body.startswith("A:"), f"Slide {i+1}: body should start with A:"
