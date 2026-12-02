---
name: ar-filter
description: >
  Build professional-quality AR face filters for the web using Three.js and MediaPipe
  Face Landmarker. Covers face mesh texturing, 3D overlays, full-screen post-processing
  shaders, temporal smoothing with One Euro Filter (the thing that makes filters look
  professional vs amateur), UV texture painting workflow, blend modes, and bilateral
  skin smoothing. Based on real production AR filter development.
  Triggers on: "ar filter", "face filter", "mediapipe", "three.js face", "face tracking",
  "face mesh", "webcam filter", "ar effect", "/ar-filter", "face landmarker", or any
  request to build a web-based AR face effect.
user_invocable: true
metadata:
  tags: ar, three.js, mediapipe, webgl, face-tracking, shaders, canvas, creative-coding
---

# AR Filter

Build professional AR face filters for the web. Three.js + MediaPipe Face Landmarker.

The difference between amateur and professional AR filters is almost entirely **temporal smoothing** and **texture painting**, not the shader complexity.

See references:
- `references/setup.md`: MediaPipe + Three.js project setup
- `references/one-euro-filter.md`: landmark smoothing implementation
- `references/rendering-approaches.md`: mesh mode vs AR mode vs 3D overlay
- `references/shaders.md`: GLSL fragment shaders for face effects

---

## Triggers

- "ar filter" / "face filter" / "face tracking"
- "mediapipe" / "face mesh" / "webcam filter"
- "/ar-filter"

---

## The three rendering approaches

Choose based on the effect you want:

| Approach | Best for | Complexity |
|----------|----------|------------|
| **Face mesh texturing** | Makeup, face paint, masks, tattoos | Medium |
| **3D overlay** | Glasses, hats, accessories | High (Z-depth issues on web) |
| **Full-screen shader** | Artistic effects, skin smoothing, glow, glitch | Medium, most powerful |

Most professional filters combine all three.

---

## Step 1: Project setup

```bash
npm install @mediapipe/tasks-vision three
npm install -D @types/three vite
```

```ts
// index.ts: minimal working face tracking setup
import { FaceLandmarker, FilesetResolver } from "@mediapipe/tasks-vision"
import * as THREE from "three"

// ─── MediaPipe setup ────────────────────────────────────────────────────────
const vision = await FilesetResolver.forVisionTasks(
  "https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@latest/wasm"
)

const faceLandmarker = await FaceLandmarker.createFromOptions(vision, {
  baseOptions: {
    modelAssetPath: "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task",
    delegate: "GPU",
  },
  runningMode: "VIDEO",
  numFaces: 1,
  outputFaceBlendshapes: true,          // expressions (smile, blink, etc.)
  outputFacialTransformationMatrixes: true,  // head pose
})

// ─── Video stream ────────────────────────────────────────────────────────────
const video = document.createElement("video")
video.autoplay = true
video.playsInline = true

const stream = await navigator.mediaDevices.getUserMedia({
  video: { facingMode: "user", width: 1280, height: 720 }
})
video.srcObject = stream
await new Promise(r => (video.onloadedmetadata = r))
video.play()

// ─── Three.js scene ──────────────────────────────────────────────────────────
const canvas = document.getElementById("canvas") as HTMLCanvasElement
const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true })
renderer.setSize(video.videoWidth, video.videoHeight)
renderer.setPixelRatio(devicePixelRatio)

const scene = new THREE.Scene()
const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 100)
camera.position.z = 1

// ─── Render loop ─────────────────────────────────────────────────────────────
function render() {
  requestAnimationFrame(render)

  const result = faceLandmarker.detectForVideo(video, performance.now())
  const landmarks = result.faceLandmarks[0] ?? []

  // Use landmarks here
  updateMesh(landmarks)

  renderer.render(scene, camera)
}
render()
```

---

## Step 2: One Euro Filter (non-negotiable)

Without temporal smoothing, landmarks jitter even when the face is still. The One Euro Filter eliminates jitter while keeping up with fast movement.

