# Tailwind Light → Dark Pairing Guide

Every light mode class paired with its dark mode equivalent. Use these as defaults, adjust if your brand colours differ.

## Backgrounds

| Light class | Dark pair | Notes |
|------------|----------|-------|
| bg-white | dark:bg-gray-950 | Page background |
| bg-gray-50 | dark:bg-gray-900 | Subtle page bg |
| bg-gray-100 | dark:bg-gray-800 | Surface / card bg |
| bg-gray-200 | dark:bg-gray-700 | Elevated surface |
| bg-white (card) | dark:bg-gray-900 | Cards on white page |
| bg-gray-50 (card) | dark:bg-gray-800 | Cards on subtle bg |

## Text

| Light class | Dark pair | Contrast check |
|------------|----------|----------------|
| text-gray-900 | dark:text-gray-100 | Both ≥ 18:1 ✅✅ |
| text-gray-800 | dark:text-gray-200 | Both ≥ 14:1 ✅✅ |
| text-gray-700 | dark:text-gray-300 | Both ≥ 10:1 ✅✅ |
| text-gray-600 | dark:text-gray-400 | L: 7.2:1 ✅ D: 6.1:1 ✅ |
| text-gray-500 | dark:text-gray-400 | L: 4.6:1 ✅ D: 6.1:1 ✅ |
| **text-gray-400** | **dark:text-gray-300** | L: 2.9:1 ✗, **don't use text-gray-400 in light** |

## Brand / Primary colours

| Light class | Dark pair | Notes |
|------------|----------|-------|
| text-violet-700 | dark:text-violet-400 | Both pass AA ✅ |
| text-violet-600 | dark:text-violet-400 | L: 4.9:1 ✅ D: 6.6:1 ✅ |
| bg-violet-600 (button) | dark:bg-violet-500 | Keep white text both modes |
| bg-violet-100 | dark:bg-violet-950 | Tinted bg |
| text-blue-700 | dark:text-blue-400 | Both pass AA ✅ |
| bg-blue-600 (button) | dark:bg-blue-500 | Keep white text both modes |

## Borders

| Light class | Dark pair |
|------------|----------|
| border-gray-200 | dark:border-gray-700 |
| border-gray-100 | dark:border-gray-800 |
| border-gray-300 | dark:border-gray-600 |
| divide-gray-200 | dark:divide-gray-700 |
| ring-gray-200 | dark:ring-gray-700 |

## Interactive states

| Light class | Dark pair |
|------------|----------|
| hover:bg-gray-100 | dark:hover:bg-gray-800 |
| hover:bg-gray-50 | dark:hover:bg-gray-900 |
| hover:bg-violet-50 | dark:hover:bg-violet-950 |
| active:bg-gray-200 | dark:active:bg-gray-700 |
| focus-visible:ring-violet-600 | dark:focus-visible:ring-violet-400 |

## Shadows

Shadows need special handling in dark mode, black shadows become invisible.

| Light | Dark |
|-------|------|
| shadow-sm | dark:shadow-none or dark:shadow-gray-900 |
| shadow-md | dark:shadow-gray-950/50 |
| shadow-lg | dark:shadow-gray-950/75 |

Better approach in dark mode: use border + subtle background lift instead of shadow:
```tsx
// Light: shadow card
<div className="shadow-md rounded-xl
                dark:shadow-none dark:border dark:border-gray-700 dark:bg-gray-900">
```

Or use brand-tinted glow in dark mode:
```tsx
<div className="shadow-md dark:shadow-violet-950/50">
```

## Complete component example

```tsx
// Card: light and dark mode, both WCAG AA compliant
<div className="
  bg-white dark:bg-gray-900
  border border-gray-100 dark:border-gray-800
  rounded-xl
  shadow-sm dark:shadow-none
  p-6
">
  <h2 className="text-gray-900 dark:text-gray-100 font-semibold text-xl">
    Title
  </h2>
  <p className="text-gray-600 dark:text-gray-400 mt-2 text-base leading-relaxed">
    Body text: 7.2:1 light, 6.1:1 dark. Both pass AA.
  </p>
  <span className="text-gray-500 dark:text-gray-400 text-sm">
    Muted: 4.6:1 light, 6.1:1 dark. Both pass AA.
  </span>
  <button className="
    mt-4 px-4 py-2 rounded-lg text-sm font-medium
    bg-violet-600 dark:bg-violet-500
    text-white
    hover:bg-violet-700 dark:hover:bg-violet-400
    focus-visible:outline-none
    focus-visible:ring-2 focus-visible:ring-violet-500 dark:focus-visible:ring-violet-400
    focus-visible:ring-offset-2 dark:focus-visible:ring-offset-gray-900
  ">
    Action
  </button>
</div>
```

## Anti-patterns

```tsx
// ✗ Same grey in both modes, fails dark
<p className="text-gray-500 dark:text-gray-500">

// ✗ Hardcoded colour bypasses token system
<p style={{ color: '#6b7280' }}>

// ✗ No dark variant at all
<div className="bg-white">

// ✗ Light bg colour used in dark (way too light)
<div className="bg-white dark:bg-gray-100">

// ✗ Dark text on dark bg (forget to flip)
<p className="text-gray-900 dark:text-gray-900">
```
