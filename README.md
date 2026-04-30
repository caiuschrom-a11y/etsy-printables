# etsy-printables

Etsy printables shop content generator. Qwen writes listings + image
prompts; operator runs the image prompts through Midjourney/Flux/SDXL;
upload to Etsy. Designed for someone running a 200-1000 listing shop.

## Pricing

- **Operator-as-owner** $0; you keep all Etsy sales
- **DFY listing creation** $499/mo (we generate 50 listings/mo for the
  customer; they handle Midjourney + Etsy upload)
- **White-label SaaS** $99/mo unlimited generation

## Why this works

- Etsy printable categories (wedding invites, planners, wall art,
  baby announcements, posters) sell at $4-15 each, ~70% margin.
- 200-listing shops do $200-1000/mo passive once aged 6+ months.
- Quality SEO titles + tags is the bottleneck. Qwen handles it.
- Image prompts (Midjourney/Flux) are the second bottleneck. Qwen
  generates them in the shop's consistent style.

## Run

```powershell
cd C:\openclaw-products\etsy-printables
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .

etsy generate \
  --concept "minimalist boho wedding invitation suite, eucalyptus accents" \
  --audience "modern brides 25-35, intimate weddings 50-100 guests" \
  --keywords "boho wedding,eucalyptus invitation,modern minimalist,wedding suite" \
  --shop-style "earthy minimalist boho with sage and beige tones" \
  --out listings/2026-04-29-eucalyptus.json
```

## Roadmap

- [ ] Replicate API direct image generation
- [ ] Local SDXL/Flux via ComfyUI integration
- [ ] Etsy API bulk-upload (requires Etsy Developer account)
- [ ] Variation-set generation (one concept → 5 color variants)
- [ ] Mockup compositing (paste design onto product photos)
- [ ] Per-shop brand-style profile (consistent across listings)
