# 놀이터 코너2 「네온 핀볼 드롭」 개편 변경·검증 보고서 (2026-12-23)

## 0. 한 줄 요약
Chae 542행(`네온 사다리는 솔직히 뭐하는건지 모르겠어. 저번에 공유한 핀볼 참고해서 바꾸자.`)·544행 → Muse 547행(분담 확정) → 제미나이 548행(업그레이드 계획서)에 따라
`playground/neon-ladder.html`(URL 유지)을 **「네온 핀볼 드롭」**으로 전면 개편했다 — 위에서 공을 떨어뜨리면 **삼각 핀 배열(N-1줄) 사이를 통통 튕기며** 내려가 **하단 참가자 이름 칸에 도착한 사람이 당첨**, 참가자 **2~10명(＋추가/−삭제)**, 미션 프리셋 4종(커피 쏘기·1등 뽑기·벌칙 뽑기·직접 입력), **시드 기반 공정성(같은 시드 = 같은 당첨자·같은 튕김 경로, 참가자마다 1/N 균등)**, 1080×1350 결과 카드 PNG, 시드 링크, Web Audio 효과음·음소거, GA4 13종.
- 벤치마크 `https://lazygyu.github.io/roulette/`는 **아이디어만 참고** — `'마블 룰렛'`/`'Marble Roulette'`/`'lazygyu'` 명칭·코드·자산 복제 0건(문자열 검사 PASS), 100% 자체 구현.
- **배포: 커밋 `d8ec53a` (2026-12-23 05:59:46 KST 커밋 · push 05:59:50) → 라이브 반영·확인 2026-12-23 06:00:20 KST (Last-Modified Tue, 22 Dec 2026 21:00:20 GMT, 라이브 HTML sha256 앞16 `801dab33ea48ef30` = 로컬과 동일)**
- **핀볼 7일 측정 기준선: 2026-12-23 06:00 KST ~ 2026-12-30 06:00 KST** (Chae 개편 지시로 사다리 v1.2 구간 12-23 05:02~06:00은 종료·분리 보관)

## 1. 변경 파일
| 파일 | 변경 |
|---|---|
| `playground/neon-ladder.html` | 「네온 비트 사다리 러시」 → **「네온 핀볼 드롭」** 전면 개편(제목·메타·홈·플레이·결과·모달·CSS·JS 전면 교체, 360×540 논리 캔버스) |
| `playground/assets/playground-home-data.js` | 모듈 2 카드: `title '네온 핀볼 드롭'`·훅·칩·CTA('지금 공 떨어뜨리기 →')·새 썸네일(`thumb-corner2-pinball.webp`)·alt, `category bet short: '핀볼·추첨'`, `updated 2026-12-23` (id `neon-ladder`·`moduleKey 'neon_ladder'`·`href 'neon-ladder.html'` 유지) |
| `playground/assets/brain-snap/thumb-corner2-pinball.webp` | **신규** 640×480 허브 카드 썸네일(핀·궤적·하단 칸 '태현 1등' — 자체 렌더) |
| `playground/index.html` | 허브 title·description·og:title·히어로 문구·지갑 규칙(`코너2 핀볼 드롭 완주 +1(하루 3판) · 한 판 더 −1 · 스킨 해금 −1`)을 「네온 핀볼 드롭」으로 갱신 |
| `index.html` (루트) | 루트 미니 도구 홈의 title·description·og:description·히어로 목록의 게임 이름 갱신 |
| `sitemap.xml` | `neon-ladder.html` lastmod 2026-12-22 → 2026-12-23 |
| `playground/tools/verify_neon_pinball.py` | **신규** 검증 스크립트 207체크(로컬·라이브 공용) |
| `playground/tools/NEON_PINBALL_v1.0_CHANGES.md` | 이 문서 |
| 무변경(동결) | `brain-snap.html`·`brain-levels.js`·`assets/playground-shared.js`·`assets/playground-shared.css`·`ads.txt`·`privacy.html` (git HEAD와 바이트 동일 확인) |
| 참고 | `playground/tail-cut-snake.html`·`verify_tail_cut_snake.py`는 같은 시간 병렬 작업(지렁이 리스킨, 커밋 `0c1b297`, Muse 547행 ②)이 수정·커밋한 것으로 이번 작업 범위 밖(동결 비교에서 제외) |

