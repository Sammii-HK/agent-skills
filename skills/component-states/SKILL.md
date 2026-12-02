---
name: component-states
description: >
  Design and implement all the states a component needs to feel complete: default,
  hover, focus, active, loading (skeleton vs spinner, when to use which), error,
  empty, disabled, and selected. The thing that separates polished apps from half-built
  ones. Works with any stack, pairs with the design-system and motion skills.
  Triggers on: "component states", "loading state", "skeleton", "error state",
  "empty state", "disabled", "component polish", "/component-states", "all states",
  "states and variants", or any request to make a component feel complete.
user_invocable: true
metadata:
  tags: components, ux, states, loading, skeleton, error, empty, design, frontend
---

# Component States

Every interactive component needs more than a "happy path" design. This skill covers every state a component can be in, with copy-paste patterns and the decision rules for when to use each.

Works with React/Next.js, SvelteKit, or any component-based framework. Pairs with `design-system` (tokens) and `motion` (transitions between states).

---

## Triggers

- "component states" / "all states"
- "loading state" / "skeleton" / "spinner"
- "error state" / "empty state"
- "/component-states"

---

## The complete state inventory

Every interactive component should have a defined look for:

| State | Trigger | What it communicates |
|-------|---------|---------------------|
| **Default** | Initial render | Ready to interact |
| **Hover** | Mouse over | This is interactive |
| **Focus** | Keyboard focus | Where you are in the page |
| **Active** | Mouse down / tap | Input received |
| **Loading** | Async operation in progress | Wait, something is happening |
| **Success** | Operation completed | It worked |
| **Error** | Operation failed | Something went wrong |
| **Empty** | No data to show | No content yet |
| **Disabled** | Not available | Can't interact right now |
| **Selected** | Chosen / checked | This is picked |
| **Dragging** | Drag in progress | Being repositioned |
| **Skeleton** | Content loading, shape known | Layout placeholder |

---

## State by state

### Default

The base state. Should feel complete on its own, not like a wireframe waiting for styling.

```tsx
<button className="
  px-4 py-2 rounded-lg text-sm font-medium
  bg-primary text-on-primary
  border border-transparent
">
  Save changes
</button>
```

### Hover

Must be visually distinct. Not just a cursor change.

```tsx
<button className="
  bg-primary text-on-primary
  transition-all duration-fast ease-bounce
  hover:bg-primary-hover hover:scale-[1.02] hover:shadow-glow
  cursor-pointer
">
```

Rule: every interactive element needs a hover state. Hover with no change = dead interface.

### Focus

Keyboard accessible. Must meet 3:1 contrast against adjacent colours.

```tsx
<button className="
  ...
  focus:outline-none
  focus-visible:ring-2 focus-visible:ring-border-focus
  focus-visible:ring-offset-2 focus-visible:ring-offset-bg
">
```

Never remove focus styles without providing an equivalent. `focus:outline-none` alone = inaccessible.

### Active (pressed)

Fast, physical. Makes tapping feel responsive.

```tsx
<button className="
  hover:scale-[1.02]
  active:scale-[0.97] active:brightness-95
  transition-transform duration-fast
  active:duration-instant
">
```

### Loading vs Skeleton: when to use which

| Use loading spinner when | Use skeleton when |
|--------------------------|-------------------|
| User triggered an action (save, submit, delete) | Initial page/component load |
| Duration unknown, could be instant | Shape of content is known in advance |
| Single operation with clear completion | Multiple items loading in a grid/list |
| Button that was clicked | Card, list item, profile, feed |

```tsx
// Loading button: replaces text content, keeps button dimensions
<button disabled className="relative ...">
  <span className={loading ? "invisible" : ""}>Save changes</span>
  {loading && (
    <span className="absolute inset-0 flex items-center justify-center">
      <Spinner className="h-4 w-4 animate-spin" />
    </span>
  )}
</button>
```

```tsx
// Skeleton: matches the shape of the real content
function CardSkeleton() {
  return (
    <div className="rounded-xl border border-border p-6 animate-pulse">
      <div className="h-4 bg-surface rounded w-3/4 mb-3" />
      <div className="h-3 bg-surface rounded w-full mb-2" />
      <div className="h-3 bg-surface rounded w-5/6" />
    </div>
  )
}
```

### Error

Two types: field-level (form validation) and component-level (failed data fetch).

**Field error:**
```tsx
<div>
  <input
    aria-invalid={!!error}
    aria-describedby={error ? "field-error" : undefined}
    className={`
      border rounded-lg px-3 py-2
      ${error
        ? "border-error focus-visible:ring-error"
        : "border-border focus-visible:ring-border-focus"
      }
    `}
  />
  {error && (
    <p id="field-error" role="alert" className="text-error text-sm mt-1">
      {error}
    </p>
  )}
</div>
```

