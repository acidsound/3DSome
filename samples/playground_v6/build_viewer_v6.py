#!/usr/bin/env python3
"""
Stage 4 & 5 Builder: Playground + Baby Dachshund v5 (3D Craft Pipeline v2.0)
- Tier A Hero: slide_v4.glb (5,394 tris) + dachshund_v7_rigged.glb (19-bone BoneDry CoR SkinnedMesh, 6,440 tris)
- Tier B Midground: sandpit_curb.glb + park_bench.glb (forma beveled hard-surface, min_y=0)
- Tier C Background: Rootcause european_beech.glb + silver_birch.glb (InstancedMesh), rolling multi-layer terrain + 420 InstancedMesh grass tufts & pebbles
- Lookdev: Velvet Sheen + Micro-Fur Normal + scalable Skinned Shell Fur (4 layers, live toggleable), async texture decode gate (0 black meshes)
- Lighting & Framing: ACESFilmicToneMapping, 3:1 Golden Afternoon light, unobstructed 3/4 front hero camera
"""
import base64
import os

V4_DIR = "/home/spark/wrong-stack/samples/playground_v4"
V5_DIR = "/home/spark/wrong-stack/samples/playground_v5"
V6_DIR = "/home/spark/wrong-stack/samples/playground_v6"
TEX_DIR = "/home/spark/wrong-stack/samples/playground_v3/textures"
OUT_HTML = "/working_dir/c_04c363a41bb21920/artifacts/file_generation/ttl=63d/output/playground_dachshund_and_owl_v6.html"

