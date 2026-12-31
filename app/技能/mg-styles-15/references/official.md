# Sources and execution

Adapted on 2026-12-12 from the author's repository:

- https://github.com/Vincentwei1021/mg-styles-15
- https://github.com/Vincentwei1021/mg-styles-15/blob/main/README.md
- https://github.com/Vincentwei1021/mg-styles-15/tree/main/prompts

The 15 prompt files, template, and rubric are bundled under the upstream MIT license, preserved in `../LICENSE`. They reference optional source demos and tools in the repository; those large demos, fonts, sample packs, and render harness are not bundled here.

The documented web pipeline implements `window.renderAt(t)`, captures frames with headless Chrome, synthesizes audio on the same cues, then encodes with FFmpeg. The repository's documented source runtime uses Node 22.12+, Python 3.11+, Chrome, and FFmpeg; the 3D example additionally uses Blender. Check the actual installed versions and project requirements before configuring dependencies. The original default is a 10-second film, but use the user's requested duration.

If the repository harness is needed, obtain its source in the user's project and inspect its current README before invoking it. Set `MG_CHROME` to the actual Chrome executable on Windows when required. Resolve paths relative to the project. Reuse assets only with their corresponding licenses and preserve attribution where required.
