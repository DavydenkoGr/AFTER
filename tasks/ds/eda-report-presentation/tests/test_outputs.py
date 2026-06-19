import os
import pytest
from pptx import Presentation
from pptx.util import Pt

OUTPUT_FILE = 'output/eda_report.pptx'


@pytest.fixture(scope='module')
def prs():
    assert os.path.exists(OUTPUT_FILE), 'eda_report.pptx not found'
    return Presentation(OUTPUT_FILE)


# ── 1. File exists ────────────────────────────────────────────────────────────
def test_output_file_exists():
    assert os.path.exists(OUTPUT_FILE)


# ── 2. Exactly 5 slides ───────────────────────────────────────────────────────
def test_slide_count(prs):
    assert len(prs.slides) == 5


# ── 3. Slide 1 has exactly 1 text box ────────────────────────────────────────
def test_slide1_one_textbox(prs):
    slide = prs.slides[0]
    tbs = [s for s in slide.shapes if s.has_text_frame]
    assert len(tbs) == 1


# ── 4. Slide 1 text box has exactly 2 paragraphs ─────────────────────────────
def test_slide1_two_paragraphs(prs):
    slide = prs.slides[0]
    tb = [s for s in slide.shapes if s.has_text_frame][0]
    assert len(tb.text_frame.paragraphs) == 2


# ── 5. Slide 1 paragraph 1 text and bold ─────────────────────────────────────
def test_slide1_title_bold(prs):
    slide = prs.slides[0]
    tb = [s for s in slide.shapes if s.has_text_frame][0]
    p1 = tb.text_frame.paragraphs[0]
    text = ''.join(r.text for r in p1.runs)
    assert text == 'EDA Report'
    for run in p1.runs:
        assert run.font.bold is True


# ── 6. Slide 1 paragraph 2 text and non-bold ─────────────────────────────────
def test_slide1_subtitle_not_bold(prs):
    slide = prs.slides[0]
    tb = [s for s in slide.shapes if s.has_text_frame][0]
    p2 = tb.text_frame.paragraphs[1]
    text = ''.join(r.text for r in p2.runs)
    assert text == 'Exploratory Data Analysis Summary'
    for run in p2.runs:
        assert run.font.bold is not True   # False or None


# ── 7. Slide 1 font sizes are 28 pt ──────────────────────────────────────────
def test_slide1_font_sizes(prs):
    slide = prs.slides[0]
    tb = [s for s in slide.shapes if s.has_text_frame][0]
    for para in tb.text_frame.paragraphs:
        for run in para.runs:
            assert run.font.size == Pt(28)


# ── 8. Slides 2-4 each have exactly 2 text boxes ─────────────────────────────
def test_numeric_slides_two_textboxes(prs):
    for idx in [1, 2, 3]:
        slide = prs.slides[idx]
        tbs = [s for s in slide.shapes if s.has_text_frame]
        assert len(tbs) == 2, f'Slide {idx+1} should have 2 text boxes'


# ── 9. Numeric slide headers are correct column names and bold ────────────────
def test_numeric_slide_headers(prs):
    expected_cols = ['age', 'salary', 'score']
    for i, col in enumerate(expected_cols):
        slide = prs.slides[i + 1]
        tbs = [s for s in slide.shapes if s.has_text_frame]
        # header is first text box
        hdr_tb = tbs[0]
        p = hdr_tb.text_frame.paragraphs[0]
        text = ''.join(r.text for r in p.runs)
        assert text == col
        for run in p.runs:
            assert run.font.bold is True
            assert run.font.size == Pt(24)


# ── 10. Numeric slide stats boxes have exactly 4 paragraphs ──────────────────
def test_numeric_slide_stats_paragraph_count(prs):
    for idx in [1, 2, 3]:
        slide = prs.slides[idx]
        tbs = [s for s in slide.shapes if s.has_text_frame]
        stats_tb = tbs[1]
        assert len(stats_tb.text_frame.paragraphs) == 4


# ── 11. Numeric slide stats are non-bold and 18 pt ───────────────────────────
def test_numeric_slide_stats_formatting(prs):
    for idx in [1, 2, 3]:
        slide = prs.slides[idx]
        tbs = [s for s in slide.shapes if s.has_text_frame]
        stats_tb = tbs[1]
        for para in stats_tb.text_frame.paragraphs:
            for run in para.runs:
                assert run.font.bold is not True
                assert run.font.size == Pt(18)


