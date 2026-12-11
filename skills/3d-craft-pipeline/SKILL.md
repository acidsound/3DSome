---
name: 3d-craft-pipeline
description: Design, build, rig, shade, light, animate, and verify 3D assets and scenes using a generalized 6-stage (Stage 0-5) and 3-tier (Hero/Midground/Background) contract and oracle pipeline. Use whenever the user asks to model, sculpt, rig, shade, light, animate, rebuild, or visually improve 3D objects, characters, props, environments, or Three.js/GLB scenes, or wants to prevent floating parts, z-fighting, detached meshes, welded unriggable joints, rigid statue motion, black textures, or fragile local patches.
---

# 3D Craft Pipeline

Build 3D assets and scenes from stage-locked structural contracts, asset tiering, articulation-driven topology, and deterministic verification gates. Every mesh in a scene belongs to a defined tier, every moving interface is engineered for its required motion before sculpting, and every production layer (geometry, rigging, lookdev, animation, lighting, framing) has an explicit pass gate so nothing is silently skipped or patched by eye.

## When to Use

- Creating or redesigning 3D characters, creatures, props, architecture, environments, or interactive WebGL/Three.js scenes
- Modeling and rigging with headless 3D engines (such as Sculta/Forma, BoneDry, Rootcause, Hullyeah, OpenSCAD, or offline SDF meshers)
- Auditing or fixing detached meshes, floating parts, z-fighting, hard boolean seams, welded unriggable mouths/wings/hatches, rigid unrigged motion, missing surface tactility, black textures, or poor framing

## Asset Tiering Policy (Zero Unpoliced Meshes)

Classify every object in the scene into one of three tiers in Stage 0:

- **Tier A (Hero)**: Primary focal subjects (characters, hero props, main structures). Must pass all stages (Stage 0-5). Allocate 60-70% of the triangle/detail budget and the highest contrast and chroma.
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
   - **Separating, opening, or folding interfaces** (jaws/mouths, beaks, eyelids, folded wings against a torso, articulated fingers/claws, hinged hatches/doors): MUST be contracted for a **slightly-parted neutral bind pose** with an explicit physical clearance gap (`>= 2x` SDF voxel or edge size) plus interior cavity or backing geometry (such as an oral cavity, inner wing underside, or cockpit recess). Never let a separating interface be sculpted welded shut with only a surface crease.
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
2. **CoR skinning and articulation parity**: Build the complete bone hierarchy declared in Stage 0 (including every contracted separating interface such as jaw/beak, wings, eyelids, or hinged panels) using Optimized Centers of Rotation (BoneDry) or equivalent smooth weights. Lock rigid subparts (eyeballs, teeth, hard accessories) to `1.0` weight on their driving bone and verify their exact world bind transforms were preserved through rig export.
3. **Rig and separation ROM gate**: Verify exported GLB contains valid `JOINTS_0` and `WEIGHTS_0`, and test extreme Range-of-Motion poses (including full open/unfold states for separating interfaces) to confirm zero joint collapse, zero cross-surface weight bleed (such as upper lip stretching with lower jaw), and zero socket detachment.

### Stage 4: Lookdev, UV, and Micro-Surface Gate

Author materials and surface tactility using the numeric guardrails in `references/craft-rules.md`:

1. **No bare flat/vertex-color handoff**: When the brief calls for tactile materials (fur, feathers, velvet, wood grain, fabric, brushed metal), add appropriate micro-surface detail (UV-mapped or triplanar PBR normal/roughness maps, Fresnel Velvet Sheen fuzz, or scalable skinned shell-fur layers). Shade interior cavities (mouth interiors, inner wings, recessed bays) intentionally so open poses read cleanly.
2. **PBR numeric clamps**: Keep dielectric albedo in `50-240 sRGB`, raw metal F0 in `180-255 sRGB`, and stylized roughness in `0.25-0.85` (narrow intra-material variance `+/- 0.08-0.15`).
3. **Async texture safety**: Gate initial WebGL rendering on texture decode/load completion (`onload` / `img.decode()`) and set `material.color = 0xffffff` whenever a diffuse `map` is bound, with `SRGBColorSpace` for color maps and `NoColorSpace` for data maps.
4. **Per-object close-up visual inspection loop (mandatory)**: Never sign off from a wide establishing shot alone. Render a lightweight standalone close-up (>= 50% frame fill) of EVERY Tier A hero object in its final shaded and posed state (including open/active articulation pose), inspect each rendered image directly via vision, fix every visual flaw at the source (such as jagged vertex-colored pupils, shell-fur eye overhang, chalky sheen wash, or unnatural folded limb silhouettes), and re-render that close-up until visually clean (2-3 focused cycles).

### Stage 5: Lighting, Animation, Framing, and Runtime Gate

Assemble the final scene, motion, cameras, and runtime viewer:

1. **Lighting and value separation**: Use 3:1 (or 2:1 high-key / 4:1-8:1 cinematic) Key-to-Fill lighting with warm key (~45 deg off-axis), cool sky fill, silhouette rim light, and safe specular reflections (avoid disposing active PMREM environments in Three.js). Prefer hue-preserving tone mapping (Khronos PBR Neutral, AgX, or calibrated ACESFilmic; avoid washed-out desaturation).
2. **Animation craft**: Match contact points mathematically, and layer secondary motion (ear/tail/wing/foliage follow-through, breathing, opening/closing expressions, squash-and-stretch on impacts).
3. **Framing and multi-shot visual render gate**: Initial establishing camera must frame all hero subjects unobstructed (3/4 front hero view, never hidden behind HUD bars or posts). Visually inspect BOTH the wide establishing shot AND per-object close-up renders (checking for black meshes, washed hues, interpenetrating terrain layers, missing/shifted rigid subparts, jagged pupils, and FG/MG/BG grayscale separation) and iterate on any defect before marking complete.

## Gotchas

- **Never sculpt separating interfaces welded shut in Stage 1**: A closed mouth with a surface crease, folded wings fused to a ribcage, fused fingers, or a welded hatch cannot be rigged open in Stage 3. Model separating interfaces in a slightly-parted neutral bind pose with interior cavity geometry from Stage 0.
- **Never copy reference features literally**: References teach form and lighting principles, not features to clone. Always establish an original Design Brief in Stage 0 first.
- **Never double-voxelize SDF meshes**: Patching Surface Nets non-manifold edges with a coarse `remesh()` destroys sculpted details. Use a mathematically manifold mesher (such as Marching Tetrahedra) and QEM-decimate directly.
- **Never skip Stage 3 or Stage 4 to jump to the viewer**: Without explicit Rig and Lookdev gates, animated characters degenerate into rigid painted statues.
- **Never render before base64/async textures finish decoding**: `TextureLoader.load(dataUri)` is asynchronous; rendering a snapshot before `onload` produces pitch-black textured meshes.
- **Never mix sculpted heroes with raw-primitive background props**: Apply Tier B/C policies so background trees, rolling terrain, ground details, and props match the scene's art direction and value hierarchy.
