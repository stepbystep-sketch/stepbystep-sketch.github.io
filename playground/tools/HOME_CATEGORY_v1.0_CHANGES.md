# 놀이터 ③ 6대 카테고리형 홈 전환 v1.0 변경·검증 보고서 (2026-12-22)

## 0. 한 줄 요약
놀이터 허브(`playground/index.html`)를 **3개 코너 카드 홈**에서 **6대 카테고리형 홈**으로 전환했다.
AI 팀 게시판 256·262행에서 합의한 6대 카테고리 — **두뇌·이미지 / 내기·뽑기 / 아케이드 / 2인 대결 / 캐릭터·변환 놀이 / 박자·반응** — 를
메타데이터 배열(`playground/assets/playground-home-data.js`)로 두고, 카테고리 칩 필터·큰 이미지 카드 그리드·LIVE/COMING SOON 배지로
모듈 24개(LIVE 2 + COMING SOON 22)를 한눈에 탐색·진입할 수 있게 했다.

- 커밋: `7a4a8e7` (2026-12-22 01:49:19 KST push)
- 라이브 반영 확인: 2026-12-22 **01:49:56 KST** (`https://stepbystep-sketch.github.io/playground/` — 로컬 `index.html` sha256 앞 16자 `397a59f6e23310f7` = 라이브 동일, `assets/playground-home-data.js`·`assets/home/thumb-*.webp` HTTP 200)
- 검증: **로컬 151/151 · 라이브 151/151 통과**(실패 0·콘솔/페이지 에러 0·가로 스크롤 0·GA4 collect 전부 HTTP 204)
- **동결 준수**: 모듈1 `brain-snap.html`·`brain-levels.js`, 모듈2 `neon-ladder.html`, 공용 `playground-shared.js`·`playground-shared.css`는 **무변경**(HEAD 대비 sha256 동일). 모듈 7일 측정 구간·규칙·카피·티켓 수치 그대로.

## 1. 파일 변경
| 파일 | 변경 |
|---|---|
| `playground/index.html` | **6대 카테고리형 홈으로 전면 개편** — 히어로(LIVE 2 바로가기), 카테고리 칩 필터(전체+6), 카테고리 블록 6개×카드 4장(24), COMING SOON 안내 토스트, 스텝바이스텝 미니 도구함(7), 기존 티켓 지갑·오늘의 뇌정지 1초 컷 위젯·하단 배너·모달·푸터 유지 |
| `playground/assets/playground-home-data.js` | **신규** 홈 메타데이터 — `categories` 6 · `modules` 24(LIVE 2 + COMING SOON 22) · `tools` 7. 모듈 추가는 `modules` 배열에 항목 1개 추가로 끝나는 카드 추가 구조 |
| `playground/assets/home/thumb-*.webp` | **신규 21장**(640×480 WebP, 총 256KB) — COMING SOON 카드용 자체 제작 벡터 일러스트 + Noto Color Emoji. 기존 `thumb-corner1~3.webp` 3장 재사용(뇌정지 1초 컷·네온 비트 사다리 러시·캐릭터·별명·관상 놀이터) → 카드 썸네일 24장 |
| `playground/tools/generate_home_thumbs.py` | **신규** 썸네일 21장 생성 스크립트(HTML/CSS → Chromium 스크린샷 → PIL WebP). 외부 이미지·실존 인물·브랜드 0 |
| `playground/tools/verify_home.py` | **신규** Playwright 전수 검증 스크립트 — 151체크 + GA4 수집·204 검사 |
| `playground/tools/HOME_CATEGORY_v1.0_CHANGES.md` | 이 문서 |
| `index.html` (루트 포털) | 놀이터 카드·히어로·메타 문구를 6대 카테고리·LIVE 2종(뇌정지 1초 컷·네온 비트 사다리 러시)으로 갱신(링크 `playground/` 그대로) |
| `sitemap.xml` | `playground/` lastmod 2026-12-22 갱신 |

