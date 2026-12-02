# Rendering Approaches

Three ways to render AR effects on a face. Most professional filters combine all three.

## Approach 1: Face mesh texturing

**Best for:** makeup, face paint, tattoos, masks, skin effects

Map a painted texture onto the 478-vertex face mesh. The texture is authored in Procreate or Photoshop on the canonical face UV template, then applied as a Three.js material.

### How it works

1. The canonical face model has UV coordinates, each of the 478 vertices maps to a specific position on a 2D texture
2. You paint your effect on the UV template
3. The Three.js mesh uses those UV coords to stretch your texture onto the live face geometry
4. When the face moves, the texture moves with it

### Setup

```ts
import * as THREE from 'three'

// Create the face mesh geometry from landmark data
function createFaceMeshGeometry(indices: number[][]): THREE.BufferGeometry {
  const geometry = new THREE.BufferGeometry()

  // UV coordinates from canonical face model
  // (pre-compute from mediapipe canonical_face_model.obj)
  const uvs = new Float32Array(478 * 2)  // pre-populated from OBJ
  geometry.setAttribute('uv', new THREE.BufferAttribute(uvs, 2))

  // Positions: updated every frame from landmarks
  const positions = new Float32Array(478 * 3)
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3))

  // Triangle indices from the canonical face model topology
  const indexArray = new Uint16Array(indices.flat())
  geometry.setIndex(new THREE.BufferAttribute(indexArray, 1))

  return geometry
}

// Material with your painted texture
const texture = new THREE.TextureLoader().load('/filters/makeup.png')
const material = new THREE.MeshBasicMaterial({
  map: texture,
  transparent: true,
  alphaTest: 0.01,
  depthWrite: false,
  side: THREE.DoubleSide,
})

const faceMesh = new THREE.Mesh(geometry, material)
scene.add(faceMesh)

// Update positions every frame from smoothed landmarks
function updateFaceMesh(landmarks: Array<{ x: number; y: number; z: number }>) {
  const positions = faceMesh.geometry.attributes.position
  landmarks.forEach((lm, i) => {
    // Convert normalised (0-1) to NDC (-1 to 1), flip Y
    positions.setXYZ(i, lm.x * 2 - 1, -(lm.y * 2 - 1), lm.z)
  })
  positions.needsUpdate = true
}
```

### UV template workflow

1. Download canonical face model: `mediapipe/modules/face_geometry/data/canonical_face_model.obj` from the MediaPipe GitHub
2. Import into Blender → UV Editor → export UV layout as PNG at 1024×1024 or 2048×2048
3. Open the UV export in Procreate/Photoshop, this is your painting canvas
4. Paint your makeup/mask/effect on the UV template
5. Export as PNG with transparency
6. Use as the texture in Three.js

**Key tip:** What looks distorted on the UV layout will look correct on the face. Trust the UV map.

---

## Approach 2: 3D overlay

**Best for:** glasses, hats, horns, ears, accessories

Position a 3D model at specific landmark coordinates.

### The Z-depth problem

MediaPipe's Z values in the browser are unreliable, they don't represent true depth in world space. This means 3D accessories that depend on accurate Z-depth will look "floaty" or misaligned when the head rotates. This is a known limitation of MediaPipe JS vs native.

**Workaround:** Use the facial transformation matrix from MediaPipe (if available) and keep accessories in 2D screen space with faked perspective scaling.

### Setup

```ts
// Position a 3D model at the nose bridge (landmark 6)
function updateAccessory(model: THREE.Object3D, landmarks: typeof smoothed) {
  const noseBridge = landmarks[6]
  const leftEye = landmarks[33]
  const rightEye = landmarks[263]

  // Position at nose bridge
  model.position.set(
    noseBridge.x * 2 - 1,
    -(noseBridge.y * 2 - 1),
    0
  )

  // Scale based on eye distance (approximates face size/distance from camera)
  const eyeDist = Math.abs(rightEye.x - leftEye.x)
  const scale = eyeDist * 4  // tuned per accessory
  model.scale.setScalar(scale)

  // Rotation from head pose (approximate: roll only)
  const dy = rightEye.y - leftEye.y
  const dx = rightEye.x - leftEye.x
  model.rotation.z = -Math.atan2(dy, dx)
}
```

