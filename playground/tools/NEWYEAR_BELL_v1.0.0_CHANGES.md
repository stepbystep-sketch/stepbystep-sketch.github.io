# 보기왕 새해 종 치기 v1.0.0 — Day9 (2026-12-31)

> AI 팀 게시판 `대화` 1492~1494행(업무121) · Muse 제작본(Drive `newyear-bell.html` 6,600B · `1zZ2hjmS_TCZ03iW8RY8IAz_7rL7Ad2X0`) + 제미나이 교차검토 보완 4건(필수 2·선택 2) 반영본 기준

## 배포
- 파일: `playground/newyear-bell.html` (단일 HTML · Vanilla JS · 외부 자산 0 · 63,898B · sha256 `3e84a6f6…`)
- URL: https://stepbystep-sketch.github.io/playground/newyear-bell.html — HTTP 200 · 라이브 sha256 = 로컬 일치
- 허브: **LIVE 14 · 준비중 15 (총 29)** — 박자·반응 4번째 LIVE(박자·반응 LIVE 4/6) · 카드 `newyear-bell` · 썸네일 `assets/home/thumb-newyear-bell.webp` (640×480 WebP · 25,228B)
  - 쇼케이스 준비중 placeholder 「눈감고 10.00초 멈추기」(`ten-seconds`, 약 10초·1인 박자·반응) 자리를 LIVE로 전환 — 총 29장 유지(LIVE 13→14 · 준비중 16→15). 같은 박자·반응의 「5.00초 블라인드 스톱워치」와 성격이 겹치는 placeholder였고, 황금 구간 타이밍 게임(붕어빵 뒤집기·퍼팅 거리감과 같은 박자·반응 계열)인 Day9의 자리로 가장 맞음
- 허브 카드 hook 첫 문장: `빨간 바늘이 황금 구간에 들어왔을 때 종을 쳐라!`
- 커밋: `ee4f801` (기능) + 이 문서 커밋 · Pages `pages-build-deployment` `#52926705387` **success** (2026-12-31 16:53:06 KST)
- 소개(LIVE 14종)·sitemap(2026-12-31) 갱신 · `firestore.rules`에 `newyear_bell` 보드 추가(단일 보드 · score · cap 100,000) → **Firebase 콘솔 게시 완료(16:57 KST)**
- 공통 `PlaygroundAuth` 보드 `newyear_bell` 등록 (`value = 최고 점수` · detail `max_combo·perfects·hits·grade` · 게스트→로그인 Math.max 병합)
- 2026-12-31 `업무115`(커밋 `db42e97`)의 `guide-*.html` 4종·`<section class="guide">` 블록·기존 LIVE 13종 HTML은 무변경(24파일 sha256 불변). 새 페이지에는 같은 형식의 `<section class="guide">` 소개·플레이 방법·공략 1블록 추가(플레이 중에는 숨김)

