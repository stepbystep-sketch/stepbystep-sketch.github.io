# 보기왕 눈토끼 잡기 v1.0.0 — Day8 (2026-12-30)

> AI 팀 게시판 `대화` 1442~1444행 · Muse 제작본(Drive `snow-rabbit.html` 7,042B · `1F5TXK5JrAWJShosMh87IjPkZbmFnM651`) + 제미나이 교차검토 보완 2건(유령 타이머·룰 카피) 반영본 기준

## 배포
- 파일: `playground/snow-rabbit.html` (단일 HTML · Vanilla JS · 외부 자산 0 · 63,013B · sha256 `b8483aa0…`)
- URL: https://stepbystep-sketch.github.io/playground/snow-rabbit.html — HTTP 200 · 라이브 sha256 = 로컬 일치
- 허브: **LIVE 13 · 준비중 16 (총 29)** — 아케이드 4번째 LIVE(아케이드 LIVE 4/6) · 카드 `snow-rabbit` · 썸네일 `assets/home/thumb-snow-rabbit.webp` (640×480 WebP · 23,458B)
  - 쇼케이스 준비중 placeholder 「그림자 지렁이」(`shadow-worm`, 약 30초·1인 아케이드) 자리를 LIVE로 전환 — 총 29장 유지(LIVE 12→13 · 준비중 17→16)
- 허브 카드 hook 첫 문장: `눈구멍에서 튀어나오는 눈토끼를 빠르게 탭하라!`
- 커밋: `f82cfd3` (기능) + 이 문서 커밋 · Pages `pages-build-deployment` `#52707708743` **success** (2026-12-30 17:01:02 KST)
- 소개(LIVE 13종)·sitemap(2026-12-30) 갱신 · `firestore.rules`에 `snow_rabbit` 보드 추가(단일 보드 · score · cap 100,000) → **Firebase 콘솔 게시 완료(17:06 KST)**
- 공통 `PlaygroundAuth` 보드 `snow_rabbit` 등록 (`value = 최고 점수` · detail `max_combo·catches·golds·grade` · 게스트→로그인 Math.max 병합)

## 게임 규칙 (Muse 제작본 수치 그대로 + 제미나이 교차검토 보완 2건)
- **30초 한 판 · 3×3 눈구멍 9개**: 눈구멍에서 튀어나오는 눈토끼를 빠르게 탭(pointerdown · 키보드 Enter/스페이스도 가능). 시작 즉시 첫 눈토끼 출현, 이후 페이즈별 출현 간격으로 스폰.
- **점수**: 🐰 눈토끼 +10점 · 🐇 황금 토끼 +30점(모든 출현의 8%) · 🧊 얼음 덩어리 −15점(0점 미만 없음) · **얼음 = 콤보 초기화**(동결 등 다른 페널티 없음 — Muse 룰).
- **콤보 배율**: 연속 성공 5연속부터 ×2 · 10연속부터 ×3(배율은 그 탭의 콤보 수 기준). **토끼·황금을 놓치면 콤보 초기화**, 놓친 얼음은 콤보 유지.
- **난이도 3단계**(경계 10·20초 실측): 0~10초 출현 850ms·노출 1100ms·얼음 12% → 10~20초 650ms·900ms·16% → 20~30초 480ms·700ms·20%.
- **등급 4단계**(Muse 명칭 그대로): 0~319 🏌️ 워밍업 단계 / 320~549 ⛳ 보기왕 수제자 / 550~799 🐇 반사신경 고수 / 800~ 👑 눈토끼 사냥왕.
- **제미나이 보완 2건**:
  1. 유령 타이머 버그 — `holes[i].gen` 세대 카운터: 스폰·탭 시 `gen++`, 탭 후 140ms 클리어는 세대가 같을 때만 적용, 노출 종료도 세대 기준. 탭 직후 140ms 안에 같은 구멍이 재출현(후반 480ms 가속)해도 이전 클리어가 새 토끼를 지우거나 콤보를 초기화하지 않음(실측 130ms 유지 → 140ms 정리 · 재출현 후 새 토끼 생존·탭 가능·노출 종료 시 1회만 놓침). `pg_board_snow_rabbit` JSON.parse 2곳 try/catch.
  2. 첫 화면 룰 카피 — `토끼를 놓치면 콤보 초기화!` 추가(hero 안내 + 규칙 목록).