def b64_file(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")

slide_b64 = b64_file(os.path.join(V4_DIR, "slide_v4.glb"))
dog_b64 = b64_file(os.path.join(V6_DIR, "dachshund_v8_rigged.glb"))
owl_b64 = b64_file(os.path.join(V6_DIR, "owl_v2_rigged.glb"))
curb_b64 = b64_file(os.path.join(V5_DIR, "sandpit_curb.glb"))
bench_b64 = b64_file(os.path.join(V5_DIR, "park_bench.glb"))
beech_b64 = b64_file(os.path.join(V5_DIR, "trees_beech/european_beech.glb"))
birch_b64 = b64_file(os.path.join(V5_DIR, "trees_birch/silver_birch.glb"))

tex_names = [
    "wood_albedo", "wood_normal", "wood_roughness",
    "grass_albedo", "grass_normal", "grass_roughness",
    "sand_albedo", "sand_normal", "sand_roughness",
    "fur_albedo", "fur_normal", "fur_roughness",
]
tex_b64 = {}
for name in tex_names:
    p = os.path.join(TEX_DIR, f"{name}.jpg")
    tex_b64[name] = ("data:image/jpeg;base64," + b64_file(p)) if os.path.exists(p) else ""

html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>아기 닥스훈트 & 아기 부엉이 놀이터 v6 — 3D Craft Pipeline v2.1</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 100%; height: 100%; overflow: hidden; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #cfe4f5; color: #1e293b; }}
  #canvas-wrap {{ position: relative; width: 100%; height: 100%; }}
  canvas {{ display: block; width: 100%; height: 100%; cursor: grab; }}
  canvas:active {{ cursor: grabbing; }}

  .hud-top {{
    position: absolute; top: 14px; left: 14px; right: 14px;
    display: flex; justify-content: space-between; align-items: flex-start; gap: 10px;
    pointer-events: none; flex-wrap: wrap;
  }}
  .card {{
    pointer-events: auto;
    background: rgba(15, 23, 42, 0.72);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 14px;
    padding: 10px 14px;
    color: #f8fafc;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.22);
  }}
  .title-row {{ display: flex; align-items: center; gap: 8px; font-size: 14px; font-weight: 700; letter-spacing: -0.01em; }}
  .dot {{ width: 9px; height: 9px; border-radius: 50%; background: #f59e0b; box-shadow: 0 0 8px #f59e0b; }}
  .subtitle {{ font-size: 11px; color: #cbd5e1; margin-top: 3px; }}
  .status-pill {{ display: flex; align-items: center; gap: 8px; font-size: 12px; font-weight: 600; }}
  .badge {{
    background: rgba(245, 158, 11, 0.22); color: #fcd34d;
    border: 1px solid rgba(252, 211, 77, 0.35);
    padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700;
  }}

  .hud-bottom {{
    position: absolute; bottom: 16px; left: 50%; transform: translateX(-50%);
    max-width: calc(100% - 24px);
    display: flex; align-items: center; gap: 8px; flex-wrap: wrap; justify-content: center;
    background: rgba(15, 23, 42, 0.78);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 16px;
    padding: 8px 12px;
    box-shadow: 0 12px 32px rgba(15, 23, 42, 0.28);
  }}
  .btn {{
    appearance: none; border: 1px solid rgba(255,255,255,0.16);
    background: rgba(255,255,255,0.08); color: #f1f5f9;
    padding: 6px 11px; border-radius: 10px; font-size: 12px; font-weight: 600;
    cursor: pointer; transition: all 0.15s ease; white-space: nowrap;
  }}
  .btn:hover {{ background: rgba(255,255,255,0.18); }}
  .btn.active {{
    background: #d95b38; border-color: #f28466; color: #ffffff;
    box-shadow: 0 2px 10px rgba(217, 91, 56, 0.45);
  }}
  .sep {{ width: 1px; height: 22px; background: rgba(255,255,255,0.18); margin: 0 2px; }}
  .speed-box {{ display: flex; align-items: center; gap: 6px; color: #e2e8f0; font-size: 11px; font-weight: 600; padding: 0 4px; }}
  input[type=range] {{ width: 72px; accent-color: #d95b38; cursor: pointer; }}
  .hint {{
    position: absolute; bottom: 72px; left: 50%; transform: translateX(-50%);
    font-size: 11px; color: rgba(248, 250, 252, 0.92);
    background: rgba(15, 23, 42, 0.55); padding: 4px 10px; border-radius: 999px;
    pointer-events: none; white-space: nowrap;
  }}
</style>
</head>
<body>
<div id="canvas-wrap">
  <div class="hud-top">
    <div class="card">
      <div class="title-row"><span class="dot"></span>아기 닥스훈트 &amp; 아기 부엉이 v6 (v2.1 관절-토폴로지 대조)</div>
      <div class="subtitle">닥스훈트 21본(개구 턱·혀) vs 부엉이 15본(개구 부리·분리 날개) · BoneDry CoR · Rootcause 활엽수</div>
    </div>
    <div class="card status-pill">
      <span class="badge" id="phase-badge">준비 중</span>
      <span id="phase-text">텍스처 및 에셋 디코딩…</span>
    </div>
  </div>

  <div class="hint">드래그 회전 · 휠 줌 · 털 셸(4/0) 및 클레이 점검 토글</div>

  <div class="hud-bottom">
    <button id="btn-play" class="btn active">일시정지</button>
    <div class="speed-box">
      <span>속도</span>
      <input id="speed-slider" type="range" min="0.25" max="2.0" step="0.05" value="1.0" />
      <span id="speed-val">1.00×</span>
    </div>
    <span class="sep"></span>
    <button class="btn cam-btn active" data-cam="hero">히어로 3/4</button>
    <button class="btn cam-btn" data-cam="follow">팔로우 캠</button>
    <button class="btn cam-btn" data-cam="closeup">닥스훈트 클로즈업</button>
    <button class="btn cam-btn" data-cam="owl">부엉이 클로즈업</button>
    <button class="btn cam-btn" data-cam="front">미끄럼틀 정면</button>
    <span class="sep"></span>
    <button id="btn-fur" class="btn active">털 셸: 4겹</button>
    <button id="btn-clay" class="btn">클레이 점검</button>
  </div>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function() {{
  const ASSETS_B64 = {{
    slide: "{slide_b64}",
    dog: "{dog_b64}",
    owl: "{owl_b64}",
    curb: "{curb_b64}",
    bench: "{bench_b64}",
    beech: "{beech_b64}",
    birch: "{birch_b64}"
  }};

  const TEX_DATA = {{
    wood_albedo: "{tex_b64['wood_albedo']}",
    wood_normal: "{tex_b64['wood_normal']}",
    wood_roughness: "{tex_b64['wood_roughness']}",
    grass_albedo: "{tex_b64['grass_albedo']}",
    grass_normal: "{tex_b64['grass_normal']}",
    grass_roughness: "{tex_b64['grass_roughness']}",
    sand_albedo: "{tex_b64['sand_albedo']}",
    sand_normal: "{tex_b64['sand_normal']}",
    sand_roughness: "{tex_b64['sand_roughness']}",
    fur_albedo: "{tex_b64['fur_albedo']}",
    fur_normal: "{tex_b64['fur_normal']}",
    fur_roughness: "{tex_b64['fur_roughness']}"
  }};

  // --- Async Texture Decode Gate (Stage 4: zero black textured meshes) ---
  function loadTextureAsync(src, isSRGB, repeatX, repeatY) {{
    return new Promise((resolve) => {{
      if (!src) return resolve(null);
      const img = new Image();
      img.onload = () => {{
        const tex = new THREE.Texture(img);
        tex.wrapS = THREE.RepeatWrapping;
        tex.wrapT = THREE.RepeatWrapping;
        if (repeatX && repeatY) tex.repeat.set(repeatX, repeatY);
        tex.encoding = isSRGB ? THREE.sRGBEncoding : THREE.LinearEncoding;
        tex.anisotropy = 4;
        tex.needsUpdate = true;
        resolve(tex);
      }};
      img.onerror = () => resolve(null);
      img.src = src;
    }});
  }}

  function decodeEmbeddedImage(bytes, mimeType, isSRGB) {{
    return new Promise((resolve) => {{
      const blob = new Blob([bytes], {{ type: mimeType || 'image/png' }});
      const url = URL.createObjectURL(blob);
      const img = new Image();
      img.onload = () => {{
        const tex = new THREE.Texture(img);
        tex.flipY = false;
        tex.encoding = isSRGB ? THREE.sRGBEncoding : THREE.LinearEncoding;
        tex.anisotropy = 4;
        tex.needsUpdate = true;
        URL.revokeObjectURL(url);
        resolve(tex);
      }};
      img.onerror = () => {{ URL.revokeObjectURL(url); resolve(null); }};
      img.src = url;
    }});
  }}

  // --- Full GLB v2 Parser (static + skinned + embedded PNG images) ---
  async function parseGLB(b64) {{
    const binStr = atob(b64);
    const bytes = new Uint8Array(binStr.length);
    for (let i = 0; i < binStr.length; i++) bytes[i] = binStr.charCodeAt(i);
    const dv = new DataView(bytes.buffer);
    const jsonLen = dv.getUint32(12, true);
    const jsonText = new TextDecoder().decode(bytes.subarray(20, 20 + jsonLen));
    const gltf = JSON.parse(jsonText);
    const binStart = 20 + jsonLen + 8;
    const binBuf = bytes.buffer.slice(binStart);

    function readAccessor(accIdx) {{
      const acc = gltf.accessors[accIdx];
      const bv = gltf.bufferViews[acc.bufferView];
      const offset = (bv.byteOffset || 0) + (acc.byteOffset || 0);
      const compCount = {{ SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }}[acc.type];
      const total = acc.count * compCount;
      let arr;
      if (acc.componentType === 5126) arr = new Float32Array(binBuf, offset, total);
      else if (acc.componentType === 5125) arr = new Uint32Array(binBuf, offset, total);
      else if (acc.componentType === 5123) arr = new Uint16Array(binBuf, offset, total);
      else if (acc.componentType === 5121) arr = new Uint8Array(binBuf, offset, total);
      else arr = new Float32Array(binBuf, offset, total);
      return {{ array: new arr.constructor(arr), itemSize: compCount, count: acc.count }};
    }}

    // Decode embedded images if present
    const decodedImages = [];
    if (gltf.images && gltf.images.length) {{
      for (let i = 0; i < gltf.images.length; i++) {{
        const imgDef = gltf.images[i];
        const bv = gltf.bufferViews[imgDef.bufferView];
        const slice = new Uint8Array(binBuf, bv.byteOffset || 0, bv.byteLength);
        const tex = await decodeEmbeddedImage(slice, imgDef.mimeType, true);
        decodedImages.push(tex);
      }}
    }}

    const textures = (gltf.textures || []).map(t => decodedImages[t.source] || null);
    const materials = (gltf.materials || []).map(m => ({{
      name: m.name || '',
      pbr: m.pbrMetallicRoughness || {{}},
      alphaMode: m.alphaMode || 'OPAQUE',
      doubleSided: !!m.doubleSided,
      baseColorTex: (m.pbrMetallicRoughness && m.pbrMetallicRoughness.baseColorTexture)
        ? textures[m.pbrMetallicRoughness.baseColorTexture.index] : null
    }}));

    const parts = [];
    for (const node of (gltf.nodes || [])) {{
      if (node.mesh === undefined) continue;
      const meshDef = gltf.meshes[node.mesh];
      const trs = new THREE.Matrix4();
      const pos = node.translation ? new THREE.Vector3(...node.translation) : new THREE.Vector3();
      const quat = node.rotation ? new THREE.Quaternion(...node.rotation) : new THREE.Quaternion();
      const scl = node.scale ? new THREE.Vector3(...node.scale) : new THREE.Vector3(1, 1, 1);
      trs.compose(pos, quat, scl);
      const hasTRS = !!(node.translation || node.rotation || node.scale);

      for (let pi = 0; pi < meshDef.primitives.length; pi++) {{
        const prim = meshDef.primitives[pi];
        const geo = new THREE.BufferGeometry();
        const pAcc = readAccessor(prim.attributes.POSITION);
        geo.setAttribute('position', new THREE.BufferAttribute(pAcc.array, 3));
        if (prim.attributes.NORMAL !== undefined) {{
          const nAcc = readAccessor(prim.attributes.NORMAL);
          geo.setAttribute('normal', new THREE.BufferAttribute(nAcc.array, 3));
        }}
        if (prim.attributes.TEXCOORD_0 !== undefined) {{
          const uvAcc = readAccessor(prim.attributes.TEXCOORD_0);
          geo.setAttribute('uv', new THREE.BufferAttribute(uvAcc.array, 2));
        }}
        if (prim.attributes.JOINTS_0 !== undefined && prim.attributes.WEIGHTS_0 !== undefined) {{
          const jAcc = readAccessor(prim.attributes.JOINTS_0);
          const wAcc = readAccessor(prim.attributes.WEIGHTS_0);
          geo.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(new Uint16Array(jAcc.array), 4));
          geo.setAttribute('skinWeight', new THREE.Float32BufferAttribute(wAcc.array, 4));
        }}
        if (prim.indices !== undefined) {{
          const iAcc = readAccessor(prim.indices);
          geo.setIndex(new THREE.BufferAttribute(iAcc.array, 1));
        }}
        if (hasTRS && node.skin === undefined) geo.applyMatrix4(trs);
        if (!geo.attributes.normal) geo.computeVertexNormals();
        geo.computeBoundingBox();
        parts.push({{
          name: node.name || meshDef.name || ('part_' + pi),
          primIndex: pi,
          geometry: geo,
          materialInfo: prim.material !== undefined ? materials[prim.material] : null,
          skinIndex: node.skin
        }});
      }}
    }}

    return {{ gltf, parts, materials, readAccessor }};
  }}

  // --- Build Hierarchical 19-Bone Skeleton for BoneDry Dachshund ---
  const DACHSHUND_PARENTS = {{
    root: null,
    pelvis: 'root',
    spine_1: 'pelvis',
    spine_2: 'spine_1',
    chest: 'spine_2',
    neck: 'chest',
    head: 'neck',
    jaw: 'head',
    tongue: 'jaw',
    ear_l: 'head',
    ear_r: 'head',
    tail_1: 'pelvis',
    tail_2: 'tail_1',
    leg_fl_upper: 'chest',
    leg_fl_lower: 'leg_fl_upper',
    leg_fr_upper: 'chest',
    leg_fr_lower: 'leg_fr_upper',
    leg_bl_upper: 'pelvis',
    leg_bl_lower: 'leg_bl_upper',
    leg_br_upper: 'pelvis',
    leg_br_lower: 'leg_br_upper'
  }};

  const OWL_PARENTS = {{
    root: null,
    pelvis: 'root',
    torso: 'pelvis',
    neck: 'torso',
    head: 'neck',
    beak_lower: 'head',
    tuft_l: 'head',
    tuft_r: 'head',
    wing_l_upper: 'torso',
    wing_l_lower: 'wing_l_upper',
    wing_r_upper: 'torso',
    wing_r_lower: 'wing_r_upper',
    tail: 'pelvis',
    leg_l: 'pelvis',
    leg_r: 'pelvis'
  }};

  function buildRigSkeleton(parsed, parentMap) {{
    const gltf = parsed.gltf;
    const skDef = gltf.skins[0];
    const jointNodes = skDef.joints;
    const worldPos = {{}};
    const bonesByName = {{}};
    const bonesList = [];

    for (const nodeIdx of jointNodes) {{
      const n = gltf.nodes[nodeIdx];
      const t = n.translation || [0, 0, 0];
      worldPos[n.name] = new THREE.Vector3(t[0], t[1], t[2]);
      const b = new THREE.Bone();
      b.name = n.name;
      bonesByName[n.name] = b;
      bonesList.push(b);
    }}

    for (const b of bonesList) {{
      const pName = parentMap[b.name];
      if (pName && bonesByName[pName]) {{
        bonesByName[pName].add(b);
        b.position.copy(worldPos[b.name]).sub(worldPos[pName]);
      }} else {{
        b.position.copy(worldPos[b.name]);
      }}
    }}

    // Read exact inverseBindMatrices from GLB
    const ibmAcc = parsed.readAccessor(skDef.inverseBindMatrices);
    const invMatrices = [];
    for (let i = 0; i < bonesList.length; i++) {{
      const m = new THREE.Matrix4();
      m.fromArray(ibmAcc.array, i * 16);
      invMatrices.push(m);
    }}

    bonesByName.root.updateMatrixWorld(true);
    const skeleton = new THREE.Skeleton(bonesList, invMatrices);
    return {{ skeleton, bones: bonesByName, rootBone: bonesByName.root }};
  }}

  // --- Baby Dachshund Chestnut & Cream-Tan Coat Vertex Painting ---
  function paintDachshundCoat(geo) {{
    const pos = geo.attributes.position;
    const nrm = geo.attributes.normal;
    const colors = new Float32Array(pos.count * 3);
    const cChestnut = new THREE.Color(0x683016);
    const cDarkEar = new THREE.Color(0x421c0c);
    const cCreamTan = new THREE.Color(0xd29860);
    const cNose = new THREE.Color(0x1e1410);
    const tmp = new THREE.Color();

    for (let i = 0; i < pos.count; i++) {{
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const ax = Math.abs(x);
      const ny = nrm ? nrm.getY(i) : 0;

      // Base chestnut coat
      tmp.copy(cChestnut);

      // Deeper mahogany along spine & large drooping ears
      if (ax > 0.10 && z > 0.08 && z < 0.28 && y < 0.34) {{
        const earT = Math.min(1, (ax - 0.10) / 0.05);
        tmp.lerp(cDarkEar, earT * 0.65);
      }}
      if (y > 0.20 && z < 0.10 && ny > 0.3) {{
        tmp.lerp(cDarkEar, 0.25);
      }}

      // Classic Dachshund warm cream-tan points:
      // 1) Eyebrow dots above orbital sockets
      const dBrow = Math.hypot(ax - 0.046, (y - 0.322) * 1.15, (z - 0.260) * 1.15);
      if (dBrow < 0.036) tmp.lerp(cCreamTan, Math.max(0, 1 - dBrow / 0.036) * 0.92);

      // 2) Lower muzzle, cheeks & warm chest/belly underside
      if (z > 0.20 && y < 0.268 && ax < 0.085) {{
        const muzzleT = Math.min(1, Math.max(0, (0.268 - y) / 0.055));
        tmp.lerp(cCreamTan, muzzleT * 0.85);
      }}
      if (y < 0.125 && z > -0.22 && z < 0.24) {{
        const bellyT = Math.min(1, Math.max(0, (0.125 - y) / 0.065));
        tmp.lerp(cCreamTan, bellyT * 0.82);
      }}
      // Chest tan V-patch
      if (z > 0.16 && y > 0.08 && y < 0.21 && ax < 0.078) {{
        const chestT = (1 - ax / 0.078) * Math.min(1, (z - 0.16) / 0.06);
        tmp.lerp(cCreamTan, chestT * 0.78);
      }}
      // 3) Stubby tan paws
      if (y < 0.055) {{
        tmp.lerp(cCreamTan, Math.min(1, (0.055 - y) / 0.035) * 0.90);
      }}
      // 4) Glossy dark button nose tip (updated for v8 lifted upper snout)
      const dNose = Math.hypot(x, (y - 0.274) * 1.15, (z - 0.374) * 1.0);
      if (dNose < 0.030) {{
        tmp.lerp(cNose, Math.min(1, (0.030 - dNose) / 0.012));
      }}
      // 5) Warm dark-rose carved oral cavity interior
      if (z > 0.242 && z < 0.360 && y > 0.214 && y < 0.256 && ax < 0.042) {{
        const cavityT = Math.min(1, (0.042 - ax) / 0.018);
        tmp.lerp(new THREE.Color(0x6e2830), cavityT * 0.90);
      }}

      colors[i * 3] = tmp.r;
      colors[i * 3 + 1] = tmp.g;
      colors[i * 3 + 2] = tmp.b;
    }}
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  }}


  // --- Baby Park Owl Tawny-Cream Feather & Beak Vertex Painting ---
  function paintOwlFeathers(geo) {{
    const pos = geo.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    const cTawny = new THREE.Color(0x6e472a);
    const cDarkWing = new THREE.Color(0x3c2313);
    const cCream = new THREE.Color(0xe2cda8);
    const cBeak = new THREE.Color(0xd89b3c);
    const cFoot = new THREE.Color(0xc9964c);
    const cMouth = new THREE.Color(0x6e2830);
    const tmp = new THREE.Color();

    for (let i = 0; i < pos.count; i++) {{
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const ax = Math.abs(x);
      tmp.copy(cTawny);

      // Creamy speckled front belly & heart-shaped facial disc
      if (z > 0.025 && y > 0.045 && y < 0.225 && ax < 0.068) {{
        const bellyT = (1 - ax / 0.068) * Math.min(1, (z - 0.025) / 0.045);
        tmp.lerp(cCream, bellyT * 0.88);
        // Subtle owl chest feather speckles
        const sp = Math.sin(x * 110.0) * Math.cos(y * 125.0);
        if (sp > 0.55) tmp.lerp(cTawny, 0.42);
      }}
      // Light cream facial disc around eyes
      const dDisc = Math.hypot(ax - 0.044, (y - 0.265) * 1.1, (z - 0.075) * 1.2);
      if (dDisc < 0.056 && z > 0.045) {{
        tmp.lerp(cCream, Math.max(0, 1 - dDisc / 0.056) * 0.82);
      }}
      // Darker mahogany wing tips, ear tufts & tail feathers
      if (ax > 0.13) tmp.lerp(cDarkWing, Math.min(1, (ax - 0.13) / 0.09) * 0.72);
      if (y > 0.315) tmp.lerp(cDarkWing, Math.min(1, (y - 0.315) / 0.045) * 0.80);
      if (z < -0.075) tmp.lerp(cDarkWing, Math.min(1, (-0.075 - z) / 0.06) * 0.65);

      // Golden ochre perching feet/talons
      if (y < 0.045) tmp.lerp(cFoot, Math.min(1, (0.045 - y) / 0.025));

      // Warm golden-ochre hooked beak (upper & lower)
      if (z > 0.088 && y > 0.205 && y < 0.268 && ax < 0.026) {{
        tmp.copy(cBeak);
        // Dark rose oral interior between upper & lower beak
        if (y > 0.224 && y < 0.244 && z < 0.128) tmp.lerp(cMouth, 0.85);
      }}

      colors[i * 3] = tmp.r;
      colors[i * 3 + 1] = tmp.g;
      colors[i * 3 + 2] = tmp.b;
    }}
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  }}

  function paintOwlEye(geo, eyeCenterX) {{
    const pos = geo.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    const cAmber = new THREE.Color(0xe5961c);
    const cPupil = new THREE.Color(0x14100e);
    const cRim = new THREE.Color(0x4a2a0a);
    const tmp = new THREE.Color();
    for (let i = 0; i < pos.count; i++) {{
      const dx = pos.getX(i) - eyeCenterX;
      const dy = pos.getY(i) - 0.268;
      const dz = pos.getZ(i) - 0.082;
      const rFront = Math.hypot(dx, dy);
      if (dz > 0.010 && rFront < 0.0125) tmp.copy(cPupil);
      else if (dz > 0.002 && rFront < 0.021) tmp.copy(cAmber);
      else tmp.copy(cRim);
      colors[i * 3] = tmp.r; colors[i * 3 + 1] = tmp.g; colors[i * 3 + 2] = tmp.b;
    }}
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  }}

  // --- Shell Fur Material Factory (Skinned + Alpha-Discard Micro-Strands) ---
  function createShellFurMaterial(layerIdx, totalLayers, furNormal) {{
    const frac = (layerIdx + 1) / totalLayers;
    const mat = new THREE.MeshStandardMaterial({{
      vertexColors: true,
      roughness: 0.74,
      metalness: 0.0,
      skinning: true,
      side: THREE.FrontSide,
      normalMap: furNormal || null,
      normalScale: new THREE.Vector2(0.45, 0.45)
    }});
    mat.onBeforeCompile = (shader) => {{
      shader.uniforms.uShellOffset = {{ value: frac * 0.0062 }};
      shader.uniforms.uShellFrac = {{ value: frac }};
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', `
          #include <common>
          uniform float uShellOffset;
          varying vec3 vObjPos;
        `)
        .replace('#include <begin_vertex>', `
          #include <begin_vertex>
          vObjPos = position;
          // Suppress shell extrusion on nose tip, orbital eye rims, and mouth interior
          float noseMask = smoothstep(0.030, 0.050, length(position - vec3(0.0, 0.274, 0.374)));
          float eyeLMask = smoothstep(0.028, 0.042, length(position - vec3(-0.052, 0.295, 0.278)));
          float eyeRMask = smoothstep(0.028, 0.042, length(position - vec3( 0.052, 0.295, 0.278)));
          float mouthMask = smoothstep(0.032, 0.052, length(position - vec3(0.0, 0.236, 0.312)));
          float furMask = noseMask * eyeLMask * eyeRMask * mouthMask;
          transformed += normal * (uShellOffset * furMask);
        `);
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', `
          #include <common>
          uniform float uShellFrac;
          varying vec3 vObjPos;
          float hash31(vec3 p) {{
            p = fract(p * 0.1031);
            p += dot(p, p.yzx + 33.33);
            return fract((p.x + p.y) * p.z);
          }}
        `)
        .replace('#include <clipping_planes_fragment>', `
          #include <clipping_planes_fragment>
          // Procedural fine fur strand density tapering smoothly toward outer shell tip
          vec3 furCell = floor(vObjPos * 260.0);
          float strandH = hash31(furCell);
          float noseKeep = smoothstep(0.030, 0.048, length(vObjPos - vec3(0.0, 0.274, 0.374))) * smoothstep(0.028, 0.040, length(vObjPos - vec3(-0.052, 0.295, 0.278))) * smoothstep(0.028, 0.040, length(vObjPos - vec3(0.052, 0.295, 0.278)));
          if (noseKeep < 0.5 || strandH < uShellFrac * 0.78) discard;
        `)
        .replace('#include <dithering_fragment>', `
          // Slight tip brightening for sunlit puppy fuzz
          gl_FragColor.rgb *= mix(0.94, 1.07, uShellFrac);
          #include <dithering_fragment>
        `);
    }};
    return mat;
  }}

  // --- Terrain Height Function (Central Flat Play Zone + Rolling Park Perimeter) ---
  function getTerrainY(x, z) {{
    const dx = x, dz = z + 1.0;
    const r = Math.hypot(dx, dz);
    if (r < 4.8) return 0.0;
    const t = Math.min(1.0, (r - 4.8) / 14.0);
    const s = t * t * (3.0 - 2.0 * t);
    const hill = 0.55 * Math.sin(x * 0.16 + 0.8) * Math.cos(z * 0.14 - 0.5)
               + 0.40 * Math.sin(x * 0.09 - z * 0.11)
               + 0.75 * s;
    return Math.max(0.0, s * (0.45 + hill));
  }}

  async function init() {{
    const wrap = document.getElementById('canvas-wrap');
    const renderer = new THREE.WebGLRenderer({{ antialias: true, powerPreference: 'high-performance' }});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(wrap.clientWidth, wrap.clientHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputEncoding = THREE.sRGBEncoding;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 0.90;
    wrap.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xcfe4f5);
    scene.fog = new THREE.FogExp2(0xdce9f2, 0.017);

    // Soft afternoon sky dome
    const skyGeo = new THREE.SphereGeometry(65, 24, 16);
    const skyMat = new THREE.ShaderMaterial({{
      side: THREE.BackSide,
      depthWrite: false,
      uniforms: {{
        uTop: {{ value: new THREE.Color(0x8ec0e8) }},
        uMid: {{ value: new THREE.Color(0xd5e7f5) }},
        uBot: {{ value: new THREE.Color(0xf6ebd6) }}
      }},
      vertexShader: `varying vec3 vW; void main(){{ vW = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }}`,
      fragmentShader: `uniform vec3 uTop, uMid, uBot; varying vec3 vW; void main(){{ float h = normalize(vW).y; vec3 col = mix(uBot, uMid, smoothstep(-0.05, 0.22, h)); col = mix(col, uTop, smoothstep(0.22, 0.78, h)); gl_FragColor = vec4(col, 1.0); }}`
    }});
    scene.add(new THREE.Mesh(skyGeo, skyMat));

    // Stage 5: 3:1 Golden Afternoon Pixar Lighting
    const hemi = new THREE.HemisphereLight(0xc2dff8, 0x727e58, 0.56);
    scene.add(hemi);

    const sun = new THREE.DirectionalLight(0xfff1d6, 1.32);
    sun.position.set(7.5, 11.0, -6.5);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.camera.near = 1.0;
    sun.shadow.camera.far = 32.0;
    sun.shadow.camera.left = -9.5;
    sun.shadow.camera.right = 9.5;
    sun.shadow.camera.top = 9.5;
    sun.shadow.camera.bottom = -9.5;
    sun.shadow.bias = -0.0005;
    scene.add(sun);

    const rim = new THREE.DirectionalLight(0xffe6bc, 0.34);
    rim.position.set(-6.0, 5.5, 7.0);
    scene.add(rim);

    // --- Stage 4 Async Texture & Asset Decode Gate (wait BEFORE first render!) ---
    const [
      woodAlbedo, woodNormal, woodRough,
      grassAlbedo, grassNormal, grassRough,
      sandAlbedo, sandNormal, sandRough,
      furAlbedo, furNormal, furRough,
      slideParsed, dogParsed, owlParsed, curbParsed, benchParsed, beechParsed, birchParsed
    ] = await Promise.all([
      loadTextureAsync(TEX_DATA.wood_albedo, true, 2, 2),
      loadTextureAsync(TEX_DATA.wood_normal, false, 2, 2),
      loadTextureAsync(TEX_DATA.wood_roughness, false, 2, 2),
      loadTextureAsync(TEX_DATA.grass_albedo, true, 16, 16),
      loadTextureAsync(TEX_DATA.grass_normal, false, 16, 16),
      loadTextureAsync(TEX_DATA.grass_roughness, false, 16, 16),
      loadTextureAsync(TEX_DATA.sand_albedo, true, 4, 5),
      loadTextureAsync(TEX_DATA.sand_normal, false, 4, 5),
      loadTextureAsync(TEX_DATA.sand_roughness, false, 4, 5),
      loadTextureAsync(TEX_DATA.fur_albedo, true, 5, 5),
      loadTextureAsync(TEX_DATA.fur_normal, false, 6, 6),
      loadTextureAsync(TEX_DATA.fur_roughness, false, 6, 6),
      parseGLB(ASSETS_B64.slide),
      parseGLB(ASSETS_B64.dog),
      parseGLB(ASSETS_B64.owl),
      parseGLB(ASSETS_B64.curb),
      parseGLB(ASSETS_B64.bench),
      parseGLB(ASSETS_B64.beech),
      parseGLB(ASSETS_B64.birch)
    ]);

    const clayMat = new THREE.MeshStandardMaterial({{ color: 0xcbd2da, roughness: 0.65, metalness: 0.0 }});
    const claySkinnedMat = new THREE.MeshStandardMaterial({{ color: 0xcbd2da, roughness: 0.65, metalness: 0.0, skinning: true }});
    const pbrPairs = [];

    function registerMat(mesh, pbrMat, isSkinned) {{
      pbrPairs.push({{ mesh, pbrMat, clay: isSkinned ? claySkinnedMat : clayMat }});
    }}

    // --- Tier C: Rolling Multi-Layer Park Ground (breaks flat single-tile look) ---
    const groundGeo = new THREE.PlaneGeometry(52, 52, 96, 96);
    groundGeo.rotateX(-Math.PI / 2);
    const gPos = groundGeo.attributes.position;
    const gCol = new Float32Array(gPos.count * 3);
    const cGrassLight = new THREE.Color(0x90ab72);
    const cGrassOlive = new THREE.Color(0x6e8855);
    const cDirtEdge = new THREE.Color(0xa69473);
    const cTmp = new THREE.Color();

    for (let i = 0; i < gPos.count; i++) {{
      const x = gPos.getX(i), z = gPos.getZ(i);
      const y = getTerrainY(x, z);
      gPos.setY(i, y);

      // Low-frequency world-space color variation (eliminates tile repetition)
      const n1 = 0.5 + 0.5 * Math.sin(x * 0.27 + z * 0.19) * Math.cos(x * 0.14 - z * 0.31);
      cTmp.copy(cGrassLight).lerp(cGrassOlive, n1 * 0.72);

      // Warm dirt/worn path transition around the sandpit curb
      const inCurbDist = Math.max(Math.abs(x) - 2.65, Math.abs(z + 1.0) - 3.55);
      if (inCurbDist > -0.1 && inCurbDist < 1.35) {{
        const dirtT = 1.0 - Math.abs(inCurbDist - 0.32) / 1.05;
        if (dirtT > 0) cTmp.lerp(cDirtEdge, Math.min(0.62, dirtT * 0.62));
      }}
      // Subtle AO under slide tower
      const dSlide = Math.hypot(x, z + 0.2);
      if (dSlide < 2.1) cTmp.multiplyScalar(0.84 + 0.16 * (dSlide / 2.1));

      gCol[i * 3] = cTmp.r;
      gCol[i * 3 + 1] = cTmp.g;
      gCol[i * 3 + 2] = cTmp.b;
    }}
    groundGeo.setAttribute('color', new THREE.BufferAttribute(gCol, 3));
    groundGeo.computeVertexNormals();

    const groundMat = new THREE.MeshStandardMaterial({{
      color: 0xffffff,
      vertexColors: true,
      map: grassAlbedo,
      normalMap: grassNormal,
      normalScale: new THREE.Vector2(0.45, 0.45),
      roughnessMap: grassRough,
      roughness: 0.84,
      metalness: 0.0
    }});
    const groundMesh = new THREE.Mesh(groundGeo, groundMat);
    groundMesh.receiveShadow = true;
    scene.add(groundMesh);
    registerMat(groundMesh, groundMat, false);

    // --- Tier B: Sculpted Sandpit Interior (subtle 3.5cm landing depression under chute exit) ---
    const sandGeo = new THREE.PlaneGeometry(4.92, 6.72, 48, 64);
    sandGeo.rotateX(-Math.PI / 2);
    const sPos = sandGeo.attributes.position;
    for (let i = 0; i < sPos.count; i++) {{
      const sx = sPos.getX(i), sz = sPos.getZ(i);
      const wz = sz - 1.0;
      // Soft landing scoop right below chute runout (0, -3.25) + gentle natural ripples
      const dLand = Math.hypot(sx * 1.1, wz + 3.25);
      const scoop = dLand < 1.15 ? -0.028 * Math.pow(Math.cos((dLand / 1.15) * Math.PI * 0.5), 2) : 0.0;
      const ripple = 0.003 * Math.sin(sx * 3.8 + wz * 2.7) * Math.cos(sx * 2.5 - wz * 3.1);
      sPos.setY(i, 0.056 + scoop + ripple);
    }}
    sandGeo.computeVertexNormals();
    const sandMat = new THREE.MeshStandardMaterial({{
      color: 0xe6d2ab,
      map: sandAlbedo,
      normalMap: sandNormal,
      normalScale: new THREE.Vector2(0.55, 0.55),
      roughnessMap: sandRough,
      roughness: 0.82,
      metalness: 0.0
    }});
    const sandMesh = new THREE.Mesh(sandGeo, sandMat);
    sandMesh.position.set(0, 0, -1.0);
    sandMesh.receiveShadow = true;
    scene.add(sandMesh);
    registerMat(sandMesh, sandMat, false);

    // --- Tier B: Sandpit Beveled Timber Curb (sandpit_curb.glb) ---
    const timberCurbMat = new THREE.MeshStandardMaterial({{
      color: 0xd6b08a,
      map: woodAlbedo,
      normalMap: woodNormal,
      normalScale: new THREE.Vector2(0.65, 0.65),
      roughnessMap: woodRough,
      roughness: 0.74,
      metalness: 0.0
    }});
    for (const p of curbParsed.parts) {{
      const m = new THREE.Mesh(p.geometry, timberCurbMat);
      m.position.set(0, 0, -1.0);
      m.castShadow = true;
      m.receiveShadow = true;
      scene.add(m);
      registerMat(m, timberCurbMat, false);
    }}

    // --- Tier B: Park Bench (park_bench.glb) beside sandpit facing the slide ---
    const benchIronMat = new THREE.MeshStandardMaterial({{
      color: 0x3b444f, roughness: 0.42, metalness: 0.55
    }});
    const benchWoodMat = new THREE.MeshStandardMaterial({{
      color: 0xd8a878,
      map: woodAlbedo,
      normalMap: woodNormal,
      normalScale: new THREE.Vector2(0.55, 0.55),
      roughnessMap: woodRough,
      roughness: 0.68,
      metalness: 0.0
    }});
    const benchGroup = new THREE.Group();
    for (const p of benchParsed.parts) {{
      const isFrame = p.name.includes('frame');
      const mat = isFrame ? benchIronMat : benchWoodMat;
      const m = new THREE.Mesh(p.geometry, mat);
      m.castShadow = true;
      m.receiveShadow = true;
      benchGroup.add(m);
      registerMat(m, mat, false);
    }}
    benchGroup.position.set(3.55, 0.0, -2.15);
    benchGroup.rotation.y = -Math.PI * 0.62;
    scene.add(benchGroup);

    // --- Tier A Hero: Playground Slide (slide_v4.glb) ---
    const slideMats = {{
      tower_structure: new THREE.MeshStandardMaterial({{
        color: 0xdeb68a, map: woodAlbedo, normalMap: woodNormal, normalScale: new THREE.Vector2(0.5, 0.5),
        roughnessMap: woodRough, roughness: 0.70, metalness: 0.0
      }}),
      roof_assembly: new THREE.MeshStandardMaterial({{
        color: 0x3b5c74, roughness: 0.60, metalness: 0.06
      }}),
      ladder_assembly: new THREE.MeshStandardMaterial({{
        color: 0xe6c49a, map: woodAlbedo, normalMap: woodNormal, normalScale: new THREE.Vector2(0.4, 0.4),
        roughnessMap: woodRough, roughness: 0.66, metalness: 0.0
      }}),
      chute_assembly: new THREE.MeshPhysicalMaterial({{
        color: 0xc64424, roughness: 0.36, metalness: 0.0, clearcoat: 0.16, clearcoatRoughness: 0.32
      }})
    }};
    for (const p of slideParsed.parts) {{
      const mat = slideMats[p.name] || slideMats.tower_structure;
      const m = new THREE.Mesh(p.geometry, mat);
      m.castShadow = true;
      m.receiveShadow = true;
      scene.add(m);
      registerMat(m, mat, false);
    }}

    // --- Tier C: Rootcause Botanical Broadleaf Trees (InstancedMesh, 4 draw calls total!) ---
    function addInstancedTreeSpecies(parsed, placements, leafTintHex) {{
      const dummy = new THREE.Object3D();
      for (const p of parsed.parts) {{
        const mi = p.materialInfo;
        const isLeaf = mi && mi.alphaMode === 'MASK';
        const mat = new THREE.MeshStandardMaterial({{
          color: isLeaf ? leafTintHex : 0xffffff,
          map: mi ? mi.baseColorTex : null,
          roughness: isLeaf ? 0.78 : 0.86,
          metalness: 0.0,
          alphaTest: isLeaf ? 0.42 : 0.0,
          side: isLeaf ? THREE.DoubleSide : THREE.FrontSide
        }});
        const inst = new THREE.InstancedMesh(p.geometry, mat, placements.length);
        inst.castShadow = true;
        inst.receiveShadow = true;
        placements.forEach((tr, idx) => {{
          const ty = getTerrainY(tr.x, tr.z) - 0.08;
          dummy.position.set(tr.x, ty, tr.z);
          dummy.rotation.set(0, tr.rot, 0);
          dummy.scale.setScalar(tr.scale);
          dummy.updateMatrix();
          inst.setMatrixAt(idx, dummy.matrix);
        }});
        inst.instanceMatrix.needsUpdate = true;
        scene.add(inst);
        registerMat(inst, mat, false);
      }}
    }}

    // Semicircle park canopy backdrop (keeps front 3/4 establishing view completely open!)
    addInstancedTreeSpecies(beechParsed, [
      {{ x: -5.8, z:  3.2, rot: 0.4, scale: 0.78 }},
      {{ x: -1.8, z:  5.4, rot: 2.1, scale: 0.84 }},
      {{ x:  4.4, z:  4.2, rot: 1.3, scale: 0.80 }},
      {{ x:  7.2, z:  0.8, rot: 3.8, scale: 0.85 }},
      {{ x: -9.0, z: -1.6, rot: 5.0, scale: 0.88 }}
    ], 0xdce4d2);

    addInstancedTreeSpecies(birchParsed, [
      {{ x: -5.4, z:  6.2, rot: 1.1, scale: 0.95 }},
      {{ x:  1.5, z:  7.2, rot: 4.2, scale: 1.05 }},
      {{ x:  6.8, z: -3.2, rot: 2.6, scale: 0.92 }},
      {{ x: -8.2, z: -4.8, rot: 0.7, scale: 0.88 }}
    ], 0xe2e8d6);

    // --- Tier C: 3D InstancedMesh Grass Tufts (420 clusters) & Pebbles (60) ---
    function createGrassTuftGeo() {{
      const geos = [];
      const angles = [0, 1.15, 2.35, 3.6, 4.9];
      const pos = [], nrm = [], idx = [];
      let vOff = 0;
      for (let b = 0; b < angles.length; b++) {{
        const a = angles[b];
        const w = 0.024, h = 0.13 + (b % 2) * 0.045;
        const lean = 0.045 + (b % 3) * 0.015;
        const ca = Math.cos(a), sa = Math.sin(a);
        const px = -sa * w, pz = ca * w;
        const tx = ca * lean, tz = sa * lean;
        pos.push(
          -px, 0, -pz,
           px, 0,  pz,
          -px * 0.45 + tx * 0.45, h * 0.55, -pz * 0.45 + tz * 0.45,
           px * 0.45 + tx * 0.45, h * 0.55,  pz * 0.45 + tz * 0.45,
           tx, h, tz
        );
        for (let k = 0; k < 5; k++) nrm.push(0, 1, 0);
        idx.push(vOff, vOff+1, vOff+2, vOff+1, vOff+3, vOff+2, vOff+2, vOff+3, vOff+4);
        vOff += 5;
      }}
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
      g.setIndex(idx);
      return g;
    }}

    const tuftGeo = createGrassTuftGeo();
    const tuftMat = new THREE.MeshStandardMaterial({{
      color: 0x5c7d42, roughness: 0.92, metalness: 0.0, side: THREE.DoubleSide
    }});
    const tuftCount = 420;
    const tuftInst = new THREE.InstancedMesh(tuftGeo, tuftMat, tuftCount);
    tuftInst.receiveShadow = true;
    const dummy = new THREE.Object3D();
    let seed = 1337;
    function rand() {{ seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }}
    let placed = 0;
    while (placed < tuftCount) {{
      let tx, tz;
      if (placed < 160) {{
        // Concentrate along sandpit curb exterior edge to ground the curb naturally
        const side = placed % 4;
        const u = rand() * 2 - 1;
        const jitter = 0.14 + rand() * 0.55;
        if (side === 0) {{ tx = u * 2.75; tz = -1.0 + 3.55 + jitter; }}
        else if (side === 1) {{ tx = u * 2.75; tz = -1.0 - 3.55 - jitter; }}
        else if (side === 2) {{ tx = -2.65 - jitter; tz = -1.0 + u * 3.65; }}
        else {{ tx = 2.65 + jitter; tz = -1.0 + u * 3.65; }}
      }} else {{
        const ang = rand() * Math.PI * 2;
        const rad = 4.2 + rand() * 9.5;
        tx = Math.cos(ang) * rad;
        tz = -1.0 + Math.sin(ang) * rad;
        if (Math.abs(tx) < 2.72 && Math.abs(tz + 1.0) < 3.62) continue;
      }}
      const ty = getTerrainY(tx, tz) - 0.01;
      dummy.position.set(tx, ty, tz);
      dummy.rotation.set((rand() - 0.5) * 0.12, rand() * Math.PI * 2, (rand() - 0.5) * 0.12);
      const sc = 0.72 + rand() * 0.75;
      dummy.scale.set(sc, sc * (0.8 + rand() * 0.5), sc);
      dummy.updateMatrix();
      tuftInst.setMatrixAt(placed, dummy.matrix);
      placed++;
    }}
    tuftInst.instanceMatrix.needsUpdate = true;
    scene.add(tuftInst);
    registerMat(tuftInst, tuftMat, false);

    // Smooth river pebbles near curb & bench
    const pebbleGeo = new THREE.DodecahedronGeometry(0.055, 1);
    pebbleGeo.scale(1.25, 0.55, 0.95);
    const pebbleMat = new THREE.MeshStandardMaterial({{ color: 0xa49e94, roughness: 0.78, metalness: 0.0 }});
    const pebbleInst = new THREE.InstancedMesh(pebbleGeo, pebbleMat, 60);
    pebbleInst.receiveShadow = true;
    for (let i = 0; i < 60; i++) {{
      const ang = rand() * Math.PI * 2;
      const rad = 3.2 + rand() * 3.8;
      let px = Math.cos(ang) * rad, pz = -1.0 + Math.sin(ang) * rad;
      if (Math.abs(px) < 2.78 && Math.abs(pz + 1.0) < 3.68) px += (px >= 0 ? 1.4 : -1.4);
      dummy.position.set(px, getTerrainY(px, pz) + 0.012, pz);
      dummy.rotation.set(rand(), rand() * 6.28, rand());
      dummy.scale.setScalar(0.55 + rand() * 0.9);
      dummy.updateMatrix();
      pebbleInst.setMatrixAt(i, dummy.matrix);
    }}
    pebbleInst.instanceMatrix.needsUpdate = true;
    scene.add(pebbleInst);
    registerMat(pebbleInst, pebbleMat, false);

    // --- Tier A Hero #1: Rigged Baby Dachshund v8 (21-bone CoR + Jaw/Tongue + Velvet & Shell Fur) ---
    const {{ skeleton, bones, rootBone }} = buildRigSkeleton(dogParsed, DACHSHUND_PARENTS);
    const dogGroup = new THREE.Group();
    dogGroup.add(rootBone);

    const dogFurBaseMat = new THREE.MeshPhysicalMaterial({{
      vertexColors: true,
      roughness: 0.68,
      metalness: 0.0,
      sheen: new THREE.Color(0xf2cfb0),
      normalMap: furNormal,
      normalScale: new THREE.Vector2(0.32, 0.32),
      roughnessMap: furRough,
      skinning: true
    }});
    const dogEyeMat = new THREE.MeshPhysicalMaterial({{
      color: 0x161210, roughness: 0.08, metalness: 0.0, clearcoat: 1.0, clearcoatRoughness: 0.05, skinning: true
    }});

    const shellMeshes = [];
    for (const p of dogParsed.parts) {{
      if (p.name === 'dachshund_sculpt') {{
        paintDachshundCoat(p.geometry);
        const bodyMesh = new THREE.SkinnedMesh(p.geometry, dogFurBaseMat);
        bodyMesh.bind(skeleton);
        bodyMesh.castShadow = true;
        bodyMesh.receiveShadow = true;
        dogGroup.add(bodyMesh);
        registerMat(bodyMesh, dogFurBaseMat, true);

        // Stage 4: 4-Layer Scalable Skinned Shell Fur (shares the exact 19-bone skeleton!)
        const SHELL_COUNT = 4;
        for (let s = 0; s < SHELL_COUNT; s++) {{
          const sMat = createShellFurMaterial(s, SHELL_COUNT, furNormal);
          const sMesh = new THREE.SkinnedMesh(p.geometry, sMat);
          sMesh.bind(skeleton);
          sMesh.castShadow = false;
          sMesh.receiveShadow = true;
          dogGroup.add(sMesh);
          shellMeshes.push(sMesh);
        }}
      }} else if (p.name === 'dachshund_tongue') {{
        const tongueMat = new THREE.MeshPhysicalMaterial({{
          color: 0xe87684, roughness: 0.24, metalness: 0.0, clearcoat: 0.55, clearcoatRoughness: 0.20, skinning: true
        }});
        const tongueMesh = new THREE.SkinnedMesh(p.geometry, tongueMat);
        tongueMesh.bind(skeleton);
        tongueMesh.castShadow = true;
        dogGroup.add(tongueMesh);
        registerMat(tongueMesh, tongueMat, true);
      }} else {{
        const eyeMesh = new THREE.SkinnedMesh(p.geometry, dogEyeMat);
        eyeMesh.bind(skeleton);
        eyeMesh.castShadow = true;
        dogGroup.add(eyeMesh);
        registerMat(eyeMesh, dogEyeMat, true);
      }}
    }}
    scene.add(dogGroup);

    // --- Tier A Hero #2: Rigged Baby Park Owl v1 (15-bone CoR: Articulated Beak + Separated Wings) ---
    const {{ skeleton: owlSkel, bones: owlBones, rootBone: owlRoot }} = buildRigSkeleton(owlParsed, OWL_PARENTS);
    const owlGroup = new THREE.Group();
    owlGroup.add(owlRoot);

    const owlFeatherMat = new THREE.MeshStandardMaterial({{
      vertexColors: true,
      roughness: 0.76,
      metalness: 0.0,
      skinning: true
    }});
    // Object-space procedural overlapping feather scallop & barring shader (works cleanly without UVs!)
    owlFeatherMat.onBeforeCompile = (sh) => {{
      sh.vertexShader = sh.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec3 vOwlPos;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvOwlPos = position;');
      sh.fragmentShader = sh.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec3 vOwlPos;')
        .replace('#include <color_fragment>', `
          #include <color_fragment>
          // Mask out beak and feet so scallops only appear on plumage
          float isPlumage = smoothstep(0.040, 0.058, vOwlPos.y) * (1.0 - smoothstep(0.082, 0.094, vOwlPos.z) * step(0.205, vOwlPos.y) * step(vOwlPos.y, 0.268) * step(abs(vOwlPos.x), 0.028));
          // Overlapping scalloped feather rows
          float row = vOwlPos.y * 58.0;
          float rowIdx = floor(row);
          float col = vOwlPos.x * 52.0 + vOwlPos.z * 26.0 + mod(rowIdx, 2.0) * 0.5;
          vec2 fuv = vec2(fract(col) - 0.5, fract(row));
          float scallop = smoothstep(0.46, 0.34, length(vec2(fuv.x * 1.15, (fuv.y - 0.22) * 0.95)));
          float edgeRim = smoothstep(0.38, 0.48, length(vec2(fuv.x * 1.15, (fuv.y - 0.22) * 0.95))) * (1.0 - smoothstep(0.48, 0.54, length(vec2(fuv.x * 1.15, (fuv.y - 0.22) * 0.95))));
          float shade = mix(0.86, 1.07, scallop) - edgeRim * 0.14;
          diffuseColor.rgb *= mix(1.0, shade, isPlumage * 0.85);
        `);
    }};
    const owlEyeMat = new THREE.MeshPhysicalMaterial({{
      color: 0xffffff, roughness: 0.06, metalness: 0.0, clearcoat: 1.0, clearcoatRoughness: 0.04, skinning: true
    }});
    owlEyeMat.onBeforeCompile = (sh) => {{
      sh.vertexShader = sh.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec3 vEyeLocal;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvec3 ec = vec3(position.x >= 0.0 ? 0.044 : -0.044, 0.268, 0.082); vEyeLocal = normalize(position - ec);');
      sh.fragmentShader = sh.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec3 vEyeLocal;')
        .replace('#include <color_fragment>', `
          #include <color_fragment>
          vec3 en = normalize(vEyeLocal);
          float rFront = length(en.xy);
          float isFront = smoothstep(0.15, 0.35, en.z);
          vec3 irisCol = mix(vec3(0.95, 0.62, 0.08), vec3(0.62, 0.32, 0.04), smoothstep(0.32, 0.88, rFront));
          float pupil = 1.0 - smoothstep(0.42, 0.47, rFront);
          vec3 col = mix(irisCol, vec3(0.03, 0.02, 0.02), pupil * isFront);
          // Crisp white catchlight glint
          float glint = 1.0 - smoothstep(0.10, 0.14, length(en.xy - vec2(0.22, 0.24)));
          col = mix(col, vec3(1.0), glint * isFront * 0.92);
          diffuseColor.rgb = mix(vec3(0.14, 0.08, 0.04), col, isFront);
        `);
    }};

    for (const p of owlParsed.parts) {{
      if (p.name === 'owl_sculpt') {{
        paintOwlFeathers(p.geometry);
        const bodyMesh = new THREE.SkinnedMesh(p.geometry, owlFeatherMat);
        bodyMesh.bind(owlSkel);
        bodyMesh.castShadow = true;
        bodyMesh.receiveShadow = true;
        owlGroup.add(bodyMesh);
        registerMat(bodyMesh, owlFeatherMat, true);
      }} else {{
        paintOwlEye(p.geometry, p.name === 'owl_eye_r' ? 0.044 : -0.044);
        const eyeMesh = new THREE.SkinnedMesh(p.geometry, owlEyeMat);
        eyeMesh.bind(owlSkel);
        eyeMesh.castShadow = true;
        owlGroup.add(eyeMesh);
        registerMat(eyeMesh, owlEyeMat, true);
      }}
    }}
    scene.add(owlGroup);

    // --- Stage 5: Exact Bezier Chute & Skeletal Animation Cycle ---
    const P0 = new THREE.Vector3(0, 1.50, -0.50);
    const P1 = new THREE.Vector3(0, 1.44, -1.30);
    const P2 = new THREE.Vector3(0, 0.32, -2.20);
    const P3 = new THREE.Vector3(0, 0.30, -3.15);

    function bezierPos(t) {{
      const u = 1 - t;
      return new THREE.Vector3()
        .addScaledVector(P0, u*u*u)
        .addScaledVector(P1, 3*u*u*t)
        .addScaledVector(P2, 3*u*t*t)
        .addScaledVector(P3, t*t*t);
    }}
    function bezierTan(t) {{
      const u = 1 - t;
      return new THREE.Vector3()
        .addScaledVector(P1.clone().sub(P0), 3*u*u)
        .addScaledVector(P2.clone().sub(P1), 6*u*t)
        .addScaledVector(P3.clone().sub(P2), 3*t*t)
        .normalize();
    }}

    // Loop cycle (14s total):
    // 0..3.6: Approach & trot around to ladder (+Z)
    // 3.6..7.2: Climb ladder steps up to deck
    // 7.2..8.6: Deck pause, happy look-around & wag
    // 8.6..10.6: Slide down Bezier coral chute (ears flapping back!)
    // 10.6..11.4: Landing hop + squash-and-stretch in sandpit
    // 11.4..14.0: Happy trot arc in sandpit back to start
    const LOOP_DUR = 14.0;
    let simTime = 11.8; // Start right in front of the chute landing so initial frame showcases hero pose!
    let isPlaying = true;
    let speedMult = 1.0;

    const badgeEl = document.getElementById('phase-badge');
    const textEl = document.getElementById('phase-text');

    function setBoneRest() {{
      for (const k in bones) {{
        bones[k].rotation.set(0, 0, 0);
        bones[k].scale.set(1, 1, 1);
      }}
    }}

    function applySkeletalAnimation(t, gaitAmp, gaitFreq, earFlap, wagSpeed, headYaw, headPitch, spinePitch) {{
      setBoneRest();
      const g = Math.sin(t * gaitFreq);
      const gc = Math.cos(t * gaitFreq);

      // Trotting diagonal gait on 4 stubby dachshund legs
      bones.leg_fl_upper.rotation.x =  g * gaitAmp;
      bones.leg_br_upper.rotation.x =  g * gaitAmp * 0.9;
      bones.leg_fr_upper.rotation.x = -g * gaitAmp;
      bones.leg_bl_upper.rotation.x = -g * gaitAmp * 0.9;

      bones.leg_fl_lower.rotation.x = Math.max(0, -gc) * gaitAmp * 0.7;
      bones.leg_fr_lower.rotation.x = Math.max(0,  gc) * gaitAmp * 0.7;
      bones.leg_bl_lower.rotation.x = Math.max(0,  gc) * gaitAmp * 0.6;
      bones.leg_br_lower.rotation.x = Math.max(0, -gc) * gaitAmp * 0.6;

      // Sausage spine lateral wiggle & subtle breathing
      bones.spine_1.rotation.y = gc * gaitAmp * 0.22;
      bones.spine_2.rotation.y = -gc * gaitAmp * 0.22;
      bones.spine_1.rotation.x = spinePitch;
      bones.chest.scale.setScalar(1.0 + 0.018 * Math.sin(t * 3.2));

      // Head & neck expression
      bones.neck.rotation.y = headYaw * 0.4;
      bones.head.rotation.y = headYaw * 0.6;
      bones.head.rotation.x = headPitch;

      // Secondary motion: velvety floppy ears
      const earWave = Math.sin(t * gaitFreq * 1.0 - 0.55) * (0.12 + gaitAmp * 0.45) + earFlap;
      bones.ear_l.rotation.z = -Math.abs(earWave) * 0.55 - earFlap * 0.5;
      bones.ear_r.rotation.z =  Math.abs(earWave) * 0.55 + earFlap * 0.5;
      bones.ear_l.rotation.x = -earFlap * 0.45;
      bones.ear_r.rotation.x = -earFlap * 0.45;

      // Articulated Jaw & Tongue (v2.1 Separating Interface!): happy panting & excited smile
      const pant = 0.5 + 0.5 * Math.sin(t * 9.5);
      const mouthOpen = 0.12 + pant * (0.14 + gaitAmp * 0.22 + earFlap * 0.35);
      if (bones.jaw) bones.jaw.rotation.x = mouthOpen;
      if (bones.tongue) bones.tongue.rotation.x = mouthOpen * 0.35 + Math.sin(t * 9.5 - 0.5) * 0.10;

      // Secondary motion: cheerful tail wagging
      const wag = Math.sin(t * wagSpeed);
      bones.tail_1.rotation.y = wag * 0.48;
      bones.tail_2.rotation.y = Math.sin(t * wagSpeed - 0.6) * 0.42;
      bones.tail_1.rotation.x = 0.12 + 0.08 * Math.cos(t * wagSpeed * 0.5);
    }}

    function updatePuppy(t) {{
      const ct = ((t % LOOP_DUR) + LOOP_DUR) % LOOP_DUR;
      let pos = new THREE.Vector3();
      let yaw = 0, pitch = 0, sqY = 1.0;

      if (ct < 3.6) {{
        const u = ct / 3.6;
        // Curved trot along right side of slide to ladder foot (0, 0, 1.58)
        const ang = -Math.PI * 0.72 + u * Math.PI * 1.25;
        pos.set(Math.sin(ang) * 1.65, 0.054, -0.75 + Math.cos(ang) * 2.35);
        const ang2 = ang + 0.05;
        const p2 = new THREE.Vector3(Math.sin(ang2) * 1.65, 0.026, -0.75 + Math.cos(ang2) * 2.35);
        yaw = Math.atan2(p2.x - pos.x, p2.z - pos.z);
        applySkeletalAnimation(t, 0.42, 11.5, 0.05, 13.0, Math.sin(t * 2.2) * 0.25, -0.05, 0.0);
        badgeEl.textContent = '달려가기';
        textEl.textContent = '사다리 쪽으로 신나게 뛰어가는 중';
      }} else if (ct < 7.2) {{
        const u = (ct - 3.6) / 3.6;
        pos.set(0.0, 0.026 + u * 1.48, 1.55 - u * 1.38);
        yaw = Math.PI; // facing -Z toward deck
        pitch = -0.62;
        applySkeletalAnimation(t, 0.52, 10.0, 0.08, 11.0, 0.0, 0.28, 0.08);
        badgeEl.textContent = '계단 오르기';
        textEl.textContent = '짧은 다리로 한 칸씩 오르는 중';
      }} else if (ct < 8.6) {{
        const u = (ct - 7.2) / 1.4;
        pos.set(0.0, 1.50, 0.17 - u * 0.67);
        yaw = Math.PI;
        applySkeletalAnimation(t, u < 0.6 ? 0.25 : 0.05, 9.0, 0.04, 16.0, Math.sin(u * 6.28) * 0.35, -0.15, 0.0);
        badgeEl.textContent = '출발 준비';
        textEl.textContent = '데크 위에서 아래를 살피며 꼬리 흔들기';
      }} else if (ct < 10.6) {{
        const u = (ct - 8.6) / 2.0;
        const easeU = u * u * (3 - 2 * u);
        pos.copy(bezierPos(easeU));
        pos.y += 0.02;
        const tan = bezierTan(easeU);
        yaw = Math.atan2(tan.x, tan.z);
        pitch = -Math.asin(Math.max(-0.9, Math.min(0.9, tan.y)));
        applySkeletalAnimation(t, 0.06, 6.0, 0.55, 18.0, 0.0, -0.12, -0.08);
        badgeEl.textContent = '미끄럼!';
        textEl.textContent = '귀가 펄럭이며 코랄 슈트를 타고 활강 중';
      }} else if (ct < 11.4) {{
        const u = (ct - 10.6) / 0.8;
        pos.set(0.0, 0.30 * (1 - u) + 0.026 * u + Math.sin(u * Math.PI) * 0.14, -3.15 - u * 0.52);
        yaw = Math.PI;
        pitch = 0.12 * (1 - u);
        sqY = u > 0.75 ? 1.0 - 0.12 * Math.sin(((u - 0.75) / 0.25) * Math.PI) : 1.0;
        applySkeletalAnimation(t, 0.28, 12.0, 0.35 * (1 - u), 17.0, 0.0, 0.05, 0.0);
        badgeEl.textContent = '모래밭 착지';
        textEl.textContent = '폭신한 모래밭에 퐁당 착지!';
      }} else {{
        const u = (ct - 11.4) / 2.6;
        // Playful turn in front of chute landing so hero view sees the face clearly
        const ang = Math.PI - u * Math.PI * 0.72;
        pos.set(Math.sin(ang) * 1.15 - 0.45 * Math.sin(u * Math.PI), 0.052, -3.55 + Math.cos(ang) * 0.55);
        yaw = ang + Math.PI * 0.45;
        applySkeletalAnimation(t, 0.36, 10.5, 0.06, 15.0, Math.sin(t * 2.5) * 0.30, -0.08, 0.0);
        badgeEl.textContent = '신나는 산책';
        textEl.textContent = '모래밭을 깡총깡총 뛰어다니는 중';
      }}

      dogGroup.position.copy(pos);
      dogGroup.rotation.set(0, yaw, 0);
      dogGroup.rotation.order = 'YXZ';
      dogGroup.rotation.x = pitch;
      dogGroup.scale.set(1 / Math.sqrt(sqY), sqY, 1 / Math.sqrt(sqY));
    }}


    // --- Stage 5: Baby Owl Articulated Perch / Glide / Hoot Choreography ---
    // Perches on front corner post of sandpit curb (-2.52, 0.23, -4.42) so BOTH dachshund & owl
    // are front-and-center in Hero 3/4 view, then glides up to slide roof peak & back!
    const OWL_PERCH_A = new THREE.Vector3( 2.52, 0.23, -4.42); // Sunlit screen-left timber curb corner post
    const OWL_PERCH_B = new THREE.Vector3( 0.00, 3.36, -0.55); // Slide roof gable peak

    function updateOwl(t) {{
      const ct = ((t % LOOP_DUR) + LOOP_DUR) % LOOP_DUR;
      for (const k in owlBones) owlBones[k].rotation.set(0, 0, 0);

      let pos = OWL_PERCH_A.clone();
      let yaw = 0.72;
      let wingFold = 0.95; // 1 = folded cleanly against ribcage, 0 = spread/flapping!
      let flap = 0.0;
      let hoot = 0.0;

      if (ct < 4.5 || ct >= 11.2) {{
        // Perched on front timber post watching dachshund, periodically hooting!
        pos.copy(OWL_PERCH_A);
        const toDog = dogGroup.position.clone().sub(pos);
        yaw = Math.atan2(toDog.x, toDog.z) * 0.45 + 0.45;
        const headLook = Math.atan2(toDog.x, toDog.z) - yaw;
        owlBones.neck.rotation.y = Math.max(-0.8, Math.min(0.8, headLook * 0.45));
        owlBones.head.rotation.y = Math.max(-1.1, Math.min(1.1, headLook * 0.55));
        owlBones.head.rotation.x = 0.08 * Math.sin(t * 1.8);
        // Periodic cheerful hoot (articulated lower beak!)
        const hootCycle = (t % 3.2);
        hoot = hootCycle < 0.75 ? Math.sin((hootCycle / 0.75) * Math.PI) * 0.34 : 0.04;
        // Subtle wing stretch occasionally, otherwise folded cleanly at sides
        wingFold = 0.88 - 0.12 * Math.max(0, Math.sin(t * 1.4));
      }} else if (ct < 6.4) {{
        // Take off from timber post and glide up to slide roof peak!
        const u = (ct - 4.5) / 1.9;
        const s = u * u * (3 - 2 * u);
        pos.lerpVectors(OWL_PERCH_A, OWL_PERCH_B, s);
        pos.y += Math.sin(u * Math.PI) * 0.95;
        pos.x -= Math.sin(u * Math.PI) * 0.85;
        yaw = Math.atan2(OWL_PERCH_B.x - OWL_PERCH_A.x, OWL_PERCH_B.z - OWL_PERCH_A.z);
        wingFold = 0.0;
        flap = Math.sin(t * 14.0) * 0.58;
        owlBones.torso.rotation.x = 0.25;
        owlBones.tail.rotation.x = -0.22;
      }} else if (ct < 9.4) {{
        // Perched on slide roof peak cheering as dachshund climbs & slides!
        pos.copy(OWL_PERCH_B);
        yaw = Math.PI; // facing -Z toward chute exit & camera
        const toDog = dogGroup.position.clone().sub(pos);
        const relYaw = Math.atan2(toDog.x, toDog.z) - yaw;
        owlBones.head.rotation.y = Math.max(-0.9, Math.min(0.9, Math.sin(relYaw) * 0.6));
        owlBones.head.rotation.x = 0.22;
        hoot = (ct > 8.2 && ct < 9.2) ? Math.abs(Math.sin(t * 7.0)) * 0.36 : 0.05;
        wingFold = 0.92;
      }} else {{
        // Graceful wing-flapping glide back down to front timber corner post!
        const u = (ct - 9.4) / 1.8;
        const s = u * u * (3 - 2 * u);
        pos.lerpVectors(OWL_PERCH_B, OWL_PERCH_A, s);
        pos.y += Math.sin(u * Math.PI) * 0.75;
        pos.x -= Math.sin(u * Math.PI) * 0.65;
        yaw = Math.atan2(OWL_PERCH_A.x - OWL_PERCH_B.x, OWL_PERCH_A.z - OWL_PERCH_B.z);
        wingFold = 0.0;
        flap = Math.sin(t * 13.0) * 0.52;
        owlBones.torso.rotation.x = 0.18;
      }}

      // Apply Separated Wings (v2.1 Separating Interface!): fold down cleanly OR flap wide!
      const wingDrop = wingFold * 0.98;
      owlBones.wing_l_upper.rotation.z =  wingDrop + flap;
      owlBones.wing_r_upper.rotation.z = -wingDrop - flap;
      owlBones.wing_l_upper.rotation.y =  wingFold * 0.42;
      owlBones.wing_r_upper.rotation.y = -wingFold * 0.42;
      owlBones.wing_l_upper.rotation.x =  wingFold * 0.18;
      owlBones.wing_r_upper.rotation.x =  wingFold * 0.18;
      owlBones.wing_l_lower.rotation.z =  wingFold * 0.18 + flap * 0.45;
      owlBones.wing_r_lower.rotation.z = -wingFold * 0.18 - flap * 0.45;

      // Apply Articulated Lower Beak (v2.1 Separating Interface!) + ear tuft twitch
      owlBones.beak_lower.rotation.x = hoot;
      owlBones.tuft_l.rotation.z =  0.08 * Math.sin(t * 3.1) + hoot * 0.25;
      owlBones.tuft_r.rotation.z = -0.08 * Math.sin(t * 3.1) - hoot * 0.25;
      owlBones.torso.scale.setScalar(1.0 + 0.015 * Math.sin(t * 2.8));

      owlGroup.position.copy(pos);
      owlGroup.scale.setScalar(1.18);
      owlGroup.rotation.set(0, yaw, 0);
    }}

    // --- Stage 5: Unobstructed 3/4 Hero Establishing Camera + Orbit Controls ---
    const camera = new THREE.PerspectiveCamera(44, wrap.clientWidth / wrap.clientHeight, 0.08, 120);
    let activeCam = 'hero';
    const orbit = {{
      theta: -2.42, // Unobstructed 3/4 front-left hero angle showing chute + dachshund + bench + trees
      phi: 1.24,
      radius: 7.9,
      target: new THREE.Vector3(-0.25, 0.95, -1.85)
    }};

    function applyOrbit() {{
      const sp = Math.sin(orbit.phi), cp = Math.cos(orbit.phi);
      camera.position.set(
        orbit.target.x + orbit.radius * sp * Math.sin(orbit.theta),
        Math.max(0.25, orbit.target.y + orbit.radius * cp),
        orbit.target.z + orbit.radius * sp * Math.cos(orbit.theta)
      );
      camera.lookAt(orbit.target);
    }}

    let dragging = false, lastX = 0, lastY = 0;
    renderer.domElement.addEventListener('pointerdown', (e) => {{
      dragging = true; lastX = e.clientX; lastY = e.clientY;
    }});
    window.addEventListener('pointerup', () => {{ dragging = false; }});
    window.addEventListener('pointermove', (e) => {{
      if (!dragging) return;
      const dx = e.clientX - lastX, dy = e.clientY - lastY;
      lastX = e.clientX; lastY = e.clientY;
      orbit.theta -= dx * 0.0065;
      orbit.phi = Math.max(0.28, Math.min(1.48, orbit.phi - dy * 0.0065));
      if (activeCam === 'hero' || activeCam === 'front') applyOrbit();
    }});
    renderer.domElement.addEventListener('wheel', (e) => {{
      orbit.radius = Math.max(1.2, Math.min(18.0, orbit.radius + e.deltaY * 0.005));
      if (activeCam === 'hero' || activeCam === 'front') applyOrbit();
    }}, {{ passive: true }});

    function updateCamera() {{
      if (activeCam === 'hero' || activeCam === 'front') {{
        applyOrbit();
      }} else if (activeCam === 'follow') {{
        const p = dogGroup.position;
        camera.position.lerp(new THREE.Vector3(p.x - 1.8, p.y + 1.15, p.z - 2.1), 0.08);
        camera.lookAt(p.x, p.y + 0.25, p.z);
      }} else if (activeCam === 'closeup') {{
        const p = dogGroup.position;
        const fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(dogGroup.quaternion);
        const side = new THREE.Vector3(1, 0, 0).applyQuaternion(dogGroup.quaternion);
        const dest = p.clone().addScaledVector(fwd, 0.85).addScaledVector(side, 0.42).add(new THREE.Vector3(0, 0.34, 0));
        camera.position.lerp(dest, 0.14);
        camera.lookAt(p.x, p.y + 0.24, p.z);
      }} else if (activeCam === 'owl') {{
        const p = owlGroup.position;
        const fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(owlGroup.quaternion);
        const side = new THREE.Vector3(1, 0, 0).applyQuaternion(owlGroup.quaternion);
        const dest = p.clone().addScaledVector(fwd, 0.72).addScaledVector(side, 0.34).add(new THREE.Vector3(0, 0.26, 0));
        camera.position.lerp(dest, 0.14);
        camera.lookAt(p.x, p.y + 0.22, p.z);
      }}
    }}

    // --- UI Controls ---
    document.getElementById('btn-play').addEventListener('click', (e) => {{
      isPlaying = !isPlaying;
      e.target.textContent = isPlaying ? '일시정지' : '재생';
      e.target.classList.toggle('active', isPlaying);
    }});
    document.getElementById('speed-slider').addEventListener('input', (e) => {{
      speedMult = parseFloat(e.target.value);
      document.getElementById('speed-val').textContent = speedMult.toFixed(2) + '×';
    }});
    document.querySelectorAll('.cam-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('.cam-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        activeCam = btn.dataset.cam;
        if (activeCam === 'hero') {{
          orbit.theta = -2.42; orbit.phi = 1.24; orbit.radius = 7.4;
          orbit.target.set(0.15, 0.95, -1.65);
        }} else if (activeCam === 'front') {{
          orbit.theta = Math.PI; orbit.phi = 1.28; orbit.radius = 6.2;
          orbit.target.set(0.0, 1.0, -1.8);
        }}
      }});
    }});

    let furOn = true;
    document.getElementById('btn-fur').addEventListener('click', (e) => {{
      furOn = !furOn;
      shellMeshes.forEach(m => {{ m.visible = furOn && !clayMode; }});
      e.target.textContent = furOn ? '털 셸: 4겹' : '털 셸: 0겹';
      e.target.classList.toggle('active', furOn);
    }});

    let clayMode = false;
    document.getElementById('btn-clay').addEventListener('click', (e) => {{
      clayMode = !clayMode;
      e.target.classList.toggle('active', clayMode);
      pbrPairs.forEach(pair => {{ pair.mesh.material = clayMode ? pair.clay : pair.pbrMat; }});
      shellMeshes.forEach(m => {{ m.visible = furOn && !clayMode; }});
    }});

    window.addEventListener('resize', () => {{
      camera.aspect = wrap.clientWidth / wrap.clientHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(wrap.clientWidth, wrap.clientHeight);
    }});

    // Initial deterministic frame AFTER all textures & GLBs decoded
    updatePuppy(simTime);
    updateOwl(simTime);
    applyOrbit();
    renderer.render(scene, camera);

    let lastNow = performance.now();
    function tick(now) {{
      requestAnimationFrame(tick);
      const dt = Math.min(0.05, (now - lastNow) / 1000);
      lastNow = now;
      if (isPlaying) simTime += dt * speedMult;
      updatePuppy(simTime);
      updateOwl(simTime);
    updateOwl(simTime);
      updateCamera();
      renderer.render(scene, camera);
    }}
    requestAnimationFrame(tick);
  }}

  init();
}})();
</script>
</body>
</html>
"""

os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Built {OUT_HTML} ({os.path.getsize(OUT_HTML)/1024:.1f} KB)")
