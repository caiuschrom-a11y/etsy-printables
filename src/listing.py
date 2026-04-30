"""Generate an Etsy listing (title + description + tags) optimized for search."""

from __future__ import annotations

import json
from dataclasses import dataclass

from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "qwen3-30b"


@dataclass
class EtsyListing:
    title: str               # max 140 chars Etsy
    description: str         # 700-1200 chars sweet spot
    tags: list[str]          # exactly 13 tags, each <= 20 chars
    materials: list[str]
    primary_color: str | None


PROMPT = """You write Etsy listings optimized for both shoppers and Etsy search.

Output STRICT JSON:
{
  "title": "<= 140 chars; lead with the primary searched phrase",
  "description": "700-1200 chars; benefit-led; 3-line opener with bullet points",
  "tags": ["13 tags", "each <= 20 chars", "..."],
  "materials": ["digital download", "PDF", "..."],
  "primary_color": "color name or null"
}

Rules:
- Title FORMULA: [Primary keyword phrase] | [Modifier 1], [Modifier 2] | [Niche/Audience]
- Tags MUST be 13 (Etsy max). Each <= 20 chars. Use long-tail phrases.
  No single-word tags except color/material if relevant.
- First 100 chars of description are critical (mobile preview).
- Lead with the buyer's outcome, not the product features.
- Include "instant download" if printable.
- NEVER use prohibited claims ("guaranteed", "best ever", trademarked terms).
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def generate_listing(*, product_concept: str, target_audience: str = "",
                     niche_keywords: list[str] | None = None,
                     client: OpenAI | None = None) -> EtsyListing:
    c = client or OpenAI(base_url=DEFAULT_BASE_URL, api_key="lm-studio")
    user = f"""Product concept: {product_concept}
Target audience: {target_audience or '(generic)'}
Niche keywords to include if natural: {', '.join(niche_keywords or [])}"""

    resp = c.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": user},
        ],
        max_tokens=1500, temperature=0.5,
        response_format={"type": "json_object"},
    )
    text = (resp.choices[0].message.content or "").strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    data = json.loads(text)
    tags = list(data.get("tags", []))[:13]
    while len(tags) < 13:
        tags.append("printable")  # filler so we always hit 13
    return EtsyListing(
        title=str(data.get("title", ""))[:140],
        description=str(data.get("description", "")),
        tags=tags,
        materials=list(data.get("materials", []) or ["digital download"]),
        primary_color=data.get("primary_color"),
    )
