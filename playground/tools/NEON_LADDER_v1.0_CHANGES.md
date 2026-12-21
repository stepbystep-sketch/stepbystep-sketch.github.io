# 놀이터 코너2 「네온 비트 사다리 러시」 v1.0 변경·검증 보고서 (2026-12-22)

## 0. 한 줄 요약
놀이터 허브의 ② 네온 비트 사다리 러시를 `준비중(COMING SOON)` → **LIVE**로 전환하고,
`playground/neon-ladder.html`에 **박자 게임 + 랜덤 사다리 뽑기** 모듈을 배포했다.
결과는 시작 시 만든 **6자리 시드의 순수 랜덤 순열(1/N 동일 확률)**, 박자 콤보는 **카드 등급 연출**만 한다.
빠른 1판 **15~25초**, 결과 카드 **PNG 1080×1350**, 놀이터 티켓 지갑·보상형 의향·GA4(`G-958D5B9T8Y`) 통합.

- 커밋: `7d677ca` (2026-12-22 01:26:28 KST push)
- 라이브 반영 확인: 2026-12-22 01:26:58 KST (`https://stepbystep-sketch.github.io/playground/neon-ladder.html` HTTP 200, 허브에 ② LIVE)
- 7일 측정 시작 기준: **2026-12-22 01:27 KST** (라이브 검증 시작 시각). 모듈1 뇌정지 1초 컷의 v1.4 규칙·카피·측정 구간은 건드리지 않았다.

## 1. 파일 변경
| 파일 | 변경 |
|---|---|
| `playground/neon-ladder.html` | **신규** 코너2 모듈 (단일 HTML + 바닐라 JS + Canvas2D + Web Audio, 외부 라이브러리 0) |
| `playground/index.html` | ② 카드 `article.soon` → `a#enterLadder.live`(LIVE·`neon-ladder.html`), 섹션 헤드 `3개 코너 · 2호 오픈!`, 지갑 규칙에 코너2 적립/차감 1줄 추가, `markModuleEnter(module, source)` 일반화(뇌정지 동작 동일) |
| `sitemap.xml` | `playground/neon-ladder.html` 추가 (lastmod 2026-12-22) |
| `playground/tools/verify_neon_ladder.py` | **신규** Playwright 전수 검증 스크립트 (145체크 + GA4 수집 검사) |
| `playground/tools/NEON_LADDER_v1.0_CHANGES.md` | 이 문서 |

모듈1 `brain-snap.html`·`brain-levels.js`·공용 `playground-shared.js/css`는 **무변경**.

## 2. 게임 설계 (250행 스펙 + 252·313행 보정 반영)
### 2-1. 설정 (홈)
- **프리셋 4종**: 🍱 점심 메뉴 내기(김치찌개·돈까스·라멘·비빔밥·카레·냉면) / ☕ 커피 쏘기(한 명만 ‘커피 쏘기 ☕’, 나머지 ‘면제 🍀’) / 🍀 행운 뽑기(황금 카드 ✨·작은 행운 🍀·기분 좋은 하루 🌈·뜻밖의 칭찬 💬·취향 저격 간식 🍪·반짝 아이디어 💡) / ✏️ 직접 입력(이름·결과 항목 자유).
- **참가자 2~6명** (기본 이름 하나·둘·셋·넷·다섯·여섯), 이름·커스텀 항목은 `localStorage(pg_ladder_input_v1)`에만 저장, **GA4·서버 전송 없음**.
- **스킨 3종**: 네온(기본) / 오로라(티켓 1장) / 레트로(티켓 1장) — 색감만 바뀌고 결과에 영향 없음.
- **음소거 토글**(🔊/🔇, `pg_ladder_muted_v1`에 저장) · 광과민성 대비: `prefers-reduced-motion`에서는 파티클 축소, 파티클 상한 300·DPR 2 제한.

### 2-2. 한 판 (15~25초)
- 128BPM, **4박 카운트인(3·2·1·GO!, 1.875초) → 24노트(11.25초) → 사다리 추적(레인당 0.42초 × N) → 공개(0.65초)**.
  총 길이 4명 15,455ms · 6명 16,295ms (스냅샷 `totalMs`, 검증 15,000~25,000ms).
- 캔버스: 4~6레인 네온 사다리(레인 세로줄 + 가로대 7~8행), 위쪽 참가자 이름·아래쪽 결과 슬롯, 하단 **히트 라인(TAP)**.
- **떨어지는 네온 비트 링/바**(매 4박 강조 = 노란 링): 히트 라인에 닿을 때 **화면 탭 / 스페이스바 / 터치**.
  판정 `PERFECT ±75ms / GOOD ±150ms / MISS(놓침)` → 콤보·부스트(파티클·레인 플래시·플로터) → **콤보 10·20에서 ‘스페셜 분기’**(골든 비트/골든 러시 연출 + 전용 코드).
