# 놀이터 캐릭터·변환 놀이 「보기왕 새해 덕담 카드 메이커 (Newyear Card)」 v1.0.0 변경·검증 보고서 (2026-12-23)

## 0. 한 줄 요약
AI 팀 합의(`대화` 628~629행)에 따라 **「보기왕 새해 덕담 카드 메이커」(`playground/newyear-card.html`)**를 명세 v1.1(`데이터` 346행) 그대로 제작·검증·배포했다.
4대상(골프·동반자 / 가족·어른 / 직장·동료 / 친구·유머) × 3종 = **2027 새해 덕담 12종** × 기존 보기왕 원화 6표정(새 작화 0장) × 배경 테마 4종, **운빨 덕담 랜덤 룰렛**(0.6초 회전 · Web Audio 합성 팡파르 · 폭죽 파티클 · 희귀 등급 S/A/B 15/35/50%), **3D 호일 틸트 카드 미리보기**(마우스·자이로·prefers-reduced-motion 정적), **1080×1350 카드 PNG**(72px 안전여백 · 문구 54~60px Bold `keep-all` · 발신자 `From.` 36px Medium · 하단 CTA 34px Bold 2줄 `y=1170~1278` 테두리 겹침 0 · 대비 ≥4.5:1), **100% 무제한 무료**(티켓·결제·가입·실사진·개인정보 0), `adMode='own'` 하우스 배너, 저장·공유 후 크로스 프로모션 2종 + 굿즈 fake-door(`ny_goods_intent` · 입력칸 0), GA4 12종을 담았다.

- **배포**: 커밋 `7956ac5` (2026-12-23 11:31 KST 커밋·push) → **라이브 반영 2026-12-23 11:31:51 KST** (`last-modified: Wed, 23 Dec 2026 02:31:51 GMT` · content-length 79,342) · **라이브=로컬 sha256 앞16 `d47cb04fb2073093` 일치** · https://stepbystep-sketch.github.io/playground/newyear-card.html
- **로컬 검증: 475 / 475 PASS** (2026-12-23 11:33:46~11:34:55 KST) · **라이브 검증: 463 / 463 PASS** (2026-12-23 11:35:00~11:36:09 KST, 로컬 전용 동결 5 + 에셋 7체크 제외) — 콘솔 에러 0 · 페이지 에러 0 · 같은 출처 4xx 0 · GA4 `/collect` 전부 204
- **7일 측정 기준선 제안**: 시즌 모듈 신규 배포 시각 **2026-12-23 11:31 KST ~ 2026-12-30 11:31 KST** (시즌 특집 권장 판정창 2026-12-26 ~ 2027-01-01, 필요 시 12-26 00:00 구간을 분리 집계)
- **필수 증빙**: 라이브 375px 스크린샷 `/workspace/downloads/newyear-card-375px.png` (750×1624 = 375×812 @2x · 4단계 미리보기에서 S등급 룰렛 결과 카드·저장/공유 버튼 확인) · 카드 샘플 PNG `screenshots/playground-newyear-card-live/ny_card_sample_*.png` 6장 + `ny_card_sample_nickname_ny-01.png` 눈 검수 완료
- **AI 팀 게시판 `대화` 탭 회신**: 아래 5줄 요지로 회신 (이 보고서 커밋 직후)

