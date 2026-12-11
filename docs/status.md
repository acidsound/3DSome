# 프로젝트 진행 현황 및 검증 로그

- **기준 일시**: 2026-12-12
- **현재 게이트**: Stage 2 (4-View Clay Gate 통과, Geometry Lock 대기)

## 1. 완료된 작업

1. **로컬 3D 스택 설치 및 검증**: `wrong.systems` 스택(Sculta/Forma v0.4.6, Hullyeah v0.4.0, BoneDry v0.2.0, Rootcause v0.1.0, Jolteon v0.1.0, Clipen v0.6.0, Goal Planner v0.2.2)을 CPU 기본 백엔드로 격리 설치하고 파이프라인 스모크 테스트 완료.
2. **문제 진단 (v3 뷰어)**: `projects/playground-dog-slide/legacy-v3-viewer/playground_dog_slide.html`에서 다음 구조적 결함을 확인하고 국소 패치 대신 원칙 기반 재설계로 전환.
   - 강아지 귀 하단이 두개골과 분리되고 안쪽 귀 겹침으로 z-fighting 발생
   - 미끄럼틀 부품이 기준면·하중 경로 없이 조합되어 실재 불가능한 구조 형성
   - Three.js r128에서 `PMREMGenerator.fromScene()` 후 `pmrem.dispose()` 호출 시 `MeshStandardMaterial` 암전 버그 확인 및 제거
3. **4개 트랙 연구 및 스킬 명문화**: `docs/3d-craft-playbook.md` 작성 및 `skills/3d-craft-pipeline/` 스킬화 완료.
4. **v4 처음부터 재설계 (Stage 0 -> Stage 1 -> Stage 2)**:
   - `projects/playground-dog-slide/v4-stage2-clay/contract.json` 동결
   - `slide_v4.forma` 및 `dog_v4.forma` 작성 후 Stage 1 결정론적 오라클 반복 검증 통과

## 2. Stage 1 결정론적 검증 결과 (최종 통과본)

### `slide_v4.forma`
- `forma eval --strict --critique --scene` 통과 (`ok: true`)
- 파트별 검증:
  - `tower_structure`: `components=1`, `watertight=true`, `non_manifold=0`, `min_z=0.0`
  - `roof_assembly`: `components=1`, `watertight=true`, `non_manifold=0`, `min_z=2.54` (1차 검증에서 검출된 박공 벽체 분리 셸 해소)
  - `ladder_assembly`: `components=1`, `watertight=true`, `non_manifold=0`, `min_z=0.0`
  - `chute_assembly`: `components=1`, `watertight=true`, `non_manifold=0`, `min_z=0.0` (베지어 경로 연속 U-트로프 스윕 + 착지 지지대)
- `FLOATING_SHELL`: `0`건

### `dog_v4.forma`
- `forma eval --strict --critique --scene` 통과 (`ok: true`)
- 파트별 검증:
  - `dog_body`: `components=1`, `watertight=true`, `non_manifold=0`, `min_z=0.0` (베지어 튜브 몸통 + 테이퍼 다리 + 발바닥 접지)
  - `dog_head`: `components=1`, `watertight=true`, `non_manifold=0`, `min_z=0.3117` (귀 뿌리 두개골 심층 결합 + 전면 개방형 안쪽 귀 파임으로 내부 기포·z-fighting 완전 해소)
  - `dog_eye_l`, `dog_eye_r`: 각각 `components=1`, `watertight=true`, `non_manifold=0` (좌·우 분리 강체 안구)
  - `dog_nose`, `dog_collar`: 각각 `components=1`, `watertight=true`, `non_manifold=0`
- `FLOATING_SHELL`: `0`건

## 3. 다음 단계 (Stage 3)

1. Stage 2 클레이 4-뷰(`slide_v4_quad.png`, `dog_v4_quad.png`) 최종 동결(Geometry Lock)
2. `dog_v4.glb`에 BoneDry(CoR 스키닝) 기반 리깅·모션 적용 검토
3. 스타일라이즈드 PBR 수치 가드레일(알베도 50-240 sRGB, 러프니스 0.25-0.85, Khronos PBR Neutral/AgX, 2:1~4:1 Pixar 라이팅)로 Three.js 인터랙티브 뷰어 + 강아지 POV 재조립
