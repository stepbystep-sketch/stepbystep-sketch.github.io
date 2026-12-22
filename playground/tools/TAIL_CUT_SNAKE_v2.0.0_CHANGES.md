# 놀이터 아케이드 「꼬리 절단 스네이크」 v2.0.0 변경·검증 보고서 — 3D WebGL 아기 뱀 · 넓은 아레나(48×48) 시야 안개·미니맵 · 머리 제외 전 구간 절단 (2026-12-23)

## 0. 한 줄 요약
Chae 지시(`"지렁이는 3d로 구현 해보던가"` → 추가 `"지렁이도 넓은 범위에서 내가 있는 일정 반경으로만 보이게 하고 머리가 아니면 자를수 있게 해. / 지렁이가 아니라 뱀이 나으려나"` → 확정 `"오케이. 의견좋아"` 귀여운 3D 아기 뱀)에 따라
`playground/tail-cut-snake.html`을 **Three.js(r158 WebGL) 3D 디오라마**로 전면 업그레이드하고, **48×48 넓은 오픈 아레나 + 팔로우 카메라 + 내 주변 시야 반경(원형 안개) + 미니맵(레이더)**, **머리(index 0)만 빼고 몸통 어디든(index ≥ 1) 절단** 규칙, **귀여운 3D 아기 뱀**(매끈한 파스텔 비늘 광택·반짝이는 큰 눈 2점 하이라이트·볼터치·갈라진 빨간 혀 낼름·3D 황금 왕관)을 통합했다.
**Three.js CDN 로드 실패·WebGL 미지원·컨텍스트 손실 시 기존 2D 귀여운 뱀 Canvas로 자동 폴백**(2D도 같은 시야 안개·미니맵·카메라 추적·아기 뱀 외형 적용, 오류 화면 없음).
v1.1.2 연속 상대 터치 드래그·멀티터치 ✂️·키보드, v1.1.1 난이도 파라미터(3초 무적·15초 슬로우 스타트·봇 웨이브·첫 먹이 5~8칸), 결과 카드 1080×1350, 스킨 3종, AdSense head 스니펫, `/privacy.html`, `adMode='own'`, GA4 이벤트 모두 유지.

- **v2.0.0 배포**: 커밋 `0741516` (07:36:10 KST 커밋 · 07:36:17 push) → 라이브 반영 확인 2026-12-23 07:36:48 KST (`last-modified` Tue, 22 Dec 2026 22:36:48 GMT) · 라이브=로컬 sha256 앞12 `29f786f47a01` 일치
- **v2.0.0 로컬 검증: 340 / 340 PASS** (2026-12-23 07:32:24 ~ 07:35:05 KST) · **라이브 검증: 340 / 340 PASS** (07:36:58 ~ 07:39:39 KST) — 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 전부 204
- **7일 측정 기준선(스네이크만): 2026-12-23 07:36 KST ~ 2026-12-30 07:36 KST** (v1.2.0 구간은 분리 보관)
- 필수 증빙 스크린샷(라이브 캡처, 실제 픽셀 확인): `/workspace/downloads/snake-v2.0-3d-375px.png`(375px, 3D·안개·미니맵·벌린 입+빨간 혀·타깃 하이라이트 ✂️) · `/workspace/downloads/snake-v2.0-3d-desktop.png`(1280 데스크톱, 같은 장면 1120px 캔버스)

## 1. 변경 파일
| 파일 | 변경 |
|---|---|
| `playground/tail-cut-snake.html` | 3D WebGL 렌더러(`r3*` — Three.js r158 CDN 동적 로드·폴백·시야 안개 셰이더·팔로우 카메라·3D 아기 뱀 인스턴스·3D 먹이/폭탄/별가루/왕관/타깃 링)·2D 폴백 카메라 창·안개·아기 뱀(환대 띠 제거→비늘 광택·갈라진 혀)·미니맵(`#minimap`)·48×48 아레나·머리 제외 절단 로직(`botCutIndexInBlast`·`collisionCutBot`·`dropShardsAlong`·`findCutTarget`)·문구/메타 `v2.0.0` 아기 뱀 톤 (1323+/105−) |
| `playground/tools/verify_tail_cut_snake.py` | v2.0.0 검증 59체크 추가·갱신(3D WebGL 렌더·시야 안개 픽셀 3단·캠 추적·미니맵·타깃 하이라이트·넓은 맵 봇 탐험·index≥1 절단·index 0 머리 무적/정면 충돌 위험·2D 폴백 2종(CDN 차단·WebGL 미지원)) → 총 340체크 (325+/70−) |
| `playground/assets/playground-home-data.js` | 허브 스네이크 카드 hook 1줄: `동글동글 귀여운 실물형 지렁이…` → `동글동글 귀여운 3D 아기 뱀이 나타났다! 넓은 아레나… 머리만 빼고 몸통 어디든 싹둥 절단 — 꼬리를 자르면 역전된다!…` (1+/1−) |
| `playground/tools/TAIL_CUT_SNAKE_v2.0.0_CHANGES.md` | 이 문서 |
| 무변경(동결, HEAD와 바이트 동일 6/6 PASS) | `playground/brain-snap.html`·`playground/brain-levels.js`·`playground/assets/playground-shared.js`·`playground/assets/playground-shared.css`·`ads.txt`·`privacy.html` |
| 무변경(병렬 작업 보호) | `playground/neon-ladder.html` — 건드리지 않음 |

