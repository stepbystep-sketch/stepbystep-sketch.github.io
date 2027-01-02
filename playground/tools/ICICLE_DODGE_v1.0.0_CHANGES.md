# 보기왕 고드름 피하기 v1.0.0 — Day11 (2027-01-02)

> AI 팀 게시판 2027-01 `대화` 156~158행(업무125) · 제작본(Drive `icicle-dodge.html` 9,977B · `1ph6SMYA-JFDM2mmKiLL8gVZuGLbA6U-u`) + 교차검토 조건부 PASS 필수 수정 2건·등급선 안A·경미 2건 반영본 기준

## 배포
- 파일: `playground/icicle-dodge.html` (단일 HTML · Vanilla JS · 외부 자산 0 · 70,361B · sha256 `e7407055…`)
- URL: https://stepbystep-sketch.github.io/playground/icicle-dodge.html — HTTP 200 · 라이브 sha256 = 로컬 일치
- 허브: **LIVE 16 · 준비중 13 (총 29)** — 아케이드 5번째 LIVE(아케이드 LIVE 5/6) · 카드 `icicle-dodge` · 썸네일 `assets/home/thumb-icicle-dodge.webp` (640×480 WebP · 19,258B)
  - 아케이드 준비중 placeholder 「원탭 중력 반전 러너」(`gravity-runner`, 약 15초·1인 아케이드) 자리를 LIVE로 전환 — 총 29장 유지(LIVE 15→16 · 준비중 14→13). 아케이드 마지막 남은 준비중은 「네온 벽돌 콤보 브레이커」 1종(아케이드 LIVE 5/6)
- 허브 카드 hook 첫 문장: `겨울 처마 고드름을 피하며 30초를 버텨라!`
- 커밋: `60b595e` (기능) + 이 문서 커밋 · Pages `pages build and deployment` `#53267355349` **success** (2027-01-02 16:39:44 KST)
- 소개(LIVE 16종)·sitemap(2027-01-02) 갱신 · `firestore.rules`에 `icicle_dodge` 보드 추가(단일 보드 · metric score · value = 최고 점수 · cap 100,000) → **Firebase 콘솔 게시 완료(16:44 KST)**
- 공통 `PlaygroundAuth` 보드 `icicle_dodge` 등록 (`value = 최고 점수` · detail `nears·flakes·golds·grade` · 게스트→로그인 Math.max 병합 · 랭킹 표기 `최고 N점`)
- 기존 LIVE 15종 HTML·`guide-*.html` 4종·`<section class="guide">` 블록·공용 JS/CSS·privacy·ads.txt·루트 index는 무변경(동결 29파일 sha256 불변). 새 페이지에는 같은 형식의 `<section class="guide">` 소개·플레이 방법·공략 1블록 추가(플레이 중에는 숨김)

## 게임 규칙 (제작본 수치 그대로 + 교차검토 반영)
- **30초 한 판 드래그 피하기**: 게임 화면을 드래그(또는 ←→ 키, 420px/s)해 보기왕(⛄)을 좌우로 이동. 좌우 한계는 무대 폭 ±34px.
- **고드름(🧊)**: 하늘 위(y=30)에서 낙하, 속도 = 단계 속도 × (0.9~1.15) 랜덤. 바닥까지 지나가면 **+15점**, 바로 옆 **아슬아슬(34 ≤ |x-px| < 72)** 하게 피하면 **+25점**(+10 보너스).
- **눈송이**: 2.2초마다 낙하(속도 = 고드름 속도 × 0.62) · ❄️ 눈송이 **+20점**, ✨ **황금 눈송이 +40점(15%)** · 획득 폭 |x-px| < 46.
- **하트 3개·1초 무적**: 고드름에 맞으면 하트 −1 · **1초 무적**(무적 중 정면 피격은 `o.hit=true`로 +15점 차단) · 하트 0이면 종료.
- **생존 점수**: 1초마다 **+5점**(30초 완주 시 30틱 = 150점).
- **난이도 3단계**: 0~10초 스폰 900ms·속도 260 → 10~20초 700ms·365 → 20~30초 520ms·485 · 시작 직후 첫 고드름 250ms(누적 650ms), 첫 눈송이 1000ms(누적 1200ms).
- **보기왕 등급 4단계(안A)**: 0~549 ⛄ 눈사람 수습생 / 550~899 🥉 브론즈 보기왕 / 900~1149 🥈 실버 보기왕 / 1150+ 🥇 골드 보기왕.
- **교차검토 수정 반영(4건)**:
  1. **모바일 터치 순간이동** — `#player`·`.ground`·`.obj`에 `pointer-events:none` + `e.clientX - stage.getBoundingClientRect().left` 좌표 + `dragging` 플래그·`stage.setPointerCapture(e.pointerId)` · pointerup/pointercancel/blur 해제.
  2. **몸통 구간 상시 충돌** — `tipY >= playerTop+14 && o.y <= playerTop+54 && |o.x-px| < 34`에서 `!o.hit`일 때 상시 판정, 무적 중에도 `o.hit=true` 처리해 정면 피격 +15점 차단, 통과·아슬 점수는 `!o.passed && !o.hit && o.y > playerTop+58`일 때만 지급.
  3. **등급선 안A** — 550/900/1150을 화면 문구(`rule-one`·규칙·guide)·`GRADES` 판정에 동시 반영. (제작본 부제의 `아슬아슬 피하면 +10 보너스!` 표현은 실제 +25점 지급과 어긋나 `아슬아슬 +25점(+10 보너스)`로 정리)
  4. **경미** — `prevBest` 선조회 후 `score > prevBest`일 때만 신기록(동점은 신기록 아님) · 화살표 키는 플레이 중에만 `preventDefault`.
