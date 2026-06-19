#!/usr/bin/env python3
"""Generate deck.pptx with 3 slides for the feature importance task."""

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import copy
from lxml import etree

def create_deck():
    # Ensure environment/data/ exists
    output_dir = Path("environment/data")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    prs = Presentation()
    # Use widescreen layout
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    blank_layout = prs.slide_layouts[6]  # blank layout
    title_only_layout = prs.slide_layouts[5]  # title only

    # --- Slide 1 ---
    slide1 = prs.slides.add_slide(blank_layout)
    txBox = slide1.shapes.add_textbox(Inches(1), Inches(3), Inches(11), Inches(1.5))
    tf = txBox.text_frame
    tf.text = "Welcome to the Analytics Report"
    tf.paragraphs[0].runs[0].font.size = Pt(36)
    tf.paragraphs[0].runs[0].font.bold = True

    # --- Slide 2 ---
    slide2 = prs.slides.add_slide(blank_layout)
    txBox2 = slide2.shapes.add_textbox(Inches(1), Inches(3), Inches(11), Inches(1.5))
    tf2 = txBox2.text_frame
    tf2.text = "Data Overview"
    tf2.paragraphs[0].runs[0].font.size = Pt(32)

    # --- Slide 3 ---
    slide3 = prs.slides.add_slide(blank_layout)

    # Add title shape with multiple runs
    title_box = slide3.shapes.add_textbox(
        Inches(0.5), Inches(0.2), Inches(12), Inches(0.8)
    )
    tf3 = title_box.text_frame
    tf3.word_wrap = False
    para = tf3.paragraphs[0]
    # Add multiple runs with different formatting
    run1 = para.add_run()
    run1.text = "Top-10 "
    run1.font.bold = True
    run1.font.size = Pt(28)
    run1.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

    run2 = para.add_run()
    run2.text = "Feature "
    run2.font.bold = True
    run2.font.size = Pt(28)
    run2.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)

    run3 = para.add_run()
    run3.text = "Importances"
    run3.font.bold = True
    run3.font.size = Pt(28)
    run3.font.color.rgb = RGBColor(0x1F, 0x49, 0x7D)

    # Add a placeholder-like shape: a rectangle with name "ImagePlaceholder"
    ph_left = Inches(0.5)
    ph_top = Inches(1.2)
    ph_width = Inches(12.3)
    ph_height = Inches(5.8)

    # Build a picture placeholder XML element
    sp_xml = f'''
<p:sp xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
      xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
      xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <p:nvSpPr>
    <p:cNvPr id="10" name="ImagePlaceholder"/>
    <p:cNvSpPr>
      <a:spLocks noGrp="1"/>
    </p:cNvSpPr>
    <p:nvPr>
      <p:ph type="pic" idx="1"/>
    </p:nvPr>
  </p:nvSpPr>
  <p:spPr>
    <a:xfrm>
      <a:off x="{int(ph_left)}" y="{int(ph_top)}"/>
      <a:ext cx="{int(ph_width)}" cy="{int(ph_height)}"/>
    </a:xfrm>
    <a:prstGeom prst="rect">
      <a:avLst/>
    </a:prstGeom>
    <a:solidFill>
      <a:srgbClr val="E0E0E0"/>
    </a:solidFill>
  </p:spPr>
  <p:txBody>
    <a:bodyPr/>
    <a:lstStyle/>
    <a:p>
      <a:r>
        <a:t>Click to add picture</a:t>
      </a:r>
    </a:p>
  </p:txBody>
</p:sp>
'''
    sp_elem = etree.fromstring(sp_xml)
    slide3.shapes._spTree.append(sp_elem)

    # Add speaker notes to slide 3
    from pptx.oxml.ns import qn
    notes_slide = slide3.notes_slide
    notes_tf = notes_slide.notes_text_frame
    notes_tf.text = "These are the speaker notes for slide 3. Discuss the top features and their impact on model performance."

    output_path = output_dir / "deck.pptx"
    prs.save(str(output_path))
    print(f"Created: {output_path}")

if __name__ == "__main__":
    create_deck()