## 2. v1.2.0 → v2.0.0 기능·비주얼 변경
### 2-1. 3D WebGL 디오라마 (Three.js r158 · CDN `jsDelivr → unpkg` · 실패 시 2D 폴백)
- `<canvas id="gameCanvas3d" class="stage-3d">`를 `#stageWrap`에 겹쳐 띄우고 `#gameCanvas`(2D)는 아래에 유지. Three.js는 `three@0.158.0/build/three.min.js`를 **동적으로**(로드 전엔 2D 그대로 동작) 불러온다. `WebGLRenderer({antialias: 버퍼≤704일 때만, preserveDrawingBuffer, pixelRatio=min(dpr,2,1024/704)})` · `PCFSoftShadowMap`(1024, 태양이 플레이어를 따라옴) · `outputColorSpace=SRGB`.
- **시야 안개**: 모든 재질에 `onBeforeCompile`로 월드 좌표 기반 원형 페이드 주입(공유 유니폼 `uFocus`=플레이어, `uVision`=10칸, `fadeStart`=7칸, 색 `#17282c`=배경). 플레이어 주변 10칸(체비쇼프 아님·유클리드)만 또렷, 7→10칸에서 부드럽게 안개로 녹아들고 바깥은 완전히 사라짐(가산 혼합 파티클·링은 검게 페이드).
- **팔로우 카메라**: 원근 `fov 42°`, 고도 50.4°, 방위 17.2° 쿼터뷰, 거리 26칸. 플레이어 머리를 지수 스무딩(6.5/s)으로 추적하고(수동 테스트 모드에서는 즉시 스냅) 시야 안개 중심·태양 그림자 카메라도 함께 따라온다.
- **3D 아기 뱀**(플레이어·봇 공통, `InstancedMesh` 11종 재사용 — geometry/material 재생성 0):
  - 통통한 구체 마디가 겹쳐 이어지는 몸(머리 1.10배 → 꼬리 0.66배 테이퍼, 꼬리 끝 살랑임), `MeshPhysicalMaterial` clearcoat 젤리/비늘 광택, **한 마디 걸러 밝은 파스텔 비늘 띠**(환대 띠 없음).
  - **큰 흰자 눈 + 또렷한 눈동자 + 하이라이트 2점**(큰 반짝이·작은 반짝이), 4.1초 주기 깜빡임, **볼터치**(위쪽 볼), 미소(스마일 토러스 호) / 먹이 3칸 이내면 **살짝 벌린 입**, **갈라진 빨간 혀 2갈래 낼름**(먹이 근접 시 더 자주·길게), 눈·입은 쿼터뷰 카메라 쪽을 바라보게 회전.
  - 1위에게 **3D 황금 왕관**(토러스+원뿔 5+루비 5, 회전·둥실).
  - 무적 실드 = 반투명 3D 글로우 버블 + 회전 링 2개(남은 시간만큼 링 반경 축소).
  - 색: 스킨 3종(딸기 핑크 `#ff8fab`·살구 코랄 `#ff9b76`·허니 골드 `#f7c948`)·봇 15종 파스텔.
