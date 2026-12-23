# 놀이터 박자·반응 「5.00초 블라인드 스톱워치 (Stopwatch 5s)」 v1.0.0 변경·검증 보고서 (2026-12-23)

## 0. 한 줄 요약
AI 팀 우선순위 1순위(카테고리 빈칸 `박자·반응` 최초 LIVE화!)인 **「5.00초 블라인드 스톱워치」 (`playground/stopwatch-5s.html`)**를 604행 5종 퀄리티 체크리스트(고급 비주얼·타격감·사운드 / 모바일 375px 조작감 / 100% 무제한 플레이 / GA4·1080×1350 결과 카드·AdSense/privacy / Playwright 전수 PASS + 스크린샷 눈 검수) 기준으로 제작·검증·배포했다.
3초(10.00초 하드는 5초, 랜덤은 목표의 절반) 뒤 숫자가 **?.??**로 사라지는 블라인드 스톱워치 — 3모드(5.00초 클래식·10.00초 하드·랜덤 목표 3.00~12.00초), `performance.now()` 단조 시계·탭 이탈 무효·0.5초 미만 오탭 무시·목표+10초 자동 C, 5등급(JACKPOT ±0.00 / S 0.01~0.05 / A 0.06~0.15 / B 0.16~0.35 / C 0.36+)과 한 끗 차 리본(±0.01·±0.06), Web Audio 1초 틱·심박 가속·히트스톱 플래시·등급별 폭죽·음소거, `pg_records_v1` `games.stopwatch_5s` 모드별 TOP5(오차 낮은 순)·2단계 초기화, 1080×1350 결과 카드 PNG 저장·공유, GA4 6종, 100% 무제한 플레이를 담았다.

- **배포**: 커밋 `ceca343` (2026-12-23 10:35:46 KST 커밋 · push) → **라이브 반영 2026-12-23 10:36:36 KST** (`last-modified: Wed, 23 Dec 2026 01:36:36 GMT` · content-length 84,682) · **라이브=로컬 sha256 앞12 `04770179b78b` 일치**
- **로컬 검증: 215 / 215 PASS** (2026-12-23 10:34:21 ~ 10:35:30 KST) · **라이브 검증: 207 / 207 PASS** (10:38:22 ~ 10:39:36 KST, 로컬 전용 동결 8체크 제외) — 콘솔 0 · 페이지 에러 0 · 같은 출처 4xx 0 · GA4 collect 전부 204
- **7일 측정 기준선 제안(신규 코너)**: 2026-12-23 10:36 KST ~ 2026-12-30 10:36 KST (신규 페이지라 기존 게임 측정과 분리)
- **필수 증빙 스크린샷(라이브 375px 캡처, 실제 픽셀 확인)**: `/workspace/downloads/stopwatch-5s-375px.png` (750×1624 = 375×812 @2x · 정지 다이얼 04.99·골드 S 링·한 판 더 버튼·S등급·초정밀·오차 -0.01초 빠름·💥 0.01초 한 끗 차!·NEW RECORD! 확인)
- **AI 팀 게시판 `대화` 탭 회신 완료**: 625행 (5줄 요지 — 배포·3모드/블라인드·5등급/타격감·무제한/기록/카드·검증)
- **묶음 소수정 1건 반영**: `playground/neon-ladder.html` 상단 구문구 `'빠른 1판 4~6초'` → `'쫄깃한 1판 7~17초'` (Muse 608·제미나이 610행 요청, 단독 재배포 없이 이번 묶음에 포함)

