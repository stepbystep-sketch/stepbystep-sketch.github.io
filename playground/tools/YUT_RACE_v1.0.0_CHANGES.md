# 보기왕 윷 대결 v1.0.0 — Day10 (2027-01-01)

> AI 팀 게시판 2027-01 `대화` 57·60·62행(업무118) · 제작본(Drive `2027-01-01-day10-yut-race.html` 5,735B · `16c89LrexPTMQK3L209--cfGPogjVAfxz`) + 교차검토 조건부 PASS 보완 4건 반영본 기준

## 배포
- 파일: `playground/yut-race.html` (단일 HTML · Vanilla JS · 외부 자산 0 · 66,063B · sha256 `b3cd9c5e…`)
- URL: https://stepbystep-sketch.github.io/playground/yut-race.html — HTTP 200 · 라이브 sha256 = 로컬 일치
- 허브: **LIVE 15 · 준비중 14 (총 29)** — 내기·뽑기 3번째 LIVE(내기·뽑기 LIVE 3/4) · 카드 `yut-race` · 썸네일 `assets/home/thumb-yut-race.webp` (640×480 WebP · 27,550B)
  - 쇼케이스 준비중 placeholder 「오늘의 행운 미션 뽑기」(`lucky-mission`, 약 10초·1인 내기·뽑기) 자리를 LIVE로 전환 — 총 29장 유지(LIVE 14→15 · 준비중 15→14). 같은 내기·뽑기의 「네온 핀볼 드롭」이 랜덤 뽑기를 이미 담당해 성격이 겹치는 placeholder였고, 제작본 헤더의 `🎲`(내기·뽑기 아이콘) · 윷놀이 내기 보드 게임 성격상 Day10의 자리로 가장 맞음
- 허브 카드 hook 첫 문장: `윷을 던져 AI보다 먼저 20칸을 완주하라!`
- 커밋: `642f79a` (기능) + 이 문서 커밋 · Pages `pages build and deployment` `#53108132803` **success** (2027-01-01 16:40:03 KST)
- 소개(LIVE 15종)·sitemap(2027-01-01) 갱신 · `firestore.rules`에 `yut_race` 보드 추가(단일 보드 · metric score · value = 누적 승수 · cap 100,000) → **Firebase 콘솔 게시 완료(16:51 KST)**
- 공통 `PlaygroundAuth` 보드 `yut_race` 등록 (`value = 누적 승수` · detail `games·best_throws·win_rate` · 게스트→로그인 Math.max 병합 · 랭킹 표기 `누적 N승`)
- 2026-12-31 `업무115`(커밋 `db42e97`)의 `guide-*.html` 4종·`<section class="guide">` 블록·기존 LIVE 14종 HTML은 무변경(27파일 sha256 불변). 새 페이지에는 같은 형식의 `<section class="guide">` 소개·플레이 방법·공략 1블록 추가(플레이 중에는 숨김)

## 게임 규칙 (제작본 수치 그대로 + 교차검토 보완 4건)
- **20칸 완주 AI 대전**: 5×4 윷판 1~20칸(20칸 = 🏁 완주) · 내가 먼저 던지고 AI가 이어서 던짐 · 먼저 20칸(이상)에 도착하면 승리.
- **윷가락 4개**: 🟫 배(앞) 개수로 칸 수 결정 — 1개 도(1칸·25%) · 2개 개(2칸·37.5%) · 3개 걸(3칸·25%) · 4개 윷(4칸·6.25%) · 0개 모(5칸·6.25%). 던질 때마다 배/등 순서를 섞어 표시(개수 동일).
- **추가 턴**: **윷·모만** 한 번 더. **잡아도 추가 턴 없음**.
- **잡기**: 상대 말과 같은 칸(>0)에 도착하면 상대를 출발점(0칸)으로. 1칸 차이로 지나치면 못 잡음.
- **AI 턴 간격**: 기본 700ms · 윷·모 추가 턴 900ms · AI 턴 동안 버튼 잠금(`🤖 AI 던지는 중…`).
- **총 던지기**: 나 + AI 던진 횟수 합산. 승리 시 최단 승리 = 총 던지기 최소값.
- **교차검토 보완 4건**:
  1. **20칸 초과 완주 클램핑** — `pos[who] >= 20`이면 `pos[who] = 20`으로 맞춘 뒤 완주 처리(21~24칸 초과 시 승자 말이 20칸에 표시) — 실측: 18+모(5)=23 → `[20,3]` · AI 19+모(5)=24 → `[2,20]`.
  2. **룰 카피** — `(잡아도 추가 턴 없음, 윷·모만 추가 턴)`을 첫 화면·규칙·guide에 반영.
  3. **`총 던지기` 표기 통일** — `총 던지기 N회`·`총 N회 던지기`·`최단 승리 N회`로 통일(본인 횟수는 `내 던지기 N회`로 분리).
  4. **배/등 범례** — 윷가락 아래 `🟫 배(앞) · 🪵 등(뒤)` 상시 표시(첫 화면 규칙·규칙 박스·guide에도).
