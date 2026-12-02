---
name: motion
description: >
  Design and implement UI motion: micro-interactions, page transitions, choreography,
  spring physics, and animation tokens. Opinionated about when to use CSS vs Framer
  Motion vs GSAP. Reduced motion is a first-class concern, not an afterthought.
  Extends the design-system skill's token set with duration, easing, and spring values.
  Triggers on: "animation", "motion", "transition", "micro-interaction", "framer motion",
  "spring", "animate", "hover effect", "page transition", "stagger", "choreography",
  "/motion", or any request to add or improve animation and interaction design.
user_invocable: true
metadata:
  tags: motion, animation, framer-motion, css, micro-interactions, ux, frontend, design
---

# Motion

Design and implement UI motion that feels intentional, not decorative. This skill covers the full stack: animation tokens, CSS transitions, Framer Motion, spring physics, choreography, and performance. Reduced motion is treated as a requirement from the start.

See reference files for deep dives:
- `references/decision-tree.md`: CSS vs Framer Motion vs GSAP: when to use what
- `references/tokens.md`: motion token system (duration, easing, spring values)
- `references/framer-motion.md`: patterns, variants, layout animation, choreography
- `references/performance.md`: what triggers layout/paint/composite, what to avoid
- `references/principles.md`: 12 animation principles applied to UI

---

## Triggers

- "animation" / "motion" / "transition" / "animate"
- "micro-interaction" / "hover effect" / "spring"
- "page transition" / "stagger" / "choreography"
- "framer motion" / "/motion"

---

## The core decision

Before writing any animation code, answer: **what is this motion communicating?**

| Motion communicates | Good animation | Bad animation |
|--------------------|----------------|---------------|
| Causality | Element follows the cursor / interaction that triggered it | Random bounce on page load |
| Spatial relationship | Element slides from where it came from | Element fades in from nowhere |
| State change | Checkbox fills with a satisfying tick | Nothing, user clicks, state changes silently |
| Hierarchy | Parent completes before children appear | Everything animates simultaneously |
| Continuity | Shared element transitions between pages | Hard cuts between routes |

If motion doesn't communicate one of these things, remove it.

---

## Step 1: Audit existing motion

```bash
# Find all transitions and animations
grep -rn "transition\|animation\|animate\|motion\|spring" \
  --include="*.css" --include="*.scss" \
  --include="*.tsx" --include="*.jsx" \
  --include="*.svelte" . | grep -v "node_modules"

# Check for reduced motion handling
grep -rn "prefers-reduced-motion\|useReducedMotion\|motion.safe" \
  --include="*.css" --include="*.tsx" --include="*.jsx" . | grep -v "node_modules"
```

Flag:
- Animations with no `prefers-reduced-motion` consideration
- Durations over 500ms on UI interactions (feels sluggish)
- `transition: all`, animates everything including layout, causes jank
- Animations that trigger on page load with no user interaction (distracting)
- Missing hover transitions on interactive elements (feels dead)

---

## Step 2: Choose the right tool

See `references/decision-tree.md` for full guidance. Quick rule:

| Situation | Use |
|-----------|-----|
| Simple hover, focus, state changes | **CSS transitions** |
| Entrance/exit animations | **Framer Motion** `<AnimatePresence>` |
| Gesture-driven (drag, swipe, scroll) | **Framer Motion** |
| Complex sequenced choreography | **Framer Motion** variants |
| Canvas / WebGL / particle systems | **GSAP** or custom |
| SVG path animation | **GSAP** or Framer Motion |
| Remotion / video | **Remotion** (separate skill) |

Default to CSS. Reach for Framer Motion when CSS can't do it. GSAP only for truly complex sequences.

---

## Step 3: Set up motion tokens

Extend your `design-system` tokens with motion values. These keep animations consistent across the whole app:

