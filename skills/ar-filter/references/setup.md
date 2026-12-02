# MediaPipe + Three.js Project Setup

## Installation

```bash
npm install @mediapipe/tasks-vision three
npm install -D @types/three vite typescript
```

## Project structure

```
my-ar-filter/
  src/
    index.ts          # Main entry: MediaPipe + Three.js setup
    one-euro-filter.ts # Landmark smoothing (copy from references)
    filters/
      glow.ts          # Each filter as a module
      makeup.ts
  public/
    filters/
      makeup.png       # Your painted textures
  index.html
  package.json
  vite.config.ts
```

## index.html

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AR Filter</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { background: #000; overflow: hidden; }
    #app { position: relative; width: 100vw; height: 100vh; display: flex; align-items: center; justify-content: center; }
    #video { position: absolute; opacity: 0; pointer-events: none; }  /* hidden, Three.js renders instead */
    #canvas { max-width: 100%; max-height: 100%; display: block; }
  </style>
</head>
<body>
  <div id="app">
    <video id="video" playsinline autoplay muted></video>
    <canvas id="canvas"></canvas>
  </div>
  <script type="module" src="/src/index.ts"></script>
</body>
</html>
```

## Complete working setup (src/index.ts)

```ts
import { FaceLandmarker, FilesetResolver } from '@mediapipe/tasks-vision'
import * as THREE from 'three'
import { OneEuroFilter } from './one-euro-filter'

// ─── Config ──────────────────────────────────────────────────────────────────
const MODEL_URL = 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task'
const WASM_URL = 'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@latest/wasm'

// ─── MediaPipe ───────────────────────────────────────────────────────────────
async function initMediaPipe() {
  const vision = await FilesetResolver.forVisionTasks(WASM_URL)
  return FaceLandmarker.createFromOptions(vision, {
    baseOptions: { modelAssetPath: MODEL_URL, delegate: 'GPU' },
    runningMode: 'VIDEO',
    numFaces: 1,
    outputFaceBlendshapes: true,
    outputFacialTransformationMatrixes: true,
  })
}

// ─── Camera ──────────────────────────────────────────────────────────────────
async function initCamera(video: HTMLVideoElement) {
  const stream = await navigator.mediaDevices.getUserMedia({
    video: { facingMode: 'user', width: { ideal: 1280 }, height: { ideal: 720 } },
    audio: false,
  })
  video.srcObject = stream
  return new Promise<void>(resolve => {
    video.onloadedmetadata = () => { video.play(); resolve() }
  })
}

// ─── Three.js ────────────────────────────────────────────────────────────────
function initThree(canvas: HTMLCanvasElement, width: number, height: number) {
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true })
  renderer.setSize(width, height)
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))

  // Orthographic camera for full-screen quad rendering
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 100)
  camera.position.z = 1

  const scene = new THREE.Scene()
  return { renderer, scene, camera }
}

// ─── Filters ─────────────────────────────────────────────────────────────────
function createVideoQuad(video: HTMLVideoElement) {
  const texture = new THREE.VideoTexture(video)
  texture.minFilter = THREE.LinearFilter
  texture.magFilter = THREE.LinearFilter

  const material = new THREE.ShaderMaterial({
    uniforms: {
      uVideo: { value: texture },
      uFaceCenter: { value: new THREE.Vector2(0.5, 0.5) },
      uFaceRadius: { value: 0.25 },
      uTime: { value: 0 },
      uIntensity: { value: 1.0 },
    },
    vertexShader: `
      varying vec2 vUv;
      void main() {
        vUv = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform sampler2D uVideo;
      uniform vec2 uFaceCenter;
      uniform float uFaceRadius;
      uniform float uTime;
      uniform float uIntensity;
      varying vec2 vUv;

      void main() {
        // Mirror: flip X for selfie mode
        vec2 uv = vec2(1.0 - vUv.x, vUv.y);
        vec4 video = texture2D(uVideo, uv);

        // Distance from face centre
        float dist = distance(vUv, uFaceCenter);
        float faceMask = smoothstep(uFaceRadius, uFaceRadius * 0.5, dist);

        // Violet glow effect
        float pulse = sin(uTime * 2.0) * 0.5 + 0.5;
        vec3 glow = vec3(0.5, 0.3, 1.0) * faceMask * 0.3 * pulse;

        // Screen blend
        vec3 result = 1.0 - (1.0 - video.rgb) * (1.0 - glow);
        result = mix(video.rgb, result, uIntensity);

        gl_FragColor = vec4(result, 1.0);
      }
    `,
  })

  return new THREE.Mesh(new THREE.PlaneGeometry(2, 2), material)
}

