# Animation Principles for UI

The 12 Disney animation principles adapted for interface design. These explain why good animations feel right and bad ones feel off.

## 1. Squash and stretch

Objects deform slightly when moving: compression on impact, stretch on acceleration. Makes motion feel physical.

**UI equivalent:** Buttons scale down on press (`scale(0.97)`) and slightly overshoot on release (`scale(1.02)` via spring). A notification badge bounces when a new item arrives.

```tsx
<motion.button
  whileTap={{ scaleX: 0.96, scaleY: 1.02 }}   // squash horizontally on press
  transition={{ type: 'spring', stiffness: 500, damping: 30 }}
/>
```

## 2. Anticipation

A small movement opposite to the main action prepares the eye. The element "winds up" before it moves.

**UI equivalent:** A drawer that slides in slightly hesitates at the start. A delete button pulses red before an element disappears. Spring physics create this automatically with `bounce > 0`.

## 3. Staging

Present one idea at a time. Direct attention to what matters.

**UI equivalent:** Stagger list entrances, don't animate everything simultaneously. In a form, highlight the errored field before showing the error message. In a page transition, don't animate the navbar and the content at the same time.

## 4. Straight-ahead vs pose-to-pose

Straight-ahead: animate frame by frame in sequence.
Pose-to-pose: define keyframes (start and end states), let the engine interpolate.

**UI equivalent:** Nearly all UI animation is pose-to-pose. You define `initial` and `animate` states and the library handles the in-between. Only use straight-ahead (keyframes) for looping effects like loading spinners.

## 5. Follow-through and overlapping action

When something stops, parts of it continue moving slightly. Elements don't all stop at exactly the same time.

**UI equivalent:** When a modal enters, the content inside slides up slightly after the container settles. Spring physics create natural follow-through. Stagger delays create overlapping action in lists.

```tsx
const container = {
  visible: { transition: { staggerChildren: 0.05, delayChildren: 0.1 } }
}
// Children settle after the container does, natural follow-through
```

## 6. Slow in and slow out (easing)

Objects accelerate out of rest and decelerate into rest. Pure linear motion looks mechanical.

**UI equivalent:** `ease-out` for entering elements (fast start, slow finish). `ease-in` for exiting. Never `linear` except for looping spinners. The difference between `ease-out` and `linear` is the difference between "designed" and "programmed".

```css
/* Linear: looks mechanical */
transition: transform 200ms linear;

/* Ease-out: looks intentional */
transition: transform 200ms cubic-bezier(0, 0, 0.2, 1);
```

## 7. Arcs

Natural movement follows curved paths, not straight lines.

**UI equivalent:** Tooltips that appear above a target should arc slightly. Notification badges that fly to a cart follow a curve. Most UI doesn't need this, but when something moves across distance, a slight arc makes it feel alive. Use `offset-path` in CSS or custom motion paths in Framer Motion.

## 8. Secondary action

A secondary movement reinforces the primary one.

**UI equivalent:** When a message is sent, the send button checks (primary action: sending), AND the input field clears (secondary). When a card is added to favourites, the heart fills (primary) AND a small sparkle plays (secondary). Secondary actions add richness without being distracting.

## 9. Timing

The number of frames determines the speed and weight of the action.

**UI equivalent:** Duration communicates weight. Instant (`50ms`) = lightweight, digital. Slow (`500ms+`) = heavy, physical, considered. Most UI interactions should be `100-300ms`. Longer than `400ms` for interactive feedback feels broken.

| Element | Feel | Duration |
|---------|------|----------|
| Button press | Snappy, responsive | 50-100ms |
| Modal entering | Considered, intentional | 250-350ms |
| Page transition | Continuous flow | 200-250ms |
| Tooltip appearing | Immediate | 100ms |
| Success confirmation | Satisfying, complete | 300-500ms |

## 10. Exaggeration

Push poses slightly beyond realism for clarity and expressiveness.

**UI equivalent:** The spring overshoot on a `bounce: 0.3` spring, the element lands slightly past its target then corrects. A like button heart that scales to 1.4× before settling at 1×. The exaggeration makes the state change unambiguous. Don't over-apply, one exaggerated element per interaction is the rule.

## 11. Solid drawing

Understand form and volume in 3D space.

**UI equivalent:** Keep `z-depth` consistent. Elements that float (modals, tooltips, dropdowns) should cast consistent shadows. Use `box-shadow` that increases with elevation. Don't mix 3D and flat elements randomly, pick a depth metaphor and be consistent.

## 12. Appeal

The character is likeable, distinctive, and clear.

**UI equivalent:** Your motion system has a personality. A playful consumer app uses spring bounce and glow: playful, magical. A financial app uses tight, fast, linear motion: precise, controlled. The wrong motion personality creates cognitive dissonance even if each individual animation is technically correct. Define your motion personality and apply it consistently.

---

## The most important principle for UI: restraint

Disney animators animated every frame of every character. UI animation has one job: **communicate state changes and spatial relationships**. Everything else is noise.

Ask for every animation: "What does this communicate, or does it just look cool?" If the answer is "just looks cool", cut it.

The best-animated interfaces feel effortless because you can't quite identify what's animating. That's the goal.
