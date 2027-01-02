/*!
 * 놀이터 공용 인증·랭킹 모듈 (playground-auth.js) — v1.1.0 · 2026-12-23
 * ---------------------------------------------------------------------
 * Firebase 인증(Google 로그인) + Firestore 최고기록·커뮤니티 랭킹 공용 모듈.
 *  - Firebase v11 modular ESM SDK를 CDN에서 동적 import() — 실패해도 게임/게스트 플레이는 100% 무장애
 *  - 'Google로 계속하기' 원클릭(signInWithPopup 우선 → 팝업 차단/미지원 시 signInWithRedirect 자동 폴백)
 *  - v1.1.0 (2026-12-23, Chae 실기기 버그 수정):
 *      · 인앱 WebView/앱 브라우저 감지(KAKAOTALK·NAVER·Instagram·FBAN/FBAV·Line·DaumApps·wv·일반 Android WebView·iOS 비-Safari)
 *        → 인앱에서는 Google OAuth가 세션을 공유하지 못해 아이디 입력/차단으로 막히므로 진행 전에 안내 배너·모달
 *        → '크롬으로 열기'(Android intent:// 스킴, 현재 path/query 보존) + '주소 복사' 원탭 탈출 (iOS는 Safari 안내+주소 복사)
 *      · 일반 모바일 Chrome/Safari: 팝업 실패 코드 확대(popup-blocked·operation-not-supported-in-this-environment·
 *        web-storage-unsupported·unsupported-persistence-type·network-request-failed) → 자동 signInWithRedirect 폴백,
 *        getRedirectResult 복귀 성공/실패/미완료 안내, 지속성 명시(browserLocalPersistence→browserSessionPersistence→inMemory)
 *      · 로그인 에러·취소 시 한국어 안내 + 모바일 외부 브라우저 버튼 노출
 *  - 최초 1회 고유 닉네임 등록(2~12자 한글/영문/숫자/_ · 사칭·금지어 차단 · nicknames/{lower} 트랜잭션 중복 방지)
 *  - 게스트 → 로그인 최고기록 Math.max 1회 병합(절대 하향 덮어쓰기 금지 — 더 높은 값만 갱신)
 *  - 계정·기록 즉시 삭제(2단계 확인) → users/{uid} · nicknames/{lower} · scores/{boardId}/entries/{uid} 일괄 삭제 + deleteUser(user)
 *  - 로그아웃 시 게스트 복귀 — 로컬 플레이 무제한 그대로
 *  - 100% 무제한·게스트 우선: 로그인 안내는 결과창/기록 패널에 닫기 가능하게 1회만 노출(반복 강요 금지)
 *
 * 페이지 배선(비파괴):
 *   <body data-pg-game="hub|classic_snake|stopwatch_5s|tail_cut_snake|neon_ladder|bomb_timer|sweet_potato_volley|bungeoppang_flip|swing_memory|putting_distance|hotpack_catch|snow_rabbit|newyear_bell|yut_race|icicle_dodge">
 *   <script src="assets/playground-auth.js"></script>
 *   · 상단 슬롯:  [data-pg-auth-top]     → 'Google로 계속하기' 버튼 또는 닉네임 칩(프로필 모달)
 *   · 패널 슬롯:  [data-pg-auth-panel]   → 로그인 상태 패널(버튼·닉네임·로그아웃)
 *   · 결과 슬롯:  [data-pg-auth-result]  → 결과창 랭킹 동기화 1줄 배너(닫기 가능)
 *   · API: PlaygroundAuth.reportResult({ boardId, score|absDiffMs, meta, revived })
 *          PlaygroundAuth.renderLeaderboard(olEl, boardId)
 *          PlaygroundAuth.onChange(cb) / onRecordsMerged(cb)
 *
 * Firestore 구조(규칙: playground/tools/firestore.rules):
 *   users/{uid}                    { nickname, nicknameLower, provider, createdAt, updatedAt }
 *   nicknames/{lower}              { uid, nickname, createdAt }            (중복 방지 인덱스)
 *   scores/{boardId}/entries/{uid} { uid, nickname, mode, metric, value, score, absDiffMs, grade, revived, detail, createdAt, updatedAt }
 *     boardId: classic_snake_{comfort|classic|speed} · stopwatch_5s_{5s|10s|random}
 *              bomb_timer_{classic|free|speed} · tail_cut_snake_{battle|sprint} · neon_ladder
 *              sweet_potato_volley_{ai_easy|ai_mid|ai_hard}  (value = 최고 연승 · detail = maxRally·smash·winStreak)
 *              bungeoppang_flip  (2026-12-26 Day4 · value = 최고 점수 · Math.max 병합 · detail = max_combo·perfect·orders·grade)
 *              swing_memory      (2026-12-27 Day5 · value = 최고 점수 · Math.max 병합 · detail = best_round·correct_steps·round·cleared·grade)
 *              putting_distance  (2026-12-28 Day6 · value = 최고 점수(500 만점) · Math.max 병합 · detail = hole_ins·best_hole_ins·grade)
 *              hotpack_catch     (2026-12-29 Day7 · value = 최고 점수 · Math.max 병합 · detail = max_combo·catches·golds·grade)
 *              snow_rabbit       (2026-12-30 Day8 · value = 최고 점수 · Math.max 병합 · detail = max_combo·catches·golds·grade)
 *              newyear_bell      (2026-12-31 Day9 · value = 최고 점수 · Math.max 병합 · detail = max_combo·perfects·hits·grade)
 *              yut_race          (2027-01-01 Day10 · value = 누적 승수 · Math.max 병합 · detail = games·best_throws·win_rate)
 *              icicle_dodge      (2027-01-02 Day11 · value = 최고 점수 · Math.max 병합 · detail = nears·flakes·golds·grade)
 *     metric : 'score' | 'absDiffMs' | 'plays'  (value 기준 정렬 — absDiffMs만 낮을수록 상위)
 *   Spark 한계: 서버 검증(Cloud Functions) 불가 → Hard Cap·10초 쓰기 쿨다운·하향 덮어쓰기 금지 규칙 +
 *              랭킹 화면에 '커뮤니티 기록(부활 사용 배지 구분)' 명시.
 * ---------------------------------------------------------------------
 */
