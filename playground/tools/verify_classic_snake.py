#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 신규 코너 「클래식 스네이크」(playground/classic-snake.html) + 허브 카드 로컬·라이브 전수 검증 (Playwright)

검증 항목
  · JS 콘솔·페이지 에러 0 / 데스크톱 1280 · 모바일 375 가로 스크롤 0 / 같은 출처 4xx 0
  · 허브: 아케이드에 '클래식 스네이크' LIVE 카드 추가(썸네일 640×480 WebP·href classic-snake.html·#hero-classic-snake),
    LIVE 4 · 준비중 21 · 카드 25, 기존 카드 무손상, 카드 클릭 → module_enter(classic_snake)
  · 홈: 속도 모드 3종(편안함 190ms · 클래식 140ms 기본 · 스피드 100ms), 정통 룰 문구(벽·몸 충돌 즉시 게임오버·관통/무적 없음·
    10개마다 레벨업·골든 사과), 기록 TOP5 패널·초기화 2단계, D-pad 토글, 음소거, AdSense head·privacy 푸터·adMode=own·정책 문구
  · 정통 룰: 벽 충돌 → 즉시 게임오버 / 자기 몸통·꼬리 충돌 → 즉시 게임오버 / 사과 +10·+1칸 / 골든 사과 +50·+1칸 /
    5개마다 골든 사과 출현·8초 만료 / 10개마다 레벨업(tick 0.93배)
  · 입력: 180° 즉시 반전 차단, 빠른 2연속 입력 큐 버퍼(최대 2), 방향키·WASD·Space 일시정지·재시작
  · 결과: 1080×1350 결과 카드 PNG 저장·공유, game_start·game_finish·card_download·share·module_enter GA4 collect 204
  · pg_records_v1: 속도 모드별 TOP5(정렬·컷·다른 게임 데이터 보존), 초기화 버튼(2단계)
  · 모바일 375px: body.touch · 보드 스와이프(터치) 4방향 · 선택형 미니 D-pad(기본 숨김·토글·오른손 정렬·44px+) · 일시정지
  · 캔버스 픽셀: 초록 가든 보드 · 빨간 사과 · 눈(흰자·동공) · 초록 몸통 · 황금 사과

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_classic_snake.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_classic_snake.py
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
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-classic-snake-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-classic-snake-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8791)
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
    return page.evaluate("() => window.__classicSnakeDebug.snapshot()")


def dbg(page, js):
    return page.evaluate("() => window.__classicSnakeDebug." + js)


def set_state(page, s):
    return page.evaluate("(s) => window.__classicSnakeDebug.setState(s)", s)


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


PX_JS = """(args) => {
  const cv = document.getElementById('gameCanvas');
  const c = cv.getContext('2d');
  const sc = cv.width / 720;
  const x0 = Math.max(0, Math.round((args.cx - args.hw) * sc));
  const y0 = Math.max(0, Math.round((args.cy - args.hw) * sc));
  const w = Math.max(1, Math.round(args.hw * 2 * sc));
  const h = w;
  const d = c.getImageData(x0, y0, w, h).data;
  let n = d.length / 4, red = 0, white = 0, dark = 0, green = 0, yellow = 0, r = 0, g = 0, b = 0;
  for (let i = 0; i < d.length; i += 4) {
    const R = d[i], G = d[i + 1], B = d[i + 2];
    r += R; g += G; b += B;
    if (R > 150 && G < 125 && B < 135) red++;
    if (R > 222 && G > 222 && B > 205) white++;
    if (R < 70 && G < 70 && B < 70) dark++;
    if (G > R + 15 && G > 70) green++;
    if (R > 200 && G > 155 && B < 150) yellow++;
  }
  const norm = sc * sc;
  return {n: Math.round(n / norm), red: Math.round(red / norm), white: Math.round(white / norm), dark: Math.round(dark / norm),
          green: Math.round(green / norm), yellow: Math.round(yellow / norm),
          r: Math.round(r / n), g: Math.round(g / n), b: Math.round(b / n)};
}"""


def px(page, gx, gy, hw):
    return page.evaluate(PX_JS, {"cx": (gx + 0.5) * 36, "cy": (gy + 0.5) * 36, "hw": hw})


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


