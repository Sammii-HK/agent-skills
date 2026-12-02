# Dark Mode Implementation Reference

## The three approaches

### 1. CSS `prefers-color-scheme` (system only, no toggle)

```css
:root {
  --color-background: white;
  --color-text: #111827;
}

@media (prefers-color-scheme: dark) {
  :root {
    --color-background: #0a0a14;
    --color-text: #f0eeff;
  }
}
```

Pros: zero JS, respects system preference automatically.
Cons: can't offer a manual toggle.

### 2. `[data-theme]` attribute (toggle + system default)

```css
:root,
[data-theme="light"] {
  --color-background: white;
  --color-text: #111827;
}

[data-theme="dark"] {
  --color-background: #0a0a14;
  --color-text: #f0eeff;
}
```

```ts
// Set initial theme from system preference, then let user toggle
const stored = localStorage.getItem('theme')
const system = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
document.documentElement.dataset.theme = stored ?? system
```

Pros: toggle works, system default works, no flash on load if script runs early.
Cons: requires JS for the toggle.

### 3. Tailwind `dark:` variant (most common in Next.js)

```ts
// tailwind.config.ts
export default { darkMode: 'class' }  // or 'media' for system-only
```

```tsx
<div className="bg-white dark:bg-gray-900 text-gray-900 dark:text-gray-100">
```

Toggle: add/remove `dark` class on `<html>`.

Pros: co-located styles, clear what changes in dark mode.
Cons: verbose, easy to miss a `dark:` variant.

## Flash of unstyled content (FOUC)

The theme must be set before first paint. In Next.js, add an inline script tag in `<head>` that reads `localStorage` and sets the class before React hydrates. The script should only reference a static, trusted string, never inject user-supplied content this way.

Example logic (as a string passed to a script tag):
```
const t = localStorage.getItem('theme') ||
  (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
document.documentElement.classList.toggle('dark', t === 'dark')
```

This must be a static string with no dynamic user input. Safe because the string is authored at build time and no external data flows into it.

## Common dark mode failures

### Hardcoded colours that don't invert

```tsx
// BAD: hardcoded, breaks in dark mode
<p style={{ color: '#1a1a2e' }}>Text</p>

// GOOD: uses token
<p className="text-text">Text</p>
// or
<p style={{ color: 'var(--color-text)' }}>Text</p>
```

### Shadows that look wrong in dark mode

Light mode shadows: `rgba(0, 0, 0, 0.1)`, fine on white background.
Dark mode: shadows should be darker/more subtle, often using the primary colour with opacity.

```css
:root {
  --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}
[data-theme="dark"] {
  --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.4);
  /* Or brand-tinted shadow: */
  --shadow-md: 0 4px 20px -1px rgba(132, 88, 216, 0.15);
}
```

### Images without dark mode treatment

SVG icons with hardcoded `fill="black"` will vanish on dark backgrounds. Use `currentColor` instead:

```svg
<svg fill="currentColor" ...>
```

Photos don't need treatment. Illustrations with light backgrounds may need a dark variant or CSS filter:

```css
[data-theme="dark"] img.illustration {
  filter: brightness(0.85) contrast(1.1);
}
```

### Missing dark variants for interactive states

Don't just add `dark:bg-gray-900` to a container and forget hover/focus/active states:

```tsx
// BAD: hover works in light, breaks in dark
<button className="hover:bg-gray-100 dark:bg-gray-800">

// GOOD: dark hover/focus variants too
<button className="hover:bg-gray-100 dark:bg-gray-800 dark:hover:bg-gray-700 focus:ring-2 dark:focus:ring-violet-400">
```

## Dark mode audit checklist

- [ ] Every `bg-white` or `bg-gray-50` has a `dark:bg-*` equivalent
- [ ] Every `text-gray-900` or dark text has a `dark:text-*` equivalent
- [ ] Every `border-gray-200` has a `dark:border-*` equivalent
- [ ] Shadows are darker/brand-tinted in dark mode
- [ ] SVG icons use `currentColor` not hardcoded fills
- [ ] Input backgrounds, placeholders, and focus rings all have dark variants
- [ ] Code blocks / syntax highlighting has a dark theme
- [ ] No FOUC: theme script runs before paint
- [ ] Scrollbars styled for dark mode (`::-webkit-scrollbar` or `scrollbar-color`)
- [ ] `<meta name="color-scheme" content="light dark">` in `<head>`

## Scrollbar styling

```css
/* Webkit (Chrome, Safari, Edge) */
::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-track { background: var(--color-background); }
::-webkit-scrollbar-thumb { background: var(--color-border); border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: var(--color-text-secondary); }

/* Firefox */
* { scrollbar-color: var(--color-border) var(--color-background); scrollbar-width: thin; }
```
