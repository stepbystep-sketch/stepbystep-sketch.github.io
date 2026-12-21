# 놀이터 아케이드 「꼬리 절단 스네이크」 v1.0 변경·검증 보고서 (2026-12-22)

## 0. 한 줄 요약
놀이터 허브 아케이드 1순위(다음 공개 1순위) 카드 **'꼬리 절단 스네이크'**를 `COMING SOON` → **LIVE**로 전환하고,
`playground/tail-cut-snake.html`에 **꼬리 절단(Tail Cut) 전략 스네이크** 오리지널 변형 모듈을 배포했다.
길어질수록 느려지고 위험하지만, **길이 4 이상에서 ✂️ 꼬리 절단**(Space / 엄지 버튼)으로 꼬리를 떼어내면
5초간 가벼워지고, 잘린 꼬리는 **1.1초 뒤 폭발하는 꼬리 폭탄**이 되어 반경 안의 봇 지렁이를 절단한다.
**1등 거대 지렁이를 절단하면 역전 보너스 +150점**, 4.5초 안에 연속 명중하면 배율 **×2 → ×3**.
봇 **15마리 60초 역전 배틀** + **봇 8마리 30초 스프린트**, 티켓 지갑·보상형 의향·결과 카드 PNG 1080×1350·GA4(`G-958D5B9T8Y`) 통합.

- 커밋: `2f4382f` (2026-12-22 02:29 KST push) → 보고서 `5cffb04`
- 라이브 반영 확인: **2026-12-22 02:30:01 KST** — `https://stepbystep-sketch.github.io/playground/tail-cut-snake.html` HTTP 200(로컬 sha256 앞16자 `5224b9140cf63fa3` = 라이브 동일), 허브 카드 LIVE·`assets/playground-home-data.js` 라이브 sha256 일치(`e26cf730b09d6594`).
- 모듈 7일 측정 시작 기준: **2026-12-22 02:30:01 KST** (모듈1 3구간·모듈2 7일 컷오프·허브 01:49:56 전환율 측정과 분리 집계).

## 1. 파일 변경
| 파일 | 변경 |
|---|---|
| `playground/tail-cut-snake.html` | **신규** 아케이드 모듈 (단일 HTML + 바닐라 JS + Canvas2D + Web Audio 자체 합성, 외부 라이브러리 0) |
| `playground/assets/playground-home-data.js` | `tail-snake` 카드 `status: 'soon'` → `'live'`, `href: 'tail-cut-snake.html'`, `moduleKey: 'tail_cut_snake'`, 훅·칩·CTA LIVE 문구, `badge: '다음 공개 1순위'` 제거 |
| `playground/index.html` | 메타(타이틀·description·og) LIVE 3종 반영, `#homeSummary` 초기 문구 `LIVE 3 · 준비중 21`, 지갑 규칙에 아케이드 꼬리 절단 1줄(완주 +1 하루 3판·역전 성공 +1 하루 1회·부활 −1·스킨 해금 −1) 추가, 히어로 LIVE 아이콘 매핑에 arcade(🕹️) 추가 — **그 외 카드/필터/칩/도구함 로직 무변경** |
| `sitemap.xml` | `playground/tail-cut-snake.html` 추가 (lastmod 2026-12-22) |
| `index.html` (루트 포털) | 놀이터 카드 LIVE 3종·'꼬리 절단 스네이크 LIVE' 문구·타이틀/메타 최소 갱신 |
| `playground/tools/verify_tail_cut_snake.py` | **신규** Playwright 전수 검증 스크립트 (186체크 + GA4 수집 검사 + 동결 5파일 git HEAD 바이트 비교) |
| `playground/tools/TAIL_CUT_SNAKE_v1.0_CHANGES.md` | 이 문서 |

### 동결 준수 (무변경 — `git show HEAD:`와 바이트 동일, 검증 스크립트가 체크)
`playground/brain-snap.html` · `playground/brain-levels.js` · `playground/neon-ladder.html` · `playground/assets/playground-shared.js` · `playground/assets/playground-shared.css` — 5개 파일 전부 무변경.
공용 허브 스타일·모듈2 카드도 손대지 않아 모듈1 3구간·모듈2 7일 측정 구간이 갈라지지 않는다.