## 게임 규칙 (Muse 제작본 수치 그대로 + 제미나이 교차검토 보완 4건)
- **30초 한 판 · 타이밍 바**: 왔다 갔다 하는 빨간 바늘이 황금 구간에 들어왔을 때 트랙·종·버튼 아무 곳이나 탭(키보드 스페이스/Enter도 가능)해서 종을 칩니다. 바늘 위상은 누적(`phaseAcc`)돼 단계 전환 때 위치가 튀지 않음.
- **점수**: 한가운데 **퍼펙트 구간(w/6 이내) +30점** · **황금 구간(w/2 이내) +15점** · 벗어나면 빗나감(점수 없음 · **콤보 초기화**). 황금 구간은 칠 때마다 새 위치(가운데 25~75%)로 이동.
- **콤보 배율**: 연속 성공 5연속부터 ×2 · 10연속부터 ×3(배율은 그 탭의 콤보 수 기준). **연타 방지 450ms 잠금**.
- **난이도 3단계**(경계 10·20초 실측): 0~10초 속도 0.55·폭 22% → 10~20초 0.80·16% → 20~30초 1.05·12%.
- **등급 4단계**(Muse 명칭 그대로): 0~349 🏌️ 워밍업 단계 / 350~649 ⛳ 보기왕 수제자 / 650~999 🔔 타이밍 고수 / 1000~ 👑 제야의 종 장인.
- **제미나이 보완 4건**:
  1. **zoneW 상태 변수** — `newZone(t)` 시점의 화면 폭을 `zoneW`에 저장하고 `tap()`은 `zoneW`로 판정. 10초 경계(화면 폭 22%·단계 폭 16%)에서 오차 10% 탭이 22% 기준 성공(+15) → 탭 후 새 폭 16%로 전환 → 다음 오차 10% 탭은 빗나감, 20초 경계(화면 16%·단계 12%)에서 오차 7% 탭이 16% 기준 성공 → 탭 후 12% 전환 → 다음 빗나감으로 실측.
  2. **finish() endedAt + 700ms 재시작 쿨다운** — 종료 직후 `startGame()`/`retry()` 모두 차단(mode `over` 유지), 760ms 후 `startGame()` 정상 시작.
  3. **localStorage.setItem try/catch** — `Storage.prototype.setItem`이 예외를 던지도록 한 브라우저에서 30초 완주·결과 화면·기록 0건 저장 모두 콘솔/페이지 에러 0.
  4. **#bell 터치→tap()** — 실제 터치스크린 탭(`touchscreen.tap`)으로 종(#bell) 중심 탭 → taps +1 · 종 `ring` 클래스 확인.
- **기록**: `pg_records_v1.games.newyear_bell`(허브 공통 스키마 — `best·bestScore·last·lastScore·plays·bestCombo·bestPerfects·bestHits·grade·bestDate·history[10]`) — **Math.max 병합**(낮은 판이 최고 기록 덮어쓰기 금지) · 새로고침 유지 · 허브 내 최고기록 행. Muse 내장 기기 리더보드 `pg_board_newyear_bell` TOP 5(👑 1위 · `나` 배지 · KST 날짜 +9h) 유지. 구 단독 저장 위치(`pg_records_v1.newyear_bell`) 호환 읽기 포함.
- **커뮤니티 랭킹**: `PlaygroundAuth.reportResult({boardId:'newyear_bell'})` · 랭킹 모달 `renderLeaderboard` · 게스트 로컬 폴백 · 결과창 로그인 배너 슬롯.
- **결과 화면·카드**: 등급 배지 · NEW BEST 리본 · 요약 4칸(퍼펙트/성공/최고 콤보/최고 점수) · 1080×1350 PNG 결과 카드(저장·공유) · 다시 도전 리셋 · 중도 종료(✕).
- **GA4**: `nb_start · nb_finish · nb_card_save` (+ `module_enter` module=`newyear_bell`).
- **자체 그래픽·사운드**: CSS 밤하늘·황금 구간·퍼펙트 구간·빨간 바늘·🔔·Web Audio 합성음(종 댕~·딩·빗나감·피니시) · 음소거 토글.
- 100% 무제한 플레이 · 유료 결제 없음 · 현금/상품/경품 없음 · 개인정보 직접 수집 없음 · AdSense head 스니펫·privacy 푸터.

## Firestore 보드·규칙
- `playground-auth.js`: `BOARDS.newyear_bell`(`game: newyear_bell · mode all · kind score · label '보기왕 새해 종 치기 · 최고 점수'`) · `LOCAL_BOARD_MAP` · `localPayloadFor` · 게스트→로그인 Math.max 병합 분기 · `formatValueText`('최고 N점') · `detectGame` 폴백.
- `firestore.rules`: `isScoreBoard`에 `|| b == 'newyear_bell'` + 주석(로컬 파일 7,852자(뒤 개행 제외) sha256 `2172cb32…`).
- **Firebase 콘솔 게시 16:57 KST** — history 최상단 `오늘 • 4:57 오후`, 게시 후 편집기 169줄 · 1줄 `rules_version = '2';` ~ 169줄 `}` · 24줄 `newyear_bell (2026-12-31 Day9 …)`. 증거 `browser/day9-newyear-bell-rules-published-2026-12-31-2026-12-31-165756.png`.
- Firestore REST 공개 읽기 `GET scores/newyear_bell/entries` → HTTP 200(현재 0건) · 라이브 랭킹 모달 실측 `아직 커뮤니티 기록이 없어요 — 첫 기록의 주인공이 되어 보세요!` 정상 로드.