## 1. 변경 파일
| 파일 | 변경 |
|---|---|
| `playground/stopwatch-5s.html` | **신규** (1,581줄) — 단일 HTML·바닐라 JS. 네온 원형 크로노미터(Canvas 560×560 @DPR) + 모노스페이스 LED 숫자 DOM, 3모드, 블라인드 페이드/안개/정적 링, 5등급 판정, Web Audio 합성, `pg_records_v1` `games.stopwatch_5s`, 1080×1350 결과 카드, GA4 6종, AdSense head, `/privacy.html`·`adMode='own'` 하우스 배너, 무제한 플레이, `곧 지원` 비활성 1줄, 검증용 `window.__stopwatch5sDebug` |
| `playground/assets/home/thumb-stopwatch-5s.webp` | **신규** — 허브 카드 썸네일 640×480 WebP (자체 제작 SVG/HTML 일러스트: 네온 다이얼 05.00·?.??·BLIND MODE, 27KB) |
| `playground/assets/playground-home-data.js` | `박자·반응` 카테고리 **맨 앞**에 `stopwatch-5s` **LIVE** 모듈 추가(+10줄) — hook·chips 4종·alt·`href: 'stopwatch-5s.html'`·`moduleKey: 'stopwatch_5s'`·cta `지금 5.00초 도전 →`. 기존 준비중 21장 유지 |
| `playground/index.html` | 허브 메타 갱신: title·description·og:title·og:description `LIVE 4종 → LIVE 5종` + 스톱워치 문구, 초기 `#homeSummary` `LIVE 4 → LIVE 5`, 히어로 LIVE 아이콘에 beat=`🥁` 추가 |
| `sitemap.xml` | `playground/stopwatch-5s.html` 추가(lastmod 2026-12-23, priority 0.8) · `playground/` lastmod 2026-12-23 유지 |
| `playground/neon-ladder.html` | **묶음 소수정 1줄**: 198행 `<span class="pg-kicker">코너 2 · LIVE · 빠른 1판 4~6초</span>` → `… 쫄깃한 1판 7~17초</span>` (그 외 무변경) |
| `playground/tools/verify_stopwatch_5s.py` | **신규** 검증 스크립트(Playwright, 로컬 서버 8795 · `PG_BASE_URL`/`PG_TAG`로 라이브 지원 · 215 체크) |
| `playground/tools/STOPWATCH_5S_v1.0_CHANGES.md` | 이 문서 |
| 무변경(동결, HEAD와 바이트 동일 8/8 PASS) | `playground/brain-snap.html`·`playground/brain-levels.js`·`playground/assets/playground-shared.js`·`playground/assets/playground-shared.css`·`ads.txt`·`privacy.html` · **`playground/classic-snake.html`·`playground/tail-cut-snake.html`(절대 건드리지 말 것 — 무변경 확인)** |

## 2. 구현 내용
### 2-1. 3모드 · 블라인드 · 치팅 방지
- **모드 3종**: `5s` ⏱️ 5.00초 클래식(기본 · 목표 5,000ms · 3,000ms 블라인드 시작) / `10s` 🔥 10.00초 하드(목표 10,000ms · 5,000ms 블라인드) / `random` 🎲 랜덤 목표(매 판 **3,000~12,000ms · 10ms 단위 균등 추첨**, 블라인드 시작 = 목표의 절반 = 1,500~6,000ms). 모드 선택은 `stopwatch_5s_mode_v1`에 저장, 진행 중 모드 탭 `disabled`.
- **블라인드 연출**: 가시 구간에는 모노스페이스 숫자(00.00→, 탭 `#dialDigits`)와 진행 아크(0→100% of blindStart)가 흐르고, 1초 경계마다 Web Audio 틱 + 링 펄스, 560ms부터 심박 간격이 760→420ms로 가속(가시 구간 한정). 블라인드 진입 즉시 틱·심박·펄스 **전부 중단**, 숫자는 0.3s 페이드아웃(blur 9px·축소) → `?.??`(핑크 네온) 0.3s 페이드인, `.dial-fog` 안개(radial + backdrop blur) 0.35s, 캔버스 링은 **정적인 네온 글로우만** 유지(진행률·주기 애니메이션 0 — `blind_ring_static_no_hint`로 캔버스 2회 캡처 동일 확인).
- **치팅 방지**: 경과 시간은 `performance.now()` 단조 시계만 사용(±시계 변경 영향 없음). `visibilitychange(hidden)`·`pagehide` 발생 시 진행 중 라운드 즉시 **무효(INVALID)** — 기록 저장 0 · `game_finish` 전송 0 · 다이얼 `--.--`·`INVALID`, 안내 문구·토스트·`▶ 다시 시작` 버튼.
- **오탭·타임아웃**: 시작 후 **500ms 미만** 조기 탭은 무시하고 상단 토스트 `"너무 빨라요! 조금 더 세어보세요"`. **목표 + 10초** 경과 시 자동 정지 → 🐢 C등급(`auto=1`, 결과 노트 "자동 정지").
- **0ms 입력**: 메인 버튼은 `pointerdown`(터치·마우스)에서 즉시 동작(`preventDefault`·`touch-action:manipulation`·`user-select:none`·`contextmenu` 차단), 키보드 `Space`는 `keydown`(repeat 무시)에서 즉시 시작·정지, 결과 상태에서 `한 판 더`·`Space`는 바로 다음 판 시작, `Enter`는 네이티브 click(detail 0)로 동일 동작.