## 1. 변경 파일
| 파일 | 변경 |
|---|---|
| `playground/newyear-card.html` | **신규** (1,383줄) — 단일 HTML·바닐라 JS. 4단계 루프(대상 → 문구 → 표정·테마·별명 → 미리보기/저장/공유), 룰렛, 3D 호일 틸트, Canvas 1080×1350 드로잉, Web Audio 합성, 폭죽 파티클, fake-door 모달, GA4 12종, AdSense head·`/privacy.html`·`adMode='own'` 하우스 배너, 검증용 `window.__newyearCardDebug` |
| `playground/assets/newyear/expr-{confident_thumb,happy_bogey,sparkle_fight,polite_bow,warm_heart,cheeky_grin}.webp` | **신규 6장** (640×640 RGBA 투명 WebP, 38~46KB) — **기존 보기왕 OGQ v2 24종 원화 재활용**(새 작화 0장). 하단 캡션 밴드만 잘라 캐릭터만 정규화 |
| `playground/assets/home/thumb-newyear-card.webp` | **신규** — 허브 카드 썸네일 640×480 WebP (31.9KB · 보기왕 2표정 + `2027 NEW YEAR` 자체 HTML 렌더) |
| `playground/assets/playground-home-data.js` | `캐릭터·변환 놀이` 카테고리 **맨 앞**에 `newyear-card` **LIVE** 모듈 추가(+10줄) — hook·chips 4종·alt·`href: 'newyear-card.html'`·`moduleKey: 'newyear_card'`·cta `지금 덕담 카드 만들기 →`. 기존 준비중 4장 유지 |
| `sitemap.xml` | `playground/newyear-card.html` 추가(lastmod 2026-12-23, priority 0.8) |
| `playground/tools/verify_newyear_card.py` | **신규** 검증 스크립트(Playwright, 로컬 서버 8796 · `PG_BASE_URL`/`PG_TAG` 라이브 지원 · 475 체크) |
| `playground/tools/build_newyear_assets.py` | **신규** 표정 자산 빌드 스크립트(OGQ v2 01/03/07/08/13/23 → 캡션 제외 크롭 → 640×640 WebP) |
| `playground/tools/NEWYEAR_CARD_v1.0_CHANGES.md` | 이 문서 |
| **무변경(병렬 Auth 충돌 0)** | `playground/index.html` · `playground/classic-snake.html` · `playground/tail-cut-snake.html` · `playground/neon-ladder.html` · `playground/stopwatch-5s.html` · `privacy.html` · `playground/assets/playground-auth.js`(Auth 작업분) 일절 건드리지 않음 · 동결 공용 자산 5/5 HEAD와 바이트 동일 (`brain-snap.html`·`brain-levels.js`·`playground-shared.js`·`playground-shared.css`·`ads.txt`) — 허브 연동은 `playground-home-data.js` + `sitemap.xml` 최소 수정만 |

## 2. 명세 v1.1 → 구현 매핑

### 2-1. 2027 덕담 12종 × 표정 6종 × 테마 4종 (표 문구·매핑 100% 일치)
| ID | 대상 | 문구 | 기본 표정 | 기본 테마 | 등급 |
|---|---|---|---|---|---|
| ny-01 | 골프·동반자 | 2027년엔 OB 없이 페어웨이만! 올해 라운드도 잘 부탁해요 ⛳ | confident_thumb | emerald_gold | A |
| ny-02 | 골프·동반자 | 보기만 해도 대성공! 타수는 줄고 웃음은 늘어나는 한 해 되세요 😄 | happy_bogey | sunrise_orange | B |
| ny-03 | 골프·동반자 | 올해는 90타 탈출·버디 풍년! 지갑은 지키고 스코어만 낮추자 🏌️ | sparkle_fight | neon_mint | S |
| ny-04 | 가족·어른 | 2027년 새해, 건강이 최고입니다! 늘 웃음 가득한 한 해 보내세요 🌅 | polite_bow | hanji_gold | B |
| ny-05 | 가족·어른 | 올 한 해 고생 많으셨어요! 내년엔 바라는 일 다 술술 풀리길 응원합니다 🍀 | warm_heart | sunrise_orange | A |
| ny-06 | 가족·어른 | 복은 가득, 걱정은 제로! 온 가족이 평안하고 행복한 2027년 되세요 🧧 | polite_bow | hanji_gold | S |
| ny-07 | 직장·동료 | 2027년엔 칼퇴·연봉 상승·건강 3박자 다 잡으시길 응원합니다! 💼 | confident_thumb | neon_mint | B |
| ny-08 | 직장·동료 | 올해도 함께해서 든든했습니다. 새해엔 더 좋은 일만 가득하세요 ✨ | warm_heart | emerald_gold | A |
| ny-09 | 직장·동료 | 야근은 멀리, 보너스는 가까이! 2027년 꽃길만 걸으세요 🚀 | sparkle_fight | neon_mint | S |
| ny-10 | 친구·유머 | 2027년엔 다이어트도, 저축도, 갓생도… 일단 새해 복부터 챙기자! 🎊 | cheeky_grin | neon_mint | S |
| ny-11 | 친구·유머 | 내년에도 내 편 들어줄 거지? 2027년 우리 둘 다 대박 나자! 🔥 | warm_heart | sunrise_orange | A |
| ny-12 | 친구·유머 | 아무 일 없어도 행복한 게 최고! 올해도 무사히, 유쾌하게 가보자고 🥳 | happy_bogey | sunrise_orange | B |

