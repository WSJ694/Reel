# Package and example

Checked 2026-12-12:

- https://github.com/pmndrs/react-postprocessing
- https://docs.pmnd.rs/react-postprocessing
- https://pmndrs.github.io/postprocessing/public/docs/

Package: `@react-three/postprocessing`. Verify its current peer dependencies before installing it into an existing R3F project.

```jsx
import { EffectComposer, Bloom, Noise, Vignette } from '@react-three/postprocessing';

export function Finish() {
  return (
    <EffectComposer>
      <Bloom luminanceThreshold={0.9} luminanceSmoothing={0.2} />
      <Noise opacity={0.015} />
      <Vignette eskil={false} offset={0.2} darkness={0.5} />
    </EffectComposer>
  );
}
```

Mount `Finish` inside `Canvas`. Values above are starting points, not a universal film look. The underlying `postprocessing` library can combine compatible effects into passes; extra effects still carry GPU and memory costs. Use installed component types for available props and depth/normal requirements.
