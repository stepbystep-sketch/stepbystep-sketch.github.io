# 놀이터 아케이드 「클래식 스네이크 (Classic Snake)」 v1.0.0 변경·검증 보고서 (2026-12-23)

## 0. 한 줄 요약
Chae 지시(`"고전적인것도 하나 만들어줘. 부딪히면 안되는 룰의 게임도 있는게 좋겠어."`) + 추가 확정(`"횟수제한은 필요 없지 않을까? 많이 하는게 이득이잖아"`)에 따라 놀이터 신규 코너 **`playground/classic-snake.html` — 「클래식 스네이크 (Classic Snake)」**를 제작·배포했다.
**벽에 부딪히면 즉시 게임오버, 자기 몸통·꼬리에 부딪히면 즉시 게임오버** — 관통·무적·부활 없는 정통 클래식 룰 위에, 사과(+1칸·+10점)·골든 사과(+1칸·+50점·8초 한정)·사과 10개마다 레벨업(이동 속도 0.93배, 최소 55%)·속도 3모드(편안함 190ms / 클래식 140ms 기본 / 스피드 100ms), 눈 달린 귀여운 뱀·부드러운 회전 곡선·가든/네온 클린 3D 느낌의 Canvas 보드, 모바일 스와이프+선택형 미니 D-pad, 방향키/WASD/Space, 180° 즉시 반전 차단+2연속 입력 버퍼, `pg_records_v1` 모드별 TOP5, 1080×1350 결과 카드 PNG를 담았다.
**추가 확정 반영: 100% 무제한 플레이(횟수 제한·티켓 차감 없음)** — 티켓 지갑·차감·광고 시청 강제·판 수 제한 코드가 전혀 없고, 홈 hero·모드 안내·규칙·결과 화면·푸터에 무제한 문구를 명시했다. 최고 기록 패널은 깔끔한 '내 기록' 영역을 유지하되, 추후 Google 로그인 기록 동기화 자리를 **비활성 `곧 지원` 배지 안내 1줄**(버튼·로그인 동작 없음)로만 조용히 마련했다.

- **배포**: 커밋 `3b6b9c3` (2026-12-23 08:28:53 KST 커밋 · push 08:29) → 라이브 반영 확인 08:29:26 KST → **추가 확정 반영 커밋 `bf8c562` (08:34:01 KST 커밋 · push) → 라이브 반영 확인 2026-12-23 08:34:47 KST** (`last-modified` Tue, 22 Dec 2026 23:34:47 GMT · 08:34:51 KST 일치 확인) · **라이브=로컬 sha256 앞12 `8e703a810c12` 일치**
- **로컬 검증: 178 / 178 PASS** (2026-12-23 08:32:48 ~ 08:33:48 KST) · **라이브 검증: 172 / 172 PASS** (08:34:58 ~ 08:35:57 KST) — 콘솔 0 · 페이지 에러 0 · 같은 출처 4xx 0 · GA4 collect 전부 204
- **7일 측정 기준선 제안(신규 코너)**: 2026-12-23 08:35 KST ~ 2026-12-30 08:35 KST
- **필수 증빙 스크린샷(라이브 375px 캡처, 실제 픽셀 확인)**: `/workspace/downloads/classic-snake-375px.png` (750×1624 = 375×812 @2x · 눈 달린 뱀·빨간 사과·황금 사과·점수 120 HUD·스와이프 힌트 확인 · `bf8c562` 반영 후 재캡처)
- **AI 팀 게시판 `대화` 탭 회신 완료**: 600행 (5줄 요지 — 배포·정통 룰·조작/비주얼·무제한/기록·검증)

