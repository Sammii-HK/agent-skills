---
name: wcag-audit
description: >
  Run a WCAG AA accessibility audit on a web project or specific component. Checks
  contrast ratios in BOTH light and dark mode, keyboard navigation, focus indicators,
  ARIA labels, semantic HTML, alt text, form labels, and interactive element sizing.
  A colour that passes in light mode may fail in dark mode, this skill checks both.
  Produces a prioritised report with line-by-line fixes.
  Triggers on: "wcag audit", "accessibility audit", "a11y check",
  "check accessibility", "/wcag-audit", "aria labels", "contrast check", "keyboard nav",
  "screen reader", "focus indicators", or any request to check or improve web accessibility.
user_invocable: true
metadata:
  tags: accessibility, wcag, a11y, contrast, aria, keyboard, screen-reader, frontend
---

# WCAG Audit

Run a WCAG 2.1 AA accessibility audit. Scans code for contrast failures **in both light and dark mode**, missing ARIA labels, poor keyboard navigation, and semantic HTML issues.

**Important:** A colour combination that passes WCAG AA in light mode can fail in dark mode when different token values are used. This skill audits both modes independently.

WCAG AA is the minimum legal standard in most jurisdictions. This skill targets AA compliance with AAA callouts where practical.

---

## Triggers

- "wcag audit" / "accessibility audit" / "a11y check"
- "check accessibility" / "are my colours accessible"
- "/wcag-audit"
- "aria labels" / "focus indicators" / "keyboard nav"
- "screen reader compatible"

---

## Audit Categories

### 1. Colour contrast (WCAG 1.4.3 / 1.4.11)

**Text contrast (AA: 4.5:1 normal, 3:1 large)**

Scan for:
```bash
# Find hardcoded colour combos in CSS
grep -rn "color:\s*#\|background:\s*#" --include="*.css" --include="*.scss" .

# Find inline styles with colours
grep -rn "style={{" --include="*.tsx" --include="*.jsx" . | grep -i "color\|background"

# Find Tailwind colour classes
grep -rn "text-gray-\|text-slate-\|text-zinc-" --include="*.tsx" --include="*.jsx" .
```

Run the contrast check for **both light and dark mode independently**.

Common light mode failures:
- `text-gray-400` on white: 2.9:1, FAIL
- `text-gray-300` on white: 1.9:1, FAIL
- `text-gray-500` on white: 4.6:1, PASS (barely)
- White on `bg-violet-500`: 3.5:1, FAIL for normal text
- White on `bg-violet-600`: 4.6:1, PASS

Common dark mode failures (often missed entirely):
- `text-gray-500` on `bg-gray-900`: 3.8:1, FAIL (same class, different mode)
- `text-gray-600` on `bg-gray-900`: 2.2:1, FAIL
- Brand colour used unchanged: `bg-violet-600` with white text on dark surface passes, but `text-violet-600` as a link on dark bg can fail
- Anything that was "borderline pass" in light mode likely fails in dark

**UI component contrast (AA: 3:1)**

Focus rings, input borders, icons, and checkboxes must have 3:1 against adjacent colours.

```bash
# Find focus styles
grep -rn "focus:" --include="*.tsx" --include="*.jsx" . | head -20
grep -rn ":focus" --include="*.css" . | head -20
```

### 2. Keyboard navigation (WCAG 2.1.1, 2.4.3, 2.4.7)

**Interactive elements must be reachable and operable by keyboard.**

```bash
# Find click handlers on non-interactive elements
grep -rn "onClick" --include="*.tsx" --include="*.jsx" . | grep -v "button\|a \|Link\|input\|select\|textarea"

# Find elements with tabIndex
grep -rn "tabIndex\|tabindex" --include="*.tsx" --include="*.jsx" --include="*.html" .

# Find focus:outline-none without a replacement
grep -rn "focus:outline-none" --include="*.tsx" --include="*.jsx" . | grep -v "focus-visible:"
```

Red flags:
- `<div onClick={...}>`: div is not keyboard accessible; use `<button>` instead
- `tabIndex={-1}` on anything that should be focusable, removes it from tab order
- `focus:outline-none` without `focus-visible:ring-*`, hides the focus indicator
- Missing `tabIndex={0}` on custom interactive elements built from divs/spans

**Focus indicator requirements:**

The focus indicator must have:
- 3:1 contrast against adjacent colours (WCAG 2.4.11, AA in WCAG 2.2)
- Be visible and not just a thin 1px outline

Recommended pattern:
```tsx
<button className="... focus:outline-none focus-visible:ring-2 focus-visible:ring-violet-500 focus-visible:ring-offset-2">
```

### 3. Semantic HTML (WCAG 1.3.1, 4.1.2)

```bash
# Find divs used as buttons (no role)
grep -rn "onClick" --include="*.tsx" . | grep "<div\|<span" | grep -v "role="

# Find missing heading hierarchy
grep -rn "<h[1-6]" --include="*.tsx" --include="*.html" . | sort

# Find nav without aria-label (if multiple navs)
grep -rn "<nav" --include="*.tsx" --include="*.html" . | head -10
```

Common issues:
- `<div onClick={fn}>` instead of `<button onClick={fn}>`
- `<span onClick={fn}>` instead of `<button>` or `<a>`
- Skipping heading levels: h1 → h3 (no h2)
- Multiple `<nav>` elements without `aria-label` to distinguish them
- `<header>`, `<main>`, `<footer>` missing: use landmarks

### 4. ARIA labels (WCAG 4.1.2)