## 2. 게임 설계 (오리지널 변형 — 원작 명칭·에셋 복제 0)
### 2-1. 핵심 메카닉: 꼬리 절단(Tail Cut) 전략 스네이크
- **이동**: 22×22 그리드(논리 704×704, DPR≤2). 길이 4로 시작, 길이가 길수록 이동 간격이 느려진다(`148 + min(70, (길이−4)×5) ms`).
- **먹이**: 일반 구슬 **+10점·길이 +1**, 황금 코어 **+30점·길이 +2** (4.5초 후 재등장). 반경 안 먹이는 폭발 시 **에너지 파편(삼각형, +15점, 성장 없음)**으로 바뀐다.
- **✂️ 꼬리 절단**(길이 4 이상, 쿨다운 1.4초): 몸통 앞쪽 `max(3, ⌊길이/2⌋)`칸만 남기고 꼬리를 떼어낸다.
  - 잘린 구간 중앙에 **꼬리 폭탄** 생성: 퓨즈 **1.1초**, 반경 `1 + min(2, ⌊잘린 칸/3⌋)` (1칸→r1, 3~5칸→r2, 6칸↑→r3).
  - 절단 직후 **5초간 이동 0.72배 가속**(가벼워짐 — 보너스, 짧아진 몸).
  - 폭발: 반경(체비쇼프) 안 봇 지렁이의 꼬리를 `max(반경 내 칸 수, ⌈봇 길이/2⌉)`칸 절단 → 칸당 **+8점**, 봇 KO 시 **+40점**, 봇 점수도 절단 칸×8 감소.
  - **역전 보너스**: 폭발 직전 1등 봇(거대 지렁이)을 절단(3칸↑ 또는 KO)하면 **+150점**·`reversal` 기록.
  - **연속 명중 콤보**: 4.5초 안에 폭발이 봇을 명중할 때마다 체인이 쌓여 배율 **×1 → ×2 → ×3**(최고 3연속).
  - **가두기 보너스**: 봇이 이동할 곳이 없어 플레이어 몸에 둘러싸여 킬 되면 **+30점**(플레이어의 인접 몸 칸 2개 이상).
- **봇 15마리**(스프린트 8마리): AI 봇(0번 '번개'는 길이 8·120점으로 시작하는 초기 거대 지렁이). 봇도 먹이를 먹고 성장, 벽·몸·폭탄 반경을 피해 이동, 죽으면 1.9~2.6초 후 길이 3으로 재등장.
- **순위**: 점수 내림차순(동점 시 길이→플레이어 우선) — 플레이어 vs 봇. 1등 봇 머리에 👑, 폭탄 폭발로 순위 역전.
- **충돌**: 벽·내 몸·봇 몸 → 충돌. **판당 1회, 티켓 1장으로 부활**(2.2초 무적·4초 가속·3칸), 부활 소진 후 재충돌 시 게임오버. 시간 종료까지 생존하면 완주.

### 2-2. 모드·스킨·티켓 (기존 허브 지갑 규칙과 조화)
- **모드 2종**: 🏟️ **역전 배틀** 60초·봇 15마리(+먹이 10) / ⚡ **30초 스프린트** 30초·봇 8마리(+먹이 7). 시작마다 **새 6자리 시드**로 봇 이동·먹이 위치 결정(결과 카드에 시드 기록).
- **스킨 3종**: 네온 그린(기본) / 선셋 핑크(🎟 1장) / 사이버 골드(🎟 1장) — 색감만 변경(플레이 영향 0).
- **티켓**: 시간 종료 **완주 +1**(하루 3판) · **역전 성공(1위 또는 역전 보너스) +1**(하루 1회) · **부활 −1** · **스킨 해금 −1**. 보상형 광고 의향은 지갑 모달 '광고 보고 티켓 3장' → `reward_ad_intent purpose=snake`(own 모드: 의향만 기록·지급 0, 무료 대안 유지). 공용 `playground-shared.js` 지갑 그대로 사용(`pg_tickets_v1`).
- **기록**: `pg_snake_state_v1`(최고 점수·최고 순위·누적 꼬리 절단·오늘 완주 적립·보유 스킨)에 로컬 저장. 실사진·개인정보·서버 전송·유료 결제·사행성 표현 0.