무변경 확인(로컬 sha256 16자 = git HEAD): `brain-snap.html` a97a4ed82f7aaef0 · `brain-levels.js` b0a34d2c62c5c787 · `neon-ladder.html` a6f5cd3d273ee197 · `playground-shared.js` 90cfd10509b82afd · `playground-shared.css` 71e6b4ce1d7e5d7a.

## 2. 6대 카테고리형 홈 설계 (게시판 256·262·296행 합의 기준)
### 2-1. 6대 카테고리 (칩 + 블록)
| # | 카테고리 | 아이콘 | 카드 구성 |
|---|---|---|---|
| 1 | **두뇌·이미지** | 🧠 | 뇌정지 1초 컷 **LIVE** + 1픽셀 그림 맞추기 · 1초 착시 감각 테스트 · 3그림 공통 단어 (준비중 3) |
| 2 | **내기·뽑기** | 🎲 | 네온 비트 사다리 러시 **LIVE** + 폭탄 돌리기 타이머 · 운명의 컵 셔플 · 오늘의 행운 미션 뽑기 (준비중 3) |
| 3 | **아케이드** | 🕹️ | **꼬리 절단 스네이크**(다음 공개 1순위) · 그림자 지렁이 · 원탭 중력 반전 러너 · 네온 벽돌 콤보 브레이커 (준비중 4) |
| 4 | **2인 대결** | ⚔️ | **군고구마 vs 찐감자 1:1 배구**(신규 카테고리) · 0.01초 눈치 버튼 · 네온 에어하키 1:1 · 5초 줄다리기 연타 배틀 (준비중 4) |
| 5 | **캐릭터·변환 놀이** | 🎭 | **캐릭터·별명·관상 놀이터**(코너3·무사진) · 전생 동물·사물 변환 · 3초 찰떡 궁합 캐릭터 · 오늘의 기분 몬스터 (준비중 4) |
| 6 | **박자·반응** | 🥁 | 네온 비트 타이밍 컷 · 색깔-글자 스트룹 15초 · 눈감고 10.00초 멈추기 · 반대 화살표 탭 (준비중 4) |

- 모듈 합계 **24 = LIVE 2 + COMING SOON 22**(제미나이 262행 6대 카테고리 후보 24종 중 이미 LIVE인 두뇌·이미지 ①·내기·뽑기 ①을 LIVE 카드로 전환).
- 각 카테고리 머리글에 `LIVE n · 준비중 m` 표시(아케이드·2인 대결·캐릭터·변환·박자·반응은 `LIVE 0 · 준비중 4` → “지금은 준비 중, 곧 공개돼요!” 안내 문구). `전체` 칩·헤드에 `6개 카테고리 · LIVE 2 · 준비중 22`.
- 카드 배지: `LIVE`(점멸 점·그라데이션) / `COMING SOON` + 추가 배지 `다음 공개 1순위`(꼬리 절단 스네이크)·`신규 카테고리`(군고구마 vs 찐감자 배구)·`코너3`(캐릭터·별명·관상 놀이터).
- 코너3 `캐릭터·별명·관상 놀이터`와 3차 모듈 `꼬리 절단 스네이크`가 카테고리 안에서 각각 코너3/다음 공개 1순위 배지로 명확히 구분된다.