- **표정 6종 = 기존 OGQ v2 24종 원화 재활용**(신규 외주·AI 신작 0): `confident_thumb`←01 굿샷!(엄지척) · `happy_bogey`←03 나이스파(해맑은 웃음) · `cheeky_grin`←07 ㅋㅋㅋ · `warm_heart`←08 감사합니다!(하트) · `sparkle_fight`←13 버디!(별눈) · `polite_bow`←23 수고하셨습니다!(두 손 모아 인사). 하단 캡션 밴드는 잘라내고 캐릭터만 640×640 투명 WebP로 정규화(23번은 손과 캡션이 붙어 있어 519행에서 절단 — 손 온전).
- **테마 4종**: `emerald_gold` 에메랄드 필드 골드 / `sunrise_orange` 새해 일출 오렌지 / `hanji_gold` 전통 한지 골드(밝은 한지 배경·먹빛 본문·짙은 갈색 CTA 패널) / `neon_mint` 네온 민트 파티.
- **등급**: 문구마다 4대상 각 1개씩 S·A·B 배정(S = ny-03·ny-06·ny-09·ny-10 / A = ny-01·ny-05·ny-08·ny-11 / B = ny-02·ny-04·ny-07·ny-12). 룰렛은 등급을 먼저 뽑고(S 15% · A 35% · B 50%) 그 등급 풀에서 균등 추첨.

### 2-2. 운빨 덕담 랜덤 룰렛 🎰
- 원탭 → **0.6초** 동안 릴 텍스트가 55ms 간격으로 다른 덕담을 스크롤(`.spinning` 흐림·상하 슬라이드), 55ms마다 상승 틱음 → 정지 시 `.landed` 팝·최종 문구 고정·문구/표정/테마/대상 탭 자동 선택.
- **희귀 등급 배지**: `#gradeBadge[data-grade=S|A|B]` (S 골드 그라데이션 + 글로우 / A 민트 / B 퍼플) + 등급 카피 + `#reelGradeHint` "S등급 결과!".
- **Web Audio 합성(외부 파일 0)**: 스핀 시작 스우시, 회전 틱, 등급별 팡파르(S 6음 아르페지오+고음 3연타+노이즈 / A 4음 / B 3음), 저장 차임, UI 팝. 헤더 🔊/🔇 음소거 토글(`aria-pressed`·`AudioContext` 마스터 게인 0). 첫 제스처 전에는 AudioContext를 만들지 않음.
- **폭죽 Canvas 파티클(`#fxCanvas`)**: 카드 미리보기 위 오버레이. S 2웨이브 150개 / A 76개 / B 46개, 테마 색상·원·사각·별 모양·중력·감쇠. `prefers-reduced-motion`에서는 생성 0.
- **등급 분포 실측**(1,200회): 라이브 S 189(15.75%) · A 402(33.5%) · B 609(50.75%) — 풀 무결성(등급↔문구 12/12) 통과.

