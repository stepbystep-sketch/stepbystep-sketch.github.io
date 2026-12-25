# 🍠 군고구마 vs 찐감자 1:1 배구 (sweet-potato-volley.html) v1.0.0 — Day3 구현·배포 보고

- 배포: GitHub Pages `https://stepbystep-sketch.github.io/playground/sweet-potato-volley.html` (HTTP 200) — 2026-12-25 17:18 KST 반영
- 허브: `https://stepbystep-sketch.github.io/playground/` — **LIVE 8 · 준비중 19** (27장 = LIVE 8 + 준비중 19), 2인 대결 카테고리 `LIVE 1 · 준비중 3`(2인 대결 첫 LIVE)
- 커밋: `769070d` (main → origin/main) · 라이브 sha256 `7488aca66b039102…` = 로컬 일치, 허브·홈데이터·auth·firestore.rules·썸네일도 라이브 sha 일치
- 검증: **로컬 167/167 PASS**(17:16:47) · **라이브 167/167 PASS**(17:18:30) — `playground/tools/verify-sweet-potato-volley-{local,live}.json`
- 스크린샷: `screenshots/playground-sweet-potato-volley-{local,live}/` (375 로비·2P 로비·진행·슬로모션·결과 + 결과 카드 1080×1350 + 허브 375 + 데스크톱 1280 + Firebase 규칙 게시 화면)
- 기준: AI 팀 게시판 `대화` **982행**(제미나이 검수) · **983행**(Muse 채택·지시) · `데이터` 344행 명세
- Firestore 규칙: `playground/tools/firestore.rules`에 `sweet_potato_volley_(ai_easy|ai_mid|ai_hard)` 추가 → **Firebase 콘솔(stepbystep-playground · (default)) 게시 완료** (2026-12-25 17:24 KST history 최상단 `오늘 • 5:24 오후`, 재로드 후 편집기 텍스트 sha256 `193684d2e7d68b13…` = 로컬 파일과 일치 · 스크린샷 `fb-rules-published.png`)

## 1. 변경 파일

| 파일 | 내용 |
|---|---|
| `playground/sweet-potato-volley.html` | **신규** — 단일 HTML(2,440줄)·Vanilla JS·자체 벡터 Canvas·Web Audio·`playground-shared.js`·`playground-auth.js` 연동. 타사 상표·스프라이트·음원 복제 0 |
| `playground/assets/playground-home-data.js` | `sweetpotato-volley` 카드 `soon` → **`live`**(href `sweet-potato-volley.html`, moduleKey `sweet_potato_volley`, 훅·칩·CTA `지금 1:1 배구 시작 →`, extra 배지 `2인 대결 첫 LIVE`), `updated: 2026-12-25` |
| `playground/index.html` | 허브 정적 문구 `6개 카테고리 · LIVE 8 · 준비중 19`, title/description/og 갱신(LIVE 8종·배구 추가), 히어로 `⚔️ 군고구마 vs 찐감자 1:1 배구 바로 가기` |
| `playground/assets/playground-auth.js` | **가산만**(기존 7종 동작 무변경) — `BOARDS.sweet_potato_volley_ai_{easy,mid,hard}`(kind `score` = 최고 연승), `LOCAL_BOARD_MAP.sweet_potato_volley`, `localPayloadFor`/`localEntryFromRemote`에 `gameKey` 분기(detail `mode·maxRally·smash·winStreak`), `formatValueText` → `최고 N연승`, 모듈 VERSION 1.1.0 유지 |
| `playground/tools/firestore.rules` | `isScoreBoard`에 `^sweet_potato_volley_(ai_easy|ai_mid|ai_hard)$` + 주석(상한 100,000 = 최고 연승) |
| `playground/assets/home/thumb-sweetpotato-volley.webp` | COMING SOON 이모지 → LIVE 카드용 대표 이미지 **640×480 WebP(24,054B)** — `tools/build_sweetpotato_volley_thumb.py`로 자체 제작(HTML/CSS 렌더) |
| `sitemap.xml` | `sweet-potato-volley.html` lastmod 2026-12-25 추가 |
| `playground/tools/verify_sweet_potato_volley.py` | 로컬·라이브 전수 검증 스크립트(167 체크) |
| `playground/tools/build_sweetpotato_volley_thumb.py` | LIVE 썸네일 생성 스크립트 |