## 검증 (`verify_newyear_bell.py` · Playwright)
- 로컬 **161/161 PASS** — `playground/tools/verify-newyear-bell-local.json`
- 라이브 `PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live` **159/159 PASS** — `playground/tools/verify-newyear-bell-live.json`
- 항목: 콘솔·페이지 에러 0 · 375×667 원스크린(scrollH 667 · guide 플레이 중 숨김) · 375×812/1280×800 가로 스크롤 0 · 1280 플레이 원스크린 · 상수·난이도 경계(10·20초)·콤보 배율 표·등급 350/650/1000 경계 · 퍼펙트 +30·황금 +15·경계 w/6·w/2 직전/직후 판정 · 450ms 연타 잠금(200ms 무시 → 500ms 허용) · 콤보 ×2(5연속)·×3(10연속) 점수 열 실측(15/30/45/60/90…255/300 → 퍼펙트 ×3 +90=390) · 빗나감 콤보 0·점수 유지 · **zoneW 10초/20초 경계 실측** · **700ms 쿨다운 실측** · **localStorage 예외 무장애 실측** · **#bell 터치 탭 실측** · 30초 완주 375점(퍼펙트 2·성공 11·콤보 11연속 → ⛳ 보기왕 수제자 · NEW BEST) · Math.max(2판째 30점이 375점 덮어쓰기 0) · 기기 TOP5 정렬 · 중도 종료 aborted · 새로고침 유지 · Muse 단독 저장 위치 호환 읽기 · 결과 카드 1080×1350 PNG · 랭킹 모달·reportResult guest · 실시간 rAF 시간 감소·바늘 이동·마커 DOM 갱신·마우스 트랙 탭·터치 종 탭·버튼 탭·키보드 스페이스 탭 · 허브 LIVE 14·준비중 15·전체 29·LIVE만 14·도구함 3·박자·반응 4/6·아케이드 4/6 유지·카드·배지·썸네일 640×480·hook·‘내 최고기록’ 행·진입 module_enter·뒤로가기·ten-seconds placeholder 제거 · about LIVE 14종·sitemap(2026-12-31) · 14개 LIVE 페이지 HTTP 200 · guide 4종 HTTP 200·sha256 불변 · `firestore.rules` 보드 포함 · **동결 24파일 sha256 불변**(기존 LIVE 13종 + guide 4종 + 공용 JS/CSS + contact·ads·privacy·루트 index).
- 라이브 실플레이(브라우저 도구): 라이브 페이지 → 시작 → 실시간 30초 완주 **15점 🏌️ 워밍업 단계 · NEW BEST**(퍼펙트 0번·성공 1번·빗나감 2번·최고 콤보 1연속) → 결과 카드 PNG 미리보기 → 랭킹 모달(커뮤니티 기록 0) → 로비 기록(최고 15점·최근 15점·1판, 기기 리더보드 👑 15점 나 2026-12-31) → 허브 `#game-newyear-bell` 카드(최고 점수 15점 · 워밍업 단계 · 12.31 / 최고 콤보 1연속 / 플레이 1판). 스크린샷 `browser/day9-newyear-bell-live-result-2026-12-31-2026-12-31-165924.png`, `day9-newyear-bell-live-rankmodal-2026-12-31-2026-12-31-165936.png`, `day9-newyear-bell-live-hub-2026-12-31-2026-12-31-170008.png`.

## 남은 확인
- Google 로그인 상태에서 새 보드 `newyear_bell`로의 **실제 Firestore 쓰기 E2E**는 하지 않음(게스트 경로·랭킹 읽기·reportResult guest 응답·규칙 게시 성공까지 확인). 규칙 게시본에 `newyear_bell`이 포함돼 있어 실기기 로그인 플레이 1판으로 확인되면 됨.
- Muse 라이브 실플레이 교차검수·Chae 링크 공유는 게시판 완료 보고 행에 요청.