### 2-2. 5등급 · 한 끗 차 · 타격감 · 사운드
- **등급(반올림 0.01초 = centisecond 기준)**: `cs = round(|elapsed − target| / 10ms)`
  - 👑 **JACKPOT** ±0.00초 (`cs 0`) — "👑 신의 손가락" · *"기계보다 정확한 0.00초! 전설의 인간 시계"*
  - ⚡ **S** ±0.01~0.05초 (`cs 1~5`) — "⚡ S등급 · 초정밀" · *"소름 돋는 감각! 0.05초 안쪽 완벽 클리어"*
  - 🔥 **A** ±0.06~0.15초 (`cs 6~15`) — "🔥 A등급 · 한 끗 차" · *"아깝다! 딱 한 박자만 더 집중하면 S등급"*
  - 🎯 **B** ±0.16~0.35초 (`cs 16~35`) — "🎯 B등급 · 감 잡았어" · *"감이 오기 시작했다! 한 판 더 도전?"*
  - 🐢 **C** ±0.36초 이상 (`cs 36+`) — "🐢 C등급 · 시간 여행자" · *"내 시계는 조금 다른 시간대… 바로 리벤지!"*
- **한 끗 차(near-miss)**: 오차가 **±0.01초(`cs 1`) 또는 S 경계 ±0.06초(`cs 6`)**이면 결과 패널·결과 카드에 `💥 0.01초 한 끗 차!` / `💥 0.06초 한 끗 차!` 리본 표시, `game_finish.near_miss=1`.
- **오차 칩**: 부호 포함 `오차 -0.01초 · 빠름` / `+0.04초 · 느림` / `±0.00초 · 정확`(데이터 속성 `fast/slow/exact` 색 구분).
- **타격감**: 정지 순간 `#flash` 화이트/시안/핑크 플래시(130ms) + 스테이지 카드 쉐이크(진행 8~14px 지수 감쇠) + Canvas 파티클 폭죽(등급별: JACKPOT 3웨이브 120개 무지개·S 2웨이브 68개 골드·A 34개 시안·B 26개 퍼플·C 14개 코랄; 별·사각·원) + 등급별 팡파레(Web Audio: JACKPOT 6음 아르페지오+노이즈 3연발·S 4음·A 3음·B 2음·C 하강음) + 히트 임팩트.
- **Web Audio 합성(외부 파일 0)**: 시작 블립, 1초 틱(사각파 1,180Hz+노이즈), 심박(78/66Hz 더블 썸), 블라인드 진입 하강 스윕+노이즈, 조기 탭 버즈, 히트 붐, 등급별 팡파레, UI 블립. 헤더 🔊/🔇 음소거(`stopwatch_5s_mute_v1`, `masterGain=0`, `aria-pressed`), `AudioContext` 없는 환경은 조용히 무음. reduced-motion은 공용 CSS 규칙을 따름.
- **비주얼**: 다크 네온 랩 크로노미터 — Canvas 60눈금(5눈금 강조)·시안→퍼플→핑크 그라데이션 림·진행 아크+발광 엔드포인트 도트·내부 플레이트 링, 중앙 모노스페이스 LED 숫자(glow)와 라벨/단위(TARGET·ELAPSED·BLIND MODE·STOPPED·INVALID), 정지 시 등급 색 링(골드·시안·퍼플·코랄). AI 생성 일러스트 0(전부 자체 Canvas/SVG).