- **3D 가든 월드**: 잔디(체크 타일·풀잎·들꽃·격자 CanvasTexture)·흙 옆면(CanvasTexture)의 두툼한 48×48 보드 블록, 넓은 받침 스커트, 아레나 둘레 둥근 나무 울타리(캡슐 기둥+가로대 인스턴스)·조약돌·풀숲·꽃·덤불(충돌 없음·순수 배경). 헤미스피어 + 따뜻한 태양 + 차가운 림 조명, 실시간 그림자.
- **3D 먹이/폭탄/연출**: 빨간 사과(꼭지·잎)·딸기(잎 2장)·나뭇잎·황금 사과(금빛·회전·오라 토러스·바닥 링), 별가루 오브(옥타헤드론), 베리 폭탄(심지 불꽃·바닥 경고 링·줄어드는 퓨즈 링), 폭발 링(가산), 파티클(가산 별가루·위로 솟음), 플로팅 점수 스프라이트, 카운트인/충돌 스프라이트.
- **2D 폴백**: CDN 실패·WebGL 미지원·컨텍스트 손실·3D 초기화/그리기 예외 시 자동으로 기존 2D Canvas(704×704)로 전환. 2D도 22×22칸 카메라 창(부드러운 추적·수동 모드 스냅)·원형 안개 비네트·아기 뱀 외형(환대 띠 제거, 비늘 광택, 갈라진 빨간 혀)·타깃 하이라이트·같은 미니맵을 그린다. 3D 캔버스는 DOM에서 제거되고 HUD 배지가 `🖼 2D`로 바뀐다.

### 2-2. 넓은 아레나(48×48) · 시야 반경 · 미니맵
- `GRID 22 → 48`(48×48=2304칸, 2D 월드 1536px), `VISION_R = 10`칸. 플레이어 시작 `(24,24)` 머리 기준 4칸, 시작 직진 5~8칸 첫 먹이 보장 로직 유지. 아레나 넓이에 맞춰 일반 먹이 수 `10→36`(배틀)·`7→24`(스프린트), 별가루 상한 `12→48`.
- 봇 15마리는 48×48 전체를 자유롭게 돌아다니고(시야 밖에서도 탐험·먹이 경쟁), 시야 밖 봇은 안개로 자연스럽게 페이드된다(화면 밖/안개 밖 봇은 컬링).
- **미니맵(레이더)** `#minimap`(264×264 내부, CSS 78~122px, `#stageWrap` 우상단 오버레이·3D/2D 공통): 아레나 경계(가까운 벽은 노랗게 강조), 내 시야 원(점선), 플레이어(핑크 점+진행 방향 화살표), 시야 안 먹이(초록 점)·황금 사과(항상 노란 링), 시야 안 별가루(라일락 점), 시야 근처 봇 머리(봇 색 점, 4칸 내면 노란 위협 링), 폭탄 반경.

### 2-3. "머리만 빼고 어디든 절단" (index ≥ 1)
- **꼬리 폭탄 폭발**: 반경(체비쇼프) 안에 든 봇 세그먼트 중 **머리(index 0)를 제외한 첫 지점(index ≥ 1)에서 그 자리 절단** — 앞쪽 `[0..k-1]`만 남기고 꼬리 쪽 `[k..]`가 통째로 잘린다(`botCutIndexInBlast`). 남은 길이 < 2면 KO(기존 규칙). 머리만 반경에 들면 절단 없음(무적).
- **충돌 규칙**: 플레이어 머리가 봇 **몸통(index ≥ 1)**에 닿으면 충돌이 아니라 그 지점에서 즉시 절단(무사 통과·점수 획득), **봇 머리(index 0)와 정면 충돌만 위험**(기존 `crashPlayer('bot')` → 부활/게임오버).
- **잘린 몸통 → 별가루 오브**: 절단된 꼬리 세그먼트를 따라 2칸마다(짧으면 1칸마다) 빛나는 별가루 오브(`G.shards`, +15점)가 흩어져 플레이어·봇 모두 먹을 수 있다(`dropShardsAlong`).
- 점수: 절단 1칸당 8점(+KO 40점), 1등 뱀을 KO 또는 3칸 이상 절단 시 역전 보너스 +150, 연속 명중 배율(×2→×3)은 폭발 절단에 유지·충돌 절단도 현재 배율 적용. GA4 `snake_cut_hit`에 `source: 'bomb' | 'collision'` 추가.
- **타깃 하이라이트**: 4칸(맨해튼) 안에 자를 수 있는 봇 몸통이 있으면 그 봇의 2칸 내 몸통 마디가 밝게 빛나고, 가장 가까운 몸통에 노란 펄스 링 + ✂️ 힌트 스프라이트(3D) / 점선 링+✂️(2D), `#cutBtn`에 노란 글로우(`.target`).