```css
:root {
  /* Duration */
  --duration-instant:  50ms;   /* imperceptible, for colour fills */
  --duration-fast:     100ms;  /* hover states, small toggles */
  --duration-normal:   200ms;  /* most UI interactions */
  --duration-slow:     300ms;  /* larger elements, modals entering */
  --duration-slower:   500ms;  /* page transitions, hero animations */
  --duration-crawl:    800ms;  /* deliberate reveal, onboarding */

  /* Easing */
  --ease-default:  cubic-bezier(0.4, 0, 0.2, 1);   /* standard, good for most things */
  --ease-out:      cubic-bezier(0, 0, 0.2, 1);      /* entering elements */
  --ease-in:       cubic-bezier(0.4, 0, 1, 1);      /* exiting elements */
  --ease-in-out:   cubic-bezier(0.4, 0, 0.2, 1);   /* same as default */
  --ease-bounce:   cubic-bezier(0.34, 1.56, 0.64, 1); /* playful overshoot */
  --ease-snappy:   cubic-bezier(0.2, 0, 0, 1);      /* fast start, gentle end */
  --ease-linear:   linear;                           /* loaders, progress bars */
}

/* Always respect reduced motion */
@media (prefers-reduced-motion: reduce) {
  :root {
    --duration-instant:  0ms;
    --duration-fast:     0ms;
    --duration-normal:   0ms;
    --duration-slow:     0ms;
    --duration-slower:   0ms;
    --duration-crawl:    0ms;
  }
}
```

In Tailwind:
```ts
// tailwind.config.ts
transitionDuration: {
  instant: 'var(--duration-instant)',
  fast: 'var(--duration-fast)',
  normal: 'var(--duration-normal)',
  slow: 'var(--duration-slow)',
},
transitionTimingFunction: {
  default: 'var(--ease-default)',
  out: 'var(--ease-out)',
  bounce: 'var(--ease-bounce)',
  snappy: 'var(--ease-snappy)',
},
```

---

## Step 4: Micro-interactions

The small animations that make an interface feel alive. Each one has a single job.

### Hover / focus (CSS)

```css
/* Button: scale + colour */
.btn {
  transform: scale(1);
  background: var(--color-primary);
  transition:
    transform var(--duration-fast) var(--ease-bounce),
    background var(--duration-fast) var(--ease-default),
    box-shadow var(--duration-fast) var(--ease-default);
}
.btn:hover {
  transform: scale(1.02);
  background: var(--color-primary-hover);
  box-shadow: var(--shadow-glow);
}
.btn:active {
  transform: scale(0.98);
  transition-duration: var(--duration-instant);
}
```

```tsx
/* Tailwind version */
<button className="
  transition-all duration-fast ease-bounce
  hover:scale-[1.02] hover:shadow-glow
  active:scale-[0.98] active:duration-instant
">
```

### Toggle / checkbox

```tsx
// Framer Motion: spring-driven fill
<motion.div
  animate={{ scale: checked ? 1 : 0, opacity: checked ? 1 : 0 }}
  transition={{ type: 'spring', stiffness: 500, damping: 30 }}
/>
```

### Input focus ring

```css
.input {
  box-shadow: 0 0 0 0px var(--color-focus-ring);
  transition: box-shadow var(--duration-fast) var(--ease-out);
}
.input:focus-visible {
  box-shadow: 0 0 0 3px var(--color-focus-ring);
}
```

### Like / favourite button (spring punch)

```tsx
const [liked, setLiked] = useState(false)

<motion.button
  whileTap={{ scale: 0.85 }}
  onClick={() => setLiked(!liked)}
>
  <motion.div
    animate={{ scale: liked ? [1, 1.4, 1] : 1 }}
    transition={{ type: 'spring', stiffness: 400, damping: 15 }}
  >
    <HeartIcon filled={liked} />
  </motion.div>
</motion.button>
```

---

## Step 5: Entrance / exit (Framer Motion)

```tsx
import { motion, AnimatePresence } from 'framer-motion'

// Fade up: good default for cards, content blocks
const fadeUp = {
  hidden: { opacity: 0, y: 12 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.2, ease: [0, 0, 0.2, 1] } },
  exit:    { opacity: 0, y: -8, transition: { duration: 0.15 } },
}

<AnimatePresence mode="wait">
  {visible && (
    <motion.div
      key="content"
      variants={fadeUp}
      initial="hidden"
      animate="visible"
      exit="exit"
    >
      {children}
    </motion.div>
  )}
</AnimatePresence>
```

