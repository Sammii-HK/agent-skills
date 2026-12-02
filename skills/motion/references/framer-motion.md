# Framer Motion Patterns

## Installation

```bash
npm install framer-motion
```

## Core concepts

### motion components

Any HTML element becomes animatable by prefixing with `motion.`:

```tsx
import { motion } from 'framer-motion'

<motion.div animate={{ opacity: 1 }} />
<motion.button whileHover={{ scale: 1.05 }} />
<motion.span initial={{ y: -10 }} animate={{ y: 0 }} />
```

### Variants (the right way to organise animations)

Variants keep animation logic out of JSX and make choreography easy:

```tsx
const card = {
  hidden: { opacity: 0, y: 16 },
  visible: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.2, ease: [0, 0, 0.2, 1] }
  },
  exit: { opacity: 0, y: -8, transition: { duration: 0.15 } },
}

<motion.div variants={card} initial="hidden" animate="visible" exit="exit">
```

Variants propagate to children automatically: parent sets `initial`/`animate`, children just declare `variants`:

```tsx
const container = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.06 } },
}

const item = {
  hidden: { opacity: 0, x: -12 },
  visible: { opacity: 1, x: 0 },
}

<motion.ul variants={container} initial="hidden" animate="visible">
  {items.map(i => (
    <motion.li key={i.id} variants={item}>{i.name}</motion.li>
  ))}
</motion.ul>
```

### AnimatePresence (enter/exit)

Required for exit animations. Without it, exiting elements just disappear:

```tsx
import { motion, AnimatePresence } from 'framer-motion'

<AnimatePresence mode="wait">
  {show && (
    <motion.div
      key="modal"                          // key required for AnimatePresence
      initial={{ opacity: 0, scale: 0.96 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.96 }}
      transition={{ type: 'spring', stiffness: 400, damping: 30 }}
    />
  )}
</AnimatePresence>
```

`mode="wait"`: exits the old element before entering the new one (good for page transitions).
`mode="popLayout"`: removes the exiting element from layout immediately (good for lists).
`mode="sync"` (default): enter and exit simultaneously.

### whileHover / whileTap / whileFocus

Gesture shortcuts that handle enter/leave automatically:

```tsx
<motion.button
  whileHover={{ scale: 1.03, boxShadow: '0 0 20px rgba(132,88,216,0.3)' }}
  whileTap={{ scale: 0.97 }}
  whileFocus={{ outline: '2px solid var(--color-primary)' }}
  transition={{ type: 'spring', stiffness: 400, damping: 25 }}
>
```

## Layout animation

Automatically animates layout changes (reflows, grid changes, list reorders):

```tsx
// Add layout prop: Framer Motion handles the FLIP animation
<motion.div layout>
  {/* Content that changes size/position */}
</motion.div>

// layout="position": only animates position, not size (more performant)
<motion.div layout="position">

// layoutId: shared element transitions between components/pages
// When the same layoutId mounts elsewhere, Framer morphs between them
<motion.div layoutId={`card-${id}`} className="thumbnail" />
// ... on another page ...
<motion.div layoutId={`card-${id}`} className="full-card" />
```

## useMotionValue and useTransform (scroll-linked, drag)

```tsx
import { useMotionValue, useTransform, motion } from 'framer-motion'

// Drag with constrained axis
const x = useMotionValue(0)
const opacity = useTransform(x, [-100, 0, 100], [0, 1, 0])

<motion.div drag="x" style={{ x, opacity }} dragConstraints={{ left: -100, right: 100 }} />
```

```tsx
// Scroll-linked parallax
import { useScroll, useTransform } from 'framer-motion'

const { scrollYProgress } = useScroll()
const y = useTransform(scrollYProgress, [0, 1], ['0%', '50%'])

<motion.div style={{ y }}>Parallax element</motion.div>
```

## useAnimationControls (imperative)

```tsx
import { useAnimationControls, motion } from 'framer-motion'

const controls = useAnimationControls()

// Trigger programmatically
await controls.start({ x: 100, opacity: 0 })
controls.start('visible')   // use a named variant
controls.stop()

<motion.div animate={controls} variants={myVariants} />
```

## Reduced motion

```tsx
import { useReducedMotion } from 'framer-motion'

function AnimatedCard() {
  const reduced = useReducedMotion()

  const variants = {
    hidden: { opacity: 0, y: reduced ? 0 : 16 },
    visible: { opacity: 1, y: 0 },
  }

  return <motion.div variants={variants} initial="hidden" animate="visible" />
}
```

## Common patterns

### Toast / notification enter + exit

```tsx
const toast = {
  hidden: { opacity: 0, y: 50, scale: 0.95 },
  visible: { opacity: 1, y: 0, scale: 1, transition: { type: 'spring', stiffness: 350, damping: 28 } },
  exit: { opacity: 0, scale: 0.9, transition: { duration: 0.15 } },
}
```

### Accordion expand/collapse

```tsx
<motion.div
  initial={{ height: 0, opacity: 0 }}
  animate={{ height: 'auto', opacity: 1 }}
  exit={{ height: 0, opacity: 0 }}
  transition={{ duration: 0.25, ease: [0.4, 0, 0.2, 1] }}
  style={{ overflow: 'hidden' }}
>
  {content}
</motion.div>
```

### Number counter

```tsx
import { useSpring, useTransform, motion } from 'framer-motion'

function Counter({ value }: { value: number }) {
  const spring = useSpring(value, { stiffness: 100, damping: 30 })
  const display = useTransform(spring, v => Math.round(v).toLocaleString())
  return <motion.span>{display}</motion.span>
}
```

## Performance tips

- Use `layout` sparingly: it forces reflow on every frame during animation
- Prefer `transform` and `opacity` in animate prop over layout-affecting properties
- For long lists, use `layoutId` only on the items that actually transition
- `will-change: transform` is set automatically by Framer Motion on animated elements, don't add it yourself
