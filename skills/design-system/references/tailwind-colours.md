# Tailwind Colour → Hex Reference

## Gray scale

| Class | Hex | Luminance |
|-------|-----|-----------|
| gray-50 | #f9fafb | 0.955 |
| gray-100 | #f3f4f6 | 0.913 |
| gray-200 | #e5e7eb | 0.820 |
| gray-300 | #d1d5db | 0.703 |
| gray-400 | #9ca3af | 0.442 |
| gray-500 | #6b7280 | 0.216 |
| gray-600 | #4b5563 | 0.110 |
| gray-700 | #374151 | 0.059 |
| gray-800 | #1f2937 | 0.027 |
| gray-900 | #111827 | 0.012 |
| gray-950 | #030712 | 0.002 |

## Slate scale

| Class | Hex |
|-------|-----|
| slate-50 | #f8fafc |
| slate-100 | #f1f5f9 |
| slate-200 | #e2e8f0 |
| slate-300 | #cbd5e1 |
| slate-400 | #94a3b8 |
| slate-500 | #64748b |
| slate-600 | #475569 |
| slate-700 | #334155 |
| slate-800 | #1e293b |
| slate-900 | #0f172a |
| slate-950 | #020617 |

## Violet scale (primary for purple-themed apps)

| Class | Hex | White text ratio | Pass AA normal? |
|-------|-----|-----------------|-----------------|
| violet-50 | #f5f3ff | - | - |
| violet-100 | #ede9fe | - | - |
| violet-200 | #ddd6fe | - | - |
| violet-300 | #c4b5fd | 4.9:1 (dark text) | ✅ |
| violet-400 | #a78bfa | 2.6:1 (white) | ✗ |
| violet-500 | #8b5cf6 | 3.7:1 (white) | ✗ |
| violet-600 | #7c3aed | 4.9:1 (white) | ✅ |
| violet-700 | #6d28d9 | 6.5:1 (white) | ✅✅ |
| violet-800 | #5b21b6 | 8.3:1 (white) | ✅✅ |
| violet-900 | #4c1d95 | 10.4:1 (white) | ✅✅ |

## Blue scale

| Class | Hex | White text ratio | Pass AA normal? |
|-------|-----|-----------------|-----------------|
| blue-400 | #60a5fa | 2.7:1 | ✗ |
| blue-500 | #3b82f6 | 3.0:1 | ✗ |
| blue-600 | #2563eb | 4.5:1 | ✅ |
| blue-700 | #1d4ed8 | 6.1:1 | ✅✅ |
| blue-800 | #1e40af | 7.7:1 | ✅✅ |

## Pink / Rose scale

| Class | Hex | White text ratio | Pass AA normal? |
|-------|-----|-----------------|-----------------|
| pink-400 | #f472b6 | 2.5:1 | ✗ |
| pink-500 | #ec4899 | 3.1:1 | ✗ |
| pink-600 | #db2777 | 4.6:1 | ✅ |
| pink-700 | #be185d | 6.2:1 | ✅✅ |
| rose-500 | #f43f5e | 3.5:1 | ✗ |
| rose-600 | #e11d48 | 4.5:1 | ✅ |

## Green / Emerald scale

| Class | Hex | White text ratio | Pass AA normal? |
|-------|-----|-----------------|-----------------|
| green-500 | #22c55e | 2.0:1 | ✗ |
| green-600 | #16a34a | 4.5:1 | ✅ |
| green-700 | #15803d | 6.0:1 | ✅✅ |
| emerald-600 | #059669 | 4.6:1 | ✅ |

## Red scale (errors/destructive)

| Class | Hex | White text ratio | Pass AA normal? |
|-------|-----|-----------------|-----------------|
| red-500 | #ef4444 | 3.1:1 | ✗ |
| red-600 | #dc2626 | 4.5:1 | ✅ |
| red-700 | #b91c1c | 6.1:1 | ✅✅ |

## Amber / Yellow (warnings: almost always need dark text)

| Class | Hex | White text ratio | Dark text ratio |
|-------|-----|-----------------|-----------------|
| amber-400 | #fbbf24 | 1.7:1 ✗ | 8.9:1 ✅✅ |
| amber-500 | #f59e0b | 1.9:1 ✗ | 7.7:1 ✅✅ |
| amber-600 | #d97706 | 2.8:1 ✗ | 5.5:1 ✅ |
| yellow-400 | #facc15 | 1.6:1 ✗ | 9.6:1 ✅✅ |

**Rule:** Never use white text on amber or yellow. Always use dark text.

## Key rule: never use -500 or lighter for white text

Every colour at `-500` or lighter fails WCAG AA for normal white text. Use `-600` minimum for white text on coloured buttons/backgrounds.

## On-dark contrast (Tailwind greys on dark backgrounds)

For dark mode text, these classes work against `bg-gray-900` (#111827):

| Text class | On gray-900 | Pass AA? |
|-----------|-------------|----------|
| text-gray-400 | 6.1:1 | ✅✅ |
| text-gray-300 | 10.1:1 | ✅✅ |
| text-gray-200 | 14.1:1 | ✅✅ |
| text-gray-500 | 3.8:1 | ✗ normal text |
| text-gray-600 | 2.2:1 | ✗ |
