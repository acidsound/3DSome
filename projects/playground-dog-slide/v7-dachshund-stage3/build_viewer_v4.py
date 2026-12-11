#!/usr/bin/env python3
"""
Stage 3 Builder: Self-contained Pixar-style Three.js Interactive Viewer
Combines Stage-2-locked slide_v4.glb (5,394 tris) + dachshund_v7.glb (6,440 tris)
with Stylized PBR guardrails, 3:1 Pixar daylight lighting, exact Bezier slide animation,
5 camera presets (including Puppy POV & Face Close-up), and live Clay/PBR toggle.
"""
import base64
import os

V4_DIR = "/home/spark/wrong-stack/samples/playground_v4"
TEX_DIR = "/home/spark/wrong-stack/samples/playground_v3/textures"
OUT_HTML = "/working_dir/c_04c363a41bb21920/artifacts/file_generation/ttl=63d/output/playground_dachshund_v4.html"

def b64_file(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")

slide_b64 = b64_file(os.path.join(V4_DIR, "slide_v4.glb"))
dog_b64 = b64_file(os.path.join(V4_DIR, "dachshund_v7.glb"))

tex_names = [
    "wood_albedo", "wood_normal", "wood_roughness",
    "grass_albedo", "grass_normal", "grass_roughness",
    "sand_albedo", "sand_normal", "sand_roughness",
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
<title>아기 닥스훈트 & 놀이터 미끄럼틀 — Stage 3 Stylized PBR 뷰어</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ width: 100%; height: 100%; overflow: hidden; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: #8ec5ee; color: #1e293b; }}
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
  .status-pill {{
    display: flex; align-items: center; gap: 8px; font-size: 12px; font-weight: 600;
  }}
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
    box-shadow: 0 10px 28px rgba(15, 23, 42, 0.28);
  }}
  .btn {{
    appearance: none; border: 1px solid rgba(255, 255, 255, 0.14);
    background: rgba(255, 255, 255, 0.08); color: #f1f5f9;
    padding: 6px 11px; border-radius: 10px; font-size: 12px; font-weight: 600;
    cursor: pointer; transition: all 0.15s ease; white-space: nowrap;
  }}
  .btn:hover {{ background: rgba(255, 255, 255, 0.18); }}
  .btn.active {{
    background: #f59e0b; color: #0f172a; border-color: #fbbf24;
    box-shadow: 0 2px 10px rgba(245, 158, 11, 0.45);
  }}
  .btn.clay-on {{
    background: #94a3b8; color: #0f172a; border-color: #cbd5e1;
  }}
  .sep {{ width: 1px; height: 22px; background: rgba(255, 255, 255, 0.16); margin: 0 2px; }}
  .speed-box {{ display: flex; align-items: center; gap: 6px; color: #cbd5e1; font-size: 11px; font-weight: 600; }}
  input[type="range"] {{ width: 72px; accent-color: #f59e0b; cursor: pointer; }}
  .hint {{
    position: absolute; bottom: 72px; left: 50%; transform: translateX(-50%);
    font-size: 11px; color: rgba(15, 23, 42, 0.72); background: rgba(255, 255, 255, 0.72);
    padding: 3px 10px; border-radius: 999px; pointer-events: none; font-weight: 600;
  }}
</style>
</head>
<body>
<div id="canvas-wrap">
  <div class="hud-top">
    <div class="card">
      <div class="title-row"><span class="dot"></span><span>아기 닥스훈트 &amp; 놀이터 미끄럼틀 (v4 + v7)</span></div>
      <div class="subtitle">Stage 2 동결 메시 11,834 tris (WT=ok NM=0) · Stylized PBR · 3:1 Pixar Daylight</div>
    </div>
    <div class="card status-pill">
      <span>현재 동작</span>
      <span id="phase-badge" class="badge">사다리 오르는 중</span>
    </div>
  </div>

  <div class="hint">드래그로 회전 · 휠로 줌 · 클레이 모드로 조형 점검 가능</div>

  <div class="hud-bottom">
    <button id="btn-play" class="btn active">일시정지</button>
    <div class="speed-box">
      <span>속도</span>
      <input id="speed-slider" type="range" min="0.25" max="2.0" step="0.05" value="1.0" />
      <span id="speed-val">1.00×</span>
    </div>
    <span class="sep"></span>
    <button class="btn cam-btn active" data-cam="overview">전체 뷰</button>
    <button class="btn cam-btn" data-cam="follow">팔로우 캠</button>
    <button class="btn cam-btn" data-cam="pov">강아지 POV</button>
    <button class="btn cam-btn" data-cam="closeup">얼굴 클로즈업</button>
    <button class="btn cam-btn" data-cam="front">미끄럼틀 정면</button>
    <span class="sep"></span>
    <button id="btn-clay" class="btn">클레이 점검</button>
  </div>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function() {{
  const SLIDE_B64 = "{slide_b64}";
  const DOG_B64 = "{dog_b64}";
  const TEX_DATA = {{
    wood_albedo: "{tex_b64['wood_albedo']}",
    wood_normal: "{tex_b64['wood_normal']}",
    wood_roughness: "{tex_b64['wood_roughness']}",
    grass_albedo: "{tex_b64['grass_albedo']}",
    grass_normal: "{tex_b64['grass_normal']}",
    grass_roughness: "{tex_b64['grass_roughness']}",
    sand_albedo: "{tex_b64['sand_albedo']}",
    sand_normal: "{tex_b64['sand_normal']}",
    sand_roughness: "{tex_b64['sand_roughness']}"
  }};

  // --- Inline GLB v2 Parser with full node TRS support ---
  function parseGLB(b64) {{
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
      const compCount = {{ SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }}[acc.type];
      const len = acc.count * compCount;
      if (acc.componentType === 5126) return new Float32Array(binBuf, offset, len);
      if (acc.componentType === 5123) return new Uint16Array(binBuf, offset, len);
      if (acc.componentType === 5125) return new Uint32Array(binBuf, offset, len);
      throw new Error("Unsupported componentType: " + acc.componentType);
    }}

    const group = new THREE.Group();
    const nodes = gltf.nodes || [];
    nodes.forEach((node, idx) => {{
      if (node.mesh === undefined) return;
      const meshDef = gltf.meshes[node.mesh];
      meshDef.primitives.forEach((prim) => {{
        const geom = new THREE.BufferGeometry();
        const pos = readAccessor(prim.attributes.POSITION);
        geom.setAttribute("position", new THREE.BufferAttribute(new Float32Array(pos), 3));
        if (prim.attributes.NORMAL !== undefined) {{
          const norm = readAccessor(prim.attributes.NORMAL);
          geom.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(norm), 3));
        }} else {{
          geom.computeVertexNormals();
        }}
        if (prim.indices !== undefined) {{
          const inds = readAccessor(prim.indices);
          geom.setIndex(new THREE.BufferAttribute(inds, 1));
        }}
        const mesh = new THREE.Mesh(geom, new THREE.MeshStandardMaterial({{ color: 0xcccccc }}));
        mesh.name = node.name || meshDef.name || ("mesh_" + idx);
        if (node.translation) mesh.position.set(node.translation[0], node.translation[1], node.translation[2]);
        if (node.rotation) mesh.quaternion.set(node.rotation[0], node.rotation[1], node.rotation[2], node.rotation[3]);
        if (node.scale) mesh.scale.set(node.scale[0], node.scale[1], node.scale[2]);
        if (node.matrix) {{
          const m = new THREE.Matrix4().fromArray(node.matrix);
          mesh.applyMatrix4(m);
        }}
        mesh.castShadow = true;
        mesh.receiveShadow = true;
        group.add(mesh);
      }});
    }});
    return group;
  }}

  // Generate clean box-projected UVs so PBR wood textures wrap without stretching
  function addBoxUVs(geometry, scale) {{
    const pos = geometry.attributes.position;
    const norm = geometry.attributes.normal;
    const uvs = new Float32Array(pos.count * 2);
    for (let i = 0; i < pos.count; i++) {{
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const nx = Math.abs(norm.getX(i)), ny = Math.abs(norm.getY(i)), nz = Math.abs(norm.getZ(i));
      let u = 0, v = 0;
      if (ny >= nx && ny >= nz) {{ u = x * scale; v = z * scale; }}
      else if (nx >= ny && nx >= nz) {{ u = z * scale; v = y * scale; }}
      else {{ u = x * scale; v = y * scale; }}
      uvs[i * 2] = u;
      uvs[i * 2 + 1] = v;
    }}
    geometry.setAttribute("uv", new THREE.BufferAttribute(uvs, 2));
  }}

  // Smooth Pixar two-tone baby dachshund coat markings via vertex colors (zero UV seams!)
  function paintDachshundVertexColors(geometry) {{
    const pos = geometry.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    const cChoc = new THREE.Color(0x7c4527);    // Warm chestnut-chocolate coat (clamped 50-240 sRGB)
    const cEar  = new THREE.Color(0x5e321b);    // Rich velvety dark-chocolate floppy ears
    const cTan  = new THREE.Color(0xd9a46c);    // Soft honey-caramel baby dachshund points
    const cNose = new THREE.Color(0x2b1e1a);    // Espresso glossy nose button
    const tmp = new THREE.Color();

    for (let i = 0; i < pos.count; i++) {{
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const ax = Math.abs(x);
      tmp.copy(cChoc);

      // Tan markings: paws/lower legs, belly/chest front, muzzle underside & soft cheek dots
      const pawMask = Math.max(0, Math.min(1, (0.095 - y) / 0.045));
      const chestMask = (z > 0.06 && y < 0.215) ? Math.max(0, Math.min(1, (z - 0.09) / 0.08)) * Math.max(0, Math.min(1, (0.215 - y) / 0.07)) : 0;
      const muzzleMask = (z > 0.24 && y < 0.285) ? Math.max(0, Math.min(1, (0.285 - y) / 0.045)) : 0;
      const browDot = Math.exp(-((ax - 0.045) ** 2 + (y - 0.325) ** 2 + (z - 0.260) ** 2) / 0.00055);
      const tanWeight = Math.min(1, Math.max(pawMask * 0.92, chestMask * 0.9, muzzleMask * 0.78, browDot * 0.85));
      tmp.lerp(cTan, tanWeight);

      // Velvety darker chocolate on hanging floppy ears (ax > 0.112 and z > 0.05)
      if (ax > 0.105 && z > 0.04 && y > 0.09) {{
        const earW = Math.min(1, (ax - 0.105) / 0.032);
        tmp.lerp(cEar, earW * 0.75);
      }}

      // Dark espresso nose tip (z > 0.352)
      const noseDist = Math.hypot(x / 0.028, (y - 0.262) / 0.022, (z - 0.372) / 0.024);
      if (noseDist < 1.15) {{
        const nw = Math.max(0, Math.min(1, (1.15 - noseDist) / 0.35));
        tmp.lerp(cNose, nw);
      }}

      colors[i * 3]     = tmp.r;
      colors[i * 3 + 1] = tmp.g;
      colors[i * 3 + 2] = tmp.b;
    }}
    geometry.setAttribute("color", new THREE.BufferAttribute(colors, 3));
  }}

  // --- Scene, Renderer & Pixar Daylight Lighting (3:1 Key:Fill) ---
  const wrap = document.getElementById("canvas-wrap");
  const renderer = new THREE.WebGLRenderer({{ antialias: true, powerPreference: "high-performance" }});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(wrap.clientWidth, wrap.clientHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.toneMapping = THREE.ReinhardToneMapping;
  renderer.toneMappingExposure = 1.12;
  wrap.insertBefore(renderer.domElement, wrap.firstChild);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x9bd2f5);
  scene.fog = new THREE.Fog(0xbce2fa, 18, 48);

  const camera = new THREE.PerspectiveCamera(46, wrap.clientWidth / wrap.clientHeight, 0.05, 120);

  // Warm Pixar Golden-Hour Sun Key (~45 deg off-axis)
  const sunLight = new THREE.DirectionalLight(0xfff1d6, 1.55);
  sunLight.position.set(6.5, 10.5, 5.5);
  sunLight.castShadow = true;
  sunLight.shadow.mapSize.width = 2048;
  sunLight.shadow.mapSize.height = 2048;
  sunLight.shadow.camera.near = 1.0;
  sunLight.shadow.camera.far = 28.0;
  sunLight.shadow.camera.left = -6.5;
  sunLight.shadow.camera.right = 6.5;
  sunLight.shadow.camera.top = 6.5;
  sunLight.shadow.camera.bottom = -6.5;
  sunLight.shadow.bias = -0.0005;
  scene.add(sunLight);

  // Cool Sky / Warm Grass Hemisphere Fill (3:1 Key:Fill)
  const hemiLight = new THREE.HemisphereLight(0xbce0ff, 0x8ea868, 0.68);
  scene.add(hemiLight);

  // Silhouette Rim Light (separates floppy ears and beveled timber from sky)
  const rimLight = new THREE.DirectionalLight(0xffe8c2, 0.55);
  rimLight.position.set(-5.5, 5.0, -7.0);
  scene.add(rimLight);

  // --- Load PBR Textures (Color = sRGB, Data = Linear) ---
  const texLoader = new THREE.TextureLoader();
  function loadTex(dataUri, isColor, repeatX, repeatY) {{
    if (!dataUri) return null;
    const t = texLoader.load(dataUri);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(repeatX, repeatY);
    t.encoding = isColor ? THREE.sRGBEncoding : THREE.LinearEncoding;
    return t;
  }}

  const woodMap   = loadTex(TEX_DATA.wood_albedo, true, 1.4, 1.4);
  const woodNorm  = loadTex(TEX_DATA.wood_normal, false, 1.4, 1.4);
  const woodRough = loadTex(TEX_DATA.wood_roughness, false, 1.4, 1.4);

  const grassMap   = loadTex(TEX_DATA.grass_albedo, true, 14, 14);
  const grassNorm  = loadTex(TEX_DATA.grass_normal, false, 14, 14);
  const grassRough = loadTex(TEX_DATA.grass_roughness, false, 14, 14);

  const sandMap   = loadTex(TEX_DATA.sand_albedo, true, 3.2, 3.2);
  const sandNorm  = loadTex(TEX_DATA.sand_normal, false, 3.2, 3.2);
  const sandRough = loadTex(TEX_DATA.sand_roughness, false, 3.2, 3.2);

  // --- Playground Environment (Clear FG/MG/BG Value Grouping) ---
  const groundMat = new THREE.MeshStandardMaterial({{
    color: grassMap ? 0xd9ebb8 : 0x7cb35b,
    map: grassMap, normalMap: grassNorm, normalScale: new THREE.Vector2(0.45, 0.45),
    roughnessMap: grassRough, roughness: 0.85, metalness: 0.0
  }});
  const ground = new THREE.Mesh(new THREE.CircleGeometry(32, 48), groundMat);
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = -0.002;
  ground.receiveShadow = true;
  scene.add(ground);

  // Sandbox pit underneath slide & runout
  const sandMat = new THREE.MeshStandardMaterial({{
    color: sandMap ? 0xf6e6c8 : 0xe4cca0,
    map: sandMap, normalMap: sandNorm, normalScale: new THREE.Vector2(0.35, 0.35),
    roughnessMap: sandRough, roughness: 0.84, metalness: 0.0
  }});
  const sandPit = new THREE.Mesh(new THREE.CylinderGeometry(3.45, 3.55, 0.04, 40), sandMat);
  sandPit.position.set(0, -0.018, -0.85);
  sandPit.receiveShadow = true;
  scene.add(sandPit);

  // Timber sandbox curb ring
  const curbMat = new THREE.MeshStandardMaterial({{ color: 0xb98350, roughness: 0.68, metalness: 0.0 }});
  const curb = new THREE.Mesh(new THREE.TorusGeometry(3.52, 0.09, 12, 48), curbMat);
  curb.rotation.x = Math.PI / 2;
  curb.position.set(0, 0.03, -0.85);
  curb.castShadow = true;
  curb.receiveShadow = true;
  scene.add(curb);

  // Stylized background trees & soft clouds (soft mid-light values so hero pops!)
  const trunkMat = new THREE.MeshStandardMaterial({{ color: 0x8b6244, roughness: 0.78 }});
  const leafMat1 = new THREE.MeshStandardMaterial({{ color: 0x62a858, roughness: 0.72 }});
  const leafMat2 = new THREE.MeshStandardMaterial({{ color: 0x7bc268, roughness: 0.72 }});
  const treeCoords = [[-6.5, -5.8, 1.15], [6.2, -6.5, 1.0], [-7.8, 3.2, 0.95], [7.2, 4.0, 1.1], [0.8, -9.2, 1.25]];
  treeCoords.forEach(([tx, tz, sc]) => {{
    const tg = new THREE.Group();
    const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.18 * sc, 0.28 * sc, 2.2 * sc, 12), trunkMat);
    trunk.position.y = 1.1 * sc; trunk.castShadow = true; tg.add(trunk);
    const c1 = new THREE.Mesh(new THREE.SphereGeometry(1.15 * sc, 16, 14), leafMat1);
    c1.position.set(0, 2.6 * sc, 0); c1.castShadow = true; tg.add(c1);
    const c2 = new THREE.Mesh(new THREE.SphereGeometry(0.85 * sc, 14, 12), leafMat2);
    c2.position.set(0.65 * sc, 2.2 * sc, 0.35 * sc); c2.castShadow = true; tg.add(c2);
    const c3 = new THREE.Mesh(new THREE.SphereGeometry(0.82 * sc, 14, 12), leafMat2);
    c3.position.set(-0.6 * sc, 2.35 * sc, -0.25 * sc); c3.castShadow = true; tg.add(c3);
    tg.position.set(tx, 0, tz);
    scene.add(tg);
  }});

  const cloudMat = new THREE.MeshStandardMaterial({{ color: 0xf4f8fc, roughness: 0.92, metalness: 0.0 }});
  [[-9, 9.5, -14, 1.2], [7, 10.5, -16, 1.4], [14, 8.5, -6, 1.0]].forEach(([cx, cy, cz, cs]) => {{
    const cg = new THREE.Group();
    [[0,0,0,1.2], [1.1,-0.15,0.2,0.9], [-1.0,-0.2,-0.1,0.85], [0.35,0.45,-0.1,0.8]].forEach(([ox,oy,oz,r]) => {{
      const puff = new THREE.Mesh(new THREE.SphereGeometry(r * cs, 14, 12), cloudMat);
      puff.position.set(ox * cs, oy * cs, oz * cs);
      cg.add(puff);
    }});
    cg.position.set(cx, cy, cz);
    scene.add(cg);
  }});

  // --- Load Stage-2-Locked Hero GLBs & Assign Stylized PBR Materials ---
  const pbrRegistry = [];
  const clayMat = new THREE.MeshStandardMaterial({{ color: 0xc4c8ce, roughness: 0.78, metalness: 0.0 }});
  const clayDarkMat = new THREE.MeshStandardMaterial({{ color: 0x383d46, roughness: 0.55, metalness: 0.0 }});

  const slideGroup = parseGLB(SLIDE_B64);
  const slideMaterials = {{
    tower_structure: new THREE.MeshStandardMaterial({{
      color: woodMap ? 0xffe4c4 : 0xd69b5c,
      map: woodMap, normalMap: woodNorm, normalScale: new THREE.Vector2(0.45, 0.45),
      roughnessMap: woodRough, roughness: 0.65, metalness: 0.0
    }}),
    roof_assembly: new THREE.MeshStandardMaterial({{
      color: 0xd95f43, roughness: 0.54, metalness: 0.02
    }}),
    ladder_assembly: new THREE.MeshStandardMaterial({{
      color: 0x4599b5, roughness: 0.36, metalness: 0.32
    }}),
    chute_assembly: new THREE.MeshStandardMaterial({{
      color: 0xf2b62c, roughness: 0.28, metalness: 0.04
    }})
  }};

  slideGroup.children.forEach((mesh) => {{
    if (mesh.name === "tower_structure") addBoxUVs(mesh.geometry, 0.9);
    const mat = slideMaterials[mesh.name] || new THREE.MeshStandardMaterial({{ color: 0xd69b5c, roughness: 0.6 }});
    mesh.material = mat;
    pbrRegistry.push({{ mesh, pbr: mat, clay: clayMat }});
  }});
  scene.add(slideGroup);

  const dogRoot = new THREE.Group();
  const dogModel = parseGLB(DOG_B64);
  const dogCoatMat = new THREE.MeshStandardMaterial({{
    color: 0xffffff, vertexColors: true, roughness: 0.62, metalness: 0.0
  }});
  const dogEyeMat = new THREE.MeshStandardMaterial({{
    color: 0x1b1716, roughness: 0.14, metalness: 0.08
  }});
  const catchlightMat = new THREE.MeshBasicMaterial({{ color: 0xffffff }});

  dogModel.children.forEach((mesh) => {{
    if (mesh.name === "dachshund_sculpt") {{
      paintDachshundVertexColors(mesh.geometry);
      mesh.material = dogCoatMat;
      pbrRegistry.push({{ mesh, pbr: dogCoatMat, clay: clayMat }});
    }} else if (mesh.name === "dachshund_eye_l" || mesh.name === "dachshund_eye_r") {{
      mesh.material = dogEyeMat;
      pbrRegistry.push({{ mesh, pbr: dogEyeMat, clay: clayDarkMat }});
    }}
  }});

  // Add Pixar eye catchlights on both eyeballs so the puppy looks alive!
  [-0.052, 0.052].forEach((ex) => {{
    const cl = new THREE.Mesh(new THREE.SphereGeometry(0.0055, 10, 10), catchlightMat);
    cl.position.set(ex + 0.006, 0.299, 0.294);
    dogModel.add(cl);
  }});

  dogRoot.add(dogModel);
  scene.add(dogRoot);

  // --- Exact Grounded Animation Path (Matches slide_v4.glb coordinates!) ---
  // In glTF Y-up:
  // - Ladder bottom: (0, 0.0, 1.50) -> Ladder top / deck edge: (0, 1.50, 0.56)
  // - Deck walk: (0, 1.50, 0.56) -> (0, 1.50, -0.50)
  // - Chute Bezier: P0(0,1.50,-0.50), P1(0,1.44,-1.30), P2(0,0.32,-2.20), P3(0,0.30,-3.15)
  // - Landing runout: (0, 0.0, -3.55) -> playful arc around right side (+X) back to ladder bottom (0, 0.0, 1.58)
  const chuteCurve = new THREE.CubicBezierCurve3(
    new THREE.Vector3(0, 1.50, -0.50),
    new THREE.Vector3(0, 1.44, -1.30),
    new THREE.Vector3(0, 0.32, -2.20),
    new THREE.Vector3(0, 0.30, -3.15)
  );
  const returnCurve = new THREE.CatmullRomCurve3([
    new THREE.Vector3(0.0, 0.0, -3.55),
    new THREE.Vector3(1.55, 0.0, -2.55),
    new THREE.Vector3(1.85, 0.0, -0.35),
    new THREE.Vector3(1.35, 0.0, 1.70),
    new THREE.Vector3(0.0, 0.0, 1.65)
  ]);

  let animTime = 0;
  let isPlaying = true;
  let animSpeed = 1.0;
  const CYCLE_SEC = 13.5;
  const phaseBadge = document.getElementById("phase-badge");

  function updateDogPose(t) {{
    const u = (t % CYCLE_SEC) / CYCLE_SEC;
    let pos = new THREE.Vector3();
    let yaw = Math.PI; // -Z facing by default
    let pitch = 0;
    let roll = 0;
    let phase = "";

    if (u < 0.24) {{
      // 1. Climbing ladder (+Z=1.65 -> +Z=0.52, y=0.0 -> 1.50)
      const k = u / 0.24;
      pos.set(0, k * 1.50, 1.60 - k * 1.06);
      yaw = Math.PI; // facing -Z up the ladder
      pitch = 0.62;  // pitched nose-up matching ladder slope
      roll = Math.sin(k * Math.PI * 10) * 0.08; // cute stubby waddle!
      pos.y += Math.abs(Math.sin(k * Math.PI * 10)) * 0.025;
      phase = "사다리 오르는 중";
    }} else if (u < 0.38) {{
      // 2. Walking across deck & excited hop at top of slide
      const k = (u - 0.24) / 0.14;
      pos.set(0, 1.50, 0.54 - k * 1.04);
      yaw = Math.PI;
      pitch = 0;
      const hop = k > 0.7 ? Math.sin((k - 0.7) / 0.3 * Math.PI) * 0.12 : Math.abs(Math.sin(k * Math.PI * 6)) * 0.03;
      pos.y += hop;
      roll = Math.sin(k * Math.PI * 6) * 0.06;
      phase = k > 0.7 ? "정상에서 신나서 점프!" : "데크 건너는 중";
    }} else if (u < 0.58) {{
      // 3. Sliding down exact Bezier chute!
      const k = (u - 0.38) / 0.20;
      const eased = k * k * (2.2 - 1.2 * k); // smooth gravity acceleration
      const clamped = Math.min(1, Math.max(0, eased));
      pos.copy(chuteCurve.getPoint(clamped));
      const tan = chuteCurve.getTangent(clamped);
      yaw = Math.PI;
      pitch = Math.atan2(tan.y, -tan.z); // nose-down along chute slope!
      roll = Math.sin(k * Math.PI * 3) * 0.04;
      phase = "미끄럼틀 하강 중!";
    }} else if (u < 0.65) {{
      // 4. Hop off runout onto sand pit
      const k = (u - 0.58) / 0.07;
      pos.set(0, 0.30 * (1 - k) + Math.sin(k * Math.PI) * 0.16, -3.15 - k * 0.40);
      yaw = Math.PI;
      pitch = -0.20 * (1 - k);
      phase = "모래밭 착지!";
    }} else {{
      // 5. Happy trot around the sandbox back to ladder
      const k = (u - 0.65) / 0.35;
      pos.copy(returnCurve.getPoint(k));
      const tan = returnCurve.getTangent(k);
      yaw = Math.atan2(tan.x, tan.z);
      pitch = 0;
      pos.y += Math.abs(Math.sin(k * Math.PI * 16)) * 0.045;
      roll = Math.sin(k * Math.PI * 16) * 0.09;
      phase = "다시 타러 달려가는 중";
    }}

    dogRoot.position.copy(pos);
    dogRoot.rotation.order = "YXZ";
    dogRoot.rotation.set(-pitch, yaw, roll);
    phaseBadge.textContent = phase;
  }}

  // --- Orbit Controls + 5 Camera Presets ---
  let camMode = "overview";
  const orbit = {{
    target: new THREE.Vector3(0, 1.05, -0.65),
    radius: 6.2,
    theta: 0.72,
    phi: 1.18,
    dragging: false,
    px: 0, py: 0
  }};

  const camPosSmooth = new THREE.Vector3(4.2, 2.8, 3.6);
  const camLookSmooth = new THREE.Vector3(0, 1.05, -0.65);

  renderer.domElement.addEventListener("pointerdown", (e) => {{
    if (camMode === "pov") return;
    orbit.dragging = true;
    orbit.px = e.clientX; orbit.py = e.clientY;
  }});
  window.addEventListener("pointerup", () => {{ orbit.dragging = false; }});
  window.addEventListener("pointermove", (e) => {{
    if (!orbit.dragging) return;
    const dx = e.clientX - orbit.px, dy = e.clientY - orbit.py;
    orbit.px = e.clientX; orbit.py = e.clientY;
    orbit.theta -= dx * 0.007;
    orbit.phi = Math.max(0.22, Math.min(1.48, orbit.phi - dy * 0.007));
  }});
  renderer.domElement.addEventListener("wheel", (e) => {{
    if (camMode === "pov") return;
    e.preventDefault();
    orbit.radius = Math.max(0.9, Math.min(15.0, orbit.radius + e.deltaY * 0.004));
  }}, {{ passive: false }});

  function setCameraMode(mode) {{
    camMode = mode;
    document.querySelectorAll(".cam-btn").forEach((b) => {{
      b.classList.toggle("active", b.dataset.cam === mode);
    }});
    if (mode === "overview") {{
      orbit.target.set(0, 1.05, -0.65); orbit.radius = 6.2; orbit.theta = 0.72; orbit.phi = 1.18;
    }} else if (mode === "front") {{
      orbit.target.set(0, 1.20, -0.80); orbit.radius = 5.8; orbit.theta = Math.PI - 0.12; orbit.phi = 1.30;
    }} else if (mode === "closeup") {{
      orbit.radius = 1.25; orbit.theta = 0.55; orbit.phi = 1.25;
    }} else if (mode === "follow") {{
      orbit.radius = 2.6; orbit.theta = 0.65; orbit.phi = 1.15;
    }}
  }}

  document.querySelectorAll(".cam-btn").forEach((btn) => {{
    btn.addEventListener("click", () => setCameraMode(btn.dataset.cam));
  }});

  // Play/Pause, Speed, Clay Toggle
  const btnPlay = document.getElementById("btn-play");
  btnPlay.addEventListener("click", () => {{
    isPlaying = !isPlaying;
    btnPlay.textContent = isPlaying ? "일시정지" : "재생";
    btnPlay.classList.toggle("active", isPlaying);
  }});

  const speedSlider = document.getElementById("speed-slider");
  const speedVal = document.getElementById("speed-val");
  speedSlider.addEventListener("input", () => {{
    animSpeed = parseFloat(speedSlider.value);
    speedVal.textContent = animSpeed.toFixed(2) + "×";
  }});

  let clayMode = false;
  const btnClay = document.getElementById("btn-clay");
  btnClay.addEventListener("click", () => {{
    clayMode = !clayMode;
    btnClay.classList.toggle("clay-on", clayMode);
    btnClay.textContent = clayMode ? "PBR 복원" : "클레이 점검";
    pbrRegistry.forEach(({{ mesh, pbr, clay }}) => {{
      mesh.material = clayMode ? clay : pbr;
    }});
  }});

  window.addEventListener("resize", () => {{
    camera.aspect = wrap.clientWidth / wrap.clientHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(wrap.clientWidth, wrap.clientHeight);
  }});

  // --- Main Render Loop ---
  let lastTs = performance.now();
  function animate(ts) {{
    requestAnimationFrame(animate);
    const dt = Math.min(0.05, (ts - lastTs) / 1000);
    lastTs = ts;
    if (isPlaying) animTime += dt * animSpeed;
    updateDogPose(animTime);

    const desiredPos = new THREE.Vector3();
    const desiredLook = new THREE.Vector3();

    if (camMode === "pov") {{
      // First-person puppy eye-level POV looking forward from between the floppy ears!
      const eyeLocal = new THREE.Vector3(0, 0.33, 0.34);
      const lookLocal = new THREE.Vector3(0, 0.24, 1.45);
      desiredPos.copy(eyeLocal).applyMatrix4(dogRoot.matrixWorld);
      desiredLook.copy(lookLocal).applyMatrix4(dogRoot.matrixWorld);
      camPosSmooth.lerp(desiredPos, 0.22);
      camLookSmooth.lerp(desiredLook, 0.22);
      camera.position.copy(camPosSmooth);
      camera.lookAt(camLookSmooth);
    }} else {{
      if (camMode === "follow" || camMode === "closeup") {{
        const yOff = camMode === "closeup" ? 0.26 : 0.32;
        orbit.target.lerp(new THREE.Vector3(dogRoot.position.x, dogRoot.position.y + yOff, dogRoot.position.z), 0.12);
      }}
      desiredPos.set(
        orbit.target.x + orbit.radius * Math.sin(orbit.phi) * Math.sin(orbit.theta),
        orbit.target.y + orbit.radius * Math.cos(orbit.phi),
        orbit.target.z + orbit.radius * Math.sin(orbit.phi) * Math.cos(orbit.theta)
      );
      camPosSmooth.lerp(desiredPos, 0.14);
      camLookSmooth.lerp(orbit.target, 0.14);
      camera.position.copy(camPosSmooth);
      camera.lookAt(camLookSmooth);
    }}

    renderer.render(scene, camera);
  }}

  updateDogPose(0);
  dogRoot.updateMatrixWorld(true);
  requestAnimationFrame(animate);
}})();
</script>
</body>
</html>
"""

os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html)
print(f"Wrote {OUT_HTML} ({os.path.getsize(OUT_HTML)/1024:.1f} KB)")
