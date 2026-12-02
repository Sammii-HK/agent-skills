---
name: web-design-guidelines
description: >
  Audit and enforce cohesive web design: design tokens, WCAG AA contrast compliance,
  light/dark mode consistency, typography scale, spacing system, and colour palette coherence.
  Catches scattered hex values, missing CSS custom properties, broken dark mode, and
  accessibility failures before they ship.
  Triggers on: "design audit", "check my design system", "wcag", "contrast ratio",
  "design tokens", "light dark mode", "cohesive design", "/web-design-guidelines",
  "check accessibility", "fix my colours", "design system", or any request to review
  or enforce visual consistency and accessibility in a web project.
user_invocable: true
metadata:
  tags: design, accessibility, wcag, design-tokens, dark-mode, css, ux, frontend
---

# Web Design Guidelines

Audit and enforce a cohesive, accessible design system. This skill scans your codebase for design inconsistencies, WCAG AA violations, and dark mode gaps, then produces a prioritised fix list.

Works with any web stack: Next.js, SvelteKit, Astro, plain HTML/CSS, Tailwind, CSS Modules, styled-components.

For detailed checklists and reference tables, read:
- `references/wcag.md`: contrast ratios, WCAG AA/AAA thresholds, common failures
- `references/tokens.md`: design token naming conventions, CSS custom property patterns
- `references/dark-mode.md`: dark mode implementation patterns, common pitfalls
- `references/typography.md`: type scale, line height, readable size rules

---

## Triggers

Activate when the user says any of:
- "design audit"
- "check my design system"
- "wcag" / "contrast ratio" / "accessibility"
- "design tokens"
- "light dark mode" / "dark mode broken"
- "cohesive design" / "fix my colours"
- "/web-design-guidelines"
- "are my colours accessible"
- "design system review"

---

## Workflow

### Step 1: Understand the scope

Ask (or infer from context):
- **What stack?** (Next.js, SvelteKit, plain CSS, Tailwind, etc.)
- **What do you want audited?** Pick one or more:
  - [ ] WCAG contrast compliance
  - [ ] Design tokens / scattered colours
  - [ ] Dark mode consistency
  - [ ] Typography scale
  - [ ] Spacing system
  - [ ] Full audit (all of the above)
- **Where are styles defined?** (globals.css, tailwind.config, tokens file, component styles)

If the user says "full audit" or "check everything", run all checks.

### Step 2: Scan the codebase

Search for:

**Colours:**
```bash
# Find hardcoded hex/rgb values in CSS/JSX/TSX
grep -r "#[0-9a-fA-F]\{3,6\}" --include="*.css" --include="*.scss" --include="*.tsx" --include="*.jsx" --include="*.svelte" .
grep -rE "rgb\(|rgba\(|hsl\(" --include="*.css" --include="*.scss" .
```

**CSS custom properties (tokens):**
```bash
grep -r "var(--" --include="*.css" --include="*.tsx" --include="*.jsx" . | head -30
grep -r "^  --" --include="*.css" . | head -50
```

**Dark mode:**
```bash
grep -r "dark:" --include="*.tsx" --include="*.jsx" --include="*.html" . | head -30   # Tailwind
grep -r "prefers-color-scheme" --include="*.css" --include="*.scss" . | head -20
grep -r "\[data-theme" --include="*.css" . | head -20
```

**Tailwind config colours:**
```bash
cat tailwind.config.ts 2>/dev/null || cat tailwind.config.js 2>/dev/null | head -80
```

### Step 3: Analyse findings

For each category checked, identify:

#### A. WCAG Contrast
- List all text/background colour pairs found
- Calculate contrast ratio for each (see `references/wcag.md` for formula and thresholds)
- Flag: FAIL (< 3:1 large text, < 4.5:1 normal text), WARN (passes AA but fails AAA), PASS
- Priority: failures on body text > failures on headings > failures on UI chrome

#### B. Design Tokens
- Count how many unique hardcoded hex values exist
- Identify colours that appear 3+ times (should be a token)
- Identify colours that appear once (likely one-offs, flag if decorative, accept if intentional)
- Check if a token system already exists (`--color-*`, `$color-*`, theme object, etc.)
- If no system exists, propose a minimal token set based on what's actually used

#### C. Dark Mode
- Determine which approach is used: Tailwind `dark:`, CSS `prefers-color-scheme`, `[data-theme=dark]`, or none
- List components that have light styles but no dark equivalent
- Flag hardcoded colours that will break in dark mode (e.g. `color: #1a1a1a` with no dark override)
- Check that backgrounds, text, borders, and shadows all have dark variants

#### D. Typography
- Find all `font-size` values used
- Check if they follow a consistent scale (8px base, 1.25 or 1.333 ratio, etc.)
- Flag: arbitrary sizes that don't fit the scale, missing `line-height` on body text, font stacks without fallbacks

#### E. Spacing
- Find all `margin`, `padding`, `gap` values
- Check if they follow a consistent scale (multiples of 4px or 8px)
- Flag arbitrary values (e.g. `margin: 13px`, `padding: 22px`)

### Step 4: Produce the report

Format the output as a prioritised list:

