---
name: 3d-craft-pipeline
description: Design, build, rig, shade, light, animate, and verify 3D assets and scenes using a generalized 6-stage (Stage 0-5) and 3-tier (Hero/Midground/Background) contract and oracle pipeline. Use whenever the user asks to model, sculpt, rig, shade, light, animate, rebuild, or visually improve 3D objects, characters, props, environments, or Three.js/GLB scenes, or wants to prevent floating parts, z-fighting, detached meshes, welded unriggable joints, rigid statue motion, black textures, or fragile local patches.
---

# 3D Craft Pipeline

Build 3D assets and scenes from stage-locked structural contracts, asset tiering, articulation-driven topology, and deterministic + close-up visual verification gates. Every mesh in a scene belongs to a defined tier, every moving interface is engineered for its required motion before sculpting, and every Tier A hero must pass a standalone multi-pose studio close-up gate before final scene integration.

## When to Use

- Creating or redesigning 3D characters, creatures, props, architecture, environments, or interactive WebGL/Three.js scenes
- Modeling and rigging with headless 3D engines (such as Sculta/Forma, BoneDry, Rootcause, Hullyeah, OpenSCAD, or offline SDF meshers)
- Auditing or fixing detached meshes, floating parts, z-fighting, hard boolean seams, welded unriggable mouths/wings/hatches, rigid unrigged motion, pixelated vertex-colored eyes, washed-out linear/sRGB shaders, black textures, or poor framing

## Asset Tiering Policy (Zero Unpoliced Meshes)

Classify every object in the scene into one of three tiers in Stage 0:

- **Tier A (Hero)**: Primary focal subjects (characters, hero props, main structures). Must pass all stages (Stage 0-5), including the standalone multi-pose studio close-up gate. Allocate 60-70% of the triangle/detail budget and the highest contrast and chroma.
- **Tier B (Midground Props)**: Interactive or grounding elements (curbs, steps, benches, terrain transitions). Must share the exact world unit (`1 unit = 1m`), flush ground contact (`min_y = 0`), physical bevels, and cohesive silhouette language. Allocate 20-30% of the budget.
- **Tier C (Background Set Dressing)**: Foliage, terrain, sky, clouds, and distant silhouettes. Never use lazy raw-primitive placeholders (such as cylinder-plus-sphere lollipop trees or single flat tiled planes). Use dedicated procedural generators (such as Rootcause for botanical trees), multi-layer terrain variation, and `InstancedMesh` for repeated props, capping at 10-15% of the budget with chroma and contrast 20-40% lower than Tier A.

## Paradigm Routing

Select the modeling paradigm per asset before writing geometry code:

- **Organic characters and soft sculpted forms (Offline SDF -> Direct QEM Decimation)**: Author offline using 3D Signed Distance Fields with Inigo Quilez Cubic `smin` (C2 smooth union) and smooth subtraction (`smax`). Extract a 100% watertight manifold iso-surface directly (such as 6-tetrahedra Marching Tetrahedra or Manifold Dual Contouring), apply volume-preserving Taubin smoothing, and reduce directly via Link-Condition QEM decimation (`forma` `decimate(faces=...)`) to `3,000-8,000 tris` per hero character. Never mask mesher defects with coarse double-voxelization (`remesh()`), which destroys fine detail.
- **Hero expressive characters (SubD)**: Use Catmull-Clark subdivision surfaces with 3 concentric edge loops at bending joints and semi-sharp creases.
- **Hard-surface and architectural assets (Parametric / CSG + Mates)**: Use polyhedral CSG (`forma`) with parent-datum mates, explicit joinery (collars, brackets, gussets, footings), physical bevels, and continuous gravity load paths.

## 6-Stage Locked Workflow (Stage 0 to Stage 5)

Execute stages strictly in order. Never mutate upstream geometry from a downstream stage; if a downstream defect traces back to geometry, return to Stage 0 and update the contract first.

### Stage 0: Design Brief, Color Script, Articulation Spec, and Assembly Contract

Before generating any mesh, author a concise Design Brief and populate `assets/assembly-contract.template.json`:

