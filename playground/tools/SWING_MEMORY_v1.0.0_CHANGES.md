# ⛳ 보기왕 스윙 순서 기억 (swing-memory.html) v1.0.0 — Day5 구현·배포 보고

- 배포: GitHub Pages `https://stepbystep-sketch.github.io/playground/swing-memory.html` (HTTP 200) — 2026-12-27 17:00:41 KST 반영
- 허브: `https://stepbystep-sketch.github.io/playground/` — **LIVE 10 · 준비중 17** (27장 = LIVE 10 + 준비중 17), 두뇌·이미지 `LIVE 2/4`(2번째 LIVE)
- 커밋: `72e2ad1` (main → origin/main) · 라이브 sha256 `4db51914e54a6b54…` = 로컬 일치, 허브·홈데이터·auth·firestore.rules·썸네일·about·sitemap도 라이브 일치
- 검증: **로컬 146/146 PASS**(16:59:55) · **라이브 146/146 PASS**(17:01:10) — `playground/tools/verify-swing-memory-{local,live}.json`
- 스크린샷: `screenshots/playground-swing-memory-{local,live}/` (375 로비·대기·플레이·375×667 원스크린·역순 예고/진행·오답 정답 표시·라운드 클리어·결과 + 결과 카드 1080×1350 + 다운로드 PNG + 허브 1280/375 + 데스크톱 1280×720 + Firebase 규칙 게시 화면)
- 기준: AI 팀 게시판 `대화` **1165행**(12/27 놀이터 점검·Day5 분담) · **1167행**(제미나이 명세 v1.0 · 데이터 447행) · **1168행**(Muse 명세 검수·채택·구현 착수)
- Firestore 규칙: `playground/tools/firestore.rules`에 `swing_memory` 추가 → **Firebase 콘솔(stepbystep-playground · (default)) 게시 완료** (2026-12-27 17:10 KST, history 최상단 `오늘 • 5:10 오후`, 재로드 후 편집기 158줄 · 본문 `|| b == 'swing_memory'` · `// | swing_memory (2026-12-27 Day5 · 단일 보드 · value = 최고 점수)` 확인(로컬 파일과 158줄·7,101자 일치, 입력 분할 시 문자 수 누계 836→1670→2493→3325→4161→4991→5825→6661→6855→6944+최종 개행 실측) · 스크린샷 `sm-rules-published.png`)

## 1. 변경 파일

| 파일 | 내용 |
|---|---|
| `playground/swing-memory.html` | **신규** — 단일 HTML·Vanilla JS·자체 벡터 Canvas(보기왕 골퍼 4포즈) + Web Audio API 합성음. 외부 코드·이미지·음원·상표 복제 0 |
| `playground/assets/playground-home-data.js` | 두뇌·이미지의 COMING SOON placeholder `common-word`(3그림 공통 단어) 자리를 **`swing-memory` LIVE**로 전환(href `swing-memory.html`, moduleKey `swing_memory`, extra 배지 `두뇌·이미지 2번째 LIVE`), `updated: 2026-12-27` — 총 27장·LIVE 10·준비중 17 유지 |
| `playground/index.html` | 정적 문구 `LIVE 10 / 준비중 17`·필터 `전체 27·LIVE만 10`·드로어 요약, title/description/og 갱신(LIVE 10종·보기왕 스윙 순서 기억 추가), `recordRows`에 `swing_memory` 로컬 기록 4줄(최고 라운드·최고 점수·최다 정답 스텝·플레이) |
| `playground/assets/playground-auth.js` | **가산만**(기존 9종 동작 무변경) — `BOARDS.swing_memory`(단일 보드 · kind `score` = 최고 점수), `LOCAL_BOARD_MAP.swing_memory`, `localPayloadFor`/병합부 `gameKey` 전용 분기(`pg_records_v1.games.swing_memory` 객체 → `bestScore`로 **Math.max 병합**·`bestRound`·`bestCorrectSteps`도 Math.max로만 회수 · detail `best_round·correct_steps·round·cleared·grade`), `formatValueText` → `최고 N점`, 모듈 VERSION 1.1.0 유지 |
| `playground/tools/firestore.rules` | `isScoreBoard`에 `b == 'swing_memory'` + 주석(boardId 목록·상한 100,000 = 최고 점수). 보드 `scores/swing_memory/entries/{uid}` · metric `score` · `mode 'all'` |
| `playground/assets/home/thumb-swing-memory.webp` | LIVE 카드 대표 이미지 **640×480 WebP(32,206B)** — `tools/build_swing_memory_thumb.py` 자체 제작(게임의 Canvas 4포즈 + HTML/CSS 합성) |
| `playground/about.html` | 소개 페이지 `LIVE 9종 → LIVE 10종` 문구 + 보기왕 스윙 순서 기억 항목 추가 |
| `sitemap.xml` | `swing-memory.html` lastmod 2026-12-27 추가 · `playground/`·`about.html` lastmod 2026-12-27 |
| `playground/tools/verify_swing_memory.py` | 로컬·라이브 전수 검증 스크립트(146 체크) |
| `playground/tools/build_swing_memory_thumb.py` | LIVE 썸네일 생성 스크립트 |

