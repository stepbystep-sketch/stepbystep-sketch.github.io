# 놀이터 코너2 「네온 비트 사다리 러시」 v1.2 재미 MVP 변경·검증 보고서 (2026-12-23)

## 0. 한 줄 요약
Chae 527행(`사다리는 애매하더라. 더 재밌게 아이디어짜서 업데이트해… 난이도만 올리는 게 아니라 재미 자체(긴장·반전·연출·선택의 맛)를 고칠 것`) → Muse 528·530행 채택( Muse ①③④⑤ + 제미나이 A·B·C )에 따라
`playground/neon-ladder.html`에 **재미 MVP 5종**을 넣었다 — ① **운명 선택**(안전 1배 vs 도박 2배) + **내 픽 찍기** ② **콤보 8+ 피버** + **블라인드 가로선 투시**(Muse ② 갈림길 반전은 결과 조작 없이 이 점등 연출로 통합) ③ **하강 마지막 2줄 0.4× 슬로모션 클로즈업 + 심장박동** ④ **near-miss + 한 끗 차 드라마 배지(결과 화면·결과 카드 각인) + 한 판 더**.
- **난이도 수치 무변경**: BPM(120→136→152)·29노트·판정창(±70/135 → ±55/110 → ±45/90ms)·카운트인 2000ms·레인 일치 판정·S 기준(정확도 98%·콤보 24) 전부 v1.1.1 그대로.
- **시드 공정성 100% 유지**: 운명 선택·내 픽·피버·슬로모션은 결과(누가 무엇에 걸리는지)를 조작하지 않는다. 같은 시드 = 같은 결과(순수 랜덤 순열) 그대로.
- **v1.2 배포: 커밋 `870e2b9` (2026-12-23 05:01:48 KST 커밋·push 05:02:12) → 라이브 반영·확인 2026-12-23 05:02:38 KST (Last-Modified 05:02:35 KST, 라이브 HTML sha256 앞16 `b6ea8ad000790179` = 로컬과 동일) → 사다리 7일 측정 기준선 리셋: 2026-12-23 05:02 KST ~ 2026-12-30 05:02 KST**

## 1. 변경 파일
| 파일 | 변경 |
|---|---|
| `playground/neon-ladder.html` | v1.2 재미 MVP(운명 선택·내 픽·피버/블라인드 투시·마지막 2줄 슬로모션/심장박동·near-miss/한끗차 배지/한 판 더) + 홈 UI·규칙 문구 + 결과 화면 배너·카드 각인 + GA4 속성 추가 (+533/−37) |
| `playground/tools/verify_neon_ladder.py` | v1.2 검증 41체크 추가(기존 156 + 신규 41 = **197체크**) — v12 단독 신선 컨텍스트 플로우 + 데스크톱/모바일 관측 체크 |
| `playground/tools/NEON_LADDER_v1.2_CHANGES.md` | 이 문서 |
| 무변경(동결) | `tail-cut-snake.html`(v1.1.2)·`brain-snap.html`·`brain-levels.js`·`playground/index.html`·`assets/playground-home-data.js`·`assets/playground-shared.js`·`assets/playground-shared.css` |

## 2. v1.2 구현 내용 (Muse 530행 채택안 ↔ 실제 구현)

### 2-1. 운명 선택 (안전 1배 vs 도박 2배) + 내 픽 찍기 (Muse ① + 제미나이 A)
- **홈 설정 카드**에 `★ 운명 선택` 2버튼(`.fate-btn[data-fate="safe|gamble"]`, 기본 `safe`) + `🎯 내 픽` 칩(`#pickBtns .pick-btn` = `안 찍기` + 참가자 2~6명, 기본 `-1`) 추가. 입력값은 `pg_ladder_input_v1`(localStorage)에 `fate`·`pick`으로 함께 저장. (HTML L262~269 / `renderFatePick()` L833)
- **안전 1배(기본)**: v1.1.1과 100% 동일 — 정확도(2P+G)/58×100 기준 등급, 점수 1배(최대 58점).
- **도박 2배**: 점수 2배(`score = points × 2`, 최대 116점) + **MISS가 나면 2배 소멸**(`multiplier 2→1`, `gambleBroken=true`, 플로터 `도박 실패… 2배 소멸`). 등급은 미스 없이 2배를 지키면 `min(100, 정확도×2)` 기준(노미스 완주 = S, 황금 카드 보너스 티켓 +2), MISS로 2배가 꺼지면 기존 정확도 기준으로 A 이하. **판정창·BPM·노트 수는 안전·도박 동일**(난이도 수치 무변경).
- **내 픽**: 플레이 중 해당 레인을 금색 점선 테두리+`내 픽` 라벨로 강조, 마지막 2줄 클로즈업에서 `MY PICK · {이름}`으로 포커스. **결과에는 무영향**(같은 시드 = 같은 결과).
- 플레이 화면 상단에 `#fatePill`(🛡 안전 1배 / 🎲 도박 2배)·`#pickPill`(🎯 내 픽 …) 칩 추가.

