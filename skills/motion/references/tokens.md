# Motion Tokens

Motion tokens give every animation in the app a consistent vocabulary. Add these to your `design-system` tokens file alongside colour and spacing.

## CSS custom properties

```css
:root {
  /* ─── Duration ─────────────────────────────────────────── */
  --duration-instant:  50ms;   /* colour fills, imperceptible state changes */
  --duration-fast:     100ms;  /* hover states, small toggles */
  --duration-normal:   200ms;  /* most UI interactions, default */
  --duration-slow:     300ms;  /* larger elements, modals entering */
  --duration-slower:   500ms;  /* page transitions, hero reveals */
  --duration-crawl:    800ms;  /* deliberate onboarding animations */

  /* ─── Easing ────────────────────────────────────────────── */
  --ease-default:  cubic-bezier(0.4, 0, 0.2, 1);    /* standard, fast start, smooth end */
  --ease-out:      cubic-bezier(0, 0, 0.2, 1);       /* elements entering, ease out */
  --ease-in:       cubic-bezier(0.4, 0, 1, 1);       /* elements exiting, ease in */
  --ease-bounce:   cubic-bezier(0.34, 1.56, 0.64, 1);/* playful overshoot, buttons, toggles */
  --ease-snappy:   cubic-bezier(0.2, 0, 0, 1);       /* fast start, very gentle end */
  --ease-spring:   cubic-bezier(0.175, 0.885, 0.32, 1.275); /* spring-like, no library needed */
  --ease-linear:   linear;                            /* loaders, progress bars */
}

/* ─── Reduced motion override ───────────────────────────── */
/* Set all durations to 0: tokens propagate everywhere     */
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

## Tailwind config extension

```ts
// tailwind.config.ts
export default {
  theme: {
    extend: {
      transitionDuration: {
        instant: 'var(--duration-instant)',
        fast: 'var(--duration-fast)',
        normal: 'var(--duration-normal)',
        slow: 'var(--duration-slow)',
        slower: 'var(--duration-slower)',
      },
      transitionTimingFunction: {
        default: 'var(--ease-default)',
        out: 'var(--ease-out)',
        in: 'var(--ease-in)',
        bounce: 'var(--ease-bounce)',
        snappy: 'var(--ease-snappy)',
        spring: 'var(--ease-spring)',
      },
      // Keyframes
      keyframes: {
        spin: { to: { transform: 'rotate(360deg)' } },
        pulse: { '0%, 100%': { opacity: '1' }, '50%': { opacity: '0.5' } },
        fadeUp: {
          from: { opacity: '0', transform: 'translateY(8px)' },
          to: { opacity: '1', transform: 'translateY(0)' },
        },
        slideIn: {
          from: { transform: 'translateX(100%)' },
          to: { transform: 'translateX(0)' },
        },
        blink: { '0%, 100%': { opacity: '1' }, '50%': { opacity: '0' } },
      },
      animation: {
        spin: 'spin 0.8s linear infinite',
        pulse: 'pulse 1.5s ease-in-out infinite',
        'fade-up': 'fadeUp var(--duration-normal) var(--ease-out) forwards',
        'slide-in': 'slideIn var(--duration-slow) var(--ease-out) forwards',
        blink: 'blink 0.8s step-start infinite',
      },
    },
  },
}
```

## Framer Motion spring presets

Reference these in your components rather than hardcoding spring values:

```ts
// lib/springs.ts
export const springs = {
  snappy:  { type: 'spring', stiffness: 400, damping: 30 } as const,
  bouncy:  { type: 'spring', stiffness: 300, damping: 15 } as const,
  gentle:  { type: 'spring', stiffness: 200, damping: 25 } as const,
  heavy:   { type: 'spring', stiffness: 150, damping: 20, mass: 2 } as const,
  instant: { duration: 0 } as const,
}

// Usage
<motion.div transition={springs.snappy} whileTap={{ scale: 0.97 }} />
```

Or using the modern shorthand (Framer Motion 10+):

```ts
export const springs = {
  snappy:  { type: 'spring', visualDuration: 0.2, bounce: 0.1 },
  bouncy:  { type: 'spring', visualDuration: 0.4, bounce: 0.4 },
  gentle:  { type: 'spring', visualDuration: 0.5, bounce: 0.15 },
}
```

## When to use which duration

| Interaction | Duration | Easing |
|------------|----------|--------|
| Colour/shadow change on hover | `--duration-fast` (100ms) | `--ease-default` |
| Scale on hover | `--duration-fast` (100ms) | `--ease-bounce` |
| Focus ring expand | `--duration-fast` (100ms) | `--ease-out` |
| Press / active scale | `--duration-instant` (50ms) | `--ease-default` |
| Toggle on/off | `--duration-normal` (200ms) | `--ease-default` |
| Modal / drawer enter | `--duration-slow` (300ms) | spring snappy |
| Modal / drawer exit | `--duration-normal` (200ms) | `--ease-in` |
| Page transition | `--duration-normal` (200ms) | `--ease-out` |
| Stagger list entrance | `--duration-normal` (200ms) per item | `--ease-out` |
| Skeleton pulse | `1.5s` | `ease-in-out infinite` |
| Loading spinner | `0.8s` | `linear infinite` |
| Deliberate reveal | `--duration-crawl` (800ms) | `--ease-out` |

**Rule:** exit animations should always be faster than enter animations. The user initiated the exit, don't make them watch it.
