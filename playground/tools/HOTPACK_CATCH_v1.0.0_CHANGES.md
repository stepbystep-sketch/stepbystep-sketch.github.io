# 보기왕 핫팩 캐치 v1.0.0 — Day7 (2026-12-29)

> AI 팀 게시판 `대화` 1373~1375행 · Muse 제작본(Drive `hotpack-catch.html` 7,256B) + 제미나이 교차검토 6건(카피 4·UX 3) 반영본 기준

## 배포
- 파일: `playground/hotpack-catch.html` (단일 HTML · Vanilla JS · 외부 자산 0 · 66,818B · sha256 `11d9d208…`)
- URL: https://stepbystep-sketch.github.io/playground/hotpack-catch.html — HTTP 200 · 라이브 sha256 = 로컬 일치
- 허브: **LIVE 12 · 준비중 17 (총 29)** — 아케이드 3번째 LIVE(아케이드 LIVE 3/6) · 카드 `hotpack-catch` · 썸네일 `assets/home/thumb-hotpack-catch.webp` (640×480 WebP · 22,628B)
- 허브 카드 서브카피: `겨울 바람 뚫고 30초 동안 핫팩을 받아라!` (hook 첫 문장)
- 커밋: `dd2756f` (기능) + 이 문서 커밋 · Pages `pages-build-deployment` `#52477634740` **success** (2026-12-29 17:00:47 KST)
- 소개·sitemap 갱신 · `firestore.rules`에 `hotpack_catch` 보드 추가(단일 보드 · score · cap 100,000) → **Firebase 콘솔 게시 완료(17:07 KST)**
- 공통 `PlaygroundAuth` 보드 `hotpack_catch` 등록 (`value = 최고 점수` · detail `max_combo·catches·golds·grade` · 게스트→로그인 Math.max 병합)

