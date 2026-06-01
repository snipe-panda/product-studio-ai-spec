"""
vision.py — GPT-4o Vision calls for Product Studio AI (Phase 2).
Image in → structured text/JSON out. Different modality from image_pipeline.py
which is image in → image out.
"""

import base64
import json

from openai import OpenAI

from prompts import RECOGNIZE_PRODUCT_PROMPT

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    """Lazy-init so .env loads before we read the key."""
    global _client
    if _client is None:
        _client = OpenAI()
    return _client


def recognize_product(image_bytes: bytes, model: str = "gpt-4o") -> dict:
    """
    Ask GPT-4o Vision to describe the product in the photo as JSON.

    Returns:
        On success: a dict with keys product_type, material, primary_color,
            key_features, current_photo_issues, uncertainties.
        On failure: {"error": "..."}
    """
    try:
        # The Vision API takes the image as a base64 data URL inside a message.
        b64 = base64.b64encode(image_bytes).decode("utf-8")
        data_url = f"data:image/png;base64,{b64}"

        response = _get_client().chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": RECOGNIZE_PRODUCT_PROMPT},
                        {"type": "image_url", "image_url": {"url": data_url}},
                    ],
                }
            ],
            response_format={"type": "json_object"},
        )

        text = response.choices[0].message.content or ""
        parsed = json.loads(text)
        return parsed
    except json.JSONDecodeError as e:
        return {"error": f"Model returned invalid JSON: {e}. Raw text: {text[:200]}"}
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}