// ─── Landmark smoothing ───────────────────────────────────────────────────────
const filters = Array.from({ length: 478 }, () => ({
  x: new OneEuroFilter(1.5, 0.1),
  y: new OneEuroFilter(1.5, 0.1),
}))

function smoothLandmarks(raw: Array<{ x: number; y: number; z: number }>, t: number) {
  return raw.map((lm, i) => ({
    x: filters[i].x.filter(lm.x, t),
    y: filters[i].y.filter(lm.y, t),
    z: lm.z,
  }))
}

// ─── Main ─────────────────────────────────────────────────────────────────────
async function main() {
  const video = document.getElementById('video') as HTMLVideoElement
  const canvas = document.getElementById('canvas') as HTMLCanvasElement

  await initCamera(video)

  const { width, height } = { width: video.videoWidth, height: video.videoHeight }
  canvas.width = width
  canvas.height = height

  const faceLandmarker = await initMediaPipe()
  const { renderer, scene, camera } = initThree(canvas, width, height)

  const videoQuad = createVideoQuad(video)
  scene.add(videoQuad)
  const mat = videoQuad.material as THREE.ShaderMaterial

  let faceVisible = false

  function render() {
    requestAnimationFrame(render)

    const result = faceLandmarker.detectForVideo(video, performance.now())
    const rawLandmarks = result.faceLandmarks[0]

    if (!rawLandmarks) {
      if (faceVisible) {
        filters.forEach(f => { f.x.reset(); f.y.reset() })
        faceVisible = false
      }
    } else {
      faceVisible = true
      const t = performance.now() / 1000
      const smoothed = smoothLandmarks(rawLandmarks, t)

      // Update face centre (nose tip = landmark 1)
      const nose = smoothed[1]
      if (nose) {
        mat.uniforms.uFaceCenter.value.set(nose.x, 1 - nose.y)
        // Estimate radius from eye distance
        const le = smoothed[33], re = smoothed[263]
        if (le && re) {
          mat.uniforms.uFaceRadius.value = Math.abs(re.x - le.x) * 1.8
        }
      }
      mat.uniforms.uTime.value = t
    }

    renderer.render(scene, camera)
  }

  render()
}

main().catch(console.error)
```

## Vite config

```ts
// vite.config.ts
import { defineConfig } from 'vite'

export default defineConfig({
  server: { https: true },  // getUserMedia requires HTTPS or localhost
  optimizeDeps: {
    exclude: ['@mediapipe/tasks-vision'],  // don't bundle, it has WASM
  },
})
```

## Common startup errors

| Error | Cause | Fix |
|-------|-------|-----|
| `NotAllowedError: Permission denied` | Camera permission blocked | Check browser settings, ensure HTTPS |
| `WASM fetch failed` | CORS or CDN issue | Use a local copy of the WASM files |
| `FaceLandmarker not detecting` | Wrong running mode | Must be `VIDEO` for live camera, `IMAGE` for static |
| White/black canvas | Video texture not loaded | Wait for `video.onloadedmetadata` before rendering |
| Jittery landmarks | No smoothing | Add One Euro Filter (see `one-euro-filter.md`) |
| Low FPS | Pixel ratio too high | Set `renderer.setPixelRatio(1)` |
