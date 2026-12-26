# 🐟 붕어빵 뒤집기 타이밍 (bungeoppang-flip.html) v1.0.0 — Day4 구현·배포 보고

- 배포: GitHub Pages `https://stepbystep-sketch.github.io/playground/bungeoppang-flip.html` (HTTP 200) — 2026-12-26 17:10:12 KST 반영
- 허브: `https://stepbystep-sketch.github.io/playground/` — **LIVE 9 · 준비중 18** (27장 = LIVE 9 + 준비중 18), 박자·반응 `LIVE 2/5`(2번째 LIVE)
- 커밋: `2a3c32a` (main → origin/main) · 라이브 sha256 `1e0d510840237b13…` = 로컬 일치, 허브·홈데이터·auth·firestore.rules·썸네일·about도 라이브 일치
- 검증: **로컬 135/135 PASS**(17:08:29) · **라이브 135/135 PASS**(17:10:35) — `playground/tools/verify-bungeoppang-flip-{local,live}.json`
- 스크린샷: `screenshots/playground-bungeoppang-flip-{local,live}/` (375 로비·플레이·375×667 원스크린·Phase 3·결과 + 결과 카드 1080×1350 + 다운로드 PNG + 허브 1280/375 + 데스크톱 1280×720 + Firebase 규칙 게시 화면)
- 기준: AI 팀 게시판 `대화` **1086행**(12/26 점검·분담) · **1087행**(제미나이 명세 v1.0 · 데이터 434행) · **1088행**(Muse 채택·구현 착수)
- Firestore 규칙: `playground/tools/firestore.rules`에 `bungeoppang_flip` 추가 → **Firebase 콘솔(stepbystep-playground · (default)) 게시 완료** (2026-12-26 17:14 KST history 최상단 `오늘 • 5:14 오후`, 재로드 후 편집기 텍스트 sha256 `4bdedb3e45d64c6c…` = 로컬 파일과 일치(6,893자·155줄) · 스크린샷 `fb-rules-published.png`)

## 1. 변경 파일

| 파일 | 내용 |
|---|---|
| `playground/bungeoppang-flip.html` | **신규** — 단일 HTML·Vanilla JS·자체 벡터 Canvas(무쇠틀·붕어빵) + Web Audio API 합성음. 외부 코드·스프라이트·음원·상표 복제 0 |
| `playground/assets/playground-home-data.js` | 박자·반응의 COMING SOON placeholder `beat-timing`(네온 비트 타이밍 컷) 자리를 **`bungeoppang-flip` LIVE**로 전환(href `bungeoppang-flip.html`, moduleKey `bungeoppang_flip`, extra 배지 `박자·반응 2번째 LIVE`), `updated: 2026-12-26` — 총 27장·LIVE 9·준비중 18 유지 |
| `playground/index.html` | 정적 문구 `LIVE 9 / 준비중 18`·필터 `전체 27·LIVE만 9`·드로어 요약, title/description/og 갱신(LIVE 9종·붕어빵 추가), `recordRows`에 `bungeoppang_flip` 로컬 기록 4줄(최고 점수·최고 콤보·완벽 구이·주문 완료) |
| `playground/assets/playground-auth.js` | **가산만**(기존 8종 동작 무변경) — `BOARDS.bungeoppang_flip`(단일 보드 · kind `score` = 최고 점수), `LOCAL_BOARD_MAP.bungeoppang_flip`, `localPayloadFor`/병합부 `gameKey` 전용 분기(`pg_records_v1.games.bungeoppang_flip` 객체 → `bestScore`로 **Math.max 병합**·서버가 더 높으면 로컬로 회수 · detail `max_combo·perfect·orders·grade`), `formatValueText` → `최고 N점`, 모듈 VERSION 1.1.0 유지 |
| `playground/tools/firestore.rules` | `isScoreBoard`에 `b == 'bungeoppang_flip'` + 주석(boardId 목록·상한 100,000 = 최고 점수). 보드 `scores/bungeoppang_flip/entries/{uid}` · metric `score` · `mode 'all'` |
| `playground/assets/home/thumb-bungeoppang-flip.webp` | LIVE 카드 대표 이미지 **640×480 WebP(34,146B)** — `tools/build_bungeoppang_flip_thumb.py` 자체 제작(HTML/CSS·SVG 렌더) |
| `playground/about.html` | 소개 페이지 `LIVE 8종 → LIVE 9종` 문구 + 붕어빵 뒤집기 타이밍 항목 추가(같은 날 추가된 소개 페이지와 정합) |
| `sitemap.xml` | `bungeoppang-flip.html` lastmod 2026-12-26 추가 |
| `playground/tools/verify_bungeoppang_flip.py` | 로컬·라이브 전수 검증 스크립트(135 체크) |
| `playground/tools/build_bungeoppang_flip_thumb.py` | LIVE 썸네일 생성 스크립트 |

