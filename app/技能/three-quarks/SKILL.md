---
name: three-quarks
description: "用 three.quarks 为 Three.js 或 React Three Fiber 添加粒子系统，包括火焰、烟雾、爆炸、拖尾和环境粒子。用于粒子发射、生命周期、行为与批量渲染。"
metadata:
  origin: local-adapter
---

# three.quarks particles

Read [integration notes](references/official.md). This local adapter covers the particle library, not an installed rendering application.

Inspect the existing Three.js version, renderer, package manager, and animation loop. Use `three.quarks` with vanilla Three.js or the documented `quarks.r3f` integration with React Three Fiber. Check their peer requirements before installing packages. Treat WebGL and WebGPU as distinct integration paths.

Specify the effect by emitter shape, emission rate or bursts, lifetime, initial speed, size/color curves, material, and space. Decide whether particles follow the emitter or remain in world space. Keep one `BatchedRenderer` for related systems, add emitters to the scene, and register each particle system with that renderer.

Update the batch renderer once per animation frame with delta in seconds. In React, retain systems across renders, use the existing frame loop, and remove registrations on unmount. For seeking or offline video, use a fixed timestep with reproducible initialization; rebuild and advance to the target time if the simulation cannot seek backwards.

Control particle count, transparent overdraw, texture size and resolution together. Check both dense overlap and low-end performance. When changing materials or removing an effect, clean up owned resources without disposing shared assets still in use.

Deliver the effect configuration and runnable integration. Verify start, burst peak, steady state, shutdown, and cleanup; measure performance rather than promising a frame rate.