### 2-2. 콤보 8+ 피버 + 블라인드 가로선 투시 (Muse ③ + 제미나이 B, Muse ② 통합)
- **피버**: 콤보 8(`FEVER_COMBO`) 도달 시 `fever=true`·`feverEver=true`·`triggerFever()` — 골드/핑크 네온 글로우·피버 네온 테두리·콤보 숫자 56px 골드 `★ FEVER ★`·파티클 3방향·`feverSound()`(Web Audio 상승 아르페지오). 콤보가 끊기면(≤8 미만) 피버 해제, 다시 8에 도달하면 재발동. **판정창 확대 등 수치 보상은 넣지 않음**(난이도 수치 무변경 원칙).
- **블라인드 가로선**: 사다리 행 중 1~2행(`blindRows`, 행 4개 이상이면 2행)을 시드에서 결정론적으로 선택(`pickBlindRows()` — `PG.hashSeed('blind|'+seed+'|'+rowCount)`만 사용, **랜덤 스트림 미소비 → 같은 시드=같은 결과 불변**). 평소에는 흐린 점선+`? 블라인드`로 숨기고, **피버 중에는 흰색 골드 글로우로 빛나며 투시**(스캔 점 이동 + `블라인드 투시!` 라벨). 추적(하강) 단계에서는 정상 표시.
- Muse ② 갈림길 반전은 결과/시드 조작 없이 이 **블라인드 가로선 점등 연출**로 통합.

### 2-3. 하강 마지막 2줄 0.4× 슬로모션 + 심장박동 + 클로즈업 (Muse ④ + 제미나이 A)
- 추적(TRACE 420ms×N, 위→아래 순차)은 **각 레인이 마지막 2줄 경계에 도달하면 그 상태로 멈췄다가**, 전 레인이 경계에 모이면(`tauB = N×420ms`) **0.4× 슬로모션으로 함께 내려온다**(`SLOWMO_MS = 2500ms`, `traceProgress()` L1338). 전체 1판 길이: 4명 15,017ms → **17,517ms**, 6명 15,857ms → **18,357ms**(여전히 15~25초 범위).
- **클로즈업 패널**(`drawSlowmo()` L1401): 본 화면 딤 처리 후 하강 마지막 2줄 구간을 1.05~1.85× 확대한 패널을 그려 레인·마지막 2행 가로대·추적선 머리·`MY PICK` 레인을 보여준다. 상단 라벨 `FINAL 2 ROWS · 0.4× SLOW-MO`, 우측 `심장박동` + 하트 아이콘.
- **심장박동**: 시각 펄스(`heartbeatPulse()` — 560ms 주기 lub-dub 두 박자로 패널 스케일·테두리 글로우·하트 크기 진동) + **Web Audio 심장박동**(`heartbeatSound()` L990, 저음 64→42Hz / 50→36Hz 두 박자 반복, 음소거 시 생략).

### 2-4. near-miss + 한 끗 차 드라마 배지 + 한 판 더 (Muse ⑤ + 제미나이 C)
- **near-miss 감지**(`onTap`·`markMiss` L1587): ① 판정창을 **+1~70ms 늦게** 탭 → MISS + `한 끗 차! +Nms`(nearMiss `{type:'late', ms}`) ② 판정창보다 **70ms 이내 빠르게** 탭 → 판정 없이 `한 끗 차! Nms 빨라요`(nearMiss `{type:'early'}`) ③ **옆 레인 1칸** 오탭(LANE MISS) → `한 끗 차! 옆 레인`(nearMiss `{type:'lane', off}`). 이를 위해 MISS 확정만 `NEAR_MISS_MS=70ms` 늦춤(판정 결과·점수·등급 로직은 동일: 창 밖 탭은 MISS).
- **드라마 배지**(`computeDrama()` L1698, 우선순위): 도박 2배 성공(`도박 2배 성공! ×2`) → 도박 실패(`도박 실패… 2배 소멸`) / near-miss+S(`한 끗 차 생존! 황금 카드`) / near-miss+근접(`한 끗 차! S까지 한 끗`, 예: 28P+1MISS 97% A → 부제 `+Nms 늦었어요 · A 등급`) / near-miss 단독(`한 끗 차!`) / 마지막 2줄에서 내 픽 경로가 바뀜(`마지막 다리 역전!`) / 정확도 95%+ 또는 94%+콤보24(`한 끗 차! S까지 한 끗`) / 완벽 S(`완벽한 황금 카드!`).
- **결과 화면**: `.result-head` 아래 `#dramaBanner`(배지 `#dramaBadge`·부제 `#dramaSub` + **`#oneMoreBtn` 🎯 한 판 더!**). 배지가 없는 판(예: 평범한 C등급)은 배너 숨김.
- **결과 카드 PNG(1080×1350)**: 목록 영역을 386~900px로 조정하고 906~952px에 **드라마 배지 리본 각인**(`drawLadderCard`), 통계·배지 줄·하단 문구 위치는 유지.
- **한 판 더**(`#oneMoreBtn` → `doReroll()` L2185): `한 번 더 뽑기`와 동일 동선(동일 설정·새 시드·티켓 1장, 티켓 없으면 티켓 모달). 기존 `#rerollBtn`·`#playSeedBtn` 동작·문구 유지.

