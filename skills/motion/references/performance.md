# Animation Performance

## The rendering pipeline

Every frame the browser paints, it runs:
1. **Layout**: calculate element sizes and positions (expensive)
2. **Paint**: draw pixels into layers (moderate)
3. **Composite**: combine layers and send to GPU (cheap)

**Only composite-layer properties are "free" to animate.**

## What to animate

| Property | Pipeline step | Cost | Use freely? |
|----------|--------------|------|-------------|
| `transform: translate/scale/rotate` | Composite | Free | ✅ Yes |
| `opacity` | Composite | Free | ✅ Yes |
| `filter: blur/brightness` | Paint | Moderate | ⚠️ Occasionally |
| `background-color` | Paint | Moderate | ⚠️ Only CSS |
| `box-shadow` | Paint | Moderate | ⚠️ Only CSS |
| `width` / `height` | Layout | Expensive | ✗ Never |
| `top` / `left` | Layout | Expensive | ✗ Never |
| `padding` / `margin` | Layout | Expensive | ✗ Never |
| `border-width` | Layout | Expensive | ✗ Never |
| `font-size` | Layout | Expensive | ✗ Never |

**Rule:** Use `transform: translateY()` instead of `top`. Use `transform: scale()` instead of `width/height`.

## will-change

Hint to the browser to promote an element to its own compositing layer before animation starts:

```css
.card {
  will-change: transform;
}
```

**Use sparingly.** Every promoted layer uses GPU memory. Promoting everything causes more harm than good.

Good use: elements that animate on hover or after a user interaction (the promotion happens upfront, so no jank on first frame).

Bad use: every element on the page.

```css
/* Better: use will-change only when needed */
.card:hover, .card:focus-within {
  will-change: transform;
}
/* Remove after animation */
.card {
  will-change: auto;
}
```

## Framer Motion performance tips

```tsx
// Use layout="position" instead of layout for simpler layout changes
// layout animates everything; layout="position" only animates position
<motion.div layout="position">

// Use style prop for motion values instead of animate for high-frequency updates
const x = useMotionValue(0)
<motion.div style={{ x }} />  // no re-render on update

// Avoid animating children with layoutId inside large lists
// layoutId forces layout recalculation across the whole page
```

## Debugging jank

1. Open Chrome DevTools → Performance tab
2. Record while the animation plays
3. Look for frames over 16ms (60fps budget) in the flame chart
4. Long purple bars = layout/reflow. Find the CSS property causing it.
5. Check "Rendering" tab → "Paint flashing", green flashes = repainting

## Frame budget

At 60fps: **16.67ms per frame**. Animation + JS + styles must all fit.

At 120fps (ProMotion): **8.33ms per frame**. Much harder to hit, mostly relevant for games/canvas.

For UI animations: if you stay in composite (transform + opacity only), you have basically the full budget. If you touch layout, you're already over.
