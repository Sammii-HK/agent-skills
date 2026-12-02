---
name: design-system
description: >
  Unified design system skill. Audits or generates a complete, cohesive design system:
  design tokens, WCAG AA contrast for BOTH light and dark mode, light/dark mode
  implementation and cohesion, typography scale, spacing system, focus indicators,
  keyboard navigation, ARIA labels, and semantic HTML. One command to audit everything,
  generate a token set from a brand colour, or fix a specific issue.
  Triggers on: "design system", "design audit", "check my design", "wcag", "contrast",
  "design tokens", "light dark mode", "dark mode", "accessibility", "a11y",
  "/design-system", "cohesive design", "fix my colours", "generate tokens", or any
  request to audit, improve, or build a web design system.
user_invocable: true
metadata:
  tags: design, design-system, wcag, a11y, tokens, dark-mode, css, tailwind, frontend, accessibility
---

# Design System

One skill for everything design-system related. Audits existing projects, generates token systems from scratch, enforces WCAG AA in both light and dark mode, and makes light/dark mode actually cohesive, not just "dark exists".

Works with any stack: Next.js, SvelteKit, Astro, plain HTML/CSS, Tailwind, CSS Modules.

---

## Triggers

Any of:
- "design system" / "design audit" / "check my design"
- "wcag" / "contrast" / "accessibility" / "a11y"
- "design tokens" / "generate tokens" / "fix my colours"
- "light dark mode" / "dark mode" / "add dark mode"
- "/design-system"

---

## Modes

Run the appropriate mode based on the request:

| Mode | When to use |
|------|-------------|
| **audit** | Existing project: scan and report all issues |
| **generate** | New project or fresh token set, build from a brand colour |
| **fix** | Specific issue identified, apply targeted fixes |
| **check** | Quick contrast check on a specific colour pair |

If unclear, default to **audit**.

---

## Mode: Audit

Full design system audit. Covers all six categories. Checks both light and dark mode.

### Step 1: Detect the stack

```bash
# Detect stack
ls package.json tailwind.config.* next.config.* svelte.config.* astro.config.* 2>/dev/null
cat tailwind.config.ts 2>/dev/null || cat tailwind.config.js 2>/dev/null | head -60
grep -r "darkMode" tailwind.config.* 2>/dev/null
grep -r "prefers-color-scheme\|\[data-theme\]" --include="*.css" . | head -5
```

### Step 2: Extract colour tokens (both modes)

```bash
# Find all token definitions
grep -rn "^  --color" --include="*.css" . | head -40

# Find hardcoded hex values (not inside var() declarations)
grep -rh -oE "#[0-9a-fA-F]{3,6}" \
  --include="*.css" --include="*.scss" \
  --include="*.tsx" --include="*.jsx" \
  --include="*.svelte" . \
  | sort | uniq -c | sort -rn | head -20

# Find Tailwind arbitrary colour values
grep -rh -oE "bg-\[#[0-9a-fA-F]+\]|text-\[#[0-9a-fA-F]+\]|border-\[#[0-9a-fA-F]+\]" \
  --include="*.tsx" --include="*.jsx" --include="*.svelte" . | sort | uniq -c | sort -rn
```

Build two colour maps:
- **Light mode colours**: text/background/border pairs used in light context
- **Dark mode colours**: text/background/border pairs used in dark context

For Tailwind projects, map classes to hex values using the reference table in `references/tailwind-colours.md`.

### Step 3: WCAG contrast audit (light AND dark mode)

For every text/background pair found in each mode:

1. Calculate contrast ratio: `(L1 + 0.05) / (L2 + 0.05)` where L is relative luminance
2. Apply the correct threshold:
   - Normal text (< 18pt / 24px regular, or < 14pt / 18.67px bold): **4.5:1**
   - Large text (≥ 18pt regular, or ≥ 14pt bold): **3:1**
   - UI components (borders, icons, focus rings): **3:1**

**Common Tailwind failures in light mode:**
- `text-gray-400` on white: 2.9:1, FAIL
- White on `bg-violet-500`: 3.5:1, FAIL for normal text
- White on `bg-blue-500`: 3.0:1, FAIL

**Common dark mode failures (often missed):**
- `text-gray-500` on `bg-gray-900`: 3.8:1, FAIL for normal text
- Light brand colours (`violet-400`) on dark backgrounds can actually fail too, always verify
- Muted text on dark surfaces often under-checked

Run the check for each mode independently. A colour combo that passes in light mode may fail in dark mode with different tokens.

### Step 4: Light/dark mode cohesion audit

Not just "does dark mode exist" but "does it look intentional and work properly".