# ── 12. Verify 'age' column stat values ──────────────────────────────────────
def test_age_stats_values(prs):
    import statistics
    ages = [25, 30, 22, 35, 28, 40, 33, 27]
    mean_v = round(sum(ages) / len(ages), 2)
    std_v  = round(statistics.stdev(ages), 2)
    min_v  = round(min(ages), 2)
    max_v  = round(max(ages), 2)

    slide = prs.slides[1]
    tbs = [s for s in slide.shapes if s.has_text_frame]
    stats_tb = tbs[1]
    paras = stats_tb.text_frame.paragraphs
    texts = [''.join(r.text for r in p.runs) for p in paras]

    assert texts[0] == f'Mean: {mean_v}'
    assert texts[1] == f'Std: {std_v}'
    assert texts[2] == f'Min: {min_v}'
    assert texts[3] == f'Max: {max_v}'


# ── 13. Verify 'salary' column stat values ───────────────────────────────────
def test_salary_stats_values(prs):
    import statistics
    salaries = [50000, 62000, 45000, 75000, 58000, 90000, 67000, 53000]
    mean_v = round(sum(salaries) / len(salaries), 2)
    std_v  = round(statistics.stdev(salaries), 2)
    min_v  = round(min(salaries), 2)
    max_v  = round(max(salaries), 2)

    slide = prs.slides[2]
    tbs = [s for s in slide.shapes if s.has_text_frame]
    stats_tb = tbs[1]
    paras = stats_tb.text_frame.paragraphs
    texts = [''.join(r.text for r in p.runs) for p in paras]

    assert texts[0] == f'Mean: {mean_v}'
    assert texts[1] == f'Std: {std_v}'
    assert texts[2] == f'Min: {min_v}'
    assert texts[3] == f'Max: {max_v}'


# ── 14. Slide 5 has exactly 2 text boxes ─────────────────────────────────────
def test_slide5_two_textboxes(prs):
    slide = prs.slides[4]
    tbs = [s for s in slide.shapes if s.has_text_frame]
    assert len(tbs) == 2


# ── 15. Slide 5 header text and bold ─────────────────────────────────────────
def test_slide5_header(prs):
    slide = prs.slides[4]
    tbs = [s for s in slide.shapes if s.has_text_frame]
    hdr_tb = tbs[0]
    p = hdr_tb.text_frame.paragraphs[0]
    text = ''.join(r.text for r in p.runs)
    assert text == 'Categorical Summary'
    for run in p.runs:
        assert run.font.bold is True
        assert run.font.size == Pt(24)


# ── 16. Slide 5 counts box has exactly 8 paragraphs ──────────────────────────
def test_slide5_counts_paragraph_count(prs):
    slide = prs.slides[4]
    tbs = [s for s in slide.shapes if s.has_text_frame]
    counts_tb = tbs[1]
    assert len(counts_tb.text_frame.paragraphs) == 8


# ── 17. Slide 5 counts content is correct ────────────────────────────────────
def test_slide5_counts_content(prs):
    # department: Engineering=3, HR=2, Marketing=3  (sorted by name)
    # region: East=2, North=3, South=2, West=1  (sorted by name)
    expected = [
        'department | Engineering: 3',
        'department | HR: 2',
        'department | Marketing: 3',
        'region | East: 2',
        'region | North: 3',
        'region | South: 2',
        'region | West: 1',
    ]
    slide = prs.slides[4]
    tbs = [s for s in slide.shapes if s.has_text_frame]
    counts_tb = tbs[1]
    paras = counts_tb.text_frame.paragraphs
    texts = [''.join(r.text for r in p.runs) for p in paras]
    # 8 paragraphs but 7 expected lines; last para may be empty
    non_empty = [t for t in texts if t]
    assert non_empty == expected


# ── 18. Slide 5 counts runs are non-bold and 18 pt ───────────────────────────
def test_slide5_counts_formatting(prs):
    slide = prs.slides[4]
    tbs = [s for s in slide.shapes if s.has_text_frame]
    counts_tb = tbs[1]
    for para in counts_tb.text_frame.paragraphs:
        for run in para.runs:
            assert run.font.bold is not True
            assert run.font.size == Pt(18)


# ── 20. score slide header is 'score' ────────────────────────────────────────
def test_score_slide_header(prs):
    slide = prs.slides[3]
    tbs = [s for s in slide.shapes if s.has_text_frame]
    hdr_tb = tbs[0]
    p = hdr_tb.text_frame.paragraphs[0]
    text = ''.join(r.text for r in p.runs)
    assert text == 'score'
