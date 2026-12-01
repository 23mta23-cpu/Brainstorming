---
name: claude-drawing
description: Paint images with code (Python, numpy + Pillow) instead of an image model — 83 styles (flat vector, storybook, cartoon, gouache, watercolour, paper collage, soft 3D, letterpress, chalkboard …), reproducible with a seed, optional draw-on animation stages. Use for thumbnails, episode cover cards, title cards, backgrounds and props for bang-motion scenes, and any still where exact composition matters or no image credits should be spent. Not for consistent character acting shots of a drama series.
---

# Claude Drawing (vendored, trimmed)

Upstream: https://github.com/cloveric/claude-drawing-skill @ 6af36dc (MIT, see `LICENSE`).
The original Chinese SKILL.md is ~720 KB and lives here as `REFERENCE.md`.
**Never read `REFERENCE.md` whole** — grep it by section or class name.
The example images, GIFs and `docs/thumbs` were not vendored. The example scripts `examples/*.py` were.

## Workflow (translated from REFERENCE.md §一)

1. **Plan the composition first.**
   - Layers far → mid → subject → foreground.
   - One focal point.
   - Enough empty space.
   - One or two accent colours.
   - Where any text sits.
   - The picture must illustrate the content, not be a random scene.
2. **Pick a style.** Each row of `docs/STYLES.md` names the module and class (`lib/<module>.py` · `<Class>`).
3. **Copy the closest example.** Copy `examples/<module>*.py` and rewrite the scene.
4. **Render and look at the PNG yourself.** Run `python3 scene.py out.png`.
   - Open it with Read and check it against that style's pitfall list.
   - Usually 2–4 rounds, fixing the most visible problem each round.
5. **Deliver** as JPG at quality 92.
   - For a draw-on animation, add `--stages DIR`. It writes one snapshot per `stage('name')`.

## Where to look in REFERENCE.md

| Need | Command |
|---|---|
| API of one class | `grep -n "\`FlatVector\`" REFERENCE.md`, then read ~25 lines from there (API index: lines 206–1477) |
| Pitfalls for a style | `grep -n "FlatVector\|扁平矢量" REFERENCE.md`, then read the hit inside lines 1478–2867 |
| Animation / GIF rules | lines 2868–3007 |
| File list | lines 3008– |

## Setup

- Install: `pip install -r requirements.txt` (numpy, Pillow).
- Fonts: some styles look for Latin system fonts via `core.latin_font`. Override with `INKPAINT_FONT_<STYLE>`. Text in Arabic script needs a font that supports it.
- **Run Python with the skill's `lib` on the path:**

```python
import sys; sys.path.insert(0, "<this skill>/lib")
from flatvector import FlatVector
```

## Use in this project (halal-serie)

- Episode cover and thumbnail, 1080×1920, at most one short title line.
- Title card or background plate that bang-motion animates over.
- Every image must pass `../halal-serie/references/halal-richtlinie.md`.