### 2-5. 문구·계측·디버그
- 홈 규칙 ②③④⑤와 히어로 공지 갱신(피버/블라인드 투시·운명 선택·내 픽·슬로모션·한 끗 차·한 판 더). **필수 고지·공정 문구 유지**: `무료 오락용`·`현금/상품/경품`·`확률형 아이템 아님`·`1/N`·`같은 시드`·`순수 랜덤`·`서버 전송 없음`·`박자 콤보는 연출·카드 등급`·`이 기기에서만` 그대로(금지 문구 `잭팟`·`꽝`·`x5`·`90%` 0).
- GA4 이벤트 스키마 확장(이름만 유지, 속성 추가 · 참가자 이름 미전송 유지): `ladder_start`(+`fate`, `pick`, `multiplier`), `ladder_complete`(+`fate`, `multiplier`, `score`, `pick`, `drama`, `near_miss`).
- `window.__neonLadderDebug` 스냅샷 확장: `tauB`·`fate`·`pick`·`multiplier`·`points`·`score`·`fever`·`feverEver`·`blindRows`·`blindLit`·`nearMiss`·`nearMissCount`·`gambleBroken`·`slowmo`·`slowmoMs`·`slowmoT`·`heartbeatPulses`·`traceSpeed` + `input.fate/pick` + `result.*` 동일 필드. `compute()`에 `blindRows` 추가, `gradeFor(perfect, good, maxCombo, fate?, mult?)` 확장(3인자 호출은 기존과 동일).

### 2-6. 난이도 수치 불변 확인 (v1.1.1 대비 바이트 동일)
`SEGMENTS`(120/136/152BPM·±70/135·±55/110·±45/90ms·beats 8·doubles) · `COUNT_IN_BEATS=4`/`COUNT_IN_MS=2000` · `TRAVEL_MS 1050` · `TRACE_PER_MS 420` · `REVEAL_MS 650` · `ROWS 8` · `makeTimeline()` · `makeNotes()` · `makeLadder()` · `gradeOf()` — 전부 `git show HEAD:`와 문자열 동일. 유일한 판정 변경은 MISS 확정 시각 +70ms(near-miss 감지 여유)로 결과(MISS 여부)는 동일.

## 3. 검증 결과 (Playwright, 2026-12-23)
| 구분 | 결과 | 시각 (KST) | 비고 |
|---|---|---|---|
| 로컬 (`127.0.0.1:8787/playground/`) | **197 / 197 PASS** · 실패 0 | 04:58:21 ~ 05:01:30 | 콘솔 에러 0 · 페이지 에러 0 · GA4 collect 전부 204 |
| 라이브 (`https://stepbystep-sketch.github.io/playground/`) | **197 / 197 PASS** · 실패 0 | 05:02:41 ~ 05:05:51 | 커밋 `870e2b9` · 콘솔 0 · 페이지 에러 0 · GA4 204 |

