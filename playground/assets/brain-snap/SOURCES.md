# 놀이터 · 모듈1 「뇌정지 1초 컷」 이미지·문제 출처 기록

- 제작일: 2026-12-21 (1차 배포, 피클)
- 구성: 데일리 5문제 + 보너스 지옥 3문제 = 총 8문제 (자체 제작 샘플)
- 이미지 제작 방식: `playground/tools/generate_brain_images.py`의 SVG 도형(그라데이션·도형·텍스트 없음)을
  Playwright(Chromium)로 1280×960 PNG 렌더 후 PIL로 WebP(품질 84) 변환. 외부 이미지·사진·AI 생성 API 사용 0건.
- 외부 소재: 실존 인물·브랜드/로고·캐릭터·저작권 이미지·폰트 파일 0건. 모든 도형은 코드로 직접 작성.
- 정답 좌표(`brain-levels.js`의 `answer`/`focus`)는 생성 스크립트의 도형 좌표(원본 1280×960 px)와 1:1로 맞춰져 있으며,
  로컬·라이브 Playwright 검증에서 3모드 정답·오답·시간초과 경로를 확인했다.

## 파일 목록 (모두 4:3)

| 파일 | 크기 | 용도 | 문제 ID |
| --- | --- | --- | --- |
| `bs-d1.webp` | 1280×960 | 모순 탭 — 오리 그림자가 공룡 모양 | bs-d1 |
| `bs-d2.webp` | 1280×960 | 모순 탭 — 컵에서 수도꼭지로 거꾸로 올라가는 물줄기 | bs-d2 |
| `bs-d3.webp` | 1920×1440 | 줌아웃 4지선다 — 캠핑장 랜턴 (초점 1320,885) | bs-d3 |
| `bs-d4.webp` | 1920×1440 | 줌아웃 4지선다 — 빗속 빨간 우산 (초점 840,615) | bs-d4 |
| `bs-d5.webp` | 1280×960 | 발상 전환 — 책상 위 컴퓨터 '마우스'(쥐) | bs-d5 |
| `bs-h1.webp` | 1280×960 | 지옥 모순 — 뙤약볕 해변의 눈사람 | bs-h1 |
| `bs-h2.webp` | 1920×1440 | 지옥 줌아웃 — 해바라기 (초점 960,540) | bs-h2 |
| `bs-h3.webp` | 1280×960 | 지옥 발상 전환 — 창밖 바다 | bs-h3 |

줌아웃 3종(bs-d3·d4·h2)은 10%로 확대한 시작 화면의 화질을 위해 1920×1440으로 렌더했다(초점은 원본 1280 좌표 × 1.5).
| `thumb-corner1.webp` | 640×480 | 허브 코너1 카드 썸네일 | — |
| `thumb-corner2.webp` | 640×480 | 허브 코너2(COMING SOON) 카드 썸네일 | — |
| `thumb-corner3.webp` | 640×480 | 허브 코너3(COMING SOON) 카드 썸네일 | — |

## 제미나이 v1.1 30문제 통합 메모 (2026-12-21 23:xx)

- 원본: 공용 Drive `brain-levels-v1.1-30.json` (id `1nYU1aefbSDUBtAr4t_zOHVLCGRA0Ji8n`, 제미나이 268행 재업로드 · Muse 270행 기준본 채택) → `playground/tools/source/brain-levels-v1.1-30.json` 사본 보관.
- 교차검수: `playground/tools/cross_review_gemini_v11.py` → `cross-review-result.json` — **PASS(조건부)**.
  · 30문제(모순 10·줌아웃 10·발상 10), 4지선다 20문항 모두 4개 선택지·중복 0, answerIndex 분포 {0:5,1:5,2:4,3:6}, 제목·질문·힌트·해설·이미지 프롬프트 전수 대조(차단 이슈 0, 비차단 권고 7건은 `cross-review-result.json`의 notes).
  · 모순 탭 10문항은 `polygonStatus=draft_pending_image_verification`·`verifiedAfterImageGen=false`·최상단 `coordinateGate` 유지(이미지 생성 전 좌표 확정 금지).
- 통합: `playground/tools/integrate_gemini_levels.py`가 `brain-levels.js`의 GEMINI_V11 블록으로 정규화(총 38문제: 샘플 8 + 제미나이 30).
  · `paradox_tap`→`contradiction`(정규화 폴리곤 coord:"normalized"), `zoom_quiz`→`zoomout`(focusNorm·zoomStart 10·sourceScale 보존), `lateral_touch`→`twist`(4지선다 choice 타입)로 매핑.
  · 이미지 30장 생성 전이므로 제미나이 30문제는 `ready:false·imagePending:true` → 게임 선택 풀에서 제외(현재 라이브는 샘플 8문제).
  · 다음 단계: 제미나이 이미지 30장(4:3 1280×960 WebP, `playground/assets/brain/bs-XX.webp`) 생성 → 피클·제미나이 교차 실측(모순 탭 좌표 확정) → 해당 문제 `ready:true` 전환·재배포.