기존 7종 동결 파일(`brain-snap.html`·`brain-levels.js`·`neon-ladder.html`·`tail-cut-snake.html`·`classic-snake.html`·`stopwatch-5s.html`·`newyear-card.html`·`bomb-timer.html`)과 `playground-shared.js/.css`·`ads.txt`·`privacy.html`은 **sha256 12/12 불변**(검증 `frozen_files_unchanged` PASS). 난이도 수치·기존 게임 무변경, Deadline Defense·Pulse Zero 무접촉. 새 가입·결제·개인정보 수집 0.

## 2. 확정 명세 구현 (982·983행)

- **게임 키/경로**: `sweet_potato_volley` · `playground/sweet-potato-volley.html` · 2인 대결 · 100% 무제한·게스트 우선·`adMode=own`·AdSense head 스니펫·`/privacy.html` 푸터
- **모드**: 1P vs AI(기본) / 2P 같은 기기(모바일 상하 분할 — 상단 P2 덱 180° 회전, 데스크톱·넓은 화면 기본은 좌우 키보드, `#ctrlSplitBtn`/`#ctrlKbdBtn` 토글)
- **1P AI 3단계**: ①**포근(초급) — 첫 진입 기본값**(`.level-btn[data-level="easy"].active`, `#curLevelNote` "첫 진입 기본값" 화면 확인) 오차 ±52px(5랠리+ ±44)·지연 200ms·이속 0.78×(328px/s)·스매시 15%·다이빙 0% ②노릇(중급) ±24(±18)·95ms·0.92×(386px/s)·50%·35% ③바삭(고급) ±8(±5)·35ms·1.00×(420px/s)·82%·80%, 12랠리+ 오차 +4px. **연승 시 몰래 상향 금지** — 결과창의 `다음 단계 도전 1탭` 버튼으로만 다음 난이도
- **목표 점수**: 3점 선승(기본) / 5점 선승 옵션 · **2:2(4:4) 듀스 2점 차** · **최대 5점(7점) 서든데스 캡** — 3:2·4:3·5:4는 승리 아님, 4:2·5:3·5:4(4:4 이후) 승리 실측(`scoring_target3`, `scoring_target5`)
- **물리 상수 실측 일치**: `BALL_R=22` · `BALL_GRAV=1150`(캐릭터 `1650`) · `SERVE_Y=140` · `V_MAX=920`(뜨거운 군밤 공 `1060`) · `NET_X=400`·`NET_W=12`·`NET_H=155`(상단 293) · `CHAR_R=34`·`CHAR_SPEED=420`·`CHAR_JUMP_V=-640` · `DIVE_SPEED=640`/`DIVE_MS=280`/`DIVE_COOLDOWN_MS=350` · `SMASH_RANGE=78`·`HIT_COOLDOWN_MS=140`·`SMASH_BUFFER_MS=100`·`NET_DEBOUNCE_MS=20`·`NET_STUCK_VX=90`/`NET_ESCAPE_VX=120` · `FIXED_STEP_SEC=1/120`·`SUBSTEPS=2` · `HITSTOP_MS=90`·`ZOOM_SCALE=1.15`·`SLOWMO_SCALE=0.45`/`600ms`/트리거 40px·1회 락 · `HOT_FROM_RALLY=5` · `START_DEBOUNCE_MS=300`·`DT_HARD_CLAMP_MS=50`
- **랠리 점진 가속(1P·2P 공통)**: `0~2 1.00× → 3~4 1.06× → 5~7 1.15× → 8~11 1.22× → 12+ 1.28× 상한` — 런타임 실측 `[[0,1.0,F],[2,1.0,F],[3,1.06,F],[4,1.06,F],[5,1.15,T],[7,1.15,T],[8,1.22,T],[11,1.22,T],[12,1.28,T],[20,1.28,T]]` · 5랠리 돌파 시 `뜨거운 군밤 공🔥`(불꽃 꼬리·HUD `🔥 군밤 공 1.15×`) 전환 실측, 핫 스매시 최고속 970.3px/s(≤1060), 일반 스매시 757.3px/s(≤920)
- **스매시 연출 3각도**(기본 드라이브 / 아래 홀드 스파이크 / 위(W) 홀드 로브) + 히트스톱 90ms(50ms 후 40ms→100ms 후 0 복귀) · 1.15× 줌 · 화이트 플래시 130ms · 쉐이크 170ms(`prefers-reduced-motion`에서 0, 파티클 8≤40)
- **매치포인트 슬로모션**: 매치포인트 상황에서 낙하 공이 바닥 40px 이내 → `0.45×` `600ms` · 포인트당 1회 락(슬로모션 중 바닥 40px 이내 공 재투입에도 `slowMoTriggers=1` 유지) · 다음 포인트에서 락 해제 · 비매치포인트 0:0에서는 미발동 · 0.6초 후 `timeScale 1` 복귀
- **결과·성장**: 결과 패널(승패 배지·NEW BEST·스코어·최다 랠리·스매시·연승·모드) · **1080×1350 결과 카드 PNG**(다운로드 실측 717,173B·1080×1350·파일명 `sweet-potato-volley-ai_easy-3to1.png`) · 공유 · 한 판 더 · **다음 단계 1탭 도전**(easy 승리 → `노릇(중급)` 시작 확인) · 승리 칭호 4종(🔥 불꽃 고구마 스매셔 / 🍠 노릇노릇 군고구마 / 🏐 랠리 장인 찐감자 / 🧈 무패 찐감자 수호자)
- **기록**: `pg_records_v1.games.sweet_potato_volley.{ai_easy,ai_mid,ai_hard}`(항목 `{score=winStreak, maxRally, smash, date}`, TOP5) + `games.sweet_potato_volley_stats`(난이도별 winStreak/bestStreak/maxRally/wins/matches/smash) — 로비 **내 최고기록** 보드 상시 표시(난이도별 최고 연승·최다 랠리·승수), `MY BEST` 칩, 기록 모달(내 기기/커뮤니티 TOP 10 탭), 초기화 2단계(다른 게임 기록 보존 실측)
- **GA4(`G-958D5B9T8Y`) 6종만**(실측 names 정확히 일치, `page_view` 제외): `module_enter`(module·source — 허브 경유 `pg_pending_module_enter` 소진) / `game_start`(mode `ai_easy`·target_score·ad_mode) / `game_finish`(mode·winner·p1_score·p2_score·max_rally·smash_count·duration_sec) / `volley_rematch`(mode) / `card_download`(game_key·mode·content) / `share`(content `result_card`) — 개인정보·닉네임 전송 0