## 1. 변경 파일
| 파일 | 변경 |
|---|---|
| `playground/classic-snake.html` | **신규** (1,483줄) — 정통 클래식 룰 엔진(`stepTick`·`crash`·`currentTickMs`)·캔버스 렌더(`drawBoard`·`drawFood`·`drawSnake`·`drawSnakeHead`·파티클/플로터/쉐이크)·Web Audio 합성 효과음·입력 큐·스와이프/D-pad·`pg_records_v1` TOP5·결과 카드 1080×1350·GA4 5종·AdSense head·`/privacy.html`·`adMode='own'` 배너·무제한 플레이 문구·Google 로그인 동기화 `곧 지원` 비활성 자리·검증용 `window.__classicSnakeDebug` |
| `playground/assets/home/thumb-classic-snake.webp` | **신규** — 허브 카드 썸네일 640×480 WebP (자체 제작 SVG 일러스트: 체크 가든 보드·눈 달린 초록 뱀·빨간 사과·황금 사과) |
| `playground/assets/playground-home-data.js` | 아케이드 카테고리 두 번째(꼬리 절단 스네이크 다음)에 `classic-snake` LIVE 모듈 1개 추가(+8줄) — hook·chips 4종·alt·`href: 'classic-snake.html'`·`moduleKey: 'classic_snake'`·cta `지금 클래식 룰 도전 →` |
| `playground/index.html` | 허브 메타 갱신: title·description·og:title·og:description `LIVE 3종 → LIVE 4종` + 클래식 스네이크 문구, 초기 `#homeSummary` `LIVE 3 → LIVE 4` (실제 카운트는 데이터에서 자동 계산) |
| `sitemap.xml` | `playground/classic-snake.html` 추가(lastmod 2026-12-23, priority 0.8) · `playground/` lastmod 2026-12-22 → 2026-12-23 |
| `playground/tools/verify_classic_snake.py` | **신규** 검증 스크립트(Playwright, 로컬 서버 8791 · `PG_BASE_URL`/`PG_TAG`로 라이브 지원 · 178 체크: 무제한·`곧 지원` 자리 포함) |
| `playground/tools/CLASSIC_SNAKE_v1.0_CHANGES.md` | 이 문서 |
| 무변경(동결, HEAD와 바이트 동일 6/6 PASS) | `playground/brain-snap.html`·`playground/brain-levels.js`·`playground/assets/playground-shared.js`·`playground/assets/playground-shared.css`·`ads.txt`·`privacy.html` |
| 무변경(병렬 작업 보호) | `playground/neon-ladder.html`·`playground/tail-cut-snake.html` — 이번 커밋에 포함하지 않음(병렬 작업의 작업 트리 변경은 그대로 유지) |

## 2. 구현 내용
### 2-1. 정통 클래식 룰 (타협 없는 긴장감)
- **벽 충돌 → 즉시 게임오버**: `stepTick`에서 새 머리 좌표가 `0..19` 밖이면 즉시 `crash('wall')`. 관통·무적·부활 없음.
- **자기 몸통·꼬리 충돌 → 즉시 게임오버**: 이동 직전 뱀의 모든 칸(머리~꼬리 칸 포함)과 새 머리 좌표가 겹치면 즉시 `crash('self')`. (이동하며 비워지는 꼬리 칸으로 들어가는 것도 사망 — 엄격 룰)
- **먹이**: 🍎사과 = **+1칸 성장 +10점**. ✨골든 사과 = **+1칸 성장 +50점**, 먹이 5개마다 등장하고 **8초(8000ms)** 안에 못 먹으면 사라짐(남은 시간 링 표시). 둘 다 먹이 수에 포함.
- **레벨업**: 먹이 10개마다 레벨 +1, 이동 주기 `tick = max(base×0.55, base×0.93^(level-1))` (140ms → Lv2 130.2ms → Lv3 121.09ms …). `+10`, `LEVEL n!` 플로터·파티클·화면 쉐이크·효과음.
- **속도 모드 3종**: 🌿 편안함 **190ms/칸** · 🍎 클래식 **140ms/칸(기본)** · ⚡ 스피드 **100ms/칸**. 선택은 `classic_snake_mode_v1`에 저장, 기록도 모드별 분리.
- 시작 상태: 20×20 그리드, 머리 `(5,10)` 기준 길이 3, 오른쪽 이동.