### 2-3. 기록(`pg_records_v1`) · 결과 카드 · GA4 · 공통 정책
- **로컬 기록**: `{ version: 1, games: { stopwatch_5s: { '5s': [...], '10s': [...], random: [...] } } }` — 각 항목 `{ absDiffMs, diffMs, elapsedMs, targetMs, grade, nearMiss, date }`, **오차 낮은 순(같으면 기록 큰 순)** 정렬·5개 초과 컷, 읽기-수정-쓰기로 다른 게임 `games.*` 보존. 기록 모달(헤더 `🏆 최고 ±0.02초` 칩 + `🏆 내 기록 TOP 5` 버튼)에 모드 탭 3개·👑 1위 강조·빈 상태 안내, **기록 초기화 버튼 2단계 확인**(첫 클릭 "⚠️ 한 번 더 누르면 초기화" 3.2초 자동 해제, 두 번째 클릭에 `games.stopwatch_5s`만 삭제). 진행 중에는 모달 열기 차단(토스트).
- **결과 패널**: 등급 배지(+등급 색), 오차 칩, 한 끗 차 리본, 위트 카피, NEW RECORD/TOP5 순위 노트, 요약 4칸(기록·목표·오차·모드), 1080×1350 결과 카드 미리보기, `📸 결과 카드 저장 (PNG)`·`📤 공유하기`·`🏆 내 기록 TOP 5`.
- **결과 카드(1080×1350, 자체 Canvas)**: 상단 `⚡ 5.00초 블라인드 스톱워치` 코너 라벨 + 모드 배지(5.00초 클래식/10.00초 하드/🎲 랜덤 목표 X.XX초) + 우상단 `NEW RECORD!` 골드 스탬프(갱신 시) 또는 `MY BEST ±x.xx초` 배지 / 중앙 초대형 기록 숫자 `4.99초`(등급색 그라데이션·글로우), 오차 칩, 한 끗 차 리본 / 하단 등급 타이틀·1줄 카피·통계 3칸(기록·오차·등급)·`stepbystep-sketch.github.io/playground`·`MY BEST ±x.xx초 · 내 기록 깰 수 있어?`·자체 제작 Canvas 그래픽 고지. 저장 시 PNG(1080×1350, 40KB+) 다운로드, 공유는 네이티브 공유 시트 → 미지원 시 PNG 다운로드+문구 복사 폴백.
- **GA4(G-958D5B9T8Y, 공용 `playground-shared.js`)**: `module_enter{module:'stopwatch_5s', source}` · `game_start{game_key:'stopwatch_5s', mode, target_ms, blind_start_ms, ad_mode}` · `game_finish{game_key, mode, grade, diff_ms, abs_diff_ms, near_miss, elapsed_ms, target_ms, auto, ad_mode}` · `new_record{game_key, mode, grade, abs_diff_ms}` · `card_download{game_key, mode, grade, content:'result_card'}` · `share{method, content:'result_card'}` — 이름/개인정보 미전송.
- **정책**: `<head>` AdSense 스니펫(`ca-pub-3391503365418430`), 푸터 `../privacy.html`, `adMode='own'` 하우스 배너 슬롯(`#bannerSlot`) 1개만·게임 진행 중 0, 무료 오락용·유료 결제 없음·현금/상품/경품 없음·개인정보 직접 수집 없음 문구, 사행성 문구 0.
- **100% 무제한 플레이**: 티켓 지갑·차감·판 수 제한·광고 시청 강제 0 — 시작·한 판 더는 언제나 무료·무제한. 히어로·모드 안내·규칙·결과 팁·푸터에 `100% 무제한 플레이 · 횟수 제한 없음 · 티켓 차감 없음` 명시. (명세서의 등급별 티켓 보상 +2/+1 칸은 무제한 플레이 정책에 따라 넣지 않았다.)
- **Google 로그인 자리**: 기록 바 아래 **비활성 `곧 지원` 안내 1줄** `곧 지원 — Google 로그인으로 내 기록을 다른 기기와 동기화할 예정이에요 — 지금은 이 기기 기록만 표시`(버튼·링크·동작 0, Google 문구 버튼 0).
- **허브 연동**: `박자·반응` 카테고리 첫 카드 LIVE(`#enter-stopwatch-5s` · 썸네일 640×480 WebP · `#hero-stopwatch-5s` 🥁) · 카드 **26** · **LIVE 5**(뇌정지 1초 컷·네온 핀볼 드롭·꼬리 절단 스네이크·클래식 스네이크·5.00초 블라인드 스톱워치) · **준비중 21** · beat LIVE 1·준비중 4 · `module_enter` 연동.

