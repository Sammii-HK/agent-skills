# Contrast Reference: Light and Dark Mode

## WCAG 2.1 AA thresholds

| Text type | Minimum ratio |
|-----------|--------------|
| Normal text (< 18pt / 24px regular) | **4.5:1** |
| Large text (≥ 18pt regular, ≥ 14pt bold) | **3:1** |
| UI components (icons, borders, focus rings) | **3:1** |
| AAA normal text | 7:1 |

---

## Tailwind: grey on white (light mode)

| Text class | On #ffffff | Pass AA? |
|-----------|-----------|----------|
| text-gray-300 | 1.9:1 | ✗ |
| text-gray-400 | 2.9:1 | ✗ |
| text-gray-500 | 4.6:1 | ✅ (barely) |
| text-gray-600 | 7.2:1 | ✅✅ |
| text-gray-700 | 10.4:1 | ✅✅ |
| text-gray-800 | 14.7:1 | ✅✅ |
| text-gray-900 | 21:1 | ✅✅ |

---

## Tailwind: grey on dark backgrounds (dark mode)

| Text class | On gray-900 (#111827) | On gray-950 (#030712) | Pass AA? |
|-----------|----------------------|----------------------|----------|
| text-gray-700 | 1.8:1 | 1.3:1 | ✗ |
| text-gray-600 | 2.2:1 | 1.6:1 | ✗ |
| text-gray-500 | 3.8:1 | 2.7:1 | ✗ |
| text-gray-400 | 6.1:1 | 4.6:1 | ✅ |
| text-gray-300 | 10.1:1 | 7.6:1 | ✅✅ |
| text-gray-200 | 14.1:1 | 10.6:1 | ✅✅ |
| text-gray-100 | 18.4:1 | 13.9:1 | ✅✅ |
| text-white | 21:1 | 21:1 | ✅✅ |

**Key insight:** `text-gray-500` is borderline in light mode (4.6:1) but **fails** in dark mode on gray-900 (3.8:1). You cannot use the same muted grey in both modes.

---

## White text on brand colour buttons

| Background | White text ratio | Pass AA (normal)? | Pass AA (large)? |
|-----------|-----------------|-------------------|-----------------|
| violet-400 (#a78bfa) | 2.6:1 | ✗ | ✓ |
| violet-500 (#8b5cf6) | 3.7:1 | ✗ | ✓ |
| violet-600 (#7c3aed) | 4.9:1 | ✅ | ✅ |
| violet-700 (#6d28d9) | 6.5:1 | ✅✅ | ✅✅ |
| blue-400 (#60a5fa) | 2.7:1 | ✗ | ✓ |
| blue-500 (#3b82f6) | 3.0:1 | ✗ | ✓ |
| blue-600 (#2563eb) | 4.5:1 | ✅ | ✅ |
| blue-700 (#1d4ed8) | 6.1:1 | ✅✅ | ✅✅ |
| pink-400 (#f472b6) | 2.5:1 | ✗ | ✓ |
| pink-500 (#ec4899) | 3.1:1 | ✗ | ✓ |
| pink-600 (#db2777) | 4.6:1 | ✅ | ✅ |
| green-600 (#16a34a) | 4.5:1 | ✅ | ✅ |
| red-600 (#dc2626) | 4.5:1 | ✅ | ✅ |
| amber-500 (#f59e0b) | 1.9:1 | ✗ | ✗ |

**Rule:** Never use `-500` or lighter Tailwind colours for white text buttons. Always go `-600` or darker.

---

## Dark text on brand colour buttons

| Background | Black text ratio | Pass AA (normal)? |
|-----------|-----------------|-------------------|
| violet-100 (#ede9fe) | 13.4:1 | ✅✅ |
| violet-200 (#ddd6fe) | 10.2:1 | ✅✅ |
| violet-300 (#c4b5fd) | 7.1:1 | ✅✅ |
| violet-400 (#a78bfa) | 4.9:1 | ✅ |
| violet-500 (#8b5cf6) | 3.4:1 | ✗ (for normal text) |
| blue-200 (#bfdbfe) | 11.2:1 | ✅✅ |
| blue-300 (#93c5fd) | 7.5:1 | ✅✅ |

---

## Dark mode: light brand colours on dark surfaces

| Text class | On bg #0a0a14 | On bg #1a1a2e | Pass AA? |
|-----------|--------------|--------------|----------|
| violet-300 (#c4b5fd) | 10.8:1 | 9.4:1 | ✅✅ |
| violet-400 (#a78bfa) | 7.5:1 | 6.6:1 | ✅✅ |
| violet-500 (#8b5cf6) | 5.2:1 | 4.6:1 | ✅ |
| violet-600 (#7c3aed) | 3.7:1 | 3.3:1 | ✗ |
| blue-300 (#93c5fd) | 9.6:1 | 8.4:1 | ✅✅ |
| blue-400 (#60a5fa) | 6.4:1 | 5.6:1 | ✅✅ |
| blue-500 (#3b82f6) | 4.4:1 | 3.9:1 | ✗ |

**Key insight:** In dark mode, use `violet-400` or lighter for primary text/links. The `-600` that works in light mode will fail in dark mode.

---

## Recommended semantic token pairings (both modes pass WCAG AA)

| Token | Light mode | Ratio on bg | Dark mode | Ratio on dark bg |
|-------|-----------|------------|-----------|-----------------|
| text | #1a1a2e (gray-900) | 18:1 | #f0eeff (gray-100) | 19:1 |
| text-secondary | #5a5a7a (gray-600) | 7:1 | #a89fc0 (gray-400) | 6.4:1 |
| primary (text) | #6b3fc0 (violet-700) | 6.5:1 | #a78bfa (violet-400) | 6.6:1 |
| primary (button bg) | #7c3aed (violet-600) + white text | 4.9:1 | #7c3aed + white text | 4.9:1 |
| muted | #737373 (gray-500-ish) | 4.6:1 | #9ca3af (gray-400) | 4.6:1 |

---

## Checking contrast in browser DevTools

1. Open DevTools > Elements
2. Select any text element
3. Accessibility tab → Contrast section shows live ratio
4. Click the ratio to open the colour picker with AA/AAA thresholds marked

## Checking programmatically

```bash
# Using the contrast npm package
npx contrast-ratio "#5a5a7a" "#ffffff"
npx contrast-ratio "#a89fc0" "#0a0a14"
```

```ts
// In code: calculate relative luminance
function getLuminance(hex: string): number {
  const rgb = parseInt(hex.slice(1), 16)
  const channels = [rgb >> 16, (rgb >> 8) & 0xff, rgb & 0xff].map(c => {
    const s = c / 255
    return s <= 0.04045 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4)
  })
  return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]
}

function contrastRatio(hex1: string, hex2: string): number {
  const l1 = getLuminance(hex1)
  const l2 = getLuminance(hex2)
  const lighter = Math.max(l1, l2)
  const darker = Math.min(l1, l2)
  return (lighter + 0.05) / (darker + 0.05)
}
```