### 2-2. 비주얼·사운드 (레트로-모던 가든/네온 클린 3D 느낌)
- **보드**: 20×20 체크 가든(짙은 그린 2색 타일 + 중앙 라디얼 라이트 + 비네트 + 은은한 격자), 720×720 논리 좌표를 CSS 크기×DPR(최대 2)로 선명하게 렌더. 네온 4색(그린→시안→퍼플→핑크) 라운드 림 글로우 + `402ms`/`500ms` 애니메이션.
- **눈 달린 귀여운 뱀**: 노란빛 그린→민트 그라데이션 몸통(외곽선 + 상단 하이라이트 + 비늘 점), **둥근 회전 곡선**(`arcTo` 라운드 폴리라인 + 틱 사이 위치/꼬리 보간으로 60fps 부드러운 이동), 머리 원형 그라데이션·**흰자/동공/하이라이트 눈**(3.3초 주기 깜빡임)·볼터치·**갈라진 빨간 혀 낼름**·진행 방향으로 눈동자 이동.
- **사과**: 베지어 사과 곡선 + 방사형 레드 그라데이션·하이라이트·꼭지·잎·바닥 그림자·둥실/펄스 링. **골든 사과**: 골드 그라데이션·글로우·회전 별 4개·남은 시간 링.
- **연출**: 먹으면 파티클 16개(골든 28개·별 모양 포함), 충돌 시 30개 + `CRASH!` 플로터 + 미세 화면 쉐이크(먹기 2.4 · 골든 4.4 · 레벨업 3.6 · 충돌 12, 지수 감쇠) + `+10`/`+50`/`LEVEL n!` 플로터.
- **Web Audio 효과음(외부 파일 0)**: 사과 바삭 크런치(노이즈 버스트+상승 팝), 골든 사과 아르페지오, 레벨업 4음, 게임오버 하강음+노이즈, UI/일시정지 블립. 헤더 🔊/🔇 음소거 토글(`classic_snake_mute_v1`), `AudioContext` 없는 환경은 조용히 무음 처리.
- `prefers-reduced-motion`은 공용 CSS 규칙을 따름. AI 생성 일러스트 0(전부 자체 Canvas/SVG).

### 2-3. 조작 (모바일·데스크톱)
- **데스크톱**: 방향키 / WASD 방향 전환, `Space` 일시정지·재시작(결과 화면에서는 바로 재시작), `P` 일시정지. 버튼에 포커스가 있을 때 Space는 버튼 동작에 양보.
- **모바일**: 보드 위 **포인터 스와이프/드래그**(18px 임계, 지배축 판정, 연속 스와이프마다 기준점 갱신, `setPointerCapture`, 버튼·오버레이 터치는 가로채지 않음, `touch-action:none`). **선택형 미니 D-pad**: 기본 숨김 → HUD `🎮 D-pad` 또는 홈 `🎮 미니 D-pad 표시` 토글로 표시(`classic_snake_dpad_v1` 저장). 3×3 그리드(방향 56px 버튼 + 중앙 ⏸ 일시정지), **오른쪽 정렬(오른손잡이 편안하게)**.
- **입력 버퍼**: `pushDir`는 ① 현재 적용 방향(또는 큐 마지막)과 같은 방향 무시 ② 180° 반대 방향 무시 ③ 큐 최대 2개(빠른 2연속 입력을 차례로 적용). 예: 오른쪽 이동 중 `↑`+`←`를 빠르게 누르면 ↑ 틱 → ← 틱 순서로 회전.
- **일시정지**: 일시정지 오버레이(계속하기/홈으로), 탭 숨김 시 자동 일시정지.

