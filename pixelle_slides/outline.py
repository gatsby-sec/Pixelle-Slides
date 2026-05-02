"""Generate slide outline JSON via LLM."""
import json
from typing import Any
from pydantic import BaseModel, Field

from .llm import chat


class SlideSpec(BaseModel):
    title: str
    bullets: list[str] = Field(default_factory=list)
    speaker_notes: str = ""
    image_prompt: str = ""


class OutlineSpec(BaseModel):
    topic: str
    subtitle: str = ""
    slides: list[SlideSpec]


SYSTEM_PROMPT = """You are a senior presentation designer. Produce concise, well-structured slide outlines.
Always return valid JSON. Each slide must have: title (short), bullets (3-5 items, each one short sentence),
speaker_notes (a paragraph the presenter will read aloud), image_prompt (a vivid English prompt for an
image generation model that visually represents the slide).
"""


def _build_prompt(topic: str, slide_count: int, language: str, style: str, audience: str) -> str:
    lang_hint = "Use Simplified Chinese for title/bullets/speaker_notes." if language == "zh" \
        else "Use English for title/bullets/speaker_notes."
    return f"""Create an outline for a presentation.

Topic: {topic}
Audience: {audience}
Style: {style}
Number of content slides: {slide_count}
Language: {language}

{lang_hint}
The image_prompt field must always be in English regardless of the language above.

Return strictly this JSON shape:
{{
  "topic": "...",
  "subtitle": "one short tagline",
  "slides": [
    {{
      "title": "...",
      "bullets": ["...", "..."],
      "speaker_notes": "...",
      "image_prompt": "..."
    }}
  ]
}}

Produce exactly {slide_count} entries in slides.
"""


def generate_outline(
    topic: str,
    slide_count: int = 8,
    language: str = "zh",
    style: str = "business",
    audience: str = "general",
) -> OutlineSpec:
    prompt = _build_prompt(topic, slide_count, language, style, audience)
    raw = chat(prompt, system=SYSTEM_PROMPT, json_mode=True)
    data: dict[str, Any] = json.loads(raw)
    return OutlineSpec.model_validate(data)


def save_outline(outline: OutlineSpec, path) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(outline.model_dump(), f, ensure_ascii=False, indent=2)
