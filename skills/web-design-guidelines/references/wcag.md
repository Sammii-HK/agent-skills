# WCAG 2.1 Contrast Reference

## Thresholds

| Criterion | Applies to | Minimum ratio |
|-----------|-----------|---------------|
| AA: Normal text | Text < 18pt (24px) regular, or < 14pt (18.67px) bold | **4.5:1** |
| AA: Large text | Text ≥ 18pt (24px) regular, or ≥ 14pt (18.67px) bold | **3:1** |
| AA: UI components | Borders, icons, focus rings, input outlines | **3:1** |
| AAA: Normal text | Same as above | **7:1** |
| AAA: Large text | Same as above | **4.5:1** |

## The contrast formula

Contrast ratio = (L1 + 0.05) / (L2 + 0.05)

Where L1 is the lighter colour's relative luminance and L2 is the darker colour's.

**Relative luminance for a colour channel (0-255):**
1. Normalise: sRGB = channel / 255
2. If sRGB ≤ 0.04045: linear = sRGB / 12.92
3. If sRGB > 0.04045: linear = ((sRGB + 0.055) / 1.055) ^ 2.4
4. Luminance L = 0.2126 × R_linear + 0.7152 × G_linear + 0.0722 × B_linear

## Quick lookup: common grey on white

| Grey hex | On white (#fff) | On off-white (#f8fafc) |
|----------|----------------|------------------------|
| #374151 (gray-700) | 10.4:1 ✅✅ | 9.4:1 ✅✅ |
| #4b5563 (gray-600) | 7.2:1 ✅✅ | 6.5:1 ✅✅ |
| #6b7280 (gray-500) | 4.6:1 ✅ | 4.2:1 ❌ |
| #9ca3af (gray-400) | 2.9:1 ❌ | 2.6:1 ❌ |
| #d1d5db (gray-300) | 1.6:1 ❌ | 1.4:1 ❌ |

## Quick lookup: white text on brand colours

| Background | White text ratio | Status |
|------------|-----------------|--------|
| #2563eb (blue-600) | 4.5:1 | ✅ AA pass |
| #3b82f6 (blue-500) | 3.0:1 | ❌ normal text fail |
| #7c3aed (violet-600) | 4.6:1 | ✅ AA pass |
| #8b5cf6 (violet-500) | 3.5:1 | ❌ normal text fail |
| #db2777 (pink-600) | 4.6:1 | ✅ AA pass |
| #ec4899 (pink-500) | 3.1:1 | ❌ normal text fail |
| #059669 (emerald-600) | 4.6:1 | ✅ AA pass |
| #10b981 (emerald-500) | 2.9:1 | ❌ fail |
| #d97706 (amber-600) | 3.1:1 | ❌ fail |
| #dc2626 (red-600) | 4.5:1 | ✅ AA pass |

## Testing tools

- **Browser DevTools**: Inspect > Accessibility tab shows contrast ratio for any element
- **online**: webaim.org/resources/contrastchecker
- **CLI**: `npx contrast-ratio "#8458D8" "#ffffff"`
- **Figma**: Plugins > Contrast (Figma plugin)
- **Automated CI**: `axe-core`, `jest-axe`, `@playwright/test` with accessibility assertions

## Common mistakes

1. **Placeholder text**: `input::placeholder` is styled separately and often fails, must meet 4.5:1 too
2. **Focus rings**: The focus ring itself must have 3:1 contrast against adjacent colours (not just background)
3. **Disabled states**: Excluded from WCAG contrast requirements, but should still be visually distinct
4. **Overlaid text on images**: Use a semi-transparent overlay with sufficient opacity to ensure the text passes regardless of image content
5. **Dark mode forgotten**: Fix contrast in light mode, then forget to check dark mode, very common
6. **Link colour only**: Links differentiated only by colour (no underline) require 3:1 contrast against surrounding text, not just background

## Quick wins

- Replace Tailwind `text-gray-400` (fails) with `text-gray-500` (borderline) or `text-gray-600` (passes)
- Replace white text on any Tailwind `-500` colour with `-600` or `-700`
- Body text: use `text-gray-900` on white (dark-on-light, 21:1), never fails
- Secondary text: `text-gray-600` on white (7.2:1), passes AAA
- Muted text minimum: `text-gray-500` on white (4.6:1), barely passes AA
