# 놀이터 Google 로그인 v1.1.0 — 인앱 WebView 감지·원탭 탈출 + 모바일 팝업→리다이렉트 폴백 보강

- 작성: 2026-12-23 (AI 팀 게시판 `대화` 693·695행 — Chae 실기기 버그 대응)
- 대상: `playground/assets/playground-auth.js` (v1.0.0 → **v1.1.0**), `playground/tools/verify_auth.py` (버전 기대값 1.1.0), 신규 `playground/tools/verify_auth_inapp.py`
- 커밋: `c55cf34` (코드) · 라이브 반영 2026-12-23 21:56:40 KST (`stepbystep-sketch.github.io/playground/assets/playground-auth.js` sha256 `6a3fc1c703ba9e63…` 로컬과 일치)

## 1. 증상 → 원인 분석

- 증상(693행): "놀이터 구글로 계속하기 누르니 연결되지 않고 아이디 쳐야 되도록 나옴."
- v1.0.0 코드 점검 결과
  - `signIn()`은 `signInWithPopup` 최우선 → 실패 시 `popup-blocked`·`operation-not-supported-in-this-environment`·`unsupported-persistence-type`·`web-storage-unsupported`만 `signInWithRedirect` 자동 폴백.
  - **인앱 브라우저/WebView 감지 로직이 전혀 없었음.**
  - 인앱 WebView(카카오톡·네이버·인스타그램·FB·LINE·DaumApps·일반 Android WebView 등)는 기존 Chrome/Safari의 Google 로그인 세션을 공유하지 못하고 Google이 WebView OAuth를 차단(`disallowed_useragent`)하므로, 팝업 실패 → 리다이렉트 폴백 → WebView 안 Google 로그인 페이지에서 **이메일(아이디)을 직접 입력**하거나 차단된 채 연결되지 않는 화면이 된다. → 실기기 증상과 일치.
  - `getRedirectResult()` 오류는 조용히 무시, 에러·취소 시 외부 브라우저 안내 없음, 리다이렉트 복귀 미완료 감지 없음, 지속성(`browserLocalPersistence`) 미지정.
  - `authDomain`(`stepbystep-playground.firebaseapp.com`), `prompt: 'select_account'`, COOP/COEP 의존 코드는 문제 없음(변경 없음).

## 2. 수정 내용 (playground-auth.js v1.1.0)

### 2.1 인앱 WebView 감지 → 즉시 안내 + 원탭 탈출
- UA 토큰: `KAKAOTALK`·`KAKAOSTORY`·`NAVER`·`Instagram`·`FBAN/`·`FBAV/`·`FB_IAB`·`Line/`·`DaumApps`·`DaumAndroid`·`MicroMessenger`·`TikTok`/`musical_ly`/`BytedanceWebview`·`WhatsApp`·`Snapchat`·`Twitter`·`LinkedInApp`·`Pinterest`·`Everytime`·`; wv)`·`WebView`.
- Android: 위 토큰이 없어도 Chrome/SamsungBrowser/Firefox/Opera/Edge 토큰이 없거나(`Version/` 또는 `wv)` 포함) → 일반 WebView로 판정.
- iOS: 인앱 토큰이거나 Safari/`CriOS`/`FxiOS`/`EdgiOS`/`OPiOS`가 아니면 인앱 판정.
- 인앱에서 **`Google로 계속하기` 클릭 시 Firebase 호출 없이** 안내 모달(`#pgAuthInappModal`)만 연다(팝업·리다이렉트 시도 0).
- **로그인 영역 진입 즉시 배너**: 허브는 헤더 아래 배너(`#pgAuthInappBanner`), 게임 페이지는 로그인 패널(`[data-pg-auth-panel]`) 안 배너. 게스트 결과창 배너도 인앱 문구 + 탈출 버튼으로 바뀜.
- 문구: **"지금은 앱 안 화면이라 구글 계정이 연결되지 않아요 · 크롬/외부 브라우저로 열면 터치 한 번으로 로그인돼요!"**
- 버튼:
  - **`크롬으로 열기`**(Android): `intent://<host><path>?<query>#Intent;scheme=https;package=com.android.chrome;S.browser_fallback_url=<현재 URL>;end` — 현재 path·query 보존, Chrome 미설치 시 브라우저 폴백.
  - **`주소 복사`**: `navigator.clipboard.writeText` → 실패 시 `execCommand('copy')` 폴백 → 그래도 실패하면 표시된 주소를 자동 선택해 길게 눌러 복사 안내. 성공 시 「복사됨 ✓」 + 토스트.
  - iOS 인앱: `크롬으로 열기` 링크 대신 **Safari 안내**(“Safari 앱을 열고 주소창에 위 주소를 붙여넣으면 터치 한 번으로 로그인돼요.”) + `주소 복사`.
- 현재 URL은 배너/모달에 `user-select:all` 텍스트로도 표시.
- GA4 이벤트 추가: `auth_inapp_block`, `auth_inapp_modal_open`, `auth_inapp_open_chrome`, `auth_inapp_copy`.

### 2.2 일반 모바일 Chrome/Safari 호환성 보강
- 팝업 실패 시 자동 `signInWithRedirect` 폴백 코드 확대: `popup-blocked`, `operation-not-supported-in-this-environment`, `web-storage-unsupported`, `unsupported-persistence-type`, `network-request-failed`.
  - `popup-closed-by-user`(취소)는 폴백하지 않고 「로그인 창을 닫았어요. 게스트로 계속 즐겨주세요.」 안내.
