# 놀이터 Firebase Google 로그인·랭킹 연동 v1.0.0 — 변경·검증 보고서

- **작업일**: 2026-12-23 (KST)
- **Firebase 프로젝트**: `stepbystep-playground` (Spark 무료 티어 · Blaze 미업그레이드 · 대화 602행 설정 그대로)
- **코드 커밋**: `d9a7958` (main, GitHub Pages 자동 배포)
- **보고서 커밋**: 본 파일 포함 후속 커밋 (아래 '검증 결과'는 배포된 라이브 `d9a7958` 기준)
- **라이브**: https://stepbystep-sketch.github.io/playground/
- **검증**: 로컬 **294/294 PASS** · 라이브 **292/292 PASS** (라이브는 로컬 전용 2항목 제외)
- **375px 라이브 스크린샷**: `downloads/playground-auth-hub-375px.png` (750×1624, 375px 뷰포트·DPR2) — 눈 검수 완료(가로 스크롤 0, `Google로 계속하기` 노출, 문구 정상)

---

## 1. 구현 범위 요약 (대화 599·601·602·628행 기준)

| 항목 | 결과 |
|---|---|
| 공용 모듈 | `playground/assets/playground-auth.js` 신규 (v1.0.0, 약 1,100줄) — Firebase **v11.6.0 modular ESM CDN 동적 `import()`** |
| Google 로그인 | `Google로 계속하기` 원클릭 — `signInWithPopup` 우선 → `auth/popup-blocked` 등 팝업 차단/미지원 시 `signInWithRedirect` 자동 폴백 |
| 닉네임 | 최초 1회 등록 모달 · 2~12자 한글/영문/숫자/`_` · 사칭 예약어(관리자·운영자·admin·피클·stepbystep 등, 끝 숫자 변형 포함) · 금지어 필터 · `nicknames/{lower}` 트랜잭션 중복 방지 · 변경 시 기존 인덱스 해제 |
| 기록 병합 | 게스트 → 로그인 최고기록 **`Math.max` 1회 병합** — 로컬(`pg_records_v1`) vs Firestore `scores/{boardId}/entries/{uid}` 비교, **더 높은 값만 갱신(하향 덮어쓰기 금지)** · 원격↑이면 로컬 TOP5에만 반영 · 세션당 1회 플래그(`pg_auth_merge_v1_{uid}`) |
| 계정·기록 삭제 | 프로필 모달 `계정 및 기록 즉시 삭제` → **2단계 확인**(경고 → `삭제 진행` → `영구 삭제 실행`) → `users/{uid}`·`nicknames/{lower}`·`scores/*/entries/{uid}` 일괄 삭제 후 `deleteUser(user)`(필요 시 `reauthenticateWithPopup` 1회) — DB 삭제 실패 시 `deleteUser` 중단 |
| 로그아웃 | 즉시 게스트 복귀 — 로컬 플레이·기록 100% 그대로 |
| 게스트 우선 | 로그인 없이 전 게임 100% 무제한 플레이 그대로. 로그인 안내는 결과창 배너로 **닫기 가능하게 세션당 1회만**(`pg_auth_result_banner_dismissed_v1`) · 강제 모달 0 |
| SDK 실패 대응 | `import()`/초기화 실패 시 `sdk: 'unavailable'` — 칩·패널에 안내 문구만, 게임·게스트 플레이 100% 무장애 (페이지 에러 0) |
| Firestore 장애 대응 | 읽기/쓰기 6.5~9.5초 타임아웃 + 30초 백오프 → `⚠️ … — 지금은 내 기기 기록만 표시돼요` / 결과창 `⚠️ … 이 판 기록은 이 기기에 저장됐어요` |
| 보안 규칙 | `playground/tools/firestore.rules` 신규 — 콘솔 게시용 |
| `/privacy.html` | 시행일 `2026-12-23` · `2. Google 로그인(선택) 시 수집·이용하는 정보` 신설 + 기존 2~7항 → 3~8항 재번호 |