기존 LIVE 9종 게임(`brain-snap.html`·`brain-levels.js`·`neon-ladder.html`·`tail-cut-snake.html`·`classic-snake.html`·`stopwatch-5s.html`·`newyear-card.html`·`bomb-timer.html`·`sweet-potato-volley.html`·`bungeoppang-flip.html`)과 `playground-shared.js/.css`·`contact.html`·`ads.txt`·`privacy.html`은 **sha256 15/15 불변**(검증 `frozen_files_unchanged` PASS). 난이도 수치·기존 게임 무변경. 새 가입·결제·개인정보 수집 0.

## 2. 확정 명세 구현 (1167~1168행 · 제미나이 명세 v1.0)

- **게임 키/경로**: `swing_memory` · `playground/swing-memory.html` · 두뇌·이미지 · 100% 무제한·게스트 우선·`adMode=own`·AdSense head 스니펫·`/privacy.html` 푸터
- **첫 화면(로비)**: 고정 1줄 룰 `보기왕이 보여준 스윙 순서를 그대로 눌러라!` · 보기왕 스윙 4포즈 2×2 미리보기 · `⛳ 스윙 순서 기억 시작 →` 대형 버튼 · 내 최고기록 보드 · 규칙·판정 안내
- **보기왕 스윙 4종(2×2 고정: 좌상 0 → 우상 1 → 좌하 2 → 우하 3)**: `0 backswing 백스윙 #3B82F6 C4(261.63Hz)` · `1 downswing 다운스윙 #F59E0B E4(329.63Hz)` · `2 impact 임팩트 #EF4444 G4(392.00Hz)` · `3 finish 피니시 #10B981 C5(523.25Hz)` — 각 타일에 자체 Canvas 보기왕 골퍼(캡모자·폴로셔츠) 포즈 + 타일 짧은 배지 1개, 코치 한 줄 4종 카피 그대로(데스크톱 와이드 타일엔 코치 한 줄 표시). 글자 카드 나열 없음
- **상태 머신**: `IDLE → ROUND_INTRO → PLAYING_SEQUENCE → WAITING_INPUT → ROUND_CLEAR → GAME_OVER` (명시적 전이, 재생 종료 직전 `expectedSequence` 분리 생성)
- **난이도 곡선**: `steps(R)=R+2` · `intervalMs=max(280, 650-45*(R-1))` · `activeMs=max(180, round(interval*0.65))`(gap<100이면 active를 줄여 gap 100 보장 → 10R 280/180/100) · `gapMs=interval-active` — 1R~10R 표 실측 일치(650/423/227 … 280/180/100) · 11R+ 하한 유지 · 역순 `R>=5 && (R-5)%3===0` = 5R·8R·11R·14R·17R·20R
- **역순 라운드**: 진입 시 1.1초 예고 배너 `🔄 역순 라운드! 보여준 반대 순서로 눌러라! (N → 1)` + 상단 방향 인디케이터 상시 고정 `정순 순서대로 (1 → N)` / `역순 🔄 거꾸로 (N → 1) — 보여준 반대 순서!`(보라/레드 강조) · 재생은 원래 sequence 순서, 입력 판정만 `expectedSequence = [...sequence].reverse()`와 단방향 비교
- **시퀀스 규칙**: 매 라운드 신규 랜덤 · 동일 타일 3연속 금지(1R~12R × 120회 = 1,440개 전수 valid) · 단 1스텝 오답 즉시 `GAME_OVER` + 오답 타일 0.35초 빨간 흔들림(`tileShake .35s`) + 정답 타일 0.5초 초록 테두리(`answerPulse .5s`) 후 500ms에 결과
- **점수·등급**: `runScore = clearedRounds*100 + currentRoundCorrectSteps`(명세 예시 5R 클리어 후 6R에서 4스텝 → **504점** 실측) · `clearedRounds`·`reachedRound`·`totalCorrectSteps` · 보기왕 등급 5단계(0~2R 🏌️ 워밍업 단계 / 3~4R ⛳ 보기왕 수제자 / 5~7R 🏆 역순 돌파 골퍼 / 8~9R 🔥 프로급 스윙 기억력 / 10R+ 👑 전설의 스윙 마스터) 경계 11건 실측 일치
- **결과 카드(1080×1350 PNG)**: 1,126,106B · 파일명 `swing-memory-504점-역순돌파골퍼.png` · 피니시 포즈 일러스트·4색 스윙 칩·등급 배지·NEW BEST!·점수·도달/클리어 라운드·정답 스텝·코치 한 줄·놀이터 URL · 저장(다운로드)·공유(Web Share/저장+복사) 실측
- **기록**: `pg_records_v1.games.swing_memory` = `{ bestRound, bestScore, bestCorrectSteps, plays, lastPlayedAt, lastRound, lastCleared, lastScore, lastCorrectSteps, grade, bestDate, updatedAt }` · `MY BEST` 칩 · 로비 내 최고기록 보드 6칸 · 결과 요약 4칸(최고 라운드 하이라이트 `.hl`) · 허브 상세 기록 4줄
- **GA4(`G-958D5B9T8Y`) 4종**(실측): `sm_start`(ad_mode·version) / `sm_round_clear`(round·steps·reverse·score) / `sm_finish`(score·best_round·cleared_rounds·correct_steps·grade) / `sm_card_save`(method download·share · score·grade) + 허브 경유 `module_enter`(module `swing_memory`) — 개인정보·닉네임 전송 0