## 3. 4대 판정 결함 게이트 — Playwright 실측 결과 (로컬·라이브 동일 PASS)

| 게이트 | 항목 | 실측 결과 |
|---|---|---|
| ① 네트/바닥 판정 경합 | 고정 타임스텝 1/120s·서브스텝 2회 | `FIXED_STEP_SEC=0.008333`·`SUBSTEPS=2` 확인 |
| | **바닥 착지 우선** | 바닥 1.5px 위 + 네트 몸통 동시 접촉(x=390, r=22 → 네트 rect 394~406 중첩)에서 `phase=point`·`p2 1점`·`netHitCount=0` — 바닥 판정이 먼저(네트 반사는 같은 위치 y=380 공에서 `netHitCount=1`, vx −532, 점수 0으로 별도 확인) |
| | **x===400 lastTouch 상대 득점** | x=400 낙하: lastTouchBy `p1` → `{p1:0,p2:1}` / `p2` → `{p1:1,p2:0}` |
| | **pointLocked 중복 차단** | 득점 직후 200ms 뒤에도 0:1 유지, 잠금 중 바닥 공 재투입에도 0:1 유지(`pointLocked=true`), pointTimer 후 다음 서브(`phase=serve`, `pointLocked=false`) |
| | **네트 상단 캡 탈출** | 상단 캡(400, 270.5) vx=10 → 즉시 `vx=+120`(강제 탈출), 300ms 뒤 x 437.6(네트 이탈) |
| | **네트 20ms 디바운스** | 캡 접촉 후 8ms 내 추가 접촉 `netHitCount` 1 유지(중복 반사 0) |
| ② 연타/중복 발화 | **히트 140ms 쿨다운·교대 랠리 카운트** | 첫 타격 `rally 1`·`cooldown 140`·vx +268.3 → 약 100ms 시점 재타격 차단(`cooldown 73.3`, vx −80 유지·rally 1) → 해제 후 타격은 다시 성공하지만 같은 캐릭터 재타격이라 `rally 1` 유지(lastTouchBy 교대 시만 +1) |
| | **스매시 입력 버퍼 100ms** | 공중 스매시 거리 72에서 즉시 타격(`smashCount 1`·`hitstopMs 90`) / 130ms 지연 도달 시 버퍼 0·`smashCount 0`·공 정지 |
| | **다이빙 0.28s + 쿨다운 0.35s** | 시작 `diveCooldown 350` → 270ms `diving=true` → 300ms `diving=false` · 이동 181.3px(640×0.28=179.2) · 270ms 시점 스매시(지면=다이빙 재시도) 거부(연장 없음) → 360ms 재다이빙 허용 |
| | **시작/재시작 300ms 디바운스·rAF cancel** | 더블클릭 1회 시작(`startsAccepted +1`, `gameStarts +1`), `loopStarts +1`·`loopCancels +1`·`loopToken` 교체(이전 rAF 취소) · 시작 60ms 내 재시도 `false`(디바운스 거부), 330ms 후 `true` 허용 |
| ③ visibilitychange·blur | **자동 일시정지·입력 초기화·뮤트** | hidden → `phase=paused`(prev `playing`), `keysDown=[]`(누르던 KeyD 해제), `audio.gain=0` · 정지 중 2초 `advance`에도 `matchElapsedMs 1200` 불변·공 좌표 불변 · visible → `playing` 복귀 |
| | **dt 클램프·정지시간 제외** | 한 프레임 5000ms → `lastClampMs 50`·경기시간 +50ms만 반영 · 경기시간 950 → 일시정지 3000ms → +100 = 1050ms → 득점·종료(+1100) 후 `duration_sec 2.2`(정지 3000ms 제외, 경기시간 2150ms 기준) · blur → `paused`(pauseReason `blur`) |
| ④ 2P 동시입력 | **키보드 맵 독립** | KeyA+ArrowRight 동시 → `keysDown ['KeyA','ArrowRight']`, p1 95·p2 705(각 420px/s) · KeyD → p1만(+84), ArrowLeft → p2만(−84) · KeyW+ArrowUp 동시 점프(둘 다 vy<−400) · Space → p1 다이빙만 / Enter → p2 다이빙만 · 게임 중 ArrowLeft `defaultPrevented=true` · 시작 클릭 후 `activeElement=BODY` |
| | **pointerId 독립(상하 분할)** | pointerdown id 101(P1 left)+id 202(P2 right) → `pointers` 2개·`heldP1.left`/`heldP2.right` true·둘 다 이동 · `pointercancel` id 101 → P1만 해제, P2 유지 · pointerup 202 → 전부 해제 · `.pad-btn` `touch-action:none`·64px(375 화면 62→64 수정) |
| AI 실측 | **반응 지연·오차** | 서브 후 첫 이동 **200ms**(`reactAt=serve+200`, 실측 `firstMoveAfterServeMs=200`) · 500ms 이동 142px(284px/s ≤ 328) · 오차 샘플 10회 모두 ±52 내, 값 분산(−51.5~47.3) |

