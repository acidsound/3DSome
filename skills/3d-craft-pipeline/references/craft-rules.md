# 3D Craft & Verification Numeric Reference (v2.2)

## 1. Asset Tiering & Budget Allocation

- **Tier A (Hero)**: 60-70% of scene triangle budget (`3,000-8,000 tris` per hero character/prop). Full Stage 0-5 verification including standalone 3-pose close-up gate (`>= 50%` frame fill). Highest value contrast and chroma.
- **Tier B (Midground Props)**: 20-30% of budget. Exact world scale (`1 unit = 1m`), flush `min_y = 0` grounding, physical bevels (`1-3 mm` real-world / `0.005-0.02` scene units).
- **Tier C (Background Dressing)**: 10-15% of budget (`<= 500-1,500 tris` per instanced asset via `InstancedMesh`). Never use raw cylinder+sphere placeholders or single flat tiled planes. Keep chroma and contrast 20-40% lower than Tier A.
- **Total WebGL 60 FPS Budget**: `<= 100,000 tris`, `<= 40 draw calls` (scalable toggles for optional effects like shell-fur layers).

## 2. Form, Silhouette & Structural Hard-Surface

- **Form hierarchy**: 70% Primary (macro silhouette), 20% Secondary (functional sub-assemblies), 10% Tertiary (fasteners, seams, bevel accents).
- **Rest-to-Detail ratio**: 70% calm readable surfaces (Areas of Rest), 30% clustered functional detail at transitions and joints.
- **Datum assembly & load paths**: Every structural chain (`deck -> beam -> column -> footing`) must reach `ground = 0.0` with `0` unintended gap (or explicit `1-2 mm` reveal). Bridge material transitions with collars, brackets, gussets, or base shoes.

## 3. Articulation-Driven Topology & Bind-Pose Clearance (Stage 0 -> Stage 1)

- **Continuous Bending Joints** (spine, neck, limbs, tail): Continuous volume with concentrated vertex/loop density around the pivot so CoR/SubD bending preserves volume.
- **Separating / Opening / Folding Interfaces** (jaws/mouths, beaks, eyelids, folded wings vs. torso, articulated fingers/claws, hinged hatches/doors):
  - **Minimum bind-pose clearance**: `>= 2x` SDF voxel size or local edge length (typically `4-10 mm` for mouths, beaks, eyelids, and fingers; `15-40 mm` for folded wings, limbs, and mechanical hatches) so geodesic/biharmonic skinning weights never bleed across opposing surfaces.
  - **Both Open & Folded Silhouette Validity**: Separating appendages (such as bird wings or hinged armor) must be sculpted as cohesive continuous forms (curved airfoil paddles, not spaced-out sticks) so they read naturally both when spread AND when folded against the body.
  - **Interior backing geometry**: Every opening interface must enclose a continuous manifold interior cavity (oral cavity + tongue, inner wing surface, orbital recess behind separated eyelids, interior bay) with tightly masked interior shading (zero cheek/lip color bleed).

## 4. Organic Offline SDF, Exact Manifold Meshing & Decimation

- **Offline SDF -> Low-Poly Runtime**: Author on an offline SDF grid (`80^3-160^3`), extract a mathematically guaranteed watertight manifold mesh via 6-tetrahedra Marching Tetrahedra (MT6) or Manifold Dual Contouring (MDC), apply volume-preserving Taubin smoothing (`lam=0.45, mu=-0.48`), and run Link-Condition QEM decimation (`forma` `decimate(faces=...)`) directly. Never use coarse `remesh()` to patch non-manifold mesher defects.
- **Cubic `smin` (C2) & Smooth Carve (`smax`)**:
  `h = max(k - abs(a - b), 0.0) / k; return min(a, b) - h*h*h * k / 6.0;`
  Keep subtractive grooves outside interior volumes so zero trapped air-pocket shells form (`FLOATING_SHELL = 0`).

## 5. Rigging & Animation Guardrails (Stage 3 & 5)

- **Skinning**: Use Optimized Centers of Rotation (CoR, BoneDry, `res >= 64` for tight anatomical boundaries such as shoulders near cheeks). Verify `JOINTS_0` and `WEIGHTS_0` exist in exported GLBs and match every interface in `articulation_spec`.
- **Rigid subparts**: Lock eyeballs, teeth, beaks, and hard accessories to `1.0` weight on their single driving bone, and verify their exact world bind transforms (node TRS) were preserved during rig export.
- **Animation craft**: Enforce exact contact math, anticipation, follow-through, secondary motion (ears, tails, wings, foliage), opening/closing expressions, and subtle squash-and-stretch on impacts.

## 6. Lookdev, Procedural Fragment Shading & Close-Up Gate (Stage 4 & 5)

- **Mandatory Standalone Studio Close-Up Gate**: Render every Tier A hero solo in a 3-pose close-up sheet (neutral/spread, folded/action, profile) filling `>= 50%` of viewport height under neutral studio lighting before integrating into the wide scene. Fix defects at their true source (geometry, rig, or shader) and re-render until passing.
- **Fragment-Precision Boundaries & Linear Color Space**:
  - Never use per-vertex colors for crisp eyes, pupils, irises, or beak/mouth edges (causes polygonal stair-stepping at close-up). Use fragment-shader procedural coordinates (`vObjPos` or UV) with anti-aliased `smoothstep` transitions and dual catchlights.
  - Custom GLSL `diffuseColor.rgb` inside Three.js `onBeforeCompile` is in **Linear space**: convert sRGB targets via `pow(srgb, 2.2)` so stylized colors stay rich and deep instead of washing out to chalky beige.
  - UV-less SDF meshes cannot sample 2D `normalMap`/`roughnessMap` textures; use object-space or triplanar procedural fragment patterns (overlapping feather scallops, fur strands, surface grain).
- **PBR clamps**:
  - Dielectrics albedo: `50-240 sRGB` strict (`30-240` tolerant).
  - Raw metals F0: `180-255 sRGB`; Dielectric F0: `2-5%` linear (IOR ~1.5).
  - Stylized roughness: `0.25-0.85`, narrow intra-material variance (`+/- 0.08-0.15`).
- **Lighting & WebGL Discipline**:
  - Key-to-Fill: `2:1` (high-key) to `4:1-8:1` (cinematic); warm key (~45 deg off-axis) + cool sky fill + silhouette rim light + eye catchlight.
  - Wait for `onload`/`img.decode()` before rendering first frame; prefer Khronos PBR Neutral, AgX, or calibrated ACESFilmic tone mapping; never dispose an active PMREM environment.