### 2-4. 문구·이름 (지렁이 → 귀여운 3D 아기 뱀)
- 히어로 kicker `아케이드 · LIVE · 귀여운 3D 아기 뱀`, 첫 문장 `동글동글 귀여운 3D 아기 뱀이 넓은 아레나에 나타났어요! … 봇 아기 뱀을 머리만 빼고 몸통 어디든 싹둥 잘라…`, 규칙에 '넓은 아레나 & 시야'·'머리만 빼고 어디든 절단' 2줄 추가, 스킨 패널 `🎨 아기 뱀 스킨`, 푸터 `v2.0.0 · 3D 아기 뱀(Three.js WebGL·2D 폴백) · AI 생성 일러스트 없음(자체 제작 3D WebGL·Canvas 그래픽)`, 플레이 HUD에 `🧊 3D / 🖼 2D` 배지, 허브 카드 hook 1줄(§1). 문서 내 '지렁이' 표현 0건.
- 유지: 무료 오락용·유료 결제 없음·현금/상품/경품 없음·개인정보 직접 수집 없음·`../privacy.html`·AdSense `ca-pub-3391503365418430` head 1개·`adMode='own'`·사행성 문구 0.

## 3. 검증 결과 (Playwright, 2026-12-23)
| 구분 | 결과 | 시각 (KST) | 비고 |
|---|---|---|---|
| 로컬 (`127.0.0.1:8788/playground/`) | **340 / 340 PASS** · 실패 0 | 07:32:24 ~ 07:35:05 | 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 전부 204 · 필수 14종 이벤트 전부 발행 |
| 라이브 (`https://stepbystep-sketch.github.io/playground/`) | **340 / 340 PASS** · 실패 0 | 07:36:58 ~ 07:39:39 | 커밋 `0741516` · 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 전부 204 · 모바일 렌더 트레일 3D 유지 |

### 3-1. v2.0.0 신규·갱신 체크 요약 (로컬 PASS)
| 분류 | 체크 |
|---|---|
| 3D WebGL 렌더 | `v200_render_mode_3d`(mode 3d·three 158·webgl·no contextLost)·`v200_3d_canvas_on_stage`·`v200_3d_canvas_704_dpr_le2`·`v200_3d_draw_calls`(calls≥8·tri≥4000·frames≥1)·`v200_3d_shadow_pcfsoft`·`v200_3d_instances_face`(seg·eye·pupil·spark·blush)·`v200_3d_foods_rendered`·`v200_3d_leader_crown`·`v200_3d_hungry_open_mouth`·`v200_3d_forked_tongue_flick`(tongue≥2)·`v200_shield_bubble_3d`·`v200_3d_capture_704` |
| 3D 픽셀(캔버스 캡처+PIL, 투영 좌표) | `_v200_px3d_measure` 실측: 머리 white 143·dark 37·pink 808 / 몸통 pink 282 / 사과 red 359 / 황금 yellow 224 / 안쪽 green(71,141,97) / 중간 페이드(65,129,91) / 시야 밖 fog(23,41,44) → `v200_px3d_inside_green`·`v200_px3d_mid_fade`·`v200_px3d_outside_fog`·`v200_px3d_head_eye_white`·`v200_px3d_head_pupil_dark`·`v200_px3d_head_blush_pink`·`v200_px3d_body_pink`·`v200_px3d_food_apple_red`·`v200_px3d_food_golden_yellow` |
| 카메라·시야 안개 | `v200_camera_quarter_perspective`(원근 fov42·고도 50.4°·방위 17.2°·거리 26~29)·`v200_camera_follows_player`(target=(9,9)월드)·`v200_camera_follows_moved_player`((40,40)로 이동 후 추적)·`v200_vision_fog_uniforms`(vision 10·fadeStart 7.0)·`v200_vision_fog_follows_player` |
| 미니맵 | `v200_minimap_state`(grid 48·visionR 10·bots≥1·foods≥1)·`v200_minimap_canvas_drawn`(비투명 픽셀>3000)·`v200_minimap_near_wall`(벽 5칸 내 true) |
| 타깃 하이라이트 | `v200_target_highlight_body_only`(bot1 idx 3·dist≤4)·`v200_target_ring_and_scissors_hint`·`v200_target_cutbtn_highlight` |
| 넓은 아레나 | `v200_wide_grid_48`·`v200_wide_bots_outside_vision_exist`(시야 밖 봇≥2)·`v200_wide_bots_outside_vision_move`(8초간 시야 밖에서 이동)·`v200_wide_food_count`(≥30) |
| 머리 제외 절단(폭발) | `cut_cut_ok_bomb_r2`(len 8→4, 폭탄 (18,14) r=2)·`v200_bomb_cuts_at_body_index`(10칸 봇이 index 4에서 절단→앞 4칸 유지)·`v200_bomb_cut_severed_6_reversal_198`(severed 6·1등 봇 절단 역전 +150 → +198)·`v200_bomb_head_only_immune`(머리만 반경에 든 봇3 무손상)·`v200_bomb_severed_drops_orbs`(별가루 3개 (18,16)(18,14)(18,12))·`event_snake_cut_hit_bomb_source` |
| 충돌 절단/머리 위험 | `v200_combo_window_expired_before_collision`·`v200_collision_body_cut_at_index6`(몸통 index 6 충돌→앞 6칸 유지·무사 통과)·`v200_collision_body_cut_score`(+32·hits 2·severed 10)·`v200_collision_body_cut_drops_orbs`(별가루 (25,24)(25,22))·`event_snake_cut_hit_collision_source`·`v200_collision_index1_ko`(index 1 절단→KO +64)·`v200_head_collision_is_danger`(봇 머리 정면 충돌→crashed cause bot)·`v200_head_collision_revive_modal`·`v200_head_collision_ends_result` |
| 2D 폴백 | `fb_cdn_blocked_mode_2d`(reason cdn-failed)·`fb_cdn_blocked_no_3d_canvas`·`fb_2d_worm_pink_center`(pink 350)·`fb_2d_fog_vignette_edge`((24,43,46))·`fb_2d_garden_board_green`((64,141,101))·`fb_2d_minimap_drawn`·`fb_2d_pill_label`(🖼 2D)·`fb_2d_minimap_info`·`fb_cdn_no_errors` / `fb_no_webgl_mode_2d`(reason no-webgl)·`fb_no_webgl_playable`·`fb_no_webgl_no_errors`·`fb_no_webgl_3d_canvas_absent` |
| 모바일 375px | `mobile_v200_3d_mode`(mode 3d·버퍼 1024·pr 1.45·calls≥8)·`mobile_v200_minimap_visible`·`mobile_v200_pill_3d` + 기존 터치 드래그 4방향·연속 90°·데드존·180° 차단·멀티터치 ✂️ pointerId 분리 전부 PASS 유지 |
| 문구·버전 | `v200_no_worm_wording`(지렁이 0건)·`v120_hero_worm_copy`(3D 아기 뱀)·`v120_skin_panel_title`(아기 뱀 스킨)·`v120_meta_version`/footer/debug `v2.0.0`·`v120_render_tag` 'baby-snake-v2.0.0'·`hub_tail_snake_worm_copy`(허브 카드 '3D 아기 뱀') |