### 2-3. 3D 호일 틸트 카드 미리보기
- `.preview-stage`(perspective 1200px) → `.card-tilt`(rotateX ±10° · rotateY ±12°) → `#cardCanvas`(1080×1350) + `.foil`(radial 하이라이트가 `--mx/--my`를 따라 이동하는 무지개 호일, `mix-blend-mode: screen`).
- **마우스 pointermove**: 스테이지 상대 좌표로 기울기·호일 위치 갱신, pointerleave 시 0°·기본 위치 리셋.
- **자이로 deviceorientation**: gamma ±30 / beta(45±30) → 기울기. iOS처럼 권한 요구 환경에서도 이벤트 미지원 시 조용히 무시.
- **prefers-reduced-motion: reduce**: CSS `.card-tilt{transform:none !important}` + JS `REDUCED` 플래그로 틸트·폭죽·릴 애니메이션 정적 전환(룰렛·저장·공유는 그대로 동작).

### 2-4. 1080×1350 (4:5) 공유 카드 PNG — 좌표·겹침 0
- **프레임**: 바깥 라운드 스트로크 `roundRect(36,36,1008,1278, r56)` 7px(외곽 32.5px) + 내곽 헤어라인 `roundRect(48,48,984,1254, r46)` 2px. 모든 콘텐츠는 **상하좌우 72px 안전영역** 안에만 배치 → 테두리 스트로크 내곽(39.5~1040.5 / 39.5~1310.5)과 CTA 라인 박스 실간격 **최소 41.5px**.
- **상단 캡슐**(y=72~140): `2027 NEW YEAR · 보기왕 덕담 카드` 32px Bold, 반투명 라운드 캡슐(r34·테두리 2.5px).
- **캐릭터 영역**(x=290, y=178, 500×500): 원형 스포트라이트·점선/실선 링(248·266px)·스파클 10점·소프트 그림자·문구+테마 시드 배경 파티클 64점.
- **덕담 본문**(y=730~1030): 54~60px Bold, 줄간격 정확히 ×1.38, 공백 토큰 `wrapTokens`(단어 중간 줄바꿈 0 = `word-break: keep-all` 상당), 최대 3줄, 줄 끝 고아 이모지 방지(ny-05는 56px로 자동 축소해 2줄). 12문구 전수: **11종 60px·ny-05 56px, 전부 2줄**, 블록 822.2~987.8(별명 없음 기준).
- **발신자 정보**(y=1050~1120): 별명 입력 시에만 `From. [별명]` 36px Medium(중심 y=1088 · 박스 1066~1110) · 미입력·공백만 입력 시 미표시. 별명 유무에 따라 덕담 블록 중심 905 → 872로 33px 자동 이동해 아래 여백 균형 보정.
- **하단 CTA 안전영역**(x=72, y=1170, w=936, h=108, r30): `나도 3초 만에 덕담 카드 만들기 ▶` / `stepbystep-sketch.github.io/playground` **34px Bold 2줄**(줄간 45px, 중심 y=1224, 박스 1179~1269)을 패널 안에 독립 배치. 대비 실측 **16.75 / 10.33 / 10.24 / 17.88:1**(테마 순) — 4.5:1 이상.
- **다운로드 파일명**: `bogeyking-2027-card-{phraseId}.png` (실물 PNG 1080×1350 · 1.42~1.65MB 확인)
- **공유**: `navigator.share`(PNG 파일 첨부) 우선 → 미지원 시 PNG 다운로드 + 문구·URL 클립보드 복사 폴백. 공유 문구 `[보기왕 2027 새해 덕담 카드] 3초 만에 나만의 보기왕 새해 카드 만들기 🌅` + `https://stepbystep-sketch.github.io/playground/newyear-card.html?utm_source=card&utm_medium=share&utm_campaign=ny2027`.
- **또한**: 카드 외곽 배경 테마 밖 페이지 UI도 375px·1280px 가로 스크롤 0, `body`·주요 텍스트 `word-break: keep-all`.

### 2-5. 별명 프라이버시 (Canvas 전용)
- `#nickInput` `maxlength=10` · `autocomplete=off` — 11자 입력해도 10자로 절단, `0 / 10` 카운터, 공백만 입력 시 미표시.
- **어디에도 전송·저장하지 않음**: 별명을 `ZZNICK9876`으로 채운 상태에서 저장(다운로드) 이벤트를 발생시켜 확인 — 모든 GA4 이벤트 params/props와 전 HTTP 요청(URL·POST 본문), `localStorage`·`sessionStorage`, 페이지 URL에 `ZZNICK` **0건**. GA4에는 `ny_card_download.nickname_used` 0/1 불린 플래그만 존재(텍스트 파라미터 없음).

