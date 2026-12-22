# 놀이터 아케이드 「꼬리 절단 스네이크」 v1.2.0 변경·검증 보고서 — 귀여운 실물형 지렁이 리스킨 (2026-12-23)

## 0. 한 줄 요약
Chae 542·544행(`지렁이 게임도 진짜 지렁이 모양으로 귀엽게 만들고.`) → Muse 547·548행 분담 확정에 따라
`playground/tail-cut-snake.html`의 **네온 사각 블록 뱀을 동글동글 마디가 이어진 귀여운 실물형 핑크/코랄 지렁이로 전면 리스킨**했다.
**기능·난이도·조작(v1.1.2 연속 상대 터치 드래그·멀티터치 ✂️·키보드, v1.1.1 무적 실드·슬로우 스타트·봇 웨이브·첫 먹이 5~8칸 보장) 로직은 0건 변경**(아래 4절 diff 검증).
캔버스 벡터 드로잉만으로 구현해 **외부 이미지 의존 0**, 기존 `<head>` AdSense 스니펫·`/privacy.html` 푸터 링크·`adMode='own'` 슬롯 유지.

- **v1.2.0 배포 커밋: `0c1b297`** (2026-12-23 06:01:20 KST) · push 06:01:2x KST (`d8ec53a..0c1b297`)
- **라이브 반영 확인: 2026-12-23 06:01:53 KST** (`last-modified` 2026-12-23 06:01:53 KST = 22 Dec 21:01:53 GMT, URL `https://stepbystep-sketch.github.io/playground/tail-cut-snake.html`) · 로컬=라이브 sha256 일치(`5345b60e…`)
- **7일 측정 기준선(스네이크만): 2026-12-23 06:01 KST ~ 2026-12-30 06:01 KST** (v1.1.2 구간은 분리 보관)
- 허브 카드 문구 1줄(`playground/assets/playground-home-data.js` hook)은 병렬 「네온 핀볼 드롭」 작업과 같은 작업 트리에서 수정돼 **`d8ec53a`(핀볼 커밋, 05:59:46 KST)에 함께 포함**됐다. 라이브 hub home-data `last-modified` 06:03:18 KST, `동글동글 귀여운 실물형 지렁이로 태어났다! …` 확인.

## 1. 변경 파일
| 파일 | 변경 |
|---|---|
| `playground/tail-cut-snake.html` | 귀여운 실물형 지렁이 렌더러(`wormPalette`·`drawWormFace`·`drawSnake`)·가든 배경(`drawGardenBg`)·먹이/파편/폭탄 드로잉(`drawFood`·`drawApple`·`drawStrawberry`·`drawLeaf`·`drawShard`·`drawBomb`)·스킨/봇 팔레트·메타/문구·`v1.2.0` 표기 (411+/98−) |
| `playground/tools/verify_tail_cut_snake.py` | v1.2.0 리스킨 검증 21체크 추가(문구·스킨 라벨·AdSense head·privacy 푸터·캔버스 픽셀 8종·모바일 375 쇼케이스) + 9238167 고지문 변경(`개인정보 직접 수집 없음`) 반영 + 동결 목록 갱신 + 핀볼 개편으로 바뀐 허브 코너2 문구 단언 완화 — 총 281체크 (98+/9−) |
| `playground/assets/playground-home-data.js` | 스네이크 카드 hook 1줄에 '동글동글 귀여운 실물형 지렁이' 반영(핀볼 커밋 `d8ec53a`에 포함·라이브 확인) |
| `playground/tools/TAIL_CUT_SNAKE_v1.2.0_CHANGES.md` | 이 문서 |
| 무변경(동결, HEAD와 바이트 동일) | `playground/brain-snap.html`·`playground/brain-levels.js`·`playground/assets/playground-shared.js`·`playground/assets/playground-shared.css`·`ads.txt`·`privacy.html` = 6/6 PASS |
| 참고(다른 작업: 병렬 네온 핀볼 드롭 개편 `d8ec53a`) | `index.html`·`playground/index.html`·`playground/neon-ladder.html`·`sitemap.xml`·`playground/assets/brain-snap/thumb-corner2-pinball.webp`·`playground/tools/verify_neon_pinball.py` — 이번 스네이크 작업에서 손대지 않음 |