1. **Original Design Brief**: Define silhouette archetypes, proportions, and character/object identity explicitly. Extract only structural principles from external references; never copy literal reference features.
2. **Color Script**: Define dominant, secondary, and accent hues plus Foreground/Midground/Background value bands so hero subjects read clearly in grayscale.
3. **Articulation-Driven Topology Contract (Motion-Before-Mesh)**: For every animated or interactive asset, declare its `expressive_tier` (`static`, `articulated_jaw_or_beak_and_eyes`, or `full_facial`) and classify EVERY moving interface up front into:
   - **Continuous bending joints** (spine, neck, limbs, tail): continuous volume with sufficient mesh density around the pivot.
   - **Separating, opening, or folding interfaces** (jaws/mouths, beaks, eyelids, folded wings against a torso, articulated fingers/claws, hinged hatches/doors): MUST be contracted for a **slightly-parted neutral bind pose** with an explicit physical clearance gap (`>= 2x` SDF voxel or edge size) plus interior cavity or backing geometry (such as an oral cavity, inner wing underside, or cockpit recess), AND designed so the **folded/resting pose** also forms a clean cohesive silhouette.
4. **Assembly Contract**: Freeze global units, bounds, all Tier A/B/C assets, typed mates, continuous load paths, `runtime_budget`, `rig_spec`, and `surface_spec`.

### Stage 1: Deterministic Geometry & Articulation-Readiness Gate (Zero-Token Filter)

Generate neutral clay geometry for all Tier A/B/C assets and verify deterministically before any visual review or shading:

1. **Watertight and manifold check**: Run `forma eval --strict --critique --scene` (or equivalent manifold oracle). Require `WT=ok`, `NM=0`, zero flipped normals, zero NaN vertices.
2. **Contact graph check**: Run `forma lint --strict --report-disjoint --json`. Unintended `FLOATING_SHELL` or disjoint islands must equal `0`.
3. **Budget, grounding, and articulation-readiness check**: Verify triangle counts against `runtime_budget`, exact ground contact (`0.0`), 3-view orthographic blueprint (`forma draw --scene`), joint mesh density, AND physical bind-pose clearance (`gap > 0`) plus interior geometry on every separating/opening/folding interface declared in Stage 0.

### Stage 2: Decoupled 4-View Clay Gate (v001)

Render a neutral matte-gray 4-view orthographic sheet (`quad`: front, side, top, iso) and black-and-white silhouette check:

1. Verify 70/20/10 form hierarchy, 70/30 rest-to-detail balance, absence of hard boolean creases on organics, physical bevels on hard-surface edges, clean bind-pose separation at opening/folding interfaces, and instant silhouette legibility without color.
2. Emit at most one high-impact structural defect per critique cycle, fix at the source, and re-run Stage 1 in full. Cap iterations at 2-3 cycles and revert on regression.
3. Lock geometry (`Geometry Lock`) once the Clay gate passes.

### Stage 3: Rigging and Deformation Gate

Required for any articulated or animated Tier A asset (skip only for purely static scenes):

1. **No rigid-statue substitution**: Never animate an articulated character, creature, or mechanism solely by translating/tilting a rigid mesh.
2. **CoR skinning and articulation parity**: Build the complete bone hierarchy declared in Stage 0 (including every contracted separating interface such as jaw/beak, wings, eyelids, or hinged panels) using high-resolution Optimized Centers of Rotation (`res >= 64` in BoneDry) so adjacent regions (such as cheeks vs. folding shoulders) stay cleanly decoupled. Lock rigid subparts (eyeballs, teeth, hard accessories) to `1.0` weight on their driving bone and verify their exact world bind transforms were preserved through rig export.
3. **Rig and separation ROM gate**: Verify exported GLB contains valid `JOINTS_0` and `WEIGHTS_0`, and test extreme Range-of-Motion poses (including both full open/spread AND folded/resting states for separating interfaces) to confirm zero joint collapse, zero cross-surface weight bleed, and zero socket detachment.

### Stage 4: Lookdev, UV/Procedural Shader, and Standalone Close-Up Gate

Author materials and surface tactility using the numeric guardrails in `references/craft-rules.md`, then verify each Tier A hero in isolation before scene integration:

