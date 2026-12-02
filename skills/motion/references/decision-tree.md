# CSS vs Framer Motion vs GSAP: When to Use What

## Decision tree

```
Is this a simple hover, focus, or active state?
  └─ YES → CSS transition. Always. Don't install Framer Motion for this.
  └─ NO ↓

Does the element enter or exit the DOM?
  └─ YES → Framer Motion AnimatePresence
  └─ NO ↓

Is it gesture-driven? (drag, swipe, scroll velocity)
  └─ YES → Framer Motion (useMotionValue, useDrag, useScroll)
  └─ NO ↓

Does it need shared element transitions between pages/states?
  └─ YES → Framer Motion layoutId
  └─ NO ↓

Is it a complex sequenced timeline? (SVG paths, scroll-triggered story)
  └─ YES → GSAP
  └─ NO ↓

Default to Framer Motion variants for anything else.
```

## CSS transitions: use for

- Button hover, focus, active states
- Colour changes, shadow changes, border changes
- Simple scale/opacity on hover
- Input focus rings expanding
- Underline width expanding
- Background colour on toggle

```css
.btn {
  transition:
    background var(--duration-fast) var(--ease-default),
    transform var(--duration-fast) var(--ease-bounce),
    box-shadow var(--duration-fast) var(--ease-default);
}
.btn:hover { background: var(--color-primary-hover); transform: scale(1.02); }
.btn:active { transform: scale(0.98); transition-duration: var(--duration-instant); }
```

**Never use `transition: all`**, it animates width, height, and layout properties which cause reflows. Always specify properties.

## CSS animations: use for

- Loading spinners (infinite rotation)
- Pulsing/breathing effects on skeleton loaders
- Attention-grabbing elements (once, not looping)
- Subtle background movement

```css
@keyframes spin { to { transform: rotate(360deg) } }
.spinner { animation: spin 0.8s linear infinite; }

@keyframes pulse {
  0%, 100% { opacity: 1 }
  50% { opacity: 0.5 }
}
.skeleton { animation: pulse 1.5s ease-in-out infinite; }
```

## Framer Motion: use for

- Elements entering/exiting the DOM (modals, toasts, dropdowns, drawers)
- Drag and drop
- Scroll-linked animations (`useScroll`, `useTransform`)
- Spring physics that CSS can't do
- Staggered list entrances
- Page transitions
- Shared element transitions (`layoutId`)
- Gesture responses with momentum

**Installation:**
```bash
npm install framer-motion
```

**Minimal setup:**
```tsx
import { motion, AnimatePresence } from 'framer-motion'

// Animate a div
<motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} />

// Animate on enter/exit
<AnimatePresence>
  {show && <motion.div exit={{ opacity: 0 }} />}
</AnimatePresence>
```

## GSAP: use for

- SVG path drawing animations
- Complex scroll-triggered narratives (ScrollTrigger)
- Canvas animations
- Anything requiring a precise timeline with callbacks
- Lottie-style motion graphics in the browser
- When you need sub-frame control

**When NOT to use GSAP:** most UI interactions. GSAP is powerful but adds ~30kb and requires an imperative style that doesn't compose well with React state.

```bash
npm install gsap
```

## What NOT to do

| Anti-pattern | Why |
|-------------|-----|
| Framer Motion for CSS hover states | Unnecessary bundle, worse performance |
| `transition: all` | Animates layout properties, causes jank |
| Animating `width`/`height`/`top`/`left` | Triggers reflow, use `transform: scale/translate` |
| Duration > 500ms on UI interactions | Feels slow, users click again |
| Looping animations on load | Distracting, inaccessible, annoying |
| Different easing for different states | Pick one per type and be consistent |
| Animating on every scroll tick | Use `IntersectionObserver`, not scroll events |
