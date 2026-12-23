#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 Google 로그인 v1.1.0 — 인앱 브라우저(WebView) 감지·탈출 + 모바일 팝업→리다이렉트 폴백 검증 (Playwright)

검증 항목
  A. 정적 산출물: playground-auth.js v1.1.0 — 인앱 토큰(KAKAOTALK·NAVER·Instagram·Line·FBAN·FBAV·DaumApps·wv)·
     안내 문구·intent:// 크롬 열기(package=com.android.chrome·scheme·S.browser_fallback_url)·주소 복사·
     리다이렉트 폴백 코드 5종(popup-blocked·operation-not-supported-in-this-environment·web-storage-unsupported·
     unsupported-persistence-type·network-request-failed)·취소(popup-closed-by-user)는 폴백 제외·
     setPersistence(browserLocal→session→memory)·prompt select_account·getRedirectResult 복귀 처리
  B. UA 감지(모의 드라이버, 375px): Android Chrome·삼성인터넷·Firefox vs Android wv/KAKAOTALK/NAVER/Instagram/
     Chrome 없는 일반 WebView vs iOS Safari·CriOS vs iOS Instagram/KAKAOTALK/FBAN vs 데스크톱 Chrome
  C. Android 인앱(KAKAOTALK+wv): 허브 배너 즉시 노출 + 안내 문구 + intent:// 링크(path/query 보존·fallback URL) +
     '크롬으로 열기'/'주소 복사'(클립보드 실제 값 일치) + Google 버튼 클릭 → 모달(팝업 시도 0) + 콘솔 에러 0
  D. Android 인앱: classic-snake 로그인 패널 배너 + 결과창 게스트 배너 + 게임 플레이 무장애 + 가로 스크롤 0
  E. 일반 Android WebView(Chrome 토큰 없는 UA)·Android Instagram·NAVER UA → 인앱 판정 + 탈출 버튼
  F. iOS 인앱(Instagram·KAKAOTALK·FBAN): Safari 안내 + '주소 복사'(크롬 intent 링크 없음) + 모달 + 콘솔 에러 0
  G. 일반 Android Chrome: 인앱 배너 0 · 팝업 성공 → 닉네임 모달 ·
     popup-blocked / operation-not-supported-in-this-environment / web-storage-unsupported /
     unsupported-persistence-type / network-request-failed → 자동 signInWithRedirect 폴백(세션 플래그 기록) ·
     popup-closed-by-user → 폴백 금지 + 한국어 안내 + 외부 브라우저 버튼 ·
     unauthorized-domain → 폴백 금지 + 안내 + 외부 브라우저 버튼
  H. 일반 iOS Safari(CriOS 포함): 팝업 차단 → 리다이렉트 폴백 · 취소 안내 + 크롬(iOS googlechromes://) 버튼 + 주소 복사
  I. 리다이렉트 복귀: getRedirectResult 성공 → 로그인 반영·플래그 해제 / 미완료(널) 복귀 → 1회 안내 /
     오류 → 한국어 안내
  J. 실제 Firebase SDK(모의 드라이버 없음): 인앱 UA에서 배너 즉시 노출·Google 클릭은 모달만(팝업 0)·콘솔 0 ·
     일반 Android Chrome UA: SDK ready·persistence=local·인앱 배너 0
  K. 스크린샷: 라이브(PG_TAG=live)면 downloads/playground-auth-inapp-fix-375px.png

실행 예
  python3 verify_auth_inapp.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_auth_inapp.py
"""
import functools
import http.server
import json
import os
import socketserver
import sys
import threading
import time
import urllib.parse

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
TAG = os.environ.get("PG_TAG") or "local"
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-auth-inapp-{TAG}.json")
PORT = int(os.environ.get("PG_PORT") or 8798)
BASE_URL = os.environ.get("PG_BASE_URL")
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-auth-inapp-{TAG}")
os.makedirs(SHOT_DIR, exist_ok=True)

if BASE_URL:
    if not BASE_URL.endswith("/"):
        BASE_URL += "/"
    LIVE = True
else:
    BASE_URL = f"http://127.0.0.1:{PORT}/playground/"
    LIVE = False

INAPP_MSG = "지금은 앱 안 화면이라 구글 계정이 연결되지 않아요 · 크롬/외부 브라우저로 열면 터치 한 번으로 로그인돼요!"

UA = {
    "android_chrome": "Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    "android_wv": "Mozilla/5.0 (Linux; Android 13; SM-S918N Build/TP1A.220624.014; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/120.0.6099.144 Mobile Safari/537.36",
    "android_kakao": "Mozilla/5.0 (Linux; Android 13; SM-S918N Build/TP1A.220624.014; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/120.0.6099.144 Mobile Safari/537.36 KAKAOTALK 10.4.0",
    "android_naver": "Mozilla/5.0 (Linux; Android 13; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/120.0.0.0 Mobile Safari/537.36 NAVER(inapp; search; 1500; 12.8.0)",
    "android_insta": "Mozilla/5.0 (Linux; Android 13; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/120.0.0.0 Mobile Safari/537.36 Instagram 300.0.0.0 Android",
    "android_generic_wv": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Mobile Safari/537.36",
    "android_samsung": "Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) SamsungBrowser/23.0 Chrome/115.0.0.0 Mobile Safari/537.36",
    "android_firefox": "Mozilla/5.0 (Android 14; Mobile; rv:121.0) Gecko/121.0 Firefox/121.0",
    "ios_safari": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1",
    "ios_chrome": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/120.0.6099.119 Mobile/15E148 Safari/604.1",
    "ios_insta": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Instagram 300.0.0.0 (iPhone14,5; iOS 17_2; ko_KR; ko-KR; scale=3.00; 1170x2532; 500000000)",
    "ios_kakao": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 KAKAOTALK 10.4.0",
    "ios_fb": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 [FBAN/FBIOS;FBAV/440.0.0.0;FBBV/1;FBDV/iPhone14,5;FBMD/iPhone;FBSN/iOS;FBSV/17.2;FBSS/3;FBCR/;FBID/phone;FBLC/ko_KR;FBOP/5]",
    "ios_generic_no_version": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Safari/604.1",
    "desktop_chrome": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}

checks = {}
notes = []


def check(name, ok, detail=""):
    checks[name] = bool(ok)
    if not ok:
        print(f"FAIL {name} {str(detail)[:300]}")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(Quiet, directory=REPO_ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


class Bag:
    def __init__(self):
        self.console_errors = []
        self.page_errors = []
        self.bad_responses = []
        self.popups = []
        self.page = None

    def attach(self, page):
        self.page = page
        page.on("console", lambda m: self.console_errors.append(m.text[:300]) if m.type == "error" else None)
        page.on("pageerror", lambda e: self.page_errors.append(str(e)[:300]))

        def on_resp(r):
            u = r.url
            if r.status >= 400 and ("stepbystep-sketch.github.io" in u or "127.0.0.1" in u):
                self.bad_responses.append((r.status, u[:140]))
        page.on("response", on_resp)
        page.on("popup", lambda p: self.popups.append(p.url[:140]))


def xjson(v):
    return json.dumps(v, ensure_ascii=False)


MOCK_JS = r"""
(function(){
  var LS = window.localStorage;
  function read(k, d){ try { var v = LS.getItem(k); return v ? JSON.parse(v) : d; } catch(e){ return d; } }
  function write(k, v){ try { LS.setItem(k, JSON.stringify(v)); } catch(e){} }
  var M = {}; M.calls = [];
  var listener = null;
  function cur(){ try { return LS.getItem('__mock_uid') || null; } catch(e){ return null; } }
  function setUid(uid){
    try { if (uid) LS.setItem('__mock_uid', uid); else LS.removeItem('__mock_uid'); } catch(e){}
    if (listener) listener(uid ? { uid: uid } : null);
  }
  function mkErr(code){ var e = new Error(code); e.code = code; return e; }
  M.setNextUid = function(uid){ window.__PG_MOCK_NEXT_UID__ = uid; };
  M.dump = function(){ return { uid: cur(), profiles: read('__mock_profiles', {}), nicks: read('__mock_nicknames', {}), scores: read('__mock_scores', {}) }; };
  M.getCalls = function(){ return M.calls.slice(); };
  M.load = function(){ M.calls.push(['load']); return Promise.resolve(); };
  M.onAuthStateChange = function(cb){ listener = cb; Promise.resolve().then(function(){ var u = cur(); cb(u ? { uid: u } : null); }); return function(){ listener = null; }; };
  M.getRedirectResult = function(){
    M.calls.push(['getRedirectResult']);
    if (window.__PG_MOCK_REDIRECT_ERROR__) return Promise.reject(mkErr(window.__PG_MOCK_REDIRECT_ERROR__));
    var rr = window.__PG_MOCK_REDIRECT_RESULT__;
    if (rr && rr.uid) { setTimeout(function(){ setUid(rr.uid); }, 15); return Promise.resolve({ uid: rr.uid }); }
    return Promise.resolve(null);
  };
  M.signInPopup = function(){
    M.calls.push(['signInPopup']);
    var mode = window.__PG_MOCK_POPUP__ || null;
    if (mode === 'blocked') return Promise.reject(mkErr('auth/popup-blocked'));
    if (mode === 'closed') return Promise.reject(mkErr('auth/popup-closed-by-user'));
    if (mode === 'unsupported') return Promise.reject(mkErr('auth/operation-not-supported-in-this-environment'));
    if (mode === 'web-storage') return Promise.reject(mkErr('auth/web-storage-unsupported'));
    if (mode === 'persistence') return Promise.reject(mkErr('auth/unsupported-persistence-type'));
    if (mode === 'network') return Promise.reject(mkErr('auth/network-request-failed'));
    if (mode === 'unauthorized') return Promise.reject(mkErr('auth/unauthorized-domain'));
    var p = window.__PG_MOCK_NEXT_UID__ || 'mock-uid-1';
    return new Promise(function(resolve){ setTimeout(function(){ setUid(p); resolve({ uid: p }); }, 25); });
  };
  M.signInRedirect = function(){ M.calls.push(['signInRedirect']); return Promise.resolve(); };
  M.signOut = function(){ M.calls.push(['signOut']); setUid(null); return Promise.resolve(); };
  M.loadProfile = function(uid){
    M.calls.push(['loadProfile', uid]);
    var p = read('__mock_profiles', {})[uid];
    return Promise.resolve(p || null);
  };
  M.registerNickname = function(a){
    M.calls.push(['registerNickname', a.uid, a.lower]);
    var nk = read('__mock_nicknames', {});
    if (nk[a.lower] && nk[a.lower] !== a.uid) return Promise.reject(mkErr('pg/nickname-taken'));
    nk[a.lower] = a.uid; write('__mock_nicknames', nk);
    var ps = read('__mock_profiles', {}); ps[a.uid] = { nickname: a.nickname, nicknameLower: a.lower }; write('__mock_profiles', ps);
    return Promise.resolve(ps[a.uid]);
  };
  M.submitScore = function(a){
    M.calls.push(['submitScore', a.boardId, a.payload.value]);
    var sc = read('__mock_scores', {}); sc[a.boardId] = sc[a.boardId] || {};
    var prev = sc[a.boardId][a.uid]; var now = Date.now(); var p = a.payload;
    sc[a.boardId][a.uid] = { uid: a.uid, nickname: a.nickname, mode: a.mode, metric: p.metric, value: p.value, score: p.score,
      absDiffMs: p.absDiffMs, grade: p.grade || '', revived: !!p.revived, detail: p.detail || {}, createdAt: prev ? prev.createdAt : now, updatedAt: now };
    write('__mock_scores', sc);
    return Promise.resolve({ status: prev ? 'updated' : 'created', prev: prev || null });
  };
  M.fetchTop = function(a){
    M.calls.push(['fetchTop', a.boardId]);
    var board = read('__mock_scores', {})[a.boardId] || {};
    var list = Object.keys(board).map(function(k){ return Object.assign({ uid: k }, board[k]); });
    list.sort(function(x, y){ return a.boardId.indexOf('stopwatch_5s_') === 0 ? x.value - y.value : y.value - x.value; });
    return Promise.resolve({ entries: list.slice(0, a.limit || 10) });
  };
  M.deleteAccountData = function(a){ M.calls.push(['deleteAccountData', a.uid]); return Promise.resolve(); };
  window.__PG_AUTH_MOCK__ = M;
})();
"""


def init_script(seed=None):
    """seed: {mock, uid, profiles, nicks, scores, redirect_result, redirect_error, popup_mode, redirect_pending_ms}"""
    js = "try {\n"
    if seed:
        if seed.get("profiles") is not None:
            js += f"  localStorage.setItem('__mock_profiles', {xjson(xjson(seed['profiles']))});\n"
        if seed.get("nicks") is not None:
            js += f"  localStorage.setItem('__mock_nicknames', {xjson(xjson(seed['nicks']))});\n"
        if seed.get("scores") is not None:
            js += f"  localStorage.setItem('__mock_scores', {xjson(xjson(seed['scores']))});\n"
        if seed.get("uid"):
            js += f"  localStorage.setItem('__mock_uid', {xjson(seed['uid'])});\n"
        if seed.get("redirect_result") is not None:
            js += f"  window.__PG_MOCK_REDIRECT_RESULT__ = {xjson(seed['redirect_result'])};\n"
        if seed.get("redirect_error"):
            js += f"  window.__PG_MOCK_REDIRECT_ERROR__ = {xjson(seed['redirect_error'])};\n"
        if seed.get("popup_mode"):
            js += f"  window.__PG_MOCK_POPUP__ = {xjson(seed['popup_mode'])};\n"
        if seed.get("redirect_pending_ms") is not None:
            js += ("  try { if (window.top === window) sessionStorage.setItem('pg_auth_redirect_pending_v1', JSON.stringify({ at: Date.now() - "
                   + str(int(seed['redirect_pending_ms'])) + ", code: 'popup-blocked' })); } catch(e) {}\n")
    js += "} catch(e) {}\n"
    if seed and seed.get("mock"):
        js += MOCK_JS + "\n"
    return js


def new_ctx(browser, ua, seed=None, viewport=(375, 812), bag=None, clipboard=False):
    perms = ["clipboard-read", "clipboard-write"] if clipboard else []
    ctx = browser.new_context(viewport={"width": viewport[0], "height": viewport[1]}, locale="ko-KR", user_agent=ua, permissions=perms)
    if seed:
        js = init_script(seed)
        if js:
            ctx.add_init_script(script=js)
    page = ctx.new_page()
    if bag is not None:
        bag.attach(page)
    return ctx, page


def poll_js(page, js, timeout=8.0, step=0.15):
    t0 = time.time()
    last = None
    while time.time() - t0 < timeout:
        try:
            last = page.evaluate(js)
            if last:
                return last
        except Exception:
            pass
        time.sleep(step)
    return last


def ready(page, timeout=10):
    return poll_js(page, "() => { const s = window.PlaygroundAuth && window.PlaygroundAuth.getState(); return (s && s.authReady) ? s : null; }", timeout=timeout)


def calls(page):
    return [c[0] for c in page.evaluate("() => window.__PG_AUTH_MOCK__.getCalls()")]


def parse_intent(href):
    """intent://host/path?query#Intent;scheme=..;package=..;S.browser_fallback_url=..;end → dict"""
    if not href or not href.startswith("intent://"):
        return None
    body = href[len("intent://"):]
    if "#Intent;" not in body:
        return None
    target, frag = body.split("#Intent;", 1)
    if not frag.endswith(";end"):
        return None
    params = {}
    for kv in frag[:-len(";end")].split(";"):
        if "=" in kv:
            k, v = kv.split("=", 1)
            params[k] = v
    return {"target": target, "params": params}


# ══════════════════════════════════════════════════════════════════════════
#  A. 정적 산출물
# ══════════════════════════════════════════════════════════════════════════
def section_static():
    path = os.path.join(REPO_ROOT, "playground", "assets", "playground-auth.js")
    aj = open(path, encoding="utf-8").read()
    check("static_version_1_1_0", "var VERSION = '1.1.0';" in aj)
    check("static_msg_exact", INAPP_MSG in aj)
    for tok in ["KAKAOTALK", "NAVER", "Instagram", "FBAN", "FBAV", "Line/", "DaumApps", ";\\s*wv\\)", "WebView"]:
        check("static_token_" + tok.replace("\\", "").replace("*", "").replace("(", "").replace(")", "").replace(";", "").replace("/", ""), tok in aj)
    check("static_inapp_banner", "buildInappBanner" in aj and "data-pg-inapp-banner" in aj)
    check("static_inapp_modal", "pgAuthInappModal" in aj and "openInappModal" in aj)
    check("static_intent_scheme", "'intent://'" in aj and "package=com.android.chrome" in aj and "S.browser_fallback_url=" in aj and "scheme=" in aj)
    check("static_chrome_open_label", "크롬으로 열기" in aj)
    check("static_copy_label", "주소 복사" in aj and "navigator.clipboard" in aj and "execCommand('copy')" in aj)
    check("static_ios_safari_guide", "Safari 앱을 열고 주소창에 위 주소를 붙여넣으면" in aj)
    for code in ["popup-blocked", "operation-not-supported-in-this-environment", "web-storage-unsupported", "unsupported-persistence-type", "network-request-failed"]:
        check("static_fallback_code_" + code[:28], f"'{code}'" in aj.split("POPUP_REDIRECT_FALLBACK_CODES")[1].split("];")[0])
    fb_block = aj.split("POPUP_REDIRECT_FALLBACK_CODES")[1].split("];")[0]
    check("static_cancel_not_fallback", "popup-closed-by-user" not in fb_block)
    check("static_cancel_message", "로그인 창을 닫았어요" in aj)
    check("static_persistence_chain", "browserLocalPersistence" in aj and "browserSessionPersistence" in aj and "inMemoryPersistence" in aj and "setPersistence" in aj)
    check("static_prompt_select_account", "prompt: 'select_account'" in aj)
    check("static_get_redirect_result", "getRedirectResult" in aj and "handleRedirectResult" in aj and "auth_redirect_incomplete" in aj)
    check("static_redirect_pending_flag", "pg_auth_redirect_pending_v1" in aj)
    check("static_auth_notice", "buildNoticeBox" in aj and "data-pg-auth-notice" in aj)
    check("static_googlechrome_ios", "googlechrome" in aj)


# ══════════════════════════════════════════════════════════════════════════
#  B. UA 감지
# ══════════════════════════════════════════════════════════════════════════
EXPECT_ENV = {
    "android_chrome": dict(inapp=False, isAndroid=True, isIOS=False, browser="chrome"),
    "android_wv": dict(inapp=True, isAndroid=True, isIOS=False),
    "android_kakao": dict(inapp=True, isAndroid=True, isIOS=False, app="카카오톡"),
    "android_naver": dict(inapp=True, isAndroid=True, isIOS=False, app="네이버 앱"),
    "android_insta": dict(inapp=True, isAndroid=True, isIOS=False, app="인스타그램"),
    "android_generic_wv": dict(inapp=True, isAndroid=True, isIOS=False),
    "android_samsung": dict(inapp=False, isAndroid=True, isIOS=False, browser="samsung"),
    "android_firefox": dict(inapp=False, isAndroid=True, isIOS=False, browser="firefox"),
    "ios_safari": dict(inapp=False, isAndroid=False, isIOS=True, browser="safari"),
    "ios_chrome": dict(inapp=False, isAndroid=False, isIOS=True, browser="chrome-ios"),
    "ios_insta": dict(inapp=True, isAndroid=False, isIOS=True, app="인스타그램"),
    "ios_kakao": dict(inapp=True, isAndroid=False, isIOS=True, app="카카오톡"),
    "ios_fb": dict(inapp=True, isAndroid=False, isIOS=True, app="페이스북"),
    "ios_generic_no_version": dict(inapp=True, isAndroid=False, isIOS=True),
    "desktop_chrome": dict(inapp=False, isAndroid=False, isIOS=False),
}


def section_ua_detect(browser):
    for key, ua in UA.items():
        bag = Bag()
        ctx, page = new_ctx(browser, ua, seed={"mock": True}, bag=bag)
        page.goto(BASE_URL + "index.html", wait_until="load")
        st = ready(page, timeout=8)
        check(f"ua_{key}_ready", bool(st), str(st)[:120])
        env = page.evaluate("() => window.PlaygroundAuth._debug.env()")
        exp = EXPECT_ENV[key]
        ok = env.get("inapp") == exp["inapp"] and env.get("isAndroid") == exp["isAndroid"] and env.get("isIOS") == exp["isIOS"]
        if "browser" in exp:
            ok = ok and env.get("browser") == exp["browser"]
        if "app" in exp:
            ok = ok and env.get("appName") == exp["app"]
        check(f"ua_{key}_env", ok, f"{env} vs {exp}")
        check(f"ua_{key}_isInApp", page.evaluate("() => window.PlaygroundAuth.isInApp()") == exp["inapp"])
        check(f"ua_{key}_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:2]))
        check(f"ua_{key}_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:2]))
        ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  C. Android 인앱 (KAKAOTALK + wv) — 허브 배너·모달·intent·복사
# ══════════════════════════════════════════════════════════════════════════
def section_android_inapp_hub(browser):
    bag = Bag()
    ctx, page = new_ctx(browser, UA["android_kakao"], seed={"mock": True}, bag=bag, clipboard=True)
    page.goto(BASE_URL + "index.html", wait_until="load")
    st = ready(page, timeout=8)
    check("hub_kakao_ready", bool(st))
    check("hub_kakao_env_inapp", st and st["environment"]["inapp"] is True and st["environment"]["app"] == "카카오톡", str(st and st.get("environment")))

    banner = page.locator("#pgAuthInappBanner")
    check("hub_kakao_banner_visible", banner.count() == 1 and banner.is_visible())
    btxt = page.inner_text("#pgAuthInappBanner")
    check("hub_kakao_banner_msg", INAPP_MSG in btxt, btxt[:200])
    check("hub_kakao_banner_copy_btn", page.locator("#pgAuthInappBanner [data-pg-inapp-copy]").count() == 1)

    href = page.get_attribute("#pgAuthInappBanner [data-pg-inapp-chrome]", "href")
    parsed = parse_intent(href)
    check("hub_kakao_intent_parse", bool(parsed), str(href)[:200])
    if parsed:
        cur = page.url
        u = urllib.parse.urlparse(cur)
        check("hub_kakao_intent_target_path", parsed["target"] == u.netloc + u.path, parsed["target"])
        check("hub_kakao_intent_package", parsed["params"].get("package") == "com.android.chrome", parsed["params"])
        check("hub_kakao_intent_scheme", parsed["params"].get("scheme") == u.scheme, parsed["params"])
        fb = urllib.parse.unquote(parsed["params"].get("S.browser_fallback_url", ""))
        check("hub_kakao_intent_fallback_equals_url", fb == cur, fb)
    check("hub_kakao_intent_label", page.inner_text("#pgAuthInappBanner [data-pg-inapp-chrome]").strip() == "크롬으로 열기")

    # Google 버튼 클릭 → 모달만 열림(팝업/리다이렉트 시도 0)
    page.click("[data-pg-auth-top] [data-pg-au-signin]")
    poll_js(page, "() => document.getElementById('pgAuthInappModal').classList.contains('open')", timeout=4)
    check("hub_kakao_google_opens_modal", page.locator("#pgAuthInappModal.open").count() == 1)
    check("hub_kakao_no_popup_call", "signInPopup" not in calls(page) and "signInRedirect" not in calls(page), str(calls(page)))
    mtxt = page.inner_text("#pgAuthInappModal")
    check("hub_kakao_modal_msg", INAPP_MSG in mtxt, mtxt[:240])
    check("hub_kakao_modal_url", page.inner_text("#pgAuthInappUrl").strip() == page.url)
    mh = page.get_attribute("#pgAuthInappModal [data-pg-inapp-chrome]", "href")
    check("hub_kakao_modal_intent", parse_intent(mh) is not None and "package=com.android.chrome" in mh, str(mh)[:160])

    # 주소 복사 → 클립보드 실제 값 확인 + 버튼 피드백
    page.click("#pgAuthInappModal [data-pg-inapp-copy]")
    poll_js(page, "() => { const b = document.querySelector('#pgAuthInappModal [data-pg-inapp-copy]'); return b && b.textContent.indexOf('복사됨') >= 0; }", timeout=4)
    check("hub_kakao_copy_btn_feedback", "복사됨" in page.inner_text("#pgAuthInappModal [data-pg-inapp-copy]"))
    try:
        clip = page.evaluate("() => navigator.clipboard.readText()")
    except Exception as e:
        clip = f"<err {e}>"
    check("hub_kakao_clipboard_equals_url", clip == page.url, str(clip)[:160])
    check("hub_kakao_toast", "복사했어요" in (page.evaluate("() => { const t = document.getElementById('pgToast'); return t ? t.textContent : ''; }") or ""))

    # 닫기
    page.click("#pgAuthInappClose")
    check("hub_kakao_modal_closes", page.locator("#pgAuthInappModal.open").count() == 0)

    # 375px 가로 스크롤 없음
    over = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("hub_kakao_no_hscroll", over <= 1, str(over))
    check("hub_kakao_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("hub_kakao_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))

    # 스크린샷: 배너 + 모달이 함께 보이도록 모달 다시 열고 캡처
    page.click("[data-pg-auth-top] [data-pg-au-signin]")
    time.sleep(0.3)
    shot = os.path.join("/workspace/downloads", "playground-auth-inapp-fix-375px.png") if TAG == "live" else os.path.join(SHOT_DIR, "inapp_kakao_hub_modal_375.png")
    page.screenshot(path=shot, full_page=False)
    notes.append(f"screenshot: {shot}")
    ctx.close()

    # 쿼리 보존 확인 (classic-snake.html?utm_test=1)
    bag = Bag()
    ctx, page = new_ctx(browser, UA["android_wv"], seed={"mock": True}, bag=bag, clipboard=True)
    page.goto(BASE_URL + "classic-snake.html?utm_test=1&from=kakao", wait_until="load")
    ready(page, timeout=8)
    href = page.get_attribute("[data-pg-auth-panel] [data-pg-inapp-chrome]", "href")
    parsed = parse_intent(href)
    check("query_intent_parse", bool(parsed), str(href)[:200])
    if parsed:
        check("query_intent_keeps_query", "classic-snake.html?utm_test=1&from=kakao" in parsed["target"], parsed["target"])
        fb = urllib.parse.unquote(parsed["params"].get("S.browser_fallback_url", ""))
        check("query_intent_fallback_keeps_query", fb == page.url, fb)
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  D. Android 인앱 — classic-snake 패널·결과창·게임 무장애
# ══════════════════════════════════════════════════════════════════════════
def section_android_inapp_game(browser):
    bag = Bag()
    ctx, page = new_ctx(browser, UA["android_kakao"], seed={"mock": True}, bag=bag, clipboard=True)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    ready(page, timeout=8)
    panel = page.locator("[data-pg-auth-panel]")
    check("cs_kakao_panel_banner", panel.locator("[data-pg-inapp-banner]").count() == 1 and panel.locator("[data-pg-inapp-banner]").is_visible())
    ptxt = panel.inner_text()
    check("cs_kakao_panel_msg", INAPP_MSG in ptxt, ptxt[:200])
    check("cs_kakao_panel_no_google_btn", panel.locator("[data-pg-au-signin]").count() == 0)
    check("cs_kakao_hub_page_banner_absent", page.locator("#pgAuthInappBanner").count() == 0)
    check("cs_kakao_panel_chrome_btn", panel.locator("[data-pg-inapp-chrome]").count() == 1)
    check("cs_kakao_panel_copy_btn", panel.locator("[data-pg-inapp-copy]").count() == 1)

    # 상단 Google 버튼 클릭 → 모달
    page.click("[data-pg-auth-top] [data-pg-au-signin]")
    poll_js(page, "() => document.getElementById('pgAuthInappModal').classList.contains('open')", timeout=4)
    check("cs_kakao_top_google_modal", page.locator("#pgAuthInappModal.open").count() == 1)
    check("cs_kakao_no_popup", "signInPopup" not in calls(page), str(calls(page)))
    page.click("#pgAuthInappClose")

    # 게임 플레이(게스트) → 결과창 배너에 인앱 안내 + 탈출 버튼
    page.evaluate("() => { const D = window.__classicSnakeDebug; D.setManual(true); D.start('classic'); D.setState({ score: 30, foods: 3, level: 1 }); D.step(20); }")
    time.sleep(0.5)
    snap = page.evaluate("() => { const s = window.__classicSnakeDebug.snapshot(); return { screen: s.screen, score: s.result ? s.result.score : -1 }; }")
    check("cs_kakao_game_playable", snap["screen"] == "result" and snap["score"] == 30, str(snap))
    res = page.locator("[data-pg-auth-result]")
    rtxt = res.inner_text()
    check("cs_kakao_result_inapp_msg", "앱 안 화면" in rtxt and "크롬" in rtxt, rtxt[:200])
    check("cs_kakao_result_escape_btns", res.locator("[data-pg-inapp-chrome]").count() == 1 and res.locator("[data-pg-inapp-copy]").count() == 1)
    check("cs_kakao_result_no_google_btn", res.locator("[data-pg-au-signin]").count() == 0)
    check("cs_kakao_result_x_btn", res.locator(".pg-au-x").count() == 1)

    over = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("cs_kakao_no_hscroll", over <= 1, str(over))
    check("cs_kakao_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("cs_kakao_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    shot = os.path.join(SHOT_DIR, "inapp_kakao_classic_snake_375.png")
    page.screenshot(path=shot, full_page=False)
    notes.append(f"screenshot: {shot}")
    ctx.close()

    # stopwatch-5s 패널 배너 확인
    bag = Bag()
    ctx, page = new_ctx(browser, UA["android_wv"], seed={"mock": True}, bag=bag)
    page.goto(BASE_URL + "stopwatch-5s.html", wait_until="load")
    ready(page, timeout=8)
    panel = page.locator("[data-pg-auth-panel]")
    check("sw_wv_panel_banner", panel.locator("[data-pg-inapp-banner]").count() == 1 and INAPP_MSG in panel.inner_text())
    check("sw_wv_no_google_btn", panel.locator("[data-pg-au-signin]").count() == 0)
    check("sw_wv_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  E. 그 밖의 Android 인앱 UA — 일반 WebView·Instagram·NAVER
# ══════════════════════════════════════════════════════════════════════════
def section_other_android_inapp(browser):
    for key in ["android_generic_wv", "android_insta", "android_naver"]:
        bag = Bag()
        ctx, page = new_ctx(browser, UA[key], seed={"mock": True}, bag=bag, clipboard=True)
        page.goto(BASE_URL + "index.html", wait_until="load")
        ready(page, timeout=8)
        check(f"{key}_banner", page.locator("#pgAuthInappBanner").count() == 1 and INAPP_MSG in page.inner_text("#pgAuthInappBanner"))
        href = page.get_attribute("#pgAuthInappBanner [data-pg-inapp-chrome]", "href")
        check(f"{key}_intent", bool(parse_intent(href)))
        page.click("[data-pg-auth-top] [data-pg-au-signin]")
        poll_js(page, "() => document.getElementById('pgAuthInappModal').classList.contains('open')", timeout=4)
        check(f"{key}_modal_no_popup", page.locator("#pgAuthInappModal.open").count() == 1 and "signInPopup" not in calls(page))
        check(f"{key}_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
        ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  F. iOS 인앱 — Safari 안내 + 주소 복사 (크롬 intent 없음)
# ══════════════════════════════════════════════════════════════════════════
def section_ios_inapp(browser):
    for key in ["ios_insta", "ios_kakao", "ios_fb"]:
        bag = Bag()
        ctx, page = new_ctx(browser, UA[key], seed={"mock": True}, bag=bag, clipboard=True)
        page.goto(BASE_URL + "index.html", wait_until="load")
        ready(page, timeout=8)
        check(f"{key}_banner", page.locator("#pgAuthInappBanner").count() == 1 and page.locator("#pgAuthInappBanner").is_visible())
        check(f"{key}_banner_msg", INAPP_MSG in page.inner_text("#pgAuthInappBanner"))
        check(f"{key}_no_chrome_link_in_banner", page.locator("#pgAuthInappBanner [data-pg-inapp-chrome]").count() == 0)
        check(f"{key}_banner_safari_guide", "Safari" in page.inner_text("#pgAuthInappBanner"))
        check(f"{key}_banner_copy_btn", page.locator("#pgAuthInappBanner [data-pg-inapp-copy]").count() == 1)
        page.click("[data-pg-auth-top] [data-pg-au-signin]")
        poll_js(page, "() => document.getElementById('pgAuthInappModal').classList.contains('open')", timeout=4)
        check(f"{key}_modal_open", page.locator("#pgAuthInappModal.open").count() == 1)
        check(f"{key}_modal_no_popup", "signInPopup" not in calls(page) and "signInRedirect" not in calls(page), str(calls(page)))
        mtxt = page.inner_text("#pgAuthInappModal")
        check(f"{key}_modal_msg", INAPP_MSG in mtxt)
        check(f"{key}_modal_safari_guide", "Safari 앱을 열고 주소창에" in mtxt, mtxt[:200])
        check(f"{key}_modal_no_chrome_link", page.locator("#pgAuthInappModal [data-pg-inapp-chrome]").count() == 0)
        page.click("#pgAuthInappModal [data-pg-inapp-copy]")
        poll_js(page, "() => { const b = document.querySelector('#pgAuthInappModal [data-pg-inapp-copy]'); return b && b.textContent.indexOf('복사됨') >= 0; }", timeout=4)
        try:
            clip = page.evaluate("() => navigator.clipboard.readText()")
        except Exception as e:
            clip = f"<err {e}>"
        check(f"{key}_clipboard_equals_url", clip == page.url, str(clip)[:120])
        over = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
        check(f"{key}_no_hscroll", over <= 1, str(over))
        check(f"{key}_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
        check(f"{key}_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
        if key == "ios_insta":
            shot = os.path.join(SHOT_DIR, "inapp_ios_insta_hub_modal_375.png")
            page.screenshot(path=shot, full_page=False)
            notes.append(f"screenshot: {shot}")
        ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  G. 일반 Android Chrome — 팝업 우선·폴백 코드·취소 안내
# ══════════════════════════════════════════════════════════════════════════
def section_android_chrome(browser):
    # 1) 팝업 성공 → 닉네임 등록 모달
    bag = Bag()
    ctx, page = new_ctx(browser, UA["android_chrome"], seed={"mock": True}, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    st = ready(page, timeout=8)
    check("chrome_no_inapp_banner", page.locator("[data-pg-inapp-banner]").count() == 0 and page.locator("#pgAuthInappBanner").count() == 0)
    check("chrome_env_not_inapp", st and st["environment"]["inapp"] is False)
    page.click("[data-pg-auth-panel] [data-pg-au-signin]")
    poll_js(page, "() => document.getElementById('pgAuthNickModal').classList.contains('open')", timeout=6)
    check("chrome_popup_success_called", "signInPopup" in calls(page) and "signInRedirect" not in calls(page), str(calls(page)))
    check("chrome_popup_success_nick_modal", page.locator("#pgAuthNickModal.open").count() == 1)
    check("chrome_popup_no_inapp_modal", page.locator("#pgAuthInappModal.open").count() == 0)
    check("chrome_popup_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    ctx.close()

    # 2) 폴백 코드별로 popup 실패 → signInWithRedirect 자동 폴백 + 세션 플래그
    for mode, code in [("blocked", "popup-blocked"), ("unsupported", "operation-not-supported-in-this-environment"),
                       ("web-storage", "web-storage-unsupported"), ("persistence", "unsupported-persistence-type"),
                       ("network", "network-request-failed")]:
        bag = Bag()
        ctx, page = new_ctx(browser, UA["android_chrome"], seed={"mock": True, "popup_mode": mode}, bag=bag)
        page.goto(BASE_URL + "classic-snake.html", wait_until="load")
        ready(page, timeout=8)
        page.click("[data-pg-auth-panel] [data-pg-au-signin]")
        redirected = poll_js(page, "() => window.__PG_AUTH_MOCK__.getCalls().some(c => c[0] === 'signInRedirect')", timeout=5)
        cs = calls(page)
        check(f"chrome_fallback_{mode}_redirect", bool(redirected) and "signInPopup" in cs and "signInRedirect" in cs, str(cs))
        flag = page.evaluate("() => sessionStorage.getItem('pg_auth_redirect_pending_v1')")
        check(f"chrome_fallback_{mode}_pending_flag", bool(flag) and code in (flag or ""), str(flag))
        check(f"chrome_fallback_{mode}_no_inapp_modal", page.locator("#pgAuthInappModal.open").count() == 0)
        check(f"chrome_fallback_{mode}_errors_0", len(bag.page_errors) == 0 and len(bag.console_errors) == 0, f"{bag.page_errors[:2]} {bag.console_errors[:2]}")
        ctx.close()

    # 3) 취소(popup-closed-by-user) → 폴백 금지 + 한국어 안내 + 외부 브라우저 버튼
    bag = Bag()
    ctx, page = new_ctx(browser, UA["android_chrome"], seed={"mock": True, "popup_mode": "closed"}, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    ready(page, timeout=8)
    page.click("[data-pg-auth-panel] [data-pg-au-signin]")
    poll_js(page, "() => document.querySelector('[data-pg-auth-notice]')", timeout=5)
    cs = calls(page)
    check("chrome_cancel_no_redirect", "signInRedirect" not in cs, str(cs))
    notice = page.locator("[data-pg-auth-panel] [data-pg-auth-notice]")
    check("chrome_cancel_notice_shown", notice.count() == 1 and notice.get_attribute("data-pg-auth-notice") == "cancel")
    check("chrome_cancel_notice_msg", "로그인 창을 닫았어요" in notice.inner_text(), notice.inner_text()[:160])
    check("chrome_cancel_external_btn", notice.locator("[data-pg-inapp-chrome]").count() == 1 and (notice.locator("[data-pg-inapp-chrome]").get_attribute("href") or "").startswith("intent://"))
    check("chrome_cancel_copy_btn", notice.locator("[data-pg-inapp-copy]").count() == 1)
    check("chrome_cancel_toast", "로그인 창을 닫았어요" in (page.evaluate("() => { const t = document.getElementById('pgToast'); return t ? t.textContent : ''; }") or ""))
    check("chrome_cancel_errors_0", len(bag.page_errors) == 0 and len(bag.console_errors) == 0, f"{bag.page_errors[:2]} {bag.console_errors[:2]}")
    ctx.close()

    # 4) unauthorized-domain → 폴백 금지 + 안내 + 외부 브라우저 버튼
    bag = Bag()
    ctx, page = new_ctx(browser, UA["android_chrome"], seed={"mock": True, "popup_mode": "unauthorized"}, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    ready(page, timeout=8)
    page.click("[data-pg-auth-panel] [data-pg-au-signin]")
    poll_js(page, "() => document.querySelector('[data-pg-auth-notice]')", timeout=5)
    notice = page.locator("[data-pg-auth-panel] [data-pg-auth-notice]")
    check("chrome_unauth_no_redirect", "signInRedirect" not in calls(page), str(calls(page)))
    check("chrome_unauth_notice", notice.count() == 1 and "허용" in notice.inner_text(), notice.inner_text()[:160] if notice.count() else "")
    check("chrome_unauth_external_btn", notice.locator("[data-pg-inapp-chrome]").count() == 1)
    ctx.close()

    # 5) 재시도 성공 시 안내 제거
    bag = Bag()
    ctx, page = new_ctx(browser, UA["android_chrome"], seed={"mock": True, "popup_mode": "closed"}, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    ready(page, timeout=8)
    page.click("[data-pg-auth-panel] [data-pg-au-signin]")
    poll_js(page, "() => document.querySelector('[data-pg-auth-notice]')", timeout=5)
    page.evaluate("() => { window.__PG_MOCK_POPUP__ = null; }")
    page.click("[data-pg-auth-panel] [data-pg-au-signin]")
    poll_js(page, "() => document.getElementById('pgAuthNickModal').classList.contains('open')", timeout=6)
    check("chrome_retry_clears_notice", page.locator("[data-pg-auth-notice]").count() == 0 and page.locator("#pgAuthNickModal.open").count() == 1)
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  H. 일반 iOS Safari / CriOS
# ══════════════════════════════════════════════════════════════════════════
def section_ios_normal(browser):
    # Safari: 팝업 차단 → 리다이렉트 폴백
    bag = Bag()
    ctx, page = new_ctx(browser, UA["ios_safari"], seed={"mock": True, "popup_mode": "blocked"}, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    st = ready(page, timeout=8)
    check("ios_safari_not_inapp", st and st["environment"]["inapp"] is False and st["environment"]["browser"] == "safari")
    check("ios_safari_no_banner", page.locator("[data-pg-inapp-banner]").count() == 0)
    page.click("[data-pg-auth-panel] [data-pg-au-signin]")
    redirected = poll_js(page, "() => window.__PG_AUTH_MOCK__.getCalls().some(c => c[0] === 'signInRedirect')", timeout=5)
    check("ios_safari_blocked_fallback_redirect", bool(redirected), str(calls(page)))
    check("ios_safari_errors_0", len(bag.page_errors) == 0 and len(bag.console_errors) == 0, f"{bag.page_errors[:2]} {bag.console_errors[:2]}")
    ctx.close()

    # Safari: 취소 → 안내 + iOS 크롬(googlechromes://) 버튼 + 주소 복사
    bag = Bag()
    ctx, page = new_ctx(browser, UA["ios_safari"], seed={"mock": True, "popup_mode": "closed"}, bag=bag, clipboard=True)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    ready(page, timeout=8)
    page.click("[data-pg-auth-panel] [data-pg-au-signin]")
    poll_js(page, "() => document.querySelector('[data-pg-auth-notice]')", timeout=5)
    notice = page.locator("[data-pg-auth-panel] [data-pg-auth-notice]")
    check("ios_safari_cancel_notice", notice.count() == 1 and "로그인 창을 닫았어요" in notice.inner_text())
    href = notice.locator("[data-pg-inapp-chrome]").get_attribute("href") if notice.locator("[data-pg-inapp-chrome]").count() else ""
    u = urllib.parse.urlparse(page.url)
    exp_ios_chrome = "googlechrome" + ("s" if u.scheme == "https" else "") + "://" + u.netloc + u.path
    check("ios_safari_notice_chrome_ios_link", (href or "").startswith("googlechrome"), str(href))
    check("ios_safari_notice_chrome_ios_path", (href or "") == exp_ios_chrome, f"{href} vs {exp_ios_chrome}")
    check("ios_safari_notice_copy_btn", notice.locator("[data-pg-inapp-copy]").count() == 1)
    check("ios_safari_notice_guide", "팝업" in notice.inner_text() and "Safari" in notice.inner_text())
    page.click("[data-pg-auth-panel] [data-pg-inapp-copy]")
    poll_js(page, "() => document.querySelector('[data-pg-auth-panel] [data-pg-inapp-copy]').textContent.indexOf('복사됨') >= 0", timeout=4)
    try:
        clip = page.evaluate("() => navigator.clipboard.readText()")
    except Exception as e:
        clip = f"<err {e}>"
    check("ios_safari_copy_clipboard", clip == page.url, str(clip)[:120])
    check("ios_safari_cancel_errors_0", len(bag.page_errors) == 0 and len(bag.console_errors) == 0, f"{bag.page_errors[:2]} {bag.console_errors[:2]}")
    ctx.close()

    # CriOS: 인앱 아님 + 팝업 성공
    bag = Bag()
    ctx, page = new_ctx(browser, UA["ios_chrome"], seed={"mock": True}, bag=bag)
    page.goto(BASE_URL + "index.html", wait_until="load")
    ready(page, timeout=8)
    page.click("[data-pg-auth-top] [data-pg-au-signin]")
    poll_js(page, "() => document.getElementById('pgAuthNickModal').classList.contains('open')", timeout=6)
    check("ios_crios_popup_success", page.locator("#pgAuthNickModal.open").count() == 1, str(calls(page)))
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  I. 리다이렉트 복귀 (getRedirectResult)
# ══════════════════════════════════════════════════════════════════════════
def section_redirect_return(browser):
    # 1) 성공 복귀 → 로그인 반영 + 플래그 해제
    bag = Bag()
    seed = {"mock": True, "redirect_result": {"uid": "uid-RS"}, "redirect_pending_ms": 3000,
            "profiles": {"uid-RS": {"nickname": "리다이렉트왕", "nicknameLower": "리다이렉트왕"}},
            "nicks": {"리다이렉트왕": "uid-RS"}, "scores": {}}
    ctx, page = new_ctx(browser, UA["android_chrome"], seed=seed, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    st = poll_js(page, "() => { const s = window.PlaygroundAuth && window.PlaygroundAuth.getState(); return (s && s.authReady && s.user) ? s : null; }", timeout=8)
    check("redirect_success_signed_in", bool(st) and st["user"]["uid"] == "uid-RS" and st["user"]["nickname"] == "리다이렉트왕", str(st and st.get("user")))
    check("redirect_success_flag_cleared", page.evaluate("() => sessionStorage.getItem('pg_auth_redirect_pending_v1')") is None)
    check("redirect_success_no_notice", page.locator("[data-pg-auth-notice]").count() == 0)
    check("redirect_success_chip", page.locator("[data-pg-auth-top] .pg-au-chip").count() == 1)
    check("redirect_success_get_redirect_called", "getRedirectResult" in calls(page), str(calls(page)))
    check("redirect_success_errors_0", len(bag.page_errors) == 0 and len(bag.console_errors) == 0, f"{bag.page_errors[:2]} {bag.console_errors[:2]}")
    ctx.close()

    # 2) 미완료 복귀(null + 최근 플래그) → 1회 안내 + 플래그 해제
    bag = Bag()
    ctx, page = new_ctx(browser, UA["android_chrome"], seed={"mock": True, "redirect_pending_ms": 3000}, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    poll_js(page, "() => document.querySelector('[data-pg-auth-notice]')", timeout=8)
    notice = page.locator("[data-pg-auth-panel] [data-pg-auth-notice]")
    check("redirect_incomplete_notice", notice.count() == 1 and notice.get_attribute("data-pg-auth-notice") == "redirect-incomplete", notice.inner_text()[:160] if notice.count() else "")
    check("redirect_incomplete_msg", "완료하지 못하고 돌아왔어요" in notice.inner_text())
    check("redirect_incomplete_escape_btns", notice.locator("[data-pg-inapp-chrome]").count() == 1 and notice.locator("[data-pg-inapp-copy]").count() == 1)
    check("redirect_incomplete_flag_cleared", page.evaluate("() => sessionStorage.getItem('pg_auth_redirect_pending_v1')") is None)
    ctx.close()

    # 3) 오래된 플래그(TTL 초과) → 안내 없음
    bag = Bag()
    ctx, page = new_ctx(browser, UA["android_chrome"], seed={"mock": True, "redirect_pending_ms": 600000}, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    ready(page, timeout=8)
    time.sleep(0.6)
    check("redirect_stale_flag_no_notice", page.locator("[data-pg-auth-notice]").count() == 0)
    ctx.close()

    # 4) getRedirectResult 오류 → 한국어 안내
    bag = Bag()
    ctx, page = new_ctx(browser, UA["android_chrome"], seed={"mock": True, "redirect_error": "auth/network-request-failed"}, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    poll_js(page, "() => document.querySelector('[data-pg-auth-notice]')", timeout=8)
    notice = page.locator("[data-pg-auth-panel] [data-pg-auth-notice]")
    check("redirect_error_notice", notice.count() == 1 and notice.get_attribute("data-pg-auth-notice") == "error")
    check("redirect_error_msg", "네트워크" in notice.inner_text(), notice.inner_text()[:160] if notice.count() else "")
    check("redirect_error_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:2]))
    ctx.close()

    # 5) 데스크톱: 오류 안내는 뜨지만 외부 브라우저 버튼은 없음
    bag = Bag()
    ctx, page = new_ctx(browser, UA["desktop_chrome"], seed={"mock": True, "popup_mode": "unauthorized"}, viewport=(1280, 900), bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    ready(page, timeout=8)
    page.click("[data-pg-auth-panel] [data-pg-au-signin]")
    poll_js(page, "() => document.querySelector('[data-pg-auth-notice]')", timeout=5)
    notice = page.locator("[data-pg-auth-panel] [data-pg-auth-notice]")
    check("desktop_error_notice", notice.count() == 1 and "허용" in notice.inner_text())
    check("desktop_error_no_mobile_escape_btns", notice.locator("[data-pg-inapp-chrome]").count() == 0 and notice.locator("[data-pg-inapp-copy]").count() == 0)
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  J. 실제 Firebase SDK (모의 드라이버 없음)
# ══════════════════════════════════════════════════════════════════════════
def section_real_sdk(browser):
    # 인앱 UA: SDK 없이도 배너 즉시 노출, Google 클릭은 모달만(팝업 0), 콘솔 에러 0
    for key in ["android_kakao", "ios_insta"]:
        bag = Bag()
        ctx, page = new_ctx(browser, UA[key], seed=None, bag=bag)
        page.goto(BASE_URL + "index.html", wait_until="load")
        banner_early = page.locator("#pgAuthInappBanner").count() == 1
        check(f"real_{key}_banner_early", banner_early)
        st = poll_js(page, "() => { const s = window.PlaygroundAuth && window.PlaygroundAuth.getState(); return (s && s.sdk === 'ready' && s.authReady) ? s : null; }", timeout=15)
        check(f"real_{key}_sdk_ready", bool(st), str(st)[:160])
        if st:
            check(f"real_{key}_env_inapp", st["environment"]["inapp"] is True)
            check(f"real_{key}_signed_out", st["user"] is None)
        page.click("[data-pg-auth-top] [data-pg-au-signin]")
        poll_js(page, "() => document.getElementById('pgAuthInappModal').classList.contains('open')", timeout=4)
        check(f"real_{key}_modal_open", page.locator("#pgAuthInappModal.open").count() == 1)
        check(f"real_{key}_no_notice_unauth", page.locator("[data-pg-auth-notice]").count() == 0)
        time.sleep(0.6)
        check(f"real_{key}_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
        check(f"real_{key}_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
        check(f"real_{key}_4xx_0", len(bag.bad_responses) == 0, str(bag.bad_responses[:3]))
        ctx.close()

    # 일반 Android Chrome UA: SDK ready · persistence=local · 인앱 배너 0 · 콘솔 0
    for key in ["android_chrome", "ios_safari"]:
        bag = Bag()
        ctx, page = new_ctx(browser, UA[key], seed=None, bag=bag)
        page.goto(BASE_URL + "classic-snake.html", wait_until="load")
        st = poll_js(page, "() => { const s = window.PlaygroundAuth && window.PlaygroundAuth.getState(); return (s && s.sdk === 'ready' && s.authReady) ? s : null; }", timeout=15)
        check(f"real_{key}_sdk_ready", bool(st), str(st)[:160])
        if st:
            check(f"real_{key}_not_inapp", st["environment"]["inapp"] is False)
            check(f"real_{key}_persistence_local", st.get("persistence") == "local", str(st.get("persistence")))
        check(f"real_{key}_no_inapp_banner", page.locator("[data-pg-inapp-banner]").count() == 0 and page.locator("#pgAuthInappBanner").count() == 0)
        check(f"real_{key}_google_btn_in_panel", page.locator("[data-pg-auth-panel] [data-pg-au-signin]").count() == 1)
        check(f"real_{key}_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
        check(f"real_{key}_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
        check(f"real_{key}_4xx_0", len(bag.bad_responses) == 0, str(bag.bad_responses[:3]))
        ctx.close()

    # 데스크톱 real SDK: 인앱 배너 0 + 버전 1.1.0
    bag = Bag()
    ctx, page = new_ctx(browser, UA["desktop_chrome"], seed=None, viewport=(1280, 900), bag=bag)
    page.goto(BASE_URL + "index.html", wait_until="load")
    st = poll_js(page, "() => { const s = window.PlaygroundAuth && window.PlaygroundAuth.getState(); return (s && s.sdk === 'ready' && s.authReady) ? s : null; }", timeout=15)
    check("real_desktop_version", page.evaluate("() => window.PlaygroundAuth.VERSION") == "1.1.0")
    check("real_desktop_no_banner", page.locator("#pgAuthInappBanner").count() == 0)
    check("real_desktop_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    ctx.close()


def main():
    srv = None
    if not LIVE:
        srv = serve()
    print(f"[verify_auth_inapp] TAG={TAG} BASE_URL={BASE_URL}")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        t0 = time.time()
        section_static()
        print("  A static done", round(time.time() - t0, 1))
        section_ua_detect(browser)
        print("  B ua detect done", round(time.time() - t0, 1))
        section_android_inapp_hub(browser)
        print("  C android inapp hub done", round(time.time() - t0, 1))
        section_android_inapp_game(browser)
        print("  D android inapp game done", round(time.time() - t0, 1))
        section_other_android_inapp(browser)
        print("  E other android inapp done", round(time.time() - t0, 1))
        section_ios_inapp(browser)
        print("  F ios inapp done", round(time.time() - t0, 1))
        section_android_chrome(browser)
        print("  G android chrome done", round(time.time() - t0, 1))
        section_ios_normal(browser)
        print("  H ios normal done", round(time.time() - t0, 1))
        section_redirect_return(browser)
        print("  I redirect return done", round(time.time() - t0, 1))
        section_real_sdk(browser)
        print("  J real sdk done", round(time.time() - t0, 1))
        browser.close()
    if srv:
        srv.shutdown()
    passed = sum(1 for v in checks.values() if v)
    total = len(checks)
    result = {
        "tag": TAG, "base_url": BASE_URL, "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "passed": passed, "total": total, "failed": [k for k, v in checks.items() if not v],
        "checks": checks, "notes": notes,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\n[verify_auth_inapp] {TAG}: {passed}/{total} PASS → {OUT}")
    if passed != total:
        print("FAILED:", ", ".join(result["failed"]))
        sys.exit(1)


if __name__ == "__main__":
    main()
