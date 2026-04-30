"""etsy-printables CLI."""

from __future__ import annotations

import json
from pathlib import Path

import click

from .image import generate_image_prompt
from .listing import generate_listing


@click.group()
def cli() -> None:
    """Etsy printables shop generator."""


@cli.command()
@click.option("--concept", required=True, help="Product concept, e.g. 'minimalist boho wedding invitation'")
@click.option("--audience", default="")
@click.option("--keywords", help="comma-separated niche keywords")
@click.option("--shop-style", default="minimalist boho")
@click.option("--out", type=click.Path(path_type=Path))
def generate(concept: str, audience: str, keywords: str, shop_style: str, out: Path | None) -> None:
    """Generate listing copy + image prompt for one product."""
    kws = [k.strip() for k in (keywords or "").split(",") if k.strip()]
    listing = generate_listing(product_concept=concept, target_audience=audience, niche_keywords=kws)
    img = generate_image_prompt(product_concept=concept, shop_style=shop_style)

    output = {
        "concept": concept,
        "title": listing.title,
        "description": listing.description,
        "tags": listing.tags,
        "materials": listing.materials,
        "primary_color": listing.primary_color,
        "image_prompt": {
            "main": img.main_prompt,
            "style_modifiers": img.style_modifiers,
            "aspect_ratio": img.aspect_ratio,
            "negative_prompt": img.negative_prompt,
        },
    }
    text = json.dumps(output, indent=2)
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        click.echo(f"wrote {out}")
    else:
        click.echo(text)


if __name__ == "__main__":
    cli()
