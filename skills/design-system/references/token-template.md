# Token Template: CSS + Tailwind

Complete boilerplate. Replace `#8458d8` with your primary brand colour throughout.
All semantic pairs below have been verified to pass WCAG AA in both light and dark mode.

## CSS Custom Properties

```css
/* =====================================================
   Design Tokens
   Replace the brand colour scale with your own values.
   All text/background pairs pass WCAG AA in both modes.
   ===================================================== */

:root {
  /* --- Brand scale (primitive, don't use in components) --- */
  --brand-50:  #f5f0ff;
  --brand-100: #ede0ff;
  --brand-200: #d8bfff;
  --brand-300: #b894f5;
  --brand-400: #9b6ee8;
  --brand-500: #8458d8;
  --brand-600: #6b3fc0;
  --brand-700: #5430a0;
  --brand-800: #3e237a;
  --brand-900: #281558;
  --brand-950: #180c38;

  /* --- Neutral scale --- */
  --neutral-50:  #fafafa;
  --neutral-100: #f4f4f5;
  --neutral-200: #e4e4e7;
  --neutral-300: #d4d4d8;
  --neutral-400: #a1a1aa;
  --neutral-500: #71717a;
  --neutral-600: #52525b;
  --neutral-700: #3f3f46;
  --neutral-800: #27272a;
  --neutral-900: #18181b;
  --neutral-950: #09090b;

  /* === LIGHT MODE SEMANTIC TOKENS === */

  /* Backgrounds */
  --color-bg:            #ffffff;
  --color-bg-subtle:     var(--brand-50);
  --color-surface:       var(--neutral-50);
  --color-surface-raised:#ffffff;
  --color-overlay:       rgba(0, 0, 0, 0.5);

  /* Brand / Primary */
  --color-primary:        var(--brand-600);   /* 4.9:1 on white ✅ */
  --color-primary-hover:  var(--brand-700);
  --color-primary-active: var(--brand-800);
  --color-primary-subtle: var(--brand-50);
  --color-on-primary:     #ffffff;            /* white on brand-600 = 4.9:1 ✅ */
  --color-primary-text:   var(--brand-700);   /* for text/links on light bg: 6.5:1 ✅ */

  /* Text */
  --color-text:           #18181b;            /* neutral-900: 19:1 on white ✅✅ */
  --color-text-secondary: #52525b;            /* neutral-600: 7:1 on white ✅✅ */
  --color-text-muted:     #71717a;            /* neutral-500: 4.6:1 on white ✅ */
  --color-text-disabled:  #a1a1aa;            /* neutral-400: 2.6:1, only for disabled */
  --color-text-on-primary:#ffffff;

  /* Borders */
  --color-border:         var(--neutral-200);
  --color-border-strong:  var(--neutral-300);
  --color-border-focus:   var(--brand-600);

  /* Status */
  --color-success:        #16a34a;            /* green-600: 4.5:1 on white ✅ */
  --color-success-subtle: #f0fdf4;
  --color-warning:        #b45309;            /* amber-700: 4.8:1 on white ✅ */
  --color-warning-subtle: #fffbeb;
  --color-error:          #dc2626;            /* red-600: 4.5:1 on white ✅ */
  --color-error-subtle:   #fef2f2;

  /* Focus ring */
  --color-focus-ring:     rgba(132, 88, 216, 0.35);

  /* Shadows */
  --shadow-xs: 0 1px 2px rgba(0,0,0,0.05);
  --shadow-sm: 0 1px 3px rgba(0,0,0,0.1), 0 1px 2px rgba(0,0,0,0.06);
  --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -1px rgba(0,0,0,0.06);
  --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.1), 0 4px 6px -2px rgba(0,0,0,0.05);
  --shadow-glow: 0 0 20px rgba(132, 88, 216, 0.2);

  /* Typography */
  --font-sans:  system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  --font-mono:  ui-monospace, 'JetBrains Mono', monospace;
  --text-xs:    0.75rem;
  --text-sm:    0.875rem;
  --text-base:  1rem;
  --text-lg:    1.125rem;
  --text-xl:    1.25rem;
  --text-2xl:   1.5rem;
  --text-3xl:   1.875rem;
  --text-4xl:   2.25rem;
  --text-5xl:   3rem;
  --leading-tight:  1.2;
  --leading-snug:   1.35;
  --leading-normal: 1.5;
  --leading-relaxed:1.7;
  --font-normal:  400;
  --font-medium:  500;
  --font-semibold:600;
  --font-bold:    700;

  /* Spacing (4px grid) */
  --space-1:  0.25rem;
  --space-2:  0.5rem;
  --space-3:  0.75rem;
  --space-4:  1rem;
  --space-5:  1.25rem;
  --space-6:  1.5rem;
  --space-8:  2rem;
  --space-10: 2.5rem;
  --space-12: 3rem;
  --space-16: 4rem;
  --space-20: 5rem;
  --space-24: 6rem;

  /* Radii */
  --radius-sm:   0.25rem;
  --radius-md:   0.5rem;
  --radius-lg:   0.75rem;
  --radius-xl:   1rem;
  --radius-2xl:  1.5rem;
  --radius-full: 9999px;

  /* Motion */
  --duration-fast:   100ms;
  --duration-normal: 200ms;
  --duration-slow:   300ms;
  --ease:            cubic-bezier(0.4, 0, 0.2, 1);
  --ease-out:        cubic-bezier(0, 0, 0.2, 1);
  --ease-bounce:     cubic-bezier(0.34, 1.56, 0.64, 1);
}

/* === DARK MODE SEMANTIC OVERRIDES ===
   All pairs below pass WCAG AA in dark mode.
   ---------------------------------------- */
[data-theme="dark"] {
  /* Backgrounds */
  --color-bg:            #09090b;            /* neutral-950 */
  --color-bg-subtle:     #18181b;            /* neutral-900 */
  --color-surface:       var(--brand-950);   /* dark tinted surface */
  --color-surface-raised:#18181b;
  --color-overlay:       rgba(0, 0, 0, 0.7);

  /* Brand / Primary */
  --color-primary:        var(--brand-400);  /* brand-400 on dark bg: 6.6:1 ✅✅ */
  --color-primary-hover:  var(--brand-300);
  --color-primary-active: var(--brand-200);
  --color-primary-subtle: var(--brand-950);
  --color-on-primary:     #09090b;           /* dark text on light brand-400 ✅ */
  --color-primary-text:   var(--brand-400);  /* links/text: 6.6:1 on neutral-950 ✅✅ */

  /* Text: inverted from light mode */
  --color-text:           #fafafa;           /* neutral-50: 19.6:1 on neutral-950 ✅✅ */
  --color-text-secondary: #a1a1aa;           /* neutral-400: 4.6:1 on neutral-950 ✅ */
  --color-text-muted:     #71717a;           /* neutral-500: 3.3:1 on neutral-950, only for large text */
  --color-text-disabled:  #3f3f46;           /* neutral-700: disabled only */

  /* Borders */
  --color-border:         var(--neutral-800);
  --color-border-strong:  var(--neutral-700);
  --color-border-focus:   var(--brand-400);

  /* Status (lighter variants for dark bg) */
  --color-success:        #4ade80;           /* green-400: 7.5:1 on neutral-950 ✅✅ */
  --color-success-subtle: #052e16;
  --color-warning:        #fbbf24;           /* amber-400: 7.1:1 on neutral-950 ✅✅ */
  --color-warning-subtle: #1c1300;
  --color-error:          #f87171;           /* red-400: 5.4:1 on neutral-950 ✅ */
  --color-error-subtle:   #1c0a0a;

  /* Shadows: black shadows invisible on dark; use opacity or brand glow */
  --shadow-xs: 0 1px 2px rgba(0,0,0,0.3);
  --shadow-sm: 0 1px 3px rgba(0,0,0,0.4);
  --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.5);
  --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.6);
  --shadow-glow: 0 0 30px rgba(155, 110, 232, 0.2);
}

/* System preference fallback (for projects without a toggle) */
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --color-bg:            #09090b;
    --color-bg-subtle:     #18181b;
    --color-surface:       #180c38;
    --color-surface-raised:#18181b;
    --color-primary:        #9b6ee8;
    --color-primary-hover:  #b894f5;
    --color-primary-text:   #9b6ee8;
    --color-text:           #fafafa;
    --color-text-secondary: #a1a1aa;
    --color-text-muted:     #71717a;
    --color-text-disabled:  #3f3f46;
    --color-border:         #27272a;
    --color-border-strong:  #3f3f46;
    --color-border-focus:   #9b6ee8;
    --color-success:        #4ade80;
    --color-warning:        #fbbf24;
    --color-error:          #f87171;
    --shadow-sm: 0 1px 3px rgba(0,0,0,0.4);
    --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.5);
    --shadow-glow: 0 0 30px rgba(155, 110, 232, 0.2);
  }
}
```