### 3-2. 기존 v1.1.x·v1.2.0 체크 유지
- 절단·폭탄·역전 174점·연속 명중 ×2(278점)·먹이 +10/황금 +30/파편 +15·가두기 +30·충돌→부활→게임오버·시간 종료 완주 티켓·결과 카드 1080×1350 저장/공유·스킨 해금·보상형 의향·GA4 14종 이벤트 전부 PASS 유지.
- v1.1.1 난이도 수치(무적 3000ms·WARMUP 195→150ms·CUT_FUSE 1100ms·COOLDOWN 1400ms·BOOST 5000ms·COMBO 4500ms·MIN_CUT_LEN 4) 무변경. v1.1.2 드래그 상수(DEADZONE 16·anchor 갱신·pointerId 분리) 무변경.
- 폭발 절단 테스트 지오메트리만 새 규칙(index ≥ 1 첫 지점 절단)에 맞춰 변경(예: 6칸 봇 `[{2,13},{2,12},{1,12},{1,11},{1,10},{1,9}]`, 폭탄 (2,10) r=1 → index 3 절단, severed 3, +174).

## 4. 알려진 한계 / 다음
1. **실기기(사람 손) 시각·조작감 QA 미실시** — 헤드리스 Chromium(데스크톱 1280·모바일 375 DPR 2, SwiftShader WebGL)과 캔버스 캡처·스크린샷 검증까지.
2. SwiftShader에서 모바일 1024×1024 버퍼 장시간 연속 rAF 렌더 시 WebGL 컨텍스트 손실이 1회 관찰됨(→2D 폴백으로 게임은 정상 진행). 대응: 고해상도 버퍼에서 MSAA 생략·수동(검증) 모드에서 rAF 3D 재그리기 생략·컨텍스트 손실 시 2D 자동 폴백. 실기기 GPU에서는 문제 없을 것으로 보나 미확인.
3. 7일 컷오프 측정 기준선은 v2.0.0 배포 시각으로 리셋 필요(기존 v1.2.0 구간 분리 보관).
4. '지렁이→뱀' 최종 명칭·비늘 디테일은 아기 뱀 톤으로 마감 — 추가 조정은 문구(`v120_*` 문구 체크)와 3D 재질(`M.body`·stripe)만 손보면 됨.