## 3. 검증 결과 (Playwright, 2026-12-23)
| 구분 | 결과 | 시각 (KST) | 비고 |
|---|---|---|---|
| 로컬 (`127.0.0.1:8795/playground/`) | **215 / 215 PASS** · 실패 0 | 10:34:21 ~ 10:35:30 | 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 전부 204 · 동결 8파일 PASS |
| 라이브 (`https://stepbystep-sketch.github.io/playground/`) | **207 / 207 PASS** · 실패 0 | 10:38:22 ~ 10:39:36 | 커밋 `ceca343` · 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 전부 204 (동결 체크는 로컬 전용 8개) |

### 3-1. 체크 요약
| 분류 | 체크(로컬·라이브 PASS) |
|---|---|
| 허브 | `hub_cards_26`·`hub_live_5`·`hub_soon_21`·`hub_summary_live5`(LIVE 5·준비중 21)·`hub_stopwatch_live_anchor`(A·href stopwatch-5s.html)·`hub_stopwatch_badge_live`·`hub_stopwatch_live_copy`·`hub_stopwatch_hook_copy`·`hub_stopwatch_chips`·`hub_stopwatch_thumb_640`(WebP 640×480)·`hub_beat_first_card`·`hub_beat_live_1_soon_4`·`hub_beat_chip_hint_live`·`hub_hero_stopwatch`·`hub_hero_stopwatch_icon`(🥁)·기존 LIVE 4카드 무손상·`hub_ad_mode_own` |
| 진입·정책 | `module_enter_stopwatch_event`(module stopwatch_5s·source hub)·`sw_title`·오버플로 0·`sw_ad_mode_own`·정책 문구 4종·사행성 0·`sw_meta_version` v1.0.0·AdSense head 1·privacy 링크 1·`sw_hero_rules_copy`·`sw_home_banner_house`·`sw_unlimited_copy`·`sw_no_ticket_wallet`·`sw_login_soon_placeholder`(곧 지원 1·버튼/링크 0) |
| 모드·홈 | `sw_modes_3`(5s/10s/random)·`sw_default_mode_5s`·`sw_mode_texts`·`sw_rules_count`(8개·기준 ≥7)·`sw_rules_copy`·`sw_ready_state`(target 5000·blindStart 3000·digits 05.00)·`sw_hud_ready_copy`·`sw_ready_guide`·`sw_best_chip_empty`·`sw_dial_attrs`·`sw_action_btn_64`·`sw_btn_touch_action`·`sw_mute_default_off/icon` |
| 등급 경계 | `grade_bounds_jackpot/S/A/B/C`(0·4→JACKPOT, 5~54→S, 55~154→A, 155~354→B, 355+→C)·`grade_near_miss_cs1`(5~14ms만)·`grade_near_miss_cs6`(55~64ms만) |
| 시작·블라인드 | `play_started`·`play_mode_tabs_disabled`·`play_hud_running`·`game_start_event_5s`·`visible_1s_digits`/`2s`/`2_9s`·`blind_enter_at_3s`·`blind_tag_visible`·`blind_hud_copy`·`blind_digits_text`(?.??)·`blind_btn_still_stop`·`blind_wrap_class`·`blind_fade_out_03s`(digits opacity≤0.08·blindDigits≥0.9·fog≥0.9·blur)·`blind_ring_static_no_hint`(캔버스 2회 캡처 동일)·`blind_digits_frozen` |
| 5등급·한 끗 차 | `grade_jackpot`(±0.00·newBest·rank1)·`jackpot_ui`(신의 손가락·±0.00초 정확·카피)·`jackpot_new_record_note`·`grade_S_near_miss`(-0.01·한 끗 차 0.01·rank2)·`near_miss_ui_chip`·`grade_S_normal`(+0.04·리본 숨김)·`S_normal_chip`·`grade_A_near_miss_006`(+0.06·리본 0.06·S 경계)·`grade_A`·`grade_B`·`grade_C`·`timeout_auto_stop_C`(elapsed 15600·auto)·`timeout_note`·`early_tap_ignored`·`early_tap_toast`·`early_still_running_blind`·`early_then_finish_jackpot`·`jackpot_particles` |
| 결과·카드 | `result_panel_visible`·`result_btn_again`·`result_mode_tabs_reenabled`·`result_summary_copy`·`best_chip_updated`·`result_card_png_1080x1350`(>40KB)·`result_canvas_attrs`·`result_card_preview_fits`·`save_card_downloads_png`·`save_card_file_png_ok`·`card_download_event`·`share_event`·`share_fallback_download` |
| 음소거·모드 | `mute_toggle_on/off`·`mode_10s_ready`·`mode_10s_guide`·`mode_10s_visible_4s`·`mode_10s_blind_at_5s`·`mode_10s_grade_S_nearmiss`(10.01 vs 10.00)·`mode_10s_summary`·`game_start_event_10s`·`mode_random_ready`(3000~12000·10ms·blindStart=절반·digits 일치)·`mode_random_copy`·`mode_random_still_visible`·`mode_random_blind_half`·`mode_random_finish`(target+20ms)·`mode_random_resmode_short`·`game_start_event_random`·`random_targets_vary`(6회 추첨 변동) |
| 치팅 방지 | `cheat_hidden_invalidates`(visibilitychange hidden → INVALID·result null)·`cheat_invalid_notice`·`cheat_invalid_digits`(--.--/INVALID)·`cheat_no_record_saved`·`cheat_no_game_finish_event`·`cheat_mode_tabs_reenabled`·`cheat_toast`·`cheat_restart_after_invalid`·`cheat_restart_can_finish` |
| `pg_records_v1` | `records_schema`·`records_top5_len5`·`records_sorted_asc` [10,20,30,40,50]·`records_dropped_lowest`(70 컷)·`records_modes_present`·`records_entry_fields`·`records_other_game_preserved`·`records_new_top_first_0ms`(JACKPOT)·`records_capped_5_after_add` [0,10,20,30,40]·`records_10s_single`·`records_random_single_jackpot`·`records_5s_untouched_by_other_modes`·`records_modal_opens`·`records_ui_rows_5`·`records_ui_first`(±0.00초·👑·JACKPOT)·`records_ui_tabs_3`·`records_tab_10s_has_entry`·`records_tab_random_has_entry`·`records_tab_back_5s`·`reset_first_click_arms_only`·`reset_clears_stopwatch_5s`·`reset_preserves_other_games`·`reset_ui_empty`·`reset_btn_text_back`·`reset_best_chip_cleared`·`records_modal_closes`·`records_blocked_while_running` |
| 실시간(performance.now) | `realtime_space_starts`·`realtime_space_early_tap_ignored`·`realtime_space_stops`(500~3000ms)·`realtime_diff_consistent`·`realtime_elapsed_matches_wallclock`·`realtime_result_visible`·`realtime_again_btn_starts`(한 판 더 즉시 시작)·`realtime_btn_stops`·`realtime_digits_stopped` |
| 묶음 수정 | `ladder_kicker_updated`(쫄깃한 1판 7~17초 · 4~6초 잔존 0)·`ladder_title_ok`·`ladder_live_ok` |
| 모바일 375px | `mobile_home_no_overflow`·`mobile_body_touch`·`mobile_no_ticket_wallet`·`mobile_unlimited_copy`·`mobile_login_soon_visible`·`mobile_modes_3_fit`·`mobile_mode_btn_width_ok`·`mobile_action_btn_big`(높이 64·폭 300+)·`mobile_dial_fits`·`mobile_touch_tap_starts`·`mobile_touch_early_tap_ignored`·`mobile_touch_tap_stops`·`mobile_result_panel_visible`·`mobile_result_no_overflow`·`mobile_result_canvas_visible`·`mobile_blind_fade`·`mobile_dial_neon_pixels`·`mobile_manual_S_nearmiss`·`mobile_save_card_download`·`mobile_console_clean` |
| GA4 (라이브) | 이벤트 카운트 `page_view 5·hub_view 1·module_enter 1·game_start 23·game_finish 21·new_record 8·card_download 2·share 1` — 필수 6종 전부 present · `collect_204_all` true · `game_start_modes` [10s, 5s, random] · `game_finish_grades` [A, B, C, JACKPOT, S] · `module_enter_ok` |
| 동결(로컬) | `frozen_brain-snap_html`·`brain-levels_js`·`playground-shared_js/css`·`ads_txt`·`privacy_html`·**`classic-snake_html`**·**`tail-cut-snake_html`** — 8/8 HEAD와 바이트 동일 |