```bash
# Tailwind: find components with light styles but missing dark: variants
grep -rn "bg-white\|bg-gray-50\|bg-gray-100" --include="*.tsx" --include="*.jsx" . | grep -v "dark:"
grep -rn "text-gray-900\|text-gray-800\|text-black" --include="*.tsx" --include="*.jsx" . | grep -v "dark:"
grep -rn "border-gray-200\|border-gray-100" --include="*.tsx" --include="*.jsx" . | grep -v "dark:"

# CSS tokens: check dark mode overrides exist for all light mode tokens
grep -n "^  --color" globals.css 2>/dev/null
grep -n "data-theme.*dark\|prefers-color-scheme.*dark" --include="*.css" -r . -A 20 | head -40
```

Cohesion checks:
- [ ] Backgrounds invert properly (white → near-black, not white → mid-grey)
- [ ] Text inverts (dark text → light text, not dark text → slightly less dark text)
- [ ] Brand/primary colour adjusts (dark bg needs lighter variant to maintain contrast)
- [ ] Shadows work in dark mode (dark shadows on dark bg are invisible, need opacity or brand glow)
- [ ] Focus rings visible in both modes
- [ ] Borders visible in both modes (gray-200 on white = subtle; gray-200 on gray-900 = almost invisible)
- [ ] SVG icons use `currentColor` not hardcoded fills
- [ ] No FOUC on load, theme script runs before paint

### Step 5: Token system audit

```bash
# Count how many hardcoded values exist vs tokens
HARDCODED=$(grep -rh -oE "#[0-9a-fA-F]{3,6}" --include="*.css" --include="*.tsx" . | grep -v "^#[0-9a-fA-F]\{3,6\}$" | wc -l)
TOKENS=$(grep -rh "var(--color" --include="*.css" --include="*.tsx" . | wc -l)
echo "Hardcoded: $HARDCODED | Token references: $TOKENS"
```

Flag:
- Any colour appearing 3+ times with no token → extract it
- Tokens that exist in light mode but not overridden in dark mode → missing dark token
- Arbitrary Tailwind values (`bg-[#8458D8]`) → should be tokens

### Step 6: Accessibility audit

```bash
# Keyboard: click handlers on non-button elements
grep -rn "onClick" --include="*.tsx" --include="*.jsx" . | grep -v "<button\|<a \|<Link\|<input\|<select\|<textarea" | grep "<div\|<span\|<li\|<td"

# Focus: outline-none without replacement
grep -rn "focus:outline-none\|outline: none\|outline: 0" --include="*.tsx" --include="*.css" . | grep -v "focus-visible:\|focus:ring"

# ARIA: icon buttons without aria-label
grep -rn -A3 "<button" --include="*.tsx" --include="*.jsx" . | grep -B2 "Icon\|<svg" | grep "button" | grep -v "aria-label"

# Images without alt
grep -rn "<img" --include="*.tsx" --include="*.html" . | grep -v " alt="
```

### Step 7: Typography and spacing

```bash
# Find font sizes not on the scale
grep -rh -oE "font-size:\s*[0-9]+px" --include="*.css" . | sort | uniq

# Find arbitrary spacing
grep -rh -oE "(margin|padding|gap):\s*[0-9]+px" --include="*.css" . | grep -v "0px\|4px\|8px\|12px\|16px\|20px\|24px\|32px\|40px\|48px\|64px" | sort | uniq
```

### Step 8: Produce the report

```
DESIGN SYSTEM AUDIT
===================
Stack: Next.js + Tailwind (dark mode: class)
Light mode tokens found: 12
Dark mode tokens found: 9 (3 missing overrides)

━━━ CRITICAL ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

CONTRAST [LIGHT MODE]
  ✗ text-gray-400 on bg-white: 2.9:1, need 4.5:1 for normal text
    → components/Badge.tsx:23, components/Hint.tsx:8
    Fix: text-gray-400 → text-gray-600

CONTRAST [DARK MODE]
  ✗ text-gray-500 on bg-gray-900: 3.8:1, need 4.5:1
    → same components, dark: variant also failing
    Fix: dark:text-gray-400 (4.7:1 on gray-900)

DARK MODE BROKEN
  ✗ components/Card.tsx: bg-white, no dark: bg variant (5 instances)
  ✗ components/Input.tsx: placeholder text hardcoded #9ca3af, no dark:

KEYBOARD
  ✗ components/Dropdown.tsx:34, <div onClick={open}> not keyboard accessible
    Fix: change to <button> or add role="button" tabIndex={0} onKeyDown

━━━ HIGH ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

TOKENS
  ! #8458D8 appears 14× across 6 files, no token defined
  ! #1a1a2e appears 9× across 5 files, no token defined
  → Extract to --color-primary and --color-text

FOCUS
  ! focus:outline-none without focus-visible:ring-* on 8 interactive elements
  → Add: focus-visible:ring-2 focus-visible:ring-violet-500 focus-visible:ring-offset-2

DARK MODE TOKENS
  ! --color-text-secondary defined in :root but no dark override
  ! --color-border defined in :root but no dark override

━━━ MEDIUM ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ALT TEXT
  ! 3 <img> elements missing alt attribute

SHADOWS
  ! box-shadow hardcoded in 2 components, won't adapt in dark mode

TYPOGRAPHY
  ! font-size: 13px, 15px found, not on standard scale

━━━ LOW ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  · text-gray-500 passes AA (4.6:1) but fails AAA (7:1)
  · Missing <meta name="color-scheme" content="light dark">

SUMMARY
  Critical: 5  |  High: 4  |  Medium: 3  |  Low: 2
  WCAG AA: FAIL, 2 contrast failures (light + dark)
  Dark mode: PARTIAL, exists but 5 components missing dark variants
  Token coverage: 31% of colour values are tokenised
```