```bash
# Find buttons with no text content
grep -rn "<button" --include="*.tsx" --include="*.jsx" . | grep -v "aria-label\|aria-labelledby"

# Find icon-only buttons
grep -rn "<button" --include="*.tsx" . -A3 | grep -B1 "Icon\|<svg\|icon"

# Find inputs without labels
grep -rn "<input" --include="*.tsx" --include="*.html" . | grep -v "aria-label\|aria-labelledby\|id="

# Find images without alt
grep -rn "<img" --include="*.tsx" --include="*.html" . | grep -v "alt="
```

Common issues:
- Icon-only button with no `aria-label`: screen reader reads nothing
- `<input>` without `<label>` and no `aria-label`
- `<img>` without `alt` attribute (decorative images need `alt=""`)
- `role="img"` on SVG without `aria-label` or `<title>`

Fixes:
```tsx
// Icon button: add aria-label
<button aria-label="Close dialog">
  <XIcon />
</button>

// Input: associate with label or use aria-label
<label htmlFor="email">Email</label>
<input id="email" type="email" />
// or
<input aria-label="Email address" type="email" />

// Decorative image
<img src="/divider.svg" alt="" role="presentation" />

// Meaningful image
<img src="/chart.png" alt="Bar chart showing 40% increase in signups from Jan to Mar 2026" />
```

### 5. Alt text (WCAG 1.1.1)

Every `<img>` needs an `alt` attribute. Rules:
- **Decorative**: `alt=""` (empty string, not omitted)
- **Informative**: brief description of what the image shows
- **Functional** (e.g. button image): describe the action, not the image
- **Charts/graphs**: describe the data or trend, not just "a chart"
- No "image of..." or "photo of...", redundant with the img element
- Max ~150 characters: use long description for complex images

### 6. Forms (WCAG 1.3.1, 2.4.6, 3.3.1)

```bash
grep -rn "<form\|<input\|<select\|<textarea" --include="*.tsx" --include="*.html" . | head -20
```

Checklist:
- [ ] Every input has an associated `<label>` (via `htmlFor`/`id` or `aria-label`)
- [ ] Required fields indicated visually AND with `required` attribute or `aria-required="true"`
- [ ] Error messages associated with their field via `aria-describedby`
- [ ] Autocomplete attributes on name/address/email fields
- [ ] No CAPTCHA without an accessible alternative

### 7. Motion and animation (WCAG 2.3.3)

```bash
grep -rn "animation:\|transition:\|@keyframes\|animate-" --include="*.css" --include="*.tsx" . | head -20
```

Any non-essential animation must respect `prefers-reduced-motion`:

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
```

In Tailwind: `motion-reduce:transition-none motion-reduce:animate-none`

### 8. Touch target size (WCAG 2.5.5)

Interactive elements must be at least 44×44px (AA: 44×44px, AAA: 24×24px minimum).

```bash
grep -rn "h-[0-9]\|w-[0-9]\|size-[0-9]" --include="*.tsx" . | grep -E "button|a |Link|icon" | grep -v "h-1[0-9]\|h-[2-9][0-9]\|w-1[0-9]\|w-[2-9][0-9]"
```

Small icon buttons need padding to meet the 44px target:
```tsx
// Even if the icon is 20px, the button is 44px
<button className="p-3 rounded-full">  {/* 20px icon + 12px padding × 2 = 44px */}
  <XIcon className="h-5 w-5" />
</button>
```

---

## Audit Output Format

```
WCAG 2.1 AA AUDIT REPORT
========================
Scope: src/components/**

CRITICAL (fails WCAG AA: must fix)
  [ ] CONTRAST: <Badge variant="muted">, text-gray-400 on bg-gray-50: 2.4:1, need 4.5:1
      File: components/Badge.tsx:23
      Fix: change text-gray-400 → text-gray-600

  [ ] KEYBOARD: <div onClick={openMenu}>, not keyboard accessible
      File: components/Nav.tsx:47
      Fix: change to <button> or add tabIndex={0}, role="button", onKeyDown handler

  [ ] ARIA: Icon button with no aria-label, screen reader reads ""
      File: components/Dialog.tsx:12
      Fix: add aria-label="Close" to the button

HIGH (significant UX degradation for assistive technology users)
  [ ] FOCUS: focus:outline-none without focus-visible:ring-* on 8 interactive elements
      Fix: add focus-visible:ring-2 focus-visible:ring-violet-500 focus-visible:ring-offset-2

  [ ] ALT TEXT: 3 <img> elements missing alt attribute
      Files: app/page.tsx:34, components/Card.tsx:8, components/Hero.tsx:15

MEDIUM
  [ ] MOTION: 4 animations without prefers-reduced-motion check
  [ ] HEADINGS: h1 jumps to h3 on /pricing page, skip h2

LOW / AAA
  [ ] AAA: text-gray-500 on white: 4.6:1, passes AA, fails AAA (need 7:1)

SUMMARY
  Critical: 3  |  High: 2  |  Medium: 2  |  Low: 1
  WCAG AA status: FAIL (3 critical issues)
```

---

## Automated testing

For CI integration, use:

```bash
# jest-axe (unit tests)
npm install --save-dev jest-axe
# Add to component tests: expect(await axe(container)).toHaveNoViolations()

# Playwright accessibility assertions
npm install --save-dev @axe-core/playwright
# Add to e2e: await checkA11y(page)

# CLI scan
npx @axe-core/cli https://localhost:3000
npx pa11y https://localhost:3000
```

These catch many contrast and ARIA issues automatically but won't catch semantic/keyboard issues that require visual inspection.