```ts
// one-euro-filter.ts
export class OneEuroFilter {
  private alpha = 1
  private xPrev = 0
  private dxPrev = 0
  private tPrev = -1

  constructor(
    private minCutoff = 1.0,    // lower = less jitter, more lag
    private beta = 0.0,          // higher = faster response to quick movement
    private dCutoff = 1.0,
  ) {}

  filter(x: number, t: number): number {
    if (this.tPrev < 0) { this.tPrev = t; this.xPrev = x; return x }
    const dt = t - this.tPrev
    const dx = (x - this.xPrev) / dt
    const dxHat = this.filterDerivative(dx, t)
    const cutoff = this.minCutoff + this.beta * Math.abs(dxHat)
    const filtered = this.lowpass(x, cutoff, dt)
    this.xPrev = filtered
    this.tPrev = t
    return filtered
  }

  private filterDerivative(dx: number, t: number) {
    const dt = t - this.tPrev
    const alpha = this.alphaFromCutoff(this.dCutoff, dt)
    this.dxPrev = alpha * dx + (1 - alpha) * this.dxPrev
    return this.dxPrev
  }

  private lowpass(x: number, cutoff: number, dt: number) {
    const alpha = this.alphaFromCutoff(cutoff, dt)
    return alpha * x + (1 - alpha) * this.xPrev
  }

  private alphaFromCutoff(cutoff: number, dt: number) {
    const r = 2 * Math.PI * cutoff * dt
    return r / (r + 1)
  }
}

// Create one filter per coordinate per landmark
const filters = Array.from({ length: 478 }, () => ({
  x: new OneEuroFilter(1.5, 0.1),  // minCutoff 1.5 = good balance
  y: new OneEuroFilter(1.5, 0.1),
}))

// Apply in your render loop
const smoothed = landmarks.map((lm, i) => ({
  x: filters[i].x.filter(lm.x, performance.now() / 1000),
  y: filters[i].y.filter(lm.y, performance.now() / 1000),
  z: lm.z,
}))
```

**Tuning:**
- `minCutoff 1.0-2.0`: higher = less jitter but more lag
- `beta 0.0-0.5`: higher = snappier response to fast movement
- Start with `minCutoff: 1.5, beta: 0.1` and adjust

---

## Step 3: Face mesh texturing (makeup, masks, face paint)

Map a painted texture onto the 478-point face mesh. The texture is painted in Procreate or Photoshop onto the canonical face UV template.

```ts
import { FaceMesh } from "./face-mesh-geometry"  // builds THREE geometry from landmarks

// Load your painted texture
const texture = new THREE.TextureLoader().load("/filters/makeup.png")
const material = new THREE.MeshBasicMaterial({
  map: texture,
  transparent: true,
  blending: THREE.NormalBlending,  // or SoftLight via custom shader
  depthWrite: false,
  side: THREE.DoubleSide,
})

const mesh = new THREE.Mesh(new THREE.BufferGeometry(), material)
scene.add(mesh)

function updateMesh(landmarks: NormalizedLandmark[]) {
  // Update vertex positions from smoothed landmarks
  const positions = mesh.geometry.attributes.position
  smoothed.forEach((lm, i) => {
    // Convert normalised 0-1 coords to -1→1 NDC space
    positions.setXY(i, lm.x * 2 - 1, -(lm.y * 2 - 1))
  })
  positions.needsUpdate = true
}
```

**UV painting workflow:**
1. Download canonical face mesh OBJ: `mediapipe/modules/face_geometry/data/canonical_face_model.obj`
2. Import into Blender → export UV template as PNG
3. Paint in Procreate on the UV template, what you paint exactly maps to the face
4. Export as PNG with transparency
5. Use as texture on the Three.js face mesh

---

## Step 4: Full-screen shader (AR mode, most powerful)

Rather than meshing the face, pass landmark data as uniforms to a fragment shader that processes the whole video frame. No edge artefacts, full-screen creative control.

