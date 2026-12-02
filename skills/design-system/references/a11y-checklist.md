# WCAG 2.1 AA Checklist

## 1. Perceivable

### 1.1 Text Alternatives
- [ ] Every meaningful `<img>` has a descriptive `alt` attribute
- [ ] Decorative images have `alt=""` (empty, not omitted)
- [ ] SVG icons used as UI elements have `aria-label` or `<title>`
- [ ] Complex images (charts, graphs) have extended descriptions

### 1.2 Time-based Media
- [ ] Videos have captions
- [ ] Audio-only content has a transcript

### 1.3 Adaptable
- [ ] Page structure uses semantic HTML: `<header>`, `<main>`, `<nav>`, `<footer>`, `<section>`, `<article>`
- [ ] Heading hierarchy is logical: h1 → h2 → h3 (no skipping levels)
- [ ] Form inputs are associated with labels via `htmlFor`/`id`, or `aria-label`/`aria-labelledby`
- [ ] Reading order in DOM matches visual order
- [ ] No info conveyed by colour alone (also use text, icons, patterns)

### 1.4 Distinguishable
- [ ] Normal text contrast ≥ 4.5:1, **in both light and dark mode**
- [ ] Large text contrast ≥ 3:1, **in both light and dark mode**
- [ ] UI component contrast ≥ 3:1 (focus rings, input borders, icons), **both modes**
- [ ] Text on images/gradients still meets contrast requirements
- [ ] Content doesn't break or overlap when text size increased to 200%
- [ ] No content lost when spacing increased (letter-spacing, line-height, word-spacing)
- [ ] Hover/focus content (tooltips, dropdowns) can be dismissed, hovered, and persists

## 2. Operable

### 2.1 Keyboard Accessible
- [ ] All functionality available via keyboard (no mouse-only interactions)
- [ ] No keyboard traps: user can always Tab/Escape out of any component
- [ ] Custom components (modals, dropdowns, date pickers) follow ARIA Authoring Practices
- [ ] Drag-and-drop has a keyboard alternative

### 2.2 Enough Time
- [ ] If content auto-updates/moves, user can pause or stop it
- [ ] Session timeouts warn the user at least 20 seconds in advance

### 2.3 Seizures and Physical Reactions
- [ ] Nothing flashes more than 3 times per second

### 2.4 Navigable
- [ ] Skip navigation link at top of page (skip to main content)
- [ ] Page `<title>` is unique and descriptive
- [ ] Focus order is logical (follows visual/reading order)
- [ ] **Focus indicator is visible in both light and dark mode**, 3:1 contrast against adjacent colours
- [ ] Links have descriptive text (not "click here" or "read more")
- [ ] Multiple navigation landmarks are distinguished with `aria-label`

### 2.5 Input Modalities
- [ ] All pointer gestures have a single-pointer alternative (no swipe-only)
- [ ] Touch targets ≥ 44×44px (or have adequate spacing to meet the effective area)
- [ ] No motion actuation required, all device-motion functions have UI alternatives

## 3. Understandable

### 3.1 Readable
- [ ] `<html lang="en">` (or appropriate language code) is set
- [ ] Unusual abbreviations or jargon are explained

### 3.2 Predictable
- [ ] Pages with the same function across the site look and behave consistently
- [ ] Navigating to a new element doesn't trigger unexpected context changes
- [ ] Form submission isn't triggered by focusing an input

### 3.3 Input Assistance
- [ ] Required fields are marked (visually + `required` attribute)
- [ ] Error messages identify the field AND describe the issue
- [ ] Error messages are associated with their input via `aria-describedby`
- [ ] Suggestions are provided when format errors occur (e.g. "Enter a date as DD/MM/YYYY")
- [ ] Destructive form submissions (delete, purchase) have a confirmation step

## 4. Robust

### 4.1 Compatible
- [ ] Valid HTML: no duplicate IDs, properly closed tags, no deprecated elements
- [ ] ARIA roles and attributes are used correctly (never add `role` to native elements that already have it)
- [ ] All interactive elements have an accessible name (text, aria-label, or aria-labelledby)
- [ ] Status messages (success/error toasts) are announced to screen readers via `aria-live`

---

## Quick checks by component type

### Buttons
- [ ] Is a `<button>` element (not a div/span)
- [ ] Has visible text or `aria-label`
- [ ] Focus ring visible in both modes
- [ ] Disabled state uses `disabled` attribute (not just visual styling)

### Links
- [ ] Is an `<a>` element with `href`
- [ ] Descriptive link text (describes destination)
- [ ] External links indicate they open in a new tab (via text or aria-label)

### Forms
- [ ] Every input has a `<label>` (or aria-label)
- [ ] Error state uses `aria-invalid="true"` + `aria-describedby` pointing to error message
- [ ] Submit button has descriptive text

### Modals / dialogs
- [ ] Focus moves to modal on open
- [ ] Focus is trapped inside the modal while open
- [ ] Escape key closes the modal
- [ ] Focus returns to the trigger element on close
- [ ] `role="dialog"` + `aria-labelledby` pointing to modal title

### Dropdowns / menus
- [ ] Arrow keys navigate between options
- [ ] Enter/Space selects
- [ ] Escape closes and returns focus to trigger
- [ ] `role="menu"` + `role="menuitem"` or use `<select>`

### Images and icons
- [ ] Informative images: meaningful `alt`
- [ ] Decorative: `alt=""`
- [ ] Icon buttons: `aria-label` on button, icon has `aria-hidden="true"`

---

## Testing tools

| Tool | What it catches |
|------|----------------|
| Browser DevTools Accessibility tab | Contrast ratio, missing labels, role tree |
| axe DevTools (browser extension) | Automated WCAG violations |
| VoiceOver (macOS) / NVDA (Windows) | Real screen reader experience |
| Keyboard-only navigation | Tab order, focus traps, keyboard-only usage |
| `jest-axe` | Automated in unit tests |
| `@axe-core/playwright` | Automated in e2e tests |
| Lighthouse | Accessibility score, quick wins |

**Note:** Automated tools catch ~30-40% of WCAG issues. The rest require manual review (keyboard nav, screen reader, visual focus inspection, both modes).
