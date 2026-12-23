#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 Firebase Google 로그인·랭킹 연동 (playground-auth.js v1.0.0) 로컬·라이브 전수 검증 (Playwright)

검증 항목
  A. 정적 산출물: playground-auth.js(동적 ESM CDN·팝업→리다이렉트 폴백·닉네임 검증·Math.max 병합·
     즉시 삭제·계정/기록 삭제) · firestore.rules(본인 uid·하향 금지·Hard Cap·10초 쿨다운·revived) ·
     5개 페이지 배선(hub/classic-snake/stopwatch-5s/tail-cut-snake/neon-ladder) · '곧 지원' 제거 ·
     privacy.html 개정(시행일 2026-12-23·Google 로그인 선택 수집 항목·국외 이전·즉시 삭제·게스트 미수집)
  B. 실제 Firebase v11 modular SDK 로드(모의 드라이버 없이): 5개 연동 페이지 + brain-snap + privacy
     콘솔 에러 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 204 · 슬롯 'Google로 계속하기' 노출
  C. 유닛테스트: validateNickname(2~12자 한글/영문/숫자/_ · 사칭·금지어) · isBetter(점수↑·오차↓)
  D. 게스트 플레이 무장애(실제 SDK): 4개 게임 결과창·로컬 기록 저장·닫기 가능한 로그인 안내 1회 노출
     (세션당 1회 — 닫으면 새로고침 후에도 재노출 0) · 강제 로그인 모달 0
  E. 모의 드라이버: Google로 계속하기 → 최초 1회 닉네임 등록 모달(검증 메시지·중복·등록) → 칩/프로필
  F. 닉네임 중복 방지(트랜잭션) · 닉네임 변경(기존 인덱스 해제) · 예약어 차단
  G. 게스트 → 로그인 최고기록 Math.max 1회 병합: 로컬↑ → Firestore 상향 갱신 / Firestore↑ → 하향 덮어쓰기 0
     + 로컬 TOP5에만 반영 / 1회 플래그(sessionStorage)
  H. 실시간 TOP 10 랭킹 탭(내 기록 ↔ 글로벌 커뮤니티): classic-snake·stopwatch — 정렬·부활 사용 배지·
     내 행 '나' 표시·모드 전환 시 보드 질의·커뮤니티 기록 고지
  I. 로그인 상태 결과창 랭킹 동기화: classic-snake·stopwatch·tail-cut-snake(revived 플래그)·neon-ladder
  J. 게스트 결과창 배너에서 바로 로그인 → 직전 결과 자동 재동기화
  K. 장애 대응: 랭킹 read 실패·submit 실패·SDK 로드 실패에도 게임/게스트 플레이 100% 무장애
  L. 로그아웃 → 게스트 복귀 · 계정 및 기록 즉시 삭제(2단계 확인 → 일괄 삭제) · 삭제 실패 시 계정 유지
  M. GA4 이벤트(collect 204): auth_signin_click·auth_signin_success·auth_nickname_submit·auth_merge·
     leaderboard_view·auth_logout·auth_delete_success

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_auth.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_auth.py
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
import urllib.request

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
TAG = os.environ.get("PG_TAG") or "local"
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-auth-{TAG}.json")
PORT = int(os.environ.get("PG_PORT") or 8797)
BASE_URL = os.environ.get("PG_BASE_URL")           # 예: https://stepbystep-sketch.github.io/playground/
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-auth-{TAG}")
os.makedirs(SHOT_DIR, exist_ok=True)

if BASE_URL:
    if not BASE_URL.endswith("/"):
        BASE_URL += "/"
    SITE_BASE = urllib.parse.urljoin(BASE_URL, "../")
else:
    BASE_URL = f"http://127.0.0.1:{PORT}/playground/"
    SITE_BASE = f"http://127.0.0.1:{PORT}/"

FIREBASE_CONFIG = {
    "apiKey": "AIzaSyAN-o3yyZ1d-Z0PVCcUp_UmQFEP4SAa1Do",
    "authDomain": "stepbystep-playground.firebaseapp.com",
    "projectId": "stepbystep-playground",
    "storageBucket": "stepbystep-playground.firebasestorage.app",
    "messagingSenderId": "392485216896",
    "appId": "1:392485216896:web:63c3832255e032d1137c65",
}

checks = {}
notes = []


def check(name, ok, detail=""):
    checks[name] = bool(ok)
    if not ok:
        print(f"FAIL {name} {detail[:300]}")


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
        self.collect = []          # (status, en)
        self.popups = []
        self.page = None

    def attach(self, page):
        self.page = page
        page.on("console", lambda m: self.console_errors.append(m.text[:300]) if m.type == "error" else None)
        page.on("pageerror", lambda e: self.page_errors.append(str(e)[:300]))

        def on_resp(r):
            u = r.url
            if "google-analytics.com" in u and "/g/collect" in u:
                try:
                    pd = r.request.post_data
                    if pd:
                        # GA4는 여러 이벤트를 한 POST 본문에 줄바꿈으로 묶어 보낸다
                        for ln in pd.split("\n"):
                            ln = ln.strip()
                            if not ln:
                                continue
                            q = dict(urllib.parse.parse_qsl(ln))
                            if q.get("en"):
                                self.collect.append((r.status, q.get("en")))
                    else:
                        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(u).query))
                        if q.get("en"):
                            self.collect.append((r.status, q.get("en")))
                except Exception:
                    pass
            if r.status >= 400 and ("stepbystep-sketch.github.io" in u or "127.0.0.1" in u):
                self.bad_responses.append((r.status, u[:140]))
        page.on("response", on_resp)
        page.on("popup", lambda p: self.popups.append(p.url[:140]))

    def events(self):
        return [en for (st, en) in self.collect if st == 204 and en]

    def has_event(self, name, min_count=1, timeout=6.0):
        t0 = time.time()
        while time.time() - t0 < timeout:
            if self.events().count(name) >= min_count:
                return True
            if self.page is not None:
                # GA4는 이벤트를 배치로 묶어 보낸다 — 다음 gtag 이벤트로 큐를 바로 플러시
                try:
                    self.page.evaluate("() => { try { if (window.gtag) window.gtag('event', 'pg_flush'); } catch(e){} }")
                except Exception:
                    pass
            time.sleep(0.3)
        return self.events().count(name) >= min_count

    def wait_collect_204(self, timeout=8.0):
        t0 = time.time()
        while time.time() - t0 < timeout:
            if any(s == 204 for s, en in self.collect):
                return True
            if self.page is not None:
                try:
                    self.page.evaluate("() => { try { if (window.gtag) window.gtag('event', 'pg_flush'); } catch(e){} }")
                except Exception:
                    pass
            time.sleep(0.3)
        return any(s == 204 for s, en in self.collect)


def xjson(v):
    return json.dumps(v, ensure_ascii=False)