## 2. v1.1.2 → v1.2.0 비주얼 리스킨 내용
### 2-1. 귀여운 실물형 지렁이 (플레이어·봇 공통 `drawSnake`)
- **연결 몸통 + 둥근 마디**: 인접 셀 사이를 테두리색→몸통색 2패스 라운드 스트로크로 이어 붙이고, 꼬리→머리 순서로 마디를 겹쳐 그려 끊김 없는 지렁이 실루엣. 마디 반지름은 머리 `baseR×1.10` → 꼬리로 갈수록 `×0.66`까지 가늘어지고 끝 마디 `×0.82`(꼬리 끝).
- **마디별 입체 음영·젤리 하이라이트**: 마디마다 왼쪽 위 광원 기준 방사형 그라디언트(밝은 톤→몸통→어두운 톤) + 반투명 흰 하이라이트 타원 + 얇은 림 외곽선 → 동글동글한 입체감.
- **환대(지렁이 특유의 연한 띠)**: 길이 4 이상이면 머리 뒤 2번째 마디(길이 6 이상은 3번째까지)에 연한 크림·분홍 톤의 밴드와 밴드 가장자리 링을 그린다.
- **반짝이는 눈**: 머리 방향으로 캔버스를 회전해 얼굴을 그림. 흰자(따뜻한 흰색)·진한 눈동자(앞쪽 응시)·2개 하이라이트(큰 점+작은 점). 4.1초 주기로 짧게 깜빡임(110ms 닫힘+110ms 반쯤, `prefers-reduced-motion`에서는 끔 — 순수 드로잉).
- **발그레한 볼터치**: 양 볼에 방사형 핑크 블러시.
- **미소 입 / 먹이 근접 시 벌리는 입**: 평소엔 둥근 미소 호(弧), 가장 가까운 먹이(또는 파편)가 맨해튼 거리 3칸 이내이고 `phase==='play'`이면 살짝 벌린 입 + 분홍 혀. (판정 로직 무관, 그리기 전용)
- **살짝 출렁이는 꼬리 끝**: 마지막 두 마디에 진행 수직 방향 사인파 오프셋(±0.11셀, 그리기 좌표만 — `cells`·충돌 판정 불변).
- **왕관**: 1위 지렁이 머리 위 👑 기존 유지(새 머리 반지름 기준).

### 2-2. 컬러·스킨
- **플레이어 기본**: 핑크/코랄 실물형 지렁이. 스킨 ID(`neon`/`sunset`/`gold`)·가격·해금 로직은 그대로 두고 색·라벨만 리스킨:
  - `neon` → **딸기 핑크**(기본, `#ff8fab` 계열)
  - `sunset` → **살구 코랄**(티켓 1장, `#ff9b76` 계열)
  - `gold` → **허니 골드**(티켓 1장, `#f7c948` 계열)
  - 홈 스킨 도트 CSS(`.sk-dot`)도 같은 색 계열·원형으로 변경, 패널 제목 `🎨 지렁이 스킨`.
- **봇 지렁이 15종 파스텔 팔레트**: 민트·연보라·오렌지·버터·스카이·애플그린·라일락·아쿠아·살구·올리브·페리윙클·코랄·민트그린·샌드·스카이틸 — 플레이어 핑크와 구분되며, 눈·볼터치·마디·환대가 동일하게 적용된다.

### 2-3. 배경 (세련된 가든 톤, 눈부시지 않게)
- 캔버스 배경을 네온 보라(`#0c0722→#150c3a`)에서 **가든 트와일라잇**(`#1c3a34→#23323f→#2e2742`: 짙은 잔디 그린→청록 슬레이트→부드러운 플럼)으로 교체.
- 은은한 빛망울 3개(민트·살구·라벤더), 잔디 체크 타일(알파 .022), 정적 장식 84개(흙 알갱이·풀잎 3가닥·작은 들꽃 5장·조약돌·이슬 반짝이 — 시드 `mulberry32(20261223)` 고정), 얇은 격자(.035), 가장자리 비네트(.26)로 지렁이에 시선 집중.
- `.stage`·`.result-canvas` 배경색·`theme-color`·카운트인/충돌 오버레이 틴트도 가든 톤으로 맞춤.