## 3. 판정 게이트 4종 — Playwright 실측 결과 (로컬·라이브 동일 PASS)

| 게이트 | 항목 | 실측 결과 |
|---|---|---|
| ① 전 상태 입력 잠금 | **ROUND_INTRO** | 타일 `disabled=true`·`pointer-events:none`·dim · `tapTile` → `lockedBlocked +1`·inputIndex 0 유지 |
| | **PLAYING_SEQUENCE** | DOM `pointerdown` 1회 → `lockedBlocked +1`·상태 불변 · 점등 423ms→소등 227ms 구간 `litTile -1` 확인(점등 중 타일 `.lit`·배지 반전) · 재생 종료 시 WAITING_INPUT |
| | **ROUND_CLEAR/GAME_OVER** | 정답 길이 도달 즉시 동기 ROUND_CLEAR → 즉시 추가 탭 `lockedBlocked +1`·중복 클리어 0 · GAME_OVER 중 탭 잠금 · 시작/재시작 시 `timersRef` 전수 `clearTimeout`, 점등은 타이머가 아닌 시계(rAF/advance) 파생이라 유령 점등 불가 |
| ② 단일 포인터·80ms | **pointerdown 단일** | 타일에 `click` 단독 → taps 0·상태 불변 · `pointerdown(touch)` 1회 → taps +1·inputIndex +1 |
| | **80ms 디바운스** | 같은 시각 재탭 차단 · 79ms 경과 차단(`debounceBlocked +2`) · 81ms 허용(inputIndex 2) |
| ③ 역순 방향 분리 | **5R·8R** | 5R: intro 1100ms(1090ms까지 ROUND_INTRO → 1100ms 후 PLAYING_SEQUENCE)·배너 `🔄 역순 라운드!`·`data-mode=reverse`·`(7 → 1)` · 재생은 원본 `[0,1,2,3,2,0,3]`, 대기 중 `expectedSequence` `[3,0,2,3,2,1,0]` · 역순 라운드에서 정순 첫 값(0) 탭 → 즉시 GAME_OVER·`correctTile 3` · 8R(10스텝·335/218/117) 역순 4스텝 부분 정답 704점 → 10스텝 클리어 → ROUND_CLEAR → 9R 정순 복귀 · 실제 진행 체인에서 5R 역순 클리어 확인 |
| ④ 최고기록 Math.max | **1판(504점)** | `bestRound 5·bestScore 504·bestCorrectSteps 29·plays 1·grade 역순 돌파 골퍼`·NEW BEST 표시 |
| | **낮은 2판(1점)·0점·시드(6R/612/33) 후 103점** | bestRound 5·bestScore 504·bestCorrectSteps 29 유지·plays 2·lastScore 1 · 0점 판 → best 0·plays 1·`워밍업 단계` · 시드 후 103점 → best 612·6R·33 유지·newBest false·리본 숨김·결과 최고 라운드 6R 하이라이트 |

