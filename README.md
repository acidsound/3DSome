# 3DSome

구조적 계약(Stage 0)과 결정론적 기하 검증 오라클(Stage 1), 4-뷰 클레이 게이트(Stage 2)를 거쳐 고품질 스타일라이즈드 3D 에셋·씬을 제작하고, 그 원칙을 재사용 가능한 AI 에이전트 스킬로 명문화해 나가는 프로젝트입니다.

## 현재 상태 (2026-12-12)

- **스킬 명문화 완료**: `skills/3d-craft-pipeline/`에 4단계 Stage-Locked 파이프라인과 조립 계약 템플릿, 수치 가드레일 레퍼런스를 정리했습니다.
- **놀이터 미끄럼틀 + 강아지 v4 재설계 (Stage 2 클레이 게이트 통과)**:
  - `slide_v4`: 4개 파트 모두 `components=1`, `watertight=true`, `non_manifold=0`, 기둥·사다리·착지대 모두 `z = 0.0` 접지.
  - `dog_v4`: 6개 파트 모두 `components=1`, `watertight=true`, `non_manifold=0`, 발바닥 `z = 0.0` 접지, 귀 분리 및 안쪽 귀 z-fighting `0`건.
- **다음 단계**: Stage 2 클레이 형태 동결(Geometry Lock) 확인 후 Stage 3(스타일라이즈드 PBR·Pixar 라이팅·강아지 POV Three.js 씬) 진입.

## 저장소 구조

```text
3DSome/
├── README.md
├── docs/
│   ├── 3d-craft-playbook.md          # 4개 트랙 연구 종합: 3D 제작·검증 헌법
│   └── status.md                     # 현재 진행 현황, Stage 1/2 검증 로그, 의사결정 기록
├── skills/
│   └── 3d-craft-pipeline/            # 재사용 가능한 3D 제작·검증 에이전트 스킬
│       ├── SKILL.md
│       ├── assets/
│       │   └── assembly-contract.template.json
│       └── references/
│           └── craft-rules.md
└── projects/
    └── playground-dog-slide/
        ├── v4-stage2-clay/           # Stage 0~2 재설계 계약·소스·GLB·4뷰 클레이·3면도 SVG
        └── legacy-v3-viewer/         # 구조적 문제 진단의 출발점이 된 v3 Three.js 뷰어
```