### 2-4. 먹이·파편·꼬리 폭탄 (전부 Canvas 벡터, 외부 이미지 0)
- **일반 먹이(`orb`)**: 셀 좌표 기반 결정적 3종 — **사과**(빨간 사과·꼭지·잎·하이라이트), **딸기**(하트형·씨앗 점 7개·초록 꼭지잎), **나뭇잎**(그라디언트 잎·잎맥·하이라이트). 점수·판정·종류(`orb`)는 기존과 동일.
- **황금 먹이(`gold`)**: **황금 사과** — 금빛 그라디언트·반짝이 별 2개·금꼬리, 기존 `#fde047` 글로우 계열 유지.
- **파편(`shard`)**: 라일락-핑크 4각 별가루(회전·반짝임).
- **꼬리 폭탄**: 산딸기 톤 베리 폭탄(입체 그라디언트·하이라이트·금색 불꽃 별) + 금색 퓨즈 카운트다운 링·점선 반경은 기존 그대로.
- **결과 카드(`drawSnakeCard`)**: 배경을 가든 톤(`#16302c→#2c2a55→#3a2744`)·민트/핑크/라벤더 빛망울·패널 틴트로 조화. 레이아웃·문구·1080×1350 규격·저장/공유 동작 동일.

### 2-5. 문구·메타
- `<meta name="version">`·푸터·`APP_VERSION` → `v1.2.0`, 디버그 `constants.RENDER = 'cute-worm-v1.2.0'` 추가(읽기 전용).
- description/og:description과 히어로 kicker에 '귀여운 실물형 지렁이' 반영, 히어로 첫 문장 `동글동글 귀여운 실물형 지렁이로 태어났어요!` 추가(기존 '길어질수록…역전' 문구와 `snake_title`·정책 문구 유지).
- 규칙 첫 줄: `먹이(사과·딸기·나뭇잎) … 황금 사과` 로 갱신.
- 푸터 고지문: `… AI 생성 일러스트 없음(귀여운 실물형 지렁이·먹이 자체 제작 Canvas 그래픽).` — 무료 오락용·유료 결제 없음·현금/상품/경품 없음·개인정보 직접 수집 없음·`../privacy.html` 링크 유지.
- AdSense 확인 스니펫(`ca-pub-3391503365418430`) `<head>` 내 그대로 유지, `adMode='own'` 슬롯 그대로(실제 광고 미호출).

## 3. 검증 결과 (Playwright, 2026-12-23)
| 구분 | 결과 | 시각 (KST) | 비고 |
|---|---|---|---|
| 로컬 (`127.0.0.1:8788/playground/`) | **281 / 281 PASS** · 실패 0 | 05:58:20 ~ 06:00:46 | 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 22+7건 전부 204 |
| 라이브 (`https://stepbystep-sketch.github.io/playground/`) | **281 / 281 PASS** · 실패 0 | 06:02:06 ~ 06:04:33 | 커밋 `0c1b297` · 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 22+7건 전부 204 |

- 기존 v1.1.2 검증(모바일 375px 실제 CDP 터치 드래그 4방향·연속 90° 턴·anchor 갱신·데드존 16px·180° 차단·스크롤 차단·멀티터치 ✂️ pointerId 분리·데스크톱 키보드/WASD/Space·마우스 드래그) **전부 PASS 유지**.
- 기존 v1.0·v1.1·v1.1.1 시나리오(절단·폭탄·역전 174점·연속배율 ×2·먹이 +10/황금 +30/파편 +15·가두기 +30·충돌→부활→게임오버·시간종료 완주 티켓 적립·결과 카드 1080×1350 저장/공유·스킨 해금·보상형 의향·GA4 14종 이벤트) **전부 PASS 유지**.
- 동결 확인: `brain-snap.html`·`brain-levels.js`·`playground-shared.js`·`playground-shared.css`·`ads.txt`·`privacy.html` = HEAD와 바이트 동일 6/6 PASS.

