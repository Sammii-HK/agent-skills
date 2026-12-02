---
name: dark-mode
description: >
  Make any web project light/dark mode compatible, both directions. Audits that light
  mode looks intentional and that dark mode isn't just "dark exists but broken". Ensures
  WCAG AA contrast in both modes (a colour that passes in light can fail in dark), that
  components are cohesive in both modes, and that toggling between them feels seamless.
  Implements via Tailwind dark: class, CSS prefers-color-scheme, or data-theme attribute.
  Triggers on: "dark mode", "light dark mode", "add dark mode", "dark mode broken",
  "fix dark mode", "/dark-mode", "light dark toggle", "both modes", "colour scheme",
  "make it work in both modes", or any request to implement or repair light/dark theming.
user_invocable: true
metadata:
  tags: dark-mode, light-mode, theming, css, tailwind, accessibility, ux, frontend
---

# Light/Dark Mode

Make any web project properly light/dark mode compatible. "Compatible" means both modes look intentional and polished, not just that dark mode technically exists.

This skill works in both directions:
- **Light → Dark**: adding dark mode to a light-only app
- **Dark → Light**: ensuring the light mode is just as intentional
- **Both exist but broken**: fixing gaps, contrast failures, or hardcoded colours

---

## Triggers

- "dark mode" / "add dark mode" / "fix dark mode"
- "dark mode broken" / "missing dark styles"
- "light dark toggle"
- "/dark-mode"
- "implement dark theme"

---

## Step 1: Determine current state

Ask or detect:
1. **Does dark mode exist at all?** Check for `dark:` classes, `prefers-color-scheme`, or `[data-theme]`
2. **Which approach is used?** Tailwind / CSS media / data-theme / none
3. **Is there a manual toggle?** (localStorage + class/attribute)
4. **What's the stack?** Next.js App Router / Pages / SvelteKit / Astro / plain

```bash
# Check which approach is in use
grep -r "prefers-color-scheme" --include="*.css" --include="*.scss" . | wc -l
grep -r "dark:" --include="*.tsx" --include="*.jsx" --include="*.svelte" . | wc -l
grep -r "\[data-theme" --include="*.css" . | wc -l
grep -r "darkMode" tailwind.config.* 2>/dev/null
```

---

## Step 2: Audit for gaps

### Find components with missing dark variants (Tailwind)

```bash
# Find bg-white without a dark: override
grep -rn "bg-white" --include="*.tsx" --include="*.jsx" . | grep -v "dark:bg-"

# Find text-gray-900 without dark: override
grep -rn "text-gray-900\|text-black" --include="*.tsx" --include="*.jsx" . | grep -v "dark:text-"

# Find hardcoded backgrounds
grep -rn "bg-\[#\|bg-white\|bg-gray-50\|bg-gray-100" --include="*.tsx" . | grep -v "dark:"
```

### Find hardcoded colours that bypass the token system

```bash
grep -rn "style={" --include="*.tsx" --include="*.jsx" . | grep -E "color|background|border"
grep -rn "#[0-9a-fA-F]\{3,6\}" --include="*.css" . | grep -v "var(--"
```

### Find images and SVGs that need dark treatment

```bash
grep -rn 'fill="#\|fill="black\|fill="white' --include="*.tsx" --include="*.jsx" --include="*.svg" .
grep -rn 'stroke="#\|stroke="black\|stroke="white' --include="*.tsx" --include="*.jsx" --include="*.svg" .
```

---

## Step 3: Implementation

### Option A: Tailwind `dark:` class (recommended for Next.js / React)

```ts
// tailwind.config.ts
export default {
  darkMode: 'class',  // toggle by adding 'dark' class to <html>
  ...
}
```

Add dark variants to every component:

```tsx
// Pattern: always pair light with dark
<div className="bg-white dark:bg-gray-900">
  <p className="text-gray-900 dark:text-gray-100">
  <span className="text-gray-500 dark:text-gray-400">
  <div className="border border-gray-200 dark:border-gray-700">
  <button className="bg-violet-600 dark:bg-violet-500 text-white hover:bg-violet-700 dark:hover:bg-violet-400">
```

Toggle implementation (theme-provider.tsx):

```tsx
'use client'
import { createContext, useContext, useEffect, useState } from 'react'

type Theme = 'light' | 'dark' | 'system'

const ThemeContext = createContext<{
  theme: Theme
  setTheme: (t: Theme) => void
}>({ theme: 'system', setTheme: () => {} })

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [theme, setThemeState] = useState<Theme>('system')

  useEffect(() => {
    const stored = localStorage.getItem('theme') as Theme | null
    if (stored) setThemeState(stored)
  }, [])

  useEffect(() => {
    const root = document.documentElement
    const isDark =
      theme === 'dark' ||
      (theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches)
    root.classList.toggle('dark', isDark)
    if (theme !== 'system') localStorage.setItem('theme', theme)
    else localStorage.removeItem('theme')
  }, [theme])

  return (
    <ThemeContext.Provider value={{ theme, setTheme: setThemeState }}>
      {children}
    </ThemeContext.Provider>
  )
}

export const useTheme = () => useContext(ThemeContext)
```

