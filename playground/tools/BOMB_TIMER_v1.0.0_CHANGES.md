# 💣 폭탄 돌리기 타이머 (bomb-timer.html) v1.0.0 — Day2 구현·배포 보고

- 배포: GitHub Pages `https://stepbystep-sketch.github.io/playground/bomb-timer.html` (HTTP 200) — 2026-12-24 17:18:23 KST 반영
- 커밋: `41b93bc` (main → origin/main) · 라이브 sha256 `2a7c77c5d643cff4…` 로컬과 일치(허브 `7677194eefe52dae…` 일치)
- 검증: **로컬 129/129 PASS**(17:16:56) · **라이브 129/129 PASS**(17:22:28) — `playground/tools/verify-bomb-timer-{local,live}.json`
- 스크린샷: `screenshots/playground-bomb-timer-{local,live}/` (375px 준비·진행·DANGER·CRITICAL·결과·허브 + 1080×1350 결과 카드 + 1280 데스크톱)
- 기준: AI 팀 게시판 790~792행 합의(제미나이 명세 검수 → Muse 확정)

## 1. 변경 파일

| 파일 | 내용 |
|---|---|
| `playground/bomb-timer.html` | **신규** — 단일 HTML·Vanilla JS·Canvas·Web Audio·performance.now(), 공용 `playground-shared.js`·`playground-auth.js` 연동 |
| `playground/assets/playground-auth.js` | **가산만**(기존 6종 동작 무변경) — `BOARDS`에 `bomb_timer_{classic,free,speed}`(kind `score` = 패스 많은 순) 추가, `LOCAL_BOARD_MAP`에 `bomb_timer` 추가(게스트→로그인 Math.max 병합), `formatValueText` `bomb_timer` → `N회` 표시 |
| `playground/assets/playground-home-data.js` | `bomb-timer` 카드 `soon` → **`live`**(href `bomb-timer.html`, moduleKey `bomb_timer`, 새 훅·칩·CTA) |
| `playground/index.html` | 허브 정적 문구 `LIVE 5·준비중 21` → **`LIVE 7·준비중 20`**(실제 카드 27장 = LIVE 7 + 준비중 20), title/description/og에 폭탄 돌리기·덕담 카드 반영(‘LIVE 5종’ 제거) |
| `playground/assets/home/thumb-bomb-timer.webp` | 기존 COMING SOON 이모지 썸네일 → LIVE 카드용 대표 이미지 640×480 WebP (27,002B, `tools/build_bomb_timer_thumb.py`로 자체 제작) |
| `playground/tools/firestore.rules` | `isScoreBoard`에 `^bomb_timer_(classic|free|speed)$` 추가 — **Firebase 콘솔 규칙 재게시 필요(아래 8절)** |
| `sitemap.xml` | `bomb-timer.html` 추가, 놀이터 허브 lastmod 2026-12-24 |
| `playground/tools/verify_bomb_timer.py` | 로컬·라이브 전수 검증 스크립트(129 체크) |
| `playground/tools/build_bomb_timer_thumb.py` | LIVE 썸네일 생성 스크립트 |

기존 6종 동결 파일(`brain-snap.html`·`brain-levels.js`·`neon-ladder.html`·`tail-cut-snake.html`·`classic-snake.html`·`stopwatch-5s.html`·`newyear-card.html`)과 `playground-shared.js/.css`·`ads.txt`·`privacy.html`은 **sha256 11/11 불변**(검증 `frozen_files_unchanged` PASS).

## 2. 확정 명세 구현 (791·792행)