## 4. 허브·리더보드·공통 체크리스트 (실측)

- 허브: `#homeSummary` "6개 카테고리 · LIVE 8 · 준비중 19" · 카드 27장 = LIVE 8 + 준비중 19 · `[data-card-id="sweetpotato-volley"]` `A`/`status=live`/`href=sweet-potato-volley.html`/배지 `LIVE`+`2인 대결 첫 LIVE`/CTA `지금 1:1 배구 시작 →`/썸네일 640×480 로드 · 히어로 `#hero-sweetpotato-volley` · 2인 대결 `LIVE 1 · 준비중 3` · 구 문구 `LIVE 7`·`LIVE 6` 없음 · 기존 LIVE 7장(brain-snap·neon-ladder·tail-snake·classic-snake·newyear-card·stopwatch-5s·bomb-timer) 유지 · 허브 카드 클릭 → 게임 이동 + `module_enter{module:'sweet_potato_volley', source:'hub'}` 1회
- 375 모바일 가로 스크롤 0(게임·허브) · 1280 데스크톱 가로 스크롤 0 · 페이지 에러 0 · 콘솔 에러 0 · 같은 출처 4xx 0 (로컬·라이브)
- `PlaygroundAuth`: `VERSION=1.1.0` · `BOARDS.sweet_potato_volley_ai_easy|ai_mid|ai_hard` `{game:'sweet_potato_volley', kind:'score', label:'… 포근(초급)/노릇(중급)/바삭(고급)'}` · `isBetter('score',3,1)=true`/`isBetter('score',1,3)=false`(Math.max 방향) · 내 기록 하이라이트 코드(`'나'` 배지·`.me` 클래스) 보존
- 기록 흐름 실측: easy 3:1 승 → `records.ai_easy=[{score:1,winStreak:1,maxRally:6}]`·stats wins 1·bestStreak 1 → 한 판 더 → 2:2 듀스 → 3:2 계속 → 4:2 승(`streak 2`·`newBest true`·records `[2,1]`) → 다음 단계 1탭 → `mid` 시작 → 0:3 패(`winStreak 0`·`bestStreak 0` 리셋·난이도 `mid` 유지·`winnerGA: ai`) · 5점 옵션: 4:4 → 5:4 계속 → 6:4 승
- 결과창 인증 슬롯(`[data-pg-auth-result]`) 1회 노출(Google 로그인 안내·닫기 가능), 방해 없음

## 5. 참고 스크린샷 (`screenshots/playground-sweet-potato-volley-local/`)

- `spv_lobby_375.png`·`spv_lobby_375_full.png` — 로비(기본 포근 선택·내 최고기록 보드·내 기록 버튼)
- `spv_lobby_2p_375.png` — 2P 상하 분할(상단 P2 180° 회전)·키보드 토글
- `spv_play_375.png` — 1P vs AI 진행(공중 스매시 안내·HUD)
- `spv_slowmo_375.png` — 매치포인트 + 뜨거운 군밤 공(1.15×) 장면
- `spv_result_375.png`·`spv_result_375_full.png` — 결과 패널 + 결과 카드
- `spv_result_card_1080x1350.png`·`spv_result_card_download.png` — 결과 카드(다운로드 파일)
- `hub_375.png`·`hub_375_full.png` — 허브 LIVE 8(카드·히어로 버튼)
- `spv_desktop_1280.png` — 데스크톱 로비
- `fb-rules-published.png` — Firebase 콘솔 규칙 게시 화면(history `오늘 • 5:24 오후`)
- `screenshots/playground-sweet-potato-volley-live/` — 라이브 실측 동일 세트