- **안전**: `localStorage` 모든 읽기/쓰기 try/catch(저장 예외에도 무장애) · 시작·다시 도전 버튼 300ms 디바운스 · 그만두기(✕)는 중도 종료 결과 표시(점수 기록에 저장, `aborted` 표시) · 결과 후 중복 시작 방지.
- **기록**: `pg_records_v1.games.icicle_dodge`(허브 공통 스키마 — `best·bestScore·last·lastScore·plays·bestNears·bestFlakes·bestGolds·grade·bestDate·history[10]`) 최고 점수 `Math.max` · 기존 단독 저장 위치(`pg_records_v1.icicle_dodge = {best,games,last,updatedAt}`) 호환 읽기 · 새로고침 유지 · 허브 내 최고기록 행(최고 점수·아슬아슬·플레이). 기기 리더보드 `pg_board_icicle_dodge` TOP 5(최고 점수 내림차순 · KST 날짜 +9h).
- **커뮤니티 랭킹**: `PlaygroundAuth.reportResult({boardId:'icicle_dodge', score: 최고 점수})` · 랭킹 모달 `renderLeaderboard` · 게스트 로컬 폴백 · 결과창 로그인 배너 슬롯.
- **결과 화면·카드**: 등급 배지(중도 종료는 🚪 중도 종료) · NEW BEST 리본 · 요약 4칸(아슬아슬·눈송이·황금·최고 점수) · 1080×1350 PNG 결과 카드(고드름·눈송이·⛄ 일러스트) · 다시 도전·랭킹·홈.
- **GA4**: `id_start · id_finish · id_card_save` (+ `module_enter` module=`icicle_dodge`).
- **자체 그래픽·사운드**: CSS 겨울 하늘 무대·처마 고드름 삼각형·눈송이·황금 눈송이·무적 깜빡임·점수 팝업·Web Audio 합성음(시작·통과·아슬·눈송이·황금·피격·완주·종료) · 음소거 토글.
- 100% 무제한 플레이 · 유료 결제 없음 · 현금/상품/경품 없음 · 개인정보 직접 수집 없음 · AdSense head 스니펫·privacy 푸터.

## Firestore 보드·규칙
- `playground-auth.js`: `BOARDS.icicle_dodge`(`game: icicle_dodge · mode all · kind score · label '보기왕 고드름 피하기 · 최고 점수'`) · `LOCAL_BOARD_MAP` · `localPayloadFor`(detail nears·flakes·golds·grade) · 게스트→로그인 Math.max 병합 분기 · `formatValueText`('최고 N점') · `detectGame` 폴백.
- `firestore.rules`: `isScoreBoard`에 `|| b == 'icicle_dodge'` + 주석 3곳(로컬 파일 8,210자 · 176줄 · sha256 `8761e055…`).
- **Firebase 콘솔 게시 16:44 KST** — history 최상단 `오늘 • 4:44 오후` · 게시 후 편집기 내용 = 로컬 파일과 완전 일치(길이 8,210자 · djb2 `4049323190` 동일 · 26줄 `icicle_dodge (2027-01-02 Day11 · 단일 보드 · value = 최고 점수)`). 증거 `browser/day11-icicle-dodge-rules-published-2027-01-02-164425.png`.
- Firestore REST 공개 읽기 `GET scores/icicle_dodge/entries` → **HTTP 200** (`{}` · 현재 0건) · 라이브 랭킹 모달 실측 로드 정상.