### 2-3. 연출·사운드·접근성
- Canvas2D: 그리드·글로우 먹이/황금 코어/파편·폭탄 범위 점선+퓨즈 링·스네이크(눈·길이별 테이퍼)·1등 👑·폭발 링·파티클(상한 300)·플로팅 점수·화면 흔들림·3·2·1 카운트인.
- **Web Audio 자체 합성**(외부 음원 0): 먹이·황금·파편·절단·폭발·명중·역전 팡파르·충돌·부활·카운트·UI. 음소거 토글(🔊/🔇, `pg_snake_muted_v1` 저장).
- `prefers-reduced-motion`: 파티클 축소·흔들림 제거·화면 애니메이션 최소화. 자체 CSS에 `word-break:keep-all` 적용(모바일 한글 1글자 줄바꿈 방지).
- 푸터 고지: "무료 오락용 · 유료 결제 없음 · 현금/상품/경품 없음 · 개인정보 수집·외부 전송 없음 · 기록·티켓은 이 기기에만 저장 · AI 생성 일러스트 없음(자체 제작 Canvas 그래픽)".

### 2-4. 조작
- **데스크톱 1280px**: 방향키/WASD 이동 · **Space** 꼬리 절단 · 그만두기 확인 모달. 화면 클릭 ✂️ 버튼도 동작.
- **모바일 375px**: `body.touch` 감지 시 **가상 D-pad(4버튼 58×54px)** + **큼직한 '✂️ 꼬리 절단' 엄지 버튼(≈114px 높이, flex 1)** + **캔버스 스와이프(18px 이상, 300ms 리플)**. `touch-action: manipulation`(캔버스·버튼·D-pad), 작은 드래그(12px 미만) 무시, 가로 스크롤 0, 플레이 화면 하단 배너 슬롯은 16px 간격+구분선.
- 버튼 상태: 길이 4 미만 `먹이 1개 더!` · 쿨다운 `재장전…` · 가능 `✂️ 꼬리 절단! N칸 폭탄 · 반경 R`.

### 2-5. 결과 카드 PNG 1080×1350 · 공유
- 결과 화면: 킥커(완주/🏆 1위 역전왕!/💥 게임오버), 요약 4칸(점수·순위·꼬리 절단·명중 봇), **결과 카드 캔버스 1080×1350**(코너 라벨·제목·날짜/모드/시드·점수 원·순위·TOP 3 리그표·통계 3칸(꼬리 절단·명중 봇·최고 연속)·배지 3종(역전 성공·무료 오락용·현금·상품 없음)·하단 문구·URL·고지 — 패널 내부(y<1260)에 모두 배치), **TOP 5 순위표**(1위 👑·내 행 강조), 티켓 적립 안내, 버튼(💾 저장 · 📤 공유 · 🔄 다시 도전 · 🏠 홈).
- 저장: `tail-cut-snake-result-<시드>.png` 다운로드. 공유: `navigator.share` 지원 시 PNG 파일 공유, 미지원 시 다운로드+문구 복사 폴백(`share` 이벤트).

## 3. GA4 이벤트 (`G-958D5B9T8Y`, collect HTTP 204 확인)
| 이벤트 | 파라미터 | 발생 |
|---|---|---|
| `hub_view` · `hub_category_select` | 기존 | 허브 (기존 그대로) |
| `module_enter` | `module: 'tail_cut_snake'`, `source: 'hub'` | 허브 카드/히어로 진입 시(sessionStorage 표식, 15초 내 1회) |
| `snake_start` | `mode`, `seed`, `skin`, `bots`, `ad_mode` | 판 시작 |
| `snake_eat` | `kind`(`orb`/`gold`/`shard`), `score` | 먹이 섭취 |
| `snake_tail_cut` | `len_before`, `cut_cells`, `radius`, `combo` | 꼬리 절단 발동 |
| `snake_cut_hit` | `bots_hit`, `cells_cut`, `ko`, `leader_hit`, `reversal`, `mult`, `score` | 폭탄 폭발(명중 0회 포함) |
| `snake_crash` | `cause`(`wall`/`self`/`bot`), `t` | 충돌 |
| `snake_revive` | `t`, `tickets` | 티켓 부활 |
| `snake_block` | `t` | 가두기 보너스(+30) |
| `snake_skin_unlock` | `skin` | 스킨 해금 |
| `snake_complete` | `mode`, `result`(`timeup`/`crash`), `score`, `rank`, `total`, `len`, `cuts`, `hits`, `ko`, `reversal`, `max_combo`, `tickets` | 판 종료(완주·게임오버) |
| `ticket_earn` / `ticket_spend` | `reason`(`snake_complete`/`snake_reversal`/`free_alt`/`reward_ad` · `snake_revive`/`snake_skin_*`), `amount`, `balance` | 공용 지갑 |
| `reward_ad_intent` | `ad_mode`, `purpose: 'snake'` | 지갑 모달 '광고 보고 티켓 3장' |
| `share` | `method`(`native`/`download`), `content: 'result_card'` | 결과 카드 저장·공유 |