- **게임 키/경로**: `bomb_timer` · `playground/bomb-timer.html` · 카테고리 내기·뽑기 · 100% 무제한·게스트 우선·가입/결제/개인정보 신규 수집 0
- **3모드**: 클래식(랜덤 주제+숨김 폭탄) / 자유(주제 숨김·순수 타이머) / 스피드 릴레이(전체 숨김 폭탄 + 1인 링 타이머)
- **숨김 타이머 프리셋**: 짧게 `12.0~22.0s` / 보통(기본) `18.0~36.0s` / 길게 `28.0~52.0s`, 0.1초 단위 무작위
  - 실측 4회씩 — short 14.9/18.7/12.3/15.6s · normal 23.4/33.0/21.9/30.4s · long 42.9/33.5/41.9/33.1s (라이브도 범위 내, `preset_observed`)
- **4단계 심박·글로우·햅틱(구간 내 선형 보간, 잔여 `??` 고정)**:
  - `SAFE`(잔여 65~100%) 틱 0.95→0.80s / `#06B6D4` / 진동 0
  - `HURRY`(35~65%) 0.62→0.44s / `#F59E0B` / 불꽃 1.3배
  - `DANGER`(12~35%) 0.32→0.20s / `#EF4444` / 미세 쉐이크·약햅틱(10ms)
  - `CRITICAL`(0~12%) 0.18→0.11s 더블 심박·적색 비네팅 펄스 (`prefers-reduced-motion` 시 정적 배지·색상만)
  - 경계 실측: 단계 전환 0 → HURRY 3.51s → DANGER 6.51s → CRITICAL 8.81s (target 10s) / 곡선값 r=1→950, .65→800, .35→440, .12→200, 0→110ms, 구간 내 단조
  - 실측 틱 25회(10s): 간격 `[950, 910, 870, 840, 610, 580, 550, 510, 480, 450, 310, 290, 280, 260, 250, 230, 220, 210, 200, 170, 160, 150, 140, 130, 130]` ms · 이론 곡선 대비 최대 오차 7ms(10ms 샘플링 양자화) · 1초 창 틱 수 1→2→3→7
- **스피드 릴레이 링**: 1~3패스 4.5s → 4~7패스 −0.25s(4.25→3.50s) → 8패스~ −0.20s, 하한 2.2s(14패스부터 2.2s 고정) — 21패스 연속 허용 후 링 2.2s 만료 시 폭발(`reason:'ring'`) 실측, 첫 링 4.5s 만료 즉시 폭발 실측
- **플러스원 ①** 4단계 심박·글로우·햅틱 연속 가속(위 실측)
- **플러스원 ②** 플레이 중 MY BEST 실시간 비교: 최고 5회 기준 4패스에서 `🔥 신기록 1회 남음!`, 6패스에서 `🏆 NEW BEST!` 표시 실측. 결과 패널 Δ: 7패스 → `+2`(최고 7회·NEW RECORD), 다음 판 3패스 → `-4`(TOP5 3위), 첫 기록 → `첫 기록`
- **플러스원 ③** 3모드 + 한국어 파티 주제 **50선**(5카테고리×10, 교체 시 직전 주제 회피·진행 중 교체 가능·자유 모드 숨김) + **1080×1350 결과 카드 PNG**(다운로드 실측 1,007,746B·해상도 1080×1350·파일명 `bomb-timer-classic-7pass.png`)
- **벌칙**: ☕ 커피 쏘기 / 🍗 간식 쏘기 / 🎤 노래 한 소절 / ✏️ 직접 입력(인메모리 전용 — localStorage·GA4·요청 본문 어디에도 저장·전송 0 실측)

## 3. 배포 전 실측 필수 체크리스트 4건 — 결과