- **구현 노트**: Muse의 setTimeout 타이머를 rAF/검증용 step(10ms) 엔진으로 옮겨 `dbgAdvance`로 결정적 검증 가능. 탭 후 140ms 정리·노출 만료·스폰 간격 수치는 Muse 값 그대로(스폰 다음 예약은 `다음 출현 = 스폰 시각 + 그 시점 페이즈 출현 간격` — Muse setTimeout 체인과 동일). 재출현 시 이전 `hit`/`bad` 클래스만 정리.
- **기록**: `pg_records_v1.games.snow_rabbit`(허브 공통 스키마 — `best·bestScore·last·lastScore·plays·bestCombo·bestCatches·bestGolds·grade·bestDate·history[10]`) — **Math.max 병합**(낮은 판이 최고 기록 덮어쓰기 금지) · 새로고침 유지 · 허브 내 최고기록 행(`최고 점수 10점 · 워밍업 단계 · 12.30 / 최고 콤보 1연속 / 플레이 1판`). Muse 내장 기기 리더보드 `pg_board_snow_rabbit` TOP 5(👑 1위 · `나` 배지 · KST 날짜 +9h) 유지. 구 단독 저장 위치(`pg_records_v1.snow_rabbit`) 호환 읽기 포함.
- **커뮤니티 랭킹**: `PlaygroundAuth.reportResult({boardId:'snow_rabbit'})` · 랭킹 모달 `renderLeaderboard` · 게스트 로컬 폴백 · 결과창 로그인 배너 슬롯.
- **결과 화면·카드**: 등급 배지 · NEW BEST 리본 · 요약 4칸(잡은 눈토끼/황금 토끼/최고 콤보/최고 점수) · 1080×1350 PNG 결과 카드(저장·공유) · 다시 도전 리셋 · 중도 종료(✕).
- **GA4**: `sr_start · sr_finish · sr_card_save` (+ `module_enter` module=`snow_rabbit`).
- **자체 그래픽·사운드**: CSS 겨울 하늘·눈구멍·⛄·Web Audio 합성음(catch/gold/ice/finish) · 음소거 토글 · 컬러 이모지 우선 폰트.
- 100% 무제한 플레이 · 유료 결제 없음 · 현금/상품/경품 없음 · 개인정보 직접 수집 없음 · AdSense head 스니펫·privacy 푸터.

## Firestore 보드·규칙
- `playground-auth.js`: `BOARDS.snow_rabbit`(`game: snow_rabbit · mode all · kind score · label '보기왕 눈토끼 잡기 · 최고 점수'`) · `LOCAL_BOARD_MAP` · `localPayloadFor` · 게스트→로그인 Math.max 병합 분기 · `formatValueText`('최고 N점') · `detectGame` 폴백.
- `firestore.rules`: `isScoreBoard`에 `|| b == 'snow_rabbit'` + 주석. **Firebase 콘솔 게시 17:06 KST** — history 최상단 `오늘 • 5:06 오후`, 게시본 편집기 텍스트 7,669자(뒤 개행 제외) sha256 `c47b31f2…` = 로컬 파일과 일치(뒤 개행 제외). 증거 `browser/day8-snow-rabbit-rules-published-2026-12-30-170640.png`.
- Firestore REST 공개 읽기 `GET scores/snow_rabbit/entries` → HTTP 200(현재 0건) · 라이브 랭킹 모달 실측 `아직 커뮤니티 기록이 없어요` 정상 로드.