로컬·라이브 검증에서 collect 응답 전부 **HTTP 204** 확인. 개인정보·이름 입력 없음(전송 파라미터는 게임 수치·시드뿐).

## 4. 검증 결과 (Playwright `verify_tail_cut_snake.py` — 186체크)
| 구분 | 로컬 (127.0.0.1:8788) | 라이브 (stepbystep-sketch.github.io/playground/) |
|---|---|---|
| 시각 | 2026-12-22 02:33:19 ~ 02:35:34 | 2026-12-22 02:35:38 ~ 02:37:53 |
| 결과 | **186/186 PASS** (실패 0) | **186/186 PASS** (실패 0) |
| 콘솔 에러 / 페이지 에러 | 0 / 0 | 0 / 0 |
| 같은 출처 4xx | 0 | 0 |
| 가로 스크롤 | 데스크톱 1280 · 모바일 375 전 화면 0 | 0 |
| GA4 collect | 전부 HTTP 204 | 전부 HTTP 204 |
| 동결 5파일 git HEAD 바이트 동일 | 통과 | 통과 |

### 4-1. 허브
- 아케이드 1번 카드 = `a#enter-tail-snake.mcard.live`(→ `tail-cut-snake.html`), 배지 `LIVE`·COMING SOON/준비 중 문구 0, `#hero-tail-snake` 히어로 바로가기 생성.
- `.mcard` 24장 = LIVE 3 + 준비중 21 · `#homeSummary` "LIVE 3 · 준비중 21" · 아케이드 `LIVE 1` · 아케이드 필터 시 카드 4장만·안내 "지금 바로 1종!".
- 기존 `#enterBrain`(brain-snap.html)·`#enterLadder`(neon-ladder.html) LIVE 그대로, 지갑 규칙에 코너2 문구 유지 + 아케이드 1줄 추가.

### 4-2. 모듈 홈·정책
- 모드 2종(역전 배틀 60초·봇 15 / 30초 스프린트 30초·봇 8) · 스킨 3종(네온 기본, 선셋·골드는 `🎟 1장` 잠금) · 음소거 기본 꺼짐 · 룰 6항목.
- 필수 고지 4종(무료 오락용·유료 결제 없음·현금/상품/경품 없음·개인정보 수집·외부 전송 없음) 홈·푸터 노출, 사행성 문구(`잭팟`·`꽝`·`x5`·`현금 보상`·`환전`·`도박`) 0.

### 4-3. 플레이 시나리오 (결정적 시드 + 디버그 스텝으로 전수 검증)
- **실시간 루프**: 시작 → 3·2·1 카운트인(컷 버튼 비활성) → 300ms 내 플레이 시계 증가·플레이어 이동 확인(이후 검증은 `__tailSnakeDebug.setManual(true)` + `advance(ms)`로 고정).
- **키보드**: ArrowDown→nextDir(0,1), ArrowRight→(1,0), **Space** → 꼬리 절단.
- **꼬리 절단 1차**(길이 4 → 3): 폭탄 (2,10)·r1·퓨즈 1100ms, 5초 가속 활성, 버튼 비활성. 700ms엔 미폭발, 1200ms 후 폭발:
  - 1등 거대 봇(번개, 500점·길이 6) 절단 → `reversal=true`, `severed=3`, **점수 174**(= (8×3 + 150) × 1), 봇 500→476점·길이 6→3, 파편 생성, `snake_cut_hit {bots_hit:1, cells_cut:3, leader_hit:1, reversal:1, mult:1, score:174}`.