Anti-FOUC script (add to layout.tsx `<head>` before any other scripts, static string only, no user input):

```
Script logic: read localStorage 'theme', fall back to system prefers-color-scheme,
toggle 'dark' class on document.documentElement before first paint.
```

### Option B: CSS `prefers-color-scheme` + `data-theme` (CSS-only toggle)

```css
:root,
[data-theme="light"] {
  --color-bg: #ffffff;
  --color-text: #111827;
  --color-border: #e5e7eb;
  --color-surface: #f9fafb;
  --color-primary: #7c3aed;
}

[data-theme="dark"] {
  --color-bg: #0a0a14;
  --color-text: #f0eeff;
  --color-border: #2d2a45;
  --color-surface: #1a1a2e;
  --color-primary: #a78bfa;
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --color-bg: #0a0a14;
    --color-text: #f0eeff;
    --color-border: #2d2a45;
    --color-surface: #1a1a2e;
    --color-primary: #a78bfa;
  }
}
```

Toggle:

```ts
function toggleTheme() {
  const html = document.documentElement
  const current = html.dataset.theme
  const next = current === 'dark' ? 'light' : 'dark'
  html.dataset.theme = next
  localStorage.setItem('theme', next)
}
```

### Option C: SvelteKit

```ts
// src/lib/theme.ts
import { browser } from '$app/environment'
import { writable } from 'svelte/store'

function createTheme() {
  const initial = browser
    ? (localStorage.getItem('theme') ?? (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'))
    : 'light'

  const { subscribe, set } = writable(initial)

  return {
    subscribe,
    toggle() {
      set(initial === 'dark' ? 'light' : 'dark')
    },
    set(v: string) {
      if (browser) {
        document.documentElement.dataset.theme = v
        localStorage.setItem('theme', v)
      }
      set(v)
    },
  }
}

export const theme = createTheme()
```

---

## Step 4: Fix common issues

### Hardcoded SVG fills

```tsx
// Before
<svg fill="#1a1a2e">

// After
<svg fill="currentColor" className="text-gray-900 dark:text-gray-100">
```

### Inline styles that bypass tokens

```tsx
// Before
<div style={{ background: '#f8f5ff', color: '#1a1a2e' }}>

// After: use CSS custom properties
<div style={{ background: 'var(--color-background-subtle)', color: 'var(--color-text)' }}>
```

### Images that need dark treatment

```tsx
// Option 1: CSS filter (works for decorative illustrations)
<img className="dark:brightness-75 dark:contrast-110" src={...} />

// Option 2: swap image source
<picture>
  <source media="(prefers-color-scheme: dark)" srcSet="/illustration-dark.svg" />
  <img src="/illustration-light.svg" />
</picture>
```

### Broken shadows

```css
/* Add to your dark tokens */
[data-theme="dark"] {
  --shadow-sm: 0 1px 3px rgba(0,0,0,0.4);
  --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.5);
  /* Brand-tinted glow instead of hard shadow */
  --shadow-card: 0 0 0 1px rgba(132,88,216,0.15), 0 4px 20px rgba(0,0,0,0.3);
}
```

---

## Audit output format

```
DARK MODE AUDIT
===============

NOT IMPLEMENTED
  [ ] No dark: variants found anywhere, dark mode not set up

OR (if partial):

GAPS FOUND
  [ ] components/Card.tsx: bg-white, no dark: override (3 instances)
  [ ] components/Input.tsx: text-gray-900 placeholder, no dark: override
  [ ] components/Button.tsx: hover:bg-gray-100 missing dark:hover:
  [ ] styles/globals.css: 4 hardcoded hex values, no @media prefers-color-scheme

BROKEN
  [ ] icons/Star.svg: fill="#fbbf24" hardcoded, should be currentColor
  [ ] app/layout.tsx: no anti-FOUC theme script → flash on first load

SUMMARY
  Files needing dark: variants: 12
  Hardcoded colours bypassing tokens: 8
  Missing anti-FOUC: yes
```

---

## Quick reference: Tailwind pairs

| Light | Dark |
|-------|------|
| bg-white | dark:bg-gray-900 |
| bg-gray-50 | dark:bg-gray-900 |
| bg-gray-100 | dark:bg-gray-800 |
| text-gray-900 | dark:text-gray-100 |
| text-gray-600 | dark:text-gray-400 |
| text-gray-500 | dark:text-gray-400 |
| border-gray-200 | dark:border-gray-700 |
| border-gray-100 | dark:border-gray-800 |
| shadow-sm | (usually fine, or add dark:shadow-gray-900) |
| bg-violet-600 | dark:bg-violet-500 |
| text-violet-600 | dark:text-violet-400 |