- 기존 v1.1.1 156체크(허브·프리셋·이름·시드 공정성·3단 가속 타임라인·판정창·등급·29 PERFECT S·티켓/스킨/시드뷰/보상형 의향·375px) **전부 유지·PASS**.
- **v1.2 신규 41체크 PASS 요약**:
  - 홈 UI: `v12_fate_buttons_2_default_safe`(안전 1배 기본) · `v12_pick_buttons_none_plus_4` · `v12_pick_default_none` · `v12_fate_gamble_selected` · `v12_pick_lane1_selected` · `v12_fate_pick_localstorage` · `v12_home_fate_ui_no_overflow` · 모바일 375 `mobile_fate_buttons_2`·`mobile_pick_buttons_7`·`mobile_fate_pick_no_overflow`.
  - 안전 1배 기본 판: `v12_safe_default_fate_pick`(fate safe·multiplier 1·pick -1·points/score 58) · `v12_fever_at_combo8_blind_reveal`(콤보 8+ fever·feverEver·blindRows 1~2·blindLit) · `v12_slowmo_04x_heartbeat`(slowmo·traceSpeed 0.4·slowmoMs 2500·heartbeatPulses≥1) · `v12_clean_round_drama_badge`(완벽한 황금 카드! + 한 판 더 노출).
  - 모바일 관측: `mobile_fever_combo8_375` · `mobile_slowmo_heartbeat_375`(slowmo·traceSpeed 0.4·heartbeatPulses≥1).
  - 도박 2배 + 내 픽(신선 컨텍스트): `v12_gamble_run_fields` · `v12_play_fate_pick_pills` · `v12_gamble_fever_combo8_blind_lit` · `v12_gamble_slowmo_04x_heartbeat` · **`v12_gamble_win_grade_S_score2x`**(29 PERFECT → S·points 58·score 116·multiplier 2) · `v12_gamble_result_independent_of_fate_pick`(운명·픽과 무관하게 시드 결과=compute 결과) · **`v12_gamble_win_bonus2_balance3`**(완주 +1·도박 성공 황금 보너스 +2 → 잔액 3) · `v12_gamble_win_drama_banner` · `v12_gamble_card_1080x1350` · `v12_event_ladder_complete_gamble`(GA4 fate=gamble·multiplier=2·score=116).
  - 한 판 더 + 도박 실패: `v12_onemore_new_seed_same_cfg`(새 시드·동일 설정·티켓 −1) · `v12_onemore_spend_event`(ladder_reroll) · **`v12_gamble_break_on_miss`**(MISS 1회 → multiplier 1·gambleBroken true).
  - near-miss + 한 끗 차(A안전 1배, note0 +30ms 늦음 + 나머지 PERFECT): **`v12_nearmiss_late_recorded`**(type late, 15~60ms) · `v12_nearmiss_stats_gradeA`(28P·1MISS·97%·콤보 28·A) · `v12_nearmiss_drama_badge`(nearmiss_nearS `한 끗 차! S까지 한 끗`) · `v12_nearmiss_oneMore_visible` · `v12_nearmiss_card_1080x1350` · `v12_event_nearmiss_props`(GA4 drama·near_miss) · `v12_onemore_after_nearmiss`(새 라운드 시작·티켓 −1).
  - 공정성: `v12_seed_fairness_unchanged`(compute dests = seedView dests = 순열 [0,1,2,3], blindRows 1~2, totalMs 15~25s).
  - `v12_no_console_errors` · `v12_no_page_errors`.
- **동결 7파일** (`tail-cut-snake.html`·`brain-snap.html`·`brain-levels.js`·`playground/index.html`·`assets/playground-home-data.js`·`assets/playground-shared.js`·`assets/playground-shared.css`) = git HEAD와 바이트 동일(무수정).

## 4. 7일 측정 기준선 분리·리셋 (Muse 530행)
- 사다리 v1.1.1 구간 **2026-12-23 00:18 ~ 2026-12-23 05:02 KST(약 4시간 44분)** → 분리 보관(폐기 아님·구간 기록).
- **사다리 v1.2 최종 구간 시작: 2026-12-23 05:02 KST (라이브 반영 확인 05:02:38, 커밋 `870e2b9` push 05:02:12) → 7일 종료 2026-12-30 05:02 KST.**
- **스네이크(v1.1.2, 12-23 04:01 ~ 12-30 04:01)·모듈1·허브(12-23 00:18 ~ 12-30 00:18) 측정은 무변경·유지.**

## 5. 남는 것 / 다음
1. **제미나이 플레이테스트 요청**: 배포본 플레이테스트(재미·반전 체감 — 운명 선택·피버/블라인드 투시·슬로모션·한 끗 차 배지) 회신 대기.
2. 실기기(사람 손) 체감 QA 미실시 — 헤드리스 Chromium 1280·375 검증까지. Chae 실기기 피드백 오면 조정.
3. 허브 카드 문구 `128BPM` → `120→152BPM 3단 가속` 교체는 허브 무수정 원칙으로 여전히 백로그(다음 허브 수정 때).
4. v1.0 폴리싱 백로그 2건(결과 카드 URL 테두리 겹침, 플레이 화면 PERFECT/GOOD/MISS 카운트 중복)은 그대로 백로그.
5. 룰렛 1차 코어는 이번 범위 밖(사다리 MVP 완료 후 다음 순서).
