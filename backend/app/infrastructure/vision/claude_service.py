import base64
import json
import re

import anthropic

from app.config import settings
from app.domain.check import Confidence, ProductResult, ShelfLevel
from app.infrastructure.vision.prompts import RECOGNITION_SYSTEM, RECOGNITION_USER

_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    return _client


def _parse_json(text: str) -> dict:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return json.loads(match.group())
    raise ValueError(f"Cannot parse JSON: {text[:300]}")


def _media_type(path: str) -> str:
    ext = path.rsplit(".", 1)[-1].lower()
    return {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}.get(ext, "image/jpeg")


def recognize_shelf(image_path: str) -> tuple[dict, list[ProductResult]]:
    """Call Claude Vision and return (raw_result, domain_products)."""
    with open(image_path, "rb") as f:
        image_data = base64.standard_b64encode(f.read()).decode("utf-8")

    response = _get_client().messages.create(
        model=settings.anthropic_model,
        max_tokens=2000,
        system=RECOGNITION_SYSTEM,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": _media_type(image_path),
                            "data": image_data,
                        },
                    },
                    {"type": "text", "text": RECOGNITION_USER},
                ],
            }
        ],
    )

    raw = _parse_json(response.content[0].text)

    products: list[ProductResult] = []
    for p in raw.get("products", []):
        try:
            shelf = ShelfLevel(p.get("shelf_level", "middle"))
        except ValueError:
            shelf = ShelfLevel.MIDDLE
        try:
            conf = Confidence(p.get("confidence", "medium"))
        except ValueError:
            conf = Confidence.MEDIUM

        products.append(
            ProductResult(
                brand=p.get("brand"),
                product_name=p.get("product_name"),
                category=p.get("category"),
                total_facings=p.get("total_facings"),
                shelf_level=shelf,
                confidence=conf,
            )
        )

    return raw, products
