"""Image generation via OpenRouter google/gemini-2.5-flash-image-preview."""
import base64
import os
from pathlib import Path

from .llm import get_client
from .config import IMAGE_MODEL


def _decode_image_payload(content: str | list, out_path: Path) -> bool:
    """Extract base64 image bytes from a chat message content and write to disk."""
    if isinstance(content, list):
        for part in content:
            if isinstance(part, dict) and part.get("type") == "image_url":
                url = part.get("image_url", {}).get("url", "")
                if url.startswith("data:image"):
                    b64 = url.split(",", 1)[1]
                    out_path.write_bytes(base64.b64decode(b64))
                    return True
    elif isinstance(content, str) and content.startswith("data:image"):
        b64 = content.split(",", 1)[1]
        out_path.write_bytes(base64.b64decode(b64))
        return True
    return False


def generate_image(prompt: str, out_path: Path, model: str | None = None) -> Path | None:
    """Generate an image and save to out_path. Returns the path on success, None on failure."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    client = get_client()
    model = model or os.getenv("IMAGE_MODEL", IMAGE_MODEL)

    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            modalities=["image", "text"],
        )
        msg = resp.choices[0].message
        # Some providers expose images via a dedicated field
        images = getattr(msg, "images", None)
        if images:
            for img in images:
                url = img.get("image_url", {}).get("url") if isinstance(img, dict) else None
                if url and url.startswith("data:image"):
                    b64 = url.split(",", 1)[1]
                    out_path.write_bytes(base64.b64decode(b64))
                    return out_path
        if _decode_image_payload(msg.content, out_path):
            return out_path
    except Exception as exc:
        print(f"[image_gen] failed for prompt '{prompt[:60]}...': {exc}")
    return None
