"""Assemble PPTX file from outline and generated images."""
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

from .outline import OutlineSpec, SlideSpec


SLIDE_WIDTH = Inches(13.333)
SLIDE_HEIGHT = Inches(7.5)


def _new_presentation() -> Presentation:
    prs = Presentation()
    prs.slide_width = SLIDE_WIDTH
    prs.slide_height = SLIDE_HEIGHT
    return prs


def _add_cover(prs: Presentation, topic: str, subtitle: str) -> None:
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)

    title_box = slide.shapes.add_textbox(Inches(1), Inches(2.6), Inches(11.3), Inches(1.8))
    tf = title_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = topic
    run.font.size = Pt(48)
    run.font.bold = True
    run.font.color.rgb = RGBColor(0x1F, 0x2D, 0x3D)

    if subtitle:
        sub_box = slide.shapes.add_textbox(Inches(1), Inches(4.5), Inches(11.3), Inches(1.0))
        stf = sub_box.text_frame
        stf.word_wrap = True
        sp = stf.paragraphs[0]
        sp.alignment = PP_ALIGN.CENTER
        srun = sp.add_run()
        srun.text = subtitle
        srun.font.size = Pt(22)
        srun.font.color.rgb = RGBColor(0x55, 0x66, 0x77)


def _add_content_slide(prs: Presentation, spec: SlideSpec, image_path: Path | None) -> None:
    blank = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank)

    # Title at top
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12.3), Inches(0.9))
    ttf = title_box.text_frame
    ttf.word_wrap = True
    tp = ttf.paragraphs[0]
    trun = tp.add_run()
    trun.text = spec.title
    trun.font.size = Pt(32)
    trun.font.bold = True
    trun.font.color.rgb = RGBColor(0x1F, 0x2D, 0x3D)

    # Bullets on left half
    bullet_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(6.0), Inches(5.5))
    btf = bullet_box.text_frame
    btf.word_wrap = True
    for i, bullet in enumerate(spec.bullets):
        para = btf.paragraphs[0] if i == 0 else btf.add_paragraph()
        para.alignment = PP_ALIGN.LEFT
        run = para.add_run()
        run.text = f"\u2022  {bullet}"
        run.font.size = Pt(18)
        run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
        para.space_after = Pt(8)

    # Image on right half
    if image_path and image_path.exists():
        slide.shapes.add_picture(
            str(image_path),
            Inches(7.0),
            Inches(1.5),
            width=Inches(5.8),
            height=Inches(5.5),
        )
    else:
        ph = slide.shapes.add_textbox(Inches(7.0), Inches(3.5), Inches(5.8), Inches(0.6))
        ph.text_frame.text = "[image unavailable]"

    # Speaker notes
    if spec.speaker_notes:
        slide.notes_slide.notes_text_frame.text = spec.speaker_notes


def build_pptx(
    outline: OutlineSpec,
    image_paths: list[Path | None],
    out_path: Path,
) -> Path:
    prs = _new_presentation()
    _add_cover(prs, outline.topic, outline.subtitle)
    for spec, img in zip(outline.slides, image_paths):
        _add_content_slide(prs, spec, img)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    return out_path