기존 LIVE 8종 게임(`brain-snap.html`·`brain-levels.js`·`neon-ladder.html`·`tail-cut-snake.html`·`classic-snake.html`·`stopwatch-5s.html`·`newyear-card.html`·`bomb-timer.html`·`sweet-potato-volley.html`)과 `playground-shared.js/.css`·`ads.txt`·`privacy.html`은 **sha256 13/13 불변**(검증 `frozen_files_unchanged` PASS). 난이도 수치·기존 게임 무변경. 새 가입·결제·개인정보 수집 0.

## 2. 확정 명세 구현 (1086~1088행 · 제미나이 명세 v1.0)

- **게임 키/경로**: `bungeoppang_flip` · `playground/bungeoppang-flip.html` · 박자·반응 · 100% 무제한·게스트 우선·`adMode=own`·AdSense head 스니펫·`/privacy.html` 푸터
- **첫 화면(로비)**: 1줄 룰 `빈 틀 탭으로 반죽 붓기 → 황금 구간(★)에서 탭해 뒤집기/완성! 60초 안에 주문을 처리하세요` · 속재료 토글(🔴 팥 기본값 / 🟡 슈크림) · `🐟 붕어빵 굽기 시작 (60초) →` 대형 버튼 · 내 최고기록 보드 · 규칙·판정 안내
- **2스텝 상태 머신**: `EMPTY →(탭) SIDE_A(앞면, p 0→1) →(탭) SIDE_B(뒷면, p 0→1) →(탭) 완성` · UNDER는 **0.25s 경고 흔들림** 후 SIDE_B 전환(완성 시 최대 등급 UNDER 고정) · BURNT는 **0.6s 청소** 후 EMPTY · 양면 PERFECT=황금 완벽 `+120 × 콤보 배수(+30×콤보)` · PERFECT+GOOD/양면 GOOD=노릇 완성 `+70`(콤보 유지) · 한 면 이상 UNDER=덜 익음 `+20`(콤보 리셋) · BURNT `−30`(콤보 리셋)
- **난이도 곡선 60초 3페이즈**: Phase 1(0~20초) 틀 3 · 4.2초 · GOOD 0.50~0.88 · PERFECT 0.62~0.78(16% · 0.67초) / Phase 2(20~42초) 틀 4 · 3.5초 · GOOD 0.54~0.86 · PERFECT 0.64~0.77(13% · 0.46초) / Phase 3(42~60초) 틀 6 · 2.9초 · GOOD 0.58~0.84 · PERFECT 0.66~0.76(10% · 0.29초) — 굽기 속도 실측 0.2381 / 0.2857 / 0.3448 per 1s, 게이지 구간·★ 마커 실시간 갱신
- **주문 카드(플러스원①)**: 상단 최대 3장 대기열 · 🔴 팥 / 🟡 슈크림 1~4마리(Phase 1 1~2마리 단일 맛 위주 → Phase 2 2~3마리 혼합 → Phase 3 2~4마리 혼합 + 35% 🌟 황금 1.5×) · 맨 앞 주문 매칭 수량 차감 · 완료 **+150**(황금 주문 **+225**) · 불일치 시 굽기 점수만 지급 + 토스트 `주문: 🟡 슈크림 1!` · 완료 시 대기열 자동 보충(최대 3장)
- **황금 콤보(플러스원②)**: PERFECT 연속 시 1×→2×→3×→4×→5× 상한(실측 이득 120·240·360·480·750 → 6콤보 780(5× + 30×6)) · **5콤보 이상** 틀 테두리 `.aura` 장인 불꽃 애니메이션 + HUD `🔥×5` flame + 토스트 · GOOD 완성은 콤보 유지 · UNDER/BURNT는 콤보 리셋(오라 해제 실측)
- **결과 카드(플러스원③)**: 1080×1350 PNG(다운로드 실측 1,090,345B · 파일명 `bungeoppang-flip-2820점-줄서는포장마차.png`) — 점수·최고 콤보·완벽 구이·주문 완료·장인 등급 5단계(`<800 초보 알바 / 800 동네 붕어빵집 / 1,800 줄 서는 포장마차 / 3,000 겨울 간식 마스터 / 4,500 전설의 황금 붕어빵 장인` 경계 10건 실측)·NEW BEST! 배지 · 놀이터 URL · 저장·공유
- **시각·색맹 보조**: 연노란 반죽 → 노릇(GOOD) → 반짝이는 황금 + ★ 마커(PERFECT) → 붉은 점멸·연기(0.84~1.00) → 까맣게 탐 · 속재료 점(🔴/🟡)·앞/뒷면 라벨·뒷면은 상하 반전 일러스트
- **기록**: `pg_records_v1.games.bungeoppang_flip` = `{ bestScore, bestCombo, perfectCount, ordersCleared, grade, plays, lastScore, lastDate, bestDate, updatedAt }` · `MY BEST` 칩 · 로비 내 최고기록 보드 · 결과 NEW BEST · Math.max 병합(`bestScore`·`bestCombo` 최대, `perfectCount`·`ordersCleared` 누적) · 허브 상세 패널 기록 4줄
- **GA4(`G-958D5B9T8Y`) 4종**(실측): `bf_start`(ad_mode·version) / `bf_order_clear`(order_size·golden·bonus·phase·combo) / `bf_finish`(score·max_combo·orders·grade) / `bf_card_save`(method download·share · score·grade) + 허브 경유 `module_enter`(module `bungeoppang_flip`) — 개인정보·닉네임 전송 0

