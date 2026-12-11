# 3D Craft & Verification Numeric Reference (v2.0)

## 1. Asset Tiering & Budget Allocation

- **Tier A (Hero)**: 60-70% of scene triangle budget (`3,000-8,000 tris` per hero character/prop). Full Stage 0-5 verification. Highest value contrast and chroma.
- **Tier B (Midground Props)**: 20-30% of budget. Exact world scale (`1 unit = 1m`), flush `min_y = 0` grounding, physical bevels (`1-3 mm` real-world / `0.005-0.02` scene units).
- **Tier C (Background Dressing)**: 10-15% of budget (`<= 500-1,500 tris` per instanced asset via `InstancedMesh`). Never use raw cylinder+sphere placeholders. Keep chroma and contrast 20-40% lower than Tier A.
- **Total WebGL 60 FPS Budget**: `<= 100,000 tris`, `<= 40 draw calls`.

## 2. Form, Silhouette & Structural Hard-Surface

- **Form hierarchy**: 70% Primary (macro silhouette), 20% Secondary (functional sub-assemblies), 10% Tertiary (fasteners, seams, bevel accents).
- **Rest-to-Detail ratio**: 70% calm readable surfaces (Areas of Rest), 30% clustered functional detail at transitions and joints.
- **Datum assembly & load paths**: Every structural chain (`deck -> beam -> column -> footing`) must reach `ground = 0.0` with `0` unintended gap (or explicit `1-2 mm` reveal). Bridge material transitions with collars, brackets, gussets, or base shoes.

## 3. Organic Offline SDF, Exact Manifold Meshing & Decimation

- **Offline SDF -> Low-Poly Runtime**: Author on an offline SDF grid (`80^3-160^3`), extract a mathematically guaranteed watertight manifold mesh via 6-tetrahedra Marching Tetrahedra (MT6) or Manifold Dual Contouring (MDC), apply volume-preserving Taubin smoothing (`lam=0.45, mu=-0.48`), and run Link-Condition QEM decimation (`forma` `decimate(faces=...)`) directly. Never use coarse `remesh()` to patch non-manifold mesher defects.
- **Cubic `smin` (C2) & Smooth Carve (`smax`)**:
  `h = max(k - abs(a - b), 0.0) / k; return min(a, b) - h*h*h * k / 6.0;`
  Keep subtractive grooves outside interior volumes so zero trapped air-pocket shells form (`FLOATING_SHELL = 0`).
- **Seamless Organic Joins**: Embed limb/ear roots `1.5k-2k` deep into parent volumes before blending; carve concave cavities (inner ears, sockets) smoothly without floating overlapping inner shells.

## 4. Rigging & Animation Guardrails (Stage 3 & 5)

- **Skinning**: Use Optimized Centers of Rotation (CoR, BoneDry) with smooth biharmonic/geodesic weights. Verify `JOINTS_0` and `WEIGHTS_0` exist in exported GLBs.
- **Rigid subparts**: Parent eyeballs and hard accessories rigidly to their driving bone so they never deform or detach during poses.
- **Animation craft**: Enforce exact contact math (feet/paws on ground/treads/chutes), anticipation, follow-through, secondary motion (ears, tails, foliage), and subtle squash-and-stretch on impacts.

## 5. Lookdev, Fur/Surface Tactility & Pixar Lighting (Stage 4 & 5)

- **PBR clamps**:
  - Dielectrics albedo: `50-240 sRGB` strict (`30-240` tolerant).
  - Raw metals F0: `180-255 sRGB`; Dielectric F0: `2-5%` linear (IOR ~1.5).
  - Stylized roughness: `0.25-0.85`, narrow intra-material variance (`+/- 0.08-0.15`).
- **Organic Fur / Velvet at 60 FPS**:
  - Short-haired/velvet look: micro-fur normal/roughness map + grazing-angle Fresnel Velvet Sheen shader (`0` extra triangles).
  - Fluffy look: combine above with 3-4 lightweight alpha-tested Shell Fur layers focused on hero silhouette zones.
- **Lighting & Color Discipline**:
  - Key-to-Fill: `2:1` (high-key) to `4:1-8:1` (cinematic); warm key (~45 deg off-axis) + cool sky fill + silhouette rim light + eye catchlight.
  - WebGL/Three.js: `material.color = 0xffffff` when diffuse `map` is bound; color maps = `SRGBColorSpace`, data maps = `NoColorSpace`; wait for `onload`/`img.decode()` before rendering first frame; prefer Khronos PBR Neutral or AgX tone mapping; never dispose an active PMREM environment.
  - Visual Render Gate: Verify actual rendered frame for unobstructed 3/4 hero framing, zero black textures, and clear FG/MG/BG grayscale value separation.