1. **Fragment-precision anatomical boundaries**: Never use per-vertex colors for sharp close-up boundaries (such as pupils, irises, catchlights, or beak/lip seams) on low/mid-poly meshes, which stair-step along triangle edges. Use fragment-shader procedural coordinates (`vObjPos` or UV) or high-res textures.
2. **UV-less mesh & linear-space shader discipline**: Meshes without `TEXCOORD_0` (such as direct MT6 SDF exports) cannot sample 2D `normalMap`/`roughnessMap` textures (they silently sample `(0,0)`). Use object-space or triplanar procedural fragment shaders for feathers, fur, scales, or fabric, and author custom GLSL `diffuseColor.rgb` values in **Linear space (`pow(srgb, 2.2)`)** — never raw sRGB, which washes out into pale pastels under `sRGBEncoding`. Keep grazing `sheen` subtle so dark stylized albedos never blow out to chalky beige.
3. **PBR numeric clamps & async texture safety**: Keep dielectric albedo in `50-240 sRGB`, raw metal F0 in `180-255 sRGB`, and stylized roughness in `0.25-0.85`. Gate initial WebGL rendering on texture decode/load completion (`onload` / `img.decode()`).
4. **Mandatory Standalone Studio Close-Up Gate (Iterative Loop)**: Before placing any Tier A hero into the wide scene, render a standalone 3-pose studio close-up sheet (neutral/spread, folded/action, profile) where the hero fills `>= 50%` of viewport height under neutral lighting. Visually audit eyes, posed silhouette (especially folded/resting interfaces), surface tactility, color richness, and mask edges; fix any defect at its true upstream stage (geometry, rig, or shader) and re-render until the close-up passes (typically 1-3 cycles).

### Stage 5: Lighting, Animation, Framing, and Scene Render Gate

Assemble the verified heroes, props, motion, cameras, and runtime viewer:

1. **Lighting and value separation**: Use 3:1 (or 2:1 high-key / 4:1-8:1 cinematic) Key-to-Fill lighting with warm key (~45 deg off-axis), cool sky fill, silhouette rim light, and safe specular reflections (avoid disposing active PMREM environments in Three.js). Prefer hue-preserving tone mapping (Khronos PBR Neutral, AgX, or calibrated ACESFilmic).
2. **Animation craft**: Match contact points mathematically, and layer secondary motion (ear/tail/wing/foliage follow-through, breathing, opening/closing expressions, squash-and-stretch on impacts).
3. **Framing and visual render gate**: Initial establishing camera must frame all hero subjects and primary action unobstructed (3/4 front hero view, never hidden behind HUD bars or structural posts). Capture and visually inspect the rendered scene frame before marking complete.

## Gotchas

- **Never judge hero quality from a wide establishing shot alone**: Wide shots (`> 5m`) hide pixelated vertex-colored eyes, awkward folded-limb silhouettes, chalky sRGB-in-linear shaders, and color bleed. Always pass the Stage 4 standalone 3-pose close-up gate (`>= 50%` frame height) first.
- **Never write raw sRGB values into custom GLSL `diffuseColor.rgb`**: Under `sRGBEncoding`, fragment `diffuseColor.rgb` is in Linear space; convert with `pow(srgb, 2.2)` so colors stay rich instead of washing out.
- **Never bind 2D `normalMap` to UV-less SDF meshes expecting detail**: Without `TEXCOORD_0`, 2D maps sample `(0,0)`. Use object-space/triplanar fragment shaders or explicit UV unwrapping.
- **Never sculpt separating interfaces welded shut in Stage 1**: A closed mouth with a surface crease, folded wings fused to a ribcage, fused fingers, or a welded hatch cannot be rigged open in Stage 3. Model separating interfaces slightly parted with interior cavity geometry, and verify both open AND folded silhouettes.
- **Never double-voxelize SDF meshes**: Patching Surface Nets non-manifold edges with a coarse `remesh()` destroys sculpted details. Use a mathematically manifold mesher (such as Marching Tetrahedra) and QEM-decimate directly.
- **Never render before base64/async textures finish decoding**: `TextureLoader.load(dataUri)` is asynchronous; rendering before `onload` produces pitch-black textured meshes.
