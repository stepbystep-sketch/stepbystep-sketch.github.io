# 보기왕 퍼팅 거리감 챌린지 v1.0.0 — Day6 (2026-12-28)

> AI 팀 게시판 `대화` 1291~1294행 · A안(5홀 1버튼) · 제미나이 필수 패치 5건 반영본 기준

## 배포
- 파일: `playground/putting-distance.html` (단일 HTML · Vanilla JS · 외부 자산 0)
- URL: https://stepbystep-sketch.github.io/playground/putting-distance.html
- 허브: **LIVE 11 · 준비중 17 (총 28)** — 박자·반응 3번째 LIVE · 카드 `putting-distance` · 썸네일 `assets/home/thumb-putting-distance.webp` (640×480 WebP)
- 소개·sitemap 갱신 · `firestore.rules`에 `putting_distance` 보드 추가(단일 보드 · score · cap 100,000)
- 공통 `PlaygroundAuth` 보드 `putting_distance` 등록 (`value = 최고 점수(500 만점)` · detail `hole_ins·best_hole_ins·grade` · 게스트→로그인 Math.max 병합)
- 2×2 미리보기 수정 묶음: `swing-memory.html` 로비 미리보기 `.swing-preview` 4열→**2열(2×2)** + 데스크톱 `max-width:440px` (문구 `2×2 고정 배치 (좌상 → 우상 → 좌하 → 우하)`와 실제 배치 일치 · 난이도·판정 코드 무변경)

## 게임 규칙 (Muse 제작본 + 제미나이 패치 5건 유지)
- **5홀 1버튼**: 꾹 누르면 파워 0→100% 왕복, 떼면 그 파워만큼 퍼팅. 파워 100% = 8m.
- **점수**: 홀인 100점 · 그 외 `max(0, round(100 − err×35))` · 5홀 합계 최대 500점.
- **패치① 종료 상태**: `finish()`는 `finished=true` 유지 — 최종 점수 문구를 덮어쓰지 않고 `🔄 다시 도전` 탭(`begin()`) 시에만 리셋. 추가 시간 경과(8,000ms)에도 불변 실측.
- **패치② dt 속도**: `chargeTick(dt)` — 1~2홀 70%/s · 3~4홀 85%/s · 5홀 105%/s (수동 advance 1,000ms = 70/85/105% 실측, 실 rAF 포인터 홀드 실측).
- **패치③ 터치 가드**: `charging` 가드(중복 charge 무시) · `pointercancel` 시 release · 버튼 `touch-action:none · user-select:none · -webkit-touch-callout:none`.
- **패치④ 바람·좌표·판정**: `rolled = max(0, (power/100×8) × (1 + wind×0.15))` · `distToY(m)` 단일 좌표계(홀 중심=distToY(dist), 공 0m=distToY(0)) · 홀인 `1~2홀 0.25m / 3~5홀 0.20m` · 립아웃 `0.20~0.35m` 연출(0.36m는 일반 미스).
- **패치⑤ 난이도 곡선**: 1~2홀 2~3.5m·바람 0 → 3~4홀 3.5~5.5m·바람 ±0.8 → 5홀 5.5~7.5m·강풍 ±1.0 (홀별 400회 샘플 범위 이탈 0).
- **등급 5단계**(5홀 합계): 0~179 🏌️ 워밍업 / 180~299 ⛳ 그린 입문자 / 300~399 🏆 보기왕 수제자 / 400~479 🔥 싱글 퍼터 / 480~500 👑 그린의 지배자.
- **기록**: `pg_records_v1.games.putting_distance` (`bestScore·bestHoleIns·plays·history[10]·grade`) — Math.max 병합(낮은 판 덮어쓰기 금지) · 새로고침 유지 · 허브 내 최고기록 행(`최고 점수 448점 / 500 · 홀인 3/5 · 플레이 2판`).
- **커뮤니티 랭킹**: `PlaygroundAuth.reportResult({boardId:'putting_distance'})` · 랭킹 모달 `renderLeaderboard` · 게스트 로컬 폴백.
- **결과 카드**: 1080×1350 PNG (점수·등급·5홀 결과·홀인·평균 오차·최고 점수) · 저장/공유(Web Share) · NEW BEST.
- **GA4**: `pd_start · pd_hole · pd_finish · pd_card_save` (+ `module_enter` module=`putting_distance`).
- **자체 그래픽·사운드**: CSS 그린/깃발/공·거리 눈금 · Web Audio 합성음(putt/holeIn/lipOut/miss/finish) · 음소거 토글.
- 100% 무제한 플레이 · 유료 결제 없음 · 현금/상품/경품 없음 · 개인정보 직접 수집 없음 · AdSense head 스니펫·privacy 푸터.

## 검증 (`verify_putting_distance.py` · Playwright)
- 로컬 **128/128 PASS** — `playground/tools/verify-putting-distance-local.json`
- 라이브 `PG_BASE_URL=... PG_TAG=live` — `playground/tools/verify-putting-distance-live.json`
- 항목: 콘솔·페이지 에러 0 · 375×667/375×812/1280×720 가로 스크롤 0 · 패치 5건 경계 실측 · 5홀 완주 448점(홀인 3·립아웃 1·미스 1) · 기록 Math.max · 재도전 리셋 · 랭킹 모달 · 허브 LIVE 11·카드·썸네일·record 행 · swing-memory 2×2 · 동결 15파일 sha256 불변.
- 기존 LIVE 9종 게임·공용 자산·privacy·ads.txt sha256 불변. `swing-memory.html`은 로비 미리보기 CSS 2줄 + max-width 1곳만 변경.