## 2. 구현 내용 (Muse 547행 · plan.md ↔ 실제 구현)

### 2-1. 보드·물리 (한눈에 이해: 공 떨어뜨리기 → 핀 튕김 → 하단 이름 칸)
- **삼각 핀 배열**: 참가자 N명 → 하단 N칸(`slotW = 360/N`), 위에서부터 **R = N−1줄**, 행 r에 r+1개 핀(총 N(N−1)/2개; 2명 1핀, 5명 10핀, 10명 45핀). 마지막 줄 핀은 칸 경계 위에 놓여 왼쪽/오른쪽 통과가 곧 칸 선택이 된다.
- **궤적**: 캔버스 논리 좌표 360×540. `TOP_Y 34` 드롭 게이트 → 핀 줄 `110..392` → 칸 `418..534`(안착 `LAND_Y 452`). 중력 680px/s², 핀 반지름 `clamp(3.4~16, d×0.085)`, 공 6.5.
- **튕김 애니메이션**: 핀 충돌마다 (a) 핀 플래시(흰색+발광) (b) 확산 링 (c) 스파크 파티클 (d) `+1` 플로터 (e) 다음 핀 펄스 링 (f) Web Audio 음(행별 펜타토닉 523~1568Hz) (g) 공 잔상 10개·스핀 하이라이트. 하단 도착 시 골드 슬롯 하이라이트 펄스·확산 링 2개·**컨페티 56개(1등 프리셋 96개 골드)**·`🎉 도착!`/`🏆 1등 도착!` 플로터·골드 플래시·랜딩 화음(1등은 팡파르 추가)·1.5초 연출 후 결과 화면 자동 전환.
- **1판 길이**(650ms 드롭 대기 + 낙하 + 1,500ms 도착 연출): 2명 3.57~3.65초 · 5명 4.09~4.32초 · 10명 4.56~4.81초(낙하 자체는 2.14~3.18초).

### 2-2. 공정성 (시드 기반 · 1/N 균등 · 같은 시드 = 같은 결과)
- **당첨자**: `mulberry32(hash('neon-pinball-v1|' + seed + '|' + N))` 첫 난수로 `winner = floor(rnd()×N)` — 참가자마다 **1/N 동일 확률**, 이름은 키에 포함하지 않아 이름과 무관.
- **핀 통과 방향 브리지**: 각 줄에서 오른쪽 통과 확률 `(winner − k)/(남은 줄)`로 뽑아, R번 통과 후 오른쪽 통과 횟수가 **정확히 winner**가 되게 한다(항상 그 칸에 도착). 모양은 자연스러운 좌우 갈림길.
- **경로 재현**: 궤적(포물선 아크 + 바운스 세그먼트, 미세 지터)은 별도 시드 스트림 `hash('neon-pinball-path-v1|seed|N')`로 결정론적으로 계산 → **같은 시드 = 같은 당첨자·같은 경로·같은 길이**. 시드 6자리(`A-HJ-NP-Z2-9`), `?seed=&p=&n=&names=&mission=` 링크로 같은 결과 공유.
- **균등성 실측(보조, 20,000시드씩)**: χ² = 2명 3.5(df1) · 4명 2.8(df3) · 5명 2.9(df4) · 10명 8.1(df9) — 균등 분포와 일치. 검증 스크립트는 2,000시드씩 χ²(4명<16.3·5명<18.5·10명<27.9)와 `rights == winner`(2~10명)를 매번 확인.

