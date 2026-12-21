# 보기왕 정산기 섹션 8 「2027 골프 90일 연습·스코어 트래커 (보기왕)」 fake-door — 변경·검증 보고서 (v1.0)

- 일시: 2026-12-22 (KST)
- 대상: `work/github-pages-mini-tools/bogeyking-golf-settlement.html` (1개 파일만 수정)
- 근거: AI 팀 게시판 `대화` 333·334·339행(Muse 339행 「지금 바로 착수·검증·배포 승인」)
- 배포: 커밋 `70b823e` → GitHub Pages 라이브 반영 **2026-12-22 02:57:12 KST** (`Last-Modified: Mon, 21 Dec 2026 17:57:12 GMT`)
- 검증: 로컬 **148/148 PASS** · 라이브 **150/150 PASS** (Playwright, 2026-12-22 02:55:29~02:56:35 / 02:57:28~02:58:35 KST)

---

## 1. 배포·측정 기준

| 항목 | 값 |
|---|---|
| 배포 커밋 | `70b823e` (push 2026-12-22 02:56:50 KST, 부모 `37655d5`) |
| 라이브 반영 (KST) | **2026-12-22 02:57:12 KST** (`Last-Modified` 헤더, `curl -sI` 확인) |
| 라이브 URL | https://stepbystep-sketch.github.io/bogeyking-golf-settlement.html (HTTP 200) |
| 무결성 | 로컬 `bogeyking-golf-settlement.html` sha256 앞16자 `14a3c879905e163d` = 라이브 HTML sha256 동일 (`verify-tracker-live.json` `live_html_matches_local_sha256: true`) |
| 측정 시작점 | 위 라이브 반영 시각(2026-12-22 02:57:12 KST)을 배포·노출 시작 기록으로 남긴다 |
| 판정 구간 | **12/26~1/15 클릭(`tracker_card_click`)만 판정에 사용** — **12/25 이전 사전 노출(impression)은 판정 제외** |

### 판정 지표 (Muse 332·334·339행 기준 그대로)

- **주 판정**: `tracker_card_click ÷ page_view(/bogeyking-golf-settlement.html)` → **3% 이상 또는 클릭 20건 이상** (12/26~1/15 KST 클릭만)
- 보조 ①: `tracker_card_impression ÷ page_view` (카드 도달률)
- 보조 ②: `tracker_card_click ÷ tracker_card_impression` (노출 CTR)
- 보조 ③: `tracker_card_waitlist_click ÷ tracker_card_click` (사전 신청 전환)
- 표본이 작으면 3%가 클릭 1~2건에 걸리므로 절대 기준(클릭 20건 이상)과 함께 읽고, 표본 부족 시 조기 결론 금지.
- 보기왕 정산기 7일 컷오프(12/21 11:28 시작 → 12/28경 종료)와 겹치는 구간은 기존 지표 정의 그대로 읽되, 하단 카드 1개 추가로 정산기 체류·스크롤 동선에 영향이 있을 수 있음을 명시한다(기존 마크업·이벤트·카피는 무변경).

---

## 2. 구현 내용 (변경 파일 1개: `bogeyking-golf-settlement.html`)

### 2-1. 위치 및 카드 (섹션 8, 1개만)

- `<main>` 안 섹션 7 `#winterCta`(🧤 겨울 라운딩 방한템) **바로 아래**, `details#rulesNote` **바로 위**에 `section#trackerCard.card.tracker-card` 1개만 추가(복수 배치 0).
- 제목: `📅 2027 골프 90일 연습·스코어 트래커 (보기왕)` (기존 섹션과 같은 `num` 번호 `8` 포함)
- 배지: `곧 출시 · 사전 수요조사`
- 문구: `"겨울 실내 연습·스크린골프 기록부터 90일 동안 연습·스코어 변화를 쌓는 보기왕 트래커 — 곧 출시 준비 중이에요. 관심만 알려주세요(결제·개인정보 없음)."`
- 버튼: `관심 등록·미리보기 (곧 출시 · 결제 없음)` (`#trackerOpenBtn`)
- 카드 내부 폼 컨트롤 0(버튼 1개뿐).

### 2-2. 모달 (`#trackerModal` — 기존 Pro fake-door 패턴, 사전 수요조사 전용)