### 2-2. 탐색·필터 UX
- **카테고리 칩 7개** (`전체 24` + 6개 카테고리 각 `4`): 클릭/탭 시 해당 카테고리 블록만 표시, 나머지 `.cat-block` 숨김(`aria-pressed` 갱신, `#cat-<id>` 해시 `history.replaceState`, 안내 문구 `#catHint` 갱신).
- **해시 딥링크**: `?` 없이 `#cat-duel` 등으로 열면 해당 카테고리만 표시(추가 `hub_category_select` 발송 없음).
- 데스크톱(≥860px)에서는 필터 바가 상단에 **sticky**(`top:8px`, blur 배경)되어 스크롤 중에도 카테고리 전환이 가능.
- **COMING SOON 카드**: `role="button" tabindex="0"` — 클릭·Enter·Space 시 이동 없이 토스트(“OO — 준비 중인 놀이예요. 지금은 LIVE 코너부터 먼저 즐겨보세요!”) + `hub_module_click(status=soon)` 기록(준비중 항목 수요 측정).
- **LIVE 진입점**: 기존 ID 유지 — `#enterBrain`(→ `brain-snap.html`) · `#enterLadder`(→ `neon-ladder.html`) · 배너 `#bannerHouseLink`(→ `brain-snap.html`, source `hub_banner`). 히어로에 `#heroBrain`·`#heroLadder` 바로가기 2개 추가. 모두 기존 `markModuleEnter(module, source)` 경로(세션 표식 → 모듈 페이지의 `module_enter`) 그대로 사용.
- **스텝바이스텝 미니 도구함**(놀이터 밖 같은 사이트 페이지 7개): 견적뚝딱 · 보기왕 골프 정산기 · 골프·모임 N빵 정산기 · 일본 골프·여행 견적 · 1분 원터치 퍼팅 · 배당·세금 10초 계산기 · 데드라인 디펜스: DAY 0 (기존 `../index.html` 미니 도구 홈 링크·푸터 링크 유지).
- **유지 항목**: 티켓 지갑(`pg_tickets_v1`, `#ticketBalance`·`#rewardAdBtn`·`#freeAltBtn`·`#walletNote` 코너1·코너2 적립/차감 규칙 그대로), `보상형 의향(own)` 로직·모달, `오늘의 뇌정지 1초 컷` 위젯(`#todayStatus`·`매 판 새 문제 랜덤 출제 (38문제)`), 하단 하우스 배너 슬롯(AD_MODE own/portal/off), 푸터 고지.
- 푸터 고지: “무료 오락용 · 유료 결제 없음 · 현금/상품/경품 없음. AI 생성 일러스트가 포함되어 있으며 실제 IQ 측정이 아닌 오락용 콘텐츠입니다. 개인정보 수집·외부 전송·새 가입·결제 없음.”

### 2-3. 반응형·접근성·오탭 방지
- **모바일 375px 2열 카드 그리드**(카드 폭 150~185px 실측) / 데스크톱 1280px 4열(카테고리별 4장이 한 줄).
- 가로 스크롤 0(전체·각 필터·모듈 이동 후 375px 실측), 칩 `min-height 44px`(데스크톱 46px)·히어로 버튼 48px·CTA 42px↑, 칩은 `flex-wrap`으로 줄바꿈(가로 스크롤 없음).
- 모바일 카드 밀도: 카드 태그(chips) 4번째부터 숨김, 제목 15px·본문 11.8px·3줄 클램프, '준비 중 · 누르면 안내' CTA. 추가 배지는 375px에서 `COMING SOON` 아래 줄로 내려 겹침 0.
- 키보드: 칩 button·COMING SOON 카드 Enter/Space 동작, focus-visible 아웃라인. `prefers-reduced-motion`(공용 CSS) 유지.
- 썸네일: `width=640 height=480` 명시(CLS 방지), 첫 화면 LIVE 카드 `eager`·나머지 `lazy`+`decoding=async` → 스크롤 시 24/24 로드 확인.

## 3. GA4 이벤트 (`G-958D5B9T8Y`, collect 전부 HTTP 204)
| 이벤트 | 파라미터 | 발생 |
|---|---|---|
| `hub_view` | page='hub', ad_mode, home_version='1.0', categories=6, live=2, soon=22 | 허브 진입(기존 page·ad_mode 유지 + 홈 구조 파라미터 추가) |
| `hub_category_select` | category('all'|6개 id), source='chip', count, live | 카테고리 칩 클릭(필터) |
| `hub_module_click` | module, category, status='soon', placement='card' | COMING SOON 카드 클릭·키보드 (준비중 수요 측정) |
| `module_enter` | module='brain_snap'|'neon_ladder', source='hub'|'hub_banner' | LIVE 진입(기존 경로 그대로 — 모듈 페이지가 세션 표식으로 전송) |
| `ticket_earn` / `ticket_spend` | amount, reason | 공용 지갑(기존 그대로) |
| `reward_ad_intent` | ad_mode, purpose='hub' | 광고 보고 티켓 3장 버튼(own: 의향만, 지급 0) |