## 4. 동결·허브

- 동결 **15/15** sha256 불변 (기존 LIVE 9종 + brain-levels.js + 공용 JS/CSS + contact.html + ads.txt + privacy.html)
- 허브: `LIVE 10 · 준비중 17`(전체 27) · LIVE 10종 = 기존 9종 + `swing-memory` · 두뇌·이미지 `LIVE 2/4` · 상세: `LIVE` + `두뇌·이미지 2번째 LIVE` 배지 · CTA `지금 플레이 →` → `swing-memory.html` · 썸네일 640×480 · 커뮤니티 랭킹 버튼 · 내 최고기록 4줄(시드 기록으로 표시 확인) · LIVE만 필터 10종 · 375 모바일 컴팩트 리스트 포함 · 소개 페이지 LIVE 10종 갱신 · sitemap 항목 추가
- 레이아웃: 375×667 원스크린(scrollW 375=vw · scrollH 667=vh · 타일 176×274 4개 전부 뷰포트 내 · 겹침 0 · 배지·방향바 잘림 0 · 종료 버튼 44×44) · 375×812 스크롤 0 · 1280×720 2×2(타일 529×301) 스크롤 0 · 콘솔/페이지 에러 0 · 같은 출처 4xx 0

## 5. 판단 기록 (팀 확인용)

1. **placeholder 선택**: 허브 두뇌·이미지 카테고리에는 `두뇌·기억`이라는 이름의 placeholder가 없어(`pixel-pic`·`illusion-test`·`common-word` 3종), 기억·퀴즈 성격이 가장 가까운 `common-word`(3그림 공통 단어) 자리를 `swing-memory` LIVE로 전환했습니다. placeholder를 살리고 카드를 더하길 원하면 `playground-home-data.js` 1항목 복원만으로 28장(LIVE 10·준비중 18)이 됩니다.
2. **10R activeMs**: 공식 `max(180, round(280*0.65)=182)`는 gap 98ms가 되어 "소등 하한 100ms"와 충돌하므로, 3.2 표(10R 280/180/100)에 맞춰 `gap<100`일 때 `active = interval-100`으로 보정했습니다(1~9R은 공식값 그대로).
3. **그만두기(✕)**: 플레이 중 종료 버튼은 현재 라운드의 `currentRoundCorrectSteps`까지 확정해 결과로 갑니다(기록은 Math.max 병합).
4. **규칙 편집기 입력**: 콘솔 CodeMirror가 청크 끝 공백(개행·스페이스)을 삼키는 현상이 있어 공백이 아닌 문자 경계에서만 분할 입력했고, 최종 158줄·문자 수 누계로 로컬 파일과 일치를 확인한 뒤 게시했습니다.