---

## Mode: Generate

Build a complete design system from a brand colour or from scratch.

### Step 1: Gather inputs

Ask for:
- **Primary brand colour** (hex): required
- **Secondary/accent colour** (hex): optional
- **Neutral preference**: cool grey / warm grey / purple-grey
- **Personality**: clean/minimal · warm/friendly · bold/expressive · dark/dramatic
- **Stack**: Tailwind · CSS custom properties · both
- **Dark mode approach**: Tailwind `dark:` class · `data-theme` attribute · `prefers-color-scheme` only

### Step 2: Generate the full token set

From the primary colour, derive:

1. **9-stop colour scale** (50-900) by adjusting HSL lightness
2. **Semantic light mode tokens** mapping to scale stops
3. **Semantic dark mode tokens**: different stops, adjusted for dark backgrounds
4. **Neutral scale** (greys with a hint of the primary hue)
5. **Status colours** (destructive, success, warning) harmonised with primary

Key principle for dark mode tokens:
- Light mode primary → use mid-scale (500/600)
- Dark mode primary → use lighter scale (300/400), same hue, higher contrast on dark bg

```
Example from #8458D8 (violet):

LIGHT MODE                    DARK MODE
--color-primary: #8458D8     --color-primary: #a78bfa  (lighter, still readable)
--color-primary-hover: #6b3fc0   --color-primary-hover: #8b5cf6
--color-bg: #ffffff           --color-bg: #0a0a14
--color-surface: #f8f5ff      --color-surface: #1a1a2e
--color-text: #1a1a2e         --color-text: #f0eeff
--color-text-secondary: #5a5a7a  --color-text-secondary: #a89fc0
--color-border: #e5e2f0       --color-border: #2d2a45
```

### Step 3: Verify contrast for both modes

Before outputting, verify every text/background semantic pair:

| Pair | Light ratio | Dark ratio | Status |
|------|-------------|------------|--------|
| text on bg | must be ≥ 4.5:1 | must be ≥ 4.5:1 | check both |
| text-secondary on bg | must be ≥ 4.5:1 | must be ≥ 4.5:1 | check both |
| primary on bg | if used as text, ≥ 4.5:1 | if used as text, ≥ 4.5:1 | check both |
| white on primary button | ≥ 4.5:1 | ≥ 4.5:1 | check both |

Adjust scale stops until all pairs pass. Never output a token set with a contrast failure.

### Step 4: Output

Generate the complete CSS + Tailwind config. See `references/token-template.md` for the full boilerplate.

---

## Mode: Fix

Targeted fix for a specific issue. Examples:

**"fix my contrast"**
1. Identify failing colour pair
2. Find the minimum passing alternative (closest value that passes 4.5:1)
3. Check the fix doesn't break the dark mode version
4. Apply

**"add dark mode to this component"**
1. Read the component
2. Identify every colour class without a `dark:` variant
3. Propose the dark pair for each (see `references/dark-mode-pairs.md`)
4. Apply if confirmed

**"extract my tokens"**
1. Scan for most-used hardcoded values
2. Propose semantic names
3. Generate the `:root {}` block
4. Replace hardcoded values with `var(--token-name)`

---

## Mode: Check (quick)

Single contrast check. Usage: `/design-system check #8458D8 on #ffffff`

1. Calculate relative luminance for each colour
2. Compute contrast ratio
3. Report: ratio, AA pass/fail for normal text, AA pass/fail for large text, AAA status
4. If fail: suggest the nearest passing shade on the same hue

---

## References

- `references/contrast-table.md`: common colour pair ratios, light and dark mode
- `references/token-template.md`: complete CSS + Tailwind token boilerplate
- `references/dark-mode-pairs.md`: Tailwind light→dark pairing guide
- `references/a11y-checklist.md`: full WCAG 2.1 AA checklist

---

## Relationship to other skills

This is the unified entry point. The standalone skills cover the same territory in more depth:
- **web-design-guidelines**: more detailed audit format and typography/spacing reference
- **design-tokens**: deep dive into token extraction and generation
- **wcag-audit**: full WCAG checklist including keyboard, ARIA, forms, motion
- **dark-mode**: implementation guide for all dark mode approaches

Use this skill for day-to-day work. Use the standalone skills when you need deep reference material on a specific topic.