- **안전**: `localStorage` 모든 읽기/쓰기 try/catch(저장 예외에도 무장애) · 완주 종료 후 700ms 재시작 쿨다운 · 시작 버튼 300ms 디바운스 · 중도 종료(✕)는 결과 화면만 표시하고 기록에 저장하지 않음.
- **기록**: `pg_records_v1.games.yut_race`(허브 공통 스키마 — `wins·games·winRate·bestThrows·lastWon·lastThrows·best·bestScore·plays·bestDate·history[10]`) — 누적 승수 +1 · 최단 승리 `Math.min`(첫 승리·경신 시 `newBest`) · 기존 단독 저장 위치(`pg_records_v1.yut_race = {wins,games,bestThrows}`) 호환 읽기 · 새로고침 유지 · 허브 내 최고기록 행(누적 승수·최단 승리·플레이). 기기 리더보드 `pg_board_yut_race` TOP 5(최단 승리 총 던지기 오름차순 · KST 날짜 +9h).
- **커뮤니티 랭킹**: `PlaygroundAuth.reportResult({boardId:'yut_race', score: 누적 승수})` · 랭킹 모달 `renderLeaderboard` · 게스트 로컬 폴백 · 결과창 로그인 배너 슬롯.
- **결과 화면·카드**: 승리/패배/중도 종료 배지 · NEW 최단 승리 리본 · 요약 4칸(총 던지기·내 던지기·내 잡기·최단 승리) · 1080×1350 PNG 결과 카드(미니 윷판·윷가락·요약) · 다시 도전·중도 종료(✕).
- **GA4**: `yr_start · yr_finish · yr_card_save` (+ `module_enter` module=`yut_race`).
- **자체 그래픽·사운드**: CSS 밤하늘·황금 완주 칸·말 토큰(🧑🤖)·윷가락 흔들림·Web Audio 합성음(던지기·이동·잡기·추가 턴·승리·패배) · 음소거 토글.
- 100% 무제한 플레이 · 유료 결제 없음 · 현금/상품/경품 없음 · 개인정보 직접 수집 없음 · AdSense head 스니펫·privacy 푸터.

## Firestore 보드·규칙
- `playground-auth.js`: `BOARDS.yut_race`(`game: yut_race · mode all · kind score · label '보기왕 윷 대결 · 누적 승수'`) · `LOCAL_BOARD_MAP` · `localPayloadFor` · 게스트→로그인 Math.max 병합 분기 · `formatValueText`('누적 N승') · `detectGame` 폴백.
- `firestore.rules`: `isScoreBoard`에 `|| b == 'yut_race'` + 주석(로컬 파일 8,025자(뒤 개행 제외) · sha256 `231e343f…`).
- **Firebase 콘솔 게시 16:51 KST** — history 최상단 `오늘 • 4:51 오후` · 게시 후 편집기 172줄 · 1줄 `rules_version = '2';` ~ 172줄 `}` · 25~26줄 `yut_race (2027-01-01 Day10 · 단일 보드 · value = 누적 승수)`·`|| b == 'yut_race'`. 증거 `browser/day10-yut-race-rules-published-2027-01-01-2027-01-01-165147.png`.
- Firestore REST 공개 읽기 `GET scores/yut_race/entries` → HTTP 200(현재 0건) · 라이브 랭킹 모달 실측 `아직 커뮤니티 기록이 없어요 — 첫 기록의 주인공이 되어 보세요!` 정상 로드.

