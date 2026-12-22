# 놀이터 아케이드 「꼬리 절단 스네이크」 v1.1.2 변경·검증 보고서 (2026-12-23)

## 0. 한 줄 요약
Chae 520행(`지렁이는 버튼 아니라 터치 드래그로 방향 바꾸도록.`) → Muse 521행 분담 → 제미나이 522행 UX 스펙 → Muse 523행 확정에 따라
`playground/tail-cut-snake.html`의 **모바일 하단 D-pad를 제거**하고 **캔버스·하단 드래그 패드의 연속 상대 터치 드래그(플로팅 조이스틱형)**로 방향 전환을 바꿨다.
**난이도 수치(v1.1.1 파라미터)는 변경 0건**(아래 4절 diff 검증), 사다리·모듈1·허브·공용 파일도 무변경이다.

- **v1.1.2 배포 커밋: `6743ab4`** (2026-12-23 04:00:17 KST) · push 04:00:20 KST
- **라이브 반영 확인: 2026-12-23 04:01:01 KST** (`last-modified` 04:00:58 KST, URL `https://stepbystep-sketch.github.io/playground/tail-cut-snake.html`)
- **7일 측정 기준선(스네이크만): 2026-12-23 04:01 KST ~ 2026-12-30 04:01 KST** (v1.1.1 구간은 분리 보관)

## 1. 변경 파일
| 파일 | 변경 |
|---|---|
| `playground/tail-cut-snake.html` | D-pad 제거·드래그 패드/플로팅 조이스틱·연속 상대 터치 드래그·pointerId 분리 ✂️·touch-action:none·카운트인 1줄 안내·문구·버전 `v1.1.2` 표기 |
| `playground/tools/verify_tail_cut_snake.py` | v1.1.2 터치 드래그 QA(실제 CDP 터치 이벤트)·데스크톱 WASD/마우스 드래그·동결 목록 확장(사다리·허브 포함) — 총 262체크 |
| `playground/tools/TAIL_CUT_SNAKE_v1.1.2_CHANGES.md` | 이 문서 |
| 무변경(동결) | `playground/neon-ladder.html`·`playground/index.html`·`playground/assets/playground-home-data.js`·`playground/brain-snap.html`·`playground/brain-levels.js`·`playground/assets/playground-shared.js`·`playground/assets/playground-shared.css` = git HEAD와 바이트 동일 |

## 2. v1.1.1 → v1.1.2 변경 내용
### 2-1. 모바일 하단 방향 버튼(D-pad) 제거
- `.dpad`·`.dpad-btn` HTML 4버튼과 CSS·pointerdown/click 핸들러 삭제. `.dpad, .dpad-btn` DOM 개수 0.
- 대신 하단 왼쪽에 **드래그 패드**(`#dragPad`, 375px 기준 약 161.5×100px, `body.touch`에서 표시)·오른쪽에 **✂️ 꼬리 절단 엄지 버튼** 유지(약 171.5×100px — 114px→100px로 줄여 하단 조작 영역 높이 14px 절감).
- 데스크톱(`body:not(.touch)`)은 드래그 패드 숨김 · ✂️ 버튼 전체 폭 62px 유지.

### 2-2. 연속 상대 터치 드래그(플로팅 조이스틱형)
- 조작 표면: `#gameCanvas`(캔버스)과 `#dragPad`(하단 드래그 패드) 둘 다 `pointerdown` 시작.
- **데드존 16px 고정** (`DRAG_DEADZONE = 16`, 스펙 14~18px 범위 안). `max(|dx|,|dy|) < 16`이면 무시 → 짧은 탭·미세 흔들림 오인식 방지.
- **지배축 판정**: `|dx| >= |dy|` → 좌/우, 아니면 상/하.
- **anchor 갱신**: 방향을 커밋할 때마다 anchor를 현재 포인터 위치로 이동 → 손가락을 떼지 않고 연속 90° 턴 가능.
- **1틱 1방향 입력 버퍼·180° 즉시 역방향 차단**: 기존 `setDir()` 그대로 호출(로직 무변경). 커밋은 nextDir에 저장되고 다음 틱에 적용.
- **플로팅 조이스틱 인디케이터**(`#dragStick`): 터치 지점에서 28px 위에 반투명 링(104px) 표시, 가운데 노브가 현재 입력 방향으로 20px 이동하며 ▲▼◀▶ 화살표 표시(중립은 •). `pointer-events:none`, 터치 중에만 표시.
- 드래그 중 표면에 `active` 클래스(드래그 패드 테두리 실선 강조).
- `setPointerCapture` 사용 + `window` 보조 리스너로 손가락이 캔버스 밖으로 나가도 드래그 유지, blur/visibilitychange/pointercancel에 정리.