## 3. 판정 게이트 4종 — Playwright 실측 결과 (로컬·라이브 동일 PASS)

| 게이트 | 항목 | 실측 결과 |
|---|---|---|
| ① 시간 판정·dt 클램프 | **경계값 3페이즈 25케이스** | Phase 1: 0.499 UNDER / 0.50 GOOD / 0.62 PERFECT / 0.78 PERFECT / 0.781 GOOD / 0.88 GOOD / 0.881 BURNT · Phase 2: 0.539 UNDER / 0.54 GOOD / 0.64·0.77 PERFECT / 0.771·0.86 GOOD / 0.861 BURNT · Phase 3: 0.579 UNDER / 0.58 GOOD / 0.66·0.76 PERFECT / 0.761·0.84 GOOD / 0.841 BURNT — 불일치 0 |
| | **실제 탭 판정** | 앞면 0.50→GOOD, 0.62→PERFECT, 0.78→PERFECT, 0.30→UNDER(0.25s 흔들림 실측 240ms까지 shake 유지→260ms에 sideB) · 뒷면 0.78→PERFECT, 0.79→GOOD, 0.70→PERFECT |
| | **dt 클램프** | `tickRaw(5000)` → `roundMs +50`만 증가(`lastRawDtMs 5000`·`lastDtMs 50`·`clamped true`) |
| | **자동 탐 0.6s 청소** | p=0.88 유지 시 미탐 → 다음 tick(0.881)에서 BURNT·점수 정확히 −30·토스트 `탄 붕어빵! −30 · 콤보 리셋` → 590ms 뒤 아직 burnt → 620ms에 EMPTY · p=1.001도 BURNT |
| ② 연타 잠금·단일 바인딩 | **틀별 220ms** | 탭 직후·219ms 재탭 차단(`debounceBlocked +1`·상태 유지) → 220ms 경과 탭 허용(뒤집기 성공) |
| | **pointerdown 단일** | 틀에 `click` 단독 이벤트 → taps 0·상태 불변 · `pointerdown(touch)` 1회 → taps +1·EMPTY→SIDE_A 1회만 |
| ③ visibilitychange | **자동 일시정지** | hidden → `mode=paused`·`pausedBy=visibility`·오버레이 표시 · 정지 중 `advance(3000)`에도 roundMs·모든 틀 p 불변 · visible 복귀 시에도 일시정지 유지 + `⏸ 일시정지 / ▶ 계속하기` 문구 · `#resumeBtn` 클릭 → playing·타이머 재개 |
| ④ 375×667 원스크린 | **스크롤 0** | scrollWidth 375=innerWidth · scrollHeight 667=innerHeight |
| | **겹침 0·순서** | HUD(4~56) → 주문바(62~120) → 그리드(126~601) → 속재료(607~659)·틀 6개 177×154(≥44) · 속재료 176×52 · 일시정지 44×44 · 틀 간 겹침 0 · 상태·주문 텍스트 잘림 0 |
| | **375×812·1280×720** | 375×812 스크롤 0 · 1280×720 3×2 그리드(틀 343×250)·스크롤 0 |