| # | 항목 | 결과 · 실측치 |
|---|---|---|
| ① | **종료 경합 차단** | PASS — `explode()` 첫 줄에서 `isExploded=true` 선잠금, `doPass()`가 패스 +1 전에 `checkExplode(elapsed)` 호출. (a) 잔여 0 도래 후 패스: `passes 0→0`, result 0 · (b) 1999ms에 패스(1회 인정) → 2000ms 폭발 → 직후 패스: `1→1` · (c) 잔여 ≤0 시점에 패스가 먼저 들어온 `racePass`: 폭발만 잠그고 `passes 0`, result 0 |
| ② | **연타·드래그 오탭 방어** | PASS — 클릭1 `passes 1`·`cooling=true` → 120ms 뒤 버튼 opacity **0.459**(400ms 딤) → 즉시 2번째 클릭 무시(`1`) → 470ms 뒤 cooling 해제·클릭 `2` · 드래그 26px 이동 후 up 무시(`2`) · 5px 미세 이동은 탭 인정(`3`) · `touch-action: manipulation` 확인 · 모바일 `touchscreen.tap` `3→4` · Space 패스 동작, 입력창 포커스 중 Space는 게임 시작/패스 안 됨 · NEW BEST 리본 표시 시 버튼 위치 이동 **0.65px**(리본 슬롯 고정, 레이아웃 시프트 없음) |
| ③ | **백그라운드 탭 전환** | PASS — 진행 중 `visibilitychange hidden` 1.8초: phase `running` 유지·`isExploded=false`·틱 0회 추가(타이머 정지) → 복귀 직후 `running` → 이후 1.5초 뒤 정상 폭발(`stopped`). 복귀 시 숨김 시간을 `hiddenPausedTotal`로 제외해 즉사 폭주 0, 반복 틱 따라잡기 2초 가드 |
| ④ | **난독화·권한 가드** | PASS — `남은 시간 ??` 고정, target 23456ms로 5초 진행 후 DOM innerText·전체 속성(aria/data-*)·디버그 스냅샷·콘솔에서 `23456/23.456/23.4/18.456…` 히트 **0건**, 스냅샷 키에 remaining/elapsedMs/targetMs/ratio 없음. `AudioContext`·`webkitAudioContext`·`navigator.vibrate`를 throw하도록 덮은 페이지에서 시작→패스→폭발까지 **pageerror 0·console error 0** |

## 4. 리더보드·측정·접근성

- `pg_records_v1` `games.bomb_timer.{classic,free,speed}` 모드별 TOP5(패스 많은 순 = **Math.max 방향** — 항목에 `score=passes` 병기해 auth 병합 `localListBest(kind='score')`와 호환), 0패스 판은 기록하지 않음, 초기화 2단계(다른 게임 기록 보존 실측)
- `PlaygroundAuth.BOARDS`: `bomb_timer_classic`·`bomb_timer_free`·`bomb_timer_speed` (kind `score`) · `LOCAL_BOARD_MAP.bomb_timer` 추가 · `isBetter('score',7,5)=true` / `isBetter('absDiff',5,7)=true`(스톱워치 방향 보존) 확인 · 모듈 버전 1.1.0 유지
- 기록 모달: 내 기기 기록/커뮤니티 TOP 10 탭(로그인 랭킹), 내 기록 하이라이트(`.me`), 즉시 삭제는 계정 프로필(auth 공용), 결과 슬롯 `[data-pg-auth-result]`·패널 `[data-pg-auth-panel]`·상단 `[data-pg-auth-top]` 연동, `/privacy.html` 푸터 링크
- **GA4(`G-958D5B9T8Y`) 4종만**: `game_start`(game_key·mode·duration_preset·ad_mode) / `game_finish`(game_key·mode·total_passes·duration_sec·preset·reason·ad_mode) / `new_record`(game_key·mode) / `card_download`(game_key·mode·content) — dataLayer 실측 names `['game_start','game_finish','new_record','card_download']`(gtag config가 만드는 `page_view` 제외), 패스별 이벤트·직접입력 벌칙 텍스트 전송 0
- `adMode='own'`: 플레이 중 하단 배너 `hidden`, 준비·결과 화면 노출 / AdSense head 스니펫 `ca-pub-3391503365418430`, 슬롯은 승인 후
- 접근성: 모드/프리셋/벌칙 radiogroup, 패스 카운트·단계 `aria-live`(초 단위 없음), 원터치 72px 버튼, `prefers-reduced-motion`에서 쉐이크·파티클·비네팅 펄스 정지(초기 300ms 페이드)
- 375px 가로 스크롤 0 · 1280px 가로 스크롤 0 · JS 콘솔·페이지 에러 0 · 같은 출처 4xx 0