### 3-1. v1.2.0 신규 리스킨 체크 21종 (로컬·라이브 모두 PASS)
| 분류 | 체크(요약) | 결과 |
|---|---|---|
| 버전·문구 | `v120_meta_version`·`v120_version_footer`·`v120_version_debug`·`v120_render_tag`·`v120_hero_worm_copy`·`v120_rules_food_copy`·`v120_skin_panel_title`·`v120_skin_labels`(딸기 핑크/살구 코랄/허니 골드) | PASS |
| 정책·유지 | `v120_adsense_head_snippet`(head 내 `adsbygoogle.js?client=ca-pub-3391503365418430` 1개)·`v120_privacy_footer_link`(`footer a[href='../privacy.html']`) | PASS |
| 캔버스 픽셀(가든 배경) | `v120_bg_garden_tone` — 배경 영역 평균 `r35 g55 b61`(구 네온 보라 아님, 녹색 우세) | PASS |
| 캔버스 픽셀(눈·볼터치) | `v120_worm_head_eye_white`(흰자 ≥30px)·`v120_worm_head_pupil_dark`(눈동자 ≥80px)·`v120_worm_head_blush_pink`(볼터치 핑크 ≥200px) | PASS |
| 캔버스 픽셀(마디) | `v120_worm_body_pink`(핑크 마디 ≥250px)·`v120_worm_body_gloss`(하이라이트 흰색 ≥4px) | PASS |
| 캔버스 픽셀(먹이) | `v120_food_apple_red`(사과 빨강 ≥60px)·`v120_food_golden_apple`(황금 사과 노랑 ≥80px) | PASS |
| 모바일 375px | `mobile_v120_meta_version`·`mobile_v120_hero_worm_copy`·`mobile_v120_worm_screen`(6마디 지렁이 플레이 화면) + 캡처 `pg3_mobile_06_worm_375.png`·`pg3_desktop_12_worm_reskin.png` | PASS |

- 픽셀 체크는 캔버스 `getImageData`를 704 기준으로 정규화(DPR 1/2 공통)하고, 깜빡임(110ms) 프레임을 피하도록 70ms 간격 8회 샘플링 후 지표별 최댓값을 사용한다.

### 3-2. 375px 스크린샷 직접 눈 확인 (§ brief)
- 증빙 캡처: **`/workspace/downloads/snake-v1.2.0-cute-worm-375px.png`**(375×812 @2x 뷰포트) · `snake-v1.2.0-cute-worm-canvas.png`(캔버스 근접) · 검증 산출 `screenshots/playground-snake-{local,live}/pg3_mobile_06_worm_375.png`.
- 확인 내용: 플레이어 딸기 핑크 지렁이의 **둥근 마디·입체 음영·하이라이트·연한 환대 띠 2마디**가 이어지고, 머리에 **흰자·눈동자·반짝이 하이라이트가 있는 두 눈**, **볼터치**, **미소 입(먹이 3칸 이내에서는 살짝 벌린 입)**, 진행 방향을 향한 얼굴 회전이 보임. 봇 지렁이(민트·스카이·버터·라일락·애플그린·오렌지 등)도 같은 얼굴·마디로 구분됨. 먹이는 사과·딸기·나뭇잎·황금 사과가 구분되고, 배경은 어둡고 차분한 가든 톤에 작은 들꽃·풀잎·조약돌이 은은하게 깔려 지렁이가 돋보임. 라이브 검증 스크린샷도 로컬과 동일한 새 렌더링 확인.