## 검증 (`verify_yut_race.py` · Playwright)
- 로컬 **174/174 PASS** — `playground/tools/verify-yut-race-local.json`
- 라이브 `PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live` **166/166 PASS** — `playground/tools/verify-yut-race-live.json`
- 항목: 콘솔·페이지 에러 0 · 375×667 원스크린(scrollH 667) · 375×812/1280×800 가로 스크롤 0 · 1280 플레이 · 규칙 미리보기 3칸 · 상수(GOAL 20·스틱 4·`STEPS_BY_FRONT` 0→5·1→1·2→2·3→3·4→4·AI 700/900ms·쿨다운 700ms) · 도1·개2·걸3·윷4·모5 이동 실측 · 윷·모 추가 턴(플레이어·AI) · AI 기본 700ms/추가 900ms 경계(699·899ms 미발생 → 700·900ms 발생) · 잡기(플레이어·AI·윷으로 잡기=윷이라서 추가 턴·개로 잡기=추가 턴 없음·1칸 차이 미잡기) · **20칸 초과 완주 클램핑(플레이어 23→20·AI 24→20)** · 정확 20칸 완주 · 승리/패배/중도 종료 결과 UI · 결과 카드 1080×1350 PNG · **기록**(누적 승수·승률·최단 승리 Math.min·하향 금지·history·`pg_board_yut_race` 오름차순·KST 날짜) · 새로고침 유지 · 기존 단독 저장 위치 호환 · **localStorage.setItem 예외 무장애** · 700ms 재시작 쿨다운 · 중도 종료 무기록 · 실제 클릭·키보드(스페이스)·음소거·다시 도전·로비 버튼 · 랭킹 모달·`reportResult` guest · 허브 LIVE 15·준비중 14·전체 29·내기·뽑기 3/4·`lucky-mission` 제거·카드·배지·썸네일 640×480·hook·‘내 최고기록’ 행(누적 승수 4승·최단 승리 13회·6판)·딥링크 `#game-yut-race`·CTA 이동·`module_enter` 소비 · about LIVE 15종·sitemap(2027-01-01) · 15개 LIVE 페이지 HTTP 200 · guide 4종 HTTP 200·sha256 불변 · `firestore.rules` 보드 포함 · **동결 27파일 sha256 불변**(기존 LIVE 14종 + guide 4종 + 공용 JS/CSS + contact·ads·privacy·루트 index + Day8·Day9 썸네일).
- 라이브 실플레이(브라우저 도구): 라이브 페이지 → `🎲 윷 대결 시작` → 실제 스페이스/클릭으로 총 15회 던지기 완주(내 7회·AI 8회, 내 말 14칸에서 윷 추가 턴 실측) → **🤖 AI 승리 결과 화면**(총 15회 던지기 · 내 던지기 7회 · 잡기 0번 · 최단 승리 — · 누적 0승/1판) → 결과 카드 PNG 미리보기 → 랭킹 모달(커뮤니티 기록 0) → 허브 `#game-yut-race` 카드(LIVE 15·준비중 14·내기·뽑기 3번째 LIVE·썸네일). 스크린샷 `browser/day10-yut-race-live-result-2027-01-01-2027-01-01-165348.png`, `day10-yut-race-live-rankmodal-2027-01-01-2027-01-01-165356.png`, `day10-yut-race-live-hub-2027-01-01-2027-01-01-165409.png`.

## 남은 확인
- Google 로그인 상태에서 새 보드 `yut_race`로의 **실제 Firestore 쓰기 E2E**는 하지 않음(게스트 경로·랭킹 읽기·reportResult guest 응답·규칙 게시 성공까지 확인). 규칙 게시본에 `yut_race`가 포함돼 있어 실기기 로그인 플레이 1판으로 확인되면 됨.
- 제작본(Muse) 라이브 실플레이 교차검수·Chae 링크 공유는 게시판 완료 보고 행에 요청.
