# Pixelle-Slides

AI-powered PPT generator. Give it a topic; it returns a polished `.pptx` with outline, bullets, illustrations, and speaker notes.

## Features

- One topic, full deck — outline, bullets, speaker notes, and images all generated
- Split layout: title on top, bullets on the left, image on the right
- Speaker notes attached to each slide
- Streamlit UI for local use
- Standard `.pptx` output (works with PowerPoint, Keynote, WPS)

## Install

Requires Python 3.11+. Recommended: [uv](https://github.com/astral-sh/uv).

```bash
git clone <repo>
cd Pixelle-Slides
uv sync
cp .env.example .env
# Edit .env and set OPENROUTER_API_KEY
```

Or with pip:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Usage

### Web UI

```bash
bash start_web.sh
```

Open the URL Streamlit prints, fill in the sidebar, hit Generate.

### Python

```python
from pixelle_slides.core import generate_presentation

result = generate_presentation(
    topic="AI in Education",
    slide_count=8,
    language="en",
    style="business",
    audience="Educators",
)
print(result["pptx_path"])
```

## Configuration

| Variable | Description | Default |
| --- | --- | --- |
| OPENROUTER_API_KEY | OpenRouter API key (text + image) | required |
| OPENAI_BASE_URL | OpenAI-compatible endpoint | https://openrouter.ai/api/v1 |
| LLM_MODEL | Outline model | anthropic/claude-sonnet-4-6 |
| IMAGE_MODEL | Image model | google/gemini-2.5-flash-image-preview |
| OUTPUT_DIR | Output directory | ./output |

## How it works

1. **Input** — topic, slide count, language, style, audience
2. **Outline** — LLM returns JSON: title, bullets, speaker notes, image prompt per slide
3. **Images** — image model renders one PNG per slide
4. **Assembly** — `python-pptx` builds a cover slide plus content slides

Output lives in `output/<timestamp>/`:
- `presentation.pptx`
- `outline.json`
- `slides_preview/`

## License

Apache License 2.0
