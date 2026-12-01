---
name: code-animation
description: Hand-painted 2D character animation written in code (p5.js + p5.brush), rendered frame by frame to MP4, with no image or video model. Use for path B of halal-serie (code-animated scenes or episodes), animated character intros, or whenever exact control and zero generation cost matter more than render time. Read ANIMATION_GUIDE.md before drawing anything.
---

# Code-Animation (vendored ClaudeAnimationBase, trimmed)

Upstream: https://github.com/JohnHeibel/ClaudeAnimationBase @ 0ac8bf2 (MIT, © 2026 John Heibel, see `LICENSE`).
`docs/` (the model sheets) was not vendored. To rebuild it:
`node render.mjs --loop=emotions --sheet=1 --cols=1 --w=1920 --out=docs/emotions.jpg` (and `--loop=views`).

## Rules for this project

- **Clawd, the orange demo character, belongs to Anthropic.** Use it only for tests. Characters in a series are always our own designs, painted with the same tools.
- Guide rule 2 ("no text") stays. Subtitles and the vote cards are added at assembly (halal-serie, steps 6–7).
- `halal-serie/references/halal-richtlinie.md` and `story-standard.md` apply to every scene.

## Setup (cloud container)

```bash
npm install                      # p5, p5.brush, puppeteer-core; node_modules is gitignored
node render.mjs --clip --range=0:2 --chrome=/opt/pw-browsers/chromium --out=out/test.mp4
```

## Measured speed

- **Test setup:** this container (4 CPU, no GPU), 1920×1080, demo scene with watercolour fills.
- **Result:** ~10 s per frame, the same with default GL and with `--soft-gl`.
- **Consequence:** a 90 s episode at 24 fps is 2,160 frames, about 6 h with one worker.
- **Ways to go faster:**
  - Parallel frames with `--frames --workers=4` (not measured).
  - Avoid watercolour fills (the guide recommends this on weak graphics).
  - Render on a machine with a GPU.

## 9:16

Three places change to 1080×1920:
- `const W, H` in `src/core.js`
- the `<canvas>` in `studio.html`
- `--window-size` in `render.mjs`

## Dialogue (not built yet)

- Mouth shapes come from the loudness envelope of each TTS line, measured per frame from the WAV, e.g. with ffmpeg `astats`/`ebur128` or by reading the samples.
- They are driven through the character's mouth parameter.
- Build this in the pilot, then document it here.