### 2-3. 안전선·멀티터치·데스크톱
- **touch-action:none**: `#stageWrap`·`#gameCanvas`·`.controls`·`#dragPad`에 적용. `body.playing`·`.stage-wrap`·`.controls`·`#dragPad`에 `overscroll-behavior: contain` → 드래그 중 페이지 스크롤·pull-to-refresh 충돌 방지. `user-select:none`·`-webkit-touch-callout:none` 유지.
- **✂️ 꼬리 절단 버튼 + pointerId 분리**: 드래그 상태는 `drag.pointerId` 하나만 추적하고 다른 pointerId 이벤트는 무시. ✂️ 버튼은 터치/펜에서 `pointerdown`으로 즉시 동작(마우스·키보드는 기존 `click` 유지, 700ms 중복 click 억제). 왼손 드래그 중 오른손 ✂️ 탭이 와도 드래그가 끊기지 않음.
- **데스크톱 유지**: 방향키·WASD·Space 그대로. 캔버스 마우스 드래그(`pointerType: mouse`, 왼쪽 버튼)도 같은 핸들러로 호환.
- **카운트인 1줄 안내**: 캔버스 하단에 `화면을 드래그해 방향 전환 · ✂️ 꼬리 절단` (`#countinTip`, 카운트인 중에만 표시, 한 줄 nowrap).
- 문구: 홈 안내 1줄(`모바일은 화면을 드래그해 방향 전환`), 규칙 목록에 `방향 전환` 1줄 추가, 모바일 플레이 힌트 `화면 드래그 방향 전환 · ✂️ 꼬리 절단 엄지 버튼`.

### 2-4. 버전 표기
- `<meta name="version" content="v1.1.2">`, 푸터 `… 꼬리 절단 스네이크 v1.1.2 ·`, JS `APP_VERSION = 'v1.1.2'`, `__tailSnakeDebug.constants.VERSION`·`DRAG_DEADZONE` 노출.
- `snapshot()`에 `version`·`drag`(active/pointerId/anchorX/anchorY/startX/startY/dir/moved) 추가(검증용 읽기 전용).

## 3. 검증 결과 (Playwright, 2026-12-23)
| 구분 | 결과 | 시각 (KST) | 비고 |
|---|---|---|---|
| 로컬 (`127.0.0.1:8788/playground/`) | **262 / 262 PASS** · 실패 0 | 03:57:25 ~ 03:59:46 | 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 전부 204 |
| 라이브 (`https://stepbystep-sketch.github.io/playground/`) | **262 / 262 PASS** · 실패 0 | 04:01:06 ~ 04:03:28 | 커밋 `6743ab4` · 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 204 |

### 3-1. 모바일 375px 실탭/드래그 QA (필수 7항목 — 실제 CDP `Input.dispatchTouchEvent` 터치 이벤트)
| # | 항목 | 결과 | 체크 이름(요약) |
|---|---|---|---|
| 1 | 상·하·좌·우 4방향 드래그 전환 | **PASS** | `mobile_drag4_right/up/left/down_nextdir`·`_stick`·`_released`(12) + `mobile_drag4_applied_down` |
| 2 | 손 떼지 않고 연속 90° 전환(anchor 갱신) | **PASS** | `mobile_continuous_90_right_down_left_up`·`mobile_continuous_anchor_follows_pointer`·`mobile_continuous_hold_same_pointer`·`mobile_continuous_stick_dirs`·`mobile_continuous_applied_up` |
| 3 | 짧은 탭(데드존 미만) 오인식 방지 | **PASS** | `mobile_deadzone_15px_ignored`·`mobile_deadzone_17px_triggers_left`·`mobile_short_tap_ignored` |
| 4 | 정반대 방향(180°) 급반전 차단 | **PASS** | `mobile_reverse_180_blocked`·`mobile_reverse_180_no_crash` |
| 5 | 드래그 중 스크롤/pull-to-refresh 충돌 없음 | **PASS** | `mobile_touch_action_none`·`mobile_overscroll_contain`·`mobile_scroll_surface_exists`·`mobile_drag_no_scroll`(scrollY 80 유지)·`mobile_drag_up_during_scroll_test` |
| 6 | 왼손 드래그 중 오른손 ✂️ 멀티터치(pointerId 분리) | **PASS** | `mobile_multitouch_drag_started`·`mobile_multitouch_cut_works`(cuts 1·len 3·bomb 1)·`mobile_multitouch_drag_survives`·`mobile_multitouch_drag_persists_after_cut_finger_up`·`mobile_multitouch_continuous_turn_after_cut`·`mobile_multitouch_released` |
| 7 | 데스크톱 키보드(화살표/WASD+Space) 유지 | **PASS** | `keyboard_arrowdown_nextdir`·`keyboard_arrowright_nextdir`·`keyboard_w_nextdir_up`·`keyboard_d_nextdir_right`·`keyboard_arrowright_restore`·`cut_space_triggers_bomb` |
| 추가 | 플로팅 조이스틱 인디케이터·하단 드래그 패드·카운트인 1줄·버전 | **PASS** | `mobile_drag_pad_*`(6)·`mobile_*_stick`·`mobile_countin_tip_*`(3)·`v112_*`(8)·`desktop_*`·`v112_mouse_drag_*`(4) |

