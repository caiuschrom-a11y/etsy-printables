"""Image generation hooks.

We don't ship an image generator — image generation is its own dependency
hellscape and varies by user setup. We provide the *interface* and example
prompt builders for three back-ends:

  1. Replicate API (paid, easy): client provides REPLICATE_API_TOKEN
  2. Stability AI API (paid, easy)
  3. Local SDXL/Flux via ComfyUI on the user's GPU (free, complex)

The CLI calls `generate_image_prompt` to produce a Midjourney/Flux/SDXL
prompt; the operator runs that prompt in their preferred tool and
attaches the resulting JPEG/PNG to the listing.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "qwen3-30b"


@dataclass
class ImagePromptSet:
    main_prompt: str           # the listing's primary image prompt
    style_modifiers: list[str] # consistent style tokens for this shop
    aspect_ratio: str          # "1:1", "4:5", "16:9"
    negative_prompt: str | None


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def generate_image_prompt(*, product_concept: str, shop_style: str = "minimalist boho",
                            client: OpenAI | None = None) -> ImagePromptSet:
    c = client or OpenAI(base_url=DEFAULT_BASE_URL, api_key="lm-studio")

    user = f"""Product: {product_concept}
Shop style: {shop_style}

Output JSON: {{"main_prompt": "...", "style_modifiers": ["..."], "aspect_ratio": "...", "negative_prompt": "..."}}

Rules:
- main_prompt: 25-50 words. Specific subject + scene + lighting + composition.
- style_modifiers: 3-6 items defining the shop's visual brand.
- aspect_ratio: pick based on Etsy listing format (1:1 default, 4:5 for vertical posters).
"""
    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {"role": "system", "content": "You write structured image prompts for SDXL/Flux/Midjourney."},
            {"role": "user", "content": user},
        ],
        max_tokens=600, temperature=0.6,
        response_format={"type": "json_object"},
    )
    text = (resp.choices[0].message.content or "").strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    data = json.loads(text)
    return ImagePromptSet(
        main_prompt=str(data.get("main_prompt", "")),
        style_modifiers=list(data.get("style_modifiers", []) or []),
        aspect_ratio=str(data.get("aspect_ratio", "1:1")),
        negative_prompt=data.get("negative_prompt"),
    )
