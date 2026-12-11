# 3D Craft & Verification Numeric Reference

## 1. Form, Silhouette, and Hard-Surface Structure

- **Form hierarchy**: 70% Primary (macro silhouette), 20% Secondary (functional sub-assemblies), 10% Tertiary (fasteners, seams, bevel accents).
- **Rest-to-Detail ratio**: 70% calm readable surfaces (Areas of Rest), 30% clustered functional detail at transitions and joints.
- **Silhouette readability**: Asset must remain instantly legible as a flat black-and-white silhouette from front, side, and 3/4 views.
- **Physical bevels**: Never leave mathematical 90-degree edges. Apply `1-3 mm` real-world bevels (`0.005-0.02` normalized scene units, 2+ segments or weighted normals with ~30 deg auto-smooth).
- **Datum assembly and load paths**: Every structural chain (`deck -> beam -> column -> footing`) must reach `ground_y = 0` with `0` unintended gap (or explicit `1-2 mm` architectural reveal). Bridge material transitions with collars, brackets, gussets, or base shoes.

## 2. Organic Modeling, Offline SDF, Decimation, and Rigging

- **Offline SDF -> Low-Poly Runtime Rule**: Never run real-time SDF raymarching for multi-asset rigged WebGL scenes. Author organic forms offline on a `128^3-192^3` SDF grid, extract a watertight iso-surface (Surface Nets / Manifold Dual Contouring), apply volume-preserving Taubin smoothing, and QEM-decimate to `3,000-8,000 tris` (`forma` `decimate(faces=...)`) for 60-120 FPS runtime rendering.
- **Smooth union continuity**: Prefer Cubic `smin` (`C2`) over Quadratic `smin` (`C1`) to avoid subtle specular crease lines on cartoon heads and limbs:
  `h = max(k - abs(a - b), 0.0) / k; return min(a, b) - h*h*h * k / 6.0;`
- **Smooth subtraction**: Carve mouth cavities, orbital sockets, and inner ears with `-smin(-a, b, k)` so rims stay smooth and uniform without overlapping inner shells or z-fighting.
- **Ear-to-head join**: Embed the ear root `1.5k` to `2k` inside the cranium before Cubic `smin` blending. Carve the inner ear cavity leaving a uniform outer rim thickness.
- **Eye-in-socket join**: Carve the orbital cavity with clearance `epsilon`, blend thickened eyelid arcs around the socket rim, and keep the eyeball as a separate rigid sphere parented to an eye-aim bone.
- **Limbs and skinning**: Model limbs from tapered capsules with subtle toe grooves grounded flush at `0.0`. Use Optimized Centers of Rotation (CoR) skinning with Bounded Biharmonic Weights (BBW) on the decimated mesh.

## 3. Stylized PBR and Pixar Lighting

- **Albedo clamp**:
  - Dielectrics: `50-240 sRGB` strict (`30-240` tolerant).
  - Raw metals (F0): `180-255 sRGB`.
  - Dielectric F0: `2-5%` linear (IOR ~1.5).
- **Roughness bounds**: Keep stylized materials in `0.25-0.85`, with narrow intra-material variance (`+/- 0.08-0.15`). Avoid `0.0` (mirror shimmer) and `1.0` (dead chalk).
- **Albedo-to-PBR extraction**: De-light and clamp albedo first -> apply bilateral smoothing and discard micro-noise for OpenGL `+Y` tangent normals (`normalScale 0.3-0.8`) -> build roughness from material-class plateaus + subtle curvature, never naive luminance inversion.
- **Lighting ratios**:
  - Key-to-Fill: `2:1` for bright high-key stylized scenes; `4:1-8:1` for dramatic cinematic scenes.
  - Setup: Warm key (~45 deg off camera axis) + cool sky fill + silhouette rim light + subtle eye catchlight.
  - Value check: Convert render to grayscale and verify clear separation across Foreground (FG), Midground (MG), and Background (BG).
- **Three.js color discipline**:
  - Set `material.color = 0xffffff` whenever `map` is bound.
  - Color textures (`map`, `emissiveMap`): `SRGBColorSpace`.
  - Data textures (`normalMap`, `roughnessMap`, `metalnessMap`, `aoMap`): `NoColorSpace` (linear).
  - Tone mapping: Prefer `Khronos PBR Neutral` or `AgX` over ACES when preserving stylized color saturation.

## 4. Anti-Patch-Trap Verification Discipline

- **Stage lock**: Geometry and mates freeze before UV/texturing; materials freeze before final lighting polish.
- **Verifier decoupling**: Evaluate Clay renders without generator chain-of-thought; emit at most 1 line-referenced structural defect per cycle.
- **Iteration cap**: Maximum 2 to 3 visual critique cycles after Stage 1 passes; revert immediately on any regression.