```
DESIGN AUDIT REPORT
===================

CRITICAL (blocks accessibility or breaks dark mode)
  [ ] TEXT: #767676 on #ffffff, contrast 4.48:1, FAILS WCAG AA for normal text (need 4.5:1)
  [ ] DARK MODE: <Button> has no dark: variant, will show white text on white in dark mode

HIGH (cohesion and maintainability issues)
  [ ] TOKENS: #3B82F6 appears 14 times across 7 files, extract to --color-primary
  [ ] TOKENS: 23 unique hardcoded hex values found, no token system in place
  [ ] TYPOGRAPHY: font-size 13px, 15px, 17px found, not on any standard scale

MEDIUM (nice to fix, won't break anything)
  [ ] SPACING: padding: 22px in Card.tsx, not a multiple of 4 or 8
  [ ] DARK MODE: shadows hardcoded with rgba(0,0,0,0.1), won't invert in dark mode

LOW (optional improvements)
  [ ] AAA: #6b7280 on #f9fafb, contrast 4.6:1, passes AA but fails AAA (7:1)

SUMMARY
  Critical: 2  |  High: 3  |  Medium: 2  |  Low: 1
  Estimated effort: 2-4 hours
```

### Step 5: Propose fixes

For each CRITICAL and HIGH item, immediately propose the fix:

**Contrast fix example:**
```css
/* Before: fails AA */
color: #767676; /* 4.48:1 on white */

/* After: passes AA */
color: #737373; /* 4.6:1 on white, minimal change */
/* Or use a brand colour that passes: */
color: var(--color-text-secondary); /* define once, use everywhere */
```

**Token extraction example:**
```css
/* Before: scattered */
.btn { background: #3B82F6; }
.link { color: #3B82F6; }
.badge { border-color: #3B82F6; }

/* After: token */
:root { --color-primary: #3B82F6; }
.btn { background: var(--color-primary); }
.link { color: var(--color-primary); }
.badge { border-color: var(--color-primary); }
```

**Dark mode fix example:**
```tsx
/* Before: light only */
<div className="bg-white text-gray-900">

/* After: dark-aware */
<div className="bg-white dark:bg-gray-900 text-gray-900 dark:text-gray-100">
```

### Step 6: Apply fixes (if asked)

If the user says "fix it", "apply the fixes", or "just do it":
1. Fix CRITICAL items first
2. Then HIGH items
3. Ask before making large structural changes (e.g. extracting a full token system from scratch)
4. Show a diff or list of files changed

---

## Quick Reference

### Contrast Ratios (WCAG 2.1)

| Level | Normal text (< 18pt) | Large text (≥ 18pt / 14pt bold) | UI components |
|-------|---------------------|--------------------------------|---------------|
| AA    | **4.5:1**           | **3:1**                        | **3:1**       |
| AAA   | 7:1                 | 4.5:1                          | N/A           |

Normal text = anything under 18pt regular or 14pt bold. When in doubt, use 4.5:1.

### Common failures

| Combo | Ratio | Status |
|-------|-------|--------|
| #6b7280 on white | 4.6:1 | ✅ AA pass |
| #9ca3af on white | 2.9:1 | ❌ AA fail |
| #374151 on white | 10.4:1 | ✅✅ AAA pass |
| White on #3B82F6 (blue-500) | 3.0:1 | ❌ AA fail for normal text |
| White on #2563EB (blue-600) | 4.5:1 | ✅ AA pass |
| #1f2937 on #f9fafb | 16.0:1 | ✅✅ Excellent |

### Token naming convention

```css
:root {
  /* Colours: semantic, not descriptive */
  --color-primary: #8458D8;
  --color-primary-hover: #6B3FC0;
  --color-background: #ffffff;
  --color-background-subtle: #f8f5ff;
  --color-surface: #f3f0fb;
  --color-text: #1a1a2e;
  --color-text-secondary: #5a5a7a;
  --color-text-disabled: #9ca3af;
  --color-border: #e5e2f0;
  --color-focus-ring: #8458D8;

  /* Typography */
  --font-size-xs: 0.75rem;   /* 12px */
  --font-size-sm: 0.875rem;  /* 14px */
  --font-size-base: 1rem;    /* 16px */
  --font-size-lg: 1.125rem;  /* 18px */
  --font-size-xl: 1.25rem;   /* 20px */
  --font-size-2xl: 1.5rem;   /* 24px */
  --font-size-3xl: 1.875rem; /* 30px */
  --font-size-4xl: 2.25rem;  /* 36px */

  /* Spacing: 4px base grid */
  --space-1: 0.25rem;  /* 4px */
  --space-2: 0.5rem;   /* 8px */
  --space-3: 0.75rem;  /* 12px */
  --space-4: 1rem;     /* 16px */
  --space-6: 1.5rem;   /* 24px */
  --space-8: 2rem;     /* 32px */
  --space-12: 3rem;    /* 48px */
  --space-16: 4rem;    /* 64px */
}

[data-theme="dark"] {
  --color-background: #0a0a0f;
  --color-background-subtle: #111118;
  --color-surface: #1a1a2e;
  --color-text: #f0eeff;
  --color-text-secondary: #a89fc0;
  --color-border: #2d2a45;
}
```

---

## References

- `references/wcag.md`: full WCAG 2.1 reference, contrast formula, testing tools
- `references/tokens.md`: token naming systems, Tailwind integration, CSS custom properties
- `references/dark-mode.md`: dark mode patterns, CSS vs Tailwind vs JS toggle
- `references/typography.md`: type scales, line height rules, readable text sizes