### 2-6. 100% 무제한 무료 · 안전 동선 · fake-door · 정책
- 티켓 지갑·차감·판 수 제한·광고 강제 0, 결제/가입/로그인 UI 0, 실사진 0, 개인정보 직접 수집 0. 히어로·규칙·미리보기·푸터에 `100% 무제한 무료 · 생성 횟수 제한 없음 · 티켓·결제·가입 없음`, `실사진 수집 없음 · 개인정보 직접 수집 없음 · Canvas 렌더링에만` 명시.
- `<head>` AdSense 스니펫 `ca-pub-3391503365418430` · 푸터 `../privacy.html` · `adMode='own'` 하우스 배너(`#bannerSlot`, portal/off 모드 분기 유지) · footer에 `보기왕 이모티콘 원화 재활용(AI 생성 일부 포함)` 고지.
- **저장·공유 완료 후 자연 노출(`#afterZone`)**: 처음엔 `hidden`, 다운로드/공유 성공 또는 별명 저장 성공 시 표시.
  - 크로스 프로모션 2종: `#promoPinball` → `neon-ladder.html` (네온 핀볼 드롭 v1.2), `#promoSnake` → `tail-cut-snake.html` (3D 아기 뱀 v2.1). 클릭 시 `ny_playground_click{target_game}`.
  - **보기왕 굿즈 의향 fake-door**: 카피 `이 보기왕 표정으로 머그·스티커가 나온다면?` → `#goodsBtn` 클릭 시 `ny_goods_intent{expr_id, theme_id, phrase_id}` 전송 후 모달 `🧦 2027 출시 준비 중! 관심 눌러주셔서 감사합니다.` 표시. **입력칸(input/textarea/select) 0**, 닫기 버튼·배경 클릭·Esc 닫힘.

### 2-7. GA4 이벤트 12종 (G-958D5B9T8Y, 공용 `playground-shared.js`)
- `module_enter{module:'newyear_card', source:'hub'}` (허브 카드 클릭 시 sessionStorage 표식 → 진입 15초 내 1회)
- `ny_card_view{source, ad_mode}` · `ny_phrase_select{phrase_id, category, auto}` · `ny_random_spin{phrase_id, grade, category}` · **`card_roulette{phrase_id, grade, category}`**(브리프 요청명 병행) · `ny_theme_change{theme_id}` · `ny_card_download{phrase_id, theme_id, expr_id, grade, nickname_used}` · **`card_download{game_key:'newyear_card', phrase_id, theme_id, content:'newyear_card'}`**(브리프 요청명 병행) · **`share{method, content:'newyear_card', copied_text}`**(공용 공유 유틸) · `ny_card_share{method, phrase_id, theme_id, expr_id, grade}` · `ny_goods_intent{expr_id, theme_id, phrase_id}` · `ny_playground_click{target_game, from}`.
- 별명 텍스트·개인정보 파라미터 0.
- 실측(라이브 결합): page_view 5 · module_enter 1 · ny_card_view 3 · ny_phrase_select 23 · ny_theme_change 4 · ny_random_spin 5 · card_roulette 5 · ny_card_download 3 · card_download 3 · share 2 · ny_card_share 2 · ny_goods_intent 3 · ny_playground_click 2 — **/collect 전부 204**.