## 4. 기능·난이도·조작 로직 무변경 검증 (v1.1.2 대비)
- 백업 `/workspace/tmp/snake-reskin/tail-cut-snake.v112.bak.html`(편집 전)과 `difflib` 비교: 변경 블록은 **메타/문구/CSS 스킨 도트·스테이지 배경/APP_VERSION·SKINS 색·BOT_COLORS 팔레트/그리기 함수(`drawSnake`·`drawWormFace`·`drawGardenBg`·`drawFood` 계열·`draw`의 배경·먹이·파편·폭탄 호출부와 오버레이 틴트)/결과 카드 배경색/debug `RENDER` 상수뿐**이다.
- 아래 게임플레이 블록은 v1.1.2와 **바이트 동일(IDENTICAL)**: `constants`(GRID·CELL·COUNTIN_MS·DRAG_DEADZONE=16·START_INVULN_MS=3000·WARMUP_MS=15000·WARMUP_START_MS=195·WARMUP_END_MS=150·CUT_COOLDOWN_MS=1400·CUT_FUSE_MS=1100·BOOST_MS=5000·COMBO_WINDOW_MS=4500·MIN_CUT_LEN=4·DAILY_TICKET_CAP=3·REVIVE_COST=1), `MODES`(battle/sprint duration·bots·orbs·botTickMin/Max·waves), `newRun()`(시작 상태·봇 웨이브·첫 먹이 5~8칸 보장), `playerTickMs()`(195→150ms 슬로우 스타트·148ms·길이 보정·boost 0.72), `setDir()`(1틱 버퍼·180° 차단), `placeBot()`·`spawnFood()`·`maintainFoods()`·`botTick()`·`cutTail()`·`explode()`·`standings()`·`step()`·`finishRound()`, 터치 드래그 블록(`dragStart/Move/End`·`bindDragSurface`·플로팅 조이스틱), 키보드 핸들러, `snapshot()`.
- `git diff --numstat 9238167 0c1b297`: `playground/tail-cut-snake.html` 411+/98−, `playground/tools/verify_tail_cut_snake.py` 98+/9−. 그 외 게임 파일 무변경.

## 5. 7일 측정 기준선 (스네이크만 리셋 · Muse 548행)
- v1.0 구간: 2026-12-22 02:30 ~ 2026-12-22 23:36 KST (폐기)
- v1.1 1차 구간: 2026-12-22 23:36 ~ 2026-12-23 00:18 KST (폐기·42분)
- v1.1.1 구간: 2026-12-23 00:18 ~ 2026-12-23 04:01 KST (분리 보관)
- v1.1.2 구간: 2026-12-23 04:01 ~ 2026-12-23 06:01 KST (분리 보관·약 2시간)
- **v1.2.0 구간(새 기준선): 2026-12-23 06:01 KST ~ 2026-12-30 06:01 KST** (라이브 반영 06:01:53 KST)
- 모듈1(`brain-snap.html`)·허브 등은 이번 작업에서 무변경. 코너2(`neon-ladder.html` → 「네온 핀볼 드롭」)는 병렬 개편 `d8ec53a`에서 별도로 리셋·기록.

## 6. 남는 것 / 다음
1. **실기기(사람 손) 시각·조작감 QA 미실시** — 헤드리스 Chromium 375px·1280px 및 캔버스 픽셀·스크린샷 검증까지. 제미나이 교차검수(귀여움·가독성·375px 눈/볼터치 크기) 요청.
2. 7일 컷오프 판단 지표(기존 동일): 허브 아케이드 카드→모듈 진입률, 1판 완주율, 꼬리 절단 발동률·역전 성공률, 재도전율, 결과 카드 공유, `snake_crash` cause·t 분포. 리스킨 전/후(v1.1.2 vs v1.2.0) 비교.
3. 다음 슬롯(제미나이 Day1 「5.00초 블라인드 스톱워치」 명세, 리더보드→룰렛 코어)은 Muse 548·551행 순서 유지.
4. 검증 스크립트 참고: 9238167 고지문 변경으로 `REQ_COPY`를 `개인정보 직접 수집 없음`으로 갱신했고, 깜빡임 프레임 때문에 픽셀 체크는 8회 샘플링 최댓값을 사용한다. 병렬 핀볼 개편으로 허브 코너2 문구가 바뀌어 `hub_wallet_note_keeps_corner2_rule`로 완화했다.