## 게임 규칙 (Muse 제작본 수치 그대로 + 제미나이 교차검토 반영)
- **30초 한 판 · 드래그 바구니 1개**: 손가락 좌우 드래그(마우스 누른 채 이동 · ←/→ 키)로 바구니 이동. `#basket` 시작 위치 중앙(`left:50%`, 렌더 직후 `bx=0.5`).
- **점수**: 🔥 핫팩 +10점 · 🌟 황금 핫팩 +30점(모든 스폰의 8%) · 🧊 얼음 −15점(0점 미만 없음) · **얼음 = 콤보 초기화 + 0.8초 바구니 동결**(동결 중 캐치·점수 변화 없음, 바구니 opacity 0.4).
- **콤보 배율**: 연속 캐치 5연속부터 ×2 · 10연속부터 ×3(배율은 그 캐치의 콤보 수 기준 — 5번째 캐치부터 ×2). 빗나간 핫팩·황금은 콤보 0, 떨어뜨린 얼음은 콤보 유지.
- **겨울 바람**: 첫 돌풍 6~9초 사이, 이후 6~9초 간격으로 **1.8초** 동안 정규화 x 초당 **0.10** 이동(→/← 방향 표시 `🌬️ 겨울 바람! →` / `🌬️ ← 겨울 바람!`). 낙하물 x는 0.03~0.97 클램프, 바구니 bx는 0.05~0.95 클램프.
- **난이도 3단계**: 0~10초 스폰 900ms·낙하 140~190px/s·얼음 15% → 10~20초 700ms·200~270·20% → 20~30초 520ms·280~370·25% (경계 10·20초 실측).
- **캐치 판정**: `basketY = H − 46`, `y ∈ [basketY−18, basketY+26]`, `|item.x − bx| < 0.11`, 동결 해제 후. 필드 높이 440px 고정(테두리 제외 clientHeight 438 — Muse 440px 튜닝 보존).
- **등급 4단계**(Muse 명칭 그대로): 0~249 🏌️ 워밍업 단계 / 250~449 ⛳ 보기왕 수제자 / 450~699 🔥 핫팩 마스터 / 700~ 👑 겨울 라운딩 지배자.
- **제미나이 UX 3건**: ① `pointerdown`에서 `dragging=true` + `setPointerCapture`, `pointermove`는 dragging 기준(모바일 `e.buttons` 끊김 방지), `pointerup`/`pointercancel`/`lostpointercapture` 해제 ② `#basket` CSS `left:50%` ③ 날짜 KST 보정(`Date.now()+9h → YYYY-MM-DD`, 기기 리더보드용) + `start()` 내 `lastT=0` 초기화.
- **카피(제미나이 필수 2건 포함)**: 내부 메모 `(피클 배포 시 공통 모듈 연결)` 삭제, `🌬️ 플러스원:` → `🌬️ 겨울 바람:`, `🌟 황금 핫팩 +30점`, `(5연속 ×2 · 10연속 ×3)` — 내부 용어 잔여 0. 하단 안내는 허브 공통 푸터(무료 오락용 · 유료 결제 없음 · 현금/상품/경품 없음 · 개인정보 직접 수집 없음 · 기록은 이 기기에 저장 · Google 로그인(선택) 시 최고 점수만 커뮤니티 랭킹 동기화)로 정리.
- **기록**: `pg_records_v1.games.hotpack_catch`(허브 공통 스키마 — `best·bestScore·last·lastScore·plays·bestCombo·bestCatches·grade·bestDate·history[10]`) — **Math.max 병합**(낮은 판이 최고 기록 덮어쓰기 금지) · 새로고침 유지 · 허브 내 최고기록 행(`최고 점수 110점 · 워밍업 단계 · 12.29 / 최고 콤보 3연속 / 플레이 1판`). Muse 내장 기기 리더보드 `pg_board_hotpack_catch` TOP 5(👑 1위 · `나` 배지 · KST 날짜) 유지. 구 단독 저장 위치(`pg_records_v1.hotpack_catch`) 호환 읽기 포함.
- **커뮤니티 랭킹**: `PlaygroundAuth.reportResult({boardId:'hotpack_catch'})` · 랭킹 모달 `renderLeaderboard` · 게스트 로컬 폴백 · 결과창 로그인 배너 슬롯.
- **결과 화면·카드**: 등급 배지 · NEW BEST 리본 · 요약 4칸(잡은 핫팩/황금 핫팩/최고 콤보/최고 점수) · 1080×1350 PNG 결과 카드(저장·공유) · 다시 도전 리셋 · 중도 종료(✕).
- **GA4**: `hp_start · hp_finish · hp_card_save` (+ `module_enter` module=`hotpack_catch`).
- **자체 그래픽·사운드**: CSS 겨울 하늘·눈밭 필드·눈송이 · Web Audio 합성음(catch/gold/ice/wind/finish) · 음소거 토글 · 컬러 이모지 우선 폰트(`.item,#basket`).
- 100% 무제한 플레이 · 유료 결제 없음 · 현금/상품/경품 없음 · 개인정보 직접 수집 없음 · AdSense head 스니펫·privacy 푸터.

## Firestore 보드·규칙
- `playground-auth.js`: `BOARDS.hotpack_catch`(`game: hotpack_catch · mode all · kind score · label '보기왕 핫팩 캐치 · 최고 점수'`) · `LOCAL_BOARD_MAP` · `localPayloadFor` · 게스트→로그인 Math.max 병합 분기 · `formatValueText`('최고 N점') · `detectGame` 폴백.
- `firestore.rules`: `isScoreBoard`에 `|| b == 'hotpack_catch'` + 주석. **Firebase 콘솔 게시 17:07 KST** — history 최상단 `오늘 • 5:07 오후`, 게시본 편집기 텍스트 7,489자(뒤 개행 제외) 롤링 해시 `3224215853` = 로컬 파일 일치. 증거 `browser/day7-hotpack-rules-published-2026-12-29-170800.png`, `browser/day7-hotpack-rules-history-verified-2026-12-29-170824.png`.
- Firestore REST 공개 읽기 `GET scores/hotpack_catch/entries` → HTTP 200(현재 0건) · 라이브 랭킹 모달 실측 `아직 커뮤니티 기록이 없어요` 정상 로드.