## 2. 연동 대상 (라이브 5종 + 허브)

| 페이지 | 배선 |
|---|---|
| `playground/index.html` (허브) | `<body data-pg-game="hub">` · 헤더 오른쪽 `[data-pg-auth-top]` — 로그인 시 닉네임 칩 → 프로필/닉네임 변경/로그아웃/계정 삭제 모달 · 히어로·안내·푸터 문구를 "로그인은 선택(기록 동기화)"으로 수정 |
| `playground/classic-snake.html` | `data-pg-game="classic_snake"` · 헤더 칩 · `곧 지원` 문단 제거 → `[data-pg-auth-panel]` 실제 `Google로 계속하기` 패널 · 최고기록 패널에 **📱 내 기기 기록 ↔ 🌐 커뮤니티 TOP 10** 탭(`#globalList`, 모드 탭과 연동) · 결과창 `[data-pg-auth-result]` · `finalizeRound()`에서 `reportResult({boardId:'classic_snake_'+mode, score, meta})` |
| `playground/stopwatch-5s.html` | `data-pg-game="stopwatch_5s"` · 헤더 칩 · `.records-bar` `곧 지원` → 실제 패널 · 기록 모달에 내 기기/커뮤니티 탭 · 결과창 슬롯 · `finishRound()`에서 `reportResult({boardId:'stopwatch_5s_'+modeId, absDiffMs, grade, meta})` |
| `playground/tail-cut-snake.html` | **비파괴 최소 배선** — 헤더 칩 + 결과창 슬롯 + `finishRound()`에서 `reportResult({boardId:'tail_cut_snake_'+mode, score, revived:(G.reviveCount||0)>0})` (게임 로직·난이도·연출 무변경) |
| `playground/neon-ladder.html` | **비파괴 최소 배선** — 헤더 칩 + 결과창 슬롯 + `finishRun()`에서 `reportResult({boardId:'neon_ladder', score: 누적 완주 st.played, meta})` (게임 로직 무변경) |
| `playground/brain-snap.html` | 변경 없음(콘솔/4xx 0 검증만 포함) |

> 이전 검증 스크립트(`verify_classic_snake.py` 347행·`verify_stopwatch_5s.py` 331행)의 `곧 지원` 문구 검사는 본 업그레이드로 의도적으로 대체됨. 새 `verify_auth.py`가 후속 기준.

## 3. 데이터 모델 (Firestore)

```
users/{uid}                     { nickname, nicknameLower, provider:'google', createdAt, updatedAt }
nicknames/{lower}               { uid, nickname, createdAt }               ← 중복 방지 인덱스(트랜잭션)
scores/{boardId}/entries/{uid}  { uid, nickname, mode, metric, value, score, absDiffMs, grade,
                                  revived, detail, createdAt, updatedAt }
```

| boardId | metric | 상위 기준 | Hard Cap | 모드 |
|---|---|---|---|---|
| `classic_snake_comfort` / `_classic` / `_speed` | `score` | 클수록 | 20,000점 | 3종 |
| `stopwatch_5s_5s` / `_10s` / `_random` | `absDiffMs` | **작을수록** | 120,000ms | 3종 |
| `tail_cut_snake_battle` / `_sprint` | `score` | 클수록 | 100,000점 | 2종 |
| `neon_ladder` | `plays` | 클수록 | 100,000판 | 누적 완주 |

- `value` = 정렬 키(점수/누적 완주는 그대로, 스톱워치는 `absDiffMs`), `revived(bool)` 필수, `detail`은 10키 이하 메타(길이·먹이·레벨·등급 등).
- 랭킹 표시: `부활 사용` 배지(`revived:true`, 옐로), 내 행 `나` 배지+강조, `커뮤니티 기록` 고지(`recGlobalNote`).
- 현재 라이브 게임 중 `revived:true`가 실제로 발생할 수 있는 곳은 꼬리 절단 스네이크(무료 부활 무제한) — `G.reviveCount > 0` 플래그로 저장.

## 4. Firestore Security Rules (`playground/tools/firestore.rules`)