(function () {
  'use strict';

  var VERSION = '1.1.0';
  var SDK_VERSION = '11.6.0';
  var CDN_BASE = 'https://www.gstatic.com/firebasejs/' + SDK_VERSION + '/';

  /* 대화 602행 그대로 — 웹 공개용 클라이언트 설정 */
  var FIREBASE_CONFIG = {
    apiKey: 'AIzaSyAN-o3yyZ1d-Z0PVCcUp_UmQFEP4SAa1Do',
    authDomain: 'stepbystep-playground.firebaseapp.com',
    projectId: 'stepbystep-playground',
    storageBucket: 'stepbystep-playground.firebasestorage.app',
    messagingSenderId: '392485216896',
    appId: '1:392485216896:web:63c3832255e032d1137c65'
  };

  var LS_RECORDS = 'pg_records_v1';
  var SS_RESULT_DISMISSED = 'pg_auth_result_banner_dismissed_v1';
  var SS_MERGE_PREFIX = 'pg_auth_merge_v1_';
  var NICK_RE = /^[\uAC00-\uD7A3A-Za-z0-9_]{2,12}$/;   // 한글 완성형+영문+숫자+_ · 2~12자
  var COOLDOWN_MS = 10000;                            // scores 쓰기 10초 쿨다운(규칙과 동일)
  var TIMEOUT_READ = 6500;
  var TIMEOUT_WRITE = 9500;
  var DB_BACKOFF_MS = 30000;
  var SS_REDIRECT_PENDING = 'pg_auth_redirect_pending_v1';   // signInWithRedirect 직전 기록 → 복귀 시 미완료 감지
  var REDIRECT_PENDING_TTL = 180000;                          // 3분 이내만 유효
  var POPUP_REDIRECT_FALLBACK_CODES = [
    'popup-blocked', 'operation-not-supported-in-this-environment',
    'web-storage-unsupported', 'unsupported-persistence-type', 'network-request-failed'
  ];

  /* ───────────── 환경 감지(인앱 WebView · 모바일 브라우저) ───────────── */
  /* 앱 안 WebView는 기존 Chrome/Safari의 Google 로그인 세션을 공유하지 못하고 Google이 OAuth를 차단(disallowed_useragent)하므로
     아이디를 직접 입력하거나 연결이 끊긴 화면이 된다 → 진행 전에 크롬/외부 브라우저로 탈출 안내 */
  var INAPP_UA_RE = /(KAKAOTALK|KAKAOSTORY|NAVER|Instagram|FBAN\/|FBAV\/|FB_IAB|Line\/|DaumApps|DaumAndroid|MicroMessenger|TikTok|musical_ly|BytedanceWebview|WhatsApp|Snapchat|Twitter|LinkedInApp|Pinterest|Everytime|;\s*wv\)|WebView)/i;
  var INAPP_APP_NAMES = [
    ['KAKAOTALK', '카카오톡'], ['KAKAOSTORY', '카카오스토리'], ['NAVER', '네이버 앱'], ['Instagram', '인스타그램'],
    ['FBAN', '페이스북'], ['FBAV', '페이스북'], ['FB_IAB', '페이스북'], ['Line/', '라인'],
    ['DaumApps', '다음 앱'], ['DaumAndroid', '다음 앱'], ['MicroMessenger', '위챗'], ['musical_ly', '틱톡'],
    ['TikTok', '틱톡'], ['BytedanceWebview', '틱톡'], ['WhatsApp', '왓츠앱'], ['Snapchat', '스냅챗'],
    ['Twitter', 'X 앱'], ['LinkedInApp', '링크드인'], ['Pinterest', '핀터레스트'], ['Everytime', '에브리타임']
  ];
  function detectEnv() {
    var ua = '';
    try { ua = String((typeof navigator !== 'undefined' && navigator.userAgent) || ''); } catch (e) {}
    var isAndroid = /Android/i.test(ua);
    var isIOS = /iPhone|iPad|iPod/i.test(ua);
    var tokenHit = '';
    for (var i = 0; i < INAPP_APP_NAMES.length; i++) {
      if (ua.indexOf(INAPP_APP_NAMES[i][0]) >= 0) { tokenHit = INAPP_APP_NAMES[i][1]; break; }
    }
    var uaToken = INAPP_UA_RE.test(ua);
    var standaloneMobile = false;   // Chrome/삼성인터넷/파이어폭스/오페라/엣지 등 일반 모바일 브라우저
    var browserName = '';
    if (isAndroid) {
      standaloneMobile = /Chrome\/|Firefox\/|SamsungBrowser\/|OPR\/|Edg\//i.test(ua) && !/;\s*wv\)/i.test(ua) && !/Version\/[\d.]+/i.test(ua);
      if (/SamsungBrowser\//i.test(ua)) browserName = 'samsung';
      else if (/Firefox\//i.test(ua)) browserName = 'firefox';
      else if (/OPR\//i.test(ua)) browserName = 'opera';
      else if (/Edg\//i.test(ua)) browserName = 'edge';
      else if (/Chrome\//i.test(ua)) browserName = 'chrome';
    } else if (isIOS) {
      if (/CriOS\//i.test(ua)) { standaloneMobile = true; browserName = 'chrome-ios'; }
      else if (/FxiOS\//i.test(ua)) { standaloneMobile = true; browserName = 'firefox-ios'; }
      else if (/EdgiOS\//i.test(ua)) { standaloneMobile = true; browserName = 'edge-ios'; }
      else if (/OPiOS\//i.test(ua)) { standaloneMobile = true; browserName = 'opera-ios'; }
      else if (/Safari\//i.test(ua) && /Version\//i.test(ua)) { standaloneMobile = true; browserName = 'safari'; }
    }
    /* Android: wv 토큰·Version/ 토큰·Chrome 계열 토큰이 아예 없는 WebView → 인앱으로 판정
       iOS: 알려진 인앱 토큰이거나 Safari/서드파티 브라우저(CriOS·FxiOS·EdgiOS·OPiOS)가 아니면 인앱으로 판정 */
    var inapp = false;
    if (uaToken) inapp = true;
    else if (isAndroid && !standaloneMobile) inapp = true;
    else if (isIOS && !standaloneMobile) inapp = true;
    var appName = tokenHit || (inapp ? (isIOS ? 'iOS 앱 WebView' : (isAndroid ? 'Android 앱 WebView' : '인앱 WebView')) : '');
    return {
      ua: ua, isAndroid: isAndroid, isIOS: isIOS, isMobile: isAndroid || isIOS,
      inapp: inapp, appName: appName, browser: browserName, standaloneMobile: standaloneMobile
    };
  }
  var ENV = detectEnv();
  var INAPP_MSG = '지금은 앱 안 화면이라 구글 계정이 연결되지 않아요 · 크롬/외부 브라우저로 열면 터치 한 번으로 로그인돼요!';

  /* ───────────── 랭킹 보드 정의 ───────────── */
  var BOARDS = {
    classic_snake_comfort: { game: 'classic_snake', mode: 'comfort', kind: 'score', label: '클래식 스네이크 · 편안함' },
    classic_snake_classic: { game: 'classic_snake', mode: 'classic', kind: 'score', label: '클래식 스네이크 · 클래식' },
    classic_snake_speed: { game: 'classic_snake', mode: 'speed', kind: 'score', label: '클래식 스네이크 · 스피드' },
    stopwatch_5s_5s: { game: 'stopwatch_5s', mode: '5s', kind: 'absDiff', label: '5.00초 스톱워치 · 5.00초' },
    stopwatch_5s_10s: { game: 'stopwatch_5s', mode: '10s', kind: 'absDiff', label: '5.00초 스톱워치 · 10.00초' },
    stopwatch_5s_random: { game: 'stopwatch_5s', mode: 'random', kind: 'absDiff', label: '5.00초 스톱워치 · 랜덤' },
    bomb_timer_classic: { game: 'bomb_timer', mode: 'classic', kind: 'score', label: '폭탄 돌리기 타이머 · 클래식' },
    bomb_timer_free: { game: 'bomb_timer', mode: 'free', kind: 'score', label: '폭탄 돌리기 타이머 · 자유' },
    bomb_timer_speed: { game: 'bomb_timer', mode: 'speed', kind: 'score', label: '폭탄 돌리기 타이머 · 스피드 릴레이' },
    tail_cut_snake_battle: { game: 'tail_cut_snake', mode: 'battle', kind: 'score', label: '꼬리 절단 스네이크 · 역전 배틀' },
    tail_cut_snake_sprint: { game: 'tail_cut_snake', mode: 'sprint', kind: 'score', label: '꼬리 절단 스네이크 · 스프린트' },
    neon_ladder: { game: 'neon_ladder', mode: 'all', kind: 'plays', label: '네온 핀볼 드롭 · 누적 완주' },
    sweet_potato_volley_ai_easy: { game: 'sweet_potato_volley', mode: 'ai_easy', kind: 'score', label: '군고구마 vs 찐감자 배구 · 포근(초급)' },
    sweet_potato_volley_ai_mid: { game: 'sweet_potato_volley', mode: 'ai_mid', kind: 'score', label: '군고구마 vs 찐감자 배구 · 노릇(중급)' },
    sweet_potato_volley_ai_hard: { game: 'sweet_potato_volley', mode: 'ai_hard', kind: 'score', label: '군고구마 vs 찐감자 배구 · 바삭(고급)' },
    /* 2026-12-26 Day4: 단일 보드 — 최고 점수(Math.max 병합 · detail = max_combo·perfect·orders·grade) */
    bungeoppang_flip: { game: 'bungeoppang_flip', mode: 'all', kind: 'score', label: '붕어빵 뒤집기 타이밍 · 최고 점수' },
    /* 2026-12-27 Day5: 단일 보드 — 최고 점수(Math.max 병합 · detail = best_round·correct_steps·round·cleared·grade) */
    swing_memory: { game: 'swing_memory', mode: 'all', kind: 'score', label: '보기왕 스윙 순서 기억 · 최고 점수' },
    /* 2026-12-28 Day6: 단일 보드 — 최고 점수(Math.max 병합 · detail = hole_ins·best_hole_ins·grade) */
    putting_distance: { game: 'putting_distance', mode: 'all', kind: 'score', label: '보기왕 퍼팅 거리감 챌린지 · 최고 점수' },
    /* 2026-12-29 Day7: 단일 보드 — 최고 점수(Math.max 병합 · detail = max_combo·catches·golds·grade) */
    hotpack_catch: { game: 'hotpack_catch', mode: 'all', kind: 'score', label: '보기왕 핫팩 캐치 · 최고 점수' },
    /* 2026-12-30 Day8: 단일 보드 — 최고 점수(Math.max 병합 · detail = max_combo·catches·golds·grade) */
    snow_rabbit: { game: 'snow_rabbit', mode: 'all', kind: 'score', label: '보기왕 눈토끼 잡기 · 최고 점수' },
    /* 2026-12-31 Day9: 단일 보드 — 최고 점수(Math.max 병합 · detail = max_combo·perfects·hits·grade) */
    newyear_bell: { game: 'newyear_bell', mode: 'all', kind: 'score', label: '보기왕 새해 종 치기 · 최고 점수' },
    /* 2027-01-01 Day10: 단일 보드 — 누적 승수(Math.max 병합 · detail = games·best_throws·win_rate) */
    yut_race: { game: 'yut_race', mode: 'all', kind: 'score', label: '보기왕 윷 대결 · 누적 승수' },
    /* 2027-01-02 Day11: 단일 보드 — 최고 점수(Math.max 병합 · detail = nears·flakes·golds·grade) */
    icicle_dodge: { game: 'icicle_dodge', mode: 'all', kind: 'score', label: '보기왕 고드름 피하기 · 최고 점수' }
  };
  var BOARD_IDS = Object.keys(BOARDS);

  var LOCAL_BOARD_MAP = {
    classic_snake: { modes: ['comfort', 'classic', 'speed'], kind: 'score' },
    stopwatch_5s: { modes: ['5s', '10s', 'random'], kind: 'absDiff' },
    bomb_timer: { modes: ['classic', 'free', 'speed'], kind: 'score' },
    sweet_potato_volley: { modes: ['ai_easy', 'ai_mid', 'ai_hard'], kind: 'score' },
    /* 2026-12-26 Day4: pg_records_v1.games.bungeoppang_flip 은 객체(bestScore·bestCombo·perfectCount·ordersCleared) — 아래 병합부에서 전용 처리 */
    bungeoppang_flip: { modes: ['all'], kind: 'score' },
    /* 2026-12-27 Day5: pg_records_v1.games.swing_memory 은 객체(bestRound·bestScore·bestCorrectSteps) — 아래 병합부에서 전용 처리 */
    swing_memory: { modes: ['all'], kind: 'score' },
    /* 2026-12-28 Day6: pg_records_v1.games.putting_distance 은 객체(bestScore·bestHoleIns) — 아래 병합부에서 전용 처리 */
    putting_distance: { modes: ['all'], kind: 'score' },
    /* 2026-12-29 Day7: pg_records_v1.games.hotpack_catch 은 객체(bestScore·bestCombo) — 아래 병합부에서 전용 처리 */
    hotpack_catch: { modes: ['all'], kind: 'score' },
    /* 2026-12-30 Day8: pg_records_v1.games.snow_rabbit 은 객체(bestScore·bestCombo) — 아래 병합부에서 전용 처리 */
    snow_rabbit: { modes: ['all'], kind: 'score' },
    /* 2026-12-31 Day9: pg_records_v1.games.newyear_bell 은 객체(bestScore·bestCombo) — 아래 병합부에서 전용 처리 */
    newyear_bell: { modes: ['all'], kind: 'score' },
    /* 2027-01-01 Day10: pg_records_v1.games.yut_race 은 객체(wins·games·bestThrows) — 아래 병합부에서 전용 처리 */
    yut_race: { modes: ['all'], kind: 'score' },
    /* 2027-01-02 Day11: pg_records_v1.games.icicle_dodge 은 객체(bestScore·bestNears) — 아래 병합부에서 전용 처리 */
    icicle_dodge: { modes: ['all'], kind: 'score' }
  };

  /* 사칭·운영 사칭 예약어(소문자 비교, 끝 숫자 변형 포함) */
  var RESERVED_NICKS = [
    '관리자', '운영자', '운영팀', '운영', '공식', '놀이터', '피클', '봇', '채행선', '스텝바이스텝', '스텝',
    'admin', 'administrator', 'root', 'system', 'official', 'staff', 'moderator', 'gm', 'master', 'owner',
    'bot', 'ai', 'stepbystep', 'chae', 'chaehaengseon', 'pickle', 'helpdesk', 'support'
  ];
  /* 부적절·스팸 금지어(부분 일치) */
  var BANNED_SUBSTRINGS = [
    '시발', '씨발', 'ㅅㅂ', '병신', '개새끼', '꺼져', '죽어', '섹스', '야동', '창녀', '걸레',
    'fuck', 'shit', 'bitch', 'asshole', 'nigga', 'rape', 'porn', 'sex'
  ];

  /* ───────────── 상태 ───────────── */
  var S = {
    game: 'hub',
    driver: null,
    sdkState: 'idle',      // idle | loading | ready | unavailable
    sdkError: '',
    dbState: 'unknown',    // unknown | ok | error
    dbError: '',
    dbBackoffUntil: 0,
    authReady: false,
    authUser: null,        // { uid }
    user: null,            // { uid, nickname, nicknameLower } (nickname '' = 미등록)
    profileError: '',
    mergePromise: null,
    lastResult: null,
    resultSeq: 0,
    changeCbs: [],
    mergedCbs: [],
    leaders: [],           // 현재 화면에 떠 있는 리더보드 { el, boardId }
    busy: false,
    inited: false,
    nickMode: 'register',
    deleteStage: 0,
    deleteBusy: false,
    authNotice: null        // 로그인 에러/취소/리다이렉트 미완료 안내 { kind, code, message }
  };

  /* ───────────── 유틸 ───────────── */
  function $(id) { return document.getElementById(id); }
  function qsa(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function track(name, params) {
    try { if (window.Playground && typeof window.Playground.track === 'function') window.Playground.track(name, params); } catch (e) {}
  }
  function toast(msg) {
    try { if (window.Playground && typeof window.Playground.showToast === 'function') { window.Playground.showToast(msg); return; } } catch (e) {}
    // 폴백: 간단 알림
    try {
      var el = $('pgToast');
      if (!el) { el = document.createElement('div'); el.id = 'pgToast'; el.className = 'pg-toast'; document.body.appendChild(el); }
      el.textContent = msg; el.classList.add('show');
      clearTimeout(el.__hideTimer);
      el.__hideTimer = setTimeout(function () { el.classList.remove('show'); }, 2800);
    } catch (e) {}
  }
  function ssGet(k) { try { return window.sessionStorage.getItem(k); } catch (e) { return null; } }
  function ssSet(k, v) { try { window.sessionStorage.setItem(k, v); } catch (e) {} }
  function lsGet(k) { try { return window.localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { window.localStorage.setItem(k, v); } catch (e) {} }
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function fmtShortDate(ms) {
    try {
      var d = new Date(Number(ms) || 0);
      if (isNaN(d.getTime())) return '';
      return pad2(d.getMonth() + 1) + '.' + pad2(d.getDate());
    } catch (e) { return ''; }
  }
  function fmtSec2(ms) { return (Math.max(0, Number(ms) || 0) / 1000).toFixed(2); }
  function tsToMs(ts) {
    if (!ts) return 0;
    if (typeof ts === 'number') return ts;
    if (typeof ts.toMillis === 'function') { try { return ts.toMillis(); } catch (e) { return 0; } }
    if (typeof ts.seconds === 'number') return ts.seconds * 1000 + Math.floor((ts.nanoseconds || 0) / 1e6);
    var d = new Date(ts); return isNaN(d.getTime()) ? 0 : d.getTime();
  }
  function withTimeout(promise, ms, tag) {
    return new Promise(function (resolve, reject) {
      var done = false;
      var t = setTimeout(function () {
        if (done) return; done = true;
        var err = new Error('timeout:' + (tag || ''));
        err.code = 'pg/timeout';
        reject(err);
      }, ms || 8000);
      Promise.resolve(promise).then(function (v) {
        if (done) return; done = true; clearTimeout(t); resolve(v);
      }, function (e) {
        if (done) return; done = true; clearTimeout(t); reject(e);
      });
    });
  }

  /* ───────────── 닉네임 검증(순수 함수 · 단위테스트 대상) ───────────── */
  function normalizeNick(raw) {
    var s = String(raw === null || raw === undefined ? '' : raw);
    try { if (s.normalize) s = s.normalize('NFKC'); } catch (e) {}
    return s.replace(/^\s+|\s+$/g, '');
  }
  function isReservedNick(lower) {
    var base = lower.replace(/[0-9_]+$/g, '');
    for (var i = 0; i < RESERVED_NICKS.length; i++) {
      var r = RESERVED_NICKS[i];
      if (lower === r || base === r) return true;
    }
    return false;
  }
  function hasBannedWord(lower) {
    for (var i = 0; i < BANNED_SUBSTRINGS.length; i++) {
      if (lower.indexOf(BANNED_SUBSTRINGS[i]) >= 0) return true;
    }
    return false;
  }
  /**
   * @returns {{ok:boolean, code?:string, message?:string, nickname?:string, key?:string}}
   */
  function validateNickname(raw) {
    var n = normalizeNick(raw);
    if (!n) return { ok: false, code: 'empty', message: '닉네임을 입력해 주세요.' };
    if (n.length < 2) return { ok: false, code: 'too_short', message: '닉네임은 2자 이상이어야 해요.' };
    if (n.length > 12) return { ok: false, code: 'too_long', message: '닉네임은 12자까지 쓸 수 있어요.' };
    if (!NICK_RE.test(n)) return { ok: false, code: 'charset', message: '한글·영문·숫자·밑줄(_)만 쓸 수 있어요 (공백·기호 불가).' };
    var low = n.toLowerCase();
    if (isReservedNick(low)) return { ok: false, code: 'reserved', message: '운영진·사칭으로 보일 수 있는 예약어는 쓸 수 없어요.' };
    if (hasBannedWord(low)) return { ok: false, code: 'banned', message: '부적절한 단어가 들어 있어 쓸 수 없어요.' };
    return { ok: true, nickname: n, key: low };
  }

  /* ───────────── 점수 비교(순수 함수) ───────────── */
  function isBetter(kind, nextValue, prevValue) {
    if (prevValue === null || prevValue === undefined || isNaN(Number(prevValue))) return true;
    if (kind === 'absDiff') return Number(nextValue) < Number(prevValue);
    return Number(nextValue) > Number(prevValue);
  }
  function metricFor(boardId) {
    var b = BOARDS[boardId]; if (!b) return 'score';
    return b.kind === 'absDiff' ? 'absDiffMs' : (b.kind === 'plays' ? 'plays' : 'score');
  }
  function capFor(boardId) {
    var b = BOARDS[boardId]; if (!b) return 100000;
    if (b.kind === 'absDiff') return 120000;
    if (b.game === 'classic_snake') return 20000;
    return 100000;
  }
  function sanitizeDetail(meta) {
    var out = {};
    if (!meta || typeof meta !== 'object') return out;
    var keys = Object.keys(meta).slice(0, 10);
    keys.forEach(function (k) {
      var v = meta[k];
      if (typeof v === 'number' && isFinite(v)) out[k] = Math.round(v * 1000) / 1000;
      else if (typeof v === 'boolean') out[k] = v;
      else if (typeof v === 'string') out[k] = v.slice(0, 60);
    });
    return out;
  }

  /* ───────────── 오류 메시지 ───────────── */
  function errCode(err) {
    var c = (err && err.code) || '';
    c = String(c).replace(/^(auth|firestore|storage)\//, '');
    return c || 'unknown';
  }
  function firestoreErrorInfo(err) {
    var code = errCode(err);
    var raw = String((err && err.message) || err || '');
    if (code === 'pg/timeout' || code === 'deadline-exceeded') {
      return { code: 'timeout', message: '커뮤니티 랭킹 서버 응답이 없어요(오프라인일 수 있어요).' };
    }
    if (code === 'not-found' || /does not exist|NOT_FOUND|database.*not/i.test(raw)) {
      return { code: 'db-not-enabled', message: '커뮤니티 랭킹 저장소(Firestore)가 아직 활성화되지 않았어요.' };
    }
    if (code === 'permission-denied') {
      return { code: 'permission-denied', message: '커뮤니티 랭킹 규칙이 아직 적용되지 않았거나 쓰기 대기(10초 쿨다운) 중이에요.' };
    }
    if (code === 'unavailable' || code === 'failed-precondition' || code === 'unimplemented') {
      return { code: code, message: '커뮤니티 랭킹 서버에 연결할 수 없어요.' };
    }
    if (code === 'resource-exhausted') {
      return { code: code, message: '커뮤니티 랭킹 요청이 잠시 많아요 — 잠시 후 다시 시도돼요.' };
    }
    return { code: code, message: '커뮤니티 랭킹을 불러오지 못했어요.' };
  }
  function authErrorInfo(err) {
    var code = errCode(err);
    if (code === 'popup-blocked') return { code: 'popup-blocked', message: '팝업이 차단돼 다시 로그인 창으로 이동한 방식으로 시도할게요.' };
    if (code === 'popup-closed-by-user' || code === 'cancelled-popup-request' || code === 'user-cancelled') {
      return { code: 'cancelled', message: '로그인 창을 닫았어요. 게스트로 계속 즐겨주세요.' };
    }
    if (code === 'operation-not-supported-in-this-environment') return { code: 'operation-not-supported-in-this-environment', message: '이 환경에서는 팝업 로그인이 지원되지 않아 다른 방식으로 이동할게요.' };
    if (code === 'web-storage-unsupported' || code === 'unsupported-persistence-type') return { code: code, message: '브라우저 저장소가 막혀 있어 다른 방식으로 로그인을 시도할게요.' };
    if (code === 'network-request-failed') return { code: 'network', message: '네트워크 연결을 확인해 주세요 — 게스트로 계속 즐길 수 있어요.' };
    if (code === 'unauthorized-domain') return { code: 'unauthorized-domain', message: '이 주소(도메인)는 아직 Google 로그인이 허용되지 않았어요.' };
    if (code === 'operation-not-allowed') return { code: 'operation-not-allowed', message: 'Google 로그인이 아직 활성화되지 않았어요.' };
    if (code === 'requires-recent-login') return { code: 'requires-recent-login', message: '보안을 위해 다시 로그인한 뒤 삭제해 주세요.' };
    if (code === 'invalid-credential' || code === 'account-exists-with-different-credential') return { code: code, message: '로그인 정보를 확인하지 못했어요. 다시 시도해 주세요.' };
    return { code: code, message: '로그인하지 못했어요. 잠시 후 다시 시도해 주세요.' };
  }

  /* ───────────── Firebase 드라이버 (동적 import) ───────────── */
  function createFirebaseDriver() {
    var st = { loadPromise: null, mods: null, app: null, auth: null, db: null, sdkError: null, persistence: 'unknown' };

    function load() {
      if (st.loadPromise) return st.loadPromise;
      st.loadPromise = Promise.all([
        import(CDN_BASE + 'firebase-app.js'),
        import(CDN_BASE + 'firebase-auth.js'),
        import(CDN_BASE + 'firebase-firestore.js')
      ]).then(function (mods) {
        var appMod = mods[0], authMod = mods[1], fsMod = mods[2];
        var app = appMod.initializeApp(FIREBASE_CONFIG);
        st.mods = { app: appMod, auth: authMod, fs: fsMod };
        st.app = app;
        st.auth = authMod.getAuth(app);
        try { st.db = fsMod.getFirestore(app); } catch (e) { st.db = null; }
        /* 리다이렉트 복귀에도 로그인이 유지되도록 지속성을 명시(기본 localStorage/IndexedDB 우선 →
           차단된 프라이빗 모드에서는 sessionStorage → 그래도 막히면 메모리(리다이렉트 불가, 팝업만)) */
        var persist;
        try {
          persist = authMod.setPersistence(st.auth, authMod.browserLocalPersistence).then(function () { st.persistence = 'local'; })
            .catch(function () {
              return authMod.setPersistence(st.auth, authMod.browserSessionPersistence).then(function () { st.persistence = 'session'; })
                .catch(function () {
                  return authMod.setPersistence(st.auth, authMod.inMemoryPersistence).then(function () { st.persistence = 'memory'; })
                    .catch(function () { st.persistence = 'unknown'; });
                });
            });
        } catch (e) { st.persistence = 'unknown'; persist = Promise.resolve(); }
        return persist.then(function () { return st; });
      }).catch(function (e) {
        st.sdkError = e;
        st.loadPromise = null;
        throw e;
      });
      return st.loadPromise;
    }

    function googleProvider() {
      var provider = new st.mods.auth.GoogleAuthProvider();
      try { provider.setCustomParameters({ prompt: 'select_account' }); } catch (e) {}
      return provider;
    }

    return {
      load: load,
      raw: function () { return st; },
      persistence: function () { return st.persistence; },
      onAuthStateChange: function (cb) {
        return load().then(function () {
          return st.mods.auth.onAuthStateChanged(st.auth, function (u) {
            cb(u ? { uid: u.uid } : null);
          });
        });
      },
      getRedirectResult: function () {
        return load().then(function () {
          return st.mods.auth.getRedirectResult(st.auth).then(function (res) {
            if (res && res.user) return { uid: res.user.uid, method: 'redirect' };
            return null;
          });
        });
      },
      signInPopup: function () {
        return load().then(function () {
          return st.mods.auth.signInWithPopup(st.auth, googleProvider()).then(function (cred) {
            return { uid: cred.user.uid };
          });
        });
      },
      signInRedirect: function () {
        return load().then(function () {
          return st.mods.auth.signInWithRedirect(st.auth, googleProvider());
        });
      },
      signOut: function () {
        return load().then(function () { return st.mods.auth.signOut(st.auth); });
      },
      loadProfile: function (uid) {
        return load().then(function () {
          var fs = st.mods.fs;
          return withTimeout(fs.getDoc(fs.doc(st.db, 'users', uid)), TIMEOUT_READ, 'profile').then(function (snap) {
            if (!snap.exists()) return null;
            var d = snap.data() || {};
            return { nickname: String(d.nickname || ''), nicknameLower: String(d.nicknameLower || String(d.nickname || '').toLowerCase()) };
          });
        });
      },
      registerNickname: function (args) {
        // args: { uid, nickname, lower, prevLower }
        return load().then(function () {
          var fs = st.mods.fs, db = st.db;
          var nickRef = fs.doc(db, 'nicknames', args.lower);
          var userRef = fs.doc(db, 'users', args.uid);
          var result = null;
          return withTimeout(fs.runTransaction(db, function (tx) {
            return tx.get(nickRef).then(function (nickSnap) {
              if (nickSnap.exists() && nickSnap.data() && nickSnap.data().uid && nickSnap.data().uid !== args.uid) {
                var err = new Error('nickname-taken');
                err.code = 'pg/nickname-taken';
                throw err;
              }
              return tx.get(userRef).then(function (userSnap) {
                var prev = userSnap.exists() ? (userSnap.data() || {}) : null;
                if (prev && prev.nicknameLower && prev.nicknameLower !== args.lower) {
                  tx.delete(fs.doc(db, 'nicknames', prev.nicknameLower));
                }
                tx.set(nickRef, { uid: args.uid, nickname: args.nickname, createdAt: fs.serverTimestamp() });
                if (prev) {
                  tx.update(userRef, {
                    nickname: args.nickname, nicknameLower: args.lower,
                    provider: 'google', updatedAt: fs.serverTimestamp()
                  });
                } else {
                  tx.set(userRef, {
                    nickname: args.nickname, nicknameLower: args.lower,
                    provider: 'google', createdAt: fs.serverTimestamp(), updatedAt: fs.serverTimestamp()
                  });
                }
                result = { nickname: args.nickname, nicknameLower: args.lower };
              });
            });
          }), TIMEOUT_WRITE, 'nickname').then(function () { return result; });
        });
      },
      submitScore: function (args) {
        // args: { uid, nickname, boardId, mode, payload }
        return load().then(function () {
          var fs = st.mods.fs, db = st.db;
          var ref = fs.doc(db, 'scores', args.boardId, 'entries', args.uid);
          var b = BOARDS[args.boardId];
          var kind = b ? b.kind : 'score';
          var result = null;
          return withTimeout(fs.runTransaction(db, function (tx) {
            result = null;
            return tx.get(ref).then(function (snap) {
              var p = args.payload;
              var base = {
                uid: args.uid, nickname: args.nickname, mode: args.mode,
                metric: p.metric, value: p.value, score: p.score, absDiffMs: p.absDiffMs,
                grade: p.grade || '', revived: !!p.revived, detail: p.detail || {}
              };
              if (!snap.exists()) {
                tx.set(ref, Object.assign({}, base, { createdAt: fs.serverTimestamp(), updatedAt: fs.serverTimestamp() }));
                result = { status: 'created', prev: null };
                return;
              }
              var prevData = snap.data() || {};
              var prev = entryFromDoc(prevData);
              if (!isBetter(kind, p.value, prev.value)) {
                result = { status: 'not_improved', prev: prev };
                return;
              }
              var prevMs = tsToMs(prevData.updatedAt);
              var nowMs = Date.now();
              if (prevMs && (nowMs - prevMs) < COOLDOWN_MS && (nowMs - prevMs) > -2000) {
                result = { status: 'cooldown', prev: prev, waitMs: Math.max(500, COOLDOWN_MS - (nowMs - prevMs)) };
                return;
              }
              tx.update(ref, Object.assign({}, base, { updatedAt: fs.serverTimestamp() }));
              result = { status: 'updated', prev: prev };
            });
          }), TIMEOUT_WRITE, 'score').then(function () { return result || { status: 'error', code: 'empty-result' }; });
        });
      },
      fetchTop: function (args) {
        return load().then(function () {
          var fs = st.mods.fs, db = st.db;
          var b = BOARDS[args.boardId];
          var dir = b && b.kind === 'absDiff' ? 'asc' : 'desc';
          var q = fs.query(fs.collection(db, 'scores', args.boardId, 'entries'), fs.orderBy('value', dir), fs.limit(args.limit || 10));
          return withTimeout(fs.getDocs(q), TIMEOUT_READ, 'top').then(function (snap) {
            var out = [];
            snap.forEach(function (doc) {
              var e = entryFromDoc(doc.data() || {});
              e.uid = doc.id;
              out.push(e);
            });
            return { entries: out };
          });
        });
      },
      deleteAccountData: function (args) {
        // args: { uid, lower } — 문서 일괄 삭제 후 Auth 계정 삭제(실패 시 계정 삭제 중단)
        return load().then(function () {
          var fs = st.mods.fs, db = st.db, authMod = st.mods.auth, auth = st.auth;
          var chain = Promise.resolve();
          BOARD_IDS.forEach(function (boardId) {
            chain = chain.then(function () {
              return withTimeout(fs.deleteDoc(fs.doc(db, 'scores', boardId, 'entries', args.uid)), TIMEOUT_WRITE, 'delete');
            });
          });
          chain = chain.then(function () {
            return withTimeout(fs.deleteDoc(fs.doc(db, 'users', args.uid)), TIMEOUT_WRITE, 'delete');
          }).then(function () {
            if (args.lower) return withTimeout(fs.deleteDoc(fs.doc(db, 'nicknames', args.lower)), TIMEOUT_WRITE, 'delete');
          }).then(function () {
            var u = auth.currentUser;
            if (!u) return null;
            return authMod.deleteUser(u).catch(function (e) {
              if (e && e.code === 'auth/requires-recent-login') {
                return authMod.reauthenticateWithPopup(u, googleProvider()).then(function () {
                  return authMod.deleteUser(u);
                });
              }
              throw e;
            });
          });
          return chain;
        });
      }
    };
  }

  function entryFromDoc(d) {
    return {
      uid: d.uid || '', nickname: String(d.nickname || ''), mode: String(d.mode || ''),
      metric: String(d.metric || ''), value: Number(d.value) || 0, score: Number(d.score) || 0,
      absDiffMs: Number(d.absDiffMs) || 0, grade: String(d.grade || ''), revived: !!d.revived,
      detail: (d.detail && typeof d.detail === 'object') ? d.detail : {},
      createdAt: tsToMs(d.createdAt), updatedAt: tsToMs(d.updatedAt)
    };
  }

  /* ───────────── 상태 변경 알림 ───────────── */
  function emitChange() {
    S.changeCbs.forEach(function (cb) { try { cb(getPublicState()); } catch (e) {} });
  }
  function emitRecordsMerged() {
    S.mergedCbs.forEach(function (cb) { try { cb(); } catch (e) {} });
  }
  function getPublicState() {
    return {
      version: VERSION, game: S.game, sdk: S.sdkState, db: S.dbState, authReady: S.authReady,
      environment: {
        inapp: !!ENV.inapp, app: ENV.appName || '', isAndroid: !!ENV.isAndroid, isIOS: !!ENV.isIOS,
        browser: ENV.browser || '', standaloneMobile: !!ENV.standaloneMobile
      },
      persistence: S.persistence || '',
      authNotice: S.authNotice ? { kind: S.authNotice.kind, code: S.authNotice.code, message: S.authNotice.message } : null,
      user: S.user ? { uid: S.user.uid, nickname: S.user.nickname || '', nicknameLower: S.user.nicknameLower || '' } : null,
      lastResult: S.lastResult ? {
        status: S.lastResult.status, boardId: S.lastResult.boardId,
        rank: S.lastResult.rank === undefined ? null : S.lastResult.rank,
        message: S.lastResult.message || ''
      } : null,
      lastError: S.sdkError || S.dbError || ''
    };
  }

  /* ───────────── 리다이렉트 복귀 처리 ───────────── */
  function readRedirectPending() {
    var raw = ssGet(SS_REDIRECT_PENDING);
    if (!raw) return null;
    try {
      var o = JSON.parse(raw);
      if (!o || typeof o !== 'object') return null;
      var age = Date.now() - Number(o.at || 0);
      if (isNaN(age) || age < 0 || age > REDIRECT_PENDING_TTL) return null;
      return o;
    } catch (e) { return null; }
  }
  function clearRedirectPending() { try { window.sessionStorage.removeItem(SS_REDIRECT_PENDING); } catch (e) {} }
  function setAuthNotice(kind, code, message) {
    S.authNotice = { kind: kind || 'error', code: code || '', message: message || '' };
  }
  function clearAuthNotice() { S.authNotice = null; }

  function handleRedirectResult(d) {
    var pending = readRedirectPending();
    return Promise.resolve().then(function () { return d.getRedirectResult(); }).then(function (res) {
      clearRedirectPending();
      if (res && res.uid) {
        clearAuthNotice();
        track('auth_signin_success', { method: 'redirect' });
        return;
      }
      /* 리다이렉트로 나갔다가 로그인을 완료하지 못하고 돌아온 경우(뒤로가기·차단 등) → 1회 안내 */
      if (pending && !S.authUser) {
        var msg = (ENV.isMobile
          ? 'Google 로그인을 완료하지 못하고 돌아왔어요. 다시 시도하거나 크롬/Safari 주소창에 주소를 붙여넣어 열어 주세요.'
          : 'Google 로그인을 완료하지 못하고 돌아왔어요. 다시 시도해 주세요.');
        setAuthNotice('redirect-incomplete', 'redirect-incomplete', msg);
        toast(msg);
        track('auth_redirect_incomplete', { game: S.game });
        renderAll();
      }
    }).catch(function (e) {
      clearRedirectPending();
      var info = authErrorInfo(e);
      setAuthNotice('error', info.code, info.message);
      toast(info.message);
      track('auth_signin_fail', { code: info.code, method: 'redirect' });
      renderAll();
    });
  }

  /* ───────────── 드라이버 연결 ───────────── */
  function initDriver() {
    if (S.driver) return;
    if (window.__PG_AUTH_MOCK__ && typeof window.__PG_AUTH_MOCK__ === 'object') {
      S.driver = window.__PG_AUTH_MOCK__;
      S.mock = true;
    } else {
      S.driver = createFirebaseDriver();
      S.mock = false;
    }
    S.sdkState = 'loading';
    var d = S.driver;
    var start = d.load ? d.load() : Promise.resolve();
    Promise.resolve(start).then(function () {
      S.sdkState = 'ready';
      S.sdkError = '';
      try { S.persistence = (typeof d.persistence === 'function') ? d.persistence() : (S.mock ? 'mock' : 'unknown'); } catch (e) { S.persistence = 'unknown'; }
      // redirect 로그인 결과 처리(성공·실패·미완료 복귀 안내까지)
      if (typeof d.getRedirectResult === 'function') handleRedirectResult(d);
      return d.onAuthStateChange(handleAuthUser);
    }).catch(function (e) {
      S.sdkState = 'unavailable';
      S.sdkError = 'Firebase SDK를 불러오지 못했어요(오프라인 등). 게스트로 계속 즐겨주세요.';
      S.authReady = true;
      renderAll();
      track('auth_sdk_error', { code: errCode(e) });
    });
  }

  function handleAuthUser(user) {
    S.authReady = true;
    if (!user || !user.uid) {
      S.authUser = null;
      S.user = null;
      S.profileError = '';
      renderAll();
      emitChange();
      return;
    }
    clearRedirectPending();
    clearAuthNotice();
    var uid = user.uid;
    S.authUser = { uid: uid };
    track('auth_state', { signed_in: 1 });
    var d = S.driver;
    Promise.resolve().then(function () { return d.loadProfile(uid); }).then(function (profile) {
      if (!S.authUser || S.authUser.uid !== uid) return;
      if (profile && profile.nickname) {
        S.user = { uid: uid, nickname: profile.nickname, nicknameLower: profile.nicknameLower || profile.nickname.toLowerCase() };
        S.profileError = '';
        S.dbState = 'ok';
        renderAll();
        emitChange();
        mergeLocalRecordsOnce();
        // 로그인 직전 게스트 결과창에서 눌렀다면 그 결과를 바로 다시 동기화
        if (S.lastResult && S.lastResult.status === 'guest' && S.lastResult.pending) {
          var pendingRes = S.lastResult.pending;
          S.lastResult = null;
          reportResult(pendingRes);
        }
      } else {
        // 최초 로그인: 프로필 없음 → 닉네임 등록 모달
        S.user = { uid: uid, nickname: '', nicknameLower: '' };
        S.profileError = '';
        S.dbState = 'ok';
        renderAll();
        emitChange();
        openNicknameModal({ rename: false, auto: true });
      }
    }).catch(function (e) {
      if (!S.authUser || S.authUser.uid !== uid) return;
      var info = firestoreErrorInfo(e);
      S.user = { uid: uid, nickname: '', nicknameLower: '' };
      S.profileError = info.message;
      noteDbError(info);
      renderAll();
      emitChange();
    });
  }

  function noteDbError(info) {
    S.dbState = 'error';
    S.dbError = (info && info.message) || '커뮤니티 랭킹 서버에 연결할 수 없어요.';
    S.dbErrorCode = (info && info.code) || 'unknown';
    S.dbBackoffUntil = Date.now() + DB_BACKOFF_MS;
    track('leaderboard_error', { code: S.dbErrorCode, where: 'db' });
  }
  function dbUsable() {
    if (S.sdkState !== 'ready') return false;
    if (S.dbState === 'error' && Date.now() < S.dbBackoffUntil) return false;
    return true;
  }

  /* ───────────── 로그인/로그아웃 ───────────── */
  function signIn(ev) {
    if (S.busy) return Promise.resolve({ ok: false, code: 'busy' });
    /* 인앱 WebView는 Google OAuth 세션을 공유하지 못해 아이디 입력/차단으로 막힘 → 진행하지 않고 탈출 안내 */
    if (ENV.inapp) {
      track('auth_inapp_block', { game: S.game, app: (ENV.appName || 'inapp').slice(0, 30) });
      openInappModal();
      return Promise.resolve({ ok: false, code: 'inapp', inapp: true });
    }
    if (S.sdkState === 'unavailable') {
      toast('로그인 서버에 연결할 수 없어요. 게스트로 계속 즐겨주세요.');
      renderAll();
      return Promise.resolve({ ok: false, code: 'sdk_unavailable' });
    }
    S.busy = true;
    clearAuthNotice();
    track('auth_signin_click', { game: S.game });
    setButtonsBusy(true);
    var d = S.driver;
    var p = Promise.resolve().then(function () { return d.load ? d.load() : null; }).then(function () {
      return d.signInPopup();
    }).then(function (res) {
      S.busy = false; setButtonsBusy(false);
      clearRedirectPending();
      clearAuthNotice();
      track('auth_signin_success', { method: 'popup' });
      return { ok: true, method: 'popup', uid: res && res.uid };
    }).catch(function (e) {
      var rawCode = errCode(e);
      var info = authErrorInfo(e);
      /* 팝업 차단/미지원/저장소 막힘/네트워크 실패 → 리다이렉트 자동 폴백 (취소(cancelled)는 사용자 의사이므로 폴백 금지) */
      if (POPUP_REDIRECT_FALLBACK_CODES.indexOf(rawCode) >= 0) {
        track('auth_signin_fallback_redirect', { code: rawCode });
        /* 메모리 지속성만 가능한 브라우저에서는 리다이렉트 복귀 후 로그인이 유지되지 않음 → 폴백 불가 안내 */
        if (S.persistence === 'memory') {
          S.busy = false; setButtonsBusy(false);
          var memMsg = '이 브라우저에서는 팝업과 이동식 로그인이 모두 막혀 있어요. 크롬/Safari에서 열어 로그인해 주세요.';
          setAuthNotice('error', 'storage-limited', memMsg);
          toast(memMsg);
          track('auth_signin_fail', { code: 'storage-limited', method: 'popup' });
          renderAll();
          return { ok: false, code: 'storage-limited', message: memMsg };
        }
        try { ssSet(SS_REDIRECT_PENDING, JSON.stringify({ at: Date.now(), code: rawCode })); } catch (e0) {}
        return Promise.resolve().then(function () { return d.signInRedirect(); }).then(function () {
          S.busy = false; setButtonsBusy(false);
          return { ok: true, method: 'redirect' };
        }).catch(function (e2) {
          S.busy = false; setButtonsBusy(false);
          clearRedirectPending();
          var info2 = authErrorInfo(e2);
          setAuthNotice('error', info2.code, info2.message);
          track('auth_signin_fail', { code: info2.code, method: 'redirect' });
          toast(info2.message);
          renderAll();
          return { ok: false, code: info2.code, message: info2.message };
        });
      }
      S.busy = false; setButtonsBusy(false);
      setAuthNotice(info.code === 'cancelled' ? 'cancel' : 'error', info.code, info.message);
      track('auth_signin_fail', { code: info.code, method: 'popup' });
      toast(info.message);
      renderAll();
      return { ok: false, code: info.code, message: info.message };
    });
    return p;
  }

  function signOut() {
    if (!S.driver) return Promise.resolve();
    track('auth_logout', {});
    return Promise.resolve().then(function () { return S.driver.signOut(); }).then(function () {
      S.authUser = null; S.user = null; S.lastResult = null;
      closeModal('pgAuthProfileModal');
      toast('로그아웃했어요. 게스트로 계속 즐길 수 있어요.');
      renderAll(); emitChange();
      return { ok: true };
    }).catch(function (e) {
      toast(authErrorInfo(e).message);
      return { ok: false, code: errCode(e) };
    });
  }

  function setButtonsBusy(busy) {
    qsa('[data-pg-au-signin]').forEach(function (b) {
      b.disabled = !!busy;
      var lbl = b.querySelector('.pg-au-gbtn-label');
      if (lbl) lbl.textContent = busy ? '연결 중…' : 'Google로 계속하기';
    });
  }

  /* ───────────── 인앱 브라우저 탈출(크롬으로 열기 · 주소 복사) ───────────── */
  function pageUrl() { try { return String(location.href || ''); } catch (e) { return ''; } }
  function chromeIntentUrl() {
    var u;
    try { u = new URL(location.href); } catch (e) { return ''; }
    if (u.protocol !== 'https:' && u.protocol !== 'http:') return '';
    var scheme = u.protocol.replace(':', '');
    /* 현재 path/query 보존. hash는 intent 문법상 #Intent; 앞에 둘 수 없어 fallback URL(브라우저가 그대로 열 때)에만 유지 */
    var rest = u.host + u.pathname + u.search;
    return 'intent://' + rest + '#Intent;scheme=' + scheme + ';package=com.android.chrome;S.browser_fallback_url=' + encodeURIComponent(u.href) + ';end';
  }
  function chromeIosUrl() {
    var u;
    try { u = new URL(location.href); } catch (e) { return ''; }
    if (u.protocol !== 'https:' && u.protocol !== 'http:') return '';
    return 'googlechrome' + (u.protocol === 'https:' ? 's' : '') + '://' + u.host + u.pathname + u.search;
  }
  function copyText(text) {
    return new Promise(function (resolve) {
      function fallback() {
        try {
          var ta = document.createElement('textarea');
          ta.value = text; ta.setAttribute('readonly', '');
          ta.style.position = 'fixed'; ta.style.top = '-1000px'; ta.style.opacity = '0';
          document.body.appendChild(ta);
          try { ta.focus(); ta.select(); ta.setSelectionRange(0, text.length); } catch (e) {}
          var ok = false;
          try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
          if (ta.parentNode) ta.parentNode.removeChild(ta);
          resolve(!!ok);
        } catch (e) { resolve(false); }
      }
      try {
        if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
          navigator.clipboard.writeText(text).then(function () { resolve(true); }, function () { fallback(); });
          return;
        }
      } catch (e) {}
      fallback();
    });
  }
  function selectNodeText(el) {
    try {
      var r = document.createRange(); r.selectNodeContents(el);
      var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r);
    } catch (e) {}
  }
  function findUrlNode(btn) {
    var modal = $('pgAuthInappModal');
    if (modal && modal.classList.contains('open')) return $('pgAuthInappUrl');
    var p = btn && btn.parentNode && btn.parentNode.parentNode;
    if (p && p.querySelector) return p.querySelector('[data-pg-inapp-url]');
    return null;
  }
  function onCopyClick(btn) {
    var url = pageUrl();
    copyText(url).then(function (ok) {
      track('auth_inapp_copy', { ok: ok ? 1 : 0, game: S.game });
      if (ok) {
        var prev = btn.getAttribute('data-label') || btn.textContent;
        btn.setAttribute('data-label', prev);
        btn.textContent = '복사됨 ✓';
        btn.classList.add('copied');
        toast('주소를 복사했어요. 크롬/Safari 주소창에 붙여넣어 열어 주세요.');
        setTimeout(function () { btn.textContent = prev; btn.classList.remove('copied'); }, 2200);
      } else {
        var node = findUrlNode(btn);
        if (node) selectNodeText(node);
        toast('자동 복사가 안 돼요 — 표시된 주소를 길게 눌러 복사해 주세요.');
      }
    });
  }
  function escapeGuideText(forInapp) {
    if (forInapp) {
      if (ENV.isIOS) return 'Safari 앱을 열고 주소창에 위 주소를 붙여넣으면 터치 한 번으로 로그인돼요.';
      if (ENV.isAndroid) return '크롬이 안 열리면 「주소 복사」 후 크롬 주소창에 붙여넣어 주세요.';
      return '기본 브라우저(크롬·Safari)에서 열면 터치 한 번으로 로그인돼요.';
    }
    if (ENV.isIOS) return '팝업 차단이 켜져 있으면 Safari 설정에서 해제하거나, 「크롬으로 열기」 또는 주소를 복사해 새 탭에서 열어 보세요.';
    if (ENV.isAndroid) return '「크롬으로 열기」나 주소 복사 후 다른 브라우저에서 열어 보세요.';
    return '';
  }
  function buildEscapeActions(forInapp) {
    var row = document.createElement('div');
    row.className = 'pg-au-inapp-actions';
    var linkHref = '';
    if (ENV.isAndroid) linkHref = chromeIntentUrl();
    else if (ENV.isIOS && !forInapp) linkHref = chromeIosUrl();
    if (linkHref) {
      var a = document.createElement('a');
      a.className = 'pg-au-escape-link';
      a.setAttribute('data-pg-inapp-chrome', '1');
      a.href = linkHref;
      a.textContent = '크롬으로 열기';
      a.addEventListener('click', function () { track('auth_inapp_open_chrome', { game: S.game }); });
      row.appendChild(a);
    }
    var cp = document.createElement('button');
    cp.type = 'button';
    cp.className = 'pg-au-escape-btn';
    cp.setAttribute('data-pg-inapp-copy', '1');
    cp.textContent = '주소 복사';
    cp.addEventListener('click', function () { onCopyClick(cp); });
    row.appendChild(cp);
    return row;
  }
  function buildInappBanner() {
    var box = document.createElement('div');
    box.className = 'pg-au-inapp';
    box.setAttribute('data-pg-inapp-banner', '1');
    var t = document.createElement('p');
    t.className = 'pg-au-inapp-text';
    t.textContent = '📱 ' + INAPP_MSG;
    box.appendChild(t);
    var url = document.createElement('p');
    url.className = 'pg-au-inapp-url';
    url.setAttribute('data-pg-inapp-url', '1');
    url.textContent = pageUrl();
    box.appendChild(url);
    box.appendChild(buildEscapeActions(true));
    var guide = document.createElement('p');
    guide.className = 'pg-au-inapp-guide';
    guide.textContent = escapeGuideText(true);
    box.appendChild(guide);
    return box;
  }
  function buildNoticeBox() {
    var n = S.authNotice || { kind: 'error', message: '' };
    var box = document.createElement('div');
    box.className = 'pg-au-notice';
    box.setAttribute('data-pg-auth-notice', n.kind || 'error');
    var t = document.createElement('p');
    t.className = 'pg-au-notice-text';
    t.textContent = '⚠️ ' + (n.message || '로그인하지 못했어요.');
    box.appendChild(t);
    if (ENV.isMobile) {
      box.appendChild(buildEscapeActions(false));
      var g = document.createElement('p');
      g.className = 'pg-au-inapp-guide';
      g.textContent = escapeGuideText(false);
      if (g.textContent) box.appendChild(g);
      var u = document.createElement('p');
      u.className = 'pg-au-inapp-url';
      u.setAttribute('data-pg-inapp-url', '1');
      u.textContent = pageUrl();
      box.appendChild(u);
    }
    return box;
  }
  function openInappModal() {
    var modal = $('pgAuthInappModal');
    if (!modal) { ensureInappBanner(); return; }
    var urlEl = $('pgAuthInappUrl'); if (urlEl) urlEl.textContent = pageUrl();
    var actions = $('pgAuthInappActions');
    if (actions) { actions.innerHTML = ''; actions.appendChild(buildEscapeActions(true)); }
    var guide = $('pgAuthInappGuide');
    if (guide) { guide.textContent = escapeGuideText(true); guide.hidden = !guide.textContent; }
    openModal('pgAuthInappModal');
    track('auth_inapp_modal_open', { game: S.game });
  }
  function ensureInappBanner() {
    if (!ENV.inapp) return;
    if ($('pgAuthInappBanner')) return;
    if (qsa('[data-pg-auth-panel]').length) return;   // 게임 페이지는 로그인 패널이 배너를 직접 렌더
    var main = document.querySelector('main') || document.body;
    if (!main) return;
    var banner = buildInappBanner();
    banner.id = 'pgAuthInappBanner';
    main.insertBefore(banner, main.firstChild);
  }

  /* ───────────── 닉네임 등록 모달 ───────────── */
  function openNicknameModal(opts) {
    opts = opts || {};
    if (!S.user) return;
    S.nickMode = opts.rename ? 'rename' : 'register';
    var modal = $('pgAuthNickModal'); if (!modal) return;
    $('pgAuthNickTitle').textContent = opts.rename ? '🏷️ 닉네임 변경' : '🏷️ 랭킹 닉네임 등록';
    $('pgAuthNickDesc').textContent = opts.rename
      ? '새 닉네임을 입력해 주세요. 2~12자 한글·영문·숫자·밑줄(_) · 사칭·금지어 불가.'
      : '커뮤니티 랭킹에 표시될 닉네임이에요. 최초 1회만 정하면 돼요. (2~12자 한글·영문·숫자·_)';
    var input = $('pgAuthNickInput');
    input.value = opts.rename ? (S.user.nickname || '') : '';
    setNickMsg('', '');
    $('pgAuthNickSubmit').textContent = opts.rename ? '닉네임 변경' : '등록하고 시작하기';
    $('pgAuthNickSubmit').disabled = false;
    $('pgAuthNickLater').textContent = opts.rename ? '취소' : '나중에 (로컬만 저장)';
    openModal('pgAuthNickModal');
    setTimeout(function () { try { input.focus(); } catch (e) {} }, 60);
  }

  function setNickMsg(text, cls) {
    var el = $('pgAuthNickMsg'); if (!el) return;
    el.textContent = text || '';
    el.className = 'pg-au-msg' + (cls ? ' ' + cls : '');
  }

  function onNickInput() {
    var v = validateNickname($('pgAuthNickInput').value);
    if (!$('pgAuthNickInput').value) { setNickMsg('', ''); return; }
    if (v.ok) setNickMsg('✓ 사용할 수 있는 닉네임 형식이에요 (중복은 등록 시 확인해요)', 'ok');
    else setNickMsg(v.message, 'err');
  }

  function submitNickname() {
    if (!S.user || S.busy) return Promise.resolve();
    var v = validateNickname($('pgAuthNickInput').value);
    if (!v.ok) { setNickMsg(v.message, 'err'); track('auth_nickname_invalid', { code: v.code }); return Promise.resolve(); }
    if (S.sdkState !== 'ready') { setNickMsg('지금은 로그인 서버에 연결할 수 없어요. 잠시 후 다시 시도해 주세요.', 'err'); return Promise.resolve(); }
    S.busy = true;
    var btn = $('pgAuthNickSubmit'); var prevLabel = btn.textContent; btn.disabled = true; btn.textContent = '확인 중…';
    var d = S.driver;
    var prevLower = S.user.nicknameLower || '';
    return Promise.resolve().then(function () {
      return d.registerNickname({ uid: S.user.uid, nickname: v.nickname, lower: v.key, prevLower: prevLower });
    }).then(function (res) {
      S.busy = false; btn.disabled = false; btn.textContent = prevLabel;
      S.user.nickname = v.nickname; S.user.nicknameLower = v.key; S.dbState = 'ok';
      closeModal('pgAuthNickModal');
      toast('닉네임 「' + v.nickname + '」 등록 완료! 커뮤니티 랭킹에 참여할 수 있어요.');
      track('auth_nickname_submit', { result: S.nickMode, ok: 1 });
      renderAll(); emitChange();
      mergeLocalRecordsOnce();
      // 닉네임 등록 전에 발생한 결과(또는 게스트 결과)가 있으면 다시 동기화 시도
      if (S.lastResult && (S.lastResult.status === 'needs_nickname' || S.lastResult.status === 'guest') && S.lastResult.pending) {
        var pending = S.lastResult.pending;
        S.lastResult = null;
        reportResult(pending);
      }
    }).catch(function (e) {
      S.busy = false; btn.disabled = false; btn.textContent = prevLabel;
      var code = errCode(e);
      if (code === 'pg/nickname-taken') {
        setNickMsg('이미 사용 중인 닉네임이에요. 다른 닉네임을 입력해 주세요.', 'err');
        track('auth_nickname_submit', { result: S.nickMode, ok: 0, code: 'taken' });
      } else if (code === 'permission-denied') {
        setNickMsg('닉네임을 저장하지 못했어요 — 랭킹 저장소 규칙이 아직 적용되지 않았을 수 있어요.', 'err');
        track('auth_nickname_submit', { result: S.nickMode, ok: 0, code: code });
      } else {
        var info = firestoreErrorInfo(e);
        setNickMsg(info.message + ' 잠시 후 다시 시도해 주세요.', 'err');
        track('auth_nickname_submit', { result: S.nickMode, ok: 0, code: info.code });
      }
    });
  }

  /* ───────────── 계정·기록 즉시 삭제(2단계 확인) ───────────── */
  function openDeleteFlow() {
    S.deleteStage = 1;
    S.deleteBusy = false;
    $('pgAuthDeleteZone').hidden = false;
    $('pgAuthDeleteWarn').textContent = '정말 삭제할까요? 서버의 닉네임·커뮤니티 랭킹 기록·계정 연결이 즉시 삭제되며 되돌릴 수 없어요. (이 기기의 로컬 기록은 남아요)';
    $('pgAuthDeleteConfirm').hidden = false;
    $('pgAuthDeleteConfirm').textContent = '삭제 진행 (한 번 더 확인)';
    $('pgAuthDeleteConfirm').disabled = false;
    track('auth_delete_step', { stage: 1 });
  }
  function confirmDelete() {
    if (S.deleteBusy || !S.user) return;
    if (S.deleteStage < 2) {
      S.deleteStage = 2;
      $('pgAuthDeleteWarn').textContent = '마지막 확인 — 아래 「영구 삭제 실행」을 누르면 즉시 서버 기록과 Google 계정 연결이 삭제됩니다. 되돌릴 수 없어요.';
      $('pgAuthDeleteConfirm').textContent = '영구 삭제 실행';
      track('auth_delete_step', { stage: 2 });
      return;
    }
    S.deleteBusy = true;
    var btn = $('pgAuthDeleteConfirm'); btn.disabled = true; btn.textContent = '삭제 중…';
    var uid = S.user.uid, lower = S.user.nicknameLower || '';
    track('auth_delete_confirm', {});
    Promise.resolve().then(function () {
      return S.driver.deleteAccountData({ uid: uid, lower: lower });
    }).then(function () {
      S.deleteBusy = false;
      S.authUser = null; S.user = null; S.lastResult = null; S.deleteStage = 0;
      closeModal('pgAuthProfileModal');
      toast('계정과 기록이 즉시 삭제됐어요. 게스트로 계속 즐길 수 있어요.');
      track('auth_delete_success', {});
      renderAll(); emitChange();
    }).catch(function (e) {
      S.deleteBusy = false; btn.disabled = false; btn.textContent = '영구 삭제 실행';
      var info = errCode(e) === 'requires-recent-login' ? authErrorInfo(e) : firestoreErrorInfo(e);
      $('pgAuthDeleteWarn').textContent = '⚠️ ' + info.message + (errCode(e) === 'requires-recent-login'
        ? ' (기록 삭제는 끝났어요. 다시 로그인하면 계정 연결을 마저 삭제할 수 있어요.)'
        : ' 삭제가 끝나지 않았어요. 잠시 후 다시 시도해 주세요.');
      track('auth_delete_fail', { code: info.code });
    });
  }

  /* ───────────── 결과 보고 · 랭킹 동기화 ───────────── */
  function buildPayload(boardId, r) {
    var b = BOARDS[boardId];
    var revived = !!(r && r.revived);
    var detail = sanitizeDetail(r && r.meta);
    if (b.kind === 'absDiff') {
      var abs = Math.max(0, Math.round(Number(r.absDiffMs) || 0));
      if (abs > capFor(boardId)) abs = capFor(boardId);
      return { metric: 'absDiffMs', value: abs, score: 0, absDiffMs: abs, grade: String((r && r.grade) || detail.grade || '').slice(0, 6), revived: revived, detail: detail };
    }
    var sc = Math.max(0, Math.floor(Number(r && r.score) || 0));
    if (sc > capFor(boardId)) sc = capFor(boardId);
    return { metric: metricFor(boardId), value: sc, score: b.kind === 'plays' ? 0 : sc, absDiffMs: 0, grade: '', revived: revived, detail: detail };
  }

  /**
   * 보드에 기록 제출(트랜잭션). 반환:
   *  { status: 'created'|'updated'|'not_improved'|'cooldown'|'no_nickname'|'unavailable'|'error', prev?, waitMs?, code?, message? }
   */
  function submitToBoard(boardId, payload) {
    if (!BOARDS[boardId]) return Promise.resolve({ status: 'error', code: 'bad-board', message: '알 수 없는 게임이에요.' });
    if (S.sdkState === 'unavailable') return Promise.resolve({ status: 'unavailable', message: '로그인 서버에 연결할 수 없어요 — 기록은 이 기기에 저장됐어요.' });
    if (!S.user) return Promise.resolve({ status: 'no_nickname' });
    if (!S.user.nickname) return Promise.resolve({ status: 'no_nickname' });
    if (!dbUsable()) return Promise.resolve({ status: 'error', code: S.dbErrorCode || 'db-error', message: S.dbError || '커뮤니티 랭킹 서버에 연결할 수 없어요.' });
    var b = BOARDS[boardId];
    var args = { uid: S.user.uid, nickname: S.user.nickname, boardId: boardId, mode: b.mode, payload: payload };
    return Promise.resolve().then(function () { return S.driver.submitScore(args); }).then(function (res) {
      if (res && (res.status === 'created' || res.status === 'updated' || res.status === 'not_improved' || res.status === 'cooldown')) {
        S.dbState = 'ok'; S.dbError = '';
      }
      return res;
    }).catch(function (e) {
      var info = firestoreErrorInfo(e);
      if (info.code === 'permission-denied') {
        // 하향 덮어쓰기 금지·10초 쿨다운 규칙에 걸렸을 수 있음 → 쿨다운으로 간주해 1회 재시도
        return { status: 'cooldown', waitMs: COOLDOWN_MS, code: info.code };
      }
      if (info.code === 'timeout' || info.code === 'db-not-enabled' || info.code === 'unavailable') noteDbError(info);
      return { status: 'error', code: info.code, message: info.message };
    });
  }

  function resolveRank(boardId, value) {
    // 상위 100명 안에서 내 순위 확인 (커뮤니티 기록 기준)
    if (!S.user || !dbUsable()) return Promise.resolve(null);
    return Promise.resolve().then(function () {
      return S.driver.fetchTop({ boardId: boardId, limit: 100 });
    }).then(function (res) {
      var list = (res && res.entries) || [];
      for (var i = 0; i < list.length; i++) {
        if (list[i].uid === S.user.uid) return i + 1;
      }
      return null;
    }).catch(function () { return null; });
  }

  /**
   * 게임 결과를 커뮤니티 랭킹에 보고.
   * opts: { boardId, score, absDiffMs, grade, meta, revived, _retried }
   */
  function reportResult(opts) {
    opts = opts || {};
    var boardId = opts.boardId;
    if (!BOARDS[boardId]) return Promise.resolve({ status: 'error', code: 'bad-board' });
    var payload = buildPayload(boardId, opts);
    var reqId = ++S.resultSeq;

    if (!S.user) {
      S.lastResult = { status: 'guest', boardId: boardId, pending: opts };
      renderResultSlots();
      return Promise.resolve({ status: 'guest' });
    }
    if (!S.user.nickname) {
      S.lastResult = { status: 'needs_nickname', boardId: boardId, pending: Object.assign({}, opts, { _payload: undefined }) };
      renderResultSlots();
      return Promise.resolve({ status: 'no_nickname' });
    }
    S.lastResult = { status: 'pending', boardId: boardId };
    renderResultSlots();

    function settle(res) {
      if (S.resultSeq !== reqId) return res;
      if (res.status === 'created' || res.status === 'updated' || res.status === 'not_improved') {
        return resolveRank(boardId, payload.value).then(function (rank) {
          if (S.resultSeq !== reqId) return res;
          S.lastResult = {
            status: 'ok', boardId: boardId, rank: rank,
            updated: res.status !== 'not_improved', revived: payload.revived
          };
          renderResultSlots();
          return { status: 'ok', rank: rank, updated: res.status !== 'not_improved' };
        });
      }
      if (res.status === 'cooldown' && !opts._retried && res.waitMs) {
        var wait = Math.min(Math.max(400, res.waitMs) + 200, 11000);
        return new Promise(function (resolve) {
          setTimeout(function () {
            submitToBoard(boardId, payload).then(function (res2) { resolve(settle(res2)); });
          }, wait);
        });
      }
      if (res.status === 'no_nickname') {
        S.lastResult = { status: 'needs_nickname', boardId: boardId, pending: opts };
      } else {
        S.lastResult = { status: 'error', boardId: boardId, message: res.message || '커뮤니티 동기화에 실패했어요.' };
      }
      renderResultSlots();
      return res;
    }

    return submitToBoard(boardId, payload).then(settle);
  }

  /* ───────────── 게스트→로그인 최고기록 1회 병합(Math.max · 하향 금지) ───────────── */
  function readLocalRecords() {
    try {
      var raw = lsGet(LS_RECORDS);
      if (!raw) return null;
      var obj = JSON.parse(raw);
      if (!obj || typeof obj !== 'object' || !obj.games || typeof obj.games !== 'object') return null;
      return obj;
    } catch (e) { return null; }
  }
  function writeLocalRecords(obj) { lsSet(LS_RECORDS, JSON.stringify(obj)); }

  function localListBest(kind, list) {
    if (!Array.isArray(list) || !list.length) return null;
    var best = null, bestVal = null;
    list.forEach(function (r) {
      if (!r || typeof r !== 'object') return;
      var v = kind === 'absDiff' ? Number(r.absDiffMs) : Number(r.score);
      if (!isFinite(v)) return;
      if (bestVal === null || isBetter(kind, v, bestVal)) { best = r; bestVal = v; }
    });
    return best;
  }
  function localCompare(kind, a, b) {
    if (kind === 'absDiff') {
      var d = (Number(a.absDiffMs) || 0) - (Number(b.absDiffMs) || 0);
      if (d) return d;
      var e = (Number(b.elapsedMs) || 0) - (Number(a.elapsedMs) || 0);
      if (e) return e;
      return String(a.date || '').localeCompare(String(b.date || ''));
    }
    var s = (Number(b.score) || 0) - (Number(a.score) || 0);
    if (s) return s;
    var f = (Number(b.foods) || 0) - (Number(a.foods) || 0);
    if (f) return f;
    return String(a.date || '').localeCompare(String(b.date || ''));
  }
  function localPayloadFor(kind, mode, entry, gameKey) {
    if (gameKey === 'icicle_dodge') {
      /* Day11 보기왕 고드름 피하기: 단일 보드 icicle_dodge — value = 최고 점수, detail = nears·flakes·golds·grade */
      var ids = Math.max(0, Math.floor(Number(entry.score) || 0));
      return {
        metric: 'score', value: ids, score: ids, absDiffMs: 0, grade: '', revived: false,
        detail: {
          mode: 'all',
          nears: Math.max(0, Math.floor(Number(entry.nears) || 0)),
          flakes: Math.max(0, Math.floor(Number(entry.flakes) || 0)),
          golds: Math.max(0, Math.floor(Number(entry.golds) || 0)),
          grade: String(entry.grade || '').slice(0, 20)
        }
      };
    }
    if (gameKey === 'yut_race') {
      /* Day10 보기왕 윷 대결: 단일 보드 yut_race — value = 누적 승수, detail = games·best_throws·win_rate */
      var yrw = Math.max(0, Math.floor(Number(entry.score) || 0));
      return {
        metric: 'score', value: yrw, score: yrw, absDiffMs: 0, grade: '', revived: false,
        detail: {
          mode: 'all',
          games: Math.max(0, Math.floor(Number(entry.games) || 0)),
          best_throws: Math.max(0, Math.floor(Number(entry.bestThrows) || 0)),
          win_rate: Math.max(0, Math.min(100, Math.round(Number(entry.winRate) || 0)))
        }
      };
    }
    if (gameKey === 'newyear_bell') {
      /* Day9 보기왕 새해 종 치기: 단일 보드 newyear_bell — value = 최고 점수, detail = max_combo·perfects·hits·grade */
      var nbs = Math.max(0, Math.floor(Number(entry.score) || 0));
      return {
        metric: 'score', value: nbs, score: nbs, absDiffMs: 0, grade: '', revived: false,
        detail: {
          mode: 'all',
          max_combo: Math.max(0, Math.floor(Number(entry.maxCombo) || 0)),
          perfects: Math.max(0, Math.floor(Number(entry.perfects) || 0)),
          hits: Math.max(0, Math.floor(Number(entry.hits) || 0)),
          grade: String(entry.grade || '').slice(0, 20)
        }
      };
    }
    if (gameKey === 'snow_rabbit') {
      /* Day8 보기왕 눈토끼 잡기: 단일 보드 snow_rabbit — value = 최고 점수, detail = max_combo·catches·golds·grade */
      var srs = Math.max(0, Math.floor(Number(entry.score) || 0));
      return {
        metric: 'score', value: srs, score: srs, absDiffMs: 0, grade: '', revived: false,
        detail: {
          mode: 'all',
          max_combo: Math.max(0, Math.floor(Number(entry.maxCombo) || 0)),
          catches: Math.max(0, Math.floor(Number(entry.catches) || 0)),
          golds: Math.max(0, Math.floor(Number(entry.golds) || 0)),
          grade: String(entry.grade || '').slice(0, 20)
        }
      };
    }
    if (gameKey === 'hotpack_catch') {
      /* Day7 보기왕 핫팩 캐치: 단일 보드 hotpack_catch — value = 최고 점수, detail = max_combo·catches·golds·grade */
      var hps = Math.max(0, Math.floor(Number(entry.score) || 0));
      return {
        metric: 'score', value: hps, score: hps, absDiffMs: 0, grade: '', revived: false,
        detail: {
          mode: 'all',
          max_combo: Math.max(0, Math.floor(Number(entry.maxCombo) || 0)),
          catches: Math.max(0, Math.floor(Number(entry.catches) || 0)),
          golds: Math.max(0, Math.floor(Number(entry.golds) || 0)),
          grade: String(entry.grade || '').slice(0, 20)
        }
      };
    }
    if (gameKey === 'putting_distance') {
      /* Day6 보기왕 퍼팅 거리감 챌린지: 단일 보드 putting_distance — value = 최고 점수(500 만점), detail = hole_ins·best_hole_ins·grade */
      var pds = Math.max(0, Math.floor(Number(entry.score) || 0));
      return {
        metric: 'score', value: pds, score: pds, absDiffMs: 0, grade: '', revived: false,
        detail: {
          mode: 'all',
          hole_ins: Math.max(0, Math.floor(Number(entry.holeIns) || 0)),
          best_hole_ins: Math.max(0, Math.floor(Number(entry.bestHoleIns) || 0)),
          grade: String(entry.grade || '').slice(0, 20)
        }
      };
    }
    if (gameKey === 'swing_memory') {
      /* Day5 보기왕 스윙 순서 기억: 단일 보드 swing_memory — value = 최고 점수, detail = best_round·correct_steps·round·cleared·grade */
      var sms = Math.max(0, Math.floor(Number(entry.score) || 0));
      return {
        metric: 'score', value: sms, score: sms, absDiffMs: 0, grade: '', revived: false,
        detail: {
          mode: 'all',
          best_round: Math.max(0, Math.floor(Number(entry.bestRound) || 0)),
          correct_steps: Math.max(0, Math.floor(Number(entry.correctSteps) || 0)),
          round: Math.max(1, Math.floor(Number(entry.round) || 1)),
          cleared: Math.max(0, Math.floor(Number(entry.cleared) || 0)),
          grade: String(entry.grade || '').slice(0, 20)
        }
      };
    }
    if (gameKey === 'bungeoppang_flip') {
      /* Day4 붕어빵 뒤집기 타이밍: 단일 보드 bungeoppang_flip — value = 최고 점수, detail = max_combo·perfect·orders·grade */
      var bfs = Math.max(0, Math.floor(Number(entry.score) || 0));
      return {
        metric: 'score', value: bfs, score: bfs, absDiffMs: 0, grade: '', revived: false,
        detail: {
          mode: 'all',
          max_combo: Math.max(0, Math.floor(Number(entry.maxCombo) || 0)),
          perfect: Math.max(0, Math.floor(Number(entry.perfect) || 0)),
          orders: Math.max(0, Math.floor(Number(entry.orders) || 0)),
          grade: String(entry.grade || '').slice(0, 20)
        }
      };
    }
    if (gameKey === 'sweet_potato_volley') {
      /* 군고구마 vs 찐감자 1:1 배구: value = 최고 연승, detail = maxRally·smash·winStreak */
      var scv = Math.max(0, Math.floor(Number(entry.score) || 0));
      return {
        metric: 'score', value: scv, score: scv, absDiffMs: 0, grade: '', revived: false,
        detail: {
          mode: mode,
          maxRally: Math.max(0, Math.floor(Number(entry.maxRally) || 0)),
          smash: Math.max(0, Math.floor(Number(entry.smash) || 0)),
          winStreak: Math.max(0, Math.floor(Number(entry.winStreak !== undefined ? entry.winStreak : entry.score) || 0))
        }
      };
    }
    if (kind === 'absDiff') {
      var abs = Math.max(0, Math.round(Number(entry.absDiffMs) || 0));
      return {
        metric: 'absDiffMs', value: abs, score: 0, absDiffMs: abs, grade: String(entry.grade || '').slice(0, 6), revived: false,
        detail: { mode: mode, diffMs: Math.round(Number(entry.diffMs) || 0), elapsedMs: Math.round(Number(entry.elapsedMs) || 0), targetMs: Math.round(Number(entry.targetMs) || 0), nearMiss: entry.nearMiss ? 1 : 0 }
      };
    }
    var sc = Math.max(0, Math.floor(Number(entry.score) || 0));
    return {
      metric: 'score', value: sc, score: sc, absDiffMs: 0, grade: '', revived: false,
      detail: { mode: mode, length: Math.max(0, Math.floor(Number(entry.length) || 0)), foods: Math.max(0, Math.floor(Number(entry.foods) || 0)), level: Math.max(1, Math.floor(Number(entry.level) || 1)) }
    };
  }
  function localEntryFromRemote(kind, prev, gameKey) {
    var detail = prev.detail || {};
    var iso = new Date(Number(prev.updatedAt) || Date.now()).toISOString();
    if (gameKey === 'sweet_potato_volley') {
      return {
        score: Math.max(0, Math.floor(Number(prev.score) || 0)),
        winStreak: Math.max(0, Math.floor(Number(detail.winStreak) || Number(prev.score) || 0)),
        maxRally: Math.max(0, Math.floor(Number(detail.maxRally) || 0)),
        smash: Math.max(0, Math.floor(Number(detail.smash) || 0)),
        date: iso
      };
    }
    if (kind === 'absDiff') {
      return {
        absDiffMs: Math.max(0, Math.round(Number(prev.absDiffMs) || 0)),
        diffMs: Math.round(Number(detail.diffMs) || 0),
        elapsedMs: Math.max(0, Math.round(Number(detail.elapsedMs) || 0)),
        targetMs: Math.max(0, Math.round(Number(detail.targetMs) || 0)),
        grade: prev.grade || String(detail.grade || ''),
        nearMiss: !!detail.nearMiss, date: iso
      };
    }
    return {
      score: Math.max(0, Math.floor(Number(prev.score) || 0)),
      length: Math.max(0, Math.floor(Number(detail.length) || 0)),
      foods: Math.max(0, Math.floor(Number(detail.foods) || 0)),
      level: Math.max(1, Math.floor(Number(detail.level) || 1)),
      date: iso
    };
  }

  function mergeLocalRecordsOnce() {
    if (!S.user || !S.user.nickname) return Promise.resolve();
    var uid = S.user.uid;
    var flagKey = SS_MERGE_PREFIX + uid;
    if (ssGet(flagKey) === '1') return Promise.resolve();
    if (S.mergePromise) return S.mergePromise;

    S.mergePromise = (function () {
      var obj = readLocalRecords();
      if (!obj) { ssSet(flagKey, '1'); S.mergePromise = null; return Promise.resolve(); }
      var changedLocal = false;
      var hardError = false;
      var mergedCount = 0;
      var chain = Promise.resolve();

      Object.keys(LOCAL_BOARD_MAP).forEach(function (gameKey) {
        var spec = LOCAL_BOARD_MAP[gameKey];
        var g = obj.games[gameKey];
        if (!g || typeof g !== 'object') return;
        if (gameKey === 'bungeoppang_flip') {
          /* Day4: 단일 보드 + 객체 기록 — bestScore로 Math.max 병합(하향 금지), 서버가 더 높으면 로컬로 가져옴 */
          chain = chain.then(function () {
            if (hardError) return;
            var sc = Math.max(0, Math.floor(Number(g.bestScore) || 0));
            if (!(sc > 0)) return;
            var payload = localPayloadFor('score', 'all', {
              score: sc, maxCombo: g.bestCombo, perfect: g.perfectCount, orders: g.ordersCleared, grade: g.grade
            }, 'bungeoppang_flip');
            return submitToBoard('bungeoppang_flip', payload).then(function (res) {
              if (res.status === 'created' || res.status === 'updated') {
                mergedCount++;
              } else if (res.status === 'not_improved') {
                if (res.prev && Number(res.prev.value) > sc) {
                  g.bestScore = Math.max(0, Math.floor(Number(res.prev.value) || 0));
                  var bd = res.prev.detail || {};
                  if (Number(bd.max_combo) > (Number(g.bestCombo) || 0)) g.bestCombo = Math.floor(Number(bd.max_combo));
                  g.bestDate = new Date(Number(res.prev.updatedAt) || Date.now()).toISOString();
                  changedLocal = true;
                  mergedCount++;
                }
              } else if (res.status === 'cooldown') {
                hardError = true;
              } else if (res.status === 'error' || res.status === 'unavailable') {
                hardError = true;
              }
            });
          });
          return;
        }
        if (gameKey === 'hotpack_catch') {
          /* Day7: 단일 보드 + 객체 기록 — bestScore·bestCombo Math.max 병합(하향 금지), 서버가 더 높으면 로컬로 가져옴 */
          chain = chain.then(function () {
            if (hardError) return;
            var hpsc = Math.max(0, Math.floor(Number(g.bestScore) || Number(g.best) || 0));
            if (!(hpsc > 0)) return;
            var hppayload = localPayloadFor('score', 'all', {
              score: hpsc, maxCombo: g.bestCombo, catches: g.bestCatches, golds: g.lastGolds, grade: g.grade
            }, 'hotpack_catch');
            return submitToBoard('hotpack_catch', hppayload).then(function (res) {
              if (res.status === 'created' || res.status === 'updated') {
                mergedCount++;
              } else if (res.status === 'not_improved') {
                if (res.prev) {
                  var hpv = Math.max(0, Math.floor(Number(res.prev.value) || 0));
                  var hpd = res.prev.detail || {};
                  var hpChanged = false;
                  if (hpv > hpsc) { g.bestScore = Math.max(hpsc, hpv); g.best = g.bestScore; hpChanged = true; mergedCount++; }
                  if (Number(hpd.max_combo) > (Number(g.bestCombo) || 0)) { g.bestCombo = Math.max(0, Math.floor(Number(hpd.max_combo) || 0)); hpChanged = true; }
                  if (hpChanged) { g.bestDate = new Date(Number(res.prev.updatedAt) || Date.now()).toISOString(); changedLocal = true; }
                }
              } else if (res.status === 'cooldown') {
                hardError = true;
              } else if (res.status === 'error' || res.status === 'unavailable') {
                hardError = true;
              }
            });
          });
          return;
        }
        if (gameKey === 'icicle_dodge') {
          /* Day11: 단일 보드 + 객체 기록 — bestScore Math.max 병합(하향 금지), 서버가 더 높으면 로컬로 가져옴 */
          chain = chain.then(function () {
            if (hardError) return;
            var icsc = Math.max(0, Math.floor(Number(g.bestScore) || Number(g.best) || 0));
            if (!(icsc > 0)) return;
            var icpayload = localPayloadFor('score', 'all', {
              score: icsc, nears: g.bestNears, flakes: g.bestFlakes, golds: g.bestGolds, grade: g.grade
            }, 'icicle_dodge');
            return submitToBoard('icicle_dodge', icpayload).then(function (res) {
              if (res.status === 'created' || res.status === 'updated') {
                mergedCount++;
              } else if (res.status === 'not_improved') {
                if (res.prev) {
                  var icv = Math.max(0, Math.floor(Number(res.prev.value) || 0));
                  var icd = res.prev.detail || {};
                  var icChanged = false;
                  if (icv > icsc) { g.bestScore = Math.max(icsc, icv); g.best = g.bestScore; icChanged = true; mergedCount++; }
                  if (Number(icd.nears) > (Number(g.bestNears) || 0)) { g.bestNears = Math.max(0, Math.floor(Number(icd.nears) || 0)); icChanged = true; }
                  if (icChanged) { g.bestDate = new Date(Number(res.prev.updatedAt) || Date.now()).toISOString(); changedLocal = true; }
                }
              } else if (res.status === 'cooldown') {
                hardError = true;
              } else if (res.status === 'error' || res.status === 'unavailable') {
                hardError = true;
              }
            });
          });
          return;
        }
        if (gameKey === 'yut_race') {
          /* Day10: 단일 보드 + 객체 기록 — 누적 승수 Math.max 병합(하향 금지), 서버가 더 높으면 로컬로 가져옴 */
          chain = chain.then(function () {
            if (hardError) return;
            var yrwins = Math.max(0, Math.floor(Number(g.wins) || Number(g.bestScore) || Number(g.best) || 0));
            if (!(yrwins > 0)) return;
            var yrpayload = localPayloadFor('score', 'all', {
              score: yrwins, games: g.games, bestThrows: g.bestThrows, winRate: g.winRate
            }, 'yut_race');
            return submitToBoard('yut_race', yrpayload).then(function (res) {
              if (res.status === 'created' || res.status === 'updated') {
                mergedCount++;
              } else if (res.status === 'not_improved') {
                if (res.prev) {
                  var yrv = Math.max(0, Math.floor(Number(res.prev.value) || 0));
                  var yrd = res.prev.detail || {};
                  var yrChanged = false;
                  if (yrv > yrwins) { g.wins = Math.max(yrwins, yrv); g.best = g.wins; g.bestScore = g.wins; yrChanged = true; mergedCount++; }
                  var yrb = Math.max(0, Math.floor(Number(yrd.best_throws) || 0));
                  if (yrb > 0 && (!(Number(g.bestThrows) > 0) || yrb < Number(g.bestThrows))) { g.bestThrows = yrb; yrChanged = true; }
                  if (yrChanged) { g.bestDate = new Date(Number(res.prev.updatedAt) || Date.now()).toISOString(); changedLocal = true; }
                }
              } else if (res.status === 'cooldown') {
                hardError = true;
              } else if (res.status === 'error' || res.status === 'unavailable') {
                hardError = true;
              }
            });
          });
          return;
        }
        if (gameKey === 'newyear_bell') {
          /* Day9: 단일 보드 + 객체 기록 — bestScore·bestCombo Math.max 병합(하향 금지), 서버가 더 높으면 로컬로 가져옴 */
          chain = chain.then(function () {
            if (hardError) return;
            var nbsc = Math.max(0, Math.floor(Number(g.bestScore) || Number(g.best) || 0));
            if (!(nbsc > 0)) return;
            var nbpayload = localPayloadFor('score', 'all', {
              score: nbsc, maxCombo: g.bestCombo, perfects: g.bestPerfects, hits: g.bestHits, grade: g.grade
            }, 'newyear_bell');
            return submitToBoard('newyear_bell', nbpayload).then(function (res) {
              if (res.status === 'created' || res.status === 'updated') {
                mergedCount++;
              } else if (res.status === 'not_improved') {
                if (res.prev) {
                  var nbv = Math.max(0, Math.floor(Number(res.prev.value) || 0));
                  var nbd = res.prev.detail || {};
                  var nbChanged = false;
                  if (nbv > nbsc) { g.bestScore = Math.max(nbsc, nbv); g.best = g.bestScore; nbChanged = true; mergedCount++; }
                  if (Number(nbd.max_combo) > (Number(g.bestCombo) || 0)) { g.bestCombo = Math.max(0, Math.floor(Number(nbd.max_combo) || 0)); nbChanged = true; }
                  if (nbChanged) { g.bestDate = new Date(Number(res.prev.updatedAt) || Date.now()).toISOString(); changedLocal = true; }
                }
              } else if (res.status === 'cooldown') {
                hardError = true;
              } else if (res.status === 'error' || res.status === 'unavailable') {
                hardError = true;
              }
            });
          });
          return;
        }
        if (gameKey === 'snow_rabbit') {
          /* Day8: 단일 보드 + 객체 기록 — bestScore·bestCombo Math.max 병합(하향 금지), 서버가 더 높으면 로컬로 가져옴 */
          chain = chain.then(function () {
            if (hardError) return;
            var srsc = Math.max(0, Math.floor(Number(g.bestScore) || Number(g.best) || 0));
            if (!(srsc > 0)) return;
            var srpayload = localPayloadFor('score', 'all', {
              score: srsc, maxCombo: g.bestCombo, catches: g.bestCatches, golds: g.lastGolds, grade: g.grade
            }, 'snow_rabbit');
            return submitToBoard('snow_rabbit', srpayload).then(function (res) {
              if (res.status === 'created' || res.status === 'updated') {
                mergedCount++;
              } else if (res.status === 'not_improved') {
                if (res.prev) {
                  var srv = Math.max(0, Math.floor(Number(res.prev.value) || 0));
                  var srd = res.prev.detail || {};
                  var srChanged = false;
                  if (srv > srsc) { g.bestScore = Math.max(srsc, srv); g.best = g.bestScore; srChanged = true; mergedCount++; }
                  if (Number(srd.max_combo) > (Number(g.bestCombo) || 0)) { g.bestCombo = Math.max(0, Math.floor(Number(srd.max_combo) || 0)); srChanged = true; }
                  if (srChanged) { g.bestDate = new Date(Number(res.prev.updatedAt) || Date.now()).toISOString(); changedLocal = true; }
                }
              } else if (res.status === 'cooldown') {
                hardError = true;
              } else if (res.status === 'error' || res.status === 'unavailable') {
                hardError = true;
              }
            });
          });
          return;
        }
        if (gameKey === 'putting_distance') {
          /* Day6: 단일 보드 + 객체 기록 — bestScore·bestHoleIns 모두 Math.max 병합(하향 금지), 서버가 더 높으면 로컬로 가져옴 */
          chain = chain.then(function () {
            if (hardError) return;
            var pdsc = Math.max(0, Math.floor(Number(g.bestScore) || 0));
            if (!(pdsc > 0)) return;
            var pdpayload = localPayloadFor('score', 'all', {
              score: pdsc, holeIns: g.lastHoleIns, bestHoleIns: g.bestHoleIns, grade: g.grade
            }, 'putting_distance');
            return submitToBoard('putting_distance', pdpayload).then(function (res) {
              if (res.status === 'created' || res.status === 'updated') {
                mergedCount++;
              } else if (res.status === 'not_improved') {
                if (res.prev) {
                  var pv = Math.max(0, Math.floor(Number(res.prev.value) || 0));
                  var pdd = res.prev.detail || {};
                  var pdChanged = false;
                  if (pv > pdsc) { g.bestScore = Math.max(pdsc, pv); pdChanged = true; mergedCount++; }
                  if (Number(pdd.best_hole_ins) > (Number(g.bestHoleIns) || 0)) { g.bestHoleIns = Math.max(0, Math.floor(Number(pdd.best_hole_ins) || 0)); pdChanged = true; }
                  if (pdChanged) { g.bestDate = new Date(Number(res.prev.updatedAt) || Date.now()).toISOString(); changedLocal = true; }
                }
              } else if (res.status === 'cooldown') {
                hardError = true;
              } else if (res.status === 'error' || res.status === 'unavailable') {
                hardError = true;
              }
            });
          });
          return;
        }
        if (gameKey === 'swing_memory') {
          /* Day5: 단일 보드 + 객체 기록 — bestRound·bestScore·bestCorrectSteps 모두 Math.max 병합(하향 금지), 서버가 더 높으면 로컬로 가져옴 */
          chain = chain.then(function () {
            if (hardError) return;
            var smsc = Math.max(0, Math.floor(Number(g.bestScore) || 0));
            var smbr = Math.max(0, Math.floor(Number(g.bestRound) || 0));
            if (!(smsc > 0 || smbr > 0)) return;
            var smpayload = localPayloadFor('score', 'all', {
              score: smsc, bestRound: smbr, correctSteps: g.bestCorrectSteps, round: g.lastRound, cleared: g.lastCleared, grade: g.grade
            }, 'swing_memory');
            return submitToBoard('swing_memory', smpayload).then(function (res) {
              if (res.status === 'created' || res.status === 'updated') {
                mergedCount++;
              } else if (res.status === 'not_improved') {
                if (res.prev) {
                  var sv = Math.max(0, Math.floor(Number(res.prev.value) || 0));
                  var sd = res.prev.detail || {};
                  if (sv > smsc) { g.bestScore = Math.max(smsc, sv); changedLocal = true; mergedCount++; }
                  if (Number(sd.best_round) > smbr) { g.bestRound = Math.max(smbr, Math.floor(Number(sd.best_round) || 0)); changedLocal = true; }
                  if (Number(sd.correct_steps) > (Number(g.bestCorrectSteps) || 0)) { g.bestCorrectSteps = Math.max(0, Math.floor(Number(sd.correct_steps) || 0)); changedLocal = true; }
                  if (changedLocal) g.bestDate = new Date(Number(res.prev.updatedAt) || Date.now()).toISOString();
                }
              } else if (res.status === 'cooldown') {
                hardError = true;
              } else if (res.status === 'error' || res.status === 'unavailable') {
                hardError = true;
              }
            });
          });
          return;
        }
        spec.modes.forEach(function (mode) {
          chain = chain.then(function () {
            if (hardError) return;
            var list = Array.isArray(g[mode]) ? g[mode] : [];
            var best = localListBest(spec.kind, list);
            if (!best) return;
            var payload = localPayloadFor(spec.kind, mode, best, gameKey);
            if (spec.kind !== 'absDiff' && !(payload.value > 0)) return;
            var boardId = gameKey + '_' + mode;
            return submitToBoard(boardId, payload).then(function (res) {
              if (res.status === 'created' || res.status === 'updated') {
                mergedCount++;
              } else if (res.status === 'not_improved') {
                // 서버 기록이 더 높음 → 로컬 TOP5에도 더 높은 기록만 반영
                if (res.prev && isBetter(spec.kind, res.prev.value, payload.value)) {
                  var e = localEntryFromRemote(spec.kind, res.prev, gameKey);
                  var dup = list.some(function (x) {
                    return spec.kind === 'absDiff'
                      ? Number(x.absDiffMs) === e.absDiffMs && String(x.date || '') === e.date
                      : Number(x.score) === e.score && String(x.date || '') === e.date;
                  });
                  if (!dup) {
                    list.push(e);
                    list.sort(function (a, b) { return localCompare(spec.kind, a, b); });
                    g[mode] = list.slice(0, 5);
                    changedLocal = true;
                    mergedCount++;
                  }
                }
              } else if (res.status === 'cooldown') {
                hardError = true;   // 다음 로드에서 재시도(멱등)
              } else if (res.status === 'error' || res.status === 'unavailable') {
                hardError = true;
              }
            });
          });
        });
      });

      return chain.then(function () {
        if (changedLocal) {
          writeLocalRecords(obj);
          emitRecordsMerged();
        }
        if (!hardError) ssSet(flagKey, '1');
        track('auth_merge', { merged: mergedCount, failed: hardError ? 1 : 0 });
        S.mergePromise = null;
      }).catch(function () {
        S.mergePromise = null;
      });
    })();
    return S.mergePromise;
  }

  /* ───────────── 리더보드 ───────────── */
  function formatValueText(boardId, e) {
    var b = BOARDS[boardId];
    if (!b) return String(e.value);
    if (b.kind === 'absDiff') return '±' + fmtSec2(e.absDiffMs) + '초';
    if (b.kind === 'plays') return (Number(e.value) || 0) + '판';
    if (b.game === 'bomb_timer') return (Number(e.value) || 0) + '회';
    if (b.game === 'sweet_potato_volley') return '최고 ' + (Number(e.value) || 0) + '연승';
    if (b.game === 'bungeoppang_flip') return '최고 ' + (Number(e.value) || 0) + '점';
    if (b.game === 'swing_memory') return '최고 ' + (Number(e.value) || 0) + '점';
    if (b.game === 'putting_distance') return '최고 ' + (Number(e.value) || 0) + '점';
    if (b.game === 'hotpack_catch') return '최고 ' + (Number(e.value) || 0) + '점';
    if (b.game === 'icicle_dodge') return '최고 ' + (Number(e.value) || 0) + '점';
    if (b.game === 'snow_rabbit') return '최고 ' + (Number(e.value) || 0) + '점';
    if (b.game === 'newyear_bell') return '최고 ' + (Number(e.value) || 0) + '점';
    if (b.game === 'yut_race') return '누적 ' + (Number(e.value) || 0) + '승';
    return (Number(e.value) || 0) + '점';
  }

  function renderLeaderboard(olEl, boardId) {
    if (!olEl) return Promise.resolve({ status: 'no-el' });
    if (!BOARDS[boardId]) return Promise.resolve({ status: 'bad-board' });
    var seq = (olEl.__pgLbSeq = (olEl.__pgLbSeq || 0) + 1);
    olEl.innerHTML = '';
    var loading = document.createElement('li');
    loading.className = 'rec-empty pg-au-lb-loading';
    loading.textContent = '🌐 커뮤니티 TOP 10 불러오는 중…';
    olEl.appendChild(loading);
    track('leaderboard_view', { board: boardId, signed_in: S.user ? 1 : 0 });

    function showError(info) {
      if (olEl.__pgLbSeq !== seq) return;
      olEl.innerHTML = '';
      var li = document.createElement('li');
      li.className = 'rec-empty pg-au-lb-error';
      li.textContent = '⚠️ ' + (info.message || '커뮤니티 랭킹을 불러오지 못했어요.') + ' — 지금은 내 기기 기록만 표시돼요.';
      olEl.appendChild(li);
    }

    if (S.sdkState === 'unavailable') {
      showError({ message: S.sdkError || '로그인 서버에 연결할 수 없어요.' });
      return Promise.resolve({ status: 'error' });
    }
    if (S.dbState === 'error' && Date.now() < S.dbBackoffUntil) {
      showError({ message: S.dbError });
      return Promise.resolve({ status: 'error', code: S.dbErrorCode });
    }
    return Promise.resolve().then(function () {
      return S.driver.fetchTop({ boardId: boardId, limit: 10 });
    }).then(function (res) {
      S.dbState = 'ok'; S.dbError = '';
      if (olEl.__pgLbSeq !== seq) return { status: 'stale' };
      var entries = (res && res.entries) || [];
      olEl.innerHTML = '';
      if (!entries.length) {
        var empty = document.createElement('li');
        empty.className = 'rec-empty pg-au-lb-empty';
        empty.textContent = '아직 커뮤니티 기록이 없어요 — 첫 기록의 주인공이 되어 보세요!';
        olEl.appendChild(empty);
        return { status: 'ok', count: 0 };
      }
      entries.forEach(function (e, idx) {
        var li = document.createElement('li');
        var mine = !!(S.user && e.uid === S.user.uid);
        li.className = 'rec-item pg-au-lb-item' + (idx === 0 ? ' top' : '') + (mine ? ' me' : '');
        li.setAttribute('data-uid', e.uid);

        var rank = document.createElement('span');
        rank.className = 'ri-rank';
        rank.textContent = (idx === 0 ? '👑' : '') + (idx + 1);
        li.appendChild(rank);

        var nick = document.createElement('span');
        nick.className = 'pg-au-lb-nick';
        nick.textContent = e.nickname || '이름 없음';
        li.appendChild(nick);

        if (e.revived) {
          var rb = document.createElement('span');
          rb.className = 'pg-au-lb-revived';
          rb.textContent = '부활 사용';
          rb.title = '부활을 사용한 기록이에요';
          li.appendChild(rb);
        }
        if (mine) {
          var mb = document.createElement('span');
          mb.className = 'pg-au-lb-me';
          mb.textContent = '나';
          li.appendChild(mb);
        }

        var score = document.createElement('span');
        score.className = 'ri-score pg-au-lb-val';
        score.textContent = formatValueText(boardId, e);
        li.appendChild(score);

        var date = document.createElement('span');
        date.className = 'ri-date';
        date.textContent = fmtShortDate(e.updatedAt);
        li.appendChild(date);

        olEl.appendChild(li);
      });
      return { status: 'ok', count: entries.length };
    }).catch(function (e) {
      var info = firestoreErrorInfo(e);
      noteDbError(info);
      showError(info);
      return { status: 'error', code: info.code };
    });
  }

  /* ───────────── DOM 렌더 ───────────── */
  var GOOGLE_SVG = '<svg viewBox="0 0 48 48" width="18" height="18" aria-hidden="true" focusable="false">' +
    '<path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>' +
    '<path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>' +
    '<path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>' +
    '<path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/>' +
    '</svg>';

  function makeGoogleButton(small) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'pg-au-gbtn' + (small ? ' sm' : '');
    b.setAttribute('data-pg-au-signin', '1');
    b.innerHTML = '<span class="pg-au-gicon">' + GOOGLE_SVG + '</span><span class="pg-au-gbtn-label">Google로 계속하기</span>';
    b.addEventListener('click', function (ev) { signIn(ev); });
    return b;
  }

  function renderTopSlots() {
    qsa('[data-pg-auth-top]').forEach(function (slot) {
      slot.classList.add('pg-au-top');
      slot.innerHTML = '';
      var state = !S.user ? 'signed-out' : (S.user.nickname ? 'signed-in' : 'needs-nickname');
      slot.setAttribute('data-pg-auth-state', state);
      if (state === 'signed-in') {
        var chip = document.createElement('button');
        chip.type = 'button';
        chip.className = 'pg-au-chip';
        chip.setAttribute('aria-label', '내 계정 프로필 열기 — ' + S.user.nickname);
        chip.innerHTML = '<span class="pg-au-avatar" aria-hidden="true">👤</span><span class="pg-au-nick"></span><span class="pg-au-check" aria-hidden="true">✓</span>';
        chip.querySelector('.pg-au-nick').textContent = S.user.nickname;
        chip.addEventListener('click', openProfileModal);
        slot.appendChild(chip);
      } else if (state === 'needs-nickname') {
        var nb = document.createElement('button');
        nb.type = 'button';
        nb.className = 'pg-au-chip pg-au-chip--warn';
        nb.innerHTML = '<span class="pg-au-avatar" aria-hidden="true">🏷️</span><span class="pg-au-nick">닉네임 등록</span>';
        nb.addEventListener('click', function () { openNicknameModal({ rename: false }); });
        slot.appendChild(nb);
      } else {
        slot.appendChild(makeGoogleButton(true));
      }
    });
  }

  function renderPanels() {
    qsa('[data-pg-auth-panel]').forEach(function (slot) {
      slot.classList.add('pg-au-panel');
      slot.innerHTML = '';
      var state = !S.user ? 'signed-out' : (S.user.nickname ? 'signed-in' : 'needs-nickname');
      slot.setAttribute('data-pg-auth-state', state);

      if (state === 'signed-in') {
        var row = document.createElement('div');
        row.className = 'pg-au-panel-row';
        var who = document.createElement('span');
        who.className = 'pg-au-panel-who';
        who.innerHTML = '✅ <b></b> 님 — Google 로그인으로 기록이 다른 기기와 동기화돼요';
        who.querySelector('b').textContent = S.user.nickname;
        row.appendChild(who);
        slot.appendChild(row);
        var acts = document.createElement('div');
        acts.className = 'pg-au-panel-row';
        var prof = document.createElement('button');
        prof.type = 'button'; prof.className = 'pg-btn small ghost'; prof.textContent = '👤 프로필';
        prof.addEventListener('click', openProfileModal);
        acts.appendChild(prof);
        var out = document.createElement('button');
        out.type = 'button'; out.className = 'pg-btn small ghost'; out.textContent = '로그아웃';
        out.addEventListener('click', function () { signOut(); });
        acts.appendChild(out);
        slot.appendChild(acts);
      } else if (state === 'needs-nickname') {
        var row2 = document.createElement('div');
        row2.className = 'pg-au-panel-row';
        if (S.profileError) {
          var err2 = document.createElement('span');
          err2.className = 'pg-au-panel-err';
          err2.textContent = '⚠️ ' + S.profileError + ' 게스트처럼 이 기기 기록만 저장돼요.';
          row2.appendChild(err2);
        } else {
          var t2 = document.createElement('span');
          t2.textContent = '🏷️ 닉네임을 등록하면 커뮤니티 TOP 10 랭킹에 참여할 수 있어요.';
          row2.appendChild(t2);
          var nbtn = document.createElement('button');
          nbtn.type = 'button'; nbtn.className = 'pg-btn small primary'; nbtn.textContent = '닉네임 등록';
          nbtn.addEventListener('click', function () { openNicknameModal({ rename: false }); });
          row2.appendChild(nbtn);
        }
        slot.appendChild(row2);
      } else if (ENV.inapp) {
        /* 인앱 WebView: Google OAuth가 세션을 공유하지 못해 아이디 입력/차단으로 막힘 → 진입 즉시 탈출 안내 배너 */
        slot.appendChild(buildInappBanner());
        var note0 = document.createElement('span');
        note0.className = 'pg-au-panel-note';
        note0.textContent = '로그인 없이도 게스트로 100% 무제한 플레이할 수 있어요. 크롬/Safari에서 열면 Google 로그인과 커뮤니티 TOP 10 랭킹을 바로 쓸 수 있어요.';
        slot.appendChild(note0);
        if (S.sdkState === 'unavailable') {
          var err4 = document.createElement('span');
          err4.className = 'pg-au-panel-err';
          err4.textContent = '⚠️ 지금은 로그인 서버에 연결할 수 없어 게스트로만 플레이돼요.';
          slot.appendChild(err4);
        }
      } else {
        var row3 = document.createElement('div');
        row3.className = 'pg-au-panel-row';
        row3.appendChild(makeGoogleButton(false));
        slot.appendChild(row3);
        var note = document.createElement('span');
        note.className = 'pg-au-panel-note';
        note.textContent = '로그인하면 내 최고 기록이 다른 기기에도 저장되고 커뮤니티 TOP 10 랭킹에 올라가요. 닉네임·최고기록만 저장(이메일·실명 미저장) · 게스트도 100% 무제한 플레이!';
        slot.appendChild(note);
        if (S.sdkState === 'unavailable') {
          var err3 = document.createElement('span');
          err3.className = 'pg-au-panel-err';
          err3.textContent = '⚠️ 지금은 로그인 서버에 연결할 수 없어 게스트로만 플레이돼요.';
          slot.appendChild(err3);
        }
        /* 에러·취소·리다이렉트 미완료 안내 + 모바일 외부 브라우저 버튼 */
        if (S.authNotice) slot.appendChild(buildNoticeBox());
      }
    });
  }

  function resultBannerDismissed() { return ssGet(SS_RESULT_DISMISSED) === '1'; }
  function dismissResultBanner() {
    ssSet(SS_RESULT_DISMISSED, '1');
    renderResultSlots();
  }

  function renderResultSlots() {
    qsa('[data-pg-auth-result]').forEach(function (slot) {
      slot.classList.add('pg-au-result');
      slot.innerHTML = '';
      var r = S.lastResult;
      if (!r) { slot.hidden = true; return; }
      slot.hidden = false;
      slot.setAttribute('data-pg-auth-result-state', r.status || '');

      if (!S.user) {
        // 게스트: 닫기 가능한 로그인 안내 1회만 노출(세션당 1회)
        if (resultBannerDismissed()) { slot.hidden = true; return; }
        slot.className = 'pg-au-result';
        var t = document.createElement('span');
        if (ENV.inapp) {
          t.textContent = '📱 지금은 앱 안 화면이라 Google 로그인이 안 돼요 — 크롬/외부 브라우저로 열면 터치 한 번으로 로그인! (게스트도 100% 무제한!)';
          slot.appendChild(t);
          slot.appendChild(buildEscapeActions(true));
        } else {
          t.textContent = '🏆 Google로 로그인하면 이 기록이 다른 기기에도 저장되고 커뮤니티 TOP 10 랭킹에 올라가요. (게스트도 100% 무제한!)';
          slot.appendChild(t);
          var btn = makeGoogleButton(true);
          slot.appendChild(btn);
        }
        var x = document.createElement('button');
        x.type = 'button'; x.className = 'pg-au-x'; x.setAttribute('aria-label', '로그인 안내 닫기'); x.textContent = '✕';
        x.addEventListener('click', dismissResultBanner);
        slot.appendChild(x);
        return;
      }
      if (r.status === 'guest') { slot.hidden = true; return; }
      if (r.status === 'needs_nickname') {
        slot.className = 'pg-au-result warn';
        var t2 = document.createElement('span');
        t2.textContent = '🏷️ 닉네임을 등록하면 이 기록이 커뮤니티 랭킹에 올라가요.';
        slot.appendChild(t2);
        var nbtn = document.createElement('button');
        nbtn.type = 'button'; nbtn.className = 'pg-btn small primary'; nbtn.textContent = '닉네임 등록';
        nbtn.addEventListener('click', function () { openNicknameModal({ rename: false }); });
        slot.appendChild(nbtn);
        return;
      }
      if (r.status === 'pending') {
        slot.className = 'pg-au-result';
        slot.textContent = '⏳ 커뮤니티 랭킹에 기록을 동기화하는 중…';
        return;
      }
      if (r.status === 'ok') {
        slot.className = 'pg-au-result ok';
        var txt = '✅ ' + (r.updated === false ? '내 최고 기록 유지 — 이미 더 높은 커뮤니티 기록이 있어요' : '커뮤니티 랭킹에 동기화됐어요');
        if (r.rank) txt += ' · 커뮤니티 ' + r.rank + '위';
        if (r.revived) txt += ' · 부활 사용 기록';
        txt += ' (커뮤니티 기록)';
        slot.textContent = txt;
        return;
      }
      // error
      slot.className = 'pg-au-result warn';
      slot.textContent = '⚠️ ' + (r.message || '커뮤니티 동기화에 실패했어요.') + ' 이 판 기록은 이 기기에 저장됐어요.';
    });
  }

  function renderAll() {
    renderTopSlots();
    renderPanels();
    renderResultSlots();
    var hb = $('pgAuthInappBanner');
    if (hb) hb.hidden = !!S.user;
    // 화면에 떠 있는 리더보드 새로고침
    if (S.leaderRefresh) { var f = S.leaderRefresh; f(); }
    emitChange();
  }

  /* ───────────── 모달 ───────────── */
  function openModal(id) { var m = $(id); if (m) { m.classList.add('open'); m.removeAttribute('hidden'); } }
  function closeModal(id) {
    var m = $(id); if (m) { m.classList.remove('open'); m.setAttribute('hidden', ''); }
    if (id === 'pgAuthProfileModal') { S.deleteStage = 0; var z = $('pgAuthDeleteZone'); if (z) z.hidden = true; }
  }

  function openProfileModal() {
    if (!S.user) return;
    var modal = $('pgAuthProfileModal'); if (!modal) return;
    $('pgAuthProfNick').textContent = S.user.nickname || '(닉네임 미등록)';
    $('pgAuthProfMeta').textContent = S.user.nickname
      ? 'Google 로그인됨 · 기록이 다른 기기와 동기화돼요'
      : 'Google 로그인됨 · 닉네임을 등록하면 랭킹에 참여할 수 있어요';
    $('pgAuthRenameBtn').hidden = !S.user.nickname;
    $('pgAuthDeleteZone').hidden = true;
    S.deleteStage = 0;
    openModal('pgAuthProfileModal');
    track('auth_profile_open', {});
  }

  /* ───────────── 스타일 주입 ───────────── */
  function injectStyle() {
    if ($('pgAuthStyle')) return;
    var css = [
      '.pg-au-top{display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap}',
      '.pg-au-gbtn{display:inline-flex;align-items:center;justify-content:center;gap:7px;min-height:42px;padding:8px 14px;border-radius:12px;border:1px solid rgba(255,255,255,.28);background:#fff;color:#1f2937;font-weight:800;font-size:13.5px;cursor:pointer;white-space:nowrap;line-height:1.2;touch-action:manipulation;box-shadow:0 6px 16px rgba(0,0,0,.25)}',
      '.pg-au-gbtn:hover:not(:disabled){filter:brightness(.97)}',
      '.pg-au-gbtn:focus-visible{outline:3px solid #22d3ee;outline-offset:2px}',
      '.pg-au-gbtn:disabled{opacity:.65;cursor:default}',
      '.pg-au-gbtn.sm{min-height:36px;padding:5px 10px;font-size:12px;border-radius:10px}',
      '.pg-au-gicon{width:18px;height:18px;flex:none;display:grid;place-items:center}',
      '.pg-au-chip{display:inline-flex;align-items:center;gap:6px;min-height:38px;padding:4px 11px 4px 5px;border-radius:999px;border:1px solid rgba(103,232,249,.55);background:rgba(34,211,238,.13);color:#e8fcff;font-weight:800;font-size:12.5px;cursor:pointer;white-space:nowrap;max-width:190px;touch-action:manipulation}',
      '.pg-au-chip:focus-visible{outline:3px solid #22d3ee;outline-offset:2px}',
      '.pg-au-chip--warn{border-color:rgba(251,191,36,.6);background:rgba(251,191,36,.14);color:#fde68a}',
      '.pg-au-avatar{width:27px;height:27px;border-radius:50%;background:linear-gradient(135deg,#22d3ee,#a855f7);display:grid;place-items:center;font-size:13px;flex:none}',
      '.pg-au-nick{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:120px}',
      '.pg-au-check{color:#86efac;font-weight:900}',
      '.pg-au-panel{display:flex;flex-direction:column;gap:7px;margin-top:10px;padding:11px 12px;border-radius:14px;border:1px dashed rgba(255,255,255,.22);background:rgba(255,255,255,.04);font-size:12.5px;color:var(--muted,#bdb6dc);line-height:1.55}',
      '.pg-au-panel-row{display:flex;align-items:center;gap:8px;flex-wrap:wrap}',
      '.pg-au-panel-who b{color:var(--ink,#f6f3ff)}',
      '.pg-au-panel-note{font-size:12px;color:var(--muted,#bdb6dc);line-height:1.5}',
      '.pg-au-panel-err{color:#fca5a5;font-weight:700;font-size:12.5px}',
      '.pg-au-result{margin-top:10px;padding:10px 12px;border-radius:14px;border:1px solid rgba(103,232,249,.35);background:rgba(34,211,238,.08);font-size:13px;line-height:1.5;color:#e0fbff;display:flex;align-items:center;gap:8px;flex-wrap:wrap}',
      '.pg-au-result[hidden]{display:none !important}',
      '.pg-au-result.ok{border-color:rgba(52,211,153,.5);background:rgba(52,211,153,.1);color:#bbf7d0}',
      '.pg-au-result.warn{border-color:rgba(251,191,36,.5);background:rgba(251,191,36,.09);color:#fde68a}',
      '.pg-au-x{margin-left:auto;border:0;background:transparent;color:inherit;opacity:.75;font-size:15px;cursor:pointer;padding:2px 6px;line-height:1;flex:none}',
      '.pg-au-x:hover{opacity:1}',
      '.pg-au-modal{position:fixed;inset:0;z-index:110;display:none;align-items:center;justify-content:center;padding:16px;background:rgba(5,3,18,.78);backdrop-filter:blur(4px)}',
      '.pg-au-modal.open{display:flex}',
      '.pg-au-card{width:min(100%,440px);max-height:88vh;overflow:auto;background:linear-gradient(165deg,#241659,#150d3a);border:1px solid rgba(103,232,249,.45);border-radius:22px;padding:20px;box-shadow:0 24px 60px rgba(0,0,0,.6);color:#f6f3ff}',
      '.pg-au-card h2{margin:0 0 8px;font-size:19px;letter-spacing:-.02em}',
      '.pg-au-card p{margin:0 0 10px;color:#bdb6dc;font-size:13.5px;line-height:1.6}',
      '.pg-au-input{width:100%;min-height:52px;border-radius:13px;border:1px solid rgba(255,255,255,.28);background:rgba(255,255,255,.07);color:#fff;font-size:18px;font-weight:800;padding:10px 13px;letter-spacing:.01em;box-sizing:border-box}',
      '.pg-au-input:focus{outline:3px solid #22d3ee;outline-offset:1px}',
      '.pg-au-msg{min-height:20px;margin:6px 2px 0;font-size:12.5px;font-weight:700}',
      '.pg-au-msg.err{color:#fca5a5}',
      '.pg-au-msg.ok{color:#86efac}',
      '.pg-au-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}',
      '.pg-au-actions .pg-btn{flex:1 1 130px}',
      '.pg-au-card .pg-btn{padding:10px 14px;border-radius:12px;border:1px solid rgba(255,255,255,.2);background:rgba(255,255,255,.07);color:#f6f3ff;font-weight:800;font-size:14px;cursor:pointer;min-height:46px;touch-action:manipulation}',
      '.pg-au-card .pg-btn.primary{border-color:transparent;color:#0c0722;background:linear-gradient(135deg,#67e8f9,#a78bfa 52%,#f9a8d4)}',
      '.pg-au-card .pg-btn.ghost{background:rgba(255,255,255,.05)}',
      '.pg-au-card .pg-btn.pg-au-danger{border-color:rgba(248,113,113,.65);background:rgba(248,113,113,.16);color:#fecaca}',
      '.pg-au-card .pg-btn.small{min-height:40px;padding:7px 11px;font-size:13px}',
      '.pg-au-card .pg-btn:disabled{opacity:.6;cursor:default}',
      '.pg-au-warn{margin:10px 0 0;padding:10px 12px;border-radius:12px;border:1px solid rgba(248,113,113,.5);background:rgba(248,113,113,.1);color:#fecaca;font-size:12.5px;line-height:1.55}',
      '.pg-au-profile-line{font-size:15px;color:#f6f3ff !important;font-weight:800}',
      '.pg-au-profile-line b{color:#67e8f9}',
      '.pg-au-profile-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:6px}',
      '.pg-au-lb-nick{font-weight:800;color:var(--ink,#f6f3ff);font-size:13px}',
      '.pg-au-lb-revived{font-size:10.5px;font-weight:900;color:#3b2400;background:#fbbf24;border-radius:999px;padding:1px 7px;white-space:nowrap}',
      '.pg-au-lb-me{font-size:10.5px;font-weight:900;color:#062a2f;background:#67e8f9;border-radius:999px;padding:1px 7px;white-space:nowrap}',
      '.pg-au-lb-item.me{border-color:rgba(103,232,249,.65);background:rgba(34,211,238,.1)}',
      '.pg-au-lb-val{margin-left:auto}',
      '.pg-au-lb-item .ri-date{margin-left:0}',
      '.pg-au-lb-error{color:#fca5a5}',
      '.pg-au-lb-loading{opacity:.85}',
      '.pg-au-inapp{margin:6px 0 0;padding:11px 12px;border-radius:14px;border:1px solid rgba(251,191,36,.55);background:rgba(251,191,36,.1);color:#fde68a;font-size:12.5px;line-height:1.55}',
      '.pg-au-inapp[hidden]{display:none !important}',
      '.pg-au-inapp p{margin:0}',
      '.pg-au-inapp-text{font-weight:800;color:#fde68a !important;font-size:13px}',
      '.pg-au-inapp-url{margin-top:6px;padding:7px 9px;border-radius:9px;background:rgba(255,255,255,.07);border:1px dashed rgba(255,255,255,.24);color:#e8fcff !important;font-size:11.5px !important;line-height:1.45 !important;word-break:break-all;user-select:all;-webkit-user-select:all;cursor:text}',
      '.pg-au-inapp-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:8px}',
      '.pg-au-escape-link,.pg-au-escape-btn{display:inline-flex;align-items:center;justify-content:center;min-height:40px;padding:8px 13px;border-radius:11px;font-weight:800;font-size:13px;cursor:pointer;text-decoration:none;line-height:1.2;touch-action:manipulation;box-sizing:border-box}',
      '.pg-au-escape-link{border:1px solid transparent;background:linear-gradient(135deg,#67e8f9,#a78bfa 52%,#f9a8d4);color:#0c0722}',
      '.pg-au-escape-btn{border:1px solid rgba(255,255,255,.3);background:rgba(255,255,255,.08);color:#f6f3ff}',
      '.pg-au-escape-btn.copied{border-color:rgba(52,211,153,.7);color:#bbf7d0}',
      '.pg-au-inapp-guide{margin-top:6px;font-size:11.5px;color:#d6cff2 !important;line-height:1.5}',
      '.pg-au-notice{margin-top:8px;padding:10px 12px;border-radius:13px;border:1px solid rgba(251,191,36,.5);background:rgba(251,191,36,.08);color:#fde68a;font-size:12.5px;line-height:1.55}',
      '.pg-au-notice p{margin:0}',
      '.pg-au-notice-text{font-weight:800;color:#fde68a !important}',
      '.pg-au-card #pgAuthInappDesc{color:#fde68a;font-weight:700}',
      '.pg-au-card .pg-au-inapp-url{margin-top:8px}',
      '.pg-au-top .pg-au-inapp{display:none}',
      '@media (max-width:430px){.pg-au-gbtn{font-size:12.5px;padding:7px 11px}.pg-au-top .pg-au-gbtn.sm{min-height:34px;padding:4px 9px;font-size:11.5px}.pg-au-nick{max-width:96px}.pg-au-lb-val{font-size:16px}}'
    ].join('\n');
    var style = document.createElement('style');
    style.id = 'pgAuthStyle';
    style.textContent = css;
    document.head.appendChild(style);
  }

  function injectModals() {
    if ($('pgAuthNickModal')) return;
    var wrap = document.createElement('div');
    wrap.innerHTML =
      '<!-- 놀이터 공용 인증 모달 (playground-auth.js) -->' +
      '<div class="pg-au-modal" id="pgAuthNickModal" role="dialog" aria-modal="true" aria-labelledby="pgAuthNickTitle" hidden>' +
        '<div class="pg-au-card">' +
          '<h2 id="pgAuthNickTitle">🏷️ 랭킹 닉네임 등록</h2>' +
          '<p id="pgAuthNickDesc"></p>' +
          '<input class="pg-au-input" id="pgAuthNickInput" type="text" inputmode="text" maxlength="12" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="예: 스네이크왕" aria-label="닉네임 입력">' +
          '<p class="pg-au-msg" id="pgAuthNickMsg" role="status" aria-live="polite"></p>' +
          '<div class="pg-au-actions">' +
            '<button type="button" class="pg-btn primary" id="pgAuthNickSubmit">등록하고 시작하기</button>' +
            '<button type="button" class="pg-btn ghost" id="pgAuthNickLater">나중에 (로컬만 저장)</button>' +
          '</div>' +
          '<p style="margin-top:10px;font-size:11.5px;color:#8f88b3">· 2~12자 한글·영문·숫자·밑줄(_) · 사칭·금지어 불가 · 이미 쓰는 닉네임은 등록되지 않아요.<br>· 닉네임 변경·계정 삭제는 우측 상단 닉네임 칩에서 할 수 있어요.</p>' +
        '</div>' +
      '</div>' +
      '<div class="pg-au-modal" id="pgAuthProfileModal" role="dialog" aria-modal="true" aria-labelledby="pgAuthProfileTitle" hidden>' +
        '<div class="pg-au-card">' +
          '<h2 id="pgAuthProfileTitle">👤 내 계정</h2>' +
          '<p class="pg-au-profile-line"><b id="pgAuthProfNick">–</b> 님</p>' +
          '<p id="pgAuthProfMeta">Google 로그인됨</p>' +
          '<p style="font-size:12px">이메일·실명은 랭킹에 저장하지 않아요. 저장되는 정보: 닉네임, 게임별 최고기록·시각, 부활 사용 여부.</p>' +
          '<div class="pg-au-profile-actions">' +
            '<button type="button" class="pg-btn ghost small" id="pgAuthRenameBtn">🏷️ 닉네임 변경</button>' +
            '<button type="button" class="pg-btn ghost small" id="pgAuthLogoutBtn">로그아웃 (게스트로 전환)</button>' +
            '<button type="button" class="pg-btn pg-au-danger small" id="pgAuthDeleteBtn">계정 및 기록 즉시 삭제</button>' +
          '</div>' +
          '<div id="pgAuthDeleteZone" hidden>' +
            '<p class="pg-au-warn" id="pgAuthDeleteWarn"></p>' +
            '<div class="pg-au-actions">' +
              '<button type="button" class="pg-btn pg-au-danger" id="pgAuthDeleteConfirm">삭제 진행 (한 번 더 확인)</button>' +
              '<button type="button" class="pg-btn ghost" id="pgAuthDeleteCancel">취소</button>' +
            '</div>' +
          '</div>' +
          '<div class="pg-au-actions" style="margin-top:16px">' +
            '<button type="button" class="pg-btn ghost" id="pgAuthProfileClose">닫기</button>' +
          '</div>' +
        '</div>' +
      '</div>' +
      '<div class="pg-au-modal" id="pgAuthInappModal" role="dialog" aria-modal="true" aria-labelledby="pgAuthInappTitle" hidden>' +
        '<div class="pg-au-card">' +
          '<h2 id="pgAuthInappTitle">📱 앱 안 화면에서는 Google 로그인이 안 돼요</h2>' +
          '<p id="pgAuthInappDesc">지금은 앱 안 화면이라 구글 계정이 연결되지 않아요 · 크롬/외부 브라우저로 열면 터치 한 번으로 로그인돼요!</p>' +
          '<p class="pg-au-inapp-url" id="pgAuthInappUrl" data-pg-inapp-url="1"></p>' +
          '<div id="pgAuthInappActions"></div>' +
          '<p class="pg-au-inapp-guide" id="pgAuthInappGuide"></p>' +
          '<div class="pg-au-actions" style="margin-top:14px">' +
            '<button type="button" class="pg-btn ghost" id="pgAuthInappClose">닫기 (게스트로 계속)</button>' +
          '</div>' +
        '</div>' +
      '</div>';
    while (wrap.firstChild) document.body.appendChild(wrap.firstChild);

    $('pgAuthNickInput').addEventListener('input', onNickInput);
    $('pgAuthNickInput').addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); submitNickname(); } });
    $('pgAuthNickSubmit').addEventListener('click', submitNickname);
    $('pgAuthNickLater').addEventListener('click', function () {
      closeModal('pgAuthNickModal');
      if (S.nickMode === 'register') toast('닉네임은 나중에 우측 상단 「닉네임 등록」에서 정할 수 있어요.');
    });
    $('pgAuthRenameBtn').addEventListener('click', function () { closeModal('pgAuthProfileModal'); openNicknameModal({ rename: true }); });
    $('pgAuthLogoutBtn').addEventListener('click', function () { signOut(); });
    $('pgAuthDeleteBtn').addEventListener('click', openDeleteFlow);
    $('pgAuthDeleteConfirm').addEventListener('click', confirmDelete);
    $('pgAuthDeleteCancel').addEventListener('click', function () {
      S.deleteStage = 0;
      $('pgAuthDeleteZone').hidden = true;
      track('auth_delete_step', { stage: 0 });
    });
    $('pgAuthProfileClose').addEventListener('click', function () { closeModal('pgAuthProfileModal'); });
    $('pgAuthInappClose').addEventListener('click', function () { closeModal('pgAuthInappModal'); });
    // 바깥(배경) 클릭 시 닫기 (닉네임 모달은 등록 강요 아님 — 배경 클릭으로도 닫힘)
    ['pgAuthNickModal', 'pgAuthProfileModal', 'pgAuthInappModal'].forEach(function (id) {
      var m = $(id);
      m.addEventListener('click', function (e) { if (e.target === m) closeModal(id); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape') return;
      if ($('pgAuthNickModal').classList.contains('open')) closeModal('pgAuthNickModal');
      else if ($('pgAuthProfileModal').classList.contains('open')) closeModal('pgAuthProfileModal');
      else if ($('pgAuthInappModal').classList.contains('open')) closeModal('pgAuthInappModal');
    });
  }

  function ensureTopSlot() {
    if (qsa('[data-pg-auth-top]').length) return;
    var header = document.querySelector('.pg-top');
    if (!header) return;
    var slot = document.createElement('span');
    slot.setAttribute('data-pg-auth-top', '');
    var right = header.querySelector('.top-right');
    if (right) right.appendChild(slot); else header.appendChild(slot);
  }

  function detectGame() {
    try {
      var g = document.body && document.body.getAttribute('data-pg-game');
      if (g) return g;
      var p = String(location.pathname || '').toLowerCase();
      if (p.indexOf('classic-snake') >= 0) return 'classic_snake';
      if (p.indexOf('stopwatch-5s') >= 0) return 'stopwatch_5s';
      if (p.indexOf('tail-cut-snake') >= 0) return 'tail_cut_snake';
      if (p.indexOf('neon-ladder') >= 0) return 'neon_ladder';
      if (p.indexOf('hotpack-catch') >= 0) return 'hotpack_catch';
      if (p.indexOf('snow-rabbit') >= 0) return 'snow_rabbit';
      if (p.indexOf('newyear-bell') >= 0) return 'newyear_bell';
      if (p.indexOf('yut-race') >= 0) return 'yut_race';
      if (p.indexOf('icicle-dodge') >= 0) return 'icicle_dodge';
      return 'hub';
    } catch (e) { return 'hub'; }
  }

  function init() {
    if (S.inited) return;
    S.inited = true;
    S.game = detectGame();
    injectStyle();
    ensureTopSlot();
    injectModals();
    ensureInappBanner();
    renderAll();
    initDriver();
  }

  /* ───────────── 공개 API ───────────── */
  window.PlaygroundAuth = {
    VERSION: VERSION,
    SDK_VERSION: SDK_VERSION,
    FIREBASE_CONFIG: FIREBASE_CONFIG,
    BOARDS: BOARDS,
    COOLDOWN_MS: COOLDOWN_MS,
    validateNickname: validateNickname,
    isBetter: isBetter,
    signIn: signIn,
    signOut: signOut,
    openProfile: openProfileModal,
    openNickname: openNicknameModal,
    reportResult: reportResult,
    renderLeaderboard: renderLeaderboard,
    getState: getPublicState,
    onChange: function (cb) { if (typeof cb === 'function') S.changeCbs.push(cb); },
    onRecordsMerged: function (cb) { if (typeof cb === 'function') S.mergedCbs.push(cb); },
    setLeaderRefresh: function (fn) { S.leaderRefresh = (typeof fn === 'function') ? fn : null; },
    isInApp: function () { return !!ENV.inapp; },
    _debug: { state: S, mergeLocalRecordsOnce: mergeLocalRecordsOnce, env: function () { return ENV; }, chromeIntentUrl: chromeIntentUrl, chromeIosUrl: chromeIosUrl }
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