## 검증 (`verify_hotpack_catch.py` · Playwright)
- 로컬 **165/165 PASS** — `playground/tools/verify-hotpack-catch-local.json`
- 라이브 `PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live` **163/163 PASS** — `playground/tools/verify-hotpack-catch-live.json`
- 항목: 콘솔·페이지 에러 0 · 375×667/375×812/1280×800 가로 스크롤 0(375×667 원스크린 scrollH 667) · 상수·난이도 경계(10·20초)·타입 임계(얼음/황금 8%)·콤보 배율 표·등급 250/450/700 경계 · 핫팩 +10/황금 +30/콤보 ×2(5연속)·×3(10연속)/골드 ×2·×3 실측 · 얼음 −15·콤보 초기화·0.8초 동결 경계(400/790/800ms)·동결 중 캐치 차단·0점 하한 · 빗나간 핫팩 콤보 초기화·얼음 미스 콤보 유지 · 캐치 폭 0.11 경계 · 바구니·아이템 클램프 · 겨울 바람 1.8초·정규화 0.10/s(500ms 0.549 · 1000ms 0.599)·좌/우 방향 표시·첫 돌풍 6~9초·스폰 900ms 간격 · 실시간 rAF 시간 감소·드래그 80%/20%·클램프·mouseup 해제·buttons=0에서도 dragging 유지·pointercancel 해제·setPointerCapture 호출·←/→ 키 · 30초 완주 300점(핫팩 9·황금 2·콤보 11연속 → ⛳ 보기왕 수제자 · NEW BEST) · 종료 후 8초 점수 불변 · Math.max(2판째 60점이 300점 덮어쓰기 0) · 기기 TOP5 정렬 · 중도 종료 aborted · 새로고침 유지 · 결과 카드 1080×1350 PNG · 랭킹 모달·reportResult guest · 허브 LIVE 12·전체 29·아케이드 3/6·카드·썸네일 640×480·서브카피·‘내 최고기록’ 행·진입 module_enter·뒤로가기 · about LIVE 12종·sitemap(2026-12-29) · 12개 LIVE 페이지 HTTP 200 · `firestore.rules` 보드 포함 · **동결 17파일 sha256 불변**(기존 LIVE 11종 + 공용 JS/CSS + contact·ads·privacy).
- 라이브 실플레이(브라우저 도구): 허브 → 카드 → `지금 플레이` → 시작 → 클릭 이동으로 30초 완주 **110점 🏌️ 워밍업 단계 · NEW BEST**(잡은 핫팩 11개·황금 1개·최고 콤보 3연속·얼음 2번) → 결과 카드 PNG 미리보기 → 랭킹 모달 → 로비 기록 → 허브 ‘내 최고기록 110점 / 3연속 / 1판’ 표시 확인. 스크린샷 `browser/day7-hotpack-live-hub-*.png`, `day7-hotpack-live-result-*.png`, `day7-hotpack-live-hub-record-*.png`.
- 기존 LIVE 11종 게임·공용 자산·privacy·ads.txt sha256 불변(17/17).

## 남은 확인
- Google 로그인 상태에서 새 보드 `hotpack_catch`로의 **실제 Firestore 쓰기 E2E**는 하지 않음(게스트 경로·랭킹 읽기·reportResult guest 응답·규칙 게시 성공까지 확인). 규칙 게시본에 `hotpack_catch`가 포함돼 있어 실기기 로그인 플레이 1판으로 확인되면 됨.
- Muse 라이브 실플레이 교차검수·Chae 링크 공유는 게시판 완료 보고 행에 요청.