### 2-3. 참가자·미션 설정
- **참가자 2~10명**: 인원 버튼 9개(2~10명) + `＋ 참가자 추가`/`− 참가자 삭제`(2명 미만/10명 초과 가드·비활성). 기본 5명 `민지·지훈·수아·태현·도윤`(10명까지 기본 이름 풀), 이름 최대 12자 직접 입력(로컬만 저장, `|` 제거).
- **미션 프리셋 4종**: ☕ 커피 쏘기(`커피 담당 ☕`) · 🏆 1등 뽑기(`1등 당첨 🏆`·골드 컨페티) · 😅 벌칙 뽑기(`벌칙 담당 😅`) · ✏️ 직접 입력(`#missionInput` 최대 16자, 기본 '당첨').
- 하단 칸 미리보기 칩(`1. 민지`…), `1/N` 확률 안내(`참가자 N명 각각 1/N 동일 확률 — 공이 도착한 칸의 참가자가 "…" 담당!`).
- 스킨 3종(네온 기본 · 오로라/레트로 티켓 1장 해금, 색감만 변경·결과 무영향), 음소거 토글(`pg_pinball_muted_v1`).
- 상태 저장: `pg_pinball_input_v1`(프리셋·인원·이름·미션), `pg_pinball_state_v1`(완주 기록·스킨·최근 당첨자). 기존 사다리 상태(`pg_ladder_state_v1`)의 스킨 해금·오늘 완주 기록은 자동 이어받음.

### 2-4. 결과 화면·결과 카드·시드 링크
- **결과 화면**: 당첨 배너(`🎉/🏆 {이름} 님 — {미션}`, `공이 N번 칸에 도착! · 핀 N−1개 통과`, `🎯 한 판 더!`), 요약 4칸(당첨자·미션·핀 통과·시드), 결과 카드 미리보기, 참가자 목록(당첨 행 금색 강조·미션 / 나머지 `면제`·딤), `🎯 한 판 더 (티켓 1장)`·`🔄 설정 바꿔 새로 하기`·`🏠 홈으로`, 시드뷰에서는 `▶ 이 시드로 내가 드롭!`.
- **결과 카드 PNG 1080×1350**(`drawPinballCard`): 네온 그라데이션·코너 라벨(`놀이터 · 코너 2 네온 핀볼 드롭`)·당첨 헤드라인·날짜/시드·**실제 시드 궤적을 그린 미니 핀볼 보드**(핀·궤적선·공·하단 N칸, 당첨 칸 금색)·당첨 배지·통계 3칸(참가 인원·1/N 동일 확률·핀 통과)·배지(시드·무료 오락용·현금·상품 없음)·같은 시드 공정 문구·URL·면책 문구.
- **버튼**: `💾 결과 카드 저장 (PNG)`(`card_download` 이벤트, 파일명 `neon-pinball-result-YYYY-MM-DD-SEED.png`) · `📤 공유하기`(Web Share/폴백, `share`) · `🔗 같은 시드 링크 복사`(`?seed=…&p=…&n=…&names=…`).