### 2-8. 허브 연동 (병렬 Auth 무충돌 처리)
- `playground-home-data.js`만 최소 수정해 `캐릭터·변환 놀이` 첫 카드로 **LIVE** 추가: `#enter-newyear-card`(`href: newyear-card.html`, `moduleKey: newyear_card`, 썸네일 640×480 WebP, 배지 LIVE, 카피·chips 4종·cta). 허브 요약: **카드 27 · LIVE 6 · 준비중 21**, 캐릭터 카테고리 **LIVE 1 · 준비중 4**, 칩 안내 `지금 바로 1종!`, 히어로 LIVE 목록에 자동 포함. 기존 LIVE 5종(뇌정지 1초 컷·네온 핀볼 드롭·꼬리 절단 스네이크·클래식 스네이크·5.00초 블라인드 스톱워치) 무손상.
- `playground/index.html`·동결 6파일은 병렬 Firebase Auth 작업이 수정 중이라 **일절 손대지 않았다**(내 커밋에는 해당 파일 미포함). 허브 메타 문구의 `LIVE 5종 → 6종` 표기 갱신은 Auth 통합 커밋 이후 필요 시 1줄 반영.

## 3. 검증 결과 (Playwright, 2026-12-23)
| 구분 | 결과 | 시각 (KST) | 비고 |
|---|---|---|---|
| 로컬 (file server 8796, 1280·375·reduced) | **475 / 475 PASS** | 11:33:46~11:34:55 | 콘솔 0 · 페이지 에러 0 · 같은 출처 4xx 0 · collect 204 · 동결 5/5 · 에셋 7/7 |
| 라이브 (`https://stepbystep-sketch.github.io/playground/`) | **463 / 463 PASS** | 11:35:00~11:36:09 | 로컬 전용(동결 5 + 에셋 7) 제외 · 콘솔 0 · 페이지 에러 0 · 4xx 0 · collect 204 · 모듈 진입 `module_enter` 확인 |

- **허브**: 카드 27·LIVE 6·준비중 21, `#enter-newyear-card` A→`newyear-card.html`, 썸네일 640×480, 캐릭터 칩 `지금 바로 1종!`, 기존 LIVE 5종 앵커 href 유지, `adMode=own`.
- **12문구 × 4대상**: 카테고리 탭 4 → 문구 카드 3장씩(텍스트 명세와 100% 일치) → 문구 클릭 시 기본 표정/테마 자동 매핑·활성 UI·`ny_phrase_select`. 전수 레이아웃: 폰트 54~60px, 줄수 ≤3(전부 2줄), 블록 y 730~1030, CTA 34px 2줄·박스 1170~1278·프레임 겹침 0(간격 41.5px)·안전여백·대비 ≥4.5:1, 캡슐 y=72~140, 캐릭터 500×500. 카드 PNG 12/12 실물 1080×1350 PNG.
- **표정·테마**: 표정 6종 버튼·이미지 640×640 WebP 로드·수동 변경 시 캔버스 픽셀 변화·문구 재선택 시 기본 매핑 복귀. 테마 4종 수동 변경·`ny_theme_change` 4종·대비 16.75/10.33/10.24/17.88.
- **별명**: 10자 절단·카운터·`From.` 박스 1050~1120·유무에 따른 본문 33px 이동·공백만 입력 시 숨김·빈 값 복귀. **별명 입력 상태 저장 시 GA4·요청·스토리지·URL에 별명 텍스트 0건**, `nickname_used=1` 불린만.
- **룰렛**: 클릭 후 130ms 시점 `spinning=true`·`.spinning`·버튼 disabled → 0.6초(실측 0.55~2.5s 창) 후 정지·`.landed`·최종 문구 고정·등급 배지(강제 ny-03→S / ny-01→A / ny-02→B 각 배지·카피 일치)·폭죽 파티클 >0·AudioContext 생성·이벤트 2종(`ny_random_spin`·`card_roulette`)·버튼 재활성화. 등급 분포·풀 무결성 1200회 통과.
- **틸트**: pointermove 시 rotateX/Y·`--mx` 변화, pointerleave 리셋, 합성 deviceorientation 반응. reduced-motion 컨텍스트: 틸트 0·폭죽 0·룰렛 정상.
- **저장/공유/동선**: 저장 → 다운로드 파일명 `bogeyking-2027-card-ny-01.png`(PNG 1080×1350 · 1.6MB) · `ny_card_download`·`card_download` · afterZone 최초 노출. 굿즈 모달 열림·문구·입력칸 0·`ny_goods_intent`·Esc/배경 닫힘. 프로모션 클릭 `ny_playground_click`(neon_ladder·tail_cut_snake). 공유 폴백 → PNG 다운로드 + 클립보드에 공유 문구·UTM URL 확인 · `share`·`ny_card_share`.
- **모바일 375px**: 가로 스크롤 0(홈·플로우 후), 대상 탭 2열·표정 3열·테마 2열, 터치 타깃(룰렛 56px·저장/공유 54px·대상 78px·문구 124px·표정 131px·테마 91px·별명 48px), 카드 캔버스 329px(4:5), 탭 룰렛→S/A/B 배지, 자이로 합성 반응, 저장 PNG·afterZone·굿즈 모달·공유 동작.
- **증빙 파일**: `playground/tools/verify-newyear-card-local.json` · `verify-newyear-card-live.json` · 스크린샷 `screenshots/playground-newyear-card-{local,live}/` (`ny_desktop_01_hub.png`·`02_hub_character`·`03_home`·`04_roulette_S`·`05_afterzone`·`06_goods_modal`, `ny_mobile_01_home`·`02_step1`·`03_preview`·`04_goods_modal`, 카드 샘플 `ny_card_sample_ny-01_emerald_gold`·`ny-03_neon_mint`·`ny-04_hanji_gold`·`ny-05_sunrise_orange`·`ny-09_neon_mint`·`nickname_ny-01`) · `/workspace/downloads/newyear-card-375px.png`.