### Scale in (modals, popovers)

```tsx
const scaleIn = {
  hidden: { opacity: 0, scale: 0.95 },
  visible: {
    opacity: 1, scale: 1,
    transition: { type: 'spring', stiffness: 400, damping: 30 }
  },
  exit: { opacity: 0, scale: 0.95, transition: { duration: 0.15 } },
}
```

### Slide in from edge (drawers, sidebars)

```tsx
const slideRight = {
  hidden: { x: '100%' },
  visible: { x: 0, transition: { type: 'spring', stiffness: 350, damping: 35 } },
  exit:    { x: '100%', transition: { ease: [0.4, 0, 1, 1], duration: 0.2 } },
}
```

---

## Step 6: Choreography (staggered lists)

When multiple elements need to enter together, stagger them so the eye follows a clear path:

```tsx
const container = {
  hidden: {},
  visible: {
    transition: {
      staggerChildren: 0.05,   // 50ms between each child
      delayChildren: 0.1,      // wait 100ms before first child
    },
  },
}

const item = {
  hidden: { opacity: 0, y: 16 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.25, ease: [0, 0, 0.2, 1] } },
}

<motion.ul variants={container} initial="hidden" animate="visible">
  {items.map(item => (
    <motion.li key={item.id} variants={item}>
      {item.content}
    </motion.li>
  ))}
</motion.ul>
```

Rules:
- Stagger delay: 40-80ms. Under 40ms looks simultaneous. Over 80ms feels slow.
- Max stagger count: 8 items. Beyond that, trim or disable stagger.
- Direction: top → bottom for lists, left → right for horizontal layouts

---

## Step 7: Page transitions (Next.js App Router)

```tsx
// app/template.tsx: use template.tsx not layout.tsx for per-page animation
'use client'
import { motion } from 'framer-motion'

export default function Template({ children }: { children: React.ReactNode }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -8 }}
      transition={{ duration: 0.2, ease: [0, 0, 0.2, 1] }}
    >
      {children}
    </motion.div>
  )
}
```

For shared element transitions between pages, use Framer Motion's `layoutId`:

```tsx
// On the list page
<motion.div layoutId={`card-${id}`} className="...">

// On the detail page: same layoutId, Framer Motion morphs between them
<motion.div layoutId={`card-${id}`} className="...">
```

---

## Step 8: Reduced motion

Never an afterthought. The pattern:

```tsx
// Framer Motion: useReducedMotion hook
import { useReducedMotion } from 'framer-motion'

function AnimatedCard() {
  const reduced = useReducedMotion()

  return (
    <motion.div
      initial={{ opacity: 0, y: reduced ? 0 : 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: reduced ? 0 : 0.2 }}
    >
```

```css
/* CSS: blanket disable */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    scroll-behavior: auto !important;
  }
}
```

Rules:
- Never remove opacity transitions for reduced motion, fades are fine
- Remove transforms (translate, scale, rotate): these cause vestibular issues
- Remove looping animations completely
- Keep loading spinners but reduce their speed

---

## Spring physics quick reference

| Feel | stiffness | damping | mass |
|------|-----------|---------|------|
| Snappy (most UI) | 400 | 30 | 1 |
| Bouncy (playful) | 300 | 15 | 1 |
| Gentle (content) | 200 | 25 | 1 |
| Sluggish (heavy) | 150 | 20 | 2 |
| Overdamped (no bounce) | 400 | 50 | 1 |

Add `visualDuration` and `bounce` shorthand (Framer Motion 10+):

```tsx
transition={{ type: 'spring', visualDuration: 0.3, bounce: 0.25 }}
// visualDuration: how long it feels (seconds)
// bounce: 0 = no bounce, 0.5 = medium, 1 = very bouncy
```