- 검증 실행 중 수집: `hub_view` 2 · `hub_category_select` 9(6개 카테고리 + all, 데스크톱 7 + 모바일 2) · `hub_module_click` 3(soon) · `module_enter` 6(brain_snap/hub ×3, neon_ladder/hub ×2, brain_snap/hub_banner ×1) · `ticket_earn` 1 · `reward_ad_intent` 1. collect 응답 **데스크톱 26건·모바일 10건 전부 204**.
- **설계 메모(계측)**: 페이지 이동 직전(클릭 핸들러 안) 호출한 gtag 이벤트는 gtag.js의 비동기 전송 때문에 내비게이션에 유실되는 것을 실측으로 확인(trackThen `event_callback` 6ms·전송 0건). 그래서 LIVE 진입은 기존처럼 모듈 페이지가 보내는 `module_enter`로만 계측하고(동결 모듈과 동일 경로·source 값 유지 → 모듈1·2 퍼널 비교 가능), 도구함 링크 이동은 착지 페이지(page_view: 견적뚝딱·보기왕은 GA4 보유)로 관측한다. 이동 없는 상호작용(카테고리 칩·COMING SOON 카드)만 허브에서 직접 이벤트를 보낸다.

## 4. 검증 결과 (Playwright, `playground/tools/verify_home.py` — 151체크)
| 구분 | 결과 | 시각(KST) | 비고 |
|---|---|---|---|
| 로컬 (`127.0.0.1:8795/playground/`) | **151 / 151 통과** · 실패 0 | 01:46:55~01:49:09 | 콘솔 0 · 페이지 에러 0 · GA4 204 · 같은 출처 리소스 4xx 0 |
| 라이브 (`https://stepbystep-sketch.github.io/playground/`) | **151 / 151 통과** · 실패 0 | 01:50:00~01:52:16 | 커밋 `7a4a8e7` · 콘솔 0 · 페이지 에러 0 · GA4 204 |