- **Web Audio API 신스 비트**: 오실레이터 kick/bass/arp + 노이즈 햇(128BPM 자체 합성, 저작권 0), 카운트인 클릭, 판정음·스페셜 코드, 음소거 토글. iOS는 시작 버튼 제스처에서 AudioContext 해금.
- 사다리 추적 연출: 4~6명 경로를 차례로 네온 트레일로 따라가며 슬롯 공개 → 결과 화면.

### 2-3. 공정성 (252행 보정 채택)
- **결과 = 시작 시 만든 6자리 시드의 순수 랜덤**. 시드 문자셋 `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`(혼동 문자 I·O·0·1 제외), `crypto.getRandomValues`로 생성.
- 시드 해시(`neon-ladder-v1|seed|preset|N|slots`) → mulberry32 → **Fisher–Yates 균등 순열**로 최종 배치를 먼저 뽑고, 그 순열을 **홀짝 전치 정렬(인접 스왑)**로 사다리 행으로 분해(상쇄 왕복 2행을 끼워 7~8행). → 참가자마다 각 항목에 **정확히 1/N 동일 확률**(600시드×N=2·4·6 실측 분포 균등 확인, 모든 배치는 유효한 순열).
- **같은 시드 = 같은 결과**: `?seed=ABC234&p=lunch&n=4&names=…` 링크로 열면 누가 열어도 같은 결과(시드뷰 화면, 티켓 지급 없음) → “▶ 이 시드로 내가 박자 도전!”으로 같은 시드 플레이 가능.
- **박자 콤보 = 연출·카드 등급만**: 정확도 = (PERFECT×2+GOOD)/(24×2), 등급 **S 황금 카드**(정확도 ≥92 & 최고 콤보 ≥20) / A 네온 카드(≥78) / B 스파크 카드(≥55) / C 비트 카드. 결과 항목은 박자와 무관.
- 표현 순화: 잭팟·x5·꽝 없음 → “아쉽·황금 카드·등급” 사용. 고지: **무료 오락용 · 현금/상품/경품/유료 결제 없음 · 확률형 아이템 아님 · 1/N 동일 확률 · 이름은 이 기기에서만(서버 전송 없음)**. ‘90%·IQ 측정’ 과장 카피 없음.

### 2-4. 티켓·광고·공유
- **적립**: 완주 **+1**(하루 3판까지) · 황금 카드(S) **+1** 보너스(하루 1회) — 광고 없이도 적립 → CrazyGames ‘광고 대안 제공’ 요건 유지.
- **차감**: 🔁 한 번 더 뽑기 **−1**(같은 설정·새 시드로 즉시 재시작) · 🎨 스킨 영구 해금 **−1**(확인 모달).
- **보상형 의향**: 지갑 `+` 모달의 “📺 광고 보고 티켓 3장” → `PG.requestRewardAd('ladder')`. own 모드에서는 지급 없이 **의향 클릭만 측정**(‘준비 중’ 안내), portal은 SDK adFinished 성공 시에만 지급(공용 래퍼 그대로).
- **결과 카드 PNG 1080×1350**: 코너 라벨·프리셋 결과·참가자별 `이름 → 결과` 목록(특별 항목 골든 강조)·등급/콤보/정확도(시드뷰는 참가 인원/1/N/순수 랜덤)·시드 배지·고지. 저장(다운로드)·공유(네이티브 공유 시트, 미지원 시 다운로드+문구 복사 폴백)·**같은 시드 링크 복사**.
- 배너: 하우스 배너(own)·포털 빈 슬롯(portal)·숨김(off), 홈·플레이(하단 16px+구분선)·결과 하단 비침해 배치.

### 2-5. 모바일 375px & 오탭 방지
- 캔버스·버튼 `touch-action: manipulation`, 탭 시 **300ms 원형 리플**, 하단 배너 **16px+구분선**, 가로 스크롤 0(홈·플레이·결과 375px 실측), 6레인 375px에서도 슬롯 라벨·이름 표시.
- 카운트인 구간 탭은 판정 무시(오탭 방지), 히트 윈도 GOOD ±150ms의 관대한 판정.

## 3. GA4 이벤트 (`G-958D5B9T8Y`, collect HTTP 204 확인)
| 이벤트 | 파라미터 | 발생 |
|---|---|---|
| `hub_view` | page, ad_mode | 허브 진입 |
| `module_enter` | module='neon_ladder', source='hub' | 허브 ② 카드 클릭 후 이동(세션 표식, 15초 내 1회) |
| `ladder_start` | preset, players, seed, skin, ad_mode, reroll | 판 시작(한 번 더 뽑기 포함) |
| `ladder_beat_hit` | judgement(perfect/good), combo, lane, note | 비트 판정 성공마다 |
| `ladder_complete` | preset, players, grade, grade_name, accuracy, perfect, good, miss, max_combo, seed, tickets | 판 완주 |
| `ticket_earn` | amount, reason(ladder_complete / ladder_golden / free_alt) | 공용 지갑 |
| `ticket_spend` | amount, reason(ladder_reroll / ladder_skin_aurora …) | 공용 지갑 |
| `reward_ad_intent` | ad_mode, purpose='ladder' | 광고 보고 티켓 버튼(own: 의향만) |
| `share` | method(download/copy/native), content(result_card/seed_link), preset | 카드 저장·공유·시드 링크 복사 |
| `ladder_reroll` / `ladder_skin_unlock` / `ladder_seed_view` | preset/seed/skin | 보조 계측 |

