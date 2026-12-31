# Official integration

Checked 2026-12-12:

- https://github.com/Alchemist0823/three.quarks
- https://quarks.art/
- https://github.com/Alchemist0823/three.quarks/tree/master/packages/quarks.r3f

The main package is `three.quarks`; the React adapter is `quarks.r3f`.

```javascript
import { BatchedRenderer, QuarksLoader, QuarksUtil } from 'three.quarks';

const batch = new BatchedRenderer();
scene.add(batch);
const loader = new QuarksLoader();
loader.load('effects/effect.json', (effect) => {
  QuarksUtil.addToBatchRenderer(effect, batch);
  scene.add(effect);
});
// In the project's existing animation loop:
// batch.update(deltaSeconds);
// renderer.render(scene, camera);
```

For procedural creation, the documented API includes `ParticleSystem`, `ConstantValue`, `IntervalValue`, `ConstantColor`, emitter shapes, and `RenderMode`. `scene.add(system.emitter)` and `batch.addSystem(system)` serve different purposes; both are required. Check the installed type definitions for disposal methods and version-specific constructor fields.

The README documents a separate WebGPU import path and renderer initialization. Do not mix the WebGL batch renderer with a WebGPU application by changing only a renderer name.