MOCK_JS = r"""
(function(){
  var LS = window.localStorage;
  function read(k, d){ try { var v = LS.getItem(k); return v ? JSON.parse(v) : d; } catch(e){ return d; } }
  function write(k, v){ try { LS.setItem(k, JSON.stringify(v)); } catch(e){} }
  var M = {};
  M.calls = [];
  var listener = null;
  function cur(){ try { return LS.getItem('__mock_uid') || null; } catch(e){ return null; } }
  function setUid(uid){
    try { if (uid) LS.setItem('__mock_uid', uid); else LS.removeItem('__mock_uid'); } catch(e){}
    if (listener) listener(uid ? { uid: uid } : null);
  }
  M.fire = setUid;
  M.setNextUid = function(uid){ window.__PG_MOCK_NEXT_UID__ = uid; };
  M.dump = function(){ return { uid: cur(), profiles: read('__mock_profiles', {}), nicks: read('__mock_nicknames', {}), scores: read('__mock_scores', {}) }; };
  M.getCalls = function(){ return M.calls.slice(); };
  function fail(kind){ var f = window.__PG_MOCK_FAIL__ || {}; return f[kind] || null; }
  function mkErr(code){ var e = new Error(code); e.code = code; return e; }
  M.load = function(){ if (fail('load')) return Promise.reject(mkErr('auth/network-request-failed')); return Promise.resolve(); };
  M.onAuthStateChange = function(cb){ listener = cb; Promise.resolve().then(function(){ cb(cur() ? { uid: cur() } : null); }); return function(){ listener = null; }; };
  M.getRedirectResult = function(){ return Promise.resolve(null); };
  M.signInPopup = function(){
    M.calls.push(['signInPopup']);
    if (window.__PG_MOCK_POPUP__ === 'blocked') return Promise.reject(mkErr('auth/popup-blocked'));
    var p = window.__PG_MOCK_NEXT_UID__ || 'mock-uid-1';
    return new Promise(function(resolve){ setTimeout(function(){ setUid(p); resolve({ uid: p }); }, 25); });
  };
  M.signInRedirect = function(){ M.calls.push(['signInRedirect']); window.__PG_MOCK_REDIRECTED__ = true; return Promise.resolve(); };
  M.signOut = function(){ M.calls.push(['signOut']); setUid(null); return Promise.resolve(); };
  M.loadProfile = function(uid){
    M.calls.push(['loadProfile', uid]);
    if (fail('profile')) return Promise.reject(mkErr(fail('profile')));
    var p = read('__mock_profiles', {})[uid];
    return Promise.resolve(p || null);
  };
  M.registerNickname = function(a){
    M.calls.push(['registerNickname', a.uid, a.lower]);
    if (fail('register')) return Promise.reject(mkErr(fail('register')));
    var nk = read('__mock_nicknames', {});
    if (nk[a.lower] && nk[a.lower] !== a.uid) return Promise.reject(mkErr('pg/nickname-taken'));
    if (a.prevLower && nk[a.prevLower] === a.uid && a.prevLower !== a.lower) delete nk[a.prevLower];
    nk[a.lower] = a.uid; write('__mock_nicknames', nk);
    var ps = read('__mock_profiles', {}); ps[a.uid] = { nickname: a.nickname, nicknameLower: a.lower }; write('__mock_profiles', ps);
    return Promise.resolve(ps[a.uid]);
  };
  function isStopwatch(b){ return b.indexOf('stopwatch_5s_') === 0; }
  function better(b, nextV, prevV){ return isStopwatch(b) ? Number(nextV) < Number(prevV) : Number(nextV) > Number(prevV); }
  M.submitScore = function(a){
    M.calls.push(['submitScore', a.boardId, a.payload.value]);
    if (fail('submit')) return Promise.reject(mkErr(fail('submit')));
    var sc = read('__mock_scores', {}); sc[a.boardId] = sc[a.boardId] || {};
    var prev = sc[a.boardId][a.uid]; var now = Date.now(); var p = a.payload;
    if (!prev) {
      sc[a.boardId][a.uid] = { uid: a.uid, nickname: a.nickname, mode: a.mode, metric: p.metric, value: p.value, score: p.score,
        absDiffMs: p.absDiffMs, grade: p.grade || '', revived: !!p.revived, detail: p.detail || {}, createdAt: now, updatedAt: now };
      write('__mock_scores', sc);
      return Promise.resolve({ status: 'created' });
    }
    if (!better(a.boardId, p.value, prev.value)) return Promise.resolve({ status: 'not_improved', prev: prev });
    if (now - prev.updatedAt < 10000) return Promise.resolve({ status: 'cooldown', waitMs: Math.max(500, 10000 - (now - prev.updatedAt)), prev: prev });
    var next = Object.assign({}, prev, { nickname: a.nickname, mode: a.mode, metric: p.metric, value: p.value, score: p.score,
      absDiffMs: p.absDiffMs, grade: p.grade || '', revived: !!p.revived, detail: p.detail || {}, updatedAt: now });
    sc[a.boardId][a.uid] = next; write('__mock_scores', sc);
    return Promise.resolve({ status: 'updated', prev: prev });
  };
  M.fetchTop = function(a){
    M.calls.push(['fetchTop', a.boardId]);
    if (fail('read')) return Promise.reject(mkErr(fail('read')));
    var board = read('__mock_scores', {})[a.boardId] || {};
    var list = Object.keys(board).map(function(k){ return Object.assign({ uid: k }, board[k]); });
    list.sort(function(x, y){ return isStopwatch(a.boardId) ? x.value - y.value : y.value - x.value; });
    return Promise.resolve({ entries: list.slice(0, a.limit || 10) });
  };
  M.deleteAccountData = function(a){
    M.calls.push(['deleteAccountData', a.uid, a.lower]);
    if (fail('delete')) return Promise.reject(mkErr(fail('delete')));
    var sc = read('__mock_scores', {});
    Object.keys(sc).forEach(function(b){ delete sc[b][a.uid]; });
    write('__mock_scores', sc);
    var ps = read('__mock_profiles', {}); delete ps[a.uid]; write('__mock_profiles', ps);
    var nk = read('__mock_nicknames', {}); if (a.lower && nk[a.lower] === a.uid) delete nk[a.lower]; write('__mock_nicknames', nk);
    setUid(null);
    return Promise.resolve();
  };
  window.__PG_AUTH_MOCK__ = M;
})();
"""


def init_script(seed=None):
    """seed: {uid, profiles, nicks, scores, records, ss, nextUid, mock: True/False}"""
    js = ""
    if seed:
        js += "try {\n"
        js += "  if (!localStorage.getItem('__mock_applied')) {\n"
        if seed.get("profiles") is not None:
            js += f"    localStorage.setItem('__mock_profiles', {xjson(xjson(seed['profiles']))});\n"
        if seed.get("nicks") is not None:
            js += f"    localStorage.setItem('__mock_nicknames', {xjson(xjson(seed['nicks']))});\n"
        if seed.get("scores") is not None:
            js += f"    localStorage.setItem('__mock_scores', {xjson(xjson(seed['scores']))});\n"
        if seed.get("records") is not None:
            js += f"    localStorage.setItem('pg_records_v1', {xjson(xjson(seed['records']))});\n"
        if seed.get("uid"):
            js += f"    localStorage.setItem('__mock_uid', {xjson(seed['uid'])});\n"
        js += "    localStorage.setItem('__mock_applied', '1');\n"
        js += "  }\n"
        if seed.get("ss"):
            for k, v in seed["ss"].items():
                js += f"  try {{ sessionStorage.setItem({xjson(k)}, {xjson(v)}); }} catch(e) {{}}\n"
        js += f"  window.__PG_MOCK_NEXT_UID__ = {xjson(seed.get('nextUid') or 'mock-uid-1')};\n"
        if seed.get("fail"):
            js += f"  window.__PG_MOCK_FAIL__ = {xjson(seed['fail'])};\n"
        js += "} catch(e) {}\n"
    if seed and seed.get("mock"):
        js += MOCK_JS + "\n"
    return js


def new_ctx(browser, seed=None, viewport=(1280, 900), bag=None):
    ctx = browser.new_context(viewport={"width": viewport[0], "height": viewport[1]}, locale="ko-KR")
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


def get_mock(page):
    return page.evaluate("() => window.__PG_AUTH_MOCK__.dump()")


def get_calls(page):
    return page.evaluate("() => window.__PG_AUTH_MOCK__.getCalls()")


def new_bag(ctx_page):
    return getattr(ctx_page, "_pgbag", None)


# ══════════════════════════════════════════════════════════════════════════
#  A. 정적 산출물
# ══════════════════════════════════════════════════════════════════════════
def section_static():
    rp = lambda *p: os.path.join(REPO_ROOT, *p)
    auth_js_path = rp("playground", "assets", "playground-auth.js")
    rules_path = rp("playground", "tools", "firestore.rules")
    check("static_auth_js_exists", os.path.isfile(auth_js_path))
    check("static_rules_exists", os.path.isfile(rules_path))
    aj = open(auth_js_path, encoding="utf-8").read()
    ru = open(rules_path, encoding="utf-8").read()
    for k, v in FIREBASE_CONFIG.items():
        check(f"static_config_{k}", f"'{v}'" in aj or f'"{v}"' in aj)
    check("static_sdk_modular_cdn", all(s in aj for s in ["firebase-app.js", "firebase-auth.js", "firebase-firestore.js", "gstatic.com/firebasejs/"]) and "SDK_VERSION = '11." in aj)
    check("static_dynamic_import", "import(CDN_BASE" in aj)
    check("static_popup_then_redirect", "signInWithPopup" in aj and "signInWithRedirect" in aj and "popup-blocked" in aj)
    check("static_google_button_label", "Google로 계속하기" in aj)
    check("static_nickname_rules_regex", "\\uAC00-\\uD7A3" in aj and "2,12" in aj)
    check("static_cooldown_10000", "COOLDOWN_MS = 10000" in aj)
    check("static_delete_account_ui", "계정 및 기록 즉시 삭제" in aj and "deleteUser" in aj and "deleteAccountData" in aj)
    check("static_merge_once_flag", "pg_auth_merge_v1_" in aj and "mergeLocalRecordsOnce" in aj)
    check("static_banner_dismissible", "pg_auth_result_banner_dismissed_v1" in aj and "dismissResultBanner" in aj)
    check("static_boards", all(b in aj for b in ["classic_snake_classic", "stopwatch_5s_5s", "tail_cut_snake_battle", "neon_ladder"]))
    # Firestore rules
    for token in ["match /users/{uid}", "match /nicknames/{lower}", "match /scores/{boardId}/entries/{uid}",
                  "isImprovement", "duration.value(10, 's')", "capFor", "revived is bool",
                  "allow read: if true;", "allow delete: if isOwner(uid);",
                  "match /{document=**} {\n      allow read, write: if false;"]:
        check("rules_" + token.replace(" ", "_").replace("/", "").replace("{", "").replace("}", "").replace("'", "")[:34], token in ru)
    check("rules_no_lowering_stopwatch", "next.value < prev.value" in ru)
    check("rules_no_lowering_score", "next.value > prev.value" in ru)
    check("rules_owner_only_write", "isOwner(uid)" in ru and "request.auth.uid == uid" in ru)

    # 페이지 배선
    pages = {
        "index": (rp("playground", "index.html"), "hub"),
        "classic_snake": (rp("playground", "classic-snake.html"), "classic_snake"),
        "stopwatch_5s": (rp("playground", "stopwatch-5s.html"), "stopwatch_5s"),
        "tail_cut_snake": (rp("playground", "tail-cut-snake.html"), "tail_cut_snake"),
        "neon_ladder": (rp("playground", "neon-ladder.html"), "neon_ladder"),
    }
    for key, (path, game) in pages.items():
        html = open(path, encoding="utf-8").read()
        check(f"wire_{key}_auth_script", 'src="assets/playground-auth.js"' in html)
        check(f"wire_{key}_game_attr", f'data-pg-game="{game}"' in html)
        check(f"wire_{key}_top_slot", "data-pg-auth-top" in html)
    for key in ("classic_snake", "stopwatch_5s"):
        html = open(pages[key][0], encoding="utf-8").read()
        check(f"wire_{key}_no_login_soon", "곧 지원" not in html and "login-soon" not in html)
        check(f"wire_{key}_auth_panel", "data-pg-auth-panel" in html)
        check(f"wire_{key}_result_slot", "data-pg-auth-result" in html)
        check(f"wire_{key}_global_tab", "data-src=\"global\"" in html and 'id="globalList"' in html and "커뮤니티 TOP 10" in html)
        check(f"wire_{key}_report_result", "PlaygroundAuth.reportResult" in html)
    for key in ("tail_cut_snake", "neon_ladder"):
        html = open(pages[key][0], encoding="utf-8").read()
        check(f"wire_{key}_result_slot", "data-pg-auth-result" in html)
        check(f"wire_{key}_report_result", "PlaygroundAuth.reportResult" in html)
    html_cs = open(pages["classic_snake"][0], encoding="utf-8").read()
    check("wire_classic_snake_board_prefix", "'classic_snake_' + G.mode" in html_cs)
    html_sw = open(pages["stopwatch_5s"][0], encoding="utf-8").read()
    check("wire_stopwatch_board_prefix", "'stopwatch_5s_' + modeId" in html_sw)
    html_sn = open(pages["tail_cut_snake"][0], encoding="utf-8").read()
    check("wire_tail_snake_revived_flag", "revived: (G.reviveCount || 0) > 0" in html_sn)
    html_np = open(pages["neon_ladder"][0], encoding="utf-8").read()
    check("wire_neon_ladder_board", "boardId: 'neon_ladder'" in html_np)

    # privacy.html 개정
    pv = open(rp("privacy.html"), encoding="utf-8").read()
    for name, token in [
        ("pv_grow_login_section", "Google 로그인(선택) 시 수집·이용하는 정보"),
        ("pv_uid", "Firebase Authentication 고유 식별자(UID)"),
        ("pv_nickname", "닉네임"),
        ("pv_records", "최고기록·플레이 시각"),
        ("pv_no_email_realname", "이메일·실명·프로필 사진은 랭킹 데이터베이스에 저장하지 않습니다"),
        ("pv_purpose", "기기 간 본인 기록·랭킹 동기화"),
        ("pv_overseas", "국외 이전·위탁" in pv and "Google Firebase(Authentication·Cloud Firestore)" in pv and "Google LLC" in pv),
        ("pv_immediate_delete", "‘계정 및 기록 즉시 삭제’" in pv and "즉시 삭제(파기)" in pv),
        ("pv_guest", "로그인하지 않은(게스트) 이용" in pv),
        ("pv_effective_2026_12_23", "시행일: 2026-12-23" in pv),
        ("pv_revived_flag", "부활(이어하기) 사용 여부" in pv),
    ]:
        check(name, token)
    check("pv_section_count_8", pv.count('class="card" aria-labelledby="s') == 8)