### 2-4. 기록·결과 카드·GA4·공통 정책
- **로컬 최고 기록 `pg_records_v1`**: `{ version: 1, games: { classic_snake: { comfort: [...], classic: [...], speed: [...] } } }` — 모드별 **TOP5**(점수↓·먹이↓·날짜↑ 정렬, 5개 초과 컷). 다른 게임의 `games.*` 데이터는 읽기-수정-쓰기로 보존. 홈 기록 패널에 모드 탭 3종·👑 1위 강조·빈 상태 안내, **기록 초기화 버튼은 2단계 확인**(첫 클릭 시 "한 번 더 누르면 초기화", 3.2초 후 자동 해제, 두 번째 클릭에 `games.classic_snake`만 삭제).
- **결과 화면**: 게임오버 0.82초 연출 뒤 전환(검증 수동 모드에서는 즉시). 점수·길이·먹이·레벨 요약, 속도 모드·충돌 원인·생존 시간, 새 최고 기록/TOP5 순위 안내, 공용 `PG.drawResultCard`로 **1080×1350 PNG 결과 카드**(제목 `클래식 스네이크`, 부제 `OO 모드 · 벽/몸통 충돌!`, 배지 `벽 충돌|몸통 충돌`·`새 최고 기록`·`TOP n`). 저장(다운로드)·공유(네이티브 공유 시트 → 미지원 시 PNG 다운로드+문구 복사 폴백).
- **GA4(G-958D5B9T8Y, 공용 `playground-shared.js`)**: `game_start{mode, speed_ms, ad_mode}` · `game_finish{mode, score, length, foods, level, cause, duration_ms, ad_mode}` · `card_download{mode, score, content}` · `share{method, content: 'result_card'}` · `module_enter{module: 'classic_snake', source}` — 개인정보·자유 입력 없음.
- **정책**: `<head>` AdSense 스니펫(`ca-pub-3391503365418430`), 푸터 `../privacy.html`, `adMode='own'` 하우스 배너 슬롯(홈/플레이/결과), 무료 오락용·유료 결제 없음·현금/상품/경품 없음·개인정보 직접 수집 없음 문구, 사행성 문구 0.
- **무제한·로그인 자리(Chae 추가 확정)**: 티켓 지갑·차감·판 수 제한·광고 시청 강제 없음 — 시작 버튼은 언제나 활성이고 결과 화면의 `다시 도전`·Space 재시작도 무료·무제한. 홈 hero·모드 안내·규칙(♾️)·결과 팁·푸터에 `100% 무제한 플레이 · 횟수 제한 없음 · 티켓 차감 없음` 명시. 기록 패널 아래에 **비활성 안내 1줄** `곧 지원 — Google 로그인으로 내 기록을 다른 기기와 동기화할 예정이에요 — 지금은 이 기기 기록만 표시`(버튼·클릭 동작 없음)을 두어 추후 로그인 연동 자리를 과하지 않게 마련.
- **허브 연동**: 아케이드 2번째 카드 LIVE·`href: classic-snake.html`·썸네일 640×480·`#hero-classic-snake` 바로가기·`module_enter` 연동. 허브 LIVE 4(뇌정지 1초 컷·네온 핀볼 드롭·꼬리 절단 스네이크·클래식 스네이크) · 준비중 21 · 카드 25.

## 3. 검증 결과 (Playwright, 2026-12-23)
| 구분 | 결과 | 시각 (KST) | 비고 |
|---|---|---|---|
| 로컬 (`127.0.0.1:8791/playground/`) | **178 / 178 PASS** · 실패 0 | 08:32:48 ~ 08:33:48 | 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 전부 204 · 동결 6파일 PASS |
| 라이브 (`https://stepbystep-sketch.github.io/playground/`) | **172 / 172 PASS** · 실패 0 | 08:34:58 ~ 08:35:57 | 커밋 `bf8c562` · 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 전부 204 (동결 6파일 체크는 로컬에서만) |