- 참가자 이름은 **GA4 요청 본문 어디에도 포함되지 않음**(검증 통과).

## 4. 검증 결과 (Playwright, 2026-12-22)
| 구분 | 결과 | 시각 | 비고 |
|---|---|---|---|
| 로컬 (`127.0.0.1:8796/playground/`) | **145 / 145 통과** · 실패 0 | 01:23:55~01:25:55 | 콘솔 0 · 페이지 에러 0 · GA4 collect 전부 204 |
| 라이브 (`https://stepbystep-sketch.github.io/playground/`) | **145 / 145 통과** · 실패 0 | 01:27:02~01:29:03 | 커밋 `7d677ca` · 콘솔 0 · 페이지 에러 0 · GA4 204 |

주요 검증 항목
- 허브: ② LIVE·`neon-ladder.html` 링크·COMING SOON 제거, ① 뇌정지 1초 컷 LIVE·`brain-snap.html` 무손상, ③ 준비중 유지, “3개 코너 · 2호 오픈!”, 지갑 규칙, `hub_view`, 보상형 의향(purpose=hub), 무료 티켓.
- 진입: `module_enter(neon_ladder, hub)`, 지갑 잔액 승계, 문구 정책(과장·사행성 표현 0, 필수 고지 7종).
- 설정: 프리셋 4종 전환·커피 1/N 표기·커스텀 에디터·인원 2↔6·이름 로컬 저장.
- 공정성: 같은 시드=같은 결과(3회 동일)·다른 시드 변동·순열 유효·등급 규칙(S/S/A/C/C)·`totalMs` 15~25초.
- 플레이(데스크톱 1280): 카운트인 중 탭 무시 + 300ms 리플, 자동 24 PERFECT → 100%·콤보 24·**S 황금 카드**·스페셜 분기 10/20·`ladder_beat_hit` 24(perfect)·`ladder_complete(S)`·티켓 +1·황금 보너스 +1(잔액 3), 결과 목록이 시드 매핑과 일치, 결과 카드 1080×1350(저장 파일도 1080×1350·파일명 `neon-ladder-result-YYYY-MM-DD.png`), 공유(share download) · 시드 링크 복사(share copy).
- 한 번 더 뽑기: `ticket_spend(ladder_reroll)`·새 시드로 플레이 재시작, **스페이스바** 4연속 PERFECT, 그만두기 → 홈·`ladder_complete` 추가 없음.
- 스킨: 오로라 해금 `ticket_spend(ladder_skin_aurora)`·선택 유지, 음소거 토글 on/off.
- 지갑 모달: `reward_ad_intent(purpose=ladder)`(own 지급 없음·‘준비 중’ 안내), 오늘 무료 티켓은 허브에서 받아 ‘이미 받았어요’ 처리.
- 시드뷰: 시드 링크로 새 페이지 → 같은 시드·같은 결과 목록, 티켓 미지급, `ladder_seed_view`, “이 시드로 내가 박자 도전” → 같은 시드로 플레이 시작.
- 모바일 375: 허브→진입, 6명(커피 쏘기) 가로 스크롤 0, `touch-action: manipulation`, 터치 탭 300ms 리플, 배너 16px+구분선, 자동 터치 탭 22 GOOD+2 MISS → 46%·**C 비트 카드**·티켓 +1, 결과 6행(특별 1행 강조)·카드 1080×1350·공유 이벤트.
- GA4 이벤트 9종(hub_view·module_enter·ladder_start·ladder_beat_hit·ladder_complete·ticket_earn·ticket_spend·reward_ad_intent·share) 모두 수집 204, `ladder_beat_hit` perfect·good 둘 다 확인, 이름 유출 0.

산출물: 스크린샷 15장(`pg2_desktop_01~07`, `pg2_desktop_result_card`, `pg2_desktop_seedview_card`, `pg2_mobile_01~05`, `pg2_mobile_result_card`) · 검증 JSON `verify-ladder-local.json` / `verify-ladder-live.json` (공용 Drive 폴더 `187D3x51Fc8bV5EluA6DOrhVwVq895h3S`, 데이터 탭 기록).

## 5. 남는 것 / 다음
- 실기기 오디오·iOS 무음 스위치·터치 지연(±ms)은 실기기 QA 전(헤드리스 검증은 이벤트/판정 로직까지).
- 7일 컷오프(250행): 허브→모듈2 시작률≥50%, 방문≥300, 평균 세션≥2분, 1판 완주율≥50%, 2판+ 재시도≥30%, 카드·시드 공유≥20건, 보상형 의향 클릭≥10% — 모듈별 분리 집계(측정 기준 2026-12-22 01:27 KST~).
- 다음 순서: ③ 6대 카테고리형 홈 전환(공수안 4~6h).