- `users/{uid}`: 본인만 읽기/쓰기/삭제 · 닉네임 형식·`nicknameLower == nickname.lower()` · `createdAt` 불변.
- `nicknames/{lower}`: 공개 읽기 · create는 로그인 + `!exists()` + `uid == auth.uid` + 닉네임 형식 + `nickname.lower() == lower` · update 불가 · delete는 본인 uid만.
- `scores/{boardId}/entries/{uid}`: **공개 읽기** · create/update/delete는 `request.auth.uid == uid`만 ·
  - `validBoard`: 위 9개 보드 ID만 허용(메트릭·상한 일관성 검증)
  - **하향 덮어쓰기 금지**: update 시 `isImprovement` — 스톱워치 `next.value < prev.value`, 그 외 `next.value > prev.value`
  - **10초 쓰기 쿨다운**: `request.time >= resource.data.updatedAt + duration.value(10, 's')`
  - `revived is bool` · `detail` map ≤ 10키 · `createdAt` 불변 · `updatedAt == request.time`
- 그 외 모든 경로 `allow read, write: if false`.
- Spark 한계(명시): Cloud Functions 서버 검증 불가 → Hard Cap·쿨다운·하향 금지 규칙 + 랭킹 화면 '커뮤니티 기록' 표기 + (운영 필요 시) 콘솔에서 이상치 문서 수동 삭제.

### ⚠️ Firebase 콘솔에서 아직 필요할 수 있는 조치 (중요)

- **Auth(Google 로그인·승인 도메인·웹앱 등록)**는 602행대로 완료 → 라이브에서 Firebase v11 modular SDK 로드·Auth 초기화 정상(`sdk:'ready'`, `authReady:true`, 콘솔 에러 0).
- **Cloud Firestore 데이터베이스/규칙**: 라이브에서 실제 Firestore 읽기를 시도한 결과, `Listen/channel`이 HTTP 200으로 계속 재연결만 되고 스냅샷이 오지 않아 **6.5초 타임아웃** → 화면에는 `⚠️ 커뮤니티 랭킹 서버 응답이 없어요(오프라인일 수 있어요). — 지금은 내 기기 기록만 표시돼요`로 우아하게 폴백됐습니다(콘솔/페이지 에러 0).
  - 원인은 **추정하지 않습니다** — Firestore 데이터베이스가 아직 생성되지 않았거나, 규칙 미게시/API 제약일 수 있습니다. 콘솔에서 확인이 필요합니다.
  - **필요 조치(둘 다 확인)**:
    1. Firebase 콘솔 → **Firestore Database** → `데이터베이스 만들기` (프로덕션 모드 · 리전 예: `asia-northeast3` 서울). Blaze 업그레이드 불필요(Spark 무료).
    2. Firestore → **규칙(Rules)** 탭에 `playground/tools/firestore.rules` **전체를 붙여넣고 게시(Publish)**.
  - 그 전까지는: 로그인(Google) 후에도 프로필 저장이 타임아웃으로 실패해 패널에 "프로필을 불러오지 못했어요…" 안내가 뜨고, **게임·게스트 플레이는 100% 정상**입니다. DB·규칙이 준비되면 새 배포 없이 그대로 동작합니다.

## 5. `/privacy.html` 개정 내용 (시행일 2026-12-23)

- `1. 수집·이용하는 정보`: "Google 로그인은 선택 사항이며 로그인한 경우에만 2항 정보 수집" 명시.
- **신설 `2. Google 로그인(선택) 시 수집·이용하는 정보`**
  - 수집 항목: Firebase Auth UID, 사용자 입력 닉네임, 게임별 최고기록·플레이 시각, 부활 사용 여부 — **이메일·실명·프로필 사진은 랭킹 DB 미저장**
  - 이용 목적: 기기 간 기록·랭킹 동기화, 커뮤니티 TOP 10 표시, 부정행위·스팸 방지(10초 쿨다운·상한·닉네임 중복 방지)
  - 보관·파기: `계정 및 기록 즉시 삭제` 시 즉시 파기 / 이메일 요청 시 지체 없이 삭제 / 로그아웃 후 게스트 처리
  - 국외 이전·위탁: Google LLC — Google Firebase(Authentication·Cloud Firestore), 미국 등 / 항목·국가·시기·방법·목적·보유기간 명시
  - 게스트: 개인정보 미수집(localStorage만)