- 배지 `🚧 곧 출시 · 사전 수요조사` · 제목 `2027 골프 90일 연습·스코어 트래커 (보기왕)`
- 기능 예시 **3줄**: ①90일 연습 캘린더 ②스코어 변화 그래프 ③연습 스트릭·보기왕 배지
- 가격은 **가설 표기**: `가격 가설: 월 2,900원~4,900원 구독 또는 1회 19,000원대 평생 이용 — 출시 전 가설이며 실제 결제는 없어요.`
- 버튼 `사전 신청하기(곧 출시) · 결제 없음` (`#trackerWaitlistBtn`) → 안내 문구 노출 + 토스트 `관심 등록에 반영됐어요 · 실제 결제는 아직 없어요`
- **입력칸 0개** (`input`·`textarea`·`select` 0), 결제·개인정보 수집 0.
- 닫기: ✕ 버튼 / 배경 클릭 / ESC 모두 동작(검증 완료). 열림·닫힘은 기존 Pro 모달과 독립.

### 2-3. GA4(`G-958D5B9T8Y`) 분리 계측

- `EVENT_NAMES`에 4종 **추가만** 함(기존 10종 순서·이름 유지, 총 14종):
  `tracker_card_impression`, `tracker_card_click`, `tracker_card_modal_open`, `tracker_card_waitlist_click`
- 파라미터는 `placement: 'settlement_bottom'` **고정 1개**(비식별) — `trackEvent()` → `sanitizeParams()` 통과. 참가자명·금액·모임명 등 입력값 무전송.
- **노출(impression)**: 카드가 뷰포트에 **50% 이상 보인 첫 순간 1회만** 전송.
  - `IntersectionObserver` threshold `[0, 0.25, 0.5, 0.75, 1]` → `intersectionRatio >= 0.5`에서 전송 후 `unobserve`/`disconnect`.
  - 미지원 시 `scroll`/`resize` + `getBoundingClientRect()` 폴백.
  - 로드당 1회 중복 방지 플래그(`trackerImpressionSent`). 페이지 로드 직후 카드가 이미 50% 이상 보이면 즉시 1회 전송.
- **클릭 흐름**: 카드 버튼 클릭 → `tracker_card_click` → 모달 열림(`tracker_card_modal_open`) → `사전 신청하기(곧 출시) · 결제 없음` → `tracker_card_waitlist_click`.
- 기존 10종(`golf_settle_calc`, `card_download`, `kakao_copy`, `coupang_cta_click`, `card_share`, `round_save`, `season_view`, `share_card`, `pro_modal_open`, `pro_waitlist_click`) 정의·카운트·전송 경로는 변경 없음.
- 검증용 훅 `window.__bogeykingSettle`에 `openTrackerModal` / `closeTrackerModal` / `isTrackerImpressionSent()` / `TRACKER_PLACEMENT`만 추가(기존 훅 유지).
- head의 GA4 연결 주석에 신규 4종·placement 문구만 추가(동작 무관).

### 2-4. 동결·격리 준수

| 항목 | 결과 |
|---|---|
| `playground/` 추적 파일 전체 | **91개 전부 기준 커밋 `37655d5`과 바이트 동일 (변경 0)** |
| 동결 핵심 5파일 (`brain-snap.html`, `brain-levels.js`, `neon-ladder.html`, `playground-shared.js`, `playground-shared.css`) | sha256 동일 |
| 추가 확인 (`tail-cut-snake.html`, `playground/index.html`, `playground-home-data.js`) | sha256 동일 |
| 기존 섹션 1~7 마크업·카피 | `37655d5`의 `<main>` 시작~`#rulesNote` 직전 원문이 현재 HTML에 **그대로 1회** 존재(무변경) |
| 기존 Pro fake-door 모달 | `37655d5` 원문 그대로 1회 존재(무변경) |
| 기존 GA4 이벤트 10종 | `EVENT_NAMES` 앞 10개 순서·이름 동일, UI 경유 10종 전부 204 수집 |

---

## 3. 검증 결과 (Playwright, 헤드리스 Chromium)

| 구분 | 로컬 (127.0.0.1) | 라이브 (GitHub Pages) |
|---|---|---|
| 스크립트 | `verify_tracker_fakedoor.py` | 동일 (TR_BASE_URL 지정) |
| 시각 (KST) | 02:55:29~02:56:35 | 02:57:28~02:58:35 |
| 결과 | **148/148 PASS** (실패 0) | **150/150 PASS** (실패 0) |
| 라이브 전용 2체크 | — | `live_http_200` · `live_html_matches_local_sha256` PASS |
| 콘솔·페이지 에러 / 같은 출처 4xx | 0 / 0 | 0 / 0 |
| 가로 스크롤 (1280 / 375) | 0 | 0 |

### 3-1. 트래커 fake-door