### 3-1. 체크 요약
| 분류 | 체크(로컬·라이브 PASS) |
|---|---|
| 허브 | `hub_cards_25`·`hub_live_4`·`hub_soon_21`·`hub_summary_live4`·`hub_classic_live_anchor`(A·href classic-snake.html)·`hub_classic_badge_live`·`hub_classic_live_copy`·`hub_classic_rule_hook`·`hub_classic_chips`·`hub_classic_thumb_640`(WebP 640×480)·`hub_classic_arcade_second`(꼬리 절단 다음)·`hub_hero_classic`·기존 enterBrain/Ladder/Tail 무손상·`hub_ad_mode_own` |
| 진입·정책 | `module_enter_classic_event`(module classic_snake·source hub)·`cs_title`·오버플로 0·`cs_ad_mode_own`·정책 문구 4종·사행성 0·`cs_meta_version` v1.0.0·AdSense head 1·privacy 링크 1·`cs_hero_rules_copy`·`cs_home_banner_house` |
| 홈·모드 | `cs_modes_3`(comfort/classic/speed)·`cs_default_mode_classic`·`cs_default_tick_constants`(190/140/100)·`cs_start_btn_classic`·모드 전환 UI 3종·`cs_rules_count`(6+)·룰 문구·`cs_records_empty`·`cs_dpad_hidden_default`·`cs_mute_default_off`·데스크톱 힌트(kbd 보임/touch 숨김) |
| 무제한·로그인 자리(추가 확정) | `cs_unlimited_copy`(100% 무제한 플레이·횟수 제한 없음·티켓 차감 없음·몇 판이든 도전)·`cs_no_ticket_wallet`(티켓 지갑/차감 UI 0)·`cs_rules_unlimited`·`result_unlimited_tip`(다시 도전 무제한·무료·티켓 차감 없음)·`cs_login_soon_placeholder`(`곧 지원` 배지 1·Google 로그인 동기화 문구·버튼 0=비활성)·`mobile_no_ticket_wallet`·`mobile_unlimited_copy` |
| 입력 | `input_180_blocked`·`input_same_dir_ignored`·**`input_buffer_two`**(↑+← 2개 큐)·`input_buffer_max2`·`input_buffer_applied_up`(머리 (5,9))·`input_buffer_applied_left`((4,9))·`input_wasd_down`·`input_wasd_left_180_blocked` |
| 벽 충돌 | `wall_crash_gameover`(phase over·cause wall)·`wall_crash_result_screen`·결과 문구(벽 충돌!)·`game_finish_wall_event`(cause wall·score 0)·결과 카드 PNG 1080×1350·`save_card_downloads_png`·`save_card_file_png_ok`·`card_download_event`·`share_event`·`share_fallback_download`·`result_home_btn`·`restart_after_result` |
| 자기 충돌 | `self_body_collision_gameover`(index 5 몸통 → cause self)·`self_result_kicker`(몸통 충돌!)·`game_finish_self_event`·`self_tail_collision_gameover`(꼬리 칸으로 이동도 즉시 사망) |
| 먹이·레벨 | `eat_apple_score10`·`eat_apple_len4`·`eat_apple_foods1_level1`(tick 140 유지)·`eat_apple_respawn_free`·`eat_apple_particles`·`golden_spawn_after5`(left 7900+·max 8000)·`eat_golden_plus50`(10→60)·`eat_golden_len4_cleared`·`golden_expires`(600ms 후 소멸·뱀 생존)·`levelup_foods10_level2`(130.2ms)·`levelup_tick_decreases`·`levelup_floater`·`levelup_foods20_level3`(121.09ms)·`interp_mid_tick_acc70`(보간 파이프라인) |
| 캔버스 픽셀 | 실측: 보드 (r22,g60,b48) / 사과 red 390 / 머리 white 105·dark 282·green 792 / 몸통 green 900 / 황금 yellow — `px_board_green`·`px_apple_red`·`px_head_eyes_white`·`px_head_pupil_dark`·`px_body_green`·`px_golden_yellow` |
| 일시정지·UI | `pause_btn_pauses`·`paused_no_progress`·`resume_btn_resumes`·`space_pauses`·`space_resumes`·`dpad_toggle_on_desktop`·`dpad_btn_queues_down`·`dpad_toggle_off_desktop`·`mute_toggle_on/off`·`pause_quit_home` |
| 속도 모드 | `_mode_ticks` `{comfort: 190, classic: 140, speed: 100}`·`mode_*_tick` 3종·`speed_order`·`game_start_event_*` 3모드 |
| `pg_records_v1` | `records_schema`·`records_top5_len5`·`records_sorted_desc` [70,60,50,40,30]·`records_dropped_lowest`(20 컷)·`records_modes_present`·`records_other_game_preserved`·`records_new_top_first_80`·`records_capped_5_after_add`·`records_ui_rows_5`·`records_ui_first_80`(👑)·`records_tab_empty_comfort`·`records_tab_back_classic`·`reset_first_click_arms_only`·`reset_clears_classic_snake`·`reset_preserves_other_games`·`reset_ui_empty`·`reset_btn_text_back` |
| 모바일 375px | `mobile_home_no_overflow`·`mobile_body_touch`·`mobile_touch_hint_visible`·`mobile_mode_btn_width_ok`·`mobile_dpad_default_hidden`·`mobile_stage_fits`(343×343, x16)·`mobile_play_started`·**터치 스와이프** ↑/←/→(180° 차단)/↓ 4종(`mobile_swipe_*`)·`mobile_dpad_visible_after_toggle`·`mobile_dpad_right_aligned`·`mobile_dpad_btn_44`(56px)·`mobile_dpad_down_queued/applies`·`mobile_dpad_pause`·`mobile_dpad_resume`·`mobile_dpad_toggle_off`·`mobile_console_clean` |
| GA4 | 이벤트 카운트 `page_view 3·hub_view 1·module_enter 1·game_start 6·game_finish 3·card_download 1·share 1` — 필수 5종 전부 present · `collect_204_all` true · `game_start_modes` [classic, comfort, speed] · `game_finish_causes` [self, wall] · `module_enter_ok` |

