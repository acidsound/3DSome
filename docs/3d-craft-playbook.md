# 3D 제작·검증 헌법 (3D Craft & Verification Playbook)

눈대중으로 결함을 하나씩 지적해 최소 패치를 누적하는 **국소 패치 함정(Local Patch Trap)**을 막기 위해, 형태·유기체 모델링·스타일라이즈드 PBR·AI 3D 에이전트 검증 연구를 4개 트랙으로 종합한 실행 규범입니다.

## 1. 형태·비례·구조 장인 원칙 (아름다움 이전의 물리적 성립)

- **70/20/10 형태 위계와 70/30 여백 규칙**: [Neil Blevins — Primary, Secondary and Tertiary Shapes](http://www.neilblevins.com/art_lessons/primary_secondary_and_tertiary_shapes/primary_secondary_and_tertiary_shapes.htm)와 [Gleb Alexandrov — Big-Medium-Small](https://www.creativeshrimp.com/the-secret-of-high-quality-art.html)에 따라 전체 부피의 약 70%는 Primary(거시 실루엣), 20%는 Secondary(기능적 하위 조립체), 10%는 Tertiary(볼트·이음새)에 배분합니다. [Valve Dota 2 Character Art Guide](https://help.steampowered.com/en/faqs/view/0688-7692-4D5A-1935)와 [Blender Bros Hard Surface Visual Design Principles](https://s3.amazonaws.com/kajabi-storefronts-production/file-uploads/sites/173317/themes/2153141327/downloads/07cb0c-c647-f26f-4d53-c61b3dfaf4ba_Design_Principles_PDF.pdf)에 따라 표면의 70%는 눈이 쉬는 여백(Area of Rest), 30%는 기능적 접합부 디테일에 집중합니다.
- **실루엣과 형태 언어(Simplexity)**: [Disney — The Illusion of Life](https://www.researchgate.net/publication/319636961_The_illusion_of_life), [John Lasseter (SIGGRAPH 1987)](http://dx.doi.org/10.1145/37402.37407), [Walt Stanchfield — Drawn to Life](https://archive.org/details/drawntolife20gol0000stan), Pixar *Up*의 [Ricky Nierva "Simplexity"](https://pubhtml5.com/iytc/bcif/The_art_of_Up/), [Valve TF2 (NPAR 2007)](https://steamcdn-a.akamaihd.net/apps/valve/2007/NPAR07_IllustrativeRenderingInTeamFortress2.pdf)에 따라 단색 흑백 실루엣만으로 방향성과 형태가 판독되어야 합니다.
- **연속 하중 경로(Load Path)와 기준면(Datum) 조립**: [Francis D.K. Ching — Building Construction Illustrated](https://issuu.com/31221024457/docs/building_construction_illustrated) 기준에 따라 `데크 -> 보 -> 기둥 -> 기초`로 중력과 횡하중이 끊김 없이 지면에 도달해야 합니다. 모든 하위 파츠는 부모의 기준면·기준축에 구속(틈새 `0` 또는 의도된 `1-2 mm` 단차)하고, 이질 재료 경계는 칼라·브래킷·거셋·베이스 슈로 연결합니다.
- **날카로운 90도 모서리 금지**: 모든 노출 엣지에 물리적 베벨/챔퍼(실물 `1-3 mm` / 정규화 씬 `0.005-0.02` 유닛, 세그먼트 2 이상 또는 가중 노멀 + 30도 오토스무스)를 부여합니다.
- **v001 클레이 게이트**: [CAVE Academy VFX Modelling Pipeline](https://caveacademy.com/wiki/pipeline/vfx-pipeline/modelling-pipeline/) 및 [CG Lounge Lookdev Technical Guide](https://cglounge.studio/journal/lookdev-the-technical-guide)에 따라 무광 회색 점토 360도 턴테이블과 흑백 실루엣 통과 전에는 UV·텍스처·라이팅을 시작하지 않습니다.

## 2. 유기체 모델링(SDF·SubD)과 리깅 패턴

- **표현 패러다임 분기**: 유기체 매싱·스타일라이즈드 캐릭터는 SDF/폴리헤드럴 CSG + Manifold 메싱, 히어로 표정 캐릭터는 [Catmull-Clark SubD](https://www.cs.rpi.edu/~cutler/classes/advancedgraphics/S13/papers/derose_subdivision_98.pdf)([Pixar OpenSubdiv](https://www.opensubdiv.org/)), 하드서피스 구조물은 파라메트릭 B-Rep/CSG + 명시적 Mate를 사용합니다.
- **Cubic `smin`($C^2$)과 에이코날 보존**: [Inigo Quilez — Smooth Minimum](https://iquilezles.org/articles/smin/), [3D Distance Functions](https://iquilezles.org/articles/distfunctions/), [Interior Distance](https://iquilezles.org/articles/interiordistance/), [Normals for an SDF](https://iquilezles.org/articles/normalsSDF/), [3D SDF & Gradient](https://iquilezles.org/articles/distgradfunctions3d/)에 따라 $C^2$ 연속 Cubic `smin`을 우선 사용하고 $\|\nabla f\| = 1$을 깨는 비균일 스케일을 회피합니다.
- **Manifold Dual Contouring**: [Marching Cubes(1987)](https://www.semanticscholar.org/paper/Marching-cubes%3A-A-high-resolution-3D-surface-Lorensen-Cline/d92f735b0773b4e697e7e72798eccae2f647acd6)와 일반 [Dual Contouring(2002)](https://www.cs.rice.edu/~jwarren/papers/dualcontour.pdf)의 얇은 부위 핀치를 막기 위해 [Manifold Dual Contouring(2007)](https://www.semanticscholar.org/paper/Manifold-Dual-Contouring-Schaefer-Ju/6a37c1dcd7dfb67618170cd4655236ab52e4e6c7) 또는 watertight 폴리헤드럴 불리언을 사용합니다.
- **귀·눈·팔다리 무결점 결합**:
  - 귀 뿌리는 두개골 안쪽으로 깊게 박은 뒤 융합하고, 안쪽 귀는 겹친 별도 셸이 아니라 **전면 개방형 차집합(`cut`)** 또는 SubD 내부 익스트루드로 파내 z-fighting을 원천 차단합니다.
  - 안와는 여유 간극으로 파내고, 안구는 별도 강체 구로 분리합니다([Happy Jumping](https://www.shadertoy.com/view/3lsSzf)).
  - 스키닝은 [Optimized Centers of Rotation (SIGGRAPH 2016)](https://studios.disneyresearch.com/wp-content/uploads/2020/04/Real-time-Skeletal-Skinning-with-Optimized-Centers-of-Rotation.pdf)과 [Bounded Biharmonic Weights (SIGGRAPH 2011)](https://homes.cs.washington.edu/~jovan/papers/jacobson-2011-bbw.pdf) 조합을 기본으로 합니다.

## 3. 스타일라이즈드 PBR·Pixar 라이팅 수치 가드레일

- **물리 가드레일**: [Disney Principled BRDF(2012)](https://people.computing.clemson.edu/~ekp/courses/dpa8090/assets/papers/PBS_at_Disney.pdf), [BSDF(2015)](https://blog.selfshadow.com/publications/s2015-shading-course/burley/s2015_pbs_disney_bsdf_notes.pdf), [OpenPBR Surface v1.1.2](https://academysoftwarefoundation.github.io/OpenPBR/)([구현 논문](https://arxiv.org/html/2512.23696v1)), [Adobe PBR Guide Part 2](https://www.adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-2).
  - 비금속 알베도: **50-240 sRGB** (완화 시 30-240), 금속 F0: **180-255 sRGB**, 비금속 F0: 선형 2-5% (IOR ~1.5).
  - 스타일라이즈드 러프니스: **0.25-0.85** (재질 내부 편차 `+/- 0.08-0.15`).
- **Pixar 라이팅과 명도 그룹핑**: [Sharon Calahan (SIGGRAPH 1996)](https://lira.epac.to/DOCS-TECH/Graphics/Pixel%20Cinematography%20-%20A%20Lighting%20Approach%20for%20Computer%20Graphics.pdf), [Danielle Feinberg (TED 2016)](https://www.youtube.com/watch?v=Z1R1z9ipFnM), [Chris Brejon — Color Theory](https://chrisbrejon.com/cg-cinematography/chapter-2-color-theory/) / [Gestalt Theory](https://chrisbrejon.com/cg-cinematography/chapter-3-gestalt-theory/). Key:Fill `2:1`(코미디) ~ `4:1-8:1`(시네마틱), 따뜻한 키 + 차가운 하늘 필 + 림 라이트 + 아이 라이트, 흑백 변환 시 FG/MG/BG 명도 분리 확인.
- **Three.js 색 관리**: [Three.js r152+ Color Management](https://discourse.threejs.org/t/updates-to-color-management-in-three-js-r152/50791) 기준 `map` 바인딩 시 `material.color = 0xffffff`, 컬러 맵 `SRGBColorSpace`, 데이터 맵 `NoColorSpace`, 톤매핑은 [Khronos PBR Neutral](https://github.com/KhronosGroup/ToneMapping/blob/main/PBR_Neutral/README.md) 또는 AgX 우선.

## 4. AI 3D 에이전트 스킬과 3단계 자동 검증 루프

- **근거 연구**: [BlenderGym (CVPR 2025)](https://arxiv.org/abs/2504.01786), [3DCodeBench (2026)](https://arxiv.org/abs/2606.01057), [SEIG (2026)](https://arxiv.org/abs/2606.02580), [Iterative Visual Thinking / IVT (2026)](https://arxiv.org/html/2606.13156v1), [aDSL (2026)](https://arxiv.org/abs/2608.17975), [Procedura (2026)](https://arxiv.org/abs/2608.26238), [DrawScore (2026)](https://arxiv.org/abs/2611.24681), [Sculta](https://github.com/wrong-nebula/sculta), [Jolteon](https://github.com/wrong-nebula/jolteon), [BoneDry](https://github.com/wrong-nebula/bonedry), [ModelRift/openscad-skill](https://github.com/ModelRift/openscad-skill/), [forgent3d-skills](https://github.com/forgent3d/forgent3d-skills), [BlenderMCP](https://github.com/ahujasid/mcp-for-blender).
- **Stage 0 (계약 동결)**: 부품·바운딩 박스·관계형 Mate를 JSON으로 고정하고 `위상·결합 -> 2차 형태 -> 재질·UV -> 라이팅` 단계 잠금 적용.
- **Stage 1 (결정론적 하드 게이트)**: VLM 호출 전 `--strict` 폐곡면/다양체 검사, `lint --json` 접촉 그래프 검사(분리 섬 `0`개), 3면도 은선 검사 통과 필수.
- **Stage 2 (분리된 멀티뷰 클레이 VLM 크리틱)**: 4-뷰 정사영 클레이 시트를 독립 Verifier로 평가해 사이클당 단일 결함 1개만 수정, 매 수정마다 Stage 1 전체 재실행, 최대 2-3회 제한.