- `5. 정보의 이용·보유·파기`·`6. 이용자의 권리`에 즉시 삭제·닉네임 변경·로그아웃 권리 추가, 3~7항 → 4~8항 재번호(총 8장).

## 6. 검증 결과 (`playground/tools/verify_auth.py`)

```
로컬: LD_LIBRARY_PATH=… python3 verify_auth.py            → 294/294 PASS (79초)
라이브: PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_auth.py → 292/292 PASS (80초)
결과 JSON: playground/tools/verify-auth-local.json · verify-auth-live.json
스크린샷:  screenshots/playground-auth-local/ (auth_hub_375·auth_classic_snake_375·auth_stopwatch_375) · screenshots/playground-auth-live/
```

| 구역 | 검증 내용 (요약) | 결과 |
|---|---|---|
| A 정적 | auth.js·rules·5페이지 배선 · `곧 지원` 0 · privacy 개정 12항목 · config 6필드 일치 | PASS |
| B 실제 SDK | 모의 드라이버 없이 5개 연동 페이지: `sdk:'ready'·authReady:true` · config 일치 · 상단 칩 `signed-out`+"Google로 계속하기" 노출 · 콘솔/페이지/4xx **0** · GA4 collect **204** · brain-snap 콘솔/4xx 0 · privacy 라이브 개정 확인 · (로컬) 실제 로그인 클릭 → "허용되지 않은 도메인" 우아한 토스트(에러 0) | PASS |
| C 유닛 | `validateNickname` 21케이스(2~12자·한글/영문/숫자/_·공백/기호/이모지 거부·`admin`/`관리자`/`관리자1`/`운영자`/`stepbystep`/`피클` 예약어·`시발`/`fuckboy` 금지어·`<script>` 거부) · `isBetter` 8케이스 · 보드 9 · 쿨다운 10000ms · SDK v11 | PASS |
| D 게스트 | classic-snake·stopwatch-5s·tail-cut-snake·neon-ladder(실플레이 1판) — 결과 도달 · 로컬 `pg_records_v1` 저장 · 결과창에 **닫기 가능한 로그인 안내** · 닫으면 세션 내 재노출 0(새로고침 후에도) · 강제 모달 0 · 콘솔/페이지 에러 0 | PASS |
| E/F | 모의 드라이버: `Google로 계속하기` → 팝업 호출 → 최초 1회 닉네임 모달 → 각 검증 메시지 → 등록 → 칩 `signed-in`·프로필 저장·GA4 3종 · 프로필 모달 · 로그아웃 → 게스트 복귀 · 타 uid 중복 닉네임 차단 · 닉네임 변경 시 기존 인덱스 해제 | PASS |
| G 병합 | 로컬 120 > 원격 90 → **상향 갱신** · 스톱워치 원격 20 < 로컬 40 → **원격 하향 0**, 로컬 TOP5에 20 반영 · 원격 500 > 로컬 300 → 로컬에만 반영 · 다른 게임 기록 보존 · 1회 플래그 후 재호출 시 추가 쓰기 0 · GA4 `auth_merge` | PASS |
| H 랭킹 탭 | classic-snake: 내 기기↔커뮤니티 TOP 10 전환 · 점수 내림차순 · `부활 사용` 배지 · 내 행 `나` 강조 · 모드 전환 시 `classic_snake_speed` 질의 · 빈 랭킹 안내 · `커뮤니티 기록` 고지 / stopwatch: 오차 **오름차순**(±0.02 → ±0.04) · `stopwatch_5s_10s` 질의 | PASS |
| I 결과 동기화 | 로그인 상태 4게임: classic-snake(score+detail) · stopwatch(absDiffMs 40·grade S) · tail-cut-snake(score>0·revived:false) · neon-ladder(plays 1) → Firestore 문서 생성 · 결과창 `✅ 동기화 · 커뮤니티 1위` | PASS |
| J 배너 로그인 | 게스트 결과창 배너의 `Google로 계속하기` 클릭 → 프로필 있는 uid 로그인 → **직전 결과 자동 재동기화** · 팝업 차단 시 `signInWithRedirect` 폴백 호출 | PASS |
| K 장애 | read `permission-denied` → 리스트에 `⚠️ … 내 기기 기록만 표시돼요` + 로컬/게임 정상 · submit `unavailable` → 결과창 경고 + 로컬 기록 유지 · SDK 로드 실패 → `unavailable`·패널 안내·게스트 플레이 정상 | PASS |
| L 삭제 | 1단계 경고 → 2단계 armed(아직 삭제 0) → 3번째 클릭에 3개 보드 기록·프로필·닉네임 삭제 + uid 해제 + 모달 닫힘 + 칩 `signed-out` · 다른 사용자 보존 · 삭제 후 게스트 플레이 가능 · GA4 `auth_delete_success` · 삭제 실패 시 계정 유지+안내 | PASS |
| M 모바일 | 375px: hub·classic-snake·stopwatch 가로 스크롤 0 · `Google로 계속하기` 터치 영역(h≥32) · 패널·커뮤니티 탭 노출 | PASS |
| GA4 이벤트 | `auth_signin_click`·`auth_signin_success`·`auth_state`·`auth_nickname_submit`·`auth_merge`·`leaderboard_view`·`auth_logout`·`auth_delete_step`·`auth_delete_success` collect **204** 확인 | PASS |