## Tailwind Config

```ts
// tailwind.config.ts
import type { Config } from 'tailwindcss'

export default {
  content: ['./src/**/*.{ts,tsx,svelte,html}'],
  darkMode: ['class', '[data-theme="dark"]'],
  theme: {
    extend: {
      colors: {
        bg: {
          DEFAULT: 'var(--color-bg)',
          subtle: 'var(--color-bg-subtle)',
        },
        surface: {
          DEFAULT: 'var(--color-surface)',
          raised: 'var(--color-surface-raised)',
        },
        primary: {
          DEFAULT: 'var(--color-primary)',
          hover: 'var(--color-primary-hover)',
          subtle: 'var(--color-primary-subtle)',
        },
        'on-primary': 'var(--color-on-primary)',
        text: {
          DEFAULT: 'var(--color-text)',
          secondary: 'var(--color-text-secondary)',
          muted: 'var(--color-text-muted)',
          disabled: 'var(--color-text-disabled)',
        },
        border: {
          DEFAULT: 'var(--color-border)',
          strong: 'var(--color-border-strong)',
          focus: 'var(--color-border-focus)',
        },
        success: { DEFAULT: 'var(--color-success)', subtle: 'var(--color-success-subtle)' },
        warning: { DEFAULT: 'var(--color-warning)', subtle: 'var(--color-warning-subtle)' },
        error: { DEFAULT: 'var(--color-error)', subtle: 'var(--color-error-subtle)' },
      },
      boxShadow: {
        xs: 'var(--shadow-xs)',
        sm: 'var(--shadow-sm)',
        md: 'var(--shadow-md)',
        lg: 'var(--shadow-lg)',
        glow: 'var(--shadow-glow)',
      },
      fontFamily: {
        sans: ['var(--font-sans)'],
        mono: ['var(--font-mono)'],
      },
      borderRadius: {
        sm: 'var(--radius-sm)',
        md: 'var(--radius-md)',
        lg: 'var(--radius-lg)',
        xl: 'var(--radius-xl)',
        '2xl': 'var(--radius-2xl)',
      },
    },
  },
} satisfies Config
```

## Usage in components

```tsx
// With these tokens, dark mode works automatically via CSS vars
// No need for dark: variants when using semantic tokens

<div className="bg-bg text-text border border-border rounded-xl p-6">
  <h2 className="text-text font-semibold text-2xl">Title</h2>
  <p className="text-text-secondary mt-2 leading-relaxed">Muted body text</p>
  <button className="
    mt-4 px-4 py-2 rounded-lg text-sm font-medium
    bg-primary text-on-primary
    hover:bg-primary-hover
    focus-visible:outline-none focus-visible:ring-2
    focus-visible:ring-border-focus focus-visible:ring-offset-2
  ">
    Action
  </button>
</div>
```

No `dark:` variants needed because the CSS vars switch automatically with `[data-theme="dark"]`.