- 위치·개수: 섹션 7 바로 아래 → 섹션 8 `#trackerCard` 1개 → `#rulesNote` 순서, `.tracker-card` 1개, `#trackerModal` 1개.
- 카드 카피 4항목(제목·배지·문구·버튼) 정확 일치, 카드 입력칸 0·버튼 1개.
- 노출: 스크롤 전 `tracker_card_impression` 0 · 플래그 false → 카드 50% 노출 시 1회 전송·플래그 true → 화면 밖으로 나갔다 다시 노출해도 **1회 유지**(중복 0). 데스크톱·모바일·폴백 페이지 각각 정확히 1회.
- IntersectionObserver 미지원 폴백: `window.IntersectionObserver = undefined` 상태에서 scroll 이벤트로 1회 노출, 재노출 중복 0.
- 모달: 열림·제목·배지·기능 3줄·가격 가설·사전 신청 버튼 문구·입력칸 0·안내 문구/토스트·닫기(✕/ESC/배경) 모두 PASS. 모바일 375에서 모달 패널이 뷰포트 안에 들어오고 가로 스크롤 0.
- 클릭 흐름: `tracker_card_click` → `tracker_card_modal_open` → `tracker_card_waitlist_click` 순서 PASS(데스크톱·모바일).

### 3-2. GA4 수집 (collect 가로채기, HTTP 204)

| 이벤트 | 수집 수(합계) | 상태 | 파라미터 |
|---|---|---|---|
| `tracker_card_impression` | 3 (desktop_tracker 1 · mobile_tracker 1 · fallback 1) | 전부 **204** | `placement=settlement_bottom` |
| `tracker_card_click` | 2 (desktop 1 · mobile 1) | 전부 **204** | `placement=settlement_bottom` |
| `tracker_card_modal_open` | 2 (desktop 1 · mobile 1) | 전부 **204** | `placement=settlement_bottom` |
| `tracker_card_waitlist_click` | 2 (desktop 1 · mobile 1) | 전부 **204** | `placement=settlement_bottom` |
| 기존 10종 | `golf_settle_calc` 2 · `kakao_copy` 2 · `round_save` 2 · `season_view` 2 · `pro_modal_open` 2 · `pro_waitlist_click` 2 · `card_download` 2 · `share_card` 4 · `card_share` 2 · `coupang_cta_click` 2 | 전부 200/204 | 기존 그대로 |

- 트래커 이벤트 파라미터는 **모든 레코드가 `placement` 1개뿐**(키 위반 0, 값 ASCII 안전).
- **입력값 유출 0**: 온보딩 이름 `유출방지테스트` · 모임명 `비밀모임명` · 지출명 `비밀지출품목` · 금액 `987654`를 입력한 상태에서 모든 collect 요청 원문·URL 디코드 문자열을 검사 → 센티널 4종 미검출.
- gtag.js 배치 지연(~5초) 때문에 검증 스크립트는 DOM 확인 후 이벤트 수집을 최대 12~16초 폴링한다. (참고: GA4 대시보드 반영은 통상 24~48시간 지연)

### 3-3. 기존 정산기 기능 회귀 0 (데스크톱 1280 + 모바일 375 각각 수행)

- 온보딩 `1클릭 샘플 라운드 체험` → 결과 표시 · 실비 총 지출/1인당 평균 채움 · 참가자 행 4개 이상 · 모아서 보내기/카톡 문구 생성 · `golf_settle_calc` 이벤트 → PASS
- 카톡 복사(`kakao_copy`) · 라운드 저장(`round_save`·최근 라운드 목록) · 시즌 탭(`season_view`) → PASS
- Pro fake-door: 모달 열림(`pro_modal_open`) · 입력칸 0 · 사전 신청(`pro_waitlist_click`) · 안내 노출 · 닫기 → PASS
- 정산 카드 PNG 저장(`card_download`·`share_card method=download`, 다운로드 파일 생성) · 공유 시트(`card_share`, `share_card method=share`) · 쿠팡 CTA(`coupang_cta_click`) → PASS
- 결과/전체 상태 가로 스크롤 0 → PASS

### 3-4. 스크린샷 (라이브 실물, 10장)

- 데스크톱: `tracker_desktop_01_card.png`(섹션 7·8), `tracker_desktop_02_card_element.png`(카드 요소), `tracker_desktop_modal.png`, `tracker_desktop_modal_panel.png`, `tracker_desktop_waitlist.png`(사전 신청 후 안내+토스트)
- 모바일 375: `tracker_mobile_01_card.png`, `tracker_mobile_02_card_element.png`, `tracker_mobile_modal.png`, `tracker_mobile_modal_panel.png`, `tracker_mobile_waitlist.png`

