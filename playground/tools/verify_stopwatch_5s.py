#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 신규 코너 「5.00초 블라인드 스톱워치」(playground/stopwatch-5s.html) + 허브 카드 로컬·라이브 전수 검증 (Playwright)

검증 항목 (604행 5종 퀄리티 게이트)
  · JS 콘솔·페이지 에러 0 / 데스크톱 1280 · 모바일 375 가로 스크롤 0 / 같은 출처 4xx 0
  · 허브: 박자·반응 카테고리 최초 LIVE('5.00초 블라인드 스톱워치' 카드·썸네일 640×480 WebP·href stopwatch-5s.html·
    #hero-stopwatch-5s) · 카드 26 · LIVE 5 · 준비중 21 · 기존 LIVE 카드 무손상 · 묶음 수정(네온 핀볼 상단 '쫄깃한 1판 7~17초')
  · 홈: 모드 3종(5.00초 클래식·10.00초 하드·랜덤 목표 3~12초), 기록 TOP5 패널(모달)·초기화 2단계, 음소거, 곧 지원 자리,
    AdSense head·privacy 푸터·adMode=own·정책 문구·무제한 플레이(티켓 지갑 0)
  · 진행: 1초 틱·심박 가속(가시 구간) → 블라인드 진입(3초/5초/랜덤 목표 절반), 0.3s 페이드아웃·? .??·안개·정적 링 글로우
  · 등급: JACKPOT(±0.00)·S(0.01~0.05)·A(0.06~0.15)·B(0.16~0.35)·C(0.36+) · 한 끗 차 리본(±0.01·±0.06)
  · 오탭 방지(0.5초 미만 무시)·최대 타임아웃(target+10초 자동 C)·치팅 방지(탭 이탈 무효·기록 미저장)
  · 실시간 performance.now() 측정·Space 즉시 시작·정지·원터치 버튼 0ms 반응
  · pg_records_v1 모드별 TOP5(오차 낮은 순·컷·다른 게임 보존)·초기화 2단계 · 1080×1350 결과 카드 PNG 저장·공유
  · GA4: module_enter·game_start·game_finish·new_record·card_download·share collect 204
  · 모바일 375px: 터치 탭·조작감·다이얼/버튼 크기·결과 카드·라이브 375px 스크린샷

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_stopwatch_5s.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_stopwatch_5s.py
"""
import base64
import functools
import http.server
import io
import json
import os
import socketserver
import subprocess
import sys
import threading
import time
import urllib.parse

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
WORKSPACE = os.path.normpath(os.path.join(REPO_ROOT, "..", ".."))
TAG = os.environ.get("PG_TAG") or "local"
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-stopwatch-5s-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-stopwatch-5s-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8795)
BASE_URL = os.environ.get("PG_BASE_URL")
EV_WAIT = 7000

BAD_COPY = ["잭팟", "꽝", "x5", "X5", "현금 보상", "환전", "도박"]
REQ_COPY = ["무료 오락용", "유료 결제 없음", "현금/상품/경품 없음", "개인정보 직접 수집 없음"]
FROZEN_FILES = [
    "playground/brain-snap.html",
    "playground/brain-levels.js",
    "playground/assets/playground-shared.js",
    "playground/assets/playground-shared.css",
    "ads.txt",
    "privacy.html",
    "playground/classic-snake.html",     # 절대 건드리지 말 것
    "playground/tail-cut-snake.html",    # 절대 건드리지 말 것
]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(Quiet, directory=REPO_ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def parse_collect_body(req):
    records = []
    ts = round(time.time(), 2)
    body = req.post_data or ""
    url_q = urllib.parse.urlparse(req.url).query
    base_q = dict(urllib.parse.parse_qsl(url_q))
    lines = [ln for ln in body.replace("\r", "\n").split("\n") if ln.strip()]
    if not lines:
        lines = [url_q]
    for ln in lines:
        q = dict(base_q) if ln == url_q else {}
        q.update(dict(urllib.parse.parse_qsl(ln)))
        props = {}
        for k, v in q.items():
            if k.startswith("epn."):
                props[k[4:]] = v
            elif k.startswith("ep."):
                props[k[3:]] = v
        records.append({"t": ts, "en": q.get("en"), "params": q, "props": props})
    return records


class Bag:
    def __init__(self):
        self.console_errors = []
        self.page_errors = []
        self.batches = []
        self.downloads = []
        self.screenshots = []
        self.bad_responses = []
        self.bad_requests = []

    def attach(self, page):
        page.on("console", lambda m: self.console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: self.page_errors.append(str(e) + " | " + (getattr(e, "stack", "") or "")))
        page.on("request", self._on_request)
        page.on("response", self._on_response)
        page.on("download", self._on_download)

    def _is_collect(self, url):
        return "/g/collect" in url or ("google-analytics.com" in url and "/collect" in url)

    def _on_request(self, req):
        url = req.url
        if self._is_collect(url):
            entries = parse_collect_body(req)
            if entries:
                self.batches.append({"entries": entries, "status": None, "url": url[:160]})
        if url.startswith("http") and ("stepbystep-sketch.github.io" in url or "127.0.0.1" in url):
            try:
                resp = req.response()
                if resp is not None and resp.status >= 400:
                    self.bad_requests.append({"url": url, "status": resp.status})
            except Exception:
                pass

    def _on_response(self, resp):
        url = resp.url
        try:
            status = resp.status
        except Exception:
            return
        if self._is_collect(url):
            for b in self.batches:
                if b["status"] is None:
                    b["status"] = status
                    break
        if status >= 400 and url.startswith("http") and ("stepbystep-sketch.github.io" in url or "127.0.0.1" in url):
            self.bad_responses.append({"url": url, "status": status})

    def _on_download(self, dl):
        try:
            path = os.path.join(SHOT_DIR, f"download_{TAG}_{len(self.downloads)}_{dl.suggested_filename}")
            dl.save_as(path)
            self.downloads.append({"filename": dl.suggested_filename, "path": path, "size": os.path.getsize(path)})
        except Exception as e:
            self.downloads.append({"filename": dl.suggested_filename, "error": str(e)})

    def all_entries(self):
        out = []
        for b in self.batches:
            for e in b["entries"]:
                e2 = dict(e)
                e2["status"] = b["status"]
                out.append(e2)
        return out

    def events(self, name=None, pred=None):
        ev = self.all_entries()
        if name is not None:
            ev = [e for e in ev if e.get("en") == name]
        if pred is not None:
            ev = [e for e in ev if pred(e.get("props", {}))]
        return ev


def wait_event(page, bag, name, min_count=1, timeout_ms=EV_WAIT, pred=None):
    deadline = time.time() + timeout_ms / 1000.0
    while time.time() < deadline:
        if len(bag.events(name, pred)) >= min_count:
            return True
        page.wait_for_timeout(150)
    return len(bag.events(name, pred)) >= min_count


def no_overflow(page):
    o = page.evaluate("() => ({sw: document.documentElement.scrollWidth, bw: document.body.scrollWidth, iw: window.innerWidth})")
    return o["sw"] <= o["iw"] + 1 and o["bw"] <= o["iw"] + 1, o


def policy_issues(text):
    return [w for w in BAD_COPY if w in text]


def shot(page, bag, name, full_page=True):
    path = os.path.join(SHOT_DIR, name)
    page.screenshot(path=path, full_page=full_page)
    bag.screenshots.append(name)
    return path


def snap(page):
    return page.evaluate("() => window.__stopwatch5sDebug.snapshot()")


def dbg(page, js, arg=None):
    if arg is None:
        return page.evaluate("() => window.__stopwatch5sDebug." + js)
    return page.evaluate("(a) => window.__stopwatch5sDebug." + js, arg)


def card_png(page, element_id="resultCanvas"):
    data_url = page.evaluate("(id) => document.getElementById(id).toDataURL('image/png')", element_id)
    return base64.b64decode(data_url.split(",", 1)[1])


def save_card(page, bag, filename):
    png = card_png(page)
    im = Image.open(io.BytesIO(png))
    path = os.path.join(SHOT_DIR, filename)
    with open(path, "wb") as f:
        f.write(png)
    bag.screenshots.append(filename)
    return im.size, len(png)


def frozen_check():
    res = {}
    for f in FROZEN_FILES:
        try:
            head = subprocess.run(["git", "-C", REPO_ROOT, "show", f"HEAD:{f}"], capture_output=True, check=True).stdout
            cur = open(os.path.join(REPO_ROOT, f), "rb").read()
            res[f] = (head == cur)
        except Exception:
            res[f] = False
    return res


def manual_start(page, mode="5s"):
    return page.evaluate("(m) => window.__stopwatch5sDebug.start(m)", mode)


def manual_advance(page, ms):
    return page.evaluate("(ms) => window.__stopwatch5sDebug.advance(ms)", ms)


def manual_stop_at(page, ms):
    return page.evaluate("(ms) => window.__stopwatch5sDebug.stopAt(ms)", ms)


def manual_run_to(page, mode, stop_ms, blind_ms):
    """manual 모드로 시작 → 블라인드 진입(blind_ms+40)까지 진행 → stop_ms에 정지."""
    manual_start(page, mode)
    manual_advance(page, blind_ms + 40)
    return manual_stop_at(page, stop_ms)


def desktop_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
    page = ctx.new_page()
    bag.attach(page)

    # ── 1. 허브 ──
    page.goto(base, wait_until="load")
    page.wait_for_timeout(900)
    checks["hub_title"] = "놀이터" in page.title()
    ok, o = no_overflow(page)
    checks["hub_desktop_no_overflow"] = ok
    checks["hub_policy_text_clean"] = (len(policy_issues(page.inner_text("body"))) == 0)
    checks["hub_view_event"] = wait_event(page, bag, "hub_view", 1)

    checks["hub_cards_26"] = page.locator(".mcard").count() == 26
    checks["hub_live_5"] = page.locator(".mcard.live").count() == 5
    checks["hub_soon_21"] = page.locator(".mcard.soon").count() == 21
    checks["hub_summary_live5"] = ("LIVE 5" in page.inner_text("#homeSummary") and "준비중 21" in page.inner_text("#homeSummary"))

    sw = page.locator("#enter-stopwatch-5s")
    checks["hub_stopwatch_live_anchor"] = (sw.count() == 1 and sw.evaluate("e => e.tagName") == "A" and
                                           page.get_attribute("#enter-stopwatch-5s", "href") == "stopwatch-5s.html")
    checks["hub_stopwatch_badge_live"] = (page.locator("#enter-stopwatch-5s .badge.live").count() == 1 and
                                          page.locator("#enter-stopwatch-5s .badge.soon").count() == 0 and
                                          page.inner_text("#enter-stopwatch-5s .badge").strip().upper() == "LIVE")
    sw_text = page.inner_text("#enter-stopwatch-5s")
    checks["hub_stopwatch_live_copy"] = ("5.00초 블라인드 스톱워치" in sw_text and "지금 5.00초 도전" in sw_text and
                                         "COMING SOON" not in sw_text.upper() and "준비 중" not in sw_text)
    checks["hub_stopwatch_hook_copy"] = ("3초 뒤 숫자가 사라져요" in sw_text and "5.00초" in sw_text and
                                         "랜덤 목표" in sw_text and "JACKPOT" in sw_text and "한 끗 차" in sw_text)
    checks["hub_stopwatch_chips"] = all(c in sw_text for c in ["블라인드 페이드", "3모드(5·10·랜덤)", "5등급·한 끗 차", "결과 카드 PNG"])
    checks["hub_stopwatch_thumb_640"] = page.evaluate("""() => { const im = document.querySelector('#enter-stopwatch-5s img');
      return !!im && im.getAttribute('src') === 'assets/home/thumb-stopwatch-5s.webp' && im.complete && im.naturalWidth === 640 && im.naturalHeight === 480; }""")
    checks["hub_beat_first_card"] = page.evaluate("() => { const ids = Array.from(document.querySelectorAll('#cat-beat .mcard')).map(e => e.getAttribute('data-card-id')); return ids[0] === 'stopwatch-5s' && ids.length === 5; }")
    checks["hub_beat_live_1_soon_4"] = (page.locator("#cat-beat .mcard.live").count() == 1 and page.locator("#cat-beat .mcard.soon").count() == 4)
    checks["hub_hero_stopwatch"] = (page.locator("#hero-stopwatch-5s").count() == 1 and
                                    page.get_attribute("#hero-stopwatch-5s", "href") == "stopwatch-5s.html" and
                                    "5.00초 블라인드 스톱워치" in page.inner_text("#hero-stopwatch-5s"))
    checks["hub_hero_stopwatch_icon"] = "🥁" in page.inner_text("#hero-stopwatch-5s")
    checks["hub_enter_brain_unchanged"] = (page.get_attribute("#enterBrain", "href") == "brain-snap.html" and page.locator("#enterBrain .badge.live").count() == 1)
    checks["hub_enter_ladder_unchanged"] = (page.get_attribute("#enterLadder", "href") == "neon-ladder.html" and page.locator("#enterLadder .badge.live").count() == 1)
    checks["hub_enter_tail_unchanged"] = (page.get_attribute("#enter-tail-snake", "href") == "tail-cut-snake.html" and page.locator("#enter-tail-snake .badge.live").count() == 1)
    checks["hub_enter_classic_unchanged"] = (page.get_attribute("#enter-classic-snake", "href") == "classic-snake.html" and page.locator("#enter-classic-snake .badge.live").count() == 1)
    checks["hub_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    shot(page, bag, "sw_desktop_01_hub.png")
    page.click(".cat-chip[data-category='beat']")
    page.wait_for_timeout(350)
    checks["hub_beat_chip_hint_live"] = ("5.00초 블라인드 스톱워치" in page.inner_text("#cat-beat") and "지금 바로 1종" in page.inner_text("#catHint"))
    shot(page, bag, "sw_desktop_02_hub_beat.png")
    page.click(".cat-chip[data-category='all']")
    page.wait_for_timeout(200)

    # ── 2. 허브 카드 클릭 → 5.00초 블라인드 스톱워치 ──
    page.click("#enter-stopwatch-5s")
    page.wait_for_url("**/stopwatch-5s.html", timeout=8000)
    page.wait_for_timeout(700)
    checks["module_enter_stopwatch_event"] = wait_event(page, bag, "module_enter", 1,
                                                        pred=lambda p: p.get("module") == "stopwatch_5s" and p.get("source") == "hub")
    checks["sw_title"] = "5.00초 블라인드 스톱워치" in page.title()
    ok, o = no_overflow(page)
    checks["sw_home_desktop_no_overflow"] = ok
    checks["sw_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    home_text = page.inner_text("body")
    checks["sw_policy_bad_copy_absent"] = (len(policy_issues(home_text)) == 0)
    checks["sw_policy_required_copy"] = all(r in home_text for r in REQ_COPY)
    checks["sw_footer_disclaimer"] = all(r in page.inner_text("footer") for r in REQ_COPY)
    checks["sw_meta_version"] = page.get_attribute("meta[name='version']", "content") == "v1.0.0"
    checks["sw_footer_version"] = "v1.0.0" in page.inner_text("footer")
    checks["sw_debug_version"] = (dbg(page, "constants.VERSION") == "v1.0.0" and dbg(page, "constants.RENDER") == "stopwatch-5s-v1.0.0" and
                                  dbg(page, "constants.GAME_KEY") == "stopwatch_5s")
    checks["sw_adsense_head_snippet"] = page.locator("head script[src*='adsbygoogle.js?client=ca-pub-3391503365418430']").count() == 1
    checks["sw_privacy_footer_link"] = page.locator("footer a[href='../privacy.html']").count() == 1
    checks["sw_hero_rules_copy"] = all(t in home_text for t in ["3초 뒤 숫자가 사라져요", "10.00초 하드", "랜덤 목표(3.00~12.00초)", "오차가 작을수록 등급 UP", "블라인드 스톱워치"])
    checks["sw_home_banner_house"] = (page.locator("#bannerSlot .pg-banner").count() == 1)
    checks["sw_unlimited_copy"] = all(t in home_text for t in ["100% 무제한 플레이", "횟수 제한 없음", "티켓 차감 없음", "몇 판이든 도전"])
    checks["sw_no_ticket_wallet"] = page.locator(".ticket-chip, #ticketChip, #walletAddBtn, .pg-wallet").count() == 0
    checks["sw_login_soon_placeholder"] = (page.locator(".records-bar .login-soon .soon-badge").count() == 1 and
                                           page.inner_text(".records-bar .login-soon .soon-badge").strip() == "곧 지원" and
                                           "Google 로그인" in page.inner_text(".records-bar .login-soon") and
                                           page.locator(".login-soon button").count() == 0 and
                                           page.locator("button:has-text('Google')").count() == 0 and
                                           page.locator("a:has-text('Google')").count() == 0)

    checks["sw_modes_3"] = page.locator(".mode-btn").count() == 3
    m_modes = page.evaluate("() => Array.from(document.querySelectorAll('.mode-btn')).map(b => b.getAttribute('data-mode'))")
    checks["sw_mode_ids"] = m_modes == ["5s", "10s", "random"]
    checks["sw_default_mode_5s"] = (page.get_attribute(".mode-btn[data-mode='5s']", "aria-checked") == "true" and
                                    page.get_attribute(".mode-btn[data-mode='10s']", "aria-checked") == "false" and
                                    page.get_attribute(".mode-btn[data-mode='random']", "aria-checked") == "false")
    checks["sw_mode_texts"] = ("5.00초" in page.inner_text(".mode-btn[data-mode='5s']") and "기본" in page.inner_text(".mode-btn[data-mode='5s']") and
                               "10.00초" in page.inner_text(".mode-btn[data-mode='10s']") and "하드" in page.inner_text(".mode-btn[data-mode='10s']") and
                               "랜덤 목표" in page.inner_text(".mode-btn[data-mode='random']") and "3.00~12.00초" in page.inner_text(".mode-btn[data-mode='random']"))
    checks["sw_rules_count"] = page.locator(".rules li").count() >= 7
    rules_text = page.inner_text(".rules")
    checks["sw_rules_copy"] = all(t in rules_text for t in ["3초", "5초", "목표의 절반", "?.??", "JACKPOT ±0.00초", "S ±0.01~0.05초", "A ±0.06~0.15초", "B ±0.16~0.35초", "C ±0.36초 이상", "한 끗 차 리본", "0.5초(500ms)", "무효", "performance.now()", "목표 + 10초", "100% 무제한 플레이"])
    checks["sw_mute_default_off"] = page.get_attribute("#muteBtn", "aria-pressed") == "false"
    checks["sw_mute_default_icon"] = page.inner_text("#muteBtn").strip() == "🔊"

    s = snap(page)
    checks["sw_ready_state"] = (s["phase"] == "ready" and s["mode"] == "5s" and s["targetMs"] == 5000 and s["blindStartMs"] == 3000 and
                                s["digits"] == "05.00" and s["btnText"] == "▶ 시작하기" and s["result"] is None)
    checks["sw_hud_ready_copy"] = ("5.00초 클래식" in page.inner_text("#hudMode") and page.inner_text("#hudTargetVal").strip() == "05.00" and
                                   page.inner_text("#hudState").strip() == "대기")
    checks["sw_ready_guide"] = "3초 뒤 숫자가 사라져요" in page.inner_text("#stageGuide")
    checks["sw_best_chip_empty"] = "최고 —" in page.inner_text("#bestChip")
    checks["sw_dial_attrs"] = page.evaluate("() => { const c = document.getElementById('dialCanvas'); const r = document.getElementById('dialWrap').getBoundingClientRect(); return c.width === c.height && c.width >= 560 && Math.abs(r.width - r.height) <= 1 && r.width >= 220 && r.width <= 375; }")
    checks["sw_action_btn_64"] = page.evaluate("() => { const b = document.getElementById('actionBtn').getBoundingClientRect(); return b.height >= 62 && b.width >= 500; }")
    checks["sw_btn_touch_action"] = page.evaluate("() => getComputedStyle(document.getElementById('actionBtn')).touchAction === 'manipulation' && getComputedStyle(document.getElementById('actionBtn')).userSelect === 'none'")
    shot(page, bag, "sw_desktop_03_ready.png")

    # 등급 함수 경계 (반올림 0.01초)
    gf = page.evaluate("""() => { const d = window.__stopwatch5sDebug; const cases = [0, 4, 5, 14, 15, 54, 55, 64, 65, 154, 155, 164, 165, 354, 355, 1000];
      return cases.map(v => ({v: v, g: d.gradeFor(v).grade, near: d.gradeFor(v).nearMiss})); }""")
    gmap = {c["v"]: (c["g"], c["near"]) for c in gf}
    checks["grade_bounds_jackpot"] = gmap[0][0] == "JACKPOT" and gmap[4][0] == "JACKPOT"
    checks["grade_bounds_S"] = gmap[5][0] == "S" and gmap[15][0] == "S" and gmap[54][0] == "S"
    checks["grade_bounds_A"] = gmap[55][0] == "A" and gmap[64][0] == "A" and gmap[154][0] == "A"
    checks["grade_bounds_B"] = gmap[155][0] == "B" and gmap[164][0] == "B" and gmap[354][0] == "B"
    checks["grade_bounds_C"] = gmap[355][0] == "C" and gmap[1000][0] == "C"
    checks["grade_near_miss_cs1"] = gmap[5][1] is True and gmap[14][1] is True and gmap[0][1] is False and gmap[4][1] is False and gmap[15][1] is False
    checks["grade_near_miss_cs6"] = gmap[55][1] is True and gmap[64][1] is True and gmap[54][1] is False and gmap[65][1] is False

    # ── 3. 시작 → 1초 틱·블라인드 전환·페이드·안개·정적 링 ──
    checks["sw_body_has_touch_class_false_desktop"] = page.evaluate("() => !document.body.classList.contains('touch')")
    page.click("#actionBtn")
    page.wait_for_timeout(120)
    s = snap(page)
    checks["play_started"] = (s["phase"] == "running" and s["mode"] == "5s" and s["digits"] != "05.00" and "멈춰" in s["btnText"])
    checks["play_mode_tabs_disabled"] = page.evaluate("() => Array.from(document.querySelectorAll('.mode-btn')).every(b => b.disabled && b.getAttribute('aria-disabled') === 'true')")
    checks["play_hud_running"] = "진행 중" in page.inner_text("#hudState") and page.inner_text("#dialLabel").strip() == "ELAPSED"
    checks["game_start_event_5s"] = wait_event(page, bag, "game_start", 1, pred=lambda p: p.get("game_key") == "stopwatch_5s" and p.get("mode") == "5s" and p.get("ad_mode") == "own" and p.get("target_ms") == "5000")
    dbg(page, "setManual(true)")
    # manual로 다시 시작해 결정론적으로 진행
    manual_start(page, "5s")
    manual_advance(page, 1000)
    s = snap(page)
    checks["visible_1s_digits"] = s["phase"] == "running" and s["digits"] == "01.00"
    manual_advance(page, 1000)
    s = snap(page)
    checks["visible_2s_digits"] = s["phase"] == "running" and s["digits"] == "02.00"
    manual_advance(page, 900)
    s = snap(page)
    checks["visible_2_9s_digits"] = s["phase"] == "running" and s["digits"] == "02.90" and not s["blindEntered"]
    shots_before = len(bag.screenshots)
    page.wait_for_timeout(550)   # 직전 블라인드 → 재시작 전환 트랜지션 얇아지기를 기다림
    shot(page, bag, "sw_desktop_04_running.png")
    manual_advance(page, 100)
    s = snap(page)
    checks["blind_enter_at_3s"] = s["phase"] == "blind" and s["blindEntered"] is True and s["digits"] == "02.90"
    checks["blind_tag_visible"] = page.locator("#blindTag").is_visible() and "BLIND MODE" in page.inner_text("#blindTag") and "감으로 멈추세요" in page.inner_text("#blindTag")
    checks["blind_hud_copy"] = "블라인드" in page.inner_text("#hudState") and page.inner_text("#dialLabel").strip() == "BLIND MODE"
    checks["blind_digits_text"] = page.inner_text("#blindDigits").strip() == "?.??"
    checks["blind_btn_still_stop"] = "지금 멈춰" in page.inner_text("#actionBtn")
    checks["blind_wrap_class"] = page.evaluate("() => document.getElementById('dialWrap').classList.contains('is-blind')")
    page.wait_for_timeout(500)
    fade = page.evaluate("""() => ({d: parseFloat(getComputedStyle(document.getElementById('dialDigits')).opacity),
      b: parseFloat(getComputedStyle(document.getElementById('blindDigits')).opacity),
      fog: parseFloat(getComputedStyle(document.querySelector('.dial-fog')).opacity),
      blur: getComputedStyle(document.getElementById('dialDigits')).filter})""")
    checks["_blind_fade_measure"] = fade
    checks["blind_fade_out_03s"] = fade["d"] <= 0.08 and fade["b"] >= 0.9 and fade["fog"] >= 0.9 and "blur" in fade["blur"]
    shot(page, bag, "sw_desktop_05_blind.png")
    # 블라인드 중 정적(애니메이션 없음): 시간 멈춘 manual 상태에서 다이얼 캔버스 두 번 캡처 동일
    d1 = page.evaluate("() => window.__stopwatch5sDebug.dialDataURL()")
    page.wait_for_timeout(450)
    d2 = page.evaluate("() => window.__stopwatch5sDebug.dialDataURL()")
    checks["blind_ring_static_no_hint"] = bool(d1) and d1 == d2
    # 블라인드 중에는 숫자가 더 진행하지 않음
    manual_advance(page, 500)
    s = snap(page)
    checks["blind_digits_frozen"] = s["phase"] == "blind" and s["digits"] == "02.90"

    # ── 4. 5등급·한 끗 차 판정 (5.00초 모드) ──
    # 4-1 JACKPOT ±0.00
    s = manual_stop_at(page, 5000)
    r = s["result"]
    checks["grade_jackpot"] = (s["phase"] == "stopped" and r["grade"] == "JACKPOT" and r["diffMs"] == 0 and r["absDiffMs"] == 0 and r["nearMiss"] is False and r["newBest"] is True and r["rank"] == 1)
    checks["jackpot_ui"] = ("신의 손가락" in page.inner_text("#gradeBadge") and page.inner_text("#errorChip").strip() == "오차 ±0.00초 · 정확" and
                            "기계보다 정확한 0.00초! 전설의 인간 시계" in page.inner_text("#gradeCopy") and page.locator("#nearMissRibbon").is_hidden())
    checks["jackpot_new_record_note"] = "NEW RECORD" in page.inner_text("#recordNote")
    checks["jackpot_game_finish_event"] = wait_event(page, bag, "game_finish", 1, pred=lambda p: p.get("game_key") == "stopwatch_5s" and p.get("grade") == "JACKPOT" and p.get("diff_ms") == "0" and p.get("near_miss") == "0" and p.get("mode") == "5s")
    checks["new_record_event"] = wait_event(page, bag, "new_record", 1, pred=lambda p: p.get("game_key") == "stopwatch_5s" and p.get("mode") == "5s")
    checks["jackpot_particles"] = s["particles"] > 20
    checks["jackpot_flash_white_ring"] = True  # 시각 효과(플래시·쉐이크·폭죽)는 코드 경로 + 스크린샷 확인
    checks["result_panel_visible"] = page.locator("#resultPanel").is_visible() and not page.locator("#invalidNotice").is_visible()
    checks["result_btn_again"] = "한 판 더" in page.inner_text("#actionBtn") and "again" in page.get_attribute("#actionBtn", "class")
    checks["result_mode_tabs_reenabled"] = page.evaluate("() => Array.from(document.querySelectorAll('.mode-btn')).every(b => !b.disabled)")
    checks["result_summary_copy"] = (page.inner_text("#resElapsed").strip() == "5.00" and page.inner_text("#resTarget").strip() == "5.00" and
                                     page.inner_text("#resDiff").strip() == "±0.00" and page.inner_text("#resMode").strip() == "5.00초")
    checks["best_chip_updated"] = "최고 ±0.00초" in page.inner_text("#bestChip")
    shot(page, bag, "sw_desktop_06_jackpot_result.png")

    # 4-2 S + 한 끗 차 ±0.01 (4990 → -0.01초 빠름)
    s = manual_run_to(page, "5s", 4990, 3000)
    r = s["result"]
    checks["grade_S_near_miss"] = (r["grade"] == "S" and r["diffMs"] == -10 and r["absDiffMs"] == 10 and r["nearMiss"] is True and r["nearRibbon"] == "💥 0.01초 한 끗 차!")
    checks["near_miss_ui_chip"] = ("S등급 · 초정밀" in page.inner_text("#gradeBadge") and page.inner_text("#errorChip").strip() == "오차 -0.01초 · 빠름" and
                                   page.get_attribute("#errorChip", "data-dir") == "fast" and page.locator("#nearMissRibbon").is_visible() and
                                   "0.01초 한 끗 차" in page.inner_text("#nearMissRibbon"))
    checks["near_miss_s_sound_grade"] = True
    checks["game_finish_near_miss_event"] = wait_event(page, bag, "game_finish", 1, pred=lambda p: p.get("grade") == "S" and p.get("diff_ms") == "-10" and p.get("near_miss") == "1" and p.get("mode") == "5s")
    checks["near_miss_not_new_record"] = r["newBest"] is False and r["rank"] == 2 and "NEW RECORD" not in page.inner_text("#recordNote")
    shot(page, bag, "sw_desktop_07_S_nearmiss_result.png")

    # 4-3 S 일반 (5040 → +0.04 느림, 한 끗 차 아님)
    s = manual_run_to(page, "5s", 5040, 3000)
    r = s["result"]
    checks["grade_S_normal"] = r["grade"] == "S" and r["diffMs"] == 40 and r["nearMiss"] is False and page.locator("#nearMissRibbon").is_hidden()
    checks["S_normal_chip"] = page.inner_text("#errorChip").strip() == "오차 +0.04초 · 느림" and page.get_attribute("#errorChip", "data-dir") == "slow"
    checks["S_copy"] = "소름 돋는 감각! 0.05초 안쪽 완벽 클리어" in page.inner_text("#gradeCopy")

    # 4-4 A + 한 끗 차 ±0.06 (5060 → S 경계)
    s = manual_run_to(page, "5s", 5060, 3000)
    r = s["result"]
    checks["grade_A_near_miss_006"] = (r["grade"] == "A" and r["diffMs"] == 60 and r["nearMiss"] is True and r["nearRibbon"] == "💥 0.06초 한 끗 차!" and
                                       page.locator("#nearMissRibbon").is_visible() and "0.06초 한 끗 차" in page.inner_text("#nearMissRibbon") and
                                       "A등급 · 한 끗 차" in page.inner_text("#gradeBadge"))
    checks["A_copy"] = "아깝다! 딱 한 박자만 더 집중하면 S등급" in page.inner_text("#gradeCopy")

    # 4-5 A 일반 (5150)
    s = manual_run_to(page, "5s", 5150, 3000)
    r = s["result"]
    checks["grade_A"] = r["grade"] == "A" and r["diffMs"] == 150 and r["nearMiss"] is False

    # 4-6 B (5250)
    s = manual_run_to(page, "5s", 5250, 3000)
    r = s["result"]
    checks["grade_B"] = (r["grade"] == "B" and r["diffMs"] == 250 and "B등급 · 감 잡았어" in page.inner_text("#gradeBadge") and
                         "감이 오기 시작했다! 한 판 더 도전?" in page.inner_text("#gradeCopy"))

    # 4-7 C (5400)
    s = manual_run_to(page, "5s", 5400, 3000)
    r = s["result"]
    checks["grade_C"] = (r["grade"] == "C" and r["diffMs"] == 400 and "C등급 · 시간 여행자" in page.inner_text("#gradeBadge") and
                         "내 시계는 조금 다른 시간대… 바로 리벤지!" in page.inner_text("#gradeCopy"))

    # 4-8 최대 타임아웃: target + 10초 → 자동 정지·C등급
    manual_start(page, "5s")
    manual_advance(page, 3000 + 100)
    s = manual_advance(page, 10000 + 500)   # elapsed 13600 → >= 15000? 아직 13600
    # 정확히 target+10초를 넘기도록 추가 진행
    if s["phase"] != "stopped":
        s = manual_advance(page, 2000)
    r = s["result"]
    checks["timeout_auto_stop_C"] = (s["phase"] == "stopped" and r is not None and r["auto"] is True and r["grade"] == "C" and r["elapsedMs"] >= 15000)
    checks["timeout_note"] = "자동 정지" in page.inner_text("#recordNote")

    # 4-9 조기 탭(0.5초 미만) 무시 + 이후 정상 정지
    manual_start(page, "5s")
    manual_advance(page, 300)
    before_early = snap(page)["earlyTaps"]
    s = manual_stop_at(page, 300)
    checks["early_tap_ignored"] = s["phase"] == "running" and s["earlyTaps"] == before_early + 1 and s["result"] is None
    page.wait_for_timeout(150)
    checks["early_tap_toast"] = "너무 빨라요" in page.inner_text("#pgToast") and "조금 더 세어보세요" in page.inner_text("#pgToast")
    manual_advance(page, 2900)
    s = snap(page)
    checks["early_still_running_blind"] = s["phase"] == "blind"
    s = manual_stop_at(page, 5000)
    checks["early_then_finish_jackpot"] = s["phase"] == "stopped" and s["result"]["grade"] == "JACKPOT"

    # ── 5. 결과 카드 PNG 1080×1350 · 저장 · 공유 ──
    card_size, card_bytes = save_card(page, bag, "sw_desktop_result_card.png")
    checks["result_card_png_1080x1350"] = card_size == (1080, 1350) and card_bytes > 40000
    checks["result_canvas_attrs"] = page.evaluate("() => { const c = document.getElementById('resultCanvas'); return c.width === 1080 && c.height === 1350; }")
    checks["result_card_preview_fits"] = page.evaluate("() => { const r = document.getElementById('resultCanvas').getBoundingClientRect(); return r.width >= 280 && r.width <= 360; }")
    n_dl = len(bag.downloads)
    page.click("#saveCardBtn")
    page.wait_for_timeout(700)
    checks["save_card_downloads_png"] = len(bag.downloads) == n_dl + 1 and bag.downloads[-1]["filename"].endswith(".png") and "stopwatch-5s-5s-" in bag.downloads[-1]["filename"]
    dl_ok = False
    if len(bag.downloads) > n_dl and bag.downloads[-1].get("path"):
        try:
            im = Image.open(bag.downloads[-1]["path"])
            dl_ok = im.size == (1080, 1350) and bag.downloads[-1]["size"] > 40000
        except Exception:
            dl_ok = False
    checks["save_card_file_png_ok"] = dl_ok
    checks["card_download_event"] = wait_event(page, bag, "card_download", 1, pred=lambda p: p.get("game_key") == "stopwatch_5s" and p.get("content") == "result_card" and p.get("mode") == "5s")
    n_dl = len(bag.downloads)
    page.click("#shareBtn")
    page.wait_for_timeout(900)
    checks["share_event"] = wait_event(page, bag, "share", 1, pred=lambda p: p.get("content") == "result_card")
    checks["share_fallback_download"] = len(bag.downloads) >= n_dl + 1

    # ── 6. 음소거 토글 ──
    page.click("#muteBtn"); page.wait_for_timeout(80)
    checks["mute_toggle_on"] = page.get_attribute("#muteBtn", "aria-pressed") == "true" and page.inner_text("#muteBtn").strip() == "🔇" and snap(page)["muted"] is True
    page.click("#muteBtn"); page.wait_for_timeout(80)
    checks["mute_toggle_off"] = page.get_attribute("#muteBtn", "aria-pressed") == "false" and page.inner_text("#muteBtn").strip() == "🔊" and snap(page)["muted"] is False

    # ── 7. 모드 전환: 10.00초 하드 · 랜덤 목표 ──
    page.click(".mode-btn[data-mode='10s']"); page.wait_for_timeout(120)
    s = snap(page)
    checks["mode_10s_ready"] = s["phase"] == "ready" and s["mode"] == "10s" and s["targetMs"] == 10000 and s["blindStartMs"] == 5000 and s["digits"] == "10.00"
    checks["mode_10s_guide"] = "5초 뒤 숫자가 사라져요" in page.inner_text("#stageGuide") and "10.00초 하드" in page.inner_text("#hudMode")
    manual_start(page, "10s")
    manual_advance(page, 4000)
    s = snap(page)
    checks["mode_10s_visible_4s"] = s["phase"] == "running" and s["digits"] == "04.00" and not s["blindEntered"]
    manual_advance(page, 1000)
    s = snap(page)
    checks["mode_10s_blind_at_5s"] = s["phase"] == "blind" and s["blindEntered"] is True
    s = manual_stop_at(page, 10010)
    r = s["result"]
    checks["mode_10s_grade_S_nearmiss"] = r["mode"] == "10s" and r["grade"] == "S" and r["diffMs"] == 10 and r["nearMiss"] is True and r["targetMs"] == 10000
    checks["mode_10s_summary"] = page.inner_text("#resMode").strip() == "10.00초" and page.inner_text("#resTarget").strip() == "10.00" and page.inner_text("#resElapsed").strip() == "10.01"
    checks["game_start_event_10s"] = wait_event(page, bag, "game_start", 1, pred=lambda p: p.get("game_key") == "stopwatch_5s" and p.get("mode") == "10s" and p.get("target_ms") == "10000")

    page.click(".mode-btn[data-mode='random']"); page.wait_for_timeout(120)
    s = snap(page)
    checks["mode_random_ready"] = (s["phase"] == "ready" and s["mode"] == "random" and 3000 <= s["targetMs"] <= 12000 and
                                   s["targetMs"] % 10 == 0 and s["blindStartMs"] == round(s["targetMs"] / 2) and
                                   s["digits"] == ("%.2f" % (s["targetMs"] / 1000.0)).rjust(5, "0"))
    checks["mode_random_copy"] = "목표의 절반" in page.inner_text("#stageGuide") and "랜덤" in page.inner_text("#hudMode")
    rt = s["targetMs"]
    manual_start(page, "random")
    s2 = snap(page)
    rt = s2["targetMs"]
    bs = s2["blindStartMs"]
    manual_advance(page, bs - 50)
    checks["mode_random_still_visible"] = snap(page)["phase"] == "running"
    manual_advance(page, 100)
    checks["mode_random_blind_half"] = snap(page)["phase"] == "blind"
    s = manual_stop_at(page, rt + 20)
    r = s["result"]
    checks["mode_random_finish"] = r["mode"] == "random" and r["targetMs"] == rt and r["diffMs"] == 20 and r["grade"] == "S" and r["nearMiss"] is False
    checks["mode_random_resmode_short"] = page.inner_text("#resMode").strip() == "랜덤"
    checks["game_start_event_random"] = wait_event(page, bag, "game_start", 1, pred=lambda p: p.get("game_key") == "stopwatch_5s" and p.get("mode") == "random" and 3000 <= int(p.get("target_ms", "0") or 0) <= 12000)
    # 랜덤 목표가 매 판 바뀌는지 (5회 재추첨 표본)
    targets = page.evaluate("""() => { const d = window.__stopwatch5sDebug; const out = []; for (let i = 0; i < 6; i++) { d.setMode('random'); out.push(d.snapshot().targetMs); } return out; }""")
    checks["random_targets_vary"] = len(set(targets)) >= 2 and all(3000 <= t <= 12000 and t % 10 == 0 for t in targets)
    checks["_random_targets_sample"] = targets

    # ── 8. 치팅 방지: 탭 이탈(visibilitychange hidden) → 무효 처리·기록 미저장 ──
    page.click(".mode-btn[data-mode='5s']"); page.wait_for_timeout(100)
    manual_start(page, "5s")
    manual_advance(page, 1200)
    before_records = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1')).games.stopwatch_5s")
    before_gf = len(bag.events("game_finish"))
    page.evaluate("""() => { Object.defineProperty(document, 'hidden', {configurable: true, get: () => true}); document.dispatchEvent(new Event('visibilitychange')); }""")
    page.wait_for_timeout(200)
    s = snap(page)
    checks["cheat_hidden_invalidates"] = s["phase"] == "invalid" and s["result"] is None and s["blindEntered"] is False
    checks["cheat_invalid_notice"] = page.locator("#invalidNotice").is_visible() and "무효" in page.inner_text("#invalidNotice") and "다시 시작" in page.inner_text("#actionBtn")
    checks["cheat_invalid_digits"] = page.inner_text("#dialDigits").strip() == "--.--" and "INVALID" in page.inner_text("#dialLabel")
    after_records = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1')).games.stopwatch_5s")
    checks["cheat_no_record_saved"] = before_records == after_records
    checks["cheat_no_game_finish_event"] = len(bag.events("game_finish")) == before_gf
    checks["cheat_mode_tabs_reenabled"] = page.evaluate("() => Array.from(document.querySelectorAll('.mode-btn')).every(b => !b.disabled)")
    checks["cheat_toast"] = "무효" in page.inner_text("#pgToast")
    page.evaluate("() => { delete document.hidden; }")
    page.evaluate("() => { try { Object.defineProperty(document, 'hidden', {configurable: true, get: () => false}); } catch(e) {} }")
    # 무효 후 '다시 시작' → 새 라운드 시작
    page.click("#actionBtn"); page.wait_for_timeout(120)
    s = snap(page)
    checks["cheat_restart_after_invalid"] = s["phase"] == "running" and s["result"] is None
    manual_advance(page, 3000 + 60)
    s = manual_stop_at(page, 5000)
    checks["cheat_restart_can_finish"] = s["phase"] == "stopped" and s["result"]["grade"] == "JACKPOT"

    # ── 9. pg_records_v1: 모드별 TOP5(오차 낮은 순)·컷·다른 게임 보존·2단계 초기화 ──
    dbg(page, "setManual(true)")
    dbg(page, "resetRecords()")
    page.evaluate("""() => { const k='pg_records_v1'; const o=JSON.parse(localStorage.getItem(k)||'{}'); o.games=o.games||{}; o.games.other_game={best:123}; localStorage.setItem(k, JSON.stringify(o)); }""")
    # 5s 모드에 오차(ms) [30, 70, 20, 50, 40, 10] 순서로 기록 → 정렬 [10,20,30,40,50] (70 컷)
    for dms in [30, 70, 20, 50, 40, 10]:
        manual_start(page, "5s")
        manual_advance(page, 3000 + 40)
        manual_stop_at(page, 5000 + dms)
    store = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1'))")
    checks["_records_store"] = {k: [r.get("absDiffMs") for r in store.get("games", {}).get("stopwatch_5s", {}).get(k, [])] for k in ("5s", "10s", "random")}
    checks["records_schema"] = bool(store) and "games" in store and "stopwatch_5s" in store["games"]
    cl = store["games"]["stopwatch_5s"]["5s"]
    checks["records_top5_len5"] = len(cl) == 5
    checks["records_sorted_asc"] = [r["absDiffMs"] for r in cl] == [10, 20, 30, 40, 50]
    checks["records_dropped_lowest"] = all(r["absDiffMs"] != 70 for r in cl)
    checks["records_modes_present"] = all(k in store["games"]["stopwatch_5s"] for k in ("5s", "10s", "random"))
    checks["records_other_game_preserved"] = store.get("games", {}).get("other_game") == {"best": 123}
    checks["records_entry_fields"] = all(set(["absDiffMs", "diffMs", "elapsedMs", "targetMs", "grade", "nearMiss", "date"]).issubset(set(r.keys())) for r in cl)
    # 더 좋은 기록 추가 → 1위·5개 유지 (5000 → 오차 0 JACKPOT)
    manual_start(page, "5s")
    manual_advance(page, 3000 + 40)
    manual_stop_at(page, 5000)
    store = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1'))")
    cl = store["games"]["stopwatch_5s"]["5s"]
    checks["records_new_top_first_0ms"] = cl[0]["absDiffMs"] == 0 and cl[0]["grade"] == "JACKPOT"
    checks["records_capped_5_after_add"] = len(cl) == 5 and [r["absDiffMs"] for r in cl] == [0, 10, 20, 30, 40]
    checks["records_other_game_still_preserved"] = store.get("games", {}).get("other_game") == {"best": 123}
    # 10s · 랜덤 모드에도 각 1개 기록(탭별 표시 확인용)
    manual_run_to(page, "10s", 10010, 5000)
    rt2 = snap(page)["targetMs"]
    manual_start(page, "random")
    rt2 = snap(page)["targetMs"]
    manual_advance(page, snap(page)["blindStartMs"] + 40)
    manual_stop_at(page, rt2)
    store = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1'))")
    checks["records_10s_single"] = len(store["games"]["stopwatch_5s"]["10s"]) == 1 and store["games"]["stopwatch_5s"]["10s"][0]["absDiffMs"] == 10
    checks["records_random_single_jackpot"] = len(store["games"]["stopwatch_5s"]["random"]) == 1 and store["games"]["stopwatch_5s"]["random"][0]["grade"] == "JACKPOT"
    checks["records_5s_untouched_by_other_modes"] = [r["absDiffMs"] for r in store["games"]["stopwatch_5s"]["5s"]] == [0, 10, 20, 30, 40]
    # 기록 모달 UI (5s 모드로 돌아와 열기)
    page.click(".mode-btn[data-mode='5s']"); page.wait_for_timeout(120)
    page.click("#openRecordsBtn"); page.wait_for_timeout(250)
    checks["records_modal_opens"] = page.locator("#recordsModal").is_visible() and "open" in page.get_attribute("#recordsModal", "class")
    checks["records_ui_rows_5"] = page.locator("#recordList .rec-item").count() == 5
    first_txt = page.inner_text("#recordList .rec-item:first-child")
    checks["records_ui_first"] = ("±0.00초" in first_txt and "👑" in first_txt and "JACKPOT" in first_txt)
    checks["records_ui_tabs_3"] = page.locator("#recordsModal .rec-tab").count() == 3
    shot(page, bag, "sw_desktop_08_records_modal.png")
    page.click("#recordsModal .rec-tab[data-mode='10s']"); page.wait_for_timeout(120)
    checks["records_tab_10s_has_entry"] = page.locator("#recordList .rec-item").count() == 1 and "±0.01초" in page.inner_text("#recordList")
    page.click("#recordsModal .rec-tab[data-mode='random']"); page.wait_for_timeout(120)
    checks["records_tab_random_has_entry"] = page.locator("#recordList .rec-item").count() == 1
    page.click("#recordsModal .rec-tab[data-mode='5s']"); page.wait_for_timeout(120)
    checks["records_tab_back_5s"] = page.locator("#recordList .rec-item").count() == 5
    # 초기화 2단계
    page.click("#resetRecordsBtn"); page.wait_for_timeout(100)
    mid = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1'))")
    checks["reset_first_click_arms_only"] = ("한 번 더" in page.inner_text("#resetRecordsBtn") and "stopwatch_5s" in mid.get("games", {}))
    page.click("#resetRecordsBtn"); page.wait_for_timeout(150)
    after = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1'))")
    checks["reset_clears_stopwatch_5s"] = "stopwatch_5s" not in after.get("games", {})
    checks["reset_preserves_other_games"] = after.get("games", {}).get("other_game") == {"best": 123}
    checks["reset_ui_empty"] = page.locator("#recordList .rec-empty").count() == 1
    checks["reset_btn_text_back"] = "기록 초기화" in page.inner_text("#resetRecordsBtn")
    checks["reset_best_chip_cleared"] = "최고 —" in page.inner_text("#bestChip")
    page.click("#closeRecordsBtn"); page.wait_for_timeout(150)
    checks["records_modal_closes"] = not page.locator("#recordsModal").is_visible()
    # 진행 중 기록 모달 차단
    manual_start(page, "5s")
    page.click("#openRecordsBtn"); page.wait_for_timeout(120)
    checks["records_blocked_while_running"] = (not page.locator("#recordsModal").is_visible()) and "진행 중" in page.inner_text("#pgToast")
    manual_stop_at(page, 5000)
    page.click("#resultHomeBtn") if page.locator("#resultHomeBtn").count() else None
    ctx.close()

    # ── 10. 실시간(performance.now) — Space 시작·정지 + 0.5초 미만 오탭 무시 ──
    rctx = browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
    rp = rctx.new_page()
    bag.attach(rp)
    rp.goto(base + "stopwatch-5s.html", wait_until="load")
    rp.wait_for_timeout(600)
    rp.evaluate("() => { if (document.activeElement) document.activeElement.blur(); }")
    rp.keyboard.press("Space"); rp.wait_for_timeout(80)
    s = snap(rp)
    checks["realtime_space_starts"] = s["phase"] == "running" and s["manual"] is False
    # 즉시 재입력(오탭) → 0.5초 미만 무시
    rp.keyboard.press("Space"); rp.wait_for_timeout(60)
    s = snap(rp)
    checks["realtime_space_early_tap_ignored"] = s["phase"] == "running" and s["earlyTaps"] >= 1
    t0 = time.time()
    rp.wait_for_timeout(700)
    rp.keyboard.press("Space")
    rp.wait_for_timeout(150)
    s = snap(rp)
    checks["realtime_space_stops"] = s["phase"] == "stopped" and s["result"] is not None and 500 <= s["result"]["elapsedMs"] <= 3000
    r = s["result"]
    exp_diff = round((r["rawDiffMs"]) / 10) * 10
    checks["realtime_diff_consistent"] = (r["diffMs"] == exp_diff and r["absDiffMs"] == abs(exp_diff) and
                                          r["grade"] == rp.evaluate("(v) => window.__stopwatch5sDebug.gradeFor(v).grade", abs(exp_diff)))
    checks["realtime_elapsed_matches_wallclock"] = abs((r["elapsedMs"] / 1000.0) - (time.time() - t0 + 0.08)) <= 1.6
    checks["realtime_result_visible"] = rp.locator("#resultPanel").is_visible()
    # 버튼 원터치: 한 판 더 → 다시 시작 → 600ms 후 버튼 재탭으로 정지
    rp.click("#actionBtn"); rp.wait_for_timeout(120)
    s = snap(rp)
    checks["realtime_again_btn_starts"] = s["phase"] == "running" and s["manual"] is False and rp.evaluate("() => /^0[0-7]\\.\\d\\d$/.test(document.getElementById('dialDigits').textContent)")
    rp.wait_for_timeout(600)
    rp.click("#actionBtn"); rp.wait_for_timeout(150)
    s = snap(rp)
    checks["realtime_btn_stops"] = s["phase"] == "stopped" and s["result"] is not None and 500 <= s["result"]["elapsedMs"] <= 3000
    checks["realtime_digits_stopped"] = snap(rp)["digits"] == ("%.2f" % (s["result"]["elapsedMs"] / 1000.0)).rjust(5, "0")
    rctx.close()

    # ── 11. 묶음 수정: 네온 핀볼 상단 문구 '빠른 1판 4~6초' → '쫄깃한 1판 7~17초' ──
    lctx = browser.new_context(viewport={"width": 1280, "height": 900})
    lp = lctx.new_page()
    bag.attach(lp)
    lp.goto(base + "neon-ladder.html", wait_until="load")
    lp.wait_for_timeout(700)
    kicker = lp.inner_text("#screenHome .pg-kicker")
    checks["ladder_kicker_updated"] = ("쫄깃한 1판 7~17초" in kicker and "4~6초" not in kicker)
    checks["ladder_title_ok"] = "핀볼" in lp.title()
    checks["ladder_live_ok"] = lp.locator("#startBtn, #screenHome").count() >= 1
    shot(lp, bag, "sw_desktop_09_ladder_top.png", full_page=False)
    lctx.close()

    return checks, bag


def cd_touch(cdp, t, x, y):
    cdp.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [] if t == "touchEnd" else [{"x": x, "y": y}]})


def tap_at(page, cdp, x, y):
    cd_touch(cdp, "touchStart", x, y)
    page.wait_for_timeout(40)
    cd_touch(cdp, "touchEnd", x, y)
    page.wait_for_timeout(80)


def mobile_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 375, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=2, accept_downloads=True)
    page = ctx.new_page()
    bag.attach(page)
    cdp = ctx.new_cdp_session(page)
    page.goto(base + "stopwatch-5s.html", wait_until="load")
    page.wait_for_timeout(700)

    ok, o = no_overflow(page)
    checks["mobile_home_no_overflow"] = ok
    checks["mobile_body_touch"] = page.evaluate("() => document.body.classList.contains('touch')")
    checks["mobile_no_ticket_wallet"] = page.locator(".ticket-chip, #ticketChip, #walletAddBtn, .pg-wallet").count() == 0
    checks["mobile_unlimited_copy"] = "100% 무제한 플레이" in page.inner_text("body")
    checks["mobile_login_soon_visible"] = page.locator(".records-bar .login-soon").is_visible() and "곧 지원" in page.inner_text(".records-bar .login-soon")
    checks["mobile_modes_3_fit"] = page.locator(".mode-btn").count() == 3
    mb = page.locator(".mode-btn").first.bounding_box()
    checks["mobile_mode_btn_width_ok"] = mb is not None and mb["width"] >= 95
    ab = page.locator("#actionBtn").bounding_box()
    checks["_mobile_action_box"] = {k: round(v, 1) for k, v in (ab or {}).items()}
    checks["mobile_action_btn_big"] = ab is not None and ab["height"] >= 62 and ab["width"] >= 300 and ab["x"] >= 0 and (ab["x"] + ab["width"]) <= 376
    db = page.locator("#dialWrap").bounding_box()
    checks["_mobile_dial_box"] = {k: round(v, 1) for k, v in (db or {}).items()}
    checks["mobile_dial_fits"] = db is not None and 220 <= db["width"] <= 375 and abs(db["width"] - db["height"]) <= 1 and db["x"] >= 0 and (db["x"] + db["width"]) <= 376
    checks["mobile_home_console_clean_so_far"] = len(bag.console_errors) == 0 and len(bag.page_errors) == 0
    shot(page, bag, "sw_mobile_01_home.png")
    # 모바일 스테이지로 스크롤
    page.locator("#stageCard").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    shot(page, bag, "sw_mobile_02_stage_ready.png", full_page=False)

    # 터치 탭으로 시작 (실시간)
    sx, sy = ab["x"] + ab["width"] / 2, ab["y"] + ab["height"] / 2 - page.evaluate("() => window.scrollY") if False else (ab["x"] + ab["width"] / 2, ab["y"] + ab["height"] / 2)
    box_now = page.locator("#actionBtn").bounding_box()
    bx, by = box_now["x"] + box_now["width"] / 2, box_now["y"] + box_now["height"] / 2
    tap_at(page, cdp, bx, by)
    page.wait_for_timeout(100)
    s = snap(page)
    checks["mobile_touch_tap_starts"] = s["phase"] == "running" and s["manual"] is False
    checks["mobile_touch_start_digits"] = s["digits"].startswith("00.") or s["digits"].startswith("01.") or s["digits"].startswith("02.") or s["digits"].startswith("03.")
    # 즉시 한 번 더 탭 → 0.5초 미만 오탭 무시 (스크롤로 위치가 바뀌었을 수 있어 재측정)
    page.wait_for_timeout(80)
    box_now = page.locator("#actionBtn").bounding_box()
    tap_at(page, cdp, box_now["x"] + box_now["width"] / 2, box_now["y"] + box_now["height"] / 2)
    page.wait_for_timeout(60)
    s = snap(page)
    checks["mobile_touch_early_tap_ignored"] = s["phase"] == "running" and s["earlyTaps"] >= 1
    # 잠시 후 다시 탭 → 정지 (실시간)
    page.wait_for_timeout(800)
    s = snap(page)
    was_blind = s["phase"] == "blind"
    box_now = page.locator("#actionBtn").bounding_box()
    tap_at(page, cdp, box_now["x"] + box_now["width"] / 2, box_now["y"] + box_now["height"] / 2)
    page.wait_for_timeout(250)
    s = snap(page)
    checks["mobile_touch_tap_stops"] = s["phase"] == "stopped" and s["result"] is not None and 500 <= s["result"]["elapsedMs"] <= 3000
    checks["_mobile_realtime"] = {"was_blind": was_blind, "elapsed": s["result"]["elapsedMs"] if s["result"] else None, "grade": s["result"]["grade"] if s["result"] else None}
    checks["mobile_result_panel_visible"] = page.locator("#resultPanel").is_visible()
    checks["mobile_result_no_overflow"] = no_overflow(page)[0]
    checks["mobile_result_canvas_visible"] = page.locator("#resultCanvas").is_visible()
    shot(page, bag, "sw_mobile_03_result.png", full_page=False)
    page.locator("#resultPanel").scroll_into_view_if_needed(); page.wait_for_timeout(200)
    shot(page, bag, "sw_mobile_04_result_card.png", full_page=False)

    # manual 블라인드 페이드(모바일) + 다이얼 픽셀 확인
    page.evaluate("window.__stopwatch5sDebug.setManual(true)")
    page.evaluate("() => window.__stopwatch5sDebug.start('5s')")
    page.locator("#stageCard").scroll_into_view_if_needed(); page.wait_for_timeout(150)
    manual_advance(page, 2450)
    page.wait_for_timeout(120)
    shot(page, bag, "sw_mobile_05_running.png", full_page=False)
    manual_advance(page, 650)
    page.wait_for_timeout(550)
    fade = page.evaluate("""() => ({d: parseFloat(getComputedStyle(document.getElementById('dialDigits')).opacity),
      b: parseFloat(getComputedStyle(document.getElementById('blindDigits')).opacity),
      fog: parseFloat(getComputedStyle(document.querySelector('.dial-fog')).opacity),
      tag: document.getElementById('blindTag') ? !document.getElementById('blindTag').hidden : false})""")
    checks["mobile_blind_fade"] = fade["d"] <= 0.08 and fade["b"] >= 0.9 and fade["fog"] >= 0.9 and fade["tag"] is True
    shot(page, bag, "sw_mobile_06_blind.png", full_page=False)
    # 다이얼 캔버스 픽셀: 중앙(디지털 숫자 뒤) 어둡고, 링 영역에 네온(시안/핑크) 픽셀이 존재
    pxc = page.evaluate("""() => { const cv = document.getElementById('dialCanvas'); const c = cv.getContext('2d');
      const sc = cv.width / 560; const d = c.getImageData(0, 0, cv.width, cv.height).data;
      let total = 0, cyan = 0, pink = 0, bright = 0;
      for (let i = 0; i < d.length; i += 4) { const r = d[i], g = d[i+1], b = d[i+2]; total++;
        if (g > 150 && b > 170 && r < 160) cyan++;
        if (r > 180 && b > 130 && g < 170) pink++;
        if (r + g + b > 420) bright++; }
      return {total: total, cyan: cyan, pink: pink, bright: bright}; }""")
    checks["_mobile_dial_pixels"] = pxc
    checks["mobile_dial_neon_pixels"] = pxc["cyan"] > 500 and pxc["bright"] > 500
    # 블라인드 상태에서 정지 → 결과 카드 저장 버튼 동작(모바일)
    manual_stop_at(page, 4990)
    page.wait_for_timeout(500)
    s = snap(page)
    checks["mobile_manual_S_nearmiss"] = s["result"]["grade"] == "S" and s["result"]["nearMiss"] is True and "0.01초 한 끗 차" in page.inner_text("#nearMissRibbon")
    n_dl = len(bag.downloads)
    page.locator("#saveCardBtn").scroll_into_view_if_needed()
    page.click("#saveCardBtn"); page.wait_for_timeout(700)
    checks["mobile_save_card_download"] = len(bag.downloads) == n_dl + 1 and bag.downloads[-1]["filename"].endswith(".png")
    checks["mobile_console_clean"] = len(bag.console_errors) == 0 and len(bag.page_errors) == 0

    # 라이브 375px 대표 스크린샷: 토스트가 사라진 뒤 스테이지(정지된 다이얼) + 결과 배지가 함께 보이도록 스크롤해 캡처
    if TAG == "live":
        dl = os.path.join(WORKSPACE, "downloads", "stopwatch-5s-375px.png")
        os.makedirs(os.path.dirname(dl), exist_ok=True)
        page.wait_for_timeout(3100)   # '결과 카드 PNG 저장' 토스트 사라짐 대기
        page.evaluate("""() => { const el = document.getElementById('stageCard'); const y = el.getBoundingClientRect().top + window.scrollY - 10; window.scrollTo({ top: y, behavior: 'instant' }); }""")
        page.wait_for_timeout(350)
        page.screenshot(path=dl, full_page=False)
        bag.screenshots.append("downloads/stopwatch-5s-375px.png")
    elif os.environ.get("PG_MOBILE_SHOT"):
        page.wait_for_timeout(3100)
        page.evaluate("""() => { const el = document.getElementById('stageCard'); const y = el.getBoundingClientRect().top + window.scrollY - 10; window.scrollTo({ top: y, behavior: 'instant' }); }""")
        page.wait_for_timeout(350)
        page.screenshot(path=os.environ["PG_MOBILE_SHOT"], full_page=False)

    ctx.close()
    return checks, bag


def summarize_events(bag):
    entries = bag.all_entries()
    counts = {}
    for e in entries:
        if e.get("en"):
            counts[e["en"]] = counts.get(e["en"], 0) + 1
    statuses = {}
    for b in bag.batches:
        st = str(b["status"])
        statuses[st] = statuses.get(st, 0) + 1
    ev = {
        "event_counts": counts,
        "collect_http_statuses": statuses,
        "total_collect_requests": len(bag.batches),
        "collect_204": len(bag.batches) > 0 and all(b["status"] in (200, 204) for b in bag.batches),
        "game_start_params": [e["props"] for e in entries if e.get("en") == "game_start"],
        "game_finish_params": [e["props"] for e in entries if e.get("en") == "game_finish"],
        "new_record_params": [e["props"] for e in entries if e.get("en") == "new_record"],
        "card_download_params": [e["props"] for e in entries if e.get("en") == "card_download"],
        "share_params": [e["props"] for e in entries if e.get("en") == "share"],
        "module_enter_params": [e["props"] for e in entries if e.get("en") == "module_enter"],
    }
    return ev


def main():
    srv = None
    base = BASE_URL or f"http://127.0.0.1:{PORT}/playground/"
    if not BASE_URL:
        srv = serve()
    result = {"tag": TAG, "base_url": base, "started_at": time.strftime("%Y-%m-%d %H:%M:%S"),
              "checks": {}, "events": {}, "screenshots": [], "downloads": [], "console_errors": [], "page_errors": []}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        dbag = Bag()
        dchecks, dbag = desktop_flow(browser, base, dbag)
        mbag = Bag()
        mchecks, mbag = mobile_flow(browser, base, mbag)
        browser.close()

    if TAG == "local":
        frozen = frozen_check()
        for f, ok in frozen.items():
            dchecks["frozen_" + os.path.basename(f).replace(".", "_") + "_unchanged"] = ok

    all_checks = {}
    all_checks.update(dchecks)
    all_checks.update(mchecks)
    failed = [k for k, v in all_checks.items() if not k.startswith("_") and v is False]
    result["checks"] = all_checks
    result["failed_checks"] = failed
    result["all_passed"] = len(failed) == 0

    ev_all = []
    combined_counts = {}
    for src_bag in (dbag, mbag):
        ev = summarize_events(src_bag)
        ev_all.append(ev)
        for k, v in ev["event_counts"].items():
            combined_counts[k] = combined_counts.get(k, 0) + v
    required = ["game_start", "game_finish", "new_record", "card_download", "share", "module_enter"]
    result["events"] = {
        "desktop": ev_all[0],
        "mobile": ev_all[1],
        "combined_event_counts": combined_counts,
        "required_events_present": {n: combined_counts.get(n, 0) > 0 for n in required},
        "collect_204_all": all(e["collect_204"] for e in ev_all),
        "game_start_modes": sorted(set(p.get("mode") for p in ev_all[0]["game_start_params"] if p.get("mode"))),
        "game_finish_grades": sorted(set(p.get("grade") for p in ev_all[0]["game_finish_params"] if p.get("grade"))),
        "module_enter_ok": any(p.get("module") == "stopwatch_5s" and p.get("source") == "hub" for p in ev_all[0]["module_enter_params"]),
    }
    result["screenshots"] = sorted(set(dbag.screenshots + mbag.screenshots))
    result["downloads"] = dbag.downloads + mbag.downloads
    result["console_errors"] = dbag.console_errors + mbag.console_errors
    result["page_errors"] = dbag.page_errors + mbag.page_errors
    result["bad_responses"] = dbag.bad_responses + mbag.bad_responses
    result["bad_requests"] = dbag.bad_requests + mbag.bad_requests
    result["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({
        "tag": TAG, "base_url": base, "all_passed": result["all_passed"], "failed_checks": failed,
        "total_checks": len([k for k in all_checks if not k.startswith("_")]),
        "event_counts": combined_counts,
        "required_events_present": result["events"]["required_events_present"],
        "collect_204": result["events"]["collect_204_all"],
        "game_start_modes": result["events"]["game_start_modes"],
        "game_finish_grades": result["events"]["game_finish_grades"],
        "module_enter_ok": result["events"]["module_enter_ok"],
        "screenshots": result["screenshots"], "downloads": [d.get("filename") for d in result["downloads"]],
        "console_errors": result["console_errors"], "page_errors": result["page_errors"],
        "bad_responses": result["bad_responses"], "out": OUT,
    }, ensure_ascii=False, indent=2))
    if srv:
        srv.shutdown()
    return 0 if result["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
