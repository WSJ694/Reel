# Official references and minimal scene

Checked 2026-12-12:

- https://github.com/ManimCommunity/manim
- https://docs.manim.community/en/stable/installation.html
- https://docs.manim.community/en/stable/tutorials/quickstart.html

For an isolated project, install the `manim` package in that project's environment after inspecting the documented platform dependencies. Prefer `python -m manim` so the selected interpreter is explicit.

```python
from manim import Scene, Circle, Square, Create, ReplacementTransform

class ShapeChange(Scene):
    def construct(self):
        circle = Circle()
        square = Square()
        self.play(Create(circle))
        self.play(ReplacementTransform(circle, square), run_time=1.5)
        self.wait(0.5)
```

```text
python -m manim -ql scene.py ShapeChange
python -m manim -qh scene.py ShapeChange
```

Manim Community `Transform(a, b)` changes `a` to resemble `b`; it does not automatically replace the Python/scene object with `b`. Preview-first catches this common source of later animation errors. Use the documentation matching the installed version for renderer settings and CLI options.