### 3-2. 스크린샷
- 라이브 375px: `/workspace/downloads/stopwatch-5s-375px.png` (750×1624 · 정지 다이얼 04.99·골드 S 링·한 판 더 버튼·S등급·초정밀·오차 -0.01초 빠름·💥 0.01초 한 끗 차!·NEW RECORD!·요약 4칸·카드 미리보기 상단 확인 · 토스트 제거 후 캡처)
- 검증 폴더: `screenshots/playground-stopwatch-5s-local/` · `screenshots/playground-stopwatch-5s-live/` (허브·박자·반응 카드·준비·가시 진행 02.90·블라인드 ?.??·JACKPOT 결과·S 한 끗 차 결과·기록 모달·결과 카드 PNG·핀볼 상단 문구·모바일 홈/스테이지/결과/진행/블라인드)
- 검증 JSON: `playground/tools/verify-stopwatch-5s-local.json` · `playground/tools/verify-stopwatch-5s-live.json`

## 4. 알려진 한계 / 다음
1. **실기기(사람 손) 시각·조작감·청음 QA 미실시** — 헤드리스 Chromium(데스크톱 1280·모바일 375 DPR 2, CDP 터치 탭)과 캔버스 픽셀·스크린샷 검증까지. 실제 스피커 음량·진동·손맛은 미검증.
2. **명세서와 다른 점 2건(브리프 우선)**: ① 명세서의 `2인 대결` 모드는 이번 브리프의 3모드(`5.00초`/`10.00초`/`랜덤 목표 3.00~12.00초`) 지시에 따라 **랜덤 목표 모드**로 대체했다. ② 명세서의 등급별 티켓 보상(+2/+1)은 **100% 무제한 플레이 정책**(티켓 차감·지급 0)에 맞춰 넣지 않았다.
3. 랜덤 모드의 블라인드 시작 시점은 **목표의 절반**(3.0초→1.5초, 12.0초→6.0초)으로 정의했다(고정 모드는 명세대로 5초→3초·10초→5초). 랜덤 목표는 10ms 단위 901개 값에서 균등 추첨.
4. 판정·기록의 오차는 **10ms(0.01초) 단위로 반올림**한다. 따라서 `pg_records_v1`의 `absDiffMs`는 10의 배수이고, JACKPOT은 원시 오차 5ms 미만에서만 나온다. 원시 오차는 `result.rawDiffMs`·`game_finish`의 `diff_ms`(반올림)·`elapsed_ms`·`target_ms`로 확인할 수 있다.
5. `pg_records_v1`은 클래식 스네이크가 정의한 공용 키(`{version, games:{...}}`)를 그대로 이어 쓰며, 읽기-수정-쓰기로 다른 게임 데이터를 보존한다(`games.stopwatch_5s.{5s,10s,random}`).
6. **Google 로그인 기록 동기화**는 자리 표시자(비활성 `곧 지원` 1줄 · 버튼 없음)다. Firebase Auth 연동 결정 시 `pg_records_v1`의 `games.stopwatch_5s` 구조를 그대로 동기화 대상으로 삼는다.
7. 신규 코너이므로 기준선 리셋은 없음(신규) — 7일 측정 기준선을 2026-12-23 10:36 ~ 12-30 10:36 KST로 잡아 두는 것을 제안.
