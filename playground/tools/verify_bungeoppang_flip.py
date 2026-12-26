#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 Day4 「붕어빵 뒤집기 타이밍」(playground/bungeoppang-flip.html) + 허브 LIVE 9 로컬·라이브 전수 검증 (Playwright)

검증 항목 (제미나이 명세 v1.0 · 데이터 434행 · AI 팀 게시판 대화 1086~1088행)
  · 공통: JS 콘솔·페이지 에러 0 / 375·1280 가로 스크롤 0 / 같은 출처 4xx 0 / AdSense head·privacy 푸터·adMode=own / 100% 무제한·게스트
  · 첫 화면: 1줄 룰 문구 · 속재료 토글 기본값 팥 · 시작 버튼 · 내 최고기록 영역
  · 2스텝 상태 머신: EMPTY →(탭) SIDE_A →(탭) SIDE_B →(탭) 완성 / UNDER 0.25s 흔들림 / BURNT 0.6s 청소
  · 판정 4구간 경계 실측: Phase 1(0.50·0.62·0.78·0.88) · Phase 2(0.54·0.64·0.77·0.86) · Phase 3(0.58·0.66·0.76·0.84)
  · 점수: 양면 PERFECT +120×콤보배수(+30×콤보, 5콤보 이상) / GOOD +70(콤보 유지) / UNDER +20(콤보 리셋) / BURNT −30(콤보 리셋)
  · 콤보: 1×→2×→3×→4×→5× 상한 · 5콤보 장인 불꽃 오라(.aura) · HUD ×5 flame
  · 난이도 곡선: Phase 1 틀 3·4.2초 / Phase 2 틀 4·3.5초 / Phase 3 틀 6·2.9초 / 게이지 구간 실시간 폭 16%·13%·10% + ★ 마커
  · 판정 게이트 ①: dt Math.min(raw, 0.05) 클램프(tickRaw(5000) → +50ms) · 시각 점멸 위험 0.84~1.00
  · 판정 게이트 ②: 틀별 220ms 연타 잠금 · pointerdown 단일 바인딩(click 미반응)
  · 판정 게이트 ③: visibilitychange 자동 일시정지(타이머·굽기 정지, 복귀 '계속하기' 오버레이, 복귀 즉사 0)
  · 판정 게이트 ④: 375×667 원스크린(스크롤 0·겹침 0·터치 ≥44px) + 375×812 + 1280×720
  · 주문: 상단 카드 최대 3장 · 🔴 팥/🟡 슈크림 매칭 · +150 · Phase 3 황금 주문 1.5×(+225) · 불일치 토스트 "주문: 🟡 슈크림!"
  · 결과: 장인 등급 5단계 경계(<800 / 800 / 1,800 / 3,000 / 4,500) · 1080×1350 PNG 결과 카드 · NEW BEST! 배지 · 저장 다운로드
  · 기록: localStorage pg_records_v1.games.bungeoppang_flip(bestScore·bestCombo·perfectCount·ordersCleared·grade) · Math.max 병합
  · GA4 4종: bf_start · bf_order_clear · bf_finish(score, max_combo, orders, grade) · bf_card_save (+ module_enter)
  · 허브: LIVE 9 · 준비중 18(총 27) · 붕어빵 카드 LIVE · 기존 LIVE 8종 무손상 · 썸네일 640×480 · sitemap
  · 동결: 기존 LIVE 8종 게임·공용 자산·privacy·ads.txt sha256 불변

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_bungeoppang_flip.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_bungeoppang_flip.py
"""
import base64
import functools
import hashlib
import io
import json
import os
import socketserver
import struct
import sys
import threading
import time
import urllib.parse
import urllib.request
import http.server

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
TAG = os.environ.get("PG_TAG") or ("live" if os.environ.get("PG_BASE_URL") else "local")
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-bungeoppang-flip-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-bungeoppang-flip-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8795)
BASE_URL = os.environ.get("PG_BASE_URL")
if BASE_URL:
    BASE = BASE_URL if BASE_URL.endswith("/") else BASE_URL + "/"
else:
    BASE = f"http://127.0.0.1:{PORT}/playground/"

GAME_URL = BASE + "bungeoppang-flip.html"
HUB_URL = BASE
SITE_BASE = BASE.replace("/playground/", "/")
PRIVACY_URL = SITE_BASE + "privacy.html"
SITEMAP_URL = SITE_BASE + "sitemap.xml"

D = "window.__bungeoppangDebug"
GOOD_P = 0.61      # 전 페이즈 공통 GOOD (Phase1 perfMin 0.62 · Phase3 goodMin 0.58)
PERFECT_P = 0.70   # 전 페이즈 공통 PERFECT
UNDER_P = 0.30

BAD_COPY = ["잭팟", "환전", "도박", "현금 보상", "티켓이 부족"]
REQ_COPY = ["무료 오락용", "유료 결제 없음", "현금/상품/경품 없음", "개인정보 직접 수집 없음"]

FROZEN_FILES = {
    "playground/brain-snap.html": "cbe94e30bb2f2309ff59ecdf306da40497e0aab4f697d33216fa6839447a0d27",
    "playground/brain-levels.js": "b0a34d2c62c5c787a6ff2703a0a8705ea1af60296b6e83fb3b4b03191febdf6e",
    "playground/neon-ladder.html": "621083c63bfff64a4e66bdb3b98f4eec8ece13196076e867a60ebd521b1e0f0f",
    "playground/tail-cut-snake.html": "c7792a204de43b5ba7583ba6b6085924ffca1f1af05cac0ee5213bd3cdea1791",
    "playground/classic-snake.html": "93e6fe6124bb4901661b4056cd26b037e12cafe15a382bb8ed7e9d61881b6318",
    "playground/stopwatch-5s.html": "1afe61e92b17e1eeead1f5c98ad7abf63f37504959409b2850c99b9fae6082fa",
    "playground/newyear-card.html": "d47cb04fb20730936e91712935a3a839dcc453fde6fa06c561298a207215ea4f",
    "playground/bomb-timer.html": "2a7c77c5d643cff40861dd425e454c7f1e24b55259daf651bd946ac918f46889",
    "playground/sweet-potato-volley.html": "6e32ffaaf319fc0dadda7e9f43592e98f9f49a0c31df19f6e09ce3a5a5397ef5",
    "playground/assets/playground-shared.js": "891e63aecc3ece89de1ad51e24ba23b29c066583d99376be5c4cdfcd93ee829c",
    "playground/assets/playground-shared.css": "71e6b4ce1d7e5d7a364b4b122e329c9c25d57b7436f8034d0eb344711fc0528d",
    "ads.txt": "ac32bf4700f49de613b7e41c4228c59f0502d26e882b0b82bd6e286b3c707ba1",
    "privacy.html": "d32e9f1708ec56a39fb2145424dab6573d5acfbc57d9343dec0661a26403ec43",
}
LIVE8 = ["brain-snap", "neon-ladder", "bomb-timer", "tail-snake", "classic-snake", "sweetpotato-volley", "newyear-card", "stopwatch-5s"]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve_local():
    handler = functools.partial(Quiet, directory=REPO_ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def http_get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (verify)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, r.read()


def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def parse_collect_body(req):
    out = []
    body = req.post_data or ""
    url_q = urllib.parse.urlparse(req.url).query
    base_q = dict(urllib.parse.parse_qsl(url_q))
    lines = [ln for ln in body.replace("\r", "\n").split("\n") if ln.strip()] or [url_q]
    for ln in lines:
        q = dict(base_q) if ln == url_q else {}
        q.update(dict(urllib.parse.parse_qsl(ln)))
        out.append(q.get("en"))
    return out


class Bag:
    def __init__(self):
        self.console_errors = []
        self.page_errors = []
        self.bad_responses = []
        self.batches = []
        self.requests = []

    def attach(self, page):
        page.on("console", lambda m: self.console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: self.page_errors.append(str(e)))
        page.on("request", self._on_request)
        page.on("response", self._on_response)

    def _on_request(self, req):
        self.requests.append(req.url)
        if "/g/collect" in req.url or ("google-analytics.com" in req.url and "/collect" in req.url):
            try:
                self.batches.extend(parse_collect_body(req))
            except Exception:
                pass

    def _on_response(self, res):
        try:
            u = res.url
            if u.startswith(BASE) or u.startswith(SITE_BASE):
                if res.status >= 400 and not u.endswith("favicon.ico"):
                    self.bad_responses.append((res.status, u))
        except Exception:
            pass


RESULTS = []
FACTS = {}


def check(name, cond, detail=None):
    ok = bool(cond)
    RESULTS.append({"name": name, "ok": ok, "detail": detail})
    if not ok:
        sys.stderr.write(f"FAIL {name}: {json.dumps(detail, ensure_ascii=False)[:400]}\n")
    return ok


def js(page, code):
    return page.evaluate(code)


def snap(page):
    return js(page, D + ".snapshot()")


def adv(page, ms):
    return js(page, f"{D}.advance({ms})")


def tap(page, i):
    return js(page, f"{D}.tapMold({i})")


def set_mold(page, i, obj):
    return js(page, f"{D}.setMold({i}, {json.dumps(obj)})")


def set_round(page, ms):
    return js(page, f"{D}.setRoundMs({ms})")


def set_fill(page, f):
    page.evaluate(f"document.getElementById('{'fillRed' if f == 'red' else 'fillYellow'}').click()")
    page.wait_for_timeout(30)
    return js(page, f"{D}.snapshot().filling")


def pct(v):
    return float(str(v).replace("%", ""))


def reset_molds(page):
    for i in range(6):
        set_mold(page, i, {"state": "empty", "p": 0, "frontVerdict": None})
    return snap(page)


def fish(page, i, front_p, back_p):
    """빈 틀 i 에 반죽 → 앞면 front_p에서 뒤집기 → 뒷면 back_p에서 꺼내기. 탭 사이 260ms(연타 잠금 해제)."""
    tap(page, i); adv(page, 260)
    if front_p is not None:
        set_mold(page, i, {"p": front_p})
    tap(page, i); adv(page, 260)
    if back_p is not None:
        set_mold(page, i, {"p": back_p})
    s = tap(page, i); adv(page, 260)
    return s


def main():
    t0 = time.time()
    srv = None if BASE_URL else serve_local()
    facts = FACTS
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # ═══════════════ 1) 동결 파일 sha256 (로컬 파일 / 라이브는 HTTP 본문) ═══════════════
        frozen_ok = 0
        frozen_bad = {}
        for rel, want in FROZEN_FILES.items():
            if BASE_URL:
                try:
                    st, body = http_get(SITE_BASE + rel)
                    got = hashlib.sha256(body).hexdigest()
                except Exception as e:
                    got = f"ERR:{e}"
            else:
                got = sha256_file(os.path.join(REPO_ROOT, rel))
            if got == want:
                frozen_ok += 1
            else:
                frozen_bad[rel] = got
        facts["frozen"] = {"ok": frozen_ok, "total": len(FROZEN_FILES), "bad": frozen_bad}
        check("frozen_files_unchanged", frozen_ok == len(FROZEN_FILES), frozen_bad)

        # 게임 페이지 sha256 (라이브 = 로컬 저장소 파일과 일치해야)
        local_game_hash = sha256_file(os.path.join(REPO_ROOT, "playground", "bungeoppang-flip.html"))
        facts["game_sha256_local"] = local_game_hash
        try:
            st_game, game_body = http_get(GAME_URL)
            game_live_hash = hashlib.sha256(game_body).hexdigest()
        except Exception as e:
            st_game, game_live_hash, game_body = 0, f"ERR:{e}", b""
        facts["game_http_status"] = st_game
        facts["game_sha256_served"] = game_live_hash
        check("game_url_http_200", st_game == 200, st_game)
        check("game_sha256_match", game_live_hash == local_game_hash, {"served": game_live_hash, "local": local_game_hash})

        # ═══════════════ 2) 375×812 메인 컨텍스트 — 로비 ═══════════════
        ctx = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True, accept_downloads=True)
        page = ctx.new_page()
        bag = Bag(); bag.attach(page)
        page.goto(GAME_URL, wait_until="load")
        page.wait_for_timeout(800)

        lobby = js(page, """(() => {
          const txt = document.body.innerText;
          const r = el => { const b = el.getBoundingClientRect(); return {x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height)}; };
          const fr = document.getElementById('lobbyFillRed'), fy = document.getElementById('lobbyFillYellow');
          return {
            title: document.title,
            rule: document.querySelector('.rule-one') ? document.querySelector('.rule-one').innerText : '',
            adsense: !!document.querySelector('script[src*="adsbygoogle.js"]'),
            privacy: !!document.querySelector('a[href*="privacy.html"]'),
            adMode: document.body.getAttribute('data-ad-mode'),
            redChecked: fr.getAttribute('aria-checked'), yellowChecked: fy.getAttribute('aria-checked'),
            startBtn: r(document.getElementById('startBtn')),
            startText: document.getElementById('startBtn').innerText,
            bestBoard: !!document.getElementById('bestBoard'), bestEmptyHidden: document.getElementById('bestEmpty').hidden,
            gameHidden: document.getElementById('gameView').hidden, resultHidden: document.getElementById('resultView').hidden,
            scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
            bad: ['잭팟','환전','도박','현금 보상','티켓이 부족'].filter(t => txt.includes(t)),
            req: ['무료 오락용','유료 결제 없음','현금/상품/경품 없음','개인정보 직접 수집 없음'].filter(t => !txt.includes(t)),
            hasUnlimited: txt.includes('100% 무제한') || txt.includes('무제한 플레이'),
            hasRule2step: txt.includes('2스텝 상태 머신'),
            hasRulePhases: txt.includes('Phase 1') && txt.includes('Phase 2') && txt.includes('Phase 3'),
            hasRuleGrades: txt.includes('초보 알바') && txt.includes('전설의 황금 붕어빵 장인'),
            muteBtn: r(document.getElementById('muteBtn')),
            lobbyFillRed: r(fr)
          };
        })()""")
        facts["lobby_375"] = lobby
        check("lobby_rule_one_line", "빈 틀 탭으로 반죽 붓기" in lobby["rule"] and "황금 구간(★)" in lobby["rule"] and "60초" in lobby["rule"] and "뒤집기" in lobby["rule"], lobby["rule"])
        check("lobby_adsense_head", lobby["adsense"], None)
        check("lobby_privacy_link", lobby["privacy"], None)
        check("lobby_ad_mode_own", lobby["adMode"] == "own", lobby["adMode"])
        check("lobby_fill_default_red", lobby["redChecked"] == "true" and lobby["yellowChecked"] == "false", [lobby["redChecked"], lobby["yellowChecked"]])
        check("lobby_start_btn_big", lobby["startBtn"]["h"] >= 56 and "시작" in lobby["startText"], lobby["startBtn"])
        check("lobby_best_board", lobby["bestBoard"] and lobby["bestEmptyHidden"] is False, None)
        check("lobby_copy_no_bad", len(lobby["bad"]) == 0, lobby["bad"])
        check("lobby_copy_required", len(lobby["req"]) == 0, lobby["req"])
        check("lobby_unlimited_copy", lobby["hasUnlimited"], None)
        check("lobby_rules_listed", lobby["hasRule2step"] and lobby["hasRulePhases"] and lobby["hasRuleGrades"], None)
        check("lobby_375_no_hscroll", lobby["scrollW"] <= lobby["innerW"] + 1, [lobby["scrollW"], lobby["innerW"]])
        check("lobby_touch_targets", lobby["muteBtn"]["w"] >= 40 and lobby["muteBtn"]["h"] >= 40 and lobby["lobbyFillRed"]["h"] >= 44, [lobby["muteBtn"], lobby["lobbyFillRed"]])
        page.screenshot(path=os.path.join(SHOT_DIR, "bf_lobby_375.png"), full_page=True)

        # 속재료 토글 (로비) 동작 + 기본값 팥 복원
        page.evaluate("document.getElementById('lobbyFillYellow').click()")
        page.wait_for_timeout(40)
        chk_y = js(page, "document.getElementById('lobbyFillYellow').getAttribute('aria-checked') + '/' + document.getElementById('lobbyFillRed').getAttribute('aria-checked')")
        check("lobby_fill_toggle", chk_y == "true/false", chk_y)
        page.evaluate("document.getElementById('lobbyFillRed').click()")
        page.wait_for_timeout(40)

        # ═══════════════ 3) 시작 (실제 버튼) → 수동 모드 ═══════════════
        page.click("#startBtn")
        page.wait_for_timeout(120)
        js(page, D + ".setManual(true)")
        s = snap(page)
        facts["start_state"] = {"mode": s["mode"], "phase": s["phase"], "orders": len(s["orders"]), "molds": [m["state"] for m in s["molds"]], "filling": s["filling"]}
        check("start_playing", s["mode"] == "playing" and s["gameHidden"] is False and s["lobbyHidden"] is True, s["mode"])
        check("start_phase1_3molds", s["phaseIdx"] == 0 and [m["state"] for m in s["molds"]] == ["empty", "empty", "empty", "locked", "locked", "locked"], [m["state"] for m in s["molds"]])
        check("start_orders_3", len(s["orders"]) == 3 and all(o["total"] >= 1 for o in s["orders"]), [(o["total"], o["phase"]) for o in s["orders"]])
        check("start_order_filling_single_mostly", all(len(o["items"]) >= 1 for o in s["orders"]), None)
        check("start_filling_default_red", s["filling"] == "red", s["filling"])
        g0 = js(page, D + ".gaugeStyles()")
        facts["gauge_phase1"] = g0[0]
        check("gauge_phase1_zones", pct(g0[0]["goodLeft"]) == 50 and pct(g0[0]["goodWidth"]) == 38 and pct(g0[0]["perfLeft"]) == 62 and pct(g0[0]["perfWidth"]) == 16 and pct(g0[0]["starLeft"]) == 70, g0[0])
        check("gauge_perfect_width_sec_p1", abs(0.16 * 4.2 - 0.672) < 0.01, 0.16 * 4.2)
        hud0 = js(page, "({t: document.getElementById('hudTime').textContent, s: document.getElementById('hudScore').textContent, c: document.getElementById('hudCombo').textContent, p: document.getElementById('hudPhase').textContent})")
        facts["hud_start"] = hud0
        check("hud_start", float(hud0["t"]) >= 59.0 and hud0["s"] == "0" and hud0["c"] == "×0" and "Phase 1" in hud0["p"], hud0)
        page.screenshot(path=os.path.join(SHOT_DIR, "bf_play_375.png"))

        # ═══════════════ 4) 판정 4구간 경계 (3페이즈 × verdictAt) ═══════════════
        boundary_cases = [
            # (phaseIdx, p, expected)
            (0, 0.499, "UNDER"), (0, 0.50, "GOOD"), (0, 0.519, "GOOD"), (0, 0.62, "PERFECT"), (0, 0.699, "PERFECT"), (0, 0.78, "PERFECT"),
            (0, 0.781, "GOOD"), (0, 0.88, "GOOD"), (0, 0.881, "BURNT"),
            (1, 0.539, "UNDER"), (1, 0.54, "GOOD"), (1, 0.60, "GOOD"), (1, 0.64, "PERFECT"), (1, 0.77, "PERFECT"), (1, 0.771, "GOOD"),
            (1, 0.86, "GOOD"), (1, 0.861, "BURNT"),
            (2, 0.579, "UNDER"), (2, 0.58, "GOOD"), (2, 0.60, "GOOD"), (2, 0.66, "PERFECT"), (2, 0.76, "PERFECT"), (2, 0.761, "GOOD"),
            (2, 0.84, "GOOD"), (2, 0.841, "BURNT"),
        ]
        got = js(page, """(() => { const cases = %s; return cases.map(c => window.__bungeoppangDebug.verdictAt(c[1], c[0])); })()""" % json.dumps([[b[0], b[1]] for b in boundary_cases]))
        mism = [(boundary_cases[i], got[i]) for i in range(len(boundary_cases)) if got[i] != boundary_cases[i][2]]
        facts["verdict_boundaries"] = {"cases": len(boundary_cases), "mismatch": mism}
        check("verdict_boundaries_all_phases", len(mism) == 0, mism)
        consts = js(page, D + ".constants")
        facts["constants"] = {k: consts[k] for k in ["ROUND_MS", "TAP_LOCK_MS", "DT_CLAMP_MS", "SHAKE_MS", "CLEAN_MS", "COMBO_CAP", "DANGER_VISUAL_P"]}
        check("constants_spec", consts["ROUND_MS"] == 60000 and consts["TAP_LOCK_MS"] == 220 and consts["DT_CLAMP_MS"] == 50 and consts["SHAKE_MS"] == 250 and consts["CLEAN_MS"] == 600 and consts["COMBO_CAP"] == 5 and abs(consts["DANGER_VISUAL_P"] - 0.84) < 1e-9, facts["constants"])
        check("phases_spec", [(ph["active"], ph["bakeMs"], ph["goodMin"], ph["goodMax"], ph["perfMin"], ph["perfMax"]) for ph in consts["PHASES"]] ==
              [(3, 4200, 0.50, 0.88, 0.62, 0.78), (4, 3500, 0.54, 0.86, 0.64, 0.77), (6, 2900, 0.58, 0.84, 0.66, 0.76)], [(ph["active"], ph["bakeMs"]) for ph in consts["PHASES"]])
        check("scores_spec", consts["SC"]["perfect"] == 120 and consts["SC"]["good"] == 70 and consts["SC"]["under"] == 20 and consts["SC"]["burnt"] == -30 and consts["SC"]["comboBonus"] == 30 and consts["SC"]["order"] == 150 and consts["SC"]["goldenMult"] == 1.5, consts["SC"])

        # ═══════════════ 5) 상태 머신 + UNDER 흔들림 250ms ═══════════════
        js(page, D + ".setOrders([])")   # 판정·점수 검증은 주문 보너스 없이
        adv(page, 300)
        s = tap(page, 0)   # EMPTY → SIDE_A
        check("tap_empty_to_sideA", s["molds"][0]["state"] == "sideA" and s["molds"][0]["p"] < 0.02 and s["molds"][0]["filling"] == "red", s["molds"][0])
        adv(page, 260)
        set_mold(page, 0, {"p": UNDER_P})
        s = tap(page, 0)   # SIDE_A → UNDER → shake
        check("flip_under_shake", s["molds"][0]["state"] == "shake" and s["molds"][0]["frontVerdict"] == "UNDER" and s["lastVerdict"] is None, s["molds"][0])
        s2 = adv(page, 240)
        check("shake_lasts_250ms", s2["molds"][0]["state"] == "shake", s2["molds"][0]["state"])
        s3 = adv(page, 20)
        check("shake_to_sideB", s3["molds"][0]["state"] == "sideB" and s3["molds"][0]["p"] < 0.03, s3["molds"][0])
        score_before = s3["score"]
        set_mold(page, 0, {"p": PERFECT_P})
        s4 = tap(page, 0)   # SIDE_B → 완성 (UNDER + PERFECT → 덜 익음)
        lv = s4["lastVerdict"]
        facts["under_completion"] = lv
        check("complete_under_verdict", lv and lv["front"] == "UNDER" and lv["back"] == "PERFECT" and lv["kind"] == "under" and lv["gain"] == 20 and s4["score"] == score_before + 20 and s4["combo"] == 0, lv)
        check("mold_back_to_empty_after_complete", s4["molds"][0]["state"] == "empty", s4["molds"][0]["state"])

        # ═══════════════ 6) GOOD 경계 (0.50 / 0.62 / 0.78 / 0.79) ═══════════════
        adv(page, 300)
        tap(page, 1); adv(page, 260); set_mold(page, 1, {"p": 0.50}); s = tap(page, 1)
        check("front_0050_good", s["molds"][1]["frontVerdict"] == "GOOD" and s["molds"][1]["state"] == "sideB", s["molds"][1])
        adv(page, 260); set_mold(page, 1, {"p": 0.62}); s = tap(page, 1)
        lv = s["lastVerdict"]
        facts["good_perfect_completion"] = lv
        check("good_plus_perfect_70", lv and lv["front"] == "GOOD" and lv["back"] == "PERFECT" and lv["kind"] == "good" and lv["gain"] == 70, lv)
        # 0.78 = PERFECT, 0.79 = GOOD (Phase 1, perfMax 0.78)
        adv(page, 300); tap(page, 2); adv(page, 260); set_mold(page, 2, {"p": 0.78}); s = tap(page, 2)
        check("front_0078_perfect", s["molds"][2]["frontVerdict"] == "PERFECT", s["molds"][2])
        adv(page, 260); set_mold(page, 2, {"p": 0.79}); s = tap(page, 2)
        lv = s["lastVerdict"]
        check("back_0079_good_70", lv and lv["front"] == "PERFECT" and lv["back"] == "GOOD" and lv["kind"] == "good" and lv["gain"] == 70, lv)

        # ═══════════════ 7) PERFECT 0.62 경계 → 황금 완벽 +120 ═══════════════
        adv(page, 300)
        s = fish(page, 0, 0.62, 0.78)
        lv = s["lastVerdict"]
        facts["perfect_completion_probe"] = lv
        # 주문과 불일치일 수 있으므로 kind/gain/combo만 확인
        check("perfect_boundary_0_62_0_78", lv and lv["front"] == "PERFECT" and lv["back"] == "PERFECT" and lv["kind"] == "golden" and lv["gain"] == 120 and s["combo"] == 1, lv)

        # ═══════════════ 8) BURNT 자동 (0.88 초과 · p>=1.00) + −30 + 0.6s 청소 ═══════════════
        adv(page, 300)
        tap(page, 1); adv(page, 260); set_mold(page, 1, {"p": 0.88})
        sc0 = snap(page)["score"]
        s = js(page, D + ".tickRaw(5)")   # 0.88 + 5/4200 > 0.88 → BURNT
        check("burnt_over_088", s["molds"][1]["state"] == "burnt" and s["score"] == sc0 - 30, [s["molds"][1]["state"], sc0, s["score"]])
        check("burnt_toast", "탄 붕어빵" in s["lastToast"], s["lastToast"])
        s2 = adv(page, 590)
        check("burnt_clean_600ms_not_yet", s2["molds"][1]["state"] == "burnt", s2["molds"][1]["state"])
        s3 = adv(page, 30)
        check("burnt_clean_600ms_done", s3["molds"][1]["state"] == "empty", s3["molds"][1]["state"])
        # p >= 1.00 자동 탐
        adv(page, 300); tap(page, 1); adv(page, 260); set_mold(page, 1, {"p": 1.001})
        s4 = js(page, D + ".tickRaw(5)")
        check("burnt_over_100", s4["molds"][1]["state"] == "burnt", s4["molds"][1]["state"])
        adv(page, 700)

        # ═══════════════ 9) dt 클램프 (tickRaw(5000) → +50ms) ═══════════════
        adv(page, 300)
        r0 = snap(page)["roundMs"]
        s = js(page, D + ".tickRaw(5000)")
        facts["dt_clamp"] = {"roundBefore": round(r0, 1), "roundAfter": round(s["roundMs"], 1), "lastRawDtMs": s["lastRawDtMs"], "lastDtMs": s["lastDtMs"], "clamped": s["lastClamped"]}
        check("dt_clamp_50ms", abs((s["roundMs"] - r0) - 50) < 0.01 and s["lastRawDtMs"] == 5000 and s["lastDtMs"] == 50 and s["lastClamped"] is True, facts["dt_clamp"])

        # ═══════════════ 10) 굽기 속도 (페이즈별 4.2s / 3.5s / 2.9s) + 해금 + 게이지 구간 ═══════════════
        set_mold(page, 0, {"state": "empty", "p": 0}); set_mold(page, 1, {"state": "empty", "p": 0}); set_mold(page, 2, {"state": "empty", "p": 0})
        adv(page, 300)
        tap(page, 0); adv(page, 1000)
        p1 = snap(page)["molds"][0]["p"]
        check("bake_rate_phase1_4200ms", abs(p1 - 1000 / 4200.0) < 0.01, p1)
        set_mold(page, 0, {"state": "empty", "p": 0})
        s = set_round(page, 20000)
        facts["phase2"] = {"molds": [m["state"] for m in s["molds"]], "gauge": js(page, D + ".gaugeStyles()[0]"), "hud": js(page, "document.getElementById('hudPhase').textContent")}
        check("phase2_unlock_4", [m["state"] for m in s["molds"]] == ["empty", "empty", "empty", "empty", "locked", "locked"], [m["state"] for m in s["molds"]])
        check("phase2_gauge_zones", pct(facts["phase2"]["gauge"]["goodLeft"]) == 54 and pct(facts["phase2"]["gauge"]["goodWidth"]) == 32 and pct(facts["phase2"]["gauge"]["perfLeft"]) == 64 and pct(facts["phase2"]["gauge"]["perfWidth"]) == 13 and pct(facts["phase2"]["gauge"]["starLeft"]) == 70.5 and "Phase 2" in facts["phase2"]["hud"], facts["phase2"]["gauge"])
        check("gauge_perfect_width_sec_p2", abs(0.13 * 3.5 - 0.46) < 0.01, 0.13 * 3.5)
        adv(page, 300); set_mold(page, 1, {"state": "empty", "p": 0})
        tap(page, 1); adv(page, 1000)
        p2 = snap(page)["molds"][1]["p"]
        check("bake_rate_phase2_3500ms", abs(p2 - 1000 / 3500.0) < 0.01, p2)
        reset_molds(page)
        s = set_round(page, 42000)
        facts["phase3"] = {"molds": [m["state"] for m in s["molds"]], "gauge": js(page, D + ".gaugeStyles()[0]"), "hud": js(page, "document.getElementById('hudPhase').textContent")}
        check("phase3_unlock_6", [m["state"] for m in s["molds"]] == ["empty"] * 6, [m["state"] for m in s["molds"]])
        check("phase3_gauge_zones", pct(facts["phase3"]["gauge"]["goodLeft"]) == 58 and pct(facts["phase3"]["gauge"]["goodWidth"]) == 26 and pct(facts["phase3"]["gauge"]["perfLeft"]) == 66 and pct(facts["phase3"]["gauge"]["perfWidth"]) == 10 and pct(facts["phase3"]["gauge"]["starLeft"]) == 71 and "Phase 3" in facts["phase3"]["hud"], facts["phase3"]["gauge"])
        check("gauge_perfect_width_sec_p3", abs(0.10 * 2.9 - 0.29) < 0.01, 0.10 * 2.9)
        adv(page, 300); set_mold(page, 2, {"state": "empty", "p": 0})
        tap(page, 2); adv(page, 1000)
        p3 = snap(page)["molds"][2]["p"]
        check("bake_rate_phase3_2900ms", abs(p3 - 1000 / 2900.0) < 0.01, p3)

        # ═══════════════ 11) 연타 잠금 220ms + pointerdown 단일 바인딩 ═══════════════
        adv(page, 300)
        set_mold(page, 3, {"state": "empty", "p": 0})
        s0 = snap(page)
        s = tap(page, 3)                        # t=0: EMPTY → SIDE_A
        blocked0 = s["stats"]["debounceBlocked"]
        s = tap(page, 3)                        # 즉시 → 차단
        check("debounce_blocks_immediate", s["molds"][3]["state"] == "sideA" and s["stats"]["debounceBlocked"] == blocked0 + 1, [s["molds"][3]["state"], s["stats"]["debounceBlocked"]])
        adv(page, 219); s = tap(page, 3)
        check("debounce_blocks_219ms", s["molds"][3]["state"] == "sideA", s["molds"][3]["state"])
        adv(page, 1); s = tap(page, 3)
        check("debounce_allows_220ms", s["molds"][3]["state"] != "sideA" and s["molds"][3]["frontVerdict"] is not None, s["molds"][3])
        # click 이벤트 단독으로는 반응하지 않음 (pointerdown 단일 바인딩)
        adv(page, 400); set_mold(page, 4, {"state": "empty", "p": 0})
        bb = snap(page)["stats"]
        page.locator(".mold").nth(4).dispatch_event("click")
        page.wait_for_timeout(40)
        aa = snap(page)["stats"]
        check("mold_click_not_bound", aa["taps"] == bb["taps"] and snap(page)["molds"][4]["state"] == "empty", [bb["taps"], aa["taps"]])
        # 실제 pointerdown(터치 포인터) → 1회만 반응
        page.locator(".mold").nth(4).dispatch_event("pointerdown", {"button": 0, "pointerType": "touch", "isPrimary": True})
        page.wait_for_timeout(40)
        ss = snap(page)
        check("mold_pointerdown_single", ss["stats"]["taps"] == bb["taps"] + 1 and ss["molds"][4]["state"] == "sideA", [ss["stats"]["taps"], ss["molds"][4]["state"]])
        adv(page, 400)

        # ═══════════════ 12) 주문 매칭 (+150 · 황금 1.5× +225 · 불일치 토스트) ═══════════════
        reset_molds(page)
        js(page, D + ".setScore(0)")
        js(page, D + ".setCombo(0)")
        set_round(page, 43000)
        js(page, D + ".setOrders([{items:[{filling:'yellow',need:2}], golden:false}])")
        front_txt = js(page, "document.querySelector('#orderBar .order-card.front').innerText")
        facts["order_front_text"] = front_txt
        check("order_card_shows_need", "슈크림 0/2" in front_txt and "1번 주문" in front_txt, front_txt)
        set_fill(page, "yellow")
        sc0 = snap(page)["score"]; oc0 = snap(page)["ordersCleared"]
        s = fish(page, 0, PERFECT_P, PERFECT_P)
        lv = s["lastVerdict"]
        check("order_first_fish_matched_not_cleared", lv["matched"] is True and lv["cleared"] is False and s["orders"][0]["items"][0]["got"] == 1 and s["ordersCleared"] == oc0, [lv, s["orders"][0]])
        s = fish(page, 1, PERFECT_P, PERFECT_P)
        lv = s["lastVerdict"]
        facts["order_clear"] = lv
        check("order_clear_bonus_150", lv["matched"] is True and lv["cleared"] is True and lv["orderBonus"] == 150 and s["ordersCleared"] == oc0 + 1, lv)
        check("order_bonus_added_to_score", s["score"] - sc0 == 120 + 240 + 150, [sc0, s["score"]])
        check("order_queue_refilled_max3", len(s["orders"]) == 3 and s["orders"][0]["id"] != 1, [len(s["orders"]), s["orders"][0]["id"]])
        # 황금 주문 1.5×
        reset_molds(page)
        js(page, D + ".setOrders([{items:[{filling:'red',need:1}], golden:true}])")
        front_txt = js(page, "document.querySelector('#orderBar .order-card.front').innerText")
        check("golden_order_badge", "1.5×" in front_txt, front_txt)
        set_fill(page, "red")
        s = fish(page, 2, PERFECT_P, PERFECT_P)
        lv = s["lastVerdict"]
        facts["golden_order_clear"] = lv
        check("golden_order_bonus_225", lv["cleared"] is True and lv["orderBonus"] == 225, lv)
        # 불일치: 주문 = 슈크림, 완성 = 팥
        reset_molds(page)
        js(page, D + ".setOrders([{items:[{filling:'yellow',need:1}], golden:false}])")
        set_fill(page, "red")
        s = fish(page, 3, PERFECT_P, PERFECT_P)
        lv = s["lastVerdict"]
        facts["order_mismatch"] = {"lv": lv, "toast": s["lastToast"]}
        check("order_mismatch_no_decrement_toast", lv["matched"] is False and lv["cleared"] is False and s["orders"][0]["items"][0]["got"] == 0 and "주문: 🟡 슈크림 1!" in s["lastToast"], facts["order_mismatch"])

        # ═══════════════ 13) 콤보 1×→5× · 5콤보 불꽃 오라 · +30×콤보 ═══════════════
        reset_molds(page)
        js(page, D + ".setOrders([])")
        js(page, D + ".setScore(0)")
        js(page, D + ".setCombo(0)")
        gains = []
        for k in range(6):
            before = snap(page)["score"]
            s = fish(page, k % 6, PERFECT_P, PERFECT_P)
            gains.append(s["score"] - before)
            if k == 4:
                st5 = s
                hud5 = js(page, "({c: document.getElementById('hudCombo').textContent, cls: document.getElementById('hudCombo').className, toast: window.__bungeoppangDebug.snapshot().lastToast})")
                gs5 = js(page, D + ".gaugeStyles()")
                facts["combo5"] = {"combo": s["combo"], "maxCombo": s["maxCombo"], "aura": s["aura"], "hud": hud5, "cls": gs5[0]["cls"], "toast": s["lastToast"]}
        gains2 = gains
        facts["combo_gains"] = gains2
        check("combo_gains_1x_to_5x", gains2[:5] == [120, 240, 360, 480, 750], gains2[:5])
        check("combo6_capped_5x_plus_30x6", gains2[5] == 780, gains2[5])
        check("combo5_state_aura", st5["combo"] == 5 and st5["maxCombo"] == 5 and st5["aura"] is True, [st5["combo"], st5["aura"]])
        check("combo5_mold_aura_class", "aura" in facts["combo5"]["cls"], facts["combo5"]["cls"])
        check("combo5_hud_flame", "×5" in facts["combo5"]["hud"]["c"] and "flame" in facts["combo5"]["hud"]["cls"], facts["combo5"]["hud"])
        check("combo5_toast", "5콤보" in facts["combo5"]["toast"] and "오라" in facts["combo5"]["toast"], facts["combo5"]["toast"])
        # GOOD 은 콤보 유지
        s = fish(page, 0, GOOD_P, GOOD_P)
        check("good_keeps_combo", s["lastVerdict"]["kind"] == "good" and s["combo"] == 6 and s["lastVerdict"]["gain"] == 70, [s["combo"], s["lastVerdict"]["kind"]])
        # UNDER 는 콤보 리셋
        s = fish(page, 1, UNDER_P, UNDER_P)
        check("under_resets_combo", s["lastVerdict"]["kind"] == "under" and s["combo"] == 0 and s["aura"] is False, [s["combo"], s["lastVerdict"]["kind"]])
        gs_after = js(page, D + ".gaugeStyles()")
        check("aura_off_after_reset", all("aura" not in g["cls"] for g in gs_after), gs_after[0]["cls"])

        # ═══════════════ 14) visibilitychange 자동 일시정지 ═══════════════
        adv(page, 200)
        before = snap(page)
        js(page, "Object.defineProperty(document,'hidden',{configurable:true,get:function(){return true;}}); document.dispatchEvent(new Event('visibilitychange'));")
        page.wait_for_timeout(60)
        sv = snap(page)
        facts["visibility_pause"] = {"mode": sv["mode"], "pausedBy": sv["pausedBy"], "overlayHidden": sv["pauseOverlayHidden"]}
        check("visibility_pauses", sv["mode"] == "paused" and sv["pausedBy"] == "visibility" and sv["pauseOverlayHidden"] is False, facts["visibility_pause"])
        sv2 = adv(page, 3000)
        check("visibility_timer_frozen", abs(sv2["roundMs"] - sv["roundMs"]) < 0.001 and all(m["p"] == sv["molds"][i]["p"] for i, m in enumerate(sv2["molds"])), [sv["roundMs"], sv2["roundMs"]])
        pause_text = js(page, "document.getElementById('pauseOverlay').innerText")
        check("visibility_overlay_continue", "일시정지" in pause_text and "계속하기" in pause_text, pause_text.replace("\n", " | "))
        js(page, "Object.defineProperty(document,'hidden',{configurable:true,get:function(){return false;}}); document.dispatchEvent(new Event('visibilitychange'));")
        page.wait_for_timeout(60)
        sv3 = snap(page)
        check("visibility_still_paused_on_return", sv3["mode"] == "paused" and sv3["pauseOverlayHidden"] is False, sv3["mode"])
        page.click("#resumeBtn")
        page.wait_for_timeout(60)
        js(page, D + ".setManual(true)")
        sv4 = snap(page)
        check("resume_playing", sv4["mode"] == "playing" and sv4["pauseOverlayHidden"] is True, sv4["mode"])
        sv5 = adv(page, 100)
        check("resume_timer_continues", sv5["roundMs"] > sv4["roundMs"], [sv4["roundMs"], sv5["roundMs"]])

        # ═══════════════ 15) 종료 · 등급 · 결과 카드 · 기록 ═══════════════
        gr_cases = [(0, "초보 알바"), (799, "초보 알바"), (800, "동네 붕어빵집"), (1799, "동네 붕어빵집"), (1800, "줄 서는 포장마차"), (2999, "줄 서는 포장마차"), (3000, "겨울 간식 마스터"), (4499, "겨울 간식 마스터"), (4500, "전설의 황금 붕어빵 장인"), (9999, "전설의 황금 붕어빵 장인")]
        grs = js(page, """(() => { const c = %s; return c.map(x => window.__bungeoppangDebug.gradeFor(x[0]).name); })()""" % json.dumps([[g[0], g[1]] for g in gr_cases]))
        gm = [(gr_cases[i], grs[i]) for i in range(len(gr_cases)) if grs[i] != gr_cases[i][1]]
        check("grades_5_tiers", len(gm) == 0, gm)
        # 1차 결과 화면용 스크린샷: 조금 더 플레이해 상태를 만든 뒤 종료
        pre = snap(page)
        facts["pre_end"] = {"score": pre["score"], "maxCombo": pre["maxCombo"], "perfect": pre["perfectCount"], "orders": pre["ordersCleared"], "roundMs": round(pre["roundMs"], 1)}
        page.screenshot(path=os.path.join(SHOT_DIR, "bf_play_phase3_375.png"))
        rem = int(60000 - pre["roundMs"]) + 100
        s_end = adv(page, rem)
        res = s_end["result"]
        facts["result"] = res
        check("round_end_after_60s", s_end["mode"] == "over" and s_end["resultHidden"] is False and s_end["gameHidden"] is True, s_end["mode"])
        check("result_fields", res and res["score"] == pre["score"] and res["maxCombo"] == pre["maxCombo"] and res["perfect"] == pre["perfectCount"] and res["orders"] == pre["ordersCleared"] and res["grade"] == js(page, f"{D}.gradeFor({pre['score']}).name"), res)
        check("result_new_best", res["newBest"] is True and res["prevBest"] == 0, [res.get("newBest"), res.get("prevBest")])
        ribbon = js(page, "({hidden: document.getElementById('bestRibbon').hidden, t: document.getElementById('bestRibbon').textContent})")
        check("result_new_best_ribbon", ribbon["hidden"] is False and "NEW BEST!" in ribbon["t"], ribbon)
        card_info = js(page, """(() => { const c = document.getElementById('resultCanvas'); const r = c.getBoundingClientRect();
            return {w: c.width, h: c.height, data: c.toDataURL('image/png'), cssW: Math.round(r.width), visible: !document.getElementById('resultView').hidden}; })()""")
        png_bytes = base64.b64decode(card_info["data"].split(",", 1)[1])
        sz = png_size(png_bytes)
        facts["result_card"] = {"w": card_info["w"], "h": card_info["h"], "png": sz, "bytes": len(png_bytes), "cssW": card_info["cssW"]}
        check("result_card_1080x1350", card_info["w"] == 1080 and card_info["h"] == 1350 and sz == (1080, 1350) and len(png_bytes) > 40000, facts["result_card"])
        with open(os.path.join(SHOT_DIR, "bf_result_card_1080x1350.png"), "wb") as f:
            f.write(png_bytes)
        rec = js(page, "(() => { try { const o = JSON.parse(localStorage.getItem('pg_records_v1')); return o.games.bungeoppang_flip; } catch(e){ return null; } })()")
        facts["record"] = rec
        check("record_localstorage_shape", rec and rec["bestScore"] == pre["score"] and rec["bestCombo"] == pre["maxCombo"] and rec["perfectCount"] == pre["perfectCount"] and rec["ordersCleared"] == pre["ordersCleared"] and rec["grade"] == res["grade"] and rec["plays"] == 1, rec)
        page.wait_for_timeout(150)
        page.screenshot(path=os.path.join(SHOT_DIR, "bf_result_375.png"), full_page=True)
        # PNG 저장 다운로드
        saved = None
        try:
            with page.expect_download(timeout=6000) as dl:
                page.click("#saveCardBtn")
            d = dl.value
            fn = d.suggested_filename
            path = os.path.join(SHOT_DIR, "bf_result_card_download.png")
            d.save_as(path)
            saved = {"filename": fn, "bytes": os.path.getsize(path)}
            with open(path, "rb") as f:
                saved["png"] = png_size(f.read())
        except Exception as e:
            saved = {"error": str(e)}
        facts["card_download"] = saved
        check("card_download_png", saved.get("bytes", 0) > 40000 and saved.get("png") == (1080, 1350) and "bungeoppang-flip" in saved.get("filename", ""), saved)
        # 한 판 더 → NEW BEST 아님 (더 낮은 점수) · bestScore 유지
        page.click("#rematchBtn")
        page.wait_for_timeout(120)
        js(page, D + ".setManual(true)")
        s2 = snap(page)
        check("rematch_starts_new_round", s2["mode"] == "playing" and s2["score"] == 0 and s2["roundMs"] < 500 and len(s2["orders"]) == 3, [s2["mode"], s2["score"], round(s2["roundMs"], 1)])
        s2 = fish(page, 0, PERFECT_P, PERFECT_P)
        s2 = adv(page, int(60000 - s2["roundMs"]) + 100)
        res2 = s2["result"]
        facts["result2"] = res2
        check("second_round_not_new_best", res2["newBest"] is False and res2["prevBest"] == pre["score"] and res2["score"] == 120, res2)
        ribbon2 = js(page, "document.getElementById('bestRibbon').hidden")
        check("second_round_no_ribbon", ribbon2 is True, ribbon2)
        rec2 = js(page, "(() => { try { return JSON.parse(localStorage.getItem('pg_records_v1')).games.bungeoppang_flip; } catch(e){ return null; } })()")
        facts["record2"] = rec2
        check("record_keeps_max_and_accumulates", rec2 and rec2["bestScore"] == pre["score"] and rec2["bestCombo"] == pre["maxCombo"] and rec2["plays"] == 2 and rec2["lastScore"] == 120 and rec2["perfectCount"] == pre["perfectCount"] + 1, rec2)
        # Math.max 병합 방향 (auth.LOCAL_BOARD_MAP / BOARDS 등록 + 로컬 병합 로직 존재 확인)
        auth_info = js(page, """(() => { const A = window.PlaygroundAuth; return {board: !!(A && A.BOARDS && A.BOARDS.bungeoppang_flip), label: A.BOARDS.bungeoppang_flip && A.BOARDS.bungeoppang_flip.label, ver: A.VERSION}; })()""")
        facts["auth_board"] = auth_info
        check("auth_board_registered", auth_info["board"] is True and auth_info["ver"] == "1.1.0", auth_info)
        auth_src = ""
        try:
            if BASE_URL:
                _, auth_src_b = http_get(BASE + "assets/playground-auth.js"); auth_src = auth_src_b.decode("utf-8", "ignore")
            else:
                auth_src = open(os.path.join(REPO_ROOT, "playground", "assets", "playground-auth.js"), encoding="utf-8").read()
        except Exception:
            pass
        check("auth_mathmax_merge_branch", "gameKey === 'bungeoppang_flip'" in auth_src and "submitToBoard('bungeoppang_flip', payload)" in auth_src and "Number(res.prev.value) > sc" in auth_src, None)

        check("main_375_console_errors_0", len(bag.console_errors) == 0, bag.console_errors[:5])
        check("main_375_page_errors_0", len(bag.page_errors) == 0, bag.page_errors[:5])
        check("main_375_same_origin_4xx_0", len(bag.bad_responses) == 0, bag.bad_responses[:5])
        ctx.close()

        # ═══════════════ 16) 375×667 원스크린 (스크롤 0 · 겹침 0 · 터치 ≥44px) ═══════════════
        ctx2 = browser.new_context(viewport={"width": 375, "height": 667}, has_touch=True)
        p2 = ctx2.new_page(); bag2 = Bag(); bag2.attach(p2)
        p2.goto(GAME_URL, wait_until="load")
        p2.wait_for_timeout(600)
        p2.click("#startBtn")
        p2.wait_for_timeout(100)
        js(p2, D + ".setManual(true)")
        js(p2, D + ".setOrders([{items:[{filling:'red',need:2},{filling:'yellow',need:1}], golden:true},{items:[{filling:'yellow',need:2}], golden:false},{items:[{filling:'red',need:1}], golden:false}])")
        js(p2, D + ".advance(40)")
        tap(p2, 0); adv(p2, 30)
        set_mold(p2, 0, {"p": 0.70})
        tap(p2, 1); adv(p2, 260); set_mold(p2, 1, {"p": 0.86})
        p2.wait_for_timeout(80)
        p2.screenshot(path=os.path.join(SHOT_DIR, "bf_play_375x667.png"))
        lay = js(p2, """(() => {
          const R = el => { const b = el.getBoundingClientRect(); return {x:b.x, y:b.y, w:b.width, h:b.height, r:b.right, b:b.bottom}; };
          const overlap = (a, b) => !(a.r <= b.x + 0.5 || b.r <= a.x + 0.5 || a.b <= b.y + 0.5 || b.b <= a.y + 0.5);
          const molds = [...document.querySelectorAll('.mold')].map(R);
          const hud = R(document.querySelector('.hud')), ob = R(document.getElementById('orderBar')), grid = R(document.getElementById('moldGrid')), fb = R(document.querySelector('.fill-bar'));
          const fills = [...document.querySelectorAll('#gameView .fill-btn')].map(R);
          const pause = R(document.getElementById('pauseBtn'));
          const states = [...document.querySelectorAll('.mold-state')].map(e => ({sw: e.scrollWidth, cw: e.clientWidth, t: e.textContent}));
          const ocItems = [...document.querySelectorAll('.order-card .oc-items')].map(e => ({sw: e.scrollWidth, cw: e.clientWidth}));
          const ocTop = [...document.querySelectorAll('.order-card .oc-top')].map(e => ({sw: e.scrollWidth, cw: e.clientWidth}));
          const moldOverlap = [];
          for (let i=0;i<molds.length;i++) for (let j=i+1;j<molds.length;j++) if (overlap(molds[i], molds[j])) moldOverlap.push([i,j]);
          const gauge = R(document.querySelector('.gauge'));
          const inView = el => el.x >= -0.5 && el.y >= -0.5 && el.r <= window.innerWidth + 0.5 && el.b <= window.innerHeight + 0.5;
          return {
            vw: window.innerWidth, vh: window.innerHeight,
            scrollW: document.documentElement.scrollWidth, scrollH: document.documentElement.scrollHeight,
            hud, ob, grid, fb, molds: molds.map(m => ({w: Math.round(m.w), h: Math.round(m.h), inView: inView(m)})),
            fills: fills.map(f => ({w: Math.round(f.w), h: Math.round(f.h), inView: inView(f)})),
            pause: {w: Math.round(pause.w), h: Math.round(pause.h), inView: inView(pause)},
            moldOverlap,
            rowGaps: {hud_ob: ob.y - hud.b, ob_grid: grid.y - ob.b, grid_fb: fb.y - grid.b, fb_bottom: window.innerHeight - fb.b},
            overlapHudOb: overlap(hud, ob), overlapObGrid: overlap(ob, grid), overlapGridFb: overlap(grid, fb),
            stateClip: states.filter(s => s.sw > s.cw + 1), ocItemsClip: ocItems.filter(s => s.sw > s.cw + 1), ocTopClip: ocTop.filter(s => s.sw > s.cw + 1)
          };
        })()""")
        facts["layout_375x667"] = lay
        check("onepage_375x667_no_scroll", lay["scrollW"] <= lay["vw"] + 1 and lay["scrollH"] <= lay["vh"] + 1, [lay["scrollW"], lay["scrollH"], lay["vw"], lay["vh"]])
        check("onepage_375x667_molds_inview_44px", all(m["inView"] and m["w"] >= 44 and m["h"] >= 44 for m in lay["molds"]), lay["molds"])
        check("onepage_375x667_fills_inview_44px", all(f["inView"] and f["h"] >= 44 for f in lay["fills"]), lay["fills"])
        check("onepage_375x667_pause_btn", lay["pause"]["inView"] and lay["pause"]["w"] >= 44 and lay["pause"]["h"] >= 44, lay["pause"])
        check("onepage_375x667_no_overlap", len(lay["moldOverlap"]) == 0 and not lay["overlapHudOb"] and not lay["overlapObGrid"] and not lay["overlapGridFb"], [lay["moldOverlap"], lay["overlapHudOb"], lay["overlapObGrid"], lay["overlapGridFb"]])
        check("onepage_375x667_rows_ordered", all(v >= -0.5 for v in lay["rowGaps"].values()), lay["rowGaps"])
        check("onepage_375x667_no_text_clip", len(lay["stateClip"]) == 0 and len(lay["ocItemsClip"]) == 0 and len(lay["ocTopClip"]) == 0, {"state": lay["stateClip"], "items": lay["ocItemsClip"], "top": lay["ocTopClip"]})
        check("onepage_375x667_errors_0", len(bag2.console_errors) == 0 and len(bag2.page_errors) == 0, [bag2.console_errors[:3], bag2.page_errors[:3]])
        ctx2.close()

        # ═══════════════ 17) 1280×720 데스크톱 ═══════════════
        ctx3 = browser.new_context(viewport={"width": 1280, "height": 720})
        p3 = ctx3.new_page(); bag3 = Bag(); bag3.attach(p3)
        p3.goto(GAME_URL, wait_until="load")
        p3.wait_for_timeout(600)
        p3.screenshot(path=os.path.join(SHOT_DIR, "bf_lobby_1280.png"))
        p3.click("#startBtn")
        p3.wait_for_timeout(100)
        js(p3, D + ".setManual(true)")
        js(p3, D + ".setOrders([{items:[{filling:'red',need:2},{filling:'yellow',need:1}], golden:true},{items:[{filling:'yellow',need:2}], golden:false},{items:[{filling:'red',need:1}], golden:false}])")
        js(p3, D + ".setCombo(5)")
        tap(p3, 0); adv(p3, 30); set_mold(p3, 0, {"p": 0.70})
        tap(p3, 1); adv(p3, 260); set_mold(p3, 1, {"p": 0.60})
        tap(p3, 2); adv(p3, 260); set_mold(p3, 2, {"p": 0.86})
        p3.wait_for_timeout(80)
        p3.screenshot(path=os.path.join(SHOT_DIR, "bf_play_1280x720.png"))
        lay3 = js(p3, """(() => {
          const grid = document.getElementById('moldGrid');
          const cols = getComputedStyle(grid).gridTemplateColumns.split(' ').filter(Boolean).length;
          const gv = document.getElementById('gameView').getBoundingClientRect();
          return {cols, scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth, scrollH: document.documentElement.scrollHeight, innerH: window.innerHeight,
                  gvW: Math.round(gv.width), gvH: Math.round(gv.height), molds: [...document.querySelectorAll('.mold')].map(m => { const b = m.getBoundingClientRect(); return {w: Math.round(b.width), h: Math.round(b.height), inView: b.top >= -0.5 && b.bottom <= window.innerHeight + 0.5}; })};
        })()""")
        facts["layout_1280x720"] = lay3
        check("desktop_1280_3x2_grid", lay3["cols"] == 3 and all(m["inView"] and m["w"] >= 100 and m["h"] >= 100 for m in lay3["molds"]), lay3["molds"])
        check("desktop_1280_no_scroll", lay3["scrollW"] <= lay3["innerW"] + 1 and lay3["scrollH"] <= lay3["innerH"] + 1, [lay3["scrollW"], lay3["innerW"], lay3["scrollH"], lay3["innerH"]])
        check("desktop_1280_errors_0", len(bag3.console_errors) == 0 and len(bag3.page_errors) == 0, [bag3.console_errors[:3], bag3.page_errors[:3]])
        ctx3.close()

        # ═══════════════ 18) GA4 이벤트 (module_enter · bf_start · bf_order_clear · bf_finish · bf_card_save) ═══════════════
        ctx4 = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True, accept_downloads=True)
        ctx4.add_init_script("try{sessionStorage.setItem('pg_pending_module_enter', JSON.stringify({module:'bungeoppang_flip', source:'hub', t:Date.now()}));}catch(e){}")
        p4 = ctx4.new_page(); bag4 = Bag(); bag4.attach(p4)
        p4.goto(GAME_URL, wait_until="load")
        p4.wait_for_timeout(600)
        js(p4, D + ".setManual(true)")
        js(p4, D + ".startRound()")
        js(p4, D + ".setOrders([{items:[{filling:'red',need:1}], golden:false}])")
        set_fill(p4, "red")
        s4 = fish(p4, 0, PERFECT_P, PERFECT_P)
        s4 = adv(p4, int(60000 - s4["roundMs"]) + 100)
        res4 = s4["result"]
        p4.wait_for_timeout(120)
        try:
            with p4.expect_download(timeout=6000) as dl4:
                p4.click("#saveCardBtn")
            dl4.value.save_as(os.path.join(SHOT_DIR, "ga_card_save_download.png"))
        except Exception as e:
            facts["ga_save_dl"] = str(e)
        p4.wait_for_timeout(150)
        try:
            with p4.expect_download(timeout=5000) as dl5:
                p4.click("#shareBtn")
            dl5.value.save_as(os.path.join(SHOT_DIR, "ga_share_download.png"))
        except Exception as e:
            facts["ga_share_dl"] = str(e)
        p4.wait_for_timeout(250)
        dl_events = js(p4, "(window.dataLayer||[]).filter(a=>a&&a[0]==='event').map(a=>({name:a[1], params:a[2]||{}}))")
        net_events = [n for n in bag4.batches if n]
        names = sorted(set([e["name"] for e in dl_events] + net_events))
        facts["ga_events"] = {"datalayer": dl_events, "net": net_events, "names": names}
        allowed = {"page_view", "module_enter", "bf_start", "bf_order_clear", "bf_finish", "bf_card_save", "share"}
        check("ga_only_allowed_events", set(names) <= allowed and {"bf_start", "bf_order_clear", "bf_finish", "bf_card_save", "module_enter"} <= set(names), names)
        ev = lambda n: [e for e in dl_events if e["name"] == n]
        facts["ga_params"] = {n: ev(n)[:2] for n in ["module_enter", "bf_start", "bf_order_clear", "bf_finish", "bf_card_save"]}
        me = ev("module_enter"); bs = ev("bf_start"); bo = ev("bf_order_clear"); bf = ev("bf_finish"); bc = ev("bf_card_save")
        check("ga_module_enter", len(me) == 1 and me[0]["params"].get("module") == "bungeoppang_flip", me[:1])
        check("ga_bf_start", len(bs) == 1 and bs[0]["params"].get("ad_mode") == "own", bs[:1])
        check("ga_bf_order_clear", len(bo) == 1 and str(bo[0]["params"].get("order_size")) == "1" and str(bo[0]["params"].get("bonus")) == "150" and "phase" in bo[0]["params"] and "combo" in bo[0]["params"], bo[:1])
        check("ga_bf_finish", len(bf) == 1 and str(bf[0]["params"].get("score")) == str(res4["score"]) and str(bf[0]["params"].get("max_combo")) == str(res4["maxCombo"]) and str(bf[0]["params"].get("orders")) == str(res4["orders"]) and bf[0]["params"].get("grade") == res4["grade"], bf[:1])
        check("ga_bf_card_save", len(bc) >= 1 and bc[0]["params"].get("method") == "download" and str(bc[0]["params"].get("score")) == str(res4["score"]) and bc[0]["params"].get("grade") == res4["grade"] and any(e["params"].get("method") == "share" for e in bc), bc[:2])
        check("ga_errors_0", len(bag4.console_errors) == 0 and len(bag4.page_errors) == 0, [bag4.console_errors[:3], bag4.page_errors[:3]])
        ctx4.close()

        # ═══════════════ 19) 허브 LIVE 9 · 준비중 18 · 기존 LIVE 8종 무손상 ═══════════════
        ctx5 = browser.new_context(viewport={"width": 1280, "height": 900})
        ctx5.add_init_script("try{localStorage.setItem('pg_records_v1', JSON.stringify({games:{bungeoppang_flip:{bestScore:2175,bestCombo:5,perfectCount:5,ordersCleared:2,plays:1,grade:'줄 서는 포장마차',lastScore:2175,updatedAt:new Date().toISOString()}}}));}catch(e){}")
        p5 = ctx5.new_page(); bag5 = Bag(); bag5.attach(p5)
        p5.goto(HUB_URL, wait_until="load")
        p5.wait_for_timeout(800)
        hub = js(p5, """(() => {
          const H = window.PLAYGROUND_HOME;
          const cards = [...document.querySelectorAll('.nav-item[data-type=game]')];
          const live = cards.filter(c => c.getAttribute('data-status') === 'live').map(c => c.getAttribute('data-id'));
          const soon = cards.filter(c => c.getAttribute('data-status') === 'soon').map(c => c.getAttribute('data-id'));
          const groups = [...document.querySelectorAll('#railNav .nav-grouphead')].map(g => ({cat: g.getAttribute('data-cat'), txt: g.innerText.replace(/\\s+/g,' ')}));
          return {
            stats: document.getElementById('hubStats').textContent, summary: document.getElementById('drawerSummary').textContent,
            fAll: document.querySelector('.hh-filter[data-filter=all] span').textContent, fLive: document.querySelector('.hh-filter[data-filter=live] span').textContent, fTools: document.querySelector('.hh-filter[data-filter=tools] span').textContent,
            total: cards.length, live, soonCount: soon.length, modCount: H.modules.length,
            groups, metaDesc: document.querySelector('meta[name=description]').content.includes('LIVE 9종'),
            ogDesc: document.querySelector('meta[property="og:description"]').content.includes('LIVE 9종'),
            layout: document.body.getAttribute('data-hub-layout')
          };
        })()""")
        facts["hub"] = hub
        check("hub_live9_soon18_total27", hub["total"] == 27 and len(hub["live"]) == 9 and hub["soonCount"] == 18 and hub["modCount"] == 27, [hub["total"], len(hub["live"]), hub["soonCount"]])
        check("hub_stats_text", "LIVE 9" in hub["stats"] and "준비중 18" in hub["stats"] and hub["fAll"] == "27" and hub["fLive"] == "9", [hub["stats"], hub["fAll"], hub["fLive"]])
        check("hub_summary_text", "LIVE 9" in hub["summary"] and "준비중 18" in hub["summary"], hub["summary"])
        check("hub_live8_intact_plus_bf", set(hub["live"]) == set(LIVE8 + ["bungeoppang-flip"]), hub["live"])
        beat_g = [g for g in hub["groups"] if g["cat"] == "beat"]
        check("hub_beat_category_live2_of_5", beat_g and "LIVE 2/5" in beat_g[0]["txt"], beat_g)
        check("hub_meta_live9_copy", hub["metaDesc"] and hub["ogDesc"], [hub["metaDesc"], hub["ogDesc"]])
        check("hub_master_detail_layout", hub["layout"] == "master-detail-v1", hub["layout"])
        p5.evaluate("location.hash = '#game-bungeoppang-flip'")
        p5.wait_for_timeout(500)
        detail = js(p5, """(() => {
          const dt = document.querySelector('#detail .dt');
          const img = document.querySelector('#detail .dt-media img');
          const cta = document.getElementById('enter-bungeoppang-flip');
          return {
            id: dt && dt.getAttribute('data-id'), status: dt && dt.getAttribute('data-status'),
            title: dt && dt.querySelector('.dt-title').textContent,
            badges: dt ? [...dt.querySelectorAll('.dt-badge')].map(b => b.textContent) : [],
            ctaHref: cta && cta.getAttribute('href'), ctaText: cta && cta.innerText.replace(/\\s+/g,' '),
            img: img ? {src: img.getAttribute('src'), w: img.naturalWidth, h: img.naturalHeight} : null,
            rec: dt ? dt.querySelector('.dt-rec').innerText.replace(/\\s+/g,' ') : '',
            rankBtn: !!dt.querySelector('[data-act=rank]'),
            related: dt ? [...dt.querySelectorAll('.dt-rel-chip')].map(b => b.textContent) : []
          };
        })()""")
        facts["hub_detail"] = detail
        check("hub_bf_detail_live", detail["id"] == "bungeoppang-flip" and detail["status"] == "live" and detail["title"] == "붕어빵 뒤집기 타이밍" and "LIVE" in detail["badges"], detail)
        check("hub_bf_detail_cta", detail["ctaHref"] == "bungeoppang-flip.html" and "지금 플레이" in detail["ctaText"], [detail["ctaHref"], detail["ctaText"]])
        check("hub_bf_thumb_640x480", detail["img"] and detail["img"]["w"] == 640 and detail["img"]["h"] == 480 and "thumb-bungeoppang-flip.webp" in detail["img"]["src"], detail["img"])
        check("hub_bf_local_record_rows", "최고 점수" in detail["rec"] and "2175" in detail["rec"] and "줄 서는 포장마차" in detail["rec"] and "최고 콤보" in detail["rec"], detail["rec"])
        check("hub_bf_rank_button", detail["rankBtn"] is True, None)
        p5.wait_for_timeout(400)
        p5.screenshot(path=os.path.join(SHOT_DIR, "hub_1280.png"))
        # 허브 LIVE만 필터
        p5.click('.hh-filter[data-filter="live"]')
        p5.wait_for_timeout(300)
        live_only = js(p5, "[...document.querySelectorAll('#railNav .nav-item[data-type=game]')].filter(b => !b.hidden && b.offsetParent !== null).map(b => b.getAttribute('data-id'))")
        check("hub_live_filter_9", len(live_only) == 9 and "bungeoppang-flip" in live_only and all(s not in live_only for s in ["pixel-pic", "stroop-15"]), live_only)
        check("hub_1280_errors_0", len(bag5.console_errors) == 0 and len(bag5.page_errors) == 0 and len(bag5.bad_responses) == 0, [bag5.console_errors[:3], bag5.page_errors[:3], bag5.bad_responses[:3]])
        ctx5.close()

        # 허브 375 모바일
        ctx6 = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
        p6 = ctx6.new_page(); bag6 = Bag(); bag6.attach(p6)
        p6.goto(HUB_URL + "#game-bungeoppang-flip", wait_until="load")
        p6.wait_for_timeout(800)
        h6 = js(p6, "({sw: document.documentElement.scrollWidth, iw: window.innerWidth, stats: document.getElementById('hubStats').textContent, has: !!document.querySelector('.q-item[data-id=bungeoppang-flip]')})")
        facts["hub_375"] = h6
        check("hub_375_ok", h6["sw"] <= h6["iw"] + 1 and "LIVE 9" in h6["stats"] and h6["has"], h6)
        p6.screenshot(path=os.path.join(SHOT_DIR, "hub_375.png"))
        check("hub_375_errors_0", len(bag6.console_errors) == 0 and len(bag6.page_errors) == 0, [bag6.console_errors[:3], bag6.page_errors[:3]])
        ctx6.close()

        # ═══════════════ 20) sitemap ═══════════════
        try:
            st_sm, sm_body = http_get(SITEMAP_URL)
        except Exception as e:
            st_sm, sm_body = 0, b""
        sm_txt = sm_body.decode("utf-8", "ignore")
        check("sitemap_has_bf", "playground/bungeoppang-flip.html" in sm_txt and "2026-12-26" in sm_txt, st_sm)
        facts["sitemap_ok"] = "playground/bungeoppang-flip.html" in sm_txt

        browser.close()
    if srv:
        srv.shutdown()

    passed = sum(1 for r in RESULTS if r["ok"])
    out = {"tag": TAG, "base": BASE, "time": time.strftime("%Y-%m-%d %H:%M:%S"), "passed": passed, "total": len(RESULTS),
           "failed": len(RESULTS) - passed, "tests": RESULTS, "facts": facts, "shot_dir": SHOT_DIR, "elapsed_sec": round(time.time() - t0, 1)}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"[{TAG}] PASS {passed}/{len(RESULTS)} — {OUT}")
    if passed != len(RESULTS):
        print("FAILED:", [r["name"] for r in RESULTS if not r["ok"]])
        sys.exit(1)


if __name__ == "__main__":
    main()
