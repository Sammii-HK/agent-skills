# One Euro Filter

The One Euro Filter is the industry standard for smoothing real-time tracking data. Without it, MediaPipe landmarks jitter even when the face is perfectly still. With it, the filter looks professional.

## How it works

Two competing problems:
- **Low-speed movement**: landmarks jitter slightly even when the face is still → need heavy smoothing
- **High-speed movement**: face moves fast → need to respond quickly, not lag behind

The One Euro Filter solves both by adjusting the smoothing cutoff frequency based on movement speed. Slow = more smoothing. Fast = less smoothing.

## TypeScript implementation

```ts
// one-euro-filter.ts

export class OneEuroFilter {
  private xPrev = 0
  private dxPrev = 0
  private tPrev = -1

  constructor(
    private minCutoff = 1.5,  // lower = smoother at rest, but more lag. Start here.
    private beta = 0.1,        // higher = faster response to quick movement
    private dCutoff = 1.0,
  ) {}

  filter(x: number, t: number): number {
    if (this.tPrev < 0) {
      this.tPrev = t
      this.xPrev = x
      return x
    }

    const dt = Math.max(t - this.tPrev, 1e-6)
    const dx = (x - this.xPrev) / dt
    const dxHat = this.lowpass(dx, this.alphaFromCutoff(this.dCutoff, dt), this.dxPrev)
    this.dxPrev = dxHat

    const cutoff = this.minCutoff + this.beta * Math.abs(dxHat)
    const filtered = this.lowpass(x, this.alphaFromCutoff(cutoff, dt), this.xPrev)

    this.xPrev = filtered
    this.tPrev = t
    return filtered
  }

  reset() {
    this.tPrev = -1
    this.xPrev = 0
    this.dxPrev = 0
  }

  private lowpass(x: number, alpha: number, prev: number): number {
    return alpha * x + (1 - alpha) * prev
  }

  private alphaFromCutoff(cutoff: number, dt: number): number {
    const r = 2 * Math.PI * cutoff * dt
    return r / (r + 1)
  }
}
```

## Apply to all 478 landmarks

Create one filter per coordinate per landmark. This is the standard setup:

```ts
// Create filter bank once: outside the render loop
const filters = Array.from({ length: 478 }, () => ({
  x: new OneEuroFilter(1.5, 0.1),
  y: new OneEuroFilter(1.5, 0.1),
  // z is unreliable in MediaPipe JS, don't bother filtering it
}))

// Apply in render loop
function smoothLandmarks(
  raw: Array<{ x: number; y: number; z: number }>,
  t: number  // seconds, not milliseconds, e.g. performance.now() / 1000
) {
  return raw.map((lm, i) => ({
    x: filters[i].x.filter(lm.x, t),
    y: filters[i].y.filter(lm.y, t),
    z: lm.z,
  }))
}

// In your render loop:
const result = faceLandmarker.detectForVideo(video, performance.now())
const raw = result.faceLandmarks[0] ?? []
const smoothed = smoothLandmarks(raw, performance.now() / 1000)
```

## Tuning parameters

| Parameter | Effect | Start value |
|-----------|--------|-------------|
| `minCutoff` | Lower = smoother at rest, more lag | `1.5` |
| `beta` | Higher = faster response to fast movement | `0.1` |

**Tuning process:**
1. Start with `minCutoff: 1.5, beta: 0.1`
2. If landmarks still jitter at rest → increase `minCutoff` (try 2.0, 2.5)
3. If landmarks lag behind fast head movement → increase `beta` (try 0.2, 0.5)
4. These two settings trade off against each other, find your balance

**Typical working values:**

| Use case | minCutoff | beta |
|----------|-----------|------|
| Face makeup (must stay fixed) | 2.0 | 0.05 |
| Accessories (glasses, hat) | 1.5 | 0.1 |
| Artistic effects (more fluid OK) | 1.0 | 0.2 |
| High-speed games/reactions | 0.8 | 0.5 |

## Reset on face loss

When the face disappears and reappears, reset all filters to avoid a snap from stale values:

```ts
let faceVisible = false

function render() {
  const result = faceLandmarker.detectForVideo(video, performance.now())
  const landmarks = result.faceLandmarks[0]

  if (!landmarks) {
    if (faceVisible) {
      filters.forEach(f => { f.x.reset(); f.y.reset() })
      faceVisible = false
    }
    return
  }

  faceVisible = true
  const smoothed = smoothLandmarks(landmarks, performance.now() / 1000)
  updateFilter(smoothed)
}
```

## Why not just use a simple moving average?

A moving average applies the same smoothing regardless of speed. It reduces jitter but also makes the filter lag behind fast movement by exactly the window size. The One Euro Filter adapts, near zero when still (maximum smoothing), near 1 when moving fast (minimum smoothing). This is why it's the standard in tracking applications.