```ts
const shaderMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uTexture: { value: videoTexture },         // live webcam feed
    uFaceCenter: { value: new THREE.Vector2(0.5, 0.5) },
    uFaceScale: { value: 0.3 },
    uTime: { value: 0 },
    uEnabled: { value: 1.0 },
  },
  vertexShader: `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform sampler2D uTexture;
    uniform vec2 uFaceCenter;
    uniform float uFaceScale;
    uniform float uTime;
    varying vec2 vUv;

    void main() {
      vec4 video = texture2D(uTexture, vUv);

      // Distance from face centre: used to apply effect only to face
      float dist = distance(vUv, uFaceCenter);
      float faceArea = smoothstep(uFaceScale, uFaceScale * 0.5, dist);

      // Example: ethereal glow on face area
      vec3 glow = vec3(0.8, 0.5, 1.0) * faceArea * 0.3 * (sin(uTime * 2.0) * 0.5 + 0.5);

      gl_FragColor = vec4(video.rgb + glow, 1.0);
    }
  `,
})

// Full-screen plane
const plane = new THREE.Mesh(
  new THREE.PlaneGeometry(2, 2),
  shaderMaterial
)
scene.add(plane)

// Update uniforms in render loop
shaderMaterial.uniforms.uTime.value = performance.now() / 1000
shaderMaterial.uniforms.uFaceCenter.value.set(
  smoothed[0]?.x ?? 0.5,
  1 - (smoothed[0]?.y ?? 0.5)
)
```

---

## Step 5: Blend modes for face textures

CSS blend modes aren't available in WebGL, implement them in GLSL:

```glsl
// Fragment shader blend mode functions

vec3 blendScreen(vec3 base, vec3 blend) {
  return 1.0 - (1.0 - base) * (1.0 - blend);
}

vec3 blendMultiply(vec3 base, vec3 blend) {
  return base * blend;
}

vec3 blendSoftLight(vec3 base, vec3 blend) {
  return mix(
    2.0 * base * blend + base * base * (1.0 - 2.0 * blend),
    sqrt(base) * (2.0 * blend - 1.0) + 2.0 * base * (1.0 - blend),
    step(0.5, blend)
  );
}

vec3 blendOverlay(vec3 base, vec3 blend) {
  return mix(
    2.0 * base * blend,
    1.0 - 2.0 * (1.0 - base) * (1.0 - blend),
    step(0.5, base)
  );
}

// Usage: apply makeup texture over video with Soft Light
vec4 video = texture2D(uVideoTexture, vUv);
vec4 makeup = texture2D(uMakeupTexture, vFaceUv);
vec3 blended = blendSoftLight(video.rgb, makeup.rgb);
vec3 result = mix(video.rgb, blended, makeup.a);  // respect texture alpha
```

| Blend mode | Use for |
|------------|---------|
| `Normal` | Opaque face paint, masks |
| `Soft Light` | Skin tone corrections, highlights, subtle colour |
| `Screen` | Glow, sparkle, light effects |
| `Multiply` | Shadows, depth, bronzer |
| `Overlay` | Contrast-boosting, dramatic colour |

---

## Common issues

| Problem | Cause | Fix |
|---------|-------|-----|
| Landmarks jitter | No smoothing | Add One Euro Filter |
| Texture not aligned | Wrong coordinate system | Flip Y: `1.0 - landmark.y` |
| Hard edges at face boundary | No feathering | Add distance-based alpha fade |
| 3D overlay looks flat | Z-depth unreliable in MediaPipe JS | Use AR mode (2D) instead |
| Low FPS | Heavy shader, high res | Downscale canvas × 0.5, optimise uniforms |
| Filter lags behind fast movement | minCutoff too low | Increase beta on One Euro Filter |
| Mesh detaches from face | Coordinate normalisation bug | Check NDC conversion: `x * 2 - 1, -(y * 2 - 1)` |
