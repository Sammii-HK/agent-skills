# GLSL Shaders for Face Effects

Fragment shaders for common AR filter effects. All assume a full-screen quad with the webcam feed as `uVideo` and face landmark data as uniforms.

## Shader boilerplate

```glsl
// Standard vertex shader: same for all effects
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
```

```glsl
// Fragment shader base: extend this
uniform sampler2D uVideo;
uniform vec2 uFaceCenter;
uniform float uFaceRadius;
uniform float uTime;
uniform float uIntensity;  // 0.0-1.0 for global effect strength
varying vec2 vUv;

void main() {
  vec2 uv = vec2(1.0 - vUv.x, vUv.y);  // flip X for mirror effect
  vec4 video = texture2D(uVideo, uv);

  // --- YOUR EFFECT HERE ---

  gl_FragColor = vec4(video.rgb, 1.0);  // passthrough by default
}
```

---

## Blend modes

Essential for compositing effects over video. Implement in GLSL, no CSS blend mode available.

```glsl
// Screen: brightens. Good for glow, sparkle, light leaks
vec3 blendScreen(vec3 base, vec3 blend) {
  return 1.0 - (1.0 - base) * (1.0 - blend);
}

// Multiply: darkens. Good for shadows, bronzer
vec3 blendMultiply(vec3 base, vec3 blend) {
  return base * blend;
}

// Soft Light: subtle colour tint. Good for colour grading, skin tone
vec3 blendSoftLight(vec3 base, vec3 blend) {
  return mix(
    2.0 * base * blend + base * base * (1.0 - 2.0 * blend),
    sqrt(base) * (2.0 * blend - 1.0) + 2.0 * base * (1.0 - blend),
    step(0.5, blend)
  );
}

// Overlay: high contrast colour. Dramatic makeup, bold effects
vec3 blendOverlay(vec3 base, vec3 blend) {
  return mix(
    2.0 * base * blend,
    1.0 - 2.0 * (1.0 - base) * (1.0 - blend),
    step(0.5, base)
  );
}

// Usage: apply with alpha
vec3 applyBlend(vec3 video, vec3 colour, float alpha, int mode) {
  vec3 blended;
  if (mode == 0) blended = mix(video, colour, alpha);        // Normal
  if (mode == 1) blended = blendSoftLight(video, colour);    // Soft Light
  if (mode == 2) blended = blendScreen(video, colour);       // Screen
  if (mode == 3) blended = blendMultiply(video, colour);     // Multiply
  return mix(video, blended, alpha);
}
```

---

## Skin smoothing (bilateral-inspired)

Smooths skin texture while preserving edges (eyes, lips, hair boundary). The "beauty filter" base.

```glsl
uniform sampler2D uVideo;
uniform vec2 uResolution;  // canvas width/height in pixels
uniform float uSmoothStrength;  // 0.0-1.0
uniform vec2 uFaceCenter;
uniform float uFaceRadius;

vec3 bilateralSmooth(sampler2D tex, vec2 uv, vec2 resolution, float sigma) {
  vec3 centre = texture2D(tex, uv).rgb;
  vec3 sum = vec3(0.0);
  float weight = 0.0;
  float sigmaSpace = sigma;
  float sigmaColour = 0.1;

  for (int x = -3; x <= 3; x++) {
    for (int y = -3; y <= 3; y++) {
      vec2 offset = vec2(float(x), float(y)) / resolution;
      vec3 sample = texture2D(tex, uv + offset).rgb;
      float spatialW = exp(-(float(x*x + y*y)) / (2.0 * sigmaSpace * sigmaSpace));
      float colourW  = exp(-dot(sample - centre, sample - centre) / (2.0 * sigmaColour * sigmaColour));
      float w = spatialW * colourW;
      sum += sample * w;
      weight += w;
    }
  }
  return sum / weight;
}

void main() {
  vec2 uv = vec2(1.0 - vUv.x, vUv.y);
  vec4 video = texture2D(uVideo, uv);

  // Only smooth the face area
  float faceMask = smoothstep(uFaceRadius, uFaceRadius * 0.5, distance(vUv, uFaceCenter));

  vec3 smoothed = bilateralSmooth(uVideo, uv, uResolution, 2.0);
  vec3 result = mix(video.rgb, smoothed, faceMask * uSmoothStrength);

  gl_FragColor = vec4(result, 1.0);
}
```

---

## Glowing aura

Soft coloured glow around the face. Pulsing animation.

