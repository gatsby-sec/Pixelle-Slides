"""Configuration loader."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

LLM_MODEL = os.getenv("LLM_MODEL", "anthropic/claude-sonnet-4-6")
IMAGE_MODEL = os.getenv("IMAGE_MODEL", "google/gemini-2.5-flash-image-preview")
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "./output"))
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://openrouter.ai/api/v1")

SUPPORTED_STYLES = ["business", "academic", "playful"]
SUPPORTED_LANGUAGES = ["zh", "en"]


def ensure_output_dir() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUT_DIR