def clean_state(page, **kw):
    s = {"cells": [{"x": 5, "y": 10}, {"x": 4, "y": 10}, {"x": 3, "y": 10}], "dir": {"x": 1, "y": 0}, "queue": [],
         "apple": {"x": 0, "y": 0}, "golden": None, "score": 0, "foods": 0, "level": 1}
    s.update(kw)
    return set_state(page, s)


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

    checks["hub_cards_25"] = page.locator(".mcard").count() == 25
    checks["hub_live_4"] = page.locator(".mcard.live").count() == 4
    checks["hub_soon_21"] = page.locator(".mcard.soon").count() == 21
    checks["hub_summary_live4"] = ("LIVE 4" in page.inner_text("#homeSummary") and "준비중 21" in page.inner_text("#homeSummary"))

    cs = page.locator("#enter-classic-snake")
    checks["hub_classic_live_anchor"] = (cs.count() == 1 and cs.evaluate("e => e.tagName") == "A" and
                                         page.get_attribute("#enter-classic-snake", "href") == "classic-snake.html")
    checks["hub_classic_badge_live"] = (page.locator("#enter-classic-snake .badge.live").count() == 1 and
                                        page.locator("#enter-classic-snake .badge.soon").count() == 0 and
                                        page.inner_text("#enter-classic-snake .badge").strip().upper() == "LIVE")
    cs_text = page.inner_text("#enter-classic-snake")
    checks["hub_classic_live_copy"] = ("클래식 스네이크" in cs_text and "지금 클래식 룰 도전" in cs_text and
                                       "COMING SOON" not in cs_text.upper() and "준비 중" not in cs_text)
    checks["hub_classic_rule_hook"] = ("벽에 부딪히면 즉시 게임오버" in cs_text and "내 몸통에 부딪혀도 즉시 게임오버" in cs_text and
                                       "정통 클래식 룰" in cs_text and "3가지 속도 모드" in cs_text and "10개마다 레벨업" in cs_text)
    checks["hub_classic_chips"] = all(c in cs_text for c in ["벽·몸 충돌 즉시 게임오버", "속도 3모드", "스와이프·D-pad", "결과 카드 PNG"])
    checks["hub_classic_thumb_640"] = page.evaluate("""() => { const im = document.querySelector('#enter-classic-snake img');
      return !!im && im.getAttribute('src') === 'assets/home/thumb-classic-snake.webp' && im.complete && im.naturalWidth === 640 && im.naturalHeight === 480; }""")
    checks["hub_classic_arcade_second"] = page.evaluate("() => { const ids = Array.from(document.querySelectorAll('#cat-arcade .mcard')).map(e => e.getAttribute('data-card-id')); return ids[0] === 'tail-snake' && ids[1] === 'classic-snake'; }")
    checks["hub_hero_classic"] = (page.locator("#hero-classic-snake").count() == 1 and
                                  page.get_attribute("#hero-classic-snake", "href") == "classic-snake.html")
    checks["hub_enter_brain_unchanged"] = (page.get_attribute("#enterBrain", "href") == "brain-snap.html" and
                                           page.locator("#enterBrain .badge.live").count() == 1)
    checks["hub_enter_ladder_unchanged"] = (page.get_attribute("#enterLadder", "href") == "neon-ladder.html" and
                                            page.locator("#enterLadder .badge.live").count() == 1)
    checks["hub_enter_tail_unchanged"] = (page.get_attribute("#enter-tail-snake", "href") == "tail-cut-snake.html" and
                                          page.locator("#enter-tail-snake .badge.live").count() == 1)
    checks["hub_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    shot(page, bag, "cs_desktop_01_hub.png")
    page.click(".cat-chip[data-category='arcade']")
    page.wait_for_timeout(350)
    shot(page, bag, "cs_desktop_02_hub_arcade.png")
    page.click(".cat-chip[data-category='all']")
    page.wait_for_timeout(200)

    # ── 2. 허브 카드 클릭 → 클래식 스네이크 ──
    page.click("#enter-classic-snake")
    page.wait_for_url("**/classic-snake.html", timeout=8000)
    page.wait_for_timeout(700)
    checks["module_enter_classic_event"] = wait_event(page, bag, "module_enter", 1,
                                                      pred=lambda p: p.get("module") == "classic_snake" and p.get("source") == "hub")
    checks["cs_title"] = "클래식 스네이크" in page.title()
    ok, o = no_overflow(page)
    checks["cs_home_desktop_no_overflow"] = ok
    checks["cs_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    home_text = page.inner_text("body")
    checks["cs_policy_bad_copy_absent"] = (len(policy_issues(home_text)) == 0)
    checks["cs_policy_required_copy"] = all(r in home_text for r in REQ_COPY)
    checks["cs_footer_disclaimer"] = all(r in page.inner_text("footer") for r in REQ_COPY)
    checks["cs_meta_version"] = page.get_attribute("meta[name='version']", "content") == "v1.0.0"
    checks["cs_footer_version"] = "v1.0.0" in page.inner_text("footer")
    checks["cs_debug_version"] = dbg(page, "constants.VERSION") == "v1.0.0" and dbg(page, "constants.RENDER") == "classic-snake-v1.0.0"
    checks["cs_adsense_head_snippet"] = page.locator("head script[src*='adsbygoogle.js?client=ca-pub-3391503365418430']").count() == 1
    checks["cs_privacy_footer_link"] = page.locator("footer a[href='../privacy.html']").count() == 1
    checks["cs_hero_rules_copy"] = all(t in home_text for t in ["벽에 부딪히면 즉시 게임오버", "내 몸통·꼬리에 부딪혀도 즉시 게임오버", "관통도, 무적도 없는", "10개마다", "레벨업", "골든 사과"])
    checks["cs_home_banner_house"] = (page.locator("#bannerSlotHome .pg-banner").count() == 1)
    # Chae 추가 확정: 100% 무제한 플레이(횟수 제한·티켓 차감 없음) + Google 로그인 동기화 '곧 지원' 자리(비활성 안내)
    checks["cs_unlimited_copy"] = all(t in home_text for t in ["100% 무제한 플레이", "횟수 제한 없음", "티켓 차감 없음", "횟수 제한·티켓 차감 없이 몇 판이든 도전"])
    checks["cs_no_ticket_wallet"] = page.locator(".ticket-chip, #ticketChip, #walletAddBtn, .pg-wallet").count() == 0
    checks["cs_login_soon_placeholder"] = (page.locator("#screenHome .login-soon .soon-badge").count() == 1 and
                                            page.inner_text("#screenHome .login-soon .soon-badge").strip() == "곧 지원" and
                                            "Google 로그인" in page.inner_text("#screenHome .login-soon") and
                                            page.locator("#screenHome .login-soon button").count() == 0)

    checks["cs_modes_3"] = page.locator(".mode-btn").count() == 3
    m_modes = page.evaluate("() => Array.from(document.querySelectorAll('.mode-btn')).map(b => b.getAttribute('data-mode'))")
    checks["cs_mode_ids"] = m_modes == ["comfort", "classic", "speed"]
    checks["cs_default_mode_classic"] = (page.get_attribute(".mode-btn[data-mode='classic']", "aria-checked") == "true" and
                                         page.get_attribute(".mode-btn[data-mode='comfort']", "aria-checked") == "false" and
                                         page.get_attribute(".mode-btn[data-mode='speed']", "aria-checked") == "false")
    checks["cs_mode_texts"] = ("편안함" in page.inner_text(".mode-btn[data-mode='comfort']") and
                               "클래식" in page.inner_text(".mode-btn[data-mode='classic']") and
                               "기본" in page.inner_text(".mode-btn[data-mode='classic']") and
                               "스피드" in page.inner_text(".mode-btn[data-mode='speed']"))
    checks["cs_start_btn_classic"] = page.locator("#startBtn").is_visible() and "클래식 모드 시작" in page.inner_text("#startBtn")
    checks["cs_default_tick_constants"] = page.evaluate("() => window.__classicSnakeDebug.constants.BASE_TICK") == {"comfort": 190, "classic": 140, "speed": 100}
    checks["cs_rules_count"] = page.locator(".rules li").count() >= 6
    rules_text = page.inner_text(".rules")
    checks["cs_rules_copy"] = all(t in rules_text for t in ["벽에 부딪히면 즉시 게임오버", "내 몸통·꼬리에 부딪히면 즉시 게임오버", "골든 사과", "10개마다 레벨업", "180°", "버퍼"])
    checks["cs_rules_unlimited"] = "100% 무제한 플레이" in rules_text and "티켓 차감 없이" in rules_text
    checks["cs_records_empty"] = page.locator("#recordList .rec-empty").count() == 1 and page.locator(".rec-tab").count() == 3
    checks["cs_records_reset_btn"] = page.locator("#resetRecordsBtn").count() == 1
    checks["cs_dpad_toggle_off_default"] = page.get_attribute("#dpadToggle", "aria-pressed") == "false"
    checks["cs_dpad_hidden_default"] = not page.locator("#dpad").is_visible()
    checks["cs_mute_default_off"] = page.get_attribute("#muteBtn", "aria-pressed") == "false"
    checks["cs_desktop_hint_touch_hidden"] = page.evaluate("() => Array.from(document.querySelectorAll('.key-row.touch-hint')).every(e => getComputedStyle(e).display === 'none')")
    checks["cs_desktop_hint_kbd_visible"] = page.evaluate("() => Array.from(document.querySelectorAll('.key-row.kbd-hint')).some(e => getComputedStyle(e).display !== 'none')")

    # 모드 전환 UI
    page.click(".mode-btn[data-mode='speed']"); page.wait_for_timeout(120)
    checks["cs_mode_switch_speed"] = "스피드 모드 시작" in page.inner_text("#startBtn") and page.get_attribute(".mode-btn[data-mode='speed']", "aria-checked") == "true"
    page.click(".mode-btn[data-mode='comfort']"); page.wait_for_timeout(120)
    checks["cs_mode_switch_comfort"] = "편안함 모드 시작" in page.inner_text("#startBtn")
    page.click(".mode-btn[data-mode='classic']"); page.wait_for_timeout(120)
    checks["cs_mode_switch_back_classic"] = "클래식 모드 시작" in page.inner_text("#startBtn")
    shot(page, bag, "cs_desktop_03_home.png")

    # ── 3. 클래식 시작 ──
    page.click("#startBtn")
    page.wait_for_timeout(150)
    s = snap(page)
    dbg(page, "setManual(true)")
    checks["play_started"] = s["screen"] == "play" and s["phase"] == "playing" and s["mode"] == "classic"
    checks["play_start_state"] = s["score"] == 0 and s["length"] == 3 and s["foods"] == 0 and s["level"] == 1 and s["dir"] == {"x": 1, "y": 0} and len(s["queue"]) == 0
    checks["play_start_tick_140"] = abs(s["tickMs"] - 140) < 0.01
    checks["play_hud_initial"] = page.inner_text("#hudScore").strip() == "0" and page.inner_text("#hudLen").strip() == "3" and page.inner_text("#hudLevel").strip() == "1" and "클래식" in page.inner_text("#hudMode")
    checks["cs_canvas_touch_action_none"] = page.evaluate("() => getComputedStyle(document.getElementById('gameCanvas')).touchAction === 'none' && getComputedStyle(document.getElementById('stageWrap')).touchAction === 'none'")
    checks["game_start_event"] = wait_event(page, bag, "game_start", 1, pred=lambda p: p.get("mode") == "classic" and p.get("ad_mode") == "own")

    # ── 4. 입력: 180° 반전 차단 + 2연속 입력 버퍼 ──
    clean_state(page)
    page.keyboard.press("ArrowLeft"); page.wait_for_timeout(60)
    s = snap(page)
    checks["input_180_blocked"] = s["dir"] == {"x": 1, "y": 0} and len(s["queue"]) == 0
    page.keyboard.press("ArrowRight"); page.wait_for_timeout(60)
    checks["input_same_dir_ignored"] = len(snap(page)["queue"]) == 0
    page.keyboard.press("ArrowUp"); page.wait_for_timeout(40)
    page.keyboard.press("ArrowLeft"); page.wait_for_timeout(60)
    s = snap(page)
    checks["input_buffer_two"] = len(s["queue"]) == 2 and s["queue"][0] == {"x": 0, "y": -1} and s["queue"][1] == {"x": -1, "y": 0}
    page.keyboard.press("ArrowDown"); page.wait_for_timeout(60)
    checks["input_buffer_max2"] = len(snap(page)["queue"]) == 2
    dbg(page, "step(1)")
    s = snap(page)
    checks["input_buffer_applied_up"] = s["dir"] == {"x": 0, "y": -1} and len(s["queue"]) == 1 and s["cells"][0] == {"x": 5, "y": 9}
    dbg(page, "step(1)")
    s = snap(page)
    checks["input_buffer_applied_left"] = s["dir"] == {"x": -1, "y": 0} and len(s["queue"]) == 0 and s["cells"][0] == {"x": 4, "y": 9}
    clean_state(page)
    page.keyboard.press("s"); page.wait_for_timeout(60)
    checks["input_wasd_down"] = snap(page)["queue"] == [{"x": 0, "y": 1}]
    clean_state(page)
    page.keyboard.press("a"); page.wait_for_timeout(60)
    checks["input_wasd_left_180_blocked"] = len(snap(page)["queue"]) == 0

    # ── 5. 벽 충돌 → 즉시 게임오버 + 결과 카드 ──
    clean_state(page, cells=[{"x": 19, "y": 10}, {"x": 18, "y": 10}, {"x": 17, "y": 10}], dir={"x": 1, "y": 0})
    dbg(page, "step(1)")
    page.wait_for_timeout(150)
    s = snap(page)
    checks["wall_crash_gameover"] = s["phase"] == "over" and s["crashCause"] == "wall"
    checks["wall_crash_result_screen"] = s["screen"] == "result" and s["result"] is not None and s["result"]["cause"] == "wall"
    checks["wall_result_kicker"] = "벽 충돌" in page.inner_text("#resultKicker")
    checks["wall_result_subtitle"] = "벽에 부딪혀 즉시 게임오버" in page.inner_text("#resultSubtitle")
    checks["wall_result_detail"] = page.inner_text("#resCause").strip() == "벽 충돌" and page.inner_text("#resModeName").strip() == "클래식"
    checks["result_unlimited_tip"] = "무제한" in page.inner_text(".res-tip") and "티켓 차감 없음" in page.inner_text(".res-tip")
    checks["game_finish_wall_event"] = wait_event(page, bag, "game_finish", 1, pred=lambda p: p.get("cause") == "wall" and p.get("mode") == "classic" and p.get("score") == "0")
    card_size, card_bytes = save_card(page, bag, "cs_desktop_result_card.png")
    checks["result_card_png_1080x1350"] = card_size == (1080, 1350) and card_bytes > 40000
    checks["result_canvas_attrs"] = page.evaluate("() => { const c = document.getElementById('resultCanvas'); return c.width === 1080 && c.height === 1350; }")
    n_dl = len(bag.downloads)
    page.click("#saveCardBtn")
    page.wait_for_timeout(700)
    checks["save_card_downloads_png"] = len(bag.downloads) == n_dl + 1 and bag.downloads[-1]["filename"].endswith(".png")
    dl_ok = False
    if len(bag.downloads) > n_dl and bag.downloads[-1].get("path"):
        try:
            im = Image.open(bag.downloads[-1]["path"])
            dl_ok = im.size == (1080, 1350) and bag.downloads[-1]["size"] > 40000
        except Exception:
            dl_ok = False
    checks["save_card_file_png_ok"] = dl_ok
    checks["card_download_event"] = wait_event(page, bag, "card_download", 1, pred=lambda p: p.get("content") == "result_card")
    n_dl = len(bag.downloads)
    page.click("#shareBtn")
    page.wait_for_timeout(900)
    checks["share_event"] = wait_event(page, bag, "share", 1, pred=lambda p: p.get("content") == "result_card")
    checks["share_fallback_download"] = len(bag.downloads) >= n_dl + 1
    shot(page, bag, "cs_desktop_04_result.png")

    # 결과 → 홈 → 다시 시작
    page.click("#resultHomeBtn"); page.wait_for_timeout(200)
    checks["result_home_btn"] = snap(page)["screen"] == "home"

    # ── 6. 자기 몸통·꼬리 충돌 → 즉시 게임오버 ──
    page.click("#startBtn"); page.wait_for_timeout(120)
    checks["restart_after_result"] = snap(page)["screen"] == "play" and snap(page)["phase"] == "playing"
    clean_state(page, cells=[{"x": 7, "y": 5}, {"x": 6, "y": 5}, {"x": 5, "y": 5}, {"x": 5, "y": 6}, {"x": 6, "y": 6}, {"x": 7, "y": 6}, {"x": 8, "y": 6}, {"x": 8, "y": 5}], dir={"x": 0, "y": 1})
    dbg(page, "step(1)")
    page.wait_for_timeout(150)
    s = snap(page)
    checks["self_body_collision_gameover"] = s["phase"] == "over" and s["crashCause"] == "self" and s["screen"] == "result"
    checks["self_result_kicker"] = "몸통 충돌" in page.inner_text("#resultKicker") and "내 몸통에 부딪혀 즉시 게임오버" in page.inner_text("#resultSubtitle")
    checks["game_finish_self_event"] = wait_event(page, bag, "game_finish", 1, pred=lambda p: p.get("cause") == "self" and p.get("mode") == "classic")
    page.click("#resultHomeBtn"); page.wait_for_timeout(200)

    # 꼬리 칸(이동 직전 꼬리)으로 들어가도 즉시 게임오버 — 엄격 룰
    page.click("#startBtn"); page.wait_for_timeout(120)
    clean_state(page, cells=[{"x": 5, "y": 5}, {"x": 4, "y": 5}, {"x": 3, "y": 5}, {"x": 3, "y": 6}, {"x": 4, "y": 6}, {"x": 5, "y": 6}], dir={"x": 0, "y": 1})
    dbg(page, "step(1)")
    page.wait_for_timeout(150)
    s = snap(page)
    checks["self_tail_collision_gameover"] = s["phase"] == "over" and s["crashCause"] == "self"
    page.click("#resultHomeBtn"); page.wait_for_timeout(200)

    # ── 7. 사과·골든 사과·레벨업 ──
    page.click("#startBtn"); page.wait_for_timeout(120)
    clean_state(page, apple={"x": 6, "y": 10})
    dbg(page, "step(1)")
    s = snap(page)
    checks["eat_apple_score10"] = s["score"] == 10
    checks["eat_apple_len4"] = s["length"] == 4 and s["cells"][0] == {"x": 6, "y": 10}
    checks["eat_apple_foods1_level1"] = s["foods"] == 1 and s["level"] == 1 and abs(s["tickMs"] - 140) < 0.01
    checks["eat_apple_respawn_free"] = (s["apple"] is not None and s["apple"] != {"x": 6, "y": 10} and
                                        not any(c == s["apple"] for c in s["cells"]))
    checks["eat_apple_particles"] = s["particles"] > 0
    clean_state(page, apple={"x": 6, "y": 10}, score=40, foods=4)
    dbg(page, "step(1)")
    s = snap(page)
    checks["golden_spawn_after5"] = (s["foods"] == 5 and s["golden"] is not None and s["golden"]["max"] == 8000 and
                                     s["golden"]["left"] > 7900 and s["golden"] not in s["cells"] and s["golden"] != s["apple"])
    clean_state(page, apple={"x": 0, "y": 0}, golden={"x": 6, "y": 10, "left": 8000}, score=10, foods=1)
    dbg(page, "step(1)")
    s = snap(page)
    checks["eat_golden_plus50"] = s["score"] == 60
    checks["eat_golden_len4_cleared"] = s["length"] == 4 and s["foods"] == 2 and s["golden"] is None
    clean_state(page, apple={"x": 19, "y": 19}, golden={"x": 15, "y": 10, "left": 500}, score=50, foods=5)
    dbg(page, "advance(600)")
    s = snap(page)
    checks["golden_expires"] = s["golden"] is None and s["phase"] == "playing" and s["cells"][0]["x"] == 9
    clean_state(page, apple={"x": 6, "y": 10}, score=90, foods=9, level=1)
    dbg(page, "step(1)")
    s = snap(page)
    checks["levelup_foods10_level2"] = s["foods"] == 10 and s["level"] == 2 and s["score"] == 100
    checks["levelup_tick_decreases"] = s["tickMs"] < 140 and abs(s["tickMs"] - round(140 * 0.93, 2)) < 0.05
    checks["levelup_floater"] = s["floaters"] > 0
    clean_state(page, apple={"x": 6, "y": 10}, score=190, foods=19, level=2)
    dbg(page, "step(1)")
    s = snap(page)
    checks["levelup_foods20_level3"] = s["foods"] == 20 and s["level"] == 3 and abs(s["tickMs"] - round(140 * 0.93 * 0.93, 2)) < 0.05
    shot(page, bag, "cs_desktop_05_play.png")

    # 부드러운 보간 파이프라인: 1틱 스텝 후 남은 acc 비율로 head 보간
    clean_state(page, apple={"x": 19, "y": 19})
    dbg(page, "advance(210)")
    s = snap(page)
    checks["interp_mid_tick_acc70"] = s["cells"][0] == {"x": 6, "y": 10} and abs(s["acc"] - 70) <= 2

    # ── 8. 캔버스 픽셀 ──
    clean_state(page, cells=[{"x": 8, "y": 10}, {"x": 7, "y": 10}, {"x": 6, "y": 10}, {"x": 5, "y": 10}], apple={"x": 10, "y": 10}, golden={"x": 12, "y": 10, "left": 6000})
    dbg(page, "repaint()")
    pb = px(page, 2, 2, 10); pa = px(page, 10, 10, 15); ph = px(page, 8, 10, 18); pd = px(page, 6, 10, 15); pgold = px(page, 12, 10, 17)
    checks["_px_measure"] = {"bg": pb, "apple": pa, "head": ph, "body": pd, "golden": pgold}
    checks["px_board_green"] = pb["g"] > pb["r"] + 8 and pb["g"] > 30
    checks["px_apple_red"] = pa["red"] > 60
    checks["px_head_eyes_white"] = ph["white"] > 30
    checks["px_head_pupil_dark"] = ph["dark"] > 10
    checks["px_body_green"] = pd["green"] > 100
    checks["px_golden_yellow"] = pgold["yellow"] > 40

    # ── 9. 일시정지·재개·Space·D-pad·음소거 ──
    clean_state(page)
    page.click("#pauseBtn"); page.wait_for_timeout(100)
    s = snap(page)
    checks["pause_btn_pauses"] = s["phase"] == "paused" and page.locator("#pauseOverlay").is_visible()
    dbg(page, "advance(500)")
    checks["paused_no_progress"] = snap(page)["cells"][0] == {"x": 5, "y": 10}
    page.click("#resumeBtn"); page.wait_for_timeout(100)
    checks["resume_btn_resumes"] = snap(page)["phase"] == "playing" and not page.locator("#pauseOverlay").is_visible()
    page.evaluate("() => { if (document.activeElement) document.activeElement.blur(); }")
    page.keyboard.press("Space"); page.wait_for_timeout(100)
    checks["space_pauses"] = snap(page)["phase"] == "paused"
    page.keyboard.press("Space"); page.wait_for_timeout(100)
    checks["space_resumes"] = snap(page)["phase"] == "playing"
    clean_state(page)
    page.click("#dpadBtnPlay"); page.wait_for_timeout(100)
    checks["dpad_toggle_on_desktop"] = page.locator("#dpad").is_visible() and page.get_attribute("#dpadBtnPlay", "aria-pressed") == "true"
    page.click(".dpad-btn[data-dir='down']"); page.wait_for_timeout(80)
    checks["dpad_btn_queues_down"] = snap(page)["queue"] == [{"x": 0, "y": 1}]
    page.click("#dpadBtnPlay"); page.wait_for_timeout(100)
    checks["dpad_toggle_off_desktop"] = not page.locator("#dpad").is_visible()
    page.click("#muteBtn"); page.wait_for_timeout(80)
    checks["mute_toggle_on"] = page.get_attribute("#muteBtn", "aria-pressed") == "true" and snap(page)["muted"] is True
    page.click("#muteBtn"); page.wait_for_timeout(80)
    checks["mute_toggle_off"] = page.get_attribute("#muteBtn", "aria-pressed") == "false" and snap(page)["muted"] is False

    # ── 10. 속도 모드 3종 tick ──
    page.click("#pauseBtn"); page.wait_for_timeout(80)
    page.click("#pauseQuitBtn"); page.wait_for_timeout(150)
    checks["pause_quit_home"] = snap(page)["screen"] == "home"
    ticks = {}
    for mode in ["comfort", "speed", "classic"]:
        page.click(f".mode-btn[data-mode='{mode}']"); page.wait_for_timeout(80)
        page.click("#startBtn"); page.wait_for_timeout(100)
        s = snap(page)
        ticks[mode] = s["tickMs"]
        checks[f"mode_{mode}_tick"] = s["mode"] == mode and abs(s["tickMs"] - {"comfort": 190, "classic": 140, "speed": 100}[mode]) < 0.01
        checks[f"game_start_event_{mode}"] = wait_event(page, bag, "game_start", 1, pred=lambda p, m=mode: p.get("mode") == m and p.get("ad_mode") == "own")
        dbg(page, "setManual(true)")
        page.click("#pauseBtn"); page.wait_for_timeout(80)
        page.click("#pauseQuitBtn"); page.wait_for_timeout(120)
    checks["_mode_ticks"] = ticks
    checks["speed_order"] = ticks["comfort"] > ticks["classic"] > ticks["speed"]

    # ── 11. pg_records_v1: 모드별 TOP5·정렬·컷·다른 게임 보존·초기화 ──
    dbg(page, "setManual(true)")
    for scv in [30, 60, 20, 50, 40, 70]:
        dbg(page, "start('classic')")
        set_state(page, {"cells": [{"x": 19, "y": 10}, {"x": 18, "y": 10}, {"x": 17, "y": 10}], "dir": {"x": 1, "y": 0}, "queue": [],
                         "apple": {"x": 0, "y": 0}, "golden": None, "score": scv, "foods": scv // 10, "level": 1})
        dbg(page, "step(1)")
    store = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1'))")
    checks["_records_store"] = {k: store.get("games", {}).get("classic_snake", {}).get(k) for k in ("comfort", "classic", "speed")}
    checks["records_schema"] = bool(store) and "games" in store and "classic_snake" in store["games"]
    cl = store["games"]["classic_snake"]["classic"]
    checks["records_top5_len5"] = len(cl) == 5
    checks["records_sorted_desc"] = [r["score"] for r in cl] == [70, 60, 50, 40, 30]
    checks["records_dropped_lowest"] = all(r["score"] != 20 for r in cl)
    checks["records_modes_present"] = all(k in store["games"]["classic_snake"] for k in ("comfort", "classic", "speed"))
    # 다른 게임 데이터 보존
    page.evaluate("""() => { const k='pg_records_v1'; const o=JSON.parse(localStorage.getItem(k)||'{}'); o.games=o.games||{}; o.games.other_game={best:123}; localStorage.setItem(k, JSON.stringify(o)); }""")
    dbg(page, "start('classic')")
    set_state(page, {"cells": [{"x": 19, "y": 10}, {"x": 18, "y": 10}, {"x": 17, "y": 10}], "dir": {"x": 1, "y": 0}, "queue": [],
                     "apple": {"x": 0, "y": 0}, "golden": None, "score": 80, "foods": 8, "level": 1})
    dbg(page, "step(1)")
    store = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1'))")
    checks["records_other_game_preserved"] = store.get("games", {}).get("other_game") == {"best": 123}
    checks["records_new_top_first_80"] = store["games"]["classic_snake"]["classic"][0]["score"] == 80
    checks["records_capped_5_after_add"] = len(store["games"]["classic_snake"]["classic"]) == 5
    # 기록 UI
    page.click("#resultHomeBtn"); page.wait_for_timeout(180)
    checks["records_ui_rows_5"] = page.locator("#recordList .rec-item").count() == 5
    checks["records_ui_first_80"] = "80" in page.inner_text("#recordList .rec-item:first-child") and "👑" in page.inner_text("#recordList .rec-item:first-child")
    page.click(".rec-tab[data-mode='comfort']"); page.wait_for_timeout(100)
    checks["records_tab_empty_comfort"] = page.locator("#recordList .rec-empty").count() == 1
    page.click(".rec-tab[data-mode='classic']"); page.wait_for_timeout(100)
    checks["records_tab_back_classic"] = page.locator("#recordList .rec-item").count() == 5
    # 초기화 2단계
    page.click("#resetRecordsBtn"); page.wait_for_timeout(100)
    mid = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1'))")
    checks["reset_first_click_arms_only"] = ("한 번 더" in page.inner_text("#resetRecordsBtn") and
                                             "classic_snake" in mid.get("games", {}))
    page.click("#resetRecordsBtn"); page.wait_for_timeout(150)
    after = page.evaluate("() => JSON.parse(localStorage.getItem('pg_records_v1'))")
    checks["reset_clears_classic_snake"] = "classic_snake" not in after.get("games", {})
    checks["reset_preserves_other_games"] = after.get("games", {}).get("other_game") == {"best": 123}
    checks["reset_ui_empty"] = page.locator("#recordList .rec-empty").count() == 1
    checks["reset_btn_text_back"] = "기록 초기화" in page.inner_text("#resetRecordsBtn")

    # 로컬 스크린샷(데스크톱 홈)
    shot(page, bag, "cs_desktop_06_home_after.png")

    ctx.close()
    return checks, bag


def cd_touch(cdp, t, x, y):
    cdp.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [] if t == "touchEnd" else [{"x": x, "y": y}]})


def swipe(page, cdp, x1, y1, x2, y2, steps=6):
    cd_touch(cdp, "touchStart", x1, y1)
    for i in range(1, steps + 1):
        cd_touch(cdp, "touchMove", x1 + (x2 - x1) * i / steps, y1 + (y2 - y1) * i / steps)
        page.wait_for_timeout(16)
    cd_touch(cdp, "touchEnd", x2, y2)
    page.wait_for_timeout(80)


def mobile_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 375, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=2, accept_downloads=True)
    page = ctx.new_page()
    bag.attach(page)
    cdp = ctx.new_cdp_session(page)
    page.goto(base + "classic-snake.html", wait_until="load")
    page.wait_for_timeout(700)

    ok, o = no_overflow(page)
    checks["mobile_home_no_overflow"] = ok
    checks["mobile_body_touch"] = page.evaluate("() => document.body.classList.contains('touch')")
    checks["mobile_touch_hint_visible"] = page.evaluate("""() => Array.from(document.querySelectorAll('.key-row.touch-hint')).some(e => getComputedStyle(e).display !== 'none') &&
      Array.from(document.querySelectorAll('.key-row.kbd-hint')).every(e => getComputedStyle(e).display === 'none')""")
    checks["mobile_modes_3_fit"] = page.locator(".mode-btn").count() == 3
    box_m = page.locator(".mode-btn").first.bounding_box()
    checks["mobile_mode_btn_width_ok"] = box_m is not None and box_m["width"] >= 95
    shot(page, bag, "cs_mobile_01_home.png")
    checks["mobile_dpad_default_hidden"] = not page.locator("#dpad").is_visible() and page.get_attribute("#dpadToggle", "aria-pressed") == "false"
    checks["mobile_no_ticket_wallet"] = page.locator(".ticket-chip, #ticketChip, #walletAddBtn, .pg-wallet").count() == 0
    checks["mobile_unlimited_copy"] = "100% 무제한 플레이" in page.inner_text("#screenHome")

    page.click("#startBtn"); page.wait_for_timeout(150)
    s = snap(page)
    checks["mobile_play_started"] = s["screen"] == "play" and s["phase"] == "playing" and s["mode"] == "classic"
    dbg(page, "setManual(true)")
    tw = page.evaluate("() => window.innerWidth")
    sb = page.locator("#stageWrap").bounding_box()
    checks["_mobile_stage_box"] = {k: round(v, 1) for k, v in (sb or {}).items()}
    checks["mobile_stage_fits"] = sb is not None and sb["width"] >= 330 and sb["width"] <= tw and sb["x"] >= 0 and abs(sb["width"] - sb["height"]) <= 2
    checks["mobile_play_no_overflow"] = no_overflow(page)[0]
    cx = sb["x"] + sb["width"] / 2
    cy = sb["y"] + sb["height"] / 2
    swipe_dist = min(80, sb["width"] * 0.25)

    # 스와이프 ↑
    clean_state(page)
    swipe(page, cdp, cx, cy, cx, cy - swipe_dist)
    s = snap(page)
    checks["mobile_swipe_up_queued"] = s["queue"] == [{"x": 0, "y": -1}]
    dbg(page, "step(1)")
    s = snap(page)
    checks["mobile_swipe_up_applies"] = s["dir"] == {"x": 0, "y": -1} and s["cells"][0] == {"x": 5, "y": 9}
    # 스와이프 ←
    swipe(page, cdp, cx, cy, cx - swipe_dist, cy)
    s = snap(page)
    checks["mobile_swipe_left_queued"] = s["queue"] == [{"x": -1, "y": 0}]
    dbg(page, "step(1)")
    checks["mobile_swipe_left_applies"] = snap(page)["dir"] == {"x": -1, "y": 0}
    # 스와이프 → (현재 왼쪽 이동 중 → 180° 반전 차단)
    swipe(page, cdp, cx, cy, cx + swipe_dist, cy)
    s = snap(page)
    checks["mobile_swipe_180_blocked"] = len(s["queue"]) == 0 and s["dir"] == {"x": -1, "y": 0}
    # 스와이프 ↓
    swipe(page, cdp, cx, cy - swipe_dist, cx, cy + swipe_dist)
    checks["mobile_swipe_down_queued"] = snap(page)["queue"] == [{"x": 0, "y": 1}]
    clean_state(page)

    # D-pad 토글
    page.click("#dpadBtnPlay"); page.wait_for_timeout(120)
    checks["mobile_dpad_visible_after_toggle"] = page.locator("#dpad").is_visible() and page.get_attribute("#dpadBtnPlay", "aria-pressed") == "true"
    db = page.locator("#dpad").bounding_box()
    checks["mobile_dpad_right_aligned"] = db is not None and abs((db["x"] + db["width"]) - (sb["x"] + sb["width"])) <= 3 and db["x"] > tw / 2 - 60
    btn_box = page.locator(".dpad-btn").first.bounding_box()
    checks["mobile_dpad_btn_44"] = btn_box is not None and btn_box["width"] >= 44 and btn_box["height"] >= 44
    page.click(".dpad-btn[data-dir='down']"); page.wait_for_timeout(80)
    checks["mobile_dpad_down_queued"] = snap(page)["queue"] == [{"x": 0, "y": 1}]
    dbg(page, "step(1)")
    checks["mobile_dpad_down_applies"] = snap(page)["dir"] == {"x": 0, "y": 1}
    clean_state(page)
    page.click("#dpadPause"); page.wait_for_timeout(100)
    checks["mobile_dpad_pause"] = snap(page)["phase"] == "paused" and page.locator("#pauseOverlay").is_visible()
    page.click("#resumeBtn"); page.wait_for_timeout(100)
    checks["mobile_dpad_resume"] = snap(page)["phase"] == "playing"
    checks["mobile_play_no_overflow_paused_cycle"] = no_overflow(page)[0]
    page.click("#dpadBtnPlay"); page.wait_for_timeout(100)
    checks["mobile_dpad_toggle_off"] = not page.locator("#dpad").is_visible()

    # 모바일 화면 스크린샷용 보기 좋은 상태
    set_state(page, {"cells": [{"x": 12, "y": 10}, {"x": 11, "y": 10}, {"x": 10, "y": 10}, {"x": 9, "y": 10}, {"x": 9, "y": 11},
                              {"x": 9, "y": 12}, {"x": 8, "y": 12}, {"x": 7, "y": 12}, {"x": 6, "y": 12}, {"x": 5, "y": 12},
                              {"x": 4, "y": 12}, {"x": 4, "y": 13}],
                "dir": {"x": 1, "y": 0}, "queue": [], "apple": {"x": 15, "y": 9}, "golden": {"x": 16, "y": 12, "left": 6200},
                "score": 120, "foods": 6, "level": 1})
    dbg(page, "repaint()")
    page.wait_for_timeout(120)
    shot(page, bag, "cs_mobile_02_play.png", full_page=False)
    if TAG == "live":
        dl = os.path.join(WORKSPACE, "downloads", "classic-snake-375px.png")
        os.makedirs(os.path.dirname(dl), exist_ok=True)
        page.screenshot(path=dl, full_page=False)
        bag.screenshots.append("downloads/classic-snake-375px.png")
    elif os.environ.get("PG_MOBILE_SHOT"):
        page.screenshot(path=os.environ["PG_MOBILE_SHOT"], full_page=False)

    checks["mobile_console_clean"] = len(bag.console_errors) == 0 and len(bag.page_errors) == 0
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
    required = ["game_start", "game_finish", "card_download", "share", "module_enter"]
    result["events"] = {
        "desktop": ev_all[0],
        "mobile": ev_all[1],
        "combined_event_counts": combined_counts,
        "required_events_present": {n: combined_counts.get(n, 0) > 0 for n in required},
        "collect_204_all": all(e["collect_204"] for e in ev_all),
        "game_start_modes": sorted(set(p.get("mode") for p in ev_all[0]["game_start_params"] if p.get("mode"))),
        "game_finish_causes": sorted(set(p.get("cause") for p in ev_all[0]["game_finish_params"] if p.get("cause"))),
        "module_enter_ok": any(p.get("module") == "classic_snake" and p.get("source") == "hub" for p in ev_all[0]["module_enter_params"]),
    }
    result["screenshots"] = sorted(set(dbag.screenshots + mbag.screenshots))
    result["downloads"] = dbag.downloads + mbag.downloads
    result["console_errors"] = dbag.console_errors + mbag.console_errors
    result["page_errors"] = dbag.page_errors + mbag.page_errors
    result["bad_responses"] = dbag.bad_responses + mbag.bad_responses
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
        "game_finish_causes": result["events"]["game_finish_causes"],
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