## 5. 허브 수정 + 스톱워치 병합 방향 확인

- 허브: `bomb-timer` 카드 **LIVE**(`a.mcard.live`, href `bomb-timer.html`, LIVE 배지, CTA `지금 폭탄 돌리기 →`, 썸네일 640×480 로드), 히어로 `#hero-bomb-timer` 노출, 내기·뽑기 `LIVE 2 · 준비중 2`
- 허브 실제 카드 수: **27장 = LIVE 7 + 준비중 20** → 헤더 요약 `6개 카테고리 · LIVE 7 · 준비중 20`(동적 계산·정적 폴백 동일). **브리프 예시의 ‘준비중 19’는 실제 카드 수(27장)와 달라 실측 20으로 확정**하고 title/description/og의 `LIVE 5종` 문구도 제거
- 기존 LIVE 6종(brain-snap·neon-ladder·tail-snake·classic-snake·newyear-card·stopwatch-5s) 카드·href 무손상
- **스톱워치 병합 방향 = `Math.min`(오차 낮을수록 상위) 확인 — 수정 불필요**:
  - `playground/stopwatch-5s.html` L464–466 `cmpRec`: `var d = (Number(a.absDiffMs)||0) - (Number(b.absDiffMs)||0); if (d) return d;` (오름차순 정렬)
  - `playground/stopwatch-5s.html` L492 `saveRecord`: `var newBest = (prevBest === null) || (entry.absDiffMs < prevBest);`
  - `playground/assets/playground-auth.js` L278–281 `isBetter`: `if (kind === 'absDiff') return Number(nextValue) < Number(prevValue);`
  - `playground/assets/playground-auth.js` L1256–1259 `localCompare(absDiff)`: `a.absDiffMs - b.absDiffMs` 오름차순
  - `playground/tools/firestore.rules` L93–94 `isImprovement`: `isStopwatchBoard(boardId) ? next.value < prev.value : next.value > prev.value`
  - → 로컬 정렬·병합·Firestore 하향 금지 조건 모두 **같은 방향(작을수록 상위)** 으로 일치. 폭탄 타이머는 반대로 `score`(클수록 상위, Math.max)이며 같은 규칙의 `next.value > prev.value` 분기를 그대로 사용

## 6. 알려진 한계 / 후속

1. **Firestore 규칙 콘솔 재게시 필요**: `playground/tools/firestore.rules`에 `bomb_timer_{classic,free,speed}` 보드를 추가했으나, Firebase 콘솔에 게시된 규칙은 이전 버전이라 게시 전까지 로그인 사용자의 폭탄 타이머 커뮤니티 기록 쓰기는 `permission-denied`→쿨다운 처리 후 결과 슬롯에 오류 안내로 표시될 수 있음(로컬 `pg_records_v1` 기록·게스트 플레이는 100% 정상). 콘솔 규칙 게시는 사용자 콘솔 권한이 필요해 대기.
2. 실기기(안드로이드 폰) 수동 QA는 미실시 — 헤드리스 Chromium 375px(터치 탭 포함)·1280px까지 검증.
3. GA4 이벤트 4종은 dataLayer에서 전부 확인됐고, 네트워크 `/g/collect`는 즉시 관측된 `page_view` 외에 이벤트가 배치 전송으로 지연될 수 있어 dataLayer를 1차 증거로 기록.
4. 직접 입력 벌칙은 공백 정리 후 최대 20자, 빈 값이면 `✏️ 직접 정한 벌칙` 표시.
5. 결과 공유 버튼은 두지 않았음(명세의 결과 버튼 3종 + GA4 4종 한정 유지 — `share` 이벤트가 추가되므로).
