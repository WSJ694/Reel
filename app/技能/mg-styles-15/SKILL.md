---
name: mg-styles-15
description: "用 15 种可复现的动态设计风格制作代码动画。用于选择或执行扁平、线稿、等距、3D、逐帧、拼贴、液体、形变、包豪斯、蒸汽波、玻璃、综艺花字、贴纸、像素或 HUD 风格。"
metadata:
  origin: local-adapter
---

# 15 motion design styles

This is a local skill adapted from Vincentwei1021/mg-styles-15, not an upstream SKILL.md. Read [sources and workflow](references/official.md) for provenance and rendering requirements.

Choose the user's requested style. If none is specified, recommend one from the subject and medium. Load only its prompt:

| Style | Reference |
|---|---|
| Flat vector | [01-flat-vector](references/prompts/01-flat-vector.md) |
| Line art | [02-line-art](references/prompts/02-line-art.md) |
| Isometric | [03-isometric](references/prompts/03-isometric.md) |
| 3D render | [04-3d-render](references/prompts/04-3d-render.md) |
| Cel animation / line boil | [05-cel-boil](references/prompts/05-cel-boil.md) |
| Collage | [06-collage](references/prompts/06-collage.md) |
| Liquid | [07-liquid](references/prompts/07-liquid.md) |
| Shape morph | [08-morph](references/prompts/08-morph.md) |
| Bauhaus | [09-bauhaus](references/prompts/09-bauhaus.md) |
| Synthwave / VHS | [10-synthwave](references/prompts/10-synthwave.md) |
| Aurora / glass | [12-aurora-glass](references/prompts/12-aurora-glass.md) |
| Variety captions | [18-hanazi](references/prompts/18-hanazi.md) |
| Sticker explainer | [19-paperclip](references/prompts/19-paperclip.md) |
| Pixel art | [20-pixel](references/prompts/20-pixel.md) |
| HUD / FUI | [22-hud](references/prompts/22-hud.md) |

Adapt the creative seed, brand, copy, palette, duration, and aspect ratio to the user's brief. Retain the selected style's signature techniques. Example prompts' brands, aspect ratios, music, scores, and rigid timelines are examples; the user's choices take priority.

For browser rendering, make every frame a deterministic function of time, such as `window.renderAt(t)`. Keep visual and audio events on the same cue sheet. Sample the beginning, transition, peak, and ending, then review the full-speed render. Use [rubric](references/rubric.md) to find concrete defects; report measured checks separately from visual judgments. Use [template](references/template.md) only when defining a new style.

Deliver source, render, and the actual output settings. If only a prompt or concept was requested, stop at that deliverable.