```glsl
uniform vec2 uFaceCenter;
uniform float uFaceRadius;
uniform float uTime;
uniform vec3 uGlowColour;   // e.g. vec3(0.5, 0.3, 1.0) for violet

void main() {
  vec2 uv = vec2(1.0 - vUv.x, vUv.y);
  vec4 video = texture2D(uVideo, uv);

  float dist = distance(vUv, uFaceCenter);

  // Aura ring: peaks at face radius, falls off inward and outward
  float ringInner = uFaceRadius * 0.85;
  float ringOuter = uFaceRadius * 1.3;
  float ring = smoothstep(ringInner, uFaceRadius, dist) *
               (1.0 - smoothstep(uFaceRadius, ringOuter, dist));

  // Animate
  float pulse = sin(uTime * 1.5) * 0.3 + 0.7;
  float shimmer = sin(uTime * 8.0 + dist * 20.0) * 0.15 + 0.85;

  vec3 aura = uGlowColour * ring * pulse * shimmer * 0.6;
  vec3 result = blendScreen(video.rgb, aura);

  gl_FragColor = vec4(result, 1.0);
}
```

---

## Colour grade (LUT-style)

Shift hue, saturation, and brightness on the face area. Good for dramatic looks.

```glsl
// Simple hue rotation in GLSL
vec3 hueShift(vec3 colour, float angle) {
  const vec3 k = vec3(0.57735);
  float c = cos(angle);
  float s = sin(angle);
  return colour * c + cross(k, colour) * s + k * dot(k, colour) * (1.0 - c);
}

// Saturation boost
vec3 saturate(vec3 colour, float amount) {
  float lum = dot(colour, vec3(0.2126, 0.7152, 0.0722));
  return mix(vec3(lum), colour, amount);
}

void main() {
  vec2 uv = vec2(1.0 - vUv.x, vUv.y);
  vec4 video = texture2D(uVideo, uv);

  float faceMask = smoothstep(uFaceRadius, uFaceRadius * 0.6, distance(vUv, uFaceCenter));

  vec3 graded = video.rgb;
  graded = hueShift(graded, 0.3);        // slight hue rotation
  graded = saturate(graded, 1.4);        // boost saturation 40%
  graded *= vec3(1.05, 0.95, 1.1);       // colour tint (slightly cooler/more violet)

  vec3 result = mix(video.rgb, graded, faceMask * uIntensity);
  gl_FragColor = vec4(result, 1.0);
}
```

---

## Sparkle / glitter

Random twinkling sparkles on the face. Use UV noise for positioning.

```glsl
// Pseudo-random: deterministic per UV coordinate
float random(vec2 st) {
  return fract(sin(dot(st, vec2(12.9898, 78.233))) * 43758.5453);
}

void main() {
  vec2 uv = vec2(1.0 - vUv.x, vUv.y);
  vec4 video = texture2D(uVideo, uv);

  float faceMask = smoothstep(uFaceRadius, uFaceRadius * 0.5, distance(vUv, uFaceCenter));

  // Grid of sparkle candidates
  vec2 gridUv = vUv * 30.0;  // 30×30 grid
  vec2 cell = floor(gridUv);
  vec2 cellUv = fract(gridUv);

  float sparkle = 0.0;
  for (int x = -1; x <= 1; x++) {
    for (int y = -1; y <= 1; y++) {
      vec2 neighbour = cell + vec2(float(x), float(y));
      float seed = random(neighbour);
      float timeOffset = random(neighbour + 17.0) * 6.28;
      float twinkle = sin(uTime * 3.0 + timeOffset) * 0.5 + 0.5;
      twinkle = pow(twinkle, 8.0);  // sharp pulse

      vec2 sparkPos = vec2(random(neighbour + 3.0), random(neighbour + 7.0));
      float d = distance(cellUv - vec2(float(x), float(y)), sparkPos);
      sparkle += twinkle * smoothstep(0.05, 0.0, d) * step(0.7, seed);
    }
  }

  vec3 sparkleColour = mix(vec3(1.0, 0.9, 0.7), vec3(0.7, 0.8, 1.0), random(vUv));
  vec3 result = video.rgb + sparkleColour * sparkle * faceMask * uIntensity;

  gl_FragColor = vec4(result, 1.0);
}
```

---

## Performance tips

- Bilateral smooth is the most expensive shader, limit kernel size to 3×3 or 5×5 for 60fps
- Reduce canvas resolution for shader-heavy filters: `renderer.setPixelRatio(0.75)`
- Use `mediump` precision in fragment shaders where possible (mobile GPU speedup)
- Avoid branching in hot loops: use `mix()` and `step()` instead of `if/else`
- Pre-compute static lookup tables as textures rather than per-pixel maths