- 기존 D-pad/스와이프/리플 전용 체크(`mobile_dpad_*`·`mobile_swipe_*`·`mobile_ripple_300ms`·`mobile_small_drag_ignored`)는 v1.1.2 드래그 체크로 대체했다. 나머지 v1.0·v1.1·v1.1.1 시나리오(절단·폭탄·역전 174점·연속배율 ×2·먹이·충돌→부활→게임오버·시간종료 완주·결과 카드 1080×1350·스킨·보상형 의향·GA4 14종)는 전부 유지·PASS.
- 동결 확인: `brain-snap.html`·`brain-levels.js`·`neon-ladder.html`·`index.html`·`playground-home-data.js`·`playground-shared.js`·`playground-shared.css` = git HEAD와 바이트 동일(7/7 PASS).

## 4. 난이도 파라미터 무변경 검증 (v1.1.1 대비)
`/workspace/tmp/tail-cut-snake.v111.bak.html`(편집 전 v1.1.1)과 `difflib` 비교 및 `git diff -U0` 확인:
- **변경 블록은 메타 1·CSS/컨트롤 UI·문구·카운트인 팁·푸터 버전·APP_VERSION/DRAG_DEADZONE 상수·`updateHud` 안내 토글·`showScreen` body.playing·✂️ 버튼 핸들러·드래그 블록·`snapshot`/debug 노출뿐**이다(게임플레이 구간 변경 0).
- 아래 블록은 v1.1.1과 **바이트 동일(IDENTICAL)**:
  - `constants+modes`(`START_INVULN_MS=3000`·`WARMUP_MS=15000`·`WARMUP_START_MS=195`·`WARMUP_END_MS=150`·`CUT_COOLDOWN_MS=1400`·`CUT_FUSE_MS=1100`·`BOOST_MS=5000`·`MIN_CUT_LEN=4`·`DAILY_TICKET_CAP=3`·`REVIVE_COST=1`·`MODES.battle/sprint` duration·bots·orbs·botTickMin/Max·waves)
  - `newRun()`(시작 상태·봇 웨이브·첫 먹이 5~8칸 보장), `playerTickMs()`(195→150ms 슬로우 스타트·148ms·길이 보정·boost 0.72), `setDir()`(1틱 버퍼·180° 차단), `placeBot()`, `spawnFood()`, `maintainFoods()`, `botTick()`, `cutTail()`, `explode()`, `standings()`, `step()`~`finishRound()`, `drawSnake()`, `draw()`
- `git diff --numstat`(커밋 `6743ab4`): `playground/tail-cut-snake.html` +145 / −74, `playground/tools/verify_tail_cut_snake.py` +200 / −50. 사다리·모듈1·허브·공용 파일 무변경.

## 5. 7일 측정 기준선 (스네이크만 리셋 · Muse 523행)
- v1.0 구간: 2026-12-22 02:30 ~ 2026-12-22 23:36 KST (폐기)
- v1.1 1차 구간: 2026-12-22 23:36 ~ 2026-12-23 00:18 KST (폐기·42분)
- **v1.1.1 구간(분리 보관): 2026-12-23 00:18 KST ~ 2026-12-23 04:01 KST** (라이브 반영 04:01:01, 약 3시간 43분)
- **v1.1.2 구간(새 기준선): 2026-12-23 04:01 KST ~ 2026-12-30 04:01 KST**
- 사다리(`neon-ladder.html`)·모듈1(`brain-snap.html`)·허브(`playground/index.html`)는 무변경이라 기존 7일 측정(2026-12-23 00:18 ~ 2026-12-30 00:18 KST) 유지.

## 6. 남는 것 / 다음
1. **실기기(사람 손) 조작감 QA 미실시** — 헤드리스 Chromium 375px 실 CDP 터치 이벤트 검증까지. 제미나이 교차검수(드래그 반응거리·오작동·스크롤 충돌) 요청.
2. 7일 컷오프 판단 지표: 허브 아케이드 카드→모듈 진입률, 1판 완주율, 꼬리 절단 발동률·역전 성공률, 재도전율, 결과 카드 공유, `snake_crash` cause·t 분포(터치 드래그 변경 전/후 비교).
3. v1.0 폴리싱 백로그(역전 배지 등) 유지.