- **먹이**: 일반 +10·길이 +1(점수 184·길이 7), 황금 +30·길이 +2(점수 214·길이 9) + `snake_eat` orb/gold.
- **꼬리 절단 2차 + 콤보**: 길이 9 → 4(5칸 절단, r2, 중심 (8,5)), 봇1 절단(4칸, 길이 8→4) → **배율 ×2 적용** `snake_cut_hit {bots_hit:1, cells_cut:4, mult:2, score:64}` → 점수 278, comboHits 2·maxCombo 2.
- **충돌·부활**: 벽 충돌 → `phase=crashed`·부활 모달·`snake_crash {cause:'wall'}` → `#reviveBtn` → `ticket_spend {reason:'snake_revive', amount:1}`·`snake_revive` → 잔액 1→0, 길이 3, 2.2초 무적·4초 가속, 부활 소진. 재충돌 → `snake_complete {result:'crash'}` → 결과 화면 '게임오버'·완주 티켓 0.
- **결과 카드 저장(다운로드)**: `tail-cut-snake-result-<시드>.png` 1080×1350·20KB↑, `share {method:'download', content:'result_card'}`.
- **다시 도전 → 완주**: 새 시드·점수 0으로 시작 → 같은 방식으로 역전 성공(174점) → 시간 종료: `result=timeup`·순위 2/16 → **완주 +1·역전 +1 = 티켓 2장**(잔액 0→2), `ticket_earn {snake_complete}`·`ticket_earn {snake_reversal}`·`snake_complete {tickets:2}`. 결과 요약 174·2/16·컷 1·명중 1, 티켓 안내 "완주 +1 · 역전 +1", TOP 5 첫 행 1등 봇(.top)·2행 나(.me).
- **스킨 해금**: 선셋 핑크 확인 모달 → `ticket_spend {snake_skin_sunset, 1}`·`snake_skin_unlock {skin:'sunset'}` → 잔액 2→1, `body[data-skin=sunset]`·버튼 잠금 해제. 홈 기록: 최고 278점·최고 2위·누적 절단 3·오늘 완주 1/3.
- **보상형 의향**: 지갑 모달 `#tmAdBtn` → `reward_ad_intent {ad_mode:'own', purpose:'snake'}`·"준비 중" 안내·잔액 변화 0, 무료 티켓은 이미 받음 안내.
- **음소거**: 🔇 ↔ 🔊 `aria-pressed` 전환.
- **그만두기**: 확인 모달 → 홈 복귀, `snake_complete`·`ticket_earn` 추가 0.
- **쇼케이스**: 봇 15·먹이 10이 실제로 움직이는 3.5초 자동 조종 플레이(점수 60·길이 10·생존) — `pg3_desktop_11_play_bots.png`.

### 4-4. 모바일 375×812 (is_mobile·has_touch·DPR 2)
- 허브 가로 스크롤 0·아케이드 LIVE 카드 탭 진입 → `module_enter tail_cut_snake`.
- `body.touch` 적용·D-pad 표시(4버튼 58×54px ≥44px)·✂️ 버튼 높이 ≈114px·캔버스/버튼 `touch-action: manipulation`·플레이 배너 16px+구분선·가로 스크롤 0(홈/플레이/결과).
- 30초 스프린트 시작(총 9마리) → D-pad ▲ 터치로 방향 전환 적용 → 캔버스 스와이프(←)로 방향 전환·300ms 리플 표시 → 9px 드래그는 무시 → ✂️ 엄지 버튼 탭으로 꼬리 절단(폭탄 생성·`snake_tail_cut`) → 폭발 → 시간 종료 완주(완주 +1, 잔액 1) → 결과 카드 1080×1350·공유 탭 → 다운로드 폴백·`share` 이벤트.
- 콘솔·페이지 에러 0.