### 2-5. 티켓·지갑·광고·GA4·고지
- 티켓: 완주 **+1**(하루 3판, `pinball_complete`) · 한 판 더 **−1**(`pinball_reroll`) · 스킨 해금 **−1**(`pinball_skin_aurora|retro`) · 무료 티켓 1장/일·보상형 의향은 공용 `playground-shared.js`(`adMode='own'` 유지, 의향만 기록·지급 없음, `purpose:'pinball'`).
- 하단 슬롯 `#bannerSlotHome/Play/Result`(adMode `own` 하우스 배너, 플레이는 16px 여백+구분선), `<head>` AdSense 스니펫 `ca-pub-3391503365418430` 1개, 푸터 `/privacy.html` 링크·고지문 유지.
- **GA4(G-958D5B9T8Y) 이벤트**: `module_enter`(module `neon_ladder`, source hub) · `game_start`(preset·players·seed·skin·ad_mode·reroll) · `pinball_peg_hit`(row·total_rows·side·hits) · `game_finish`(preset·players·seed·**winner_slot(번호)**·hits·duration_ms·tickets·skin·ad_mode·reroll) · `card_download` · `share`(copy seed_link / download / native) · `pinball_reroll` · `pinball_skin_unlock` · `pinball_seed_view` + 공용 `ticket_earn`/`ticket_spend`/`reward_ad_intent`. **참가자 이름은 어떤 이벤트에도 싣지 않음**(수집 본문에서 이름 문자열 0건 확인).
- 고지 문구 유지: `무료 오락용`·`현금/상품/경품`·`확률형 아이템 아님`·`1/N`·`같은 시드`·`순수 랜덤`·`서버 전송 없음`·`이 기기에서만`. 금지 문구(`잭팟`·`꽝`·`x5`·`90%`) 0건(plan 예시의 '꽝'은 이전 정책대로 미사용, '면제'로 표기).
- 허브 문구: 카드 `네온 핀볼 드롭`·훅(`이름 2~10명을 넣고 핀볼 공을 떨어뜨리세요! … 하단 이름 칸에 도착한 사람이 커피 담당·1등·벌칙 당첨 … 같은 시드=같은 결과`), 허브 meta/제목/지갑 규칙 갱신(사다리 문구 0건).

## 3. 검증 결과 (Playwright, 2026-12-23)
| 구분 | 결과 | 시각 (KST) | 비고 |
|---|---|---|---|
| 로컬 (`127.0.0.1:8787/playground/`) | **207 / 207 PASS** · 실패 0 | 05:58:04 ~ 05:59:25 | 콘솔 0 · 페이지 에러 0 · 같은 출처 4xx 0 · GA4 collect 전부 204 |
| 라이브 (`https://stepbystep-sketch.github.io/playground/`) | **207 / 207 PASS** · 실패 0 | 06:00:33 ~ 06:01:54 | 커밋 `d8ec53a` · 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 전부 204 |

- 결과 파일: `playground/tools/verify-pinball-local.json` · `playground/tools/verify-pinball-live.json` (스크린샷 `screenshots/playground-pinball-local/`·`-live/` `pin_01`~`pin_12`).
- **체크 구성(207 = 불리언 206 + 상세 1)**: 정적 10 · 데스크톱 152 · 시드 링크 17 · 모바일 28. 핵심 확인:
  - **허브**: `#enterLadder` LIVE·`neon-ladder.html`·카드 문구/훅/CTA/새 썸네일 로드·허브 title/meta/지갑 규칙 갱신·사다리 문구 0·`module_enter(neon_ladder, hub)`·LIVE 3/준비중 21 유지.
  - **홈/설정**: 프리셋 4·인원 버튼 9·기본 5명·`＋추가`(5→6)·`−삭제`(6→5)·2명 최소/10명 최대 가드·이름 입력 로컬 저장·직접 입력 미션·프리셋 전환·스킨 3·음소거 토글·정책 문구·`probNote 1/N`.
  - **공정성**: 같은 시드=같은 결과(compute 2회 동일)·이름 무관·`dirs` 길이 N−1·`rights==winner`(2~10명 9개 인원 × 72조합 = 648조합)·다른 시드 다양·χ² 균등(4·5·10명)·보드 삼각 구조·1판 길이.
  - **플레이 1판(커피·5명)**: 시작(phase ready)→구슬 낙하(`ball.y` 증가)→핀 충돌(`hits` 증가·`pinball_peg_hit` GA4)→**하단 도착(`landedSlot == compute winner`, hits 4/4)**→결과 화면 자동 전환. 캔버스 360:540 비율·`touch-action:manipulation`·플레이 배너 16px+구분선.
  - **결과**: 헤드라인·부제·요약 4칸·목록 5행(당첨 행 special·`커피 담당 ☕`/나머지 `면제`)·당첨 배너·`resultCanvas` 1080×1350·저장 PNG 실물 1080×1350(`card_download`)·같은 시드 링크 클립보드 복사(`share`)·티켓 완주 +1·`game_start`/`game_finish`(winner_slot·hits·duration_ms·tickets)·`ticket_earn(pinball_complete)`.
  - **티켓/재시작**: 오로라 스킨 해금 −1(`pinball_skin_unlock`)·네온 복귀·무료 티켓 이미 수령 안내·보상형 의향(own) 지급 없음·`한 판 더`(reroll, −1, 새 시드, `game_start reroll=1`) 2판 완주·배너 `한 판 더`(oneMore) 3판 시작 후 그만두기·홈 통계(`2 / 3판`·전체 2·최근 당첨자) 확인.
  - **시드 링크(새 컨텍스트)**: `?seed=ABC234&p=prize&n=4&names=…` → 결과 화면 시드뷰(같은 당첨자·`pinball_seed_view`·티켓 0)·`▶ 이 시드로 내가 드롭!` → 같은 시드로 플레이해 **같은 당첨자**·완주 티켓 +1·커스텀 미션(`설거지 담당`) 시드뷰 확인.
  - **모바일 375×812(터치)**: 홈·플레이·결과 가로 스크롤 0·추가/삭제 탭·캔버스 375px 내 360:540·배너 16px+구분선·터치로 1판 완주(도착 슬롯 일치)·결과 목록·`한 판 더` 탭으로 새 라운드(티켓 0→차감)·그만두기·콘솔/4xx 0.
  - **정적**: `<head>` AdSense 스니펫 1개·본문 adsbygoogle 스크립트 0·푸터 `/privacy.html`·브랜드 문자열(`마블 룰렛`·`Marble Roulette`·`lazygyu`) 0·동결 파일 git HEAD 동일.
