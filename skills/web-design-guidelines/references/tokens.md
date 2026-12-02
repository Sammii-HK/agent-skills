# Design Tokens Reference

## What are design tokens?

Design tokens are named variables that store visual design decisions: colours, type sizes, spacing, radii, shadows. They are the bridge between design and code, one source of truth that both Figma and your CSS reference.

Without tokens: `background: #8458D8` scattered across 40 files.
With tokens: `background: var(--color-primary)` everywhere, changed in one place.

## Token tiers

### Tier 1: Primitive (raw values)
Named by their value. Never used in components directly.

```css
:root {
  --violet-100: #f5f0ff;
  --violet-200: #ede0ff;
  --violet-400: #a78bfa;
  --violet-600: #7c3aed;
  --violet-800: #5b21b6;
  --violet-900: #4c1d95;

  --gray-50: #f9fafb;
  --gray-100: #f3f4f6;
  --gray-400: #9ca3af;
  --gray-600: #4b5563;
  --gray-900: #111827;
}
```

### Tier 2: Semantic (named by purpose)
These are what components actually use. They reference primitives.

```css
:root {
  --color-primary: var(--violet-600);
  --color-primary-hover: var(--violet-800);
  --color-background: white;
  --color-surface: var(--gray-50);
  --color-text: var(--gray-900);
  --color-text-secondary: var(--gray-600);
  --color-text-disabled: var(--gray-400);
  --color-border: var(--gray-100);
  --color-focus: var(--violet-600);
}

[data-theme="dark"] {
  --color-background: #0a0a14;
  --color-surface: #12121e;
  --color-text: #f0eeff;
  --color-text-secondary: var(--violet-200);
  --color-border: #2a2a40;
}
```

### Tier 3: Component (optional, for large systems)
Per-component overrides. Only worth adding for highly customised design systems.

```css
/* Only needed if --color-primary isn't right for buttons */
:root {
  --btn-bg: var(--color-primary);
  --btn-text: white;
  --btn-radius: 0.5rem;
}
```

## Naming convention

Use `--{category}-{variant}-{state}` pattern:

```
--color-primary             → the main brand colour
--color-primary-hover       → hover state
--color-primary-active      → active/pressed state
--color-primary-subtle      → tinted background, not text
--color-text                → body text
--color-text-secondary      → muted/helper text
--color-text-on-primary     → text placed on --color-primary background
--color-surface             → card/panel backgrounds
--color-surface-raised      → elevated surfaces (modals, popovers)
--color-border              → default border
--color-border-focus        → focused input border
--space-{n}                 → spacing (1=4px, 2=8px, 4=16px, 8=32px)
--radius-{size}             → border radii (sm, md, lg, full)
--shadow-{size}             → box shadows (sm, md, lg, xl)
--font-size-{scale}         → xs, sm, base, lg, xl, 2xl, 3xl, 4xl
--font-weight-{name}        → normal, medium, semibold, bold
--duration-{speed}          → fast (100ms), normal (200ms), slow (300ms)
```

## Tailwind integration

If using Tailwind, define tokens in `tailwind.config.ts` and reference CSS vars:

```ts
// tailwind.config.ts
export default {
  theme: {
    extend: {
      colors: {
        primary: 'var(--color-primary)',
        'primary-hover': 'var(--color-primary-hover)',
        background: 'var(--color-background)',
        surface: 'var(--color-surface)',
        text: 'var(--color-text)',
        'text-secondary': 'var(--color-text-secondary)',
        border: 'var(--color-border)',
      },
    },
  },
}
```

Then in components: `className="bg-surface text-text border border-border"`

## Extracting tokens from an existing codebase

1. Run: `grep -rh "#[0-9a-fA-F]\{3,6\}" --include="*.css" . | sort | uniq -c | sort -rn | head -20`
2. The top 10 most-used hex values should become tokens
3. Give each a semantic name based on where it appears (primary CTA = `--color-primary`, muted text = `--color-text-secondary`)
4. Search-and-replace each hex with the token
5. Declare all tokens in a single `:root {}` block in `globals.css` or a dedicated `tokens.css`

## Red flags in a codebase

- `#` hex values in component TSX/JSX inline styles, hardcoded, can't theme
- Multiple shades of the same hue that differ by 5-10%, probably meant to be one token
- Different files using different hex values for "the same" colour (e.g. `#1a1a1a` and `#111111` both used as "dark background")
- No `:root {}` block defining variables anywhere
- Tailwind `arbitrary values` like `bg-[#8458D8]` scattered everywhere