**Component error (failed fetch):**
```tsx
function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 gap-3 text-center">
      <div className="text-error text-4xl">⚠</div>
      <p className="text-text font-medium">Something went wrong</p>
      <p className="text-text-secondary text-sm">{message}</p>
      {onRetry && (
        <button onClick={onRetry} className="btn-secondary mt-2">
          Try again
        </button>
      )}
    </div>
  )
}
```

Rules:
- Always offer a recovery action (retry, go back, contact support)
- Show what went wrong in plain language, not "Error 500"
- Error text colour must meet 4.5:1 contrast in both light and dark mode

### Empty

Not an error. Content genuinely doesn't exist yet.

```tsx
function EmptyState({
  icon,
  title,
  description,
  action,
}: {
  icon: React.ReactNode
  title: string
  description: string
  action?: { label: string; onClick: () => void }
}) {
  return (
    <div className="flex flex-col items-center justify-center py-16 gap-4 text-center">
      <div className="text-text-muted text-5xl">{icon}</div>
      <div>
        <p className="text-text font-semibold text-lg">{title}</p>
        <p className="text-text-secondary text-sm mt-1 max-w-xs">{description}</p>
      </div>
      {action && (
        <button onClick={action.onClick} className="btn-primary mt-2">
          {action.label}
        </button>
      )}
    </div>
  )
}

// Usage
<EmptyState
  icon="📭"
  title="No messages yet"
  description="When you receive messages, they'll appear here."
  action={{ label: "Compose message", onClick: openCompose }}
/>
```

Empty states should:
- Explain why it's empty (not just "No data")
- Provide the action to fix it
- Not look like an error

### Disabled

```tsx
<button
  disabled
  className="
    bg-surface text-text-disabled
    border border-border
    cursor-not-allowed opacity-60
    pointer-events-none
  "
>
  Save changes
</button>
```

Rules:
- Use `disabled` attribute on native elements, not just visual styling
- `pointer-events-none` prevents tooltips on disabled elements (sometimes wanted, sometimes not)
- If something is disabled with a reason, show the reason via tooltip or helper text
- Disabled states are exempt from WCAG contrast requirements, but should still be visually distinct

### Selected / Active tab / Checked

```tsx
// Tab
<button
  role="tab"
  aria-selected={isSelected}
  className={`
    px-4 py-2 text-sm font-medium rounded-t-lg
    transition-colors duration-fast
    ${isSelected
      ? "bg-bg text-text border-b-2 border-primary"
      : "text-text-secondary hover:text-text hover:bg-surface"
    }
  `}
>
  {label}
</button>

// Checkbox (Framer Motion spring)
<motion.div
  className={`h-5 w-5 rounded border-2 flex items-center justify-center
    ${checked ? "bg-primary border-primary" : "border-border bg-bg"}`}
  animate={{ scale: checked ? [1, 0.9, 1] : 1 }}
  transition={{ type: "spring", stiffness: 500, damping: 30 }}
>
  <motion.div
    animate={{ scale: checked ? 1 : 0, opacity: checked ? 1 : 0 }}
    className="text-on-primary text-xs"
  >
    ✓
  </motion.div>
</motion.div>
```

---

## State transition checklist

When building a component, ask:

- [ ] Default looks complete, not like a wireframe
- [ ] Hover is visually distinct (not just cursor change)
- [ ] Focus ring is visible and meets 3:1 contrast in both modes
- [ ] Active/pressed gives tactile feedback (scale down, brightness)
- [ ] Loading uses spinner or skeleton (correct choice per table above)
- [ ] Error shows what went wrong + a recovery action
- [ ] Empty explains why + what to do next
- [ ] Disabled uses native `disabled` attribute
- [ ] Selected/active state is clearly distinguished from default
- [ ] Transitions between states feel smooth (see `motion` skill)
- [ ] All states checked in both light and dark mode
- [ ] All states work with keyboard only (no mouse required)

---

## Transition between states (with motion skill)

```tsx
import { motion, AnimatePresence } from 'framer-motion'

function Button({ loading, children, ...props }) {
  return (
    <button {...props} disabled={loading}>
      <AnimatePresence mode="wait">
        {loading ? (
          <motion.span
            key="loading"
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.8 }}
            transition={{ duration: 0.15 }}
          >
            <Spinner />
          </motion.span>
        ) : (
          <motion.span
            key="label"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.1 }}
          >
            {children}
          </motion.span>
        )}
      </AnimatePresence>
    </button>
  )
}
```