### 4-5. GA4 수집 내역 (로컬·라이브 동일)
- 데스크톱: `hub_view` 1 · `hub_category_select` 2 · `reward_ad_intent` 2(hub·snake) · `module_enter` 1 · `snake_start` 2 · `snake_tail_cut` 3 · `snake_cut_hit` 3(mult 1/2/1) · `snake_eat` 2(orb·gold) · `snake_crash` 2 · `snake_revive` 1 · `snake_complete` 2(crash·timeup) · `ticket_earn` 3(free_alt·snake_complete·snake_reversal) · `ticket_spend` 2(snake_revive·snake_skin_sunset) · `snake_skin_unlock` 1 · `share` 2.
- 모바일: `module_enter` 1 · `snake_start` 1 · `snake_tail_cut` 1 · `snake_cut_hit` 1 · `snake_complete` 1 · `ticket_earn` 1 · `share` 1. 전부 HTTP 204.

## 5. 산출물 (공용 Drive 폴더 `187D3x51Fc8bV5EluA6DOrhVwVq895h3S`)
- 보고서: `TAIL_CUT_SNAKE_v1.0_CHANGES.md`(Google Doc 변환 업로드)
- 검증 JSON: `verify-snake-local.json` · `verify-snake-live.json`
- 스크린샷 19장(라이브 실물): 데스크톱 11(`pg3_desktop_01_hub` · `02_hub_arcade` · `03_home` · `04_countin` · `05_cut_bomb` · `06_combo_hit` · `07_crash_revive_modal` · `08_result_crash` · `09_result_timeup` · `10_home_sunset_skin` · `11_play_bots`) + 결과 카드 PNG 2(`pg3_desktop_result_card_crash` · `pg3_desktop_result_card_timeup`, 1080×1350) + 모바일 5(`pg3_mobile_01_hub` · `02_home` · `03_countin` · `04_cut` · `05_result`) + 모바일 결과 카드 PNG 1(`pg3_mobile_result_card`, 1080×1350).
- 데이터 탭 199~227행(29행)에 각 링크·설명 기록.

## 6. 측정 후 폴리싱 백로그 (측정 동결 유지 — 코드 미수정)
1. `neon-ladder.html` ① 결과 카드 PNG 하단 URL 텍스트가 내부 카드 라운드 테두리 선과 겹침(비차단, Muse 325행).
2. `neon-ladder.html` ② 플레이 화면 상단 칩과 캔버스 하단의 PERFECT·GOOD·MISS 카운트 중복 노출(비차단, Muse 325행).
3. 허브 `index.html` ③ 모바일 티켓 카드 '광고 보고 티켓 3장' → `3/장` 어색한 줄바꿈(비차단, Muse 327행).
4. 허브 `index.html` ④ 모바일 한글 1글자 줄바꿈('의향만 기록돼/요' · '네온 벽돌 콤보 브레이/커' · '스텝바이스텝 미/니 도구함') → `word-break: keep-all` 보강 후보(비차단, 제미나이 328행·Muse 329행).

→ 4건 모두 7일 측정 종료 후 일괄 폴리싱으로 이월. 이번 작업에서는 공용 CSS·모듈2·허브 기존 스타일 무변경(위 동결 5파일 + `index.html` 스타일/구조 변경 없음; `index.html`은 문구·지갑 규칙 1줄·아이콘 매핑만 최소 변경).

## 7. 남는 것 / 다음
- **실기기 QA 미검증**: iOS Safari 스크롤·터치 지연·Web Audio 물리 무음 스위치·실제 모바일 발열은 헤드리스 Chromium 375px 검증까지이며 실기기 QA는 미검증으로 유지한다.
- 7일 컷오프(모듈 3 분리 집계, 2026-12-22 02:30 KST 시작): 허브 아케이드 카드→모듈 진입률, 1판 완주율, **꼬리 절단 발동률·역전 성공률**(`snake_tail_cut`/`snake_cut_hit reversal`), 재도전율, 결과 카드 공유, 보상형 의향(`purpose=snake`).
- 다음 모듈 후보: 2인 대결 '군고구마 vs 찐감자 1:1 배구' · 캐릭터 '캐릭터·별명·관상 놀이터'(코너3) · 박자 '네온 비트 타이밍 컷'.
- 쇼츠 훅: "길어질수록 위험하지만, 꼬리를 자르면 역전된다!" — 15~30초 안에 첫 절단·폭발이 터지는 템포(3·2·1 후 약 5~10초 내 첫 먹이·절단 가능).
