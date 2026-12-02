# Typography Reference

## Type scale

Use a consistent scale. Two good options:

### Minor Third scale (1.2 ratio): tight, compact UIs
```
12px → 14.4px → 17.28px → 20.74px → 24.88px → 29.86px → 35.83px
```

### Major Third scale (1.25 ratio): standard, recommended
```
12px → 15px → 18.75px → 23.44px → 29.3px → 36.6px → 45.75px
```

### Perfect Fourth scale (1.333 ratio): expressive, editorial
```
12px → 16px → 21.33px → 28.43px → 37.9px → 50.52px
```

### CSS custom properties for a 1.25 scale

```css
:root {
  --font-size-xs:   0.75rem;   /* 12px */
  --font-size-sm:   0.875rem;  /* 14px */
  --font-size-base: 1rem;      /* 16px, body default */
  --font-size-lg:   1.125rem;  /* 18px */
  --font-size-xl:   1.25rem;   /* 20px */
  --font-size-2xl:  1.5rem;    /* 24px */
  --font-size-3xl:  1.875rem;  /* 30px */
  --font-size-4xl:  2.25rem;   /* 36px */
  --font-size-5xl:  3rem;      /* 48px */
}
```

## Line height rules

| Use | Line height |
|-----|------------|
| Body text (16-18px) | 1.5-1.7 |
| Large headings (32px+) | 1.1-1.2 |
| Medium headings (20-28px) | 1.2-1.3 |
| Small labels / captions | 1.3-1.4 |
| Single-line UI (buttons, badges) | 1 or explicit height |

Never set `line-height: 1` on multi-line text. Never set `line-height: 2` on anything.

## Font weight

- 400 (regular): body text
- 500 (medium): labels, sub-headings, slightly emphasised body
- 600 (semibold): headings, strong emphasis, button labels
- 700 (bold): page titles, big numbers, heavy emphasis

Avoid 300 (light) for body text, fails WCAG at small sizes on most screens.

## Readable line length

Optimal: 60-75 characters per line for body text.

```css
.prose {
  max-width: 65ch;
}
```

Too wide (> 90ch) is tiring to read. Too narrow (< 45ch) causes too many line breaks.

## Font stack recommendations

### Sans-serif system stack (no web font needed)
```css
font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
```

### Monospace (code)
```css
font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, 'Courier New', monospace;
```

### Google Fonts: reliable choices
- **Inter**: neutral, excellent at all sizes, great for UI
- **Geist** (Vercel): clean, modern, free
- **Outfit**: friendly, rounded, good for consumer apps
- **DM Sans**: slightly geometric, approachable
- **Cal Sans**: display only (headings), distinctive

## Common typography mistakes

1. **Too many font sizes**: if you have 12+ different sizes, you have no scale
2. **Line height 1 on body text**: cramped, hard to read, WCAG issue on some criteria
3. **All caps on long strings**: fine for 2-4 word labels, terrible for sentences
4. **Letter-spacing on body text**: only apply `letter-spacing` to headings or all-caps labels
5. **Font size under 14px for body text**: technically passes WCAG at 12px if contrast is high, but fails legibility in practice
6. **No fallback fonts**: if your web font fails to load, the fallback should be visually close

## Tailwind typography scale alignment

Tailwind's default scale maps well to the tokens above:

| Tailwind class | Size |
|---------------|------|
| text-xs | 12px |
| text-sm | 14px |
| text-base | 16px |
| text-lg | 18px |
| text-xl | 20px |
| text-2xl | 24px |
| text-3xl | 30px |
| text-4xl | 36px |
| text-5xl | 48px |

If using Tailwind, avoid arbitrary sizes like `text-[13px]` or `text-[17px]`, they break the scale.
