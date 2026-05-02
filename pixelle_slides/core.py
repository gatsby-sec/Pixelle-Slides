"""Top-level orchestrator: outline -> images -> PPTX."""
from datetime import datetime
from pathlib import Path
from typing import Callable

from .config import ensure_output_dir
from .outline import OutlineSpec, generate_outline, save_outline
from .image_gen import generate_image
from .builder import build_pptx


ProgressFn = Callable[[str, float], None]


def _noop(msg: str, pct: float) -> None:
    pass


def generate_presentation(
    topic: str,
    slide_count: int = 8,
    language: str = "zh",
    style: str = "business",
    audience: str = "general",
    progress: ProgressFn | None = None,
) -> dict:
    """Run full pipeline. Returns paths dict."""
    progress = progress or _noop

    base = ensure_output_dir() / datetime.now().strftime("%Y%m%d_%H%M%S")
    base.mkdir(parents=True, exist_ok=True)
    preview_dir = base / "slides_preview"
    preview_dir.mkdir(parents=True, exist_ok=True)

    progress("Generating outline...", 0.05)
    outline: OutlineSpec = generate_outline(
        topic=topic,
        slide_count=slide_count,
        language=language,
        style=style,
        audience=audience,
    )

    outline_path = base / "outline.json"
    save_outline(outline, outline_path)
    progress("Outline saved", 0.2)

    image_paths: list[Path | None] = []
    n = len(outline.slides)
    for idx, slide in enumerate(outline.slides):
        progress(f"Rendering image {idx + 1}/{n}", 0.2 + 0.6 * (idx / max(n, 1)))
        out_img = preview_dir / f"slide_{idx + 1:02d}.png"
        result = generate_image(slide.image_prompt, out_img)
        image_paths.append(result)

    progress("Assembling PPTX...", 0.9)
    pptx_path = base / "presentation.pptx"
    build_pptx(outline, image_paths, pptx_path)
    progress("Done", 1.0)

    return {
        "base_dir": base,
        "outline_path": outline_path,
        "pptx_path": pptx_path,
        "preview_dir": preview_dir,
        "outline": outline,
    }