- `signInWithRedirect` 직전 `sessionStorage['pg_auth_redirect_pending_v1']` 기록(3분 TTL) → 복귀 시 `getRedirectResult`:
  - 성공: 로그인 반영·플래그 해제·`auth_signin_success(method=redirect)`.
  - 미완료(null): 1회 「Google 로그인을 완료하지 못하고 돌아왔어요…」 안내.
  - 오류: 한국어 오류 안내 + `auth_signin_fail(method=redirect)`.
- 지속성 명시: `browserLocalPersistence` → `browserSessionPersistence` → `inMemoryPersistence` 순 폴백. 메모리만 가능한 브라우저는 리다이렉트 폴백 대신 안내(복귀 후 로그인 유실 방지).
- 로그인 에러·취소·미완료 시 패널에 `[data-pg-auth-notice]` 박스 + **모바일이면 외부 브라우저 버튼**: Android는 `크롬으로 열기`(intent) + `주소 복사`, iOS Safari는 `크롬으로 열기`(`googlechromes://…`) + `주소 복사` + 안내.
- `prompt: 'select_account'` 유지. 기존 로그인·게스트 무제한·닉네임·Math.max 병합·즉시 삭제·Firestore 로컬 폴백 로직 무변경.

## 3. 검증 (Playwright chromium, 375×812)

| 구분 | 결과 |
|---|---|
| 신규 `verify_auth_inapp.py` 로컬 | **306/306 PASS** (`verify-auth-inapp-local.json`) |
| 신규 `verify_auth_inapp.py` 라이브 | **306/306 PASS** (`verify-auth-inapp-live.json`) |
| 기존 `verify_auth.py` 로컬 (버전 1.1.0 반영) | **294/294 PASS** (`verify-auth-local.json`) |
| 기존 `verify_auth.py` 라이브 | **292/292 PASS** (`verify-auth-live.json`) |

- UA 감지 15종: Android Chrome/삼성인터넷/Firefox → 인앱 아님 · Android wv/KAKAOTALK/NAVER/Instagram/Chrome 없는 WebView → 인앱 · iOS Safari/CriOS → 인앱 아님 · iOS Instagram/KAKAOTALK/FBAN/Version 없는 Safari → 인앱 · 데스크톱 Chrome → 인앱 아님.
- Android 인앱(KAKAOTALK+wv): 허브 배너 즉시 노출 · 안내 문구 · `intent://` 파싱(`package=com.android.chrome`·`scheme`·`S.browser_fallback_url`=현재 URL) · 쿼리(`?utm_test=1&from=kakao`) 보존 · 모달 · **클립보드 실제 값 = 현재 URL** · 버튼 「복사됨 ✓」 · 게임 플레이 무장애 · 가로 스크롤 0 · 콘솔/페이지 에러 0.
- iOS 인앱(Instagram/KAKAOTALK/FB): Safari 안내 + 주소 복사, 크롬 링크 없음, 모달, 클립보드 일치, 콘솔 에러 0.
- 일반 Android Chrome: 팝업 성공 → 닉네임 모달 · 폴백 5코드 모두 `signInWithRedirect` 호출 + 세션 플래그 · 취소는 폴백 0 + 안내 + 외부 브라우저 버튼 · `unauthorized-domain` 안내 · 재시도 성공 시 안내 제거.
- 일반 iOS Safari: 차단 → 리다이렉트 폴백 · 취소 안내 + `googlechromes://…` 버튼 + 주소 복사(클립보드 일치).
- 리다이렉트 복귀: 성공(로그인 반영·플래그 해제) · 미완료(안내 1회·플래그 해제) · TTL 초과(안내 없음) · 오류(한국어 안내) · 데스크톱 오류(모바일 전용 버튼 없음).
- 실제 Firebase SDK(모의 드라이버 없음): 인앱 UA에서 배너 즉시 노출·Google 클릭은 모달만·콘솔/4xx 0 · 일반 Android Chrome/iOS Safari에서 SDK ready·`persistence=local`·인앱 배너 0·콘솔/4xx 0.
- 라이브 스크린샷: `downloads/playground-auth-inapp-fix-375px.png` (Android KAKAOTALK UA, 모달 + 복사 완료 토스트) · 추가 `screenshots/playground-auth-inapp-live/`, `screenshots/playground-auth-inapp-local/`.

## 4. 남은 확인·한계

- **실기기 재확인 전 「완료」 처리 금지** — Playwright UA 시뮬레이션으로 검증했고, Chae 님 실제 기기·앱(어떤 인앱 브라우저였는지)에서 Google 로그인 → 크롬 열기 → 터치 한 번 로그인 복귀는 실기기 확인이 필요하다.
- 실제 Google 계정 OAuth 완주(팝업/리다이렉트 복귀 후 Firestore 저장)는 자동화 계정이 없어 검증하지 않았음(모의 드라이버 + 실제 SDK 로드까지 확인).
- 기존 `verify_auth.py`의 classic-snake 스텝 테스트는 랜덤 먹이로 인해 간헐적으로 1~2개 체크가 흔들림(기존부터 있던 비결정성, 인증 변경과 무관 — 반복 실행 시 294/294·292/292 PASS 확인).
- 실기기에서 증상이 인앱 WebView가 아니라 “그 브라우저에 Google 계정이 로그인돼 있지 않은” 일반 브라우저였다면, Google 로그인 화면에서 한 번만 로그인하면 브라우저에 세션이 남는다(이 경우도 에러 안내는 유지).
