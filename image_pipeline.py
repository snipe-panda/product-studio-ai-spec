"""
image_pipeline.py — All GPT-Image-1 API calls for Product Studio AI.
app.py calls functions here; this module never imports from app.py.
"""

import io

from openai import OpenAI

from prompts import STUDIO_ENHANCE_PROMPT

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    """Lazy-init the OpenAI client so .env has time to load before we read the key."""
    global _client
    if _client is None:
        _client = OpenAI()
    return _client


def enhance_image(
    image_bytes: bytes,
    model: str = "gpt-image-1-mini",
    size: str = "1024x1024",
    quality: str = "low",
    n: int = 1,
) -> dict:
    """
    Send a product image to GPT-Image-1 for studio-style enhancement.

    Returns:
        {"images": [b64_str, ...]} on success
        {"error": "..."}         on failure
    """
    try:
        # The SDK uses the file's .name attribute to infer the MIME type.
        # We wrap the raw bytes in a BytesIO and give it a .png name.
        file_like = io.BytesIO(image_bytes)
        file_like.name = "input.png"

        result = _get_client().images.edit(
            model=model,
            image=file_like,
            prompt=STUDIO_ENHANCE_PROMPT,
            size=size,
            quality=quality,
            n=n,
        )
        return {"images": [item.b64_json for item in result.data]}
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}
