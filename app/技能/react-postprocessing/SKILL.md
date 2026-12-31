---
name: react-postprocessing
description: "在 React Three Fiber 场景中使用 @react-three/postprocessing 添加辉光、景深、暗角、噪点、色差等后期效果，并检查画质与性能。"
metadata:
  origin: local-adapter
---

# React Three Fiber postprocessing

Read [official setup and example](references/official.md). Inspect React, Three.js, React Three Fiber and renderer versions before editing the effect stack.

Mount `EffectComposer` inside the existing R3F `Canvas`. Import React components from `@react-three/postprocessing`, not the vanilla package. Check package peer dependencies against the project's lockfile. Do not change renderer or color management just to copy an example.

Start from a correct base render, then add only effects serving the visual brief. Tune exposure and emissive intensity with bloom; set focus from scene scale for depth of field; check whether grain, vignette and chromatic aberration damage small text or UI. Avoid double tone mapping or duplicate composers. Confirm which effects require normal/depth buffers in the installed version.

Expose useful effect parameters through the project's existing controls. Keep objects and values stable where needed and respect reduced-motion settings for time-varying effects. Assess the full-resolution output and target-device GPU cost; downsample expensive effects when appropriate.

Compare effect-enabled and base frames at the same camera, time and exposure. Deliver the component changes, parameter choices and observed performance or rendering limitations.
