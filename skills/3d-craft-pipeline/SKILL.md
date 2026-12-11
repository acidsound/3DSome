---
name: 3d-craft-pipeline
description: Design, build, rig, shade, and verify 3D assets and scenes using a stage-locked contract and deterministic oracle loop. Use whenever the user asks to model, sculpt, rig, shade, light, rebuild, or visually improve 3D objects, characters, props, or Three.js/GLB scenes, or wants to prevent floating parts, z-fighting, detached meshes, or fragile local patches.
---

# 3D Craft Pipeline

Build 3D assets and scenes from structural contracts and deterministic geometric checks before touching UVs, textures, or lighting. This workflow prevents the local patch trap where eyeballing defects one by one breaks global joins and load paths.

## When to Use

- Creating or redesigning 3D characters, props, architecture, or interactive WebGL/Three.js scenes
- Modeling with headless 3D engines (such as Sculta/Forma, Hullyeah, BoneDry, OpenSCAD, or offline SDF meshers)
- Debugging detached meshes, floating parts, z-fighting, hard boolean seams, bad silhouettes, or flat/dark PBR rendering

## Paradigm Routing

Choose the modeling paradigm before writing geometry code. Never force organic characters through hard-boolean CAD primitives, because sharp V-shaped intersection seams destroy organic clay flow.

- **Organic characters and soft sculpted props (Offline SDF -> QEM Decimation)**: Author geometry offline using 3D Signed Distance Fields with Inigo Quilez Cubic `smin` (C2 smooth union) and smooth subtraction (`smax`) so cheeks, ears, limbs, chest ruff, mouth cavities, and toe grooves blend like hand-sculpted clay. Extract a watertight iso-surface (Surface Nets or Manifold Dual Contouring), apply volume-preserving Taubin smoothing, and reduce to a runtime-ready low/mid-poly budget (`3,000-8,000 tris` per character) via Link-Condition QEM decimation (`forma` `decimate(faces=...)`) so WebGL/Three.js runs at 60-120 FPS with zero runtime SDF cost.
- **Hero expressive characters (SubD)**: Use Catmull-Clark subdivision surfaces with 3 concentric edge loops at bending joints and semi-sharp creases.
- **Hard-surface and architectural props (Parametric / CSG + Mates)**: Use polyhedral CSG (`forma`) and anchor every child part to a parent datum plane or axis with explicit joinery (collars, brackets, gussets, footings) and continuous gravity load paths.

## Stage-Locked Workflow

Follow these four stages strictly in order. Never mutate upstream geometry from a downstream stage; if a downstream defect traces back to geometry, roll back to Stage 0 and update the contract first.

### Stage 0: Freeze the Assembly Contract

Before generating any mesh, author an assembly contract based on `assets/assembly-contract.template.json`. Define:

1. Global units, up-axis, target bounding box, and runtime triangle budget (`<= 8,000 tris` per hero character)
2. Named parts with paradigm (`organic-sdf`, `subd`, or `hard-surface`) and form tier (`primary` 70%, `secondary` 20%, `tertiary` 10%)
3. Continuous load paths from upper assemblies down to ground footings (`contact_gap = 0` or explicit `1-2 mm` reveal)
4. Typed mates (`embedded_union`, `carved_cavity`, `coplanar_flush`, `collar_bracket`, `rigid_socket`) instead of hardcoded floating coordinates
5. Stage lock set to `geometry_only` until Stage 2 passes

### Stage 1: Deterministic Hard Gate (Zero-Token Filter)

Generate only neutral clay geometry for all parts in the contract, then run deterministic geometric checks before any visual review or texturing:

1. **Watertight and manifold check**: Run strict engine validation (`forma eval --strict --critique --scene` or equivalent manifold checker). Zero non-manifold edges, zero flipped normals, zero unintended self-intersections.
2. **Contact graph check**: Run `forma lint --strict --report-disjoint --json`. Unintended disjoint islands must equal `0` unless explicitly declared as floating in the contract.
3. **Budget and blueprint check**: Verify triangle count against the Stage 0 FPS budget, ground contact (`min_z == 0` in Z-up or `min_y == 0` in Y-up), and 3-view orthographic blueprint (`forma draw --scene`).
4. **Fail fast**: If any Stage 1 check fails, fix the SDF blend/carve or relational mate in the source script and re-run Stage 1. Do not spend VLM or shading effort on failing geometry.

### Stage 2: Decoupled Multi-View Clay Critique (v001 Gate)

Once Stage 1 passes cleanly, render a neutral matte-gray 4-view orthographic sheet (`quad`: front, side, top, iso) plus a flat black-and-white silhouette check and cross-sections where hollow or nested parts exist.

1. Evaluate silhouette readability, 70/20/10 form hierarchy, 70/30 rest-to-detail balance, absence of hard boolean creases on organic forms, physical bevels on hard-surface 90-degree edges, and expressive facial/anatomical landmarks readable in plain gray clay.
2. Identify **at most one** high-impact structural defect per critique cycle, tied to exact script lines or contract mates.
3. Apply the structural fix, re-run the entire Stage 1 gate, and verify the updated Clay sheet.
4. Cap critique iterations at 2 to 3 cycles. If a change introduces regressions, revert to the last passing version.
5. Lock geometry once the Clay sheet passes.

### Stage 3: Rigging, Stylized PBR, Lighting, and Viewer

Only after Stage 2 is locked, proceed to deformation, materials, and lighting using the numeric guardrails in `references/craft-rules.md`:

1. **Rigging and skinning**: Use Optimized Centers of Rotation (CoR) skinning (such as BoneDry) with smooth geodesic/biharmonic weights on the decimated runtime mesh; separate rigid eyeballs from deformable eyelids.
2. **PBR material guardrails**: Clamp dielectric albedo to `50-240 sRGB`, keep stylized roughness within `0.25-0.85` (narrow intra-material variance of `+/- 0.08-0.15`), and author normal/roughness maps from de-lit albedo plateaus and curvature rather than raw grayscale inversion.
3. **Lighting and value grouping**: Set Key-to-Fill ratio to `2:1` (high-key/stylized) or `4:1-8:1` (cinematic) with warm key (~45 deg off-axis), cool sky fill, rim light, and eye light. Check grayscale value separation across foreground, midground, and background.
4. **WebGL / Three.js color discipline**: Keep `material.color = 0xffffff` whenever a diffuse `map` is bound, mark color textures as `SRGBColorSpace` and data maps (`normalMap`, `roughnessMap`, `aoMap`) as `NoColorSpace`, and prefer `Khronos PBR Neutral` or `AgX` tone mapping over ACES when preserving stylized hues.

## Gotchas

- **Never use hard-boolean CSG for organic characters**: Hard `add()`/`cut()` leaves sharp V-creases between spheres and cylinders. Always sculpt organics in offline SDF (`smin`/`smax`), mesh, smooth, and QEM-decimate to a low/mid-poly GLB.
- **Never overlap thin shells for cavities**: Placing a slightly smaller cone or sphere inside an ear or mouth causes z-fighting and floating rims. Always carve cavities via smooth subtraction.
- **Never patch coordinates by eye without updating mates**: Moving one mesh manually to hide a gap creates cascading conflicts on the next edit. Fix the parent datum or relational mate instead.
- **Never skip the Clay gate**: Adding textures and lighting to broken geometry hides structural errors until close-up or POV cameras expose them.
- **Never dispose active PMREM environments in Three.js**: Calling `pmrem.dispose()` after assigning `scene.environment` can turn `MeshStandardMaterial` surfaces completely black in older WebGL builds; verify rendered frames after every lighting change.