### 3-2. 스크린샷
- 라이브 375px: `/workspace/downloads/classic-snake-375px.png` (750×1624 · 눈 달린 뱀·빨간 사과·골든 사과·HUD 120점·스와이프 힌트 확인 · 최신 커밋 반영 후 캡처)
- 검증 폴더: `screenshots/playground-classic-snake-local/` · `screenshots/playground-classic-snake-live/` (허브·아케이드 카드·홈(무제한·`곧 지원` 자리 포함)·결과·플레이·결과 카드 PNG·모바일 홈/플레이)
- 검증 JSON: `playground/tools/verify-classic-snake-local.json` · `playground/tools/verify-classic-snake-live.json`

## 4. 알려진 한계 / 다음
1. **실기기(사람 손) 시각·조작감·청음 QA 미실시** — 헤드리스 Chromium(데스크톱 1280·모바일 375 DPR 2, 터치 CDP 스와이프)과 캔버스 픽셀·스크린샷 검증까지.
2. 꼬리 칸으로 들어가는 이동도 사망으로 처리하는 **엄격 클래식 룰**을 택함(관통·무적 없음 요구에 맞춤). 일반 구현처럼 "꼬리가 비워지는 칸은 통과"로 완화하려면 `stepTick`의 자기 충돌 루프에서 마지막 칸을 제외하면 된다.
3. 골든 사과는 **먹이 5개마다 1회·8초 한정**(먹이 수에 포함·레벨업에도 포함). 동시 등장 1개.
4. 레벨업 속도는 `0.93^(level-1)`로 미세 상승하며 **기본 속도의 55% 밑으로는 내려가지 않는다**(편안함 Lv13+ 104.5ms·클래식 Lv13+ 77ms·스피드 Lv13+ 55ms).
5. 신규 코너이므로 별도 기준선 리셋은 없음 — 7일 측정 기준선을 2026-12-23 08:35 ~ 12-30 08:35 KST로 잡아 두는 것을 제안.
6. `pg_records_v1`은 이번에 처음 정의한 공용 키(`{version, games:{...}}`)다. 이후 스톱워치·글로벌 리더보드 작업이 같은 키를 이어 쓰면 `games.<game>` 규칙을 따르면 된다.
7. **무제한 플레이 정책**: 티켓·광고·판 수 제한 없음(광고는 `adMode='own'` 하우스 배너 슬롯만, 강제 시청 없음). 기록 초기화는 사용자가 직접 누를 때만(2단계 확인) 동작한다.
8. **Google 로그인 기록 동기화**는 아직 구현하지 않은 자리 표시자(비활성 `곧 지원` 안내 1줄 · 버튼 없음)다. 로그인·서버 저장이 결정되면 `pg_records_v1`의 `games.classic_snake` 구조를 그대로 동기화 대상으로 삼을 수 있다.