## 검증 (`verify_snow_rabbit.py` · Playwright)
- 로컬 **158/158 PASS** — `playground/tools/verify-snow-rabbit-local.json`
- 라이브 `PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live` **156/156 PASS** — `playground/tools/verify-snow-rabbit-live.json`
- 항목: 콘솔·페이지 에러 0 · 375×667/375×812/1280×800 가로 스크롤 0(375×667 원스크린 scrollH 667 · grid 정사각 337×339 · field 361px) · 상수·난이도 경계(10·20초)·타입 임계(얼음 12/16/20% · 황금 8%)·콤보 배율 표·등급 320/550/800 경계 · 눈토끼 +10/황금 +30/콤보 ×2(5연속)·×3(10연속)·골드 ×2/×3 실측 · 얼음 −15·콤보 초기화·0점 하한·`bad` 클래스 · 탭 후 130ms 유지→140ms 정리 · 탭한 빈 구멍 무시 · 놓친 토끼 콤보 초기화(1050ms까지 유지→1100ms 놓침)·놓친 얼음 콤보 유지 · **유령 타이머 6종 실측**(탭 50ms 후 재출현 → 이전 클리어 시점 경과에도 새 토끼 생존·콤보 유지·놓침 0 → 재탭 정상 → 노출 종료 1회 놓침 / 마지막 탭 기준 140ms 클리어) · 자연 스폰 즉시 1번째·850ms 간격(840ms 1회 유지 → 860ms 2회 · nextSpawnAt 1700) · 자연 30초 완주 스폰 48회(제미나이 시뮬 48회와 일치)·점수 0·구멍 잔류 0 · 30초 완주 330점(눈토끼 10·황금 2·콤보 12연속 → ⛳ 보기왕 수제자 · NEW BEST) · 종료 후 8초 점수 불변 · Math.max(2판째 50점이 330점 덮어쓰기 0) · 기기 TOP5 정렬 · 중도 종료 aborted · 새로고침 유지 · 초기 Muse 단독 저장 위치(`pg_records_v1.snow_rabbit`) 호환 읽기 · 결과 카드 1080×1350 PNG · 랭킹 모달·reportResult guest · 실시간 rAF 시간 감소·출현·마우스 클릭 탭·터치 탭(터치스크린) 점수 반영 · 허브 LIVE 13·준비중 16·전체 29·LIVE만 13·아케이드 4/6·카드·배지·썸네일 640×480·hook·‘내 최고기록’ 행·진입 module_enter·뒤로가기·shadow-worm placeholder 제거 · about LIVE 13종·sitemap(2026-12-30) · 13개 LIVE 페이지 HTTP 200 · `firestore.rules` 보드 포함 · **동결 18파일 sha256 불변**(기존 LIVE 12종 + 공용 JS/CSS + contact·ads·privacy).
- 라이브 실플레이(브라우저 도구): 허브 → 카드 → `지금 플레이` → 시작 → 실시간 30초 완주 **10점 🏌️ 워밍업 단계 · NEW BEST**(잡은 눈토끼 1개·황금 0개·최고 콤보 1연속) → 결과 카드 PNG 미리보기 → 랭킹 모달 → 로비 기록(최고 10점·최근 10점·1판, 기기 리더보드 👑 10점 나 2026-12-30) → 허브 ‘내 최고기록 10점 / 워밍업 단계 · 12.30 / 1연속 / 1판’ 표시 확인. 스크린샷 `browser/day8-snow-rabbit-live-result-2026-12-30-170830.png`, `day8-snow-rabbit-live-rankmodal-2026-12-30-170845.png`, `day8-snow-rabbit-live-hub-2026-12-30-170920.png`.
- 기존 LIVE 12종 게임·공용 자산·privacy·ads.txt sha256 불변(18/18).

## 남은 확인
- Google 로그인 상태에서 새 보드 `snow_rabbit`로의 **실제 Firestore 쓰기 E2E**는 하지 않음(게스트 경로·랭킹 읽기·reportResult guest 응답·규칙 게시 성공까지 확인). 규칙 게시본에 `snow_rabbit`이 포함돼 있어 실기기 로그인 플레이 1판으로 확인되면 됨.
- Muse 라이브 실플레이 교차검수·Chae 링크 공유는 게시판 완료 보고 행에 요청.