- **GA4 이벤트 카운트(로컬 검증 합계)**: `page_view` 5 · `hub_view` 1 · `reward_ad_intent` 2 · `ticket_earn` 5 · `module_enter` 1 · `ticket_spend` 3 · `pinball_skin_unlock` 1 · `game_start` 5 · `pinball_peg_hit` 15 · `game_finish` 4 · `card_download` 1 · `share` 1 · `pinball_reroll` 2 · `pinball_seed_view` 1 — **이름 유출 0**.

## 4. 7일 측정 기준선 분리·리셋 (Muse 547행)
- 사다리 v1.2 구간 **2026-12-23 05:02 ~ 06:00 KST(약 58분)** → Chae 개편 지시로 종료·분리 보관(폐기 아님).
- **핀볼 드롭 최초 구간 시작: 2026-12-23 06:00 KST (라이브 반영 확인 06:00:20, 커밋 `d8ec53a` push 05:59:50) → 7일 종료 2026-12-30 06:00 KST.**
- 스네이크(병렬 리스킨 v1.2.0 `0c1b297` 배포)·모듈1·허브 측정은 각 담당 기록 유지.

## 5. 남는 것 / 다음
1. **제미나이 교차검수 요청**: 배포본 플레이테스트(한눈에 이해되는지·핀 튕김 손맛·컨페티/하이라이트·참가자 추가/삭제·모바일 375px) 회신 대기.
2. 실기기(사람 손) 체감 QA·Web Audio 실제 청음 미실시 — 헤드리스 Chromium 1280·375 검증까지.
3. 동결 파일 `brain-snap.html`·`tail-cut-snake.html`의 하우스 배너 문구에 옛 이름("네온 비트 사다리 러시"/"128BPM 사다리 뽑기")이 남아 있음 — 동결 원칙상 미수정, 다음 해당 파일 수정 때 교체 필요.
4. 결과 요약 셀의 긴 미션 문구는 모바일에서 말줄임(전체 문구는 헤드라인·당첨 배지·카드에 표시).
5. 글로벌 리더보드(`pg_records_v1` 1단계)·스톱워치·룰렛 코어는 이번 범위 밖(Muse 547행 순서: 핀볼·지렁이 배포 → 스톱워치 → 리더보드 → 룰렛).
