---
name: spring-pointer-ui
description: Build cursor-reactive React components the Prism way, where one shared pointer store broadcasts cursor position to every component, colour is mapped from pointer position (cool on the left, warm on the right), and all motion comes from hand-rolled spring equations on requestAnimationFrame with no CSS transitions, no animation library and zero runtime dependencies, while respecting prefers-reduced-motion and keyboard focus. Includes a minimal usePointer, useSpring, pointer store and colour function in TypeScript. Use when building interactive UI components, glow or spotlight effects, toggles, buttons, cards, docks or menus that should feel alive, when asked for "spring physics", "cursor-reactive", "magnetic" or "pointer-following" UI, or when replacing framer-motion or CSS transitions with physics.
---

# Spring pointer UI

A way of building components where nothing is static: every element responds to where the pointer is, colour shifts across the page as it moves, and motion settles on real springs. It is the technique behind Prism, a public MIT component library. Live examples: https://prism.sammii.dev. Source: https://github.com/Sammii-HK/prism.

## When to use

- Interactive components that should feel physical: toggles, sliders, docks, cards, menus, inputs with a glow.
- Replacing `framer-motion`, `react-spring` or CSS `transition` with a few lines of physics you control.
- A page where many components should react to the pointer together without each adding listeners.

Skip it for dense data UI or forms where motion would distract. Motion is a feature here, not decoration.

## The three parts

1. **One shared pointer** (`reference/pointer-store.ts`). One `pointermove`, `pointerdown` and `focusin` listener for the whole page, attached on the first subscriber and removed after the last. Every component reads the same point, so colour and motion stay in sync across the page and adding components adds no listeners.
2. **Colour from position** (`reference/colour.ts`). `pointerColour(xPc, yPc, time)` maps pointer percent to a soft pastel: x drives red against blue, y drives green, every channel floors at 140 so text stays readable. Every component samples the same field, which is what makes the page feel like one surface. `proximity(rect, x, y)` gives 0 to 1 closeness for glows.
3. **Springs on rAF** (`reference/spring.ts`, `reference/react.ts`). `stepSpring` integrates `a = k(target - x) - d v` with semi-implicit Euler. `useSpring(getTarget, onFrame, config)` runs one rAF loop per component, writes styles straight to the DOM in `onFrame`, and sleeps when the spring is at rest and its target has stopped moving.

## Steps to build a component

1. Decide what moves (position, scale, glow strength) and give each one a spring. Pick a preset: `snappy` (k 180, d 16) for small controls with a little overshoot, `glow` (k 120, d 18) for intensity, `gentle` (k 90, d 20) for larger surfaces.
2. Keep spring state in a ref. Never in React state.
3. In `onFrame`, write `transform`, `opacity`, `box-shadow` or a CSS variable directly on the element ref. Animate `transform` and `opacity` for movement; they skip layout.
4. Read colour from `pointerColour` with the smoothed pointer from `usePointer()` and set it as a CSS variable, so CSS can use it anywhere.
5. Make it accessible first: a real `<button role="switch" aria-checked>` or native input underneath, visible focus, and keyboard focus moves the pointer point (the store does this).
6. Test with reduced motion turned on in the OS: the component must still work and still change colour, with no movement.

## Example: a toggle

```tsx
import { useRef } from 'react';
import { usePointer, useSpring } from './react';
import { pointerColour, rgba } from './colour';
import { SPRINGS } from './spring';

export function Toggle({ on, onChange }: { on: boolean; onChange: (v: boolean) => void }) {
  const track = useRef<HTMLButtonElement>(null);
  const thumb = useRef<HTMLSpanElement>(null);
  const pointer = usePointer();
  const onRef = useRef(on);
  onRef.current = on;

  const { wake } = useSpring(() => (onRef.current ? 24 : 0), (x) => {
    thumb.current!.style.transform = `translateX(${x}px)`;
    const c = pointerColour(pointer.current!.xPc, pointer.current!.yPc);
    track.current!.style.setProperty('--fill', rgba(c, (x / 24) * 0.4));
  }, SPRINGS.snappy, on ? 24 : 0);

  return (
    <button ref={track} role="switch" aria-checked={on} className="toggle"
      onClick={() => { onChange(!on); requestAnimationFrame(wake); }}>
      <span ref={thumb} className="thumb" />
    </button>
  );
}
```

CSS gives `.toggle` a `background: var(--fill)` and no `transition` property at all.

## The rules, and why

- **No CSS transitions or animation libraries.** A transition restarts on every change and cannot carry velocity, so an interrupted animation snaps. A spring keeps its velocity and redirects smoothly. Owning the equation also means zero dependencies and nothing to upgrade.
- **One listener for the page.** Forty components with forty `pointermove` listeners and forty state updates per event is how pages stutter. One store, read from refs, costs one handler.
- **Never set React state per frame.** Re-rendering at 60 or 120 fps is the main cause of jank in animated React. Write to the DOM in the rAF callback.
- **Integrate by real `dt`, capped.** Frame rates vary (60, 120, throttled), so stepping by a fixed 1/60 runs fast on a 120 Hz screen. A backgrounded tab can return a 2 second gap; `stepSpring` sub-steps at 1/30 s so it never explodes.
- **Sleep at rest.** A loop that never stops drains batteries. The hook stops when settled and wakes on the next pointer event or `wake()`.
- **prefers-reduced-motion is read live, every frame.** With it on, springs jump straight to their target and the colour drift clock stops (pass `time = 0`), but colour still follows the user, because colour is information, not motion.
- **Keyboard focus counts as the pointer.** Otherwise keyboard users get a static, lesser interface.
- **Colour floors at 140 per channel.** Pastels stay light enough for dark text and never go muddy in the corners.

## Files

```
reference/spring.ts         stepSpring, isAtRest, smooth, SPRINGS presets
reference/colour.ts         pointerColour, rgba, proximity
reference/pointer-store.ts  createPointerStore, pointerStore, prefersReducedMotion
reference/react.ts          usePointer, useSpring (needs React 18+)
```

Copy them into a project; there are no other dependencies. Tests cover the physics, colour and store without a browser:

```bash
node --test skills/spring-pointer-ui/tests/spring-pointer.test.ts   # Node 22.18+ or 23.6+
```

## Rules for the agent

- Tune constants by eye in the browser, not by formula alone. Change one value at a time and watch it.
- Every component you build this way must work with motion off and with the keyboard alone. Check both before calling it done.
- Do not add `framer-motion`, `react-spring`, GSAP or `transition:` to "help". If a spring feels wrong, change stiffness or damping.