## 4. 동결·허브

- 동결 13/13 sha256 불변 (기존 LIVE 8종 + 공용 JS/CSS + ads.txt + privacy.html)
- 허브: `LIVE 9 · 준비중 18`(전체 27) · LIVE 9종 = 기존 8종 + `bungeoppang-flip` · 박자·반응 `LIVE 2/5` · 상세: `LIVE` + `박자·반응 2번째 LIVE` 배지 · CTA `지금 플레이 →` → `bungeoppang-flip.html` · 썸네일 640×480 · 커뮤니티 랭킹 버튼 · 내 최고기록 4줄(시드 기록으로 표시 확인) · LIVE만 필터 9종 · 375 모바일 컴팩트 리스트 포함 · 소개 페이지 LIVE 9종 갱신 · sitemap 항목 추가

## 5. 판단 기록 (팀 확인용)

- **준비중 −1 처리**: 명세 "LIVE 8→9(준비중 −1)"에 맞춰 총 카드 27장을 유지하도록 박자·반응의 COMING SOON placeholder `beat-timing`(네온 비트 타이밍 컷) 자리를 `bungeoppang-flip` LIVE로 전환했습니다(Day2 폭탄·Day3 배구가 placeholder를 LIVE로 바꾼 방식과 동일). `네온 비트 타이밍 컷`을 유지하고 새 카드를 추가하길 원하면 `playground-home-data.js` 1항목 복원만으로 28장(LIVE 9·준비중 19)이 됩니다.
- **주문 매칭 규칙 해석**: 명세 문구("완성된 붕어빵이 맨 앞 주문의 필요 속재료와 일치하면 수량 차감")를 따라 덜 익음(UNDER) 완성이라도 속재료가 맞으면 주문 수량을 차감합니다. 탄 붕어빵(BURNT)은 폐기라 차감하지 않습니다.
- **점수 하한**: 탐 −30은 그대로 적용하되 방문자 랭킹 제출값은 `Math.max(0, bestScore)`로 보냅니다(Firestore 규칙 value ≥ 0).
- **콤보 배수 정의**: n번째 연속 PERFECT에 `120 × min(5, n)` + (n≥5) `30 × n`.
