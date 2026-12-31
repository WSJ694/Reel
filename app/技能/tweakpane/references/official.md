# Official API

Checked 2026-12-12:

- https://github.com/cocopon/tweakpane
- https://tweakpane.github.io/docs/quick-tour/
- https://tweakpane.github.io/docs/api/classes/Pane.html

```javascript
import { Pane } from 'tweakpane';

const params = { speed: 1, color: '#ff6633', paused: false };
const pane = new Pane({ title: 'Animation' });
pane.addBinding(params, 'speed', { min: 0, max: 3, step: 0.01 });
pane.addBinding(params, 'color');
pane.addBinding(params, 'paused');
pane.on('change', () => updateScene(params));
// On teardown: pane.dispose();
```

Provide `updateScene` from the application. `addBinding(value, key, {readonly: true})` supports monitoring; documented options include graph views. Use `pane.refresh()` when externally changing values requires immediate display refresh. Inspect the current API before using plugin-specific blades or migrating older preset functions.
