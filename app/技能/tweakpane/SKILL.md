---
name: tweakpane
description: "用 Tweakpane 给网页、Three.js 场景或生成艺术添加参数面板、滑杆、颜色选择、按钮与监控。用于实时调节动画并保存可复现参数。"
metadata:
  origin: local-adapter
---

# Tweakpane controls

Read [API notes](references/official.md). Check the installed Tweakpane major version before editing controls: modern examples use `addBinding`; older snippets using `addInput` may not apply.

Keep a clear parameter object containing meaningful, bounded values. Construct the pane once after the DOM is available. Bind sliders with units, sensible ranges and step sizes, color fields, booleans, or explicit option lists. Group controls by the user's creative task.

Use change callbacks to update expensive scene resources deliberately; do not rebuild geometry on every frame. For values updated outside the pane, refresh the display or use the documented readonly monitoring options. In React, create the pane in an effect and dispose it during cleanup to avoid duplicates under remounts.

For reproducible renders, save plain application parameters with a version field, not transient control objects. Validate incoming preset values and exclude credentials or unrelated app state. Keep the control panel outside exported art unless the user wants it visible.

Verify slider endpoints, changes, reset behavior, resizing and remount cleanup. Report the control location and how to save or restore parameter values.