---

## 4. 산출물 (공용 Drive `187D3x51Fc8bV5EluA6DOrhVwVq895h3S`)

| 파일 | Drive 링크 |
|---|---|
| 보고서 (본 문서) | (Google Doc으로 업로드, `데이터` 탭 링크 참조) |
| `verify-tracker-local.json` (로컬 148/148) | https://drive.google.com/file/d/1DjAymn0CcExzpoqo5_pvhb0O7qJRYlaU/view (18,806 B) |
| `verify-tracker-live.json` (라이브 150/150) | https://drive.google.com/file/d/1qs2zM6A0gVscBTNnvd0zLVwp_BXWQzS7/view (19,057 B) |
| `tracker_desktop_01_card.png` | https://drive.google.com/file/d/1ZDpd4wVdRyrz17WScDsG4YG4YpE7h_aH/view |
| `tracker_desktop_02_card_element.png` | https://drive.google.com/file/d/1GMhtBDChKx_B8IideLXjGPBelZNbN7UG/view |
| `tracker_desktop_modal.png` | https://drive.google.com/file/d/1UAUWwqbwUKAFp0CtnBuVVKkhj_MByNZ6/view |
| `tracker_desktop_modal_panel.png` | https://drive.google.com/file/d/1IChN6FzyUaX6jtq0NAH8mgdPL6gF1U7R/view |
| `tracker_desktop_waitlist.png` | https://drive.google.com/file/d/1g_a4CVVHopzMUrdoC7T_oFyTVdzkKksl/view |
| `tracker_mobile_01_card.png` | https://drive.google.com/file/d/1qYc6P03pqdJmQNkjsW8Ux0j6_Q6aJnjA/view |
| `tracker_mobile_02_card_element.png` | https://drive.google.com/file/d/1v2whqGFFbMUYy7yCvpWBJk1EWnvFzFfm/view |
| `tracker_mobile_modal.png` | https://drive.google.com/file/d/1hvAMjyAuLSDvxbHYwIfX5aTFwabVqL_5/view |
| `tracker_mobile_modal_panel.png` | https://drive.google.com/file/d/1DJQ7S2F6WxM8DMJN-stlDkza9m4NH-lK/view |
| `tracker_mobile_waitlist.png` | https://drive.google.com/file/d/18pWtcaavPSmYC6VaT5STW82bOQ7BhV4V/view |

- 로컬 사본: `work/github-pages-mini-tools/screenshots/tracker-fakedoor-live/` (로컬 검증분은 `tracker-fakedoor-local/`).
- 소스/검증 스크립트: `work/github-pages-mini-tools/verify_tracker_fakedoor.py` (커밋 `70b823e`), `verify-tracker-local.json`·`verify-tracker-live.json` (작업 트리 산출물).

### 재현

```
cd work/github-pages-mini-tools
LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_tracker_fakedoor.py
TR_BASE_URL=https://stepbystep-sketch.github.io/bogeyking-golf-settlement.html TR_TAG=live \
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_tracker_fakedoor.py
```

---

## 5. 경계·미검증·백로그

- **실기기 모바일 Safari** 스크롤·터치 렌더는 미검증(헤드리스 Chromium 375px까지). iOS 실기기 QA는 별도.
- GA4 대시보드 실시간 반영은 확인하지 않았고, 검증은 `collect` 요청 가로채기 + HTTP 204 응답 기준이다.
- 결제·가입·개인정보 입력 0: 모달에 입력칸 자체가 없다(정적 마크업 + 런타임 DOM 모두 0). 실제 `사전 신청` 저장·알림 기능은 없고 클릭 의향만 익명 집계한다.
- 기존 정산기 7일 컷오프(12/21 11:28~12/28경)와 측정 기간이 겹친다. 기존 섹션 1~7·Pro 퍼널·이벤트 정의는 건드리지 않았고 하단에 카드 1개만 추가했으나, 스크롤 거리 증가로 기존 지표에 완전 0 영향은 아님을 명시한다.
- 향후 튜닝(가격 가설 변경·카드 카피 변경·이벤트 파라미터 확장)은 측정 구간을 가르므로 동결 유지, 사실 정정만 예외.
- 롤백이 필요하면 `git revert 70b823e`(측정 시작 전) — 이 보고서 커밋은 문서·검증 파일만이라 되돌릴 필요 없음.