# ══════════════════════════════════════════════════════════════════════════
#  B. 실제 Firebase SDK 로드 (모의 드라이버 없이)
# ══════════════════════════════════════════════════════════════════════════
WIRED_PAGES = [
    ("hub", "index.html", "hub"),
    ("classic_snake", "classic-snake.html", "classic_snake"),
    ("stopwatch_5s", "stopwatch-5s.html", "stopwatch_5s"),
    ("tail_cut_snake", "tail-cut-snake.html", "tail_cut_snake"),
    ("neon_ladder", "neon-ladder.html", "neon_ladder"),
]


def section_real_sdk(browser):
    for key, path, game in WIRED_PAGES:
        bag = Bag()
        ctx, page = new_ctx(browser, None, bag=bag)
        page.goto(BASE_URL + path, wait_until="load")
        st = poll_js(page, "() => { const s = window.PlaygroundAuth && window.PlaygroundAuth.getState(); return (s && s.sdk === 'ready' && s.authReady) ? s : null; }", timeout=12)
        check(f"real_{key}_auth_loaded", bool(st), str(st))
        if st:
            check(f"real_{key}_game_detect", st.get("game") == game, str(st))
            check(f"real_{key}_signed_out", st.get("user") is None)
        cfg = page.evaluate("() => window.PlaygroundAuth.FIREBASE_CONFIG")
        check(f"real_{key}_config_match", cfg == FIREBASE_CONFIG)
        check(f"real_{key}_version", page.evaluate("() => window.PlaygroundAuth.VERSION") == "1.1.0")
        slot = page.evaluate("() => { const s = document.querySelector('[data-pg-auth-top]'); return s ? { state: s.getAttribute('data-pg-auth-state'), text: s.innerText.trim() } : null; }")
        check(f"real_{key}_chip_signed_out", bool(slot) and slot["state"] == "signed-out" and "Google로 계속하기" in slot["text"], str(slot))
        check(f"real_{key}_chip_visible", page.locator("[data-pg-auth-top] [data-pg-au-signin]").first.is_visible())
        check(f"real_{key}_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
        check(f"real_{key}_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
        check(f"real_{key}_4xx_0", len(bag.bad_responses) == 0, str(bag.bad_responses[:3]))
        time.sleep(0.8)
        check(f"real_{key}_ga4_collect_204", bag.wait_collect_204(), str(bag.collect[:3]))
        if key == "hub":
            # 비로그인 강제 모달 0
            check("real_hub_no_forced_modal", not page.locator("#pgAuthNickModal.open").count() and not page.locator("#pgAuthProfileModal.open").count())
        ctx.close()

    # 5개 라이브 게임(brain-snap 포함) 콘솔/4xx 0
    bag = Bag()
    ctx, page = new_ctx(browser, None, bag=bag)
    page.goto(BASE_URL + "brain-snap.html", wait_until="load")
    time.sleep(2.0)
    check("real_brain_snap_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("real_brain_snap_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    check("real_brain_snap_4xx_0", len(bag.bad_responses) == 0, str(bag.bad_responses[:3]))
    ctx.close()

    # privacy.html 라이브 개정 확인
    bag = Bag()
    ctx, page = new_ctx(browser, None, bag=bag)
    page.goto(SITE_BASE + "privacy.html", wait_until="load")
    txt = page.inner_text("body")
    check("real_privacy_live_login_section", "Google 로그인(선택) 시 수집·이용하는 정보" in txt and "국외 이전·위탁" in txt and "계정 및 기록 즉시 삭제" in txt and "시행일: 2026-12-23" in txt)
    check("real_privacy_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    ctx.close()

    # 로컬(승인 도메인 아님)에서 실제 SDK 로그인 버튼 클릭 → 우아한 오류 처리(페이지 에러 0)
    if not os.environ.get("PG_BASE_URL"):
        bag = Bag()
        ctx, page = new_ctx(browser, None, bag=bag)
        page.goto(BASE_URL + "index.html", wait_until="load")
        poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=10)
        page.click("[data-pg-auth-top] [data-pg-au-signin]")
        time.sleep(2.5)
        toast = page.evaluate("() => { const t = document.getElementById('pgToast'); return t ? t.textContent : ''; }")
        check("real_signin_click_handled_local", len(bag.page_errors) == 0 and len(bag.console_errors) == 0, f"{bag.page_errors[:2]} {bag.console_errors[:2]}")
        check("real_signin_click_message", ("허용" in toast) or ("로그인" in toast), toast)
        ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  C. 유닛테스트 (닉네임 검증 · isBetter · 보드 정의)
# ══════════════════════════════════════════════════════════════════════════
def section_unit(browser):
    ctx, page = new_ctx(browser, None)
    page.goto(BASE_URL + "index.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=10)
    res = page.evaluate("""() => {
      const V = window.PlaygroundAuth.validateNickname;
      const cases = [
        ['행선', true, ''], ['스네이크왕', true, ''], ['테스터_1', true, ''], ['Abc123', true, ''], ['두 글자', false, 'charset'],
        ['a', false, 'too_short'], ['', false, 'empty'], ['   ', false, 'empty'], ['열세글자열세글자열세글자a', false, 'too_long'],
        ['행선!', false, 'charset'], ['행 선', false, 'charset'], ['admin', false, 'reserved'], ['ADMIN', false, 'reserved'],
        ['관리자', false, 'reserved'], ['관리자1', false, 'reserved'], ['운영자', false, 'reserved'], ['stepbystep', false, 'reserved'],
        ['피클', false, 'reserved'], ['시발', false, 'banned'], ['fuckboy', false, 'banned'], ['<script>', false, 'charset']
      ];
      const out = cases.map(c => { const r = V(c[0]); return { input: c[0], ok: r.ok, code: r.code || '', pass: (r.ok === c[1]) && (!c[2] || r.code === c[2]) }; });
      const B = window.PlaygroundAuth.isBetter;
      const bchecks = [
        B('score', 120, 90) === true, B('score', 90, 120) === false, B('score', 100, 100) === false,
        B('absDiff', 20, 40) === true, B('absDiff', 40, 20) === false, B('absDiff', 0, 0) === false,
        B('score', 10, null) === true, B('absDiff', 10, undefined) === true
      ];
      return { cases: out, bchecks, boards: Object.keys(window.PlaygroundAuth.BOARDS).length,
               cooldown: window.PlaygroundAuth.COOLDOWN_MS, sdk: window.PlaygroundAuth.SDK_VERSION };
    }""")
    failed = [c for c in res["cases"] if not c["pass"]]
    check("unit_nickname_all_pass", len(failed) == 0, str(failed))
    check("unit_nickname_case_count", len(res["cases"]) >= 20)
    check("unit_isbetter_all_pass", all(res["bchecks"]))
    check("unit_boards_9", res["boards"] == 9, str(res["boards"]))
    check("unit_cooldown_10s", res["cooldown"] == 10000)
    check("unit_sdk_v11", str(res["sdk"]).startswith("11."), str(res["sdk"]))
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  D. 게스트 플레이 무장애 (실제 SDK · 모의 드라이버 없음)
# ══════════════════════════════════════════════════════════════════════════
def section_guest(browser):
    # classic-snake: 수동 스텝으로 점수 30 + 벽 충돌 → 결과
    bag = Bag()
    ctx, page = new_ctx(browser, None, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=10)
    page.evaluate("() => { const D = window.__classicSnakeDebug; D.setManual(true); D.start('classic'); D.setState({ score: 30, foods: 3, level: 1 }); D.step(20); }")
    time.sleep(0.4)
    snap = page.evaluate("() => { const s = window.__classicSnakeDebug.snapshot(); return { screen: s.screen, result: s.result }; }")
    check("guest_cs_result_reached", snap["screen"] == "result" and snap["result"] and snap["result"]["score"] == 30, str(snap)[:200])
    slot = page.evaluate("() => { const el = document.querySelector('[data-pg-auth-result]'); return { hidden: el.hidden, state: el.getAttribute('data-pg-auth-result-state'), text: el.innerText }; }")
    check("guest_cs_banner_shown", (not slot["hidden"]) and slot["state"] == "guest" and "Google로 로그인하면" in slot["text"] and "Google로 계속하기" in slot["text"], str(slot)[:200])
    check("guest_cs_no_forced_modal", not page.locator("#pgAuthNickModal.open").count() and not page.locator("#pgAuthProfileModal.open").count())
    recs = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1') || '{}')")
    check("guest_cs_local_record_saved", len((recs.get("games", {}).get("classic_snake", {}).get("classic") or [])) == 1 and recs["games"]["classic_snake"]["classic"][0]["score"] == 30)
    # 닫기 → 세션당 1회
    page.click("[data-pg-auth-result] .pg-au-x")
    time.sleep(0.2)
    slot2 = page.evaluate("() => { const el = document.querySelector('[data-pg-auth-result]'); return { hidden: el.hidden, ss: sessionStorage.getItem('pg_auth_result_banner_dismissed_v1') }; }")
    check("guest_cs_banner_dismissed", slot2["hidden"] and slot2["ss"] == "1", str(slot2))
    page.reload(wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=10)
    page.evaluate("() => { const D = window.__classicSnakeDebug; D.setManual(true); D.start('classic'); D.setState({ score: 20, foods: 2, level: 1 }); D.step(20); }")
    time.sleep(0.4)
    slot3 = page.evaluate("() => { const el = document.querySelector('[data-pg-auth-result]'); return { hidden: el.hidden, state: el.getAttribute('data-pg-auth-result-state') }; }")
    check("guest_cs_banner_once_per_session", slot3["hidden"] is True, str(slot3))
    check("guest_cs_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("guest_cs_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()

    # stopwatch-5s
    bag = Bag()
    ctx, page = new_ctx(browser, None, bag=bag)
    page.goto(BASE_URL + "stopwatch-5s.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=10)
    page.evaluate("() => { const D = window.__stopwatch5sDebug; D.setManual(true); D.start('5s'); D.stopAt(5040); }")
    time.sleep(0.4)
    slot = page.evaluate("() => { const el = document.querySelector('[data-pg-auth-result]'); return { hidden: el.hidden, state: el.getAttribute('data-pg-auth-result-state'), text: el.innerText, visible: !!el.offsetParent }; }")
    check("guest_sw_banner_shown", (not slot["hidden"]) and slot["visible"] and slot["state"] == "guest" and "Google로 로그인하면" in slot["text"], str(slot)[:200])
    recs = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1') || '{}')")
    check("guest_sw_local_record_saved", len((recs.get("games", {}).get("stopwatch_5s", {}).get("5s") or [])) == 1 and recs["games"]["stopwatch_5s"]["5s"][0]["absDiffMs"] == 40)
    check("guest_sw_no_forced_modal", not page.locator("#pgAuthNickModal.open").count())
    check("guest_sw_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("guest_sw_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()

    # tail-cut-snake
    bag = Bag()
    ctx, page = new_ctx(browser, None, bag=bag)
    page.goto(BASE_URL + "tail-cut-snake.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=10)
    page.evaluate("""() => { const D = window.__tailSnakeDebug; D.start('sprint', 'AUTH01'); D.setManual(true); D.clearBots(); D.autoSteer(true); D.advance(6000); D.endRound('timeup'); }""")
    time.sleep(0.4)
    slot = page.evaluate("() => { const el = document.querySelector('[data-pg-auth-result]'); return { hidden: el.hidden, state: el.getAttribute('data-pg-auth-result-state'), text: el.innerText }; }")
    check("guest_tail_banner_shown", (not slot["hidden"]) and slot["state"] == "guest" and "Google로 로그인하면" in slot["text"], str(slot)[:200])
    check("guest_tail_no_forced_modal", not page.locator("#pgAuthNickModal.open").count())
    check("guest_tail_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("guest_tail_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()

    # neon-ladder (실제 플레이 1판: ~7-17초)
    bag = Bag()
    ctx, page = new_ctx(browser, None, bag=bag)
    page.goto(BASE_URL + "neon-ladder.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=10)
    page.click("#startBtn")
    st = poll_js(page, "() => { const s = window.__neonPinballDebug.snapshot(); return s.screen === 'result' ? s : null; }", timeout=32, step=0.5)
    check("guest_pinball_result_reached", bool(st), str(st)[:120])
    slot = page.evaluate("() => { const el = document.querySelector('[data-pg-auth-result]'); return { hidden: el.hidden, state: el.getAttribute('data-pg-auth-result-state'), text: el.innerText }; }")
    check("guest_pinball_banner_shown", (not slot["hidden"]) and slot["state"] == "guest" and "Google로 로그인하면" in slot["text"], str(slot)[:200])
    check("guest_pinball_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("guest_pinball_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  E·F. 로그인 → 닉네임 등록/중복/변경 (모의 드라이버)
# ══════════════════════════════════════════════════════════════════════════
def section_login_nickname(browser):
    bag = Bag()
    seed = {"mock": True, "uid": None, "profiles": {}, "nicks": {}, "scores": {}, "nextUid": "uid-1"}
    ctx, page = new_ctx(browser, seed, bag=bag)
    page.goto(BASE_URL + "index.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    check("mock_hub_ready", page.evaluate("() => window.PlaygroundAuth.getState().sdk") == "ready")
    # Google로 계속하기 클릭 → 최초 로그인 → 닉네임 등록 모달
    page.click("[data-pg-auth-top] [data-pg-au-signin]")
    opened = poll_js(page, "() => document.getElementById('pgAuthNickModal').classList.contains('open')", timeout=5)
    check("login_nick_modal_opens", bool(opened))
    check("login_nick_modal_title", page.inner_text("#pgAuthNickTitle").strip() == "🏷️ 랭킹 닉네임 등록", page.inner_text("#pgAuthNickTitle"))
    calls = [c[0] for c in get_calls(page)]
    check("login_signin_popup_called", "signInPopup" in calls, str(calls))

    # 검증 메시지
    def try_nick(v, expect_sub, expect_cls, do_click=True):
        page.fill("#pgAuthNickInput", "")
        page.type("#pgAuthNickInput", v)
        if do_click:
            page.click("#pgAuthNickSubmit")
        time.sleep(0.15)
        msg = page.inner_text("#pgAuthNickMsg")
        cls = page.get_attribute("#pgAuthNickMsg", "class") or ""
        return (expect_sub in msg) and (expect_cls in cls), msg

    ok, msg = try_nick("a", "2자 이상", "err"); check("login_nick_too_short", ok, msg)
    ok, msg = try_nick("admin", "예약어", "err"); check("login_nick_reserved", ok, msg)
    ok, msg = try_nick("관리자", "예약어", "err"); check("login_nick_reserved_ko", ok, msg)
    ok, msg = try_nick("행선!", "한글·영문·숫자·밑줄", "err"); check("login_nick_charset", ok, msg)
    ok, msg = try_nick("시발", "부적절한 단어", "err"); check("login_nick_banned", ok, msg)
    check("login_nick_modal_still_open_after_invalid", page.locator("#pgAuthNickModal.open").count() == 1)
    ok, msg = try_nick("테스터_1", "사용할 수 있는 닉네임", "ok", do_click=False); check("login_nick_valid_msg", ok, msg)
    check("login_nick_not_registered_before_submit", get_mock(page)["uid"] == "uid-1" and not get_mock(page)["profiles"].get("uid-1"))

    # 등록 성공
    page.click("#pgAuthNickSubmit")
    closed = poll_js(page, "() => !document.getElementById('pgAuthNickModal').classList.contains('open')", timeout=5)
    check("login_nick_submit_closes_modal", bool(closed))
    st = page.evaluate("() => window.PlaygroundAuth.getState()")
    check("login_user_nickname", st["user"] and st["user"]["nickname"] == "테스터_1", str(st["user"]))
    chip = page.evaluate("() => { const s = document.querySelector('[data-pg-auth-top]'); return { state: s.getAttribute('data-pg-auth-state'), text: s.innerText.trim() }; }")
    check("login_chip_signed_in", chip["state"] == "signed-in" and "테스터_1" in chip["text"], str(chip))
    m = get_mock(page)
    check("login_profile_saved", m["profiles"].get("uid-1", {}).get("nickname") == "테스터_1" and m["nicks"].get("테스터_1") == "uid-1", str(m["profiles"]))
    for ev in ["auth_signin_click", "auth_signin_success", "auth_nickname_submit"]:
        check(f"login_ga4_{ev}", bag.has_event(ev), str(bag.events()[-8:]))

    # 프로필 모달
    page.click("[data-pg-auth-top] .pg-au-chip")
    time.sleep(0.25)
    check("profile_modal_opens", page.locator("#pgAuthProfileModal.open").count() == 1)
    check("profile_modal_nick", page.inner_text("#pgAuthProfNick").strip() == "테스터_1")
    check("profile_modal_buttons", all(page.locator(sel).count() == 1 for sel in ["#pgAuthRenameBtn", "#pgAuthLogoutBtn", "#pgAuthDeleteBtn"]))
    check("profile_modal_no_delete_zone_yet", page.locator("#pgAuthDeleteZone").is_hidden())

    # 로그아웃 → 게스트 복귀
    page.click("#pgAuthLogoutBtn")
    poll_js(page, "() => window.PlaygroundAuth.getState().user === null", timeout=4)
    st2 = page.evaluate("() => window.PlaygroundAuth.getState()")
    chip2 = page.evaluate("() => { const s = document.querySelector('[data-pg-auth-top]'); return { state: s.getAttribute('data-pg-auth-state'), text: s.innerText.trim() }; }")
    check("logout_returns_guest", st2["user"] is None and chip2["state"] == "signed-out" and "Google로 계속하기" in chip2["text"], str(chip2))
    check("logout_mock_cleared", get_mock(page)["uid"] is None)
    check("logout_ga4", bag.has_event("auth_logout"))
    ctx.close()

    # 닉네임 중복(다른 uid) + 변경(기존 인덱스 해제)
    bag = Bag()
    seed = {
        "mock": True, "uid": None, "nextUid": "uid-2",
        "profiles": {"uid-1": {"nickname": "병합왕", "nicknameLower": "병합왕"}},
        "nicks": {"병합왕": "uid-1"},
        "scores": {},
    }
    ctx, page = new_ctx(browser, seed, bag=bag)
    page.goto(BASE_URL + "index.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.click("[data-pg-auth-top] [data-pg-au-signin]")
    poll_js(page, "() => document.getElementById('pgAuthNickModal').classList.contains('open')", timeout=5)
    page.type("#pgAuthNickInput", "병합왕")
    page.click("#pgAuthNickSubmit")
    msg = poll_js(page, "() => { const m = document.getElementById('pgAuthNickMsg').textContent; return m.indexOf('이미 사용 중') >= 0 ? m : null; }", timeout=4)
    check("nick_duplicate_blocked", bool(msg), str(msg))
    check("nick_duplicate_still_open", page.locator("#pgAuthNickModal.open").count() == 1)
    page.fill("#pgAuthNickInput", "")
    page.type("#pgAuthNickInput", "새이름2")
    page.click("#pgAuthNickSubmit")
    poll_js(page, "() => window.PlaygroundAuth.getState().user && window.PlaygroundAuth.getState().user.nickname === '새이름2'", timeout=5)
    m = get_mock(page)
    check("nick_new_ok", m["nicks"].get("새이름2") == "uid-2" and m["nicks"].get("병합왕") == "uid-1")
    # 닉네임 변경
    page.click("[data-pg-auth-top] .pg-au-chip")
    time.sleep(0.2)
    page.click("#pgAuthRenameBtn")
    time.sleep(0.25)
    check("nick_rename_modal_title", "닉네임 변경" in page.inner_text("#pgAuthNickTitle"))
    check("nick_rename_prefilled", page.input_value("#pgAuthNickInput") == "새이름2")
    page.fill("#pgAuthNickInput", "")
    page.type("#pgAuthNickInput", "이름변경3")
    page.click("#pgAuthNickSubmit")
    poll_js(page, "() => window.PlaygroundAuth.getState().user && window.PlaygroundAuth.getState().user.nickname === '이름변경3'", timeout=5)
    m = get_mock(page)
    check("nick_rename_ok", m["nicks"].get("이름변경3") == "uid-2" and "새이름2" not in m["nicks"] and m["profiles"]["uid-2"]["nickname"] == "이름변경3", str(m["nicks"]))
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  G. 게스트 → 로그인 최고기록 Math.max 1회 병합
# ══════════════════════════════════════════════════════════════════════════
def section_merge(browser):
    bag = Bag()
    records = {
        "version": 1,
        "games": {
            "classic_snake": {
                "comfort": [],
                "classic": [{"score": 120, "length": 12, "foods": 12, "level": 2, "date": "2026-12-22T01:00:00.000Z"}],
                "speed": [{"score": 300, "length": 30, "foods": 30, "level": 3, "date": "2026-12-22T02:00:00.000Z"}],
            },
            "stopwatch_5s": {
                "5s": [{"absDiffMs": 40, "diffMs": 40, "elapsedMs": 5040, "targetMs": 5000, "grade": "S", "nearMiss": False, "date": "2026-12-22T03:00:00.000Z"}],
                "10s": [], "random": [],
            },
            "other_game": {"keep": [{"score": 999}]},
        },
    }
    scores = {
        # 로컬↑ (120 > 90) → 상향 갱신돼야 함
        "classic_snake_classic": {"uid-1": {
            "uid": "uid-1", "nickname": "병합왕", "mode": "classic", "metric": "score", "value": 90, "score": 90, "absDiffMs": 0,
            "grade": "", "revived": False, "detail": {"length": 9, "foods": 9, "level": 1},
            "createdAt": 1000, "updatedAt": 1000}},
        # Firestore↑ (20 < 40) → 하향 금지: 서버 20 유지, 로컬 TOP5에 20 반영
        "stopwatch_5s_5s": {"uid-1": {
            "uid": "uid-1", "nickname": "병합왕", "mode": "5s", "metric": "absDiffMs", "value": 20, "score": 0, "absDiffMs": 20,
            "grade": "S", "revived": False, "detail": {"diffMs": 20, "elapsedMs": 5020, "targetMs": 5000, "nearMiss": False},
            "createdAt": 1000, "updatedAt": 1000}},
        # Firestore↑ (500 > 300) → 로컬 speed TOP5에 500 반영
        "classic_snake_speed": {"uid-1": {
            "uid": "uid-1", "nickname": "병합왕", "mode": "speed", "metric": "score", "value": 500, "score": 500, "absDiffMs": 0,
            "grade": "", "revived": False, "detail": {"length": 50, "foods": 50, "level": 5},
            "createdAt": 1000, "updatedAt": 1000}},
    }
    seed = {
        "mock": True, "uid": "uid-1",
        "profiles": {"uid-1": {"nickname": "병합왕", "nicknameLower": "병합왕"}},
        "nicks": {"병합왕": "uid-1"},
        "scores": scores, "records": records,
    }
    ctx, page = new_ctx(browser, seed, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    ok = poll_js(page, "() => { const d = window.__PG_AUTH_MOCK__.dump(); return d.scores.classic_snake_classic && d.scores.classic_snake_classic['uid-1'].value === 120; }", timeout=10)
    check("merge_local_higher_updates_remote", bool(ok))
    time.sleep(0.8)
    m = get_mock(page)
    check("merge_stopwatch_not_lowered", m["scores"]["stopwatch_5s_5s"]["uid-1"]["value"] == 20, str(m["scores"].get("stopwatch_5s_5s")))
    check("merge_remote_better_speed_no_write", m["scores"]["classic_snake_speed"]["uid-1"]["value"] == 500)
    calls_after = get_calls(page)
    # 로컬 반영(원격↑ → 로컬 TOP5)
    recs = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1') || '{}')")
    sw5 = recs.get("games", {}).get("stopwatch_5s", {}).get("5s") or []
    check("merge_remote_better_into_local_sw", len(sw5) >= 1 and sw5[0]["absDiffMs"] == 20 and any(x["absDiffMs"] == 40 for x in sw5), str(sw5)[:200])
    sp = recs.get("games", {}).get("classic_snake", {}).get("speed") or []
    check("merge_remote_better_into_local_speed", len(sp) >= 1 and sp[0]["score"] == 500 and any(x["score"] == 300 for x in sp), str(sp)[:200])
    cs = recs.get("games", {}).get("classic_snake", {}).get("classic") or []
    check("merge_local_higher_kept_local", cs and cs[0]["score"] == 120)
    check("merge_other_game_preserved", recs.get("games", {}).get("other_game") is not None)
    flag = page.evaluate("() => sessionStorage.getItem('pg_auth_merge_v1_uid-1')")
    check("merge_once_flag_set", flag == "1", str(flag))
    # 1회 병합 — 다시 호출해도 추가 쓰기 없음
    n_submit_before = sum(1 for c in calls_after if c[0] == "submitScore")
    page.evaluate("() => window.PlaygroundAuth._debug.mergeLocalRecordsOnce()")
    time.sleep(0.4)
    n_submit_after = sum(1 for c in get_calls(page) if c[0] == "submitScore")
    check("merge_runs_only_once", n_submit_before == n_submit_after, f"{n_submit_before}->{n_submit_after}")
    check("merge_ga4_event", bag.has_event("auth_merge"))
    check("merge_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("merge_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    # 병합 후 화면 로컬 기록이 갱신되는지
    page.wait_for_timeout(200)
    page.click(".rec-tab[data-mode='speed']")
    time.sleep(0.2)
    txt = page.inner_text("#recordList")
    check("merge_local_ui_refreshed_speed", "500" in txt and "300" in txt, txt[:120])
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  H. 실시간 TOP 10 랭킹 탭 (classic-snake · stopwatch)
# ══════════════════════════════════════════════════════════════════════════
def section_leaderboard(browser):
    scores = {
        "classic_snake_classic": {
            "uid-1": {"uid": "uid-1", "nickname": "병합왕", "mode": "classic", "metric": "score", "value": 120, "score": 120, "absDiffMs": 0, "grade": "", "revived": False, "detail": {}, "createdAt": 1000, "updatedAt": 2000},
            "uid-2": {"uid": "uid-2", "nickname": "부활왕", "mode": "classic", "metric": "score", "value": 250, "score": 250, "absDiffMs": 0, "grade": "", "revived": True, "detail": {}, "createdAt": 1000, "updatedAt": 3000},
            "uid-3": {"uid": "uid-3", "nickname": "초보", "mode": "classic", "metric": "score", "value": 60, "score": 60, "absDiffMs": 0, "grade": "", "revived": False, "detail": {}, "createdAt": 1000, "updatedAt": 4000},
        },
        "classic_snake_speed": {},
        "stopwatch_5s_5s": {
            "uid-1": {"uid": "uid-1", "nickname": "병합왕", "mode": "5s", "metric": "absDiffMs", "value": 40, "score": 0, "absDiffMs": 40, "grade": "S", "revived": False, "detail": {}, "createdAt": 1000, "updatedAt": 2000},
            "uid-2": {"uid": "uid-2", "nickname": "부활왕", "mode": "5s", "metric": "absDiffMs", "value": 20, "score": 0, "absDiffMs": 20, "grade": "S", "revived": True, "detail": {}, "createdAt": 1000, "updatedAt": 3000},
            "uid-3": {"uid": "uid-3", "nickname": "초보", "mode": "5s", "metric": "absDiffMs", "value": 120, "score": 0, "absDiffMs": 120, "grade": "A", "revived": False, "detail": {}, "createdAt": 1000, "updatedAt": 4000},
        },
        "stopwatch_5s_10s": {},
    }
    seed = {
        "mock": True, "uid": "uid-1",
        "profiles": {"uid-1": {"nickname": "병합왕", "nicknameLower": "병합왕"}},
        "nicks": {"병합왕": "uid-1"},
        "scores": scores,
    }
    # classic-snake
    bag = Bag()
    ctx, page = new_ctx(browser, seed, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.click(".rec-src-btn[data-src='global']")
    poll_js(page, "() => document.querySelectorAll('#globalList .pg-au-lb-item').length === 3", timeout=6)
    check("lb_cs_global_visible", page.locator("#globalList").is_visible() and page.locator("#recordList").is_hidden() and page.locator("#recFootLocal").is_hidden())
    check("lb_cs_global_note", page.locator("#recGlobalNote").is_visible() and "커뮤니티 기록" in page.inner_text("#recGlobalNote") and "부활 사용" in page.inner_text("#recGlobalNote"))
    items = page.locator("#globalList .pg-au-lb-item")
    check("lb_cs_item_count", items.count() == 3)
    t0 = items.nth(0).inner_text()
    check("lb_cs_sorted_desc_first", "부활왕" in t0 and "250" in t0 and "부활 사용" in t0, t0)
    mi = page.locator("#globalList .pg-au-lb-item.me")
    check("lb_cs_my_row", mi.count() == 1 and "병합왕" in mi.inner_text() and "120" in mi.inner_text() and "나" in mi.inner_text(), mi.inner_text() if mi.count() else "")
    check("lb_cs_me_is_second", "나" in items.nth(1).inner_text(), items.nth(1).inner_text())
    calls = [c for c in get_calls(page) if c[0] == "fetchTop"]
    check("lb_cs_fetch_board", any(c[1] == "classic_snake_classic" for c in calls), str(calls))
    # 모드 전환 → 보드 질의 변경 + 빈 랭킹 메시지
    page.click(".rec-tab[data-mode='speed']")
    poll_js(page, "() => window.__PG_AUTH_MOCK__.getCalls().some(c => c[0] === 'fetchTop' && c[1] === 'classic_snake_speed')", timeout=5)
    time.sleep(0.3)
    check("lb_cs_mode_switch_fetch", "아직 커뮤니티 기록이 없어요" in page.inner_text("#globalList"), page.inner_text("#globalList")[:100])
    # 내 기기 기록 탭으로 복귀
    page.click(".rec-src-btn[data-src='local']")
    time.sleep(0.2)
    check("lb_cs_back_local", page.locator("#recordList").is_visible() and page.locator("#globalList").is_hidden() and page.locator("#recFootLocal").is_visible())
    check("lb_cs_ga4_view", bag.has_event("leaderboard_view"))
    check("lb_cs_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("lb_cs_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()

    # stopwatch
    bag = Bag()
    ctx, page = new_ctx(browser, seed, bag=bag)
    page.goto(BASE_URL + "stopwatch-5s.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.click("#openRecordsBtn")
    time.sleep(0.25)
    page.click("#recordsModal .rec-src-btn[data-src='global']")
    poll_js(page, "() => document.querySelectorAll('#globalList .pg-au-lb-item').length === 3", timeout=6)
    check("lb_sw_global_visible", page.locator("#globalList").is_visible() and page.locator("#recordList").is_hidden())
    its = page.locator("#globalList .pg-au-lb-item")
    t0 = its.nth(0).inner_text()
    check("lb_sw_sorted_asc_first", "부활왕" in t0 and "±0.02" in t0 and "부활 사용" in t0, t0)
    check("lb_sw_my_row_second", "병합왕" in its.nth(1).inner_text() and "±0.04" in its.nth(1).inner_text() and "나" in its.nth(1).inner_text(), its.nth(1).inner_text())
    page.click("#recordsModal .rec-tab[data-mode='10s']")
    poll_js(page, "() => window.__PG_AUTH_MOCK__.getCalls().some(c => c[0] === 'fetchTop' && c[1] === 'stopwatch_5s_10s')", timeout=5)
    time.sleep(0.3)
    check("lb_sw_mode_switch_fetch", "아직 커뮤니티 기록이 없어요" in page.inner_text("#globalList"))
    check("lb_sw_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("lb_sw_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  I. 로그인 상태 결과창 랭킹 동기화 (4개 게임)
# ══════════════════════════════════════════════════════════════════════════
def section_signed_in_results(browser):
    base_seed = {
        "mock": True, "uid": "uid-1",
        "profiles": {"uid-1": {"nickname": "테스터", "nicknameLower": "테스터"}},
        "nicks": {"테스터": "uid-1"},
        "scores": {},
    }
    # classic-snake
    bag = Bag()
    ctx, page = new_ctx(browser, base_seed, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.evaluate("() => { const D = window.__classicSnakeDebug; D.setManual(true); D.start('classic'); D.setState({ score: 30, foods: 3, level: 1 }); D.step(20); }")
    ok = poll_js(page, "() => { const d = window.__PG_AUTH_MOCK__.dump(); const e = d.scores.classic_snake_classic && d.scores.classic_snake_classic['uid-1']; return e ? e : null; }", timeout=6)
    check("signed_cs_remote_entry", bool(ok) and ok["value"] == 30 and ok["score"] == 30 and ok["nickname"] == "테스터" and ok["metric"] == "score" and ok["revived"] is False, str(ok))
    check("signed_cs_entry_detail", bool(ok) and ok["detail"].get("foods") == 3 and ok["detail"].get("length") == 3 and ok["detail"].get("mode") == "classic", str(ok and ok.get("detail")))
    slot = poll_js(page, "() => { const el = document.querySelector('[data-pg-auth-result]'); return el.getAttribute('data-pg-auth-result-state') === 'ok' ? { state: 'ok', text: el.innerText } : null; }", timeout=6)
    check("signed_cs_slot_ok", bool(slot) and "커뮤니티 랭킹에 동기화됐어요" in slot["text"] and "커뮤니티 1위" in slot["text"], str(slot)[:160])
    check("signed_cs_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("signed_cs_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()

    # stopwatch — 오차 0.04초(S)
    bag = Bag()
    ctx, page = new_ctx(browser, base_seed, bag=bag)
    page.goto(BASE_URL + "stopwatch-5s.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.evaluate("() => { const D = window.__stopwatch5sDebug; D.setManual(true); D.start('5s'); D.stopAt(5040); }")
    e = poll_js(page, "() => { const d = window.__PG_AUTH_MOCK__.dump(); return d.scores.stopwatch_5s_5s && d.scores.stopwatch_5s_5s['uid-1']; }", timeout=6)
    check("signed_sw_remote_entry", bool(e) and e["value"] == 40 and e["absDiffMs"] == 40 and e["grade"] == "S" and e["metric"] == "absDiffMs" and e["score"] == 0, str(e))
    slot = poll_js(page, "() => { const el = document.querySelector('[data-pg-auth-result]'); return el.getAttribute('data-pg-auth-result-state') === 'ok' ? { state: 'ok', text: el.innerText } : null; }", timeout=6)
    check("signed_sw_slot_ok", bool(slot) and "동기화됐어요" in slot["text"] and "커뮤니티 1위" in slot["text"], str(slot)[:160])
    check("signed_sw_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("signed_sw_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()

    # tail-cut-snake (revived=false · sprint)
    bag = Bag()
    ctx, page = new_ctx(browser, base_seed, bag=bag)
    page.goto(BASE_URL + "tail-cut-snake.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.evaluate("""() => { const D = window.__tailSnakeDebug; D.start('sprint', 'AUTH02'); D.setManual(true); D.clearBots(); D.autoSteer(true); D.advance(6000); D.endRound('timeup'); }""")
    e = poll_js(page, "() => { const d = window.__PG_AUTH_MOCK__.dump(); return d.scores.tail_cut_snake_sprint && d.scores.tail_cut_snake_sprint['uid-1']; }", timeout=6)
    check("signed_tail_remote_entry", bool(e) and e["value"] > 0 and e["nickname"] == "테스터" and e["revived"] is False and e["metric"] == "score", str(e)[:200])
    slot = poll_js(page, "() => { const el = document.querySelector('[data-pg-auth-result]'); return el.getAttribute('data-pg-auth-result-state') === 'ok' ? { state: 'ok', text: el.innerText } : null; }", timeout=6)
    check("signed_tail_slot_ok", bool(slot) and "동기화됐어요" in slot["text"], str(slot)[:160])
    check("signed_tail_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("signed_tail_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()

    # neon-ladder (누적 완주 plays)
    bag = Bag()
    ctx, page = new_ctx(browser, base_seed, bag=bag)
    page.goto(BASE_URL + "neon-ladder.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.click("#startBtn")
    st = poll_js(page, "() => { const s = window.__neonPinballDebug.snapshot(); return s.screen === 'result' ? s : null; }", timeout=32, step=0.5)
    check("signed_pinball_result_reached", bool(st))
    e = poll_js(page, "() => { const d = window.__PG_AUTH_MOCK__.dump(); return d.scores.neon_ladder && d.scores.neon_ladder['uid-1']; }", timeout=6)
    check("signed_pinball_remote_entry", bool(e) and e["value"] == 1 and e["metric"] == "plays" and e["nickname"] == "테스터", str(e)[:200])
    slot = poll_js(page, "() => { const el = document.querySelector('[data-pg-auth-result]'); return el.getAttribute('data-pg-auth-result-state') === 'ok' ? { state: 'ok', text: el.innerText } : null; }", timeout=6)
    check("signed_pinball_slot_ok", bool(slot) and "동기화됐어요" in slot["text"], str(slot)[:160])
    check("signed_pinball_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("signed_pinball_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  J. 게스트 결과창 배너에서 로그인 → 직전 결과 자동 재동기화
# ══════════════════════════════════════════════════════════════════════════
def section_guest_banner_signin(browser):
    bag = Bag()
    seed = {
        "mock": True, "uid": None, "nextUid": "uid-G",
        "profiles": {"uid-G": {"nickname": "전환왕", "nicknameLower": "전환왕"}},
        "nicks": {"전환왕": "uid-G"}, "scores": {},
    }
    ctx, page = new_ctx(browser, seed, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.evaluate("() => { const D = window.__classicSnakeDebug; D.setManual(true); D.start('classic'); D.setState({ score: 40, foods: 4, level: 1 }); D.step(20); }")
    time.sleep(0.4)
    check("banner_guest_visible", page.locator("[data-pg-auth-result] [data-pg-au-signin]").count() >= 1)
    page.click("[data-pg-auth-result] [data-pg-au-signin]")
    e = poll_js(page, "() => { const d = window.__PG_AUTH_MOCK__.dump(); return d.scores.classic_snake_classic && d.scores.classic_snake_classic['uid-G']; }", timeout=8)
    check("banner_signin_autoresubmit", bool(e) and e["value"] == 40 and e["nickname"] == "전환왕", str(e)[:200])
    slot = poll_js(page, "() => { const el = document.querySelector('[data-pg-auth-result]'); return el.getAttribute('data-pg-auth-result-state') === 'ok' ? el.innerText : null; }", timeout=6)
    check("banner_signin_slot_ok", bool(slot) and "동기화됐어요" in slot, str(slot)[:160])
    check("banner_signin_no_nick_modal", not page.locator("#pgAuthNickModal.open").count())
    check("banner_signin_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("banner_signin_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()

    # 팝업 차단 → 리다이렉트 폴백
    bag = Bag()
    seed2 = {"mock": True, "uid": None, "nextUid": "uid-R", "profiles": {}, "nicks": {}, "scores": {}}
    ctx, page = new_ctx(browser, seed2, bag=bag)
    ctx.add_init_script(script="window.__PG_MOCK_POPUP__ = 'blocked';")
    page.goto(BASE_URL + "index.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.click("[data-pg-auth-top] [data-pg-au-signin]")
    redirected = poll_js(page, "() => window.__PG_MOCK_REDIRECTED__ === true", timeout=5)
    calls = [c[0] for c in get_calls(page)]
    check("popup_blocked_fallback_redirect", bool(redirected) and "signInPopup" in calls and "signInRedirect" in calls, str(calls))
    check("popup_blocked_no_page_error", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  K. 장애 대응 (read/submit 실패 · SDK 로드 실패)
# ══════════════════════════════════════════════════════════════════════════
def section_resilience(browser):
    seed = {
        "mock": True, "uid": "uid-1",
        "profiles": {"uid-1": {"nickname": "장애왕", "nicknameLower": "장애왕"}},
        "nicks": {"장애왕": "uid-1"},
        "scores": {"classic_snake_classic": {"uid-2": {"uid": "uid-2", "nickname": "다른이", "mode": "classic", "metric": "score", "value": 10, "score": 10, "absDiffMs": 0, "grade": "", "revived": False, "detail": {}, "createdAt": 1, "updatedAt": 2}}},
        "fail": {"read": "permission-denied"},
    }
    bag = Bag()
    ctx, page = new_ctx(browser, seed, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.click(".rec-src-btn[data-src='global']")
    err = poll_js(page, "() => { const el = document.querySelector('#globalList .pg-au-lb-error'); return el ? el.textContent : null; }", timeout=6)
    check("fail_read_shows_message", bool(err) and "⚠️" in err and "내 기기 기록만" in err, str(err))
    page.click(".rec-src-btn[data-src='local']")
    time.sleep(0.2)
    check("fail_read_local_still_works", page.locator("#recordList").is_visible() and page.locator("#recFootLocal").is_visible())
    # 게임 플레이·로컬 기록은 정상
    page.evaluate("() => { const D = window.__classicSnakeDebug; D.setManual(true); D.start('classic'); D.setState({ score: 20, foods: 2, level: 1 }); D.step(20); }")
    time.sleep(0.3)
    snap = page.evaluate("() => { const s = window.__classicSnakeDebug.snapshot(); return { screen: s.screen, score: s.result ? s.result.score : -1 }; }")
    check("fail_read_game_still_playable", snap["screen"] == "result" and snap["score"] == 20, str(snap))
    check("fail_read_no_page_errors", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()

    # submit 실패 → 결과창 경고 + 로컬 기록 유지
    seed = {
        "mock": True, "uid": "uid-1",
        "profiles": {"uid-1": {"nickname": "장애왕", "nicknameLower": "장애왕"}},
        "nicks": {"장애왕": "uid-1"}, "scores": {},
        "fail": {"submit": "unavailable"},
    }
    bag = Bag()
    ctx, page = new_ctx(browser, seed, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.evaluate("() => { const D = window.__classicSnakeDebug; D.setManual(true); D.start('classic'); D.setState({ score: 20, foods: 2, level: 1 }); D.step(20); }")
    warn = poll_js(page, "() => { const el = document.querySelector('[data-pg-auth-result]'); return el.getAttribute('data-pg-auth-result-state') === 'error' ? el.innerText : null; }", timeout=6)
    check("fail_submit_shows_warning", bool(warn) and "⚠️" in warn and "이 기기에 저장됐어요" in warn, str(warn)[:160])
    recs = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1') || '{}')")
    check("fail_submit_local_record_kept", len(recs.get("games", {}).get("classic_snake", {}).get("classic") or []) == 1)
    check("fail_submit_no_page_errors", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()

    # SDK 로드 실패 → 게스트 플레이 100% 유지
    seed = {"mock": True, "uid": None, "profiles": {}, "nicks": {}, "scores": {}, "fail": {"load": "auth/network-request-failed"}}
    bag = Bag()
    ctx, page = new_ctx(browser, seed, bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    st = poll_js(page, "() => { const s = window.PlaygroundAuth.getState(); return s.sdk === 'unavailable' && s.authReady ? s : null; }", timeout=6)
    check("sdk_fail_state_unavailable", bool(st))
    panel = page.inner_text("[data-pg-auth-panel]")
    check("sdk_fail_panel_message", "로그인 서버에 연결할 수 없어" in panel and "게스트" in panel, panel[:160])
    page.evaluate("() => { const D = window.__classicSnakeDebug; D.setManual(true); D.start('classic'); D.setState({ score: 20, foods: 2, level: 1 }); D.step(20); }")
    time.sleep(0.4)
    snap = page.evaluate("() => { const s = window.__classicSnakeDebug.snapshot(); return { screen: s.screen, score: s.result ? s.result.score : -1 }; }")
    check("sdk_fail_game_playable", snap["screen"] == "result" and snap["score"] == 20, str(snap))
    slot = page.evaluate("() => { const el = document.querySelector('[data-pg-auth-result]'); return el.getAttribute('data-pg-auth-result-state'); }")
    check("sdk_fail_guest_banner", slot == "guest", str(slot))
    check("sdk_fail_no_page_errors", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  L. 로그아웃 → 게스트 복귀 · 계정 및 기록 즉시 삭제(2단계)
# ══════════════════════════════════════════════════════════════════════════
def section_logout_delete(browser):
    scores = {
        "classic_snake_classic": {"uid-1": {"uid": "uid-1", "nickname": "삭제왕", "mode": "classic", "metric": "score", "value": 50, "score": 50, "absDiffMs": 0, "grade": "", "revived": False, "detail": {}, "createdAt": 1, "updatedAt": 2}},
        "stopwatch_5s_5s": {"uid-1": {"uid": "uid-1", "nickname": "삭제왕", "mode": "5s", "metric": "absDiffMs", "value": 30, "score": 0, "absDiffMs": 30, "grade": "S", "revived": False, "detail": {}, "createdAt": 1, "updatedAt": 2}},
        "neon_ladder": {"uid-1": {"uid": "uid-1", "nickname": "삭제왕", "mode": "all", "metric": "plays", "value": 3, "score": 0, "absDiffMs": 0, "grade": "", "revived": False, "detail": {}, "createdAt": 1, "updatedAt": 2}},
        "classic_snake_classic_other": {},
    }
    seed = {
        "mock": True, "uid": "uid-1", "profiles": {"uid-1": {"nickname": "삭제왕", "nicknameLower": "삭제왕"}},
        "nicks": {"삭제왕": "uid-1", "다른사람": "uid-9"}, "scores": scores,
    }
    bag = Bag()
    ctx, page = new_ctx(browser, seed, bag=bag)
    page.goto(BASE_URL + "index.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.click("[data-pg-auth-top] .pg-au-chip")
    time.sleep(0.25)
    page.click("#pgAuthDeleteBtn")
    time.sleep(0.2)
    check("delete_step1_zone_shown", page.locator("#pgAuthDeleteZone").is_visible() and "정말 삭제할까요" in page.inner_text("#pgAuthDeleteWarn"))
    check("delete_nothing_deleted_stage1", get_mock(page)["uid"] == "uid-1" and "uid-1" in get_mock(page)["scores"]["classic_snake_classic"])
    page.click("#pgAuthDeleteConfirm")
    time.sleep(0.2)
    check("delete_step2_armed", page.inner_text("#pgAuthDeleteConfirm").strip() == "영구 삭제 실행" and "마지막 확인" in page.inner_text("#pgAuthDeleteWarn"))
    check("delete_nothing_deleted_stage2", get_mock(page)["uid"] == "uid-1" and "uid-1" in get_mock(page)["scores"]["classic_snake_classic"])
    page.click("#pgAuthDeleteConfirm")
    gone = poll_js(page, "() => { const d = window.__PG_AUTH_MOCK__.dump(); return (d.uid === null && !d.profiles['uid-1'] && !d.nicks['삭제왕']) ? d : null; }", timeout=6)
    check("delete_account_removed", bool(gone))
    m = get_mock(page) if not gone else gone
    check("delete_scores_removed_all_boards", all("uid-1" not in (m["scores"].get(b) or {}) for b in ["classic_snake_classic", "stopwatch_5s_5s", "neon_ladder"]), str({k: list(v.keys()) for k, v in m["scores"].items()}))
    check("delete_other_user_kept", m["nicks"].get("다른사람") == "uid-9")
    check("delete_modal_closed", page.locator("#pgAuthProfileModal.open").count() == 0)
    st = page.evaluate("() => window.PlaygroundAuth.getState()")
    chip = page.evaluate("() => { const s = document.querySelector('[data-pg-auth-top]'); return { state: s.getAttribute('data-pg-auth-state'), text: s.innerText.trim() }; }")
    check("delete_ui_guest", st["user"] is None and chip["state"] == "signed-out", str(chip))
    calls = [c[0] for c in get_calls(page)]
    check("delete_call_logged", "deleteAccountData" in calls)
    check("delete_ga4_success", bag.has_event("auth_delete_success"))
    # 삭제 후에도 게스트 플레이 가능
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.evaluate("() => { const D = window.__classicSnakeDebug; D.setManual(true); D.start('classic'); D.setState({ score: 10, foods: 1, level: 1 }); D.step(20); }")
    time.sleep(0.3)
    snap = page.evaluate("() => { const s = window.__classicSnakeDebug.snapshot(); return { screen: s.screen, score: s.result ? s.result.score : -1 }; }")
    check("delete_then_guest_playable", snap["screen"] == "result" and snap["score"] == 10, str(snap))
    check("delete_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    check("delete_page_errors_0", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()

    # 삭제 실패 → 계정 유지 + 오류 안내
    seed = {
        "mock": True, "uid": "uid-1", "profiles": {"uid-1": {"nickname": "삭제왕", "nicknameLower": "삭제왕"}},
        "nicks": {"삭제왕": "uid-1"}, "scores": scores, "fail": {"delete": "unavailable"},
    }
    bag = Bag()
    ctx, page = new_ctx(browser, seed, bag=bag)
    page.goto(BASE_URL + "index.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=8)
    page.click("[data-pg-auth-top] .pg-au-chip")
    time.sleep(0.25)
    page.click("#pgAuthDeleteBtn")
    page.click("#pgAuthDeleteConfirm")
    page.click("#pgAuthDeleteConfirm")
    warn = poll_js(page, "() => { const t = document.getElementById('pgAuthDeleteWarn').textContent; return t.indexOf('삭제가 끝나지 않았어요') >= 0 ? t : null; }", timeout=5)
    check("delete_fail_message", bool(warn), str(warn))
    check("delete_fail_account_kept", get_mock(page)["uid"] == "uid-1" and page.evaluate("() => window.PlaygroundAuth.getState().user.nickname") == "삭제왕")
    check("delete_fail_no_page_errors", len(bag.page_errors) == 0, str(bag.page_errors[:3]))
    ctx.close()


# ══════════════════════════════════════════════════════════════════════════
#  M. 375px 모바일 레이아웃 (로컬/라이브)
# ══════════════════════════════════════════════════════════════════════════
def section_mobile(browser):
    bag = Bag()
    ctx, page = new_ctx(browser, None, viewport=(375, 812), bag=bag)
    page.goto(BASE_URL + "index.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=10)
    over = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("mobile_hub_no_hscroll", over <= 1, str(over))
    btn = page.locator("[data-pg-auth-top] [data-pg-au-signin]")
    check("mobile_hub_signin_visible", btn.first.is_visible())
    bb = btn.first.bounding_box()
    check("mobile_hub_signin_tap", bool(bb) and bb["height"] >= 32 and bb["width"] >= 100, str(bb))
    shot = os.path.join(SHOT_DIR, "auth_hub_375.png")
    page.screenshot(path=shot, full_page=False)
    notes.append(f"screenshot: {shot}")
    check("mobile_hub_console_errors_0", len(bag.console_errors) == 0, str(bag.console_errors[:3]))
    ctx.close()

    # 게임 페이지 375px 배선 확인
    bag = Bag()
    ctx, page = new_ctx(browser, None, viewport=(375, 812), bag=bag)
    page.goto(BASE_URL + "classic-snake.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=10)
    over = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("mobile_cs_no_hscroll", over <= 1, str(over))
    check("mobile_cs_chip_visible", page.locator("[data-pg-auth-top] [data-pg-au-signin]").first.is_visible())
    check("mobile_cs_panel_visible", page.locator("[data-pg-auth-panel]").is_visible() and page.locator("[data-pg-auth-panel] [data-pg-au-signin]").count() == 1)
    check("mobile_cs_global_tab_visible", page.locator(".rec-src-btn[data-src='global']").is_visible())
    page.screenshot(path=os.path.join(SHOT_DIR, "auth_classic_snake_375.png"))
    ctx.close()

    bag = Bag()
    ctx, page = new_ctx(browser, None, viewport=(375, 812), bag=bag)
    page.goto(BASE_URL + "stopwatch-5s.html", wait_until="load")
    poll_js(page, "() => window.PlaygroundAuth && window.PlaygroundAuth.getState().authReady", timeout=10)
    over = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check("mobile_sw_no_hscroll", over <= 1, str(over))
    check("mobile_sw_panel_visible", page.locator("[data-pg-auth-panel]").is_visible() and page.locator("[data-pg-auth-panel] [data-pg-au-signin]").count() == 1)
    page.screenshot(path=os.path.join(SHOT_DIR, "auth_stopwatch_375.png"))
    ctx.close()


def main():
    srv = None
    if not os.environ.get("PG_BASE_URL"):
        srv = serve()
    print(f"[verify_auth] TAG={TAG} BASE_URL={BASE_URL}")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        t0 = time.time()
        section_static()
        print("  A static done", round(time.time() - t0, 1))
        section_real_sdk(browser)
        print("  B real sdk done", round(time.time() - t0, 1))
        section_unit(browser)
        print("  C unit done", round(time.time() - t0, 1))
        section_guest(browser)
        print("  D guest done", round(time.time() - t0, 1))
        section_login_nickname(browser)
        print("  E/F login+nick done", round(time.time() - t0, 1))
        section_merge(browser)
        print("  G merge done", round(time.time() - t0, 1))
        section_leaderboard(browser)
        print("  H leaderboard done", round(time.time() - t0, 1))
        section_signed_in_results(browser)
        print("  I signed-in results done", round(time.time() - t0, 1))
        section_guest_banner_signin(browser)
        print("  J banner signin done", round(time.time() - t0, 1))
        section_resilience(browser)
        print("  K resilience done", round(time.time() - t0, 1))
        section_logout_delete(browser)
        print("  L logout/delete done", round(time.time() - t0, 1))
        section_mobile(browser)
        print("  M mobile done", round(time.time() - t0, 1))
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
    print(f"\n[verify_auth] {TAG}: {passed}/{total} PASS → {OUT}")
    if passed != total:
        print("FAILED:", ", ".join(result["failed"]))
        sys.exit(1)


if __name__ == "__main__":
    main()