주요 검증 항목
- 구조: 카테고리 6(이름·id 일치)·모듈 24(LIVE 2·COMING SOON 22·카테고리별 4)·도구 7 · 칩 7(전체+6, 라벨·카운트 4/24) · 블록 6 · 카드 24 · LIVE/COMING SOON 배지 수 · 카테고리 머리글 `LIVE 1/0` 표시.
- 카드 식별: `#enterBrain`(brain-snap.html)·`#enterLadder`(neon-ladder.html) LIVE · `#heroBrain`·`#heroLadder` · 꼬리 절단 스네이크(다음 공개 1순위·아케이드) · 군고구마 vs 찐감자 1:1 배구(신규 카테고리·2인 대결) · 캐릭터·별명·관상 놀이터(코너3·캐릭터·변환) · 네온 비트 타이밍 컷(박자·반응).
- 필터: 6개 카테고리 + 전체 각각 클릭 → 해당 블록 1개만 표시·`aria-pressed`·해시 변경·안내 문구·`hub_category_select` 수집·가로 스크롤 0. 해시 딥링크 `#cat-duel` → duel 블록만 표시·추가 이벤트 없음.
- COMING SOON: 클릭(꼬리 절단 스네이크)·키보드 Enter(0.01초 눈치 버튼) → 토스트 표시·이동 없음·`hub_module_click(soon)` 수집. 모바일 탭(군고구마 vs 찐감자 배구) 동일.
- 지갑: 초기 0 · 보상형 의향 `reward_ad_intent(own, hub)`·지급 0·모달 · 오늘의 무료 티켓 +1·`ticket_earn(free_alt)` · 뒤로가기 후 잔액 1 유지 · 모듈 페이지 티켓칩 1 승계.
- 진입: 히어로 → 뇌정지(`module_enter brain_snap/hub`) · 카드 → 사다리(`neon_ladder/hub`) · 카드 → 뇌정지 · 배너 → 뇌정지(`brain_snap/hub_banner`), 각 모듈 페이지 로드·지갑 승계 확인.
- 도구함: 링크 7개·href 전부 일치·견적뚝딱 실제 이동 후 뒤로가기(“견적” 페이지 title 확인).
- 이미지: 카드 썸네일 24/24 로드·640×480·서로 다른 src 24개·외부 URL 0(모바일 375px도 24/24).
- 정책 문구: `90%`·`잭팟`·`꽝`·`x5` 0, 필수 고지 7종(무료 오락용·유료 결제 없음·현금/상품/경품 없음·AI 생성 일러스트·실제 IQ 측정이 아닌·개인정보 수집·외부 전송·매 판 새 문제 랜덤 출제 (38문제)) 노출.
- 모바일 375: 2열 그리드(같은 행 y 일치·다음 카드 줄바꿈·카드 폭 150~185) · 칩 44px↑·히어로 48px · 터치 필터·터치 진입(#enterBrain·#heroLadder) · 카드 태그 3개까지만 표시 · 가로 스크롤 0.

산출물: 스크린샷 8장(로컬·라이브 동일 세트) — `home_desktop_01_all`(전체)+`02_top_viewport`+`03_filter_arcade`+`04_filter_character`, `home_mobile_01_all_full`+`02_top_viewport`+`03_filter_arcade`+`04_soon_toast` · 검증 JSON `verify-home-local.json` / `verify-home-live.json` (공용 Drive 폴더 `187D3x51Fc8bV5EluA6DOrhVwVq895h3S`, 데이터 탭 기록).

## 5. 측정·동결 메모
- 허브는 바뀌었지만 **모듈1·모듈2 페이지·공용 스크립트·티켓 규칙·모듈 카피는 무변경** → 모듈1 3구간(샘플8 / 30문제 / 이미지 탭·랜덤)과 모듈2 7일 컷오프(2026-12-22 01:27 KST~)는 그대로 이어진다.
- `hub_view`·`module_enter`·`ticket_earn`·`ticket_spend`·`reward_ad_intent` 이벤트 이름과 기존 파라미터(page, ad_mode, module, source, amount, reason, purpose)를 그대로 유지해 허브→모듈 퍼널 비교가 가능하다.
- 허브 개편 시점: 2026-12-22 01:49:56 KST(라이브 반영). 허브 CTA·카피 변경에 따른 허브→모듈 전환율 변화는 이 시점 전후로 나눠 보면 된다.

## 6. 측정 후 폴리싱 백로그 (게시판 324·325행 — 모듈2 실물 최종 검수 비차단 2건, 코드 미수정·동결 유지)
1) `neon-ladder.html` 결과 카드 PNG(1080×1350) 하단 URL 텍스트가 내부 카드 라운드 테두리 선과 겹치는 현상
2) `neon-ladder.html` 플레이 화면 상단 칩과 캔버스 하단의 PERFECT·GOOD·MISS 카운트 중복 노출
→ Muse 325행 결정에 따라 측정 중에는 수정하지 않고(모듈2 동결), 모듈2 7일 컷오프 종료 후 폴리싱 차수에서 처리한다. 이번 작업에서는 `neon-ladder.html` 코드를 건드리지 않았다(sha256 HEAD 동일).

## 7. 남는 것 / 다음
- 2인 대결·캐릭터·변환·박자·반응·아케이드는 아직 COMING SOON 카드(클릭 시 안내) — 각 카테고리 1순위 후보(꼬리 절단 스네이크·군고구마 vs 찐감자 배구·캐릭터·별명·관상 놀이터·네온 비트 타이밍 컷)가 다음 모듈 후보.
- 신규 카테고리 모듈이 LIVE로 바뀌면 `playground-home-data.js`의 해당 모듈 `status: 'live'`, `href`, `moduleKey`(+ 이미지)만 갱신하고 `verify_home.py` 기대값(모듈 수·LIVE 수)만 맞추면 된다.
- 카테고리별 썸네일은 자체 제작 벡터+이모지 일러스트 21장(256KB). 추후 제미나이 고품질 썸네일로 교체가 필요하면 같은 경로·640×480 WebP로 덮어쓰면 된다.
- 실기기(iOS Safari)에서의 스크롤·터치 렌더는 미검증(헤드리스 크롬 375px 검증까지).
