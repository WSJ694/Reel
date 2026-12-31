---
name: manim
description: "用 Manim Community 制作数学公式、几何图形、函数曲线与教学动画，编写 Scene 并渲染视频。用于数学演示和公式变换。"
metadata:
  origin: local-adapter
---

# Manim Community animations

This local adapter follows Manim Community, whose API differs from ManimGL. Read [official API notes](references/official.md) before setup or when choosing transformations.

Inspect the project's Python environment and Manim version. Reuse its environment; otherwise configure a project virtual environment when execution is needed. Do not install or switch Manim variants implicitly. `MathTex` and `Tex` require a working LaTeX toolchain; `Text` uses Pango and suitable installed fonts.

Turn the explanation into short scenes with an explicit mathematical claim, visual objects, and the transformations that demonstrate the claim. Preserve the actual equations and domains. Use `Axes.plot` for functions and groups for related labels. Use `TransformMatchingTex` when semantic formula parts should correspond; use `ReplacementTransform` when the destination must replace the original scene object. After ordinary `Transform`, keep referring to the source object.

Implement a `Scene` or `ThreeDScene` with `construct()`. Use `self.play(..., run_time=...)`, `self.wait(...)`, and trackers/updaters for genuine continuous dependence. Avoid regenerating an entire scene every frame when an updater suffices.

Render a low-quality preview of the selected scene, inspect label collisions, formula correctness, motion and reading time, then render the requested resolution and frame rate. State output location and any missing fonts or LaTeX dependency. Do not describe a render as tested unless it was produced and inspected.