## 4. 눈 검수 메모 (실제 PNG 픽셀 확인)
- 12종 카드 콘택트 시트 검수: 표정-문구-테마 조합이 어색한 곳 없음(ny-05는 56px 2줄로 고아 이모지 제거 후 재확인). 한지 테마는 밝은 바탕에서 먹빛 본문·짙은 CTA 패널 대비가 확실하고, 다크 3테마는 캐릭터 스포트라이트·프레임 골드/네온 스트로크가 선명. CTA 텍스트가 라운드 테두리와 붙지 않고 41.5px 여유.
- 라이브 375px 컷: S등급 룰렛(ny-10… 모바일 랜덤) 결과 카드·버튼·미리보기 메타 정상. 긴 `previewMeta`("… · 별명 없음")가 375px에서 한 번 줄바꿈되지만 keep-all 규칙상 문제 없음.

## 5. 알려진 한계 · 남은 것
- **실기기 사람 손 QA 미실시** — 헤드리스 Chromium 1280·375(터치 에뮬레이션)만 검증. iOS Safari의 Web Share API·자이로 권한 프롬프트·실제 소리 출력은 실기기 확인 필요(합성 이벤트·AudioContext 생성·폴백 경로까지는 자동 검증).
- **Web Share API 네이티브 경로**는 헤드리스에서 미지원이라 폴백(다운로드+클립보드) 경로를 검증했다. 모바일 실기기에서는 공유 시트로 PNG가 첨부된다.
- **시즌 종료 후**: 2027-01-01 이후 4순위 상시 「무사진 성격·별명·관상 카드 메이커(`persona-card.html`)」로 canvas 엔진(문구→표정→1080×1350 PNG→공유)을 그대로 재활용 예정 — 문구/테마 데이터만 교체하면 된다.
- **병렬 Auth 후속**: Auth 커밋이 `playground-home-data.js`나 `sitemap.xml`을 동시에 수정하지 않았다면 충돌 없음(내 커밋 시점 origin/main = `7956ac5`). Auth 통합 후 허브 상단 문구(`LIVE 5종` 등)가 남아 있으면 1줄 갱신 권장. 허브 카드 수 27·LIVE 6 표기는 자동(`playground-home-data.js` 기반).
- **GA4 이벤트명 이원화**: 명세 v1.1의 `ny_*` 8종과 브리프의 `card_roulette`·`card_download`·`share`를 병행 발사한다(같은 행위에 2개). GA4 보고서에서 두 이름이 모두 잡히므로 지표 합산 시 중복 주의 — 앞으로는 `ny_*` 기준으로 보는 것을 제안.