### 로컬=라이브 무결성 (sha256 앞12)

| 파일 | 로컬 | 라이브 | 결과 |
|---|---|---|---|
| `playground/assets/playground-auth.js` | `d43383dbe1de` | `d43383dbe1de` | MATCH |
| `playground/index.html` | `f2b6ae933ce7` | `f2b6ae933ce7` | MATCH |
| `playground/classic-snake.html` | `93e6fe6124bb` | `93e6fe6124bb` | MATCH |
| `playground/stopwatch-5s.html` | `1afe61e92b17` | `1afe61e92b17` | MATCH |
| `playground/tail-cut-snake.html` | `c7792a204de4` | `c7792a204de4` | MATCH |
| `playground/neon-ladder.html` | `621083c63bff` | `621083c63bff` | MATCH |
| `privacy.html` | `d32e9f1708ec` | `d32e9f1708ec` | MATCH |
| `playground/tools/firestore.rules` | `577fbe508adb` | — (콘솔 게시용) | — |

## 7. 알려진 한계 · 남은 확인

- **실계정 Google 로그인 E2E(팝업/리다이렉트 → 동의 → 복귀)는 헤드리스 자동화로 미실시** — 실브라우저·실기기에서 한 번 눌러 확인 필요(승인 도메인 등록은 완료된 상태이며, 로컬 비승인 도메인에서는 "허용되지 않은 도메인" 토스트까지 확인).
- **Firestore DB/규칙 활성 여부 확인 불가(타임아웃 폴백 확인)** — §4의 콘솔 조치 후 `🌐 커뮤니티 TOP 10` 탭이 목록(빈 목록 포함)으로 바뀌는지로 바로 판정 가능.
- `verify_classic_snake.py`·`verify_stopwatch_5s.py`의 `곧 지원` 검사는 구버전 기준(위 주석 참조).
- 모의 드라이버(`window.__PG_AUTH_MOCK__`)는 검증 전용 훅 — 실제 Firebase 연결 시에는 무시됨(페이지가 스스로 주입하지 않음).
- 클라이언트 점수는 Spark 한계로 서버 검증 불가 — Hard Cap·쿨다운·하향 금지 규칙으로 완화하며 랭킹은 "커뮤니티 기록"으로 표기.