## 검증 (`verify_icicle_dodge.py` · Playwright)
- 로컬 **192/192 PASS** — `playground/tools/verify-icicle-dodge-local.json`
- 라이브 `PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live` **184/184 PASS** — `playground/tools/verify-icicle-dodge-live.json`
- 항목: 콘솔·페이지 에러 0 · 375×667 원스크린(scrollH 667) · 375×812/1280×800 가로 스크롤 0 · 1280 플레이 · 난이도 미리보기 3칸 · 상수(30초·하트 3·무적 1000ms·PHASES 900/260→700/365→520/485·눈송이 2.2초·×0.62·황금 15%·점수 15/25/20/40/5·판정 폭 34/72/46·키 0.42px/ms·등급 0/550/900/1150) · `phaseFor`·`gradeFor` 경계(549/550·899/900·1149/1150) · **교차검토 수정 정적 확인 10건** · 화살표 키 이동(200ms=84px)·플레이 중 preventDefault·로비 미차단 · px 클램프 34~W-34 · **통과 +15** · **아슬 +25(경계 dist 34 → +25, 72 → +15)** · **몸통 구간 충돌·1초 무적·무적 중 `o.hit=true`로 +15 차단·재피격** · 하트 0 → hit 종료·결과 화면·등급·NEW BEST 리본·결과 카드 1080×1350 PNG(1,013,607B) · 생존 +5/초(990ms 0 → 1000ms +5) · **30초 완주 150점**·`⏱ 0.0초` · **동점은 신기록 아님** · 눈송이 +20·황금 +40·범위 밖 미획득 · 아슬 포함 165점 → 중도 종료(NEW BEST 165) · 기록(bestScore·plays·bestNears·history·Math.max) · `pg_board_icicle_dodge` 내림차순·KST 날짜 · 로비 최고기록 3칸·기기 리더보드 4줄 · 스폰 커브(300ms 첫 고드름 vy 234~299 · 1200ms까지 고드름 2·눈송이 1) · 실제 클릭 시작·**플레이어 위에서 드래그 시작해도 순간이동 없음(px 80·280 일치)**·pointerup 후 정지·실제 ←→ 입력·실제 타이머 감소·음소거·그만두기·다시 도전·로비 · 새로고침 유지·기존 단독 저장 위치 호환 · **localStorage.setItem 예외 무장애** · 랭킹 모달·`reportResult` guest · 허브 LIVE 16·준비중 13·전체 29·아케이드 5/6·`gravity-runner` 제거·카드·배지·썸네일 640×480·hook·‘내 최고기록’ 행(930점·12번·4판)·딥링크 `#game-icicle-dodge`·CTA 이동·`module_enter` 소비 · about LIVE 16종·sitemap(2027-01-02) · 16개 LIVE 페이지 HTTP 200 · guide 4종 HTTP 200·sha256 불변 · `firestore.rules` 보드 포함 · **동결 29파일 sha256 불변**(기존 LIVE 15종 + guide 4종 + 공용 JS/CSS + contact·ads·privacy·루트 index + Day8~10 썸네일).
- 라이브 실플레이(브라우저 도구): 라이브 페이지 → `🧊 고드름 피하기 시작 (30초)` → 화면 클릭 이동으로 실제 플레이 → **470점 · ⛄ 눈사람 수습생 · 아슬아슬 2번 · 눈송이 2개(황금 0개) · 남은 하트 0/3 · 🏆 NEW BEST! 최고 470점** 결과 화면·결과 카드 확인 → 허브 `#game-icicle-dodge` 카드(LIVE 16·준비중 13·아케이드 5번째 LIVE·내 최고기록 470점·2번·1판). 스크린샷 `browser/day11-icicle-dodge-live-play-2027-01-02-164553.png`, `day11-icicle-dodge-live-result-2027-01-02-164624.png`, `day11-icicle-dodge-live-hub-2027-01-02-164632.png`.

## 남은 확인
- Google 로그인 상태에서 새 보드 `icicle_dodge`로의 **실제 Firestore 쓰기 E2E**는 하지 않음(게스트 경로·랭킹 읽기·reportResult guest 응답·규칙 게시 성공까지 확인). 규칙 게시본에 `icicle_dodge`가 포함돼 있어 실기기 로그인 플레이 1판으로 확인되면 됨.
- 제작본(Muse) 라이브 실플레이 교차검수(터치 드래그·충돌·등급선)·Chae 링크 공유는 게시판 완료 보고 행에 요청.