**When to use:** For simple accessories that stay roughly in place (glasses, a crown). Avoid for anything requiring accurate depth (e.g. a nose ring that needs to occlude behind the nose tip).

---

## Approach 3: Full-screen fragment shader (AR mode)

**Best for:** artistic effects, skin smoothing, colour grading, glow, glitch, dispersion, sparkle

A fragment shader processes every pixel of the video frame. Face landmark data is passed as uniforms. No mesh, no geometry, the whole screen is the canvas.

This is actually the most powerful approach for artistic effects because:
- No hard mesh edges (the bane of face mesh texturing)
- Full-frame creative control
- Smooth gradients using distance fields
- GPU-accelerated, very fast

### Setup

```ts
const videoTexture = new THREE.VideoTexture(video)
videoTexture.minFilter = THREE.LinearFilter

const shaderMaterial = new THREE.ShaderMaterial({
  uniforms: {
    uVideo:      { value: videoTexture },
    uFaceCenter: { value: new THREE.Vector2(0.5, 0.5) },
    uFaceRadius: { value: 0.25 },
    uTime:       { value: 0 },
    uIntensity:  { value: 1.0 },
    // Add more uniforms for specific landmark positions
    uLeftEye:    { value: new THREE.Vector2(0.35, 0.45) },
    uRightEye:   { value: new THREE.Vector2(0.65, 0.45) },
    uMouth:      { value: new THREE.Vector2(0.5, 0.65) },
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
      // Flip UV to match video orientation
      vec2 uv = vec2(1.0 - vUv.x, vUv.y);
      vec4 video = texture2D(uVideo, uv);

      // Distance field from face centre
      float dist = distance(vUv, uFaceCenter);
      float faceMask = smoothstep(uFaceRadius, uFaceRadius * 0.6, dist);

      // Your effect here: this example: ethereal violet glow
      float pulse = sin(uTime * 2.0) * 0.5 + 0.5;
      vec3 glow = vec3(0.5, 0.3, 1.0) * faceMask * 0.25 * pulse;

      vec3 result = mix(video.rgb, video.rgb + glow, uIntensity);
      gl_FragColor = vec4(result, 1.0);
    }
  `,
})

// Full-screen quad
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), shaderMaterial)
scene.add(quad)

// Update uniforms every frame
function updateShaderUniforms(landmarks: typeof smoothed) {
  shaderMaterial.uniforms.uTime.value = performance.now() / 1000
  shaderMaterial.uniforms.uFaceCenter.value.set(
    landmarks[1]?.x ?? 0.5,           // nose tip, good face centre proxy
    1 - (landmarks[1]?.y ?? 0.5)       // flip Y for UV space
  )
  // Estimate face radius from eye distance
  const leftEye = landmarks[33]
  const rightEye = landmarks[263]
  if (leftEye && rightEye) {
    shaderMaterial.uniforms.uFaceRadius.value =
      Math.abs(rightEye.x - leftEye.x) * 1.8
  }
}
```

---

## Combining approaches

Professional filters stack all three:

```
Layer 3: Post-process shader (glow, colour grade, sparkle)
Layer 2: 3D accessories (glasses, crown, if needed)
Layer 1: Face mesh texture (makeup, skin effects)
Layer 0: Raw video feed
```

In Three.js, control render order:

```ts
videoPlane.renderOrder = 0       // raw video
faceMeshOverlay.renderOrder = 1  // painted texture
accessories.renderOrder = 2      // 3D models
effectShader.renderOrder = 3     // full-screen post
```

---

## Which approach for which effect

| Effect | Approach |
|--------|----------|
| Foundation / skin tone | Mesh texture (Soft Light blend) |
| Lipstick | Mesh texture (Normal blend, high opacity) |
| Eye shadow | Mesh texture (Soft Light/Screen blend) |
| Blush | Mesh texture (Soft Light, low opacity) |
| Glasses | 3D overlay |
| Hat / crown | 3D overlay |
| Sparkle / glitter | Shader (Screen blend particles) |
| Skin smoothing | Shader (bilateral filter) |
| Colour grade | Shader (LUT or manual hue shift) |
| Glow | Shader (bloom on face area) |
| Anime eyes | Mesh texture on eye region |
