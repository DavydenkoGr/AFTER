import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

# ── Fixed synthetic dataset ──────────────────────────────────────────────────
data = {
    'age':        [25, 30, 22, 35, 28, 40, 33, 27],
    'salary':     [50000, 62000, 45000, 75000, 58000, 90000, 67000, 53000],
    'score':      [88.5, 91.0, 76.3, 95.2, 83.7, 89.1, 78.4, 92.6],
    'department': ['Engineering', 'Marketing', 'Engineering', 'HR',
                   'Marketing', 'Engineering', 'HR', 'Marketing'],
    'region':     ['North', 'South', 'East', 'North', 'West', 'South', 'East', 'North'],
}
df = pd.DataFrame(data)

numeric_cols     = ['age', 'salary', 'score']
categorical_cols = ['department', 'region']

# ── Helpers ──────────────────────────────────────────────────────────────────
def add_textbox(slide, left, top, width, height):
    return slide.shapes.add_textbox(left, top, width, height)


def set_run(run, text, bold, size_pt):
    run.text = text
    run.font.bold = bold
    run.font.size = Pt(size_pt)


# ── Build presentation ───────────────────────────────────────────────────────
prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

BLANK_LAYOUT = prs.slide_layouts[6]   # truly blank

# ── Slide 1: Title slide ─────────────────────────────────────────────────────
slide1 = prs.slides.add_slide(BLANK_LAYOUT)
tb = add_textbox(slide1, Inches(1), Inches(2.5), Inches(11), Inches(2.5))
tf = tb.text_frame
tf.word_wrap = True

# paragraph 1 – bold title
p1 = tf.paragraphs[0]          # first paragraph already exists
r1 = p1.add_run()
set_run(r1, 'EDA Report', bold=True, size_pt=28)

# paragraph 2 – non-bold subtitle
p2 = tf.add_paragraph()
r2 = p2.add_run()
set_run(r2, 'Exploratory Data Analysis Summary', bold=False, size_pt=28)

# ── Slides 2-4: one per numeric column ───────────────────────────────────────
for col in numeric_cols:
    slide = prs.slides.add_slide(BLANK_LAYOUT)

    # Header box
    hdr = add_textbox(slide, Inches(0.5), Inches(0.4), Inches(12), Inches(1))
    hdr_tf = hdr.text_frame
    hp = hdr_tf.paragraphs[0]
    hr = hp.add_run()
    set_run(hr, col, bold=True, size_pt=24)

    # Stats box
    stats_box = add_textbox(slide, Inches(0.5), Inches(1.6), Inches(12), Inches(4))
    stats_tf  = stats_box.text_frame
    stats_tf.word_wrap = True

    mean_val = round(df[col].mean(), 2)
    std_val  = round(df[col].std(),  2)
    min_val  = round(df[col].min(),  2)
    max_val  = round(df[col].max(),  2)

    stat_lines = [
        f'Mean: {mean_val}',
        f'Std: {std_val}',
        f'Min: {min_val}',
        f'Max: {max_val}',
    ]

    for i, line in enumerate(stat_lines):
        if i == 0:
            para = stats_tf.paragraphs[0]
        else:
            para = stats_tf.add_paragraph()
        run = para.add_run()
        set_run(run, line, bold=False, size_pt=18)

# ── Slide 5: Categorical summary ─────────────────────────────────────────────
slide5 = prs.slides.add_slide(BLANK_LAYOUT)

# Header box
hdr5 = add_textbox(slide5, Inches(0.5), Inches(0.4), Inches(12), Inches(1))
hdr5_tf = hdr5.text_frame
hp5 = hdr5_tf.paragraphs[0]
hr5 = hp5.add_run()
set_run(hr5, 'Categorical Summary', bold=True, size_pt=24)

# Counts box
counts_box = add_textbox(slide5, Inches(0.5), Inches(1.6), Inches(12), Inches(5))
counts_tf  = counts_box.text_frame
counts_tf.word_wrap = True

lines = []
for cat_col in categorical_cols:
    vc = df[cat_col].value_counts().sort_index()   # sort by value name
    for val, cnt in vc.items():
        lines.append(f'{cat_col} | {val}: {cnt}')

for i, line in enumerate(lines):
    if i == 0:
        para = counts_tf.paragraphs[0]
    else:
        para = counts_tf.add_paragraph()
    run = para.add_run()
    set_run(run, line, bold=False, size_pt=18)

# Add one empty trailing paragraph to make total 8 paragraphs
counts_tf.add_paragraph()

# ── Save ─────────────────────────────────────────────────────────────────────
prs.save('eda_report.pptx')
print('Saved eda_report.pptx')
