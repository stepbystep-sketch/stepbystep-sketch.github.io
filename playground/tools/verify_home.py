#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 ③ 6대 카테고리형 홈 전환 전수 검증 (Playwright, 2026-12-22)

검증 항목
  · JS 콘솔·페이지 에러 0 / 데스크톱 1280 · 모바일 375 가로 스크롤 0 / 같은 출처 리소스 200
  · 6대 카테고리(두뇌·이미지 / 내기·뽑기 / 아케이드 / 2인 대결 / 캐릭터·변환 놀이 / 박자·반응) = 메타데이터 배열 렌더
    (categories 6 · modules 24 = LIVE 2 + COMING SOON 22 · tools 7)
  · 카테고리 칩(전체 + 6개) 탭 필터: 클릭한 카테고리 블록만 표시 · aria-pressed · #cat-<id> 해시 · 안내 문구
  · LIVE 카드(#enterBrain/#enterLadder) · 히어로 바로가기(2) · 배너 → module_enter(brain_snap/neon_ladder, source hub)
  · COMING SOON 카드(22) 클릭·키보드 안내 토스트 + hub_module_click(status=soon) · 꼬리 절단 스네이크(다음 공개 1순위)
    · 군고구마 vs 찐감자 1:1 배구(신규) · 캐릭터·별명·관상 놀이터(코너3) · 네온 비트 타이밍 컷
  · 썸네일 24장 로드(640×480 WebP, 게으른 로딩 포함) · 카드 2열(375px)/4열(1280px)
  · 티켓 지갑·보상형 의향(own, purpose=hub)·오늘의 무료 티켓·오늘의 뇌정지 1초 컷 위젯·38문제 문구 그대로
  · 스텝바이스텝 미니 도구함 7개 링크(견적뚝딱·보기왕 골프 정산기 포함) + 실제 이동
  · GA4(G-958D5B9T8Y): hub_view / hub_category_select / hub_module_click(COMING SOON 카드) /
    module_enter(brain_snap·neon_ladder·hub_banner) / ticket_earn / reward_ad_intent → collect HTTP 204
    (탐색 중 페이지 이동 직전 이벤트는 gtag 비동기 전송으로 유실될 수 있어, 진입 계측은 기존처럼 module_enter 담당)
  · 모바일 375px: 2열 카드 그리드 · 터치 영역(칩 ≥44px) · 터치 필터 · 터치 진입 · 안내 토스트

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_home.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_home.py
"""
import functools
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import time
import urllib.parse

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
TAG = os.environ.get("PG_TAG") or "local"
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-home-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-home-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8795)
BASE_URL = os.environ.get("PG_BASE_URL")
EV_WAIT = 7000

CATS = ["brain", "bet", "arcade", "duel", "character", "beat"]
CAT_NAMES = {
    "brain": "두뇌·이미지", "bet": "내기·뽑기", "arcade": "아케이드",
    "duel": "2인 대결", "character": "캐릭터·변환 놀이", "beat": "박자·반응",
}
TOOL_HREFS = {
    "estimate-maker": "../estimate-maker.html",
    "bogeyking-settlement": "../bogeyking-golf-settlement.html",
    "golf-nbbang": "../1-golf-nbbang-calculator.html",
    "japan-golf-estimate": "../2-japan-golf-trip-estimator.html",
    "one-touch-putting": "../3-one-touch-putting-game.html",
    "dividend-tax": "../4-dividend-tax-calculator.html",
    "zombie-defense": "../zombie-defense.html",
}
BAD_COPY = ["잭팟", "꽝", "x5", "X5", "90%"]
REQ_COPY = [
    "무료 오락용", "유료 결제 없음", "현금/상품/경품 없음", "AI 생성 일러스트",
    "실제 IQ 측정이 아닌", "개인정보 수집·외부 전송", "매 판 새 문제 랜덤 출제 (38문제)",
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
    lines = [ln for ln in re.split(r"\r?\n", body) if ln.strip()]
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
    def __init__(self, origin):
        self.origin = origin
        self.console_errors = []
        self.page_errors = []
        self.batches = []
        self.collect_bodies = []
        self.screenshots = []
        self.responses = []

    def attach(self, page):
        page.on("console", lambda m: self.console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: self.page_errors.append(str(e) + " | " + (getattr(e, "stack", "") or "")))
        page.on("request", self._on_request)
        page.on("response", self._on_response)

    def _on_request(self, req):
        url = req.url
        if "/g/collect" in url or ("google-analytics.com" in url and "/collect" in url):
            try:
                self.collect_bodies.append(req.post_data or url)
            except Exception:
                pass
            entries = parse_collect_body(req)
            if entries:
                self.batches.append({"entries": entries, "status": None})

    def _on_response(self, resp):
        url = resp.url
        if "/g/collect" in url or ("google-analytics.com" in url and "/collect" in url):
            try:
                status = resp.status
            except Exception:
                return
            for b in self.batches:
                if b["status"] is None:
                    b["status"] = status
                    break
            return
        if url.startswith(self.origin):
            try:
                self.responses.append({"url": url, "status": resp.status})
            except Exception:
                pass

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
    issues = []
    for w in BAD_COPY:
        if w in text:
            issues.append(w)
    if "IQ 테스트" in text or "아이큐 측정" in text:
        issues.append("IQ test claim")
    for m in re.findall(r"IQ 측정.{0,6}", text):
        if not (m.startswith("IQ 측정이 아닌") or m.startswith("IQ 측정 아님")):
            issues.append("IQ 측정 not negated: " + m)
    return issues


def shot(page, bag, name, full_page=True):
    path = os.path.join(SHOT_DIR, name)
    page.screenshot(path=path, full_page=full_page)
    bag.screenshots.append(name)
    return path


def scroll_all(page, step=600, pause=90):
    """게으른 로딩 썸네일까지 모두 불러오도록 페이지를 끝까지 훑는다."""
    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_timeout(150)
    h = page.evaluate("() => document.documentElement.scrollHeight")
    y = 0
    while y < h:
        y += step
        page.evaluate("(y) => window.scrollTo(0, y)", y)
        page.wait_for_timeout(pause)
        h = page.evaluate("() => document.documentElement.scrollHeight")
    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_timeout(250)


def image_report(page):
    return page.evaluate("""() => {
      const imgs = Array.from(document.querySelectorAll('.mcard img'));
      return {
        total: imgs.length,
        loaded: imgs.filter(i => i.complete && i.naturalWidth > 0).length,
        size640x480: imgs.filter(i => i.naturalWidth === 640 && i.naturalHeight === 480).length,
        srcs: imgs.map(i => i.getAttribute('src'))
      };
    }""")


def desktop_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
    page = ctx.new_page()
    bag.attach(page)

    # ── 1. 홈 로드 (전체) ──
    page.goto(base, wait_until="load")
    page.wait_for_timeout(900)
    checks["hub_title"] = ("놀이터" in page.title() and "6대 카테고리" in page.title())
    ok, o = no_overflow(page)
    checks["hub_desktop_no_overflow"] = ok
    checks["hub_view_event"] = wait_event(
        page, bag, "hub_view", 1,
        pred=lambda p: p.get("page") == "hub" and p.get("ad_mode") == "own" and p.get("categories") == "6"
        and p.get("live") == "2" and p.get("soon") == "22")
    hub_text = page.inner_text("body")
    checks["hub_policy_text_clean"] = (len(policy_issues(hub_text)) == 0)
    checks["hub_required_copy"] = all(r in hub_text for r in REQ_COPY)
    checks["hub_random_pool_line"] = "매 판 새 문제 랜덤 출제 (38문제)" in hub_text

    data = page.evaluate("""() => {
      const H = window.PLAYGROUND_HOME || {};
      return {
        ci: (H.categories || []).map(c => c.id), cn: (H.categories || []).map(c => c.name),
        total: (H.modules || []).length,
        live: (H.modules || []).filter(m => m.status === 'live').length,
        soon: (H.modules || []).filter(m => m.status === 'soon').length,
        byCat: (H.modules || []).reduce((a, m) => { a[m.category] = (a[m.category] || 0) + 1; return a; }, {}),
        liveByCat: (H.modules || []).filter(m => m.status === 'live').reduce((a, m) => { a[m.category] = (a[m.category] || 0) + 1; return a; }, {}),
        tools: (H.tools || []).length
      };
    }""")
    checks["data_categories_6"] = data["ci"] == CATS and data["cn"] == [CAT_NAMES[c] for c in CATS]
    checks["data_modules_24"] = data["total"] == 24
    checks["data_live_2"] = data["live"] == 2
    checks["data_soon_22"] = data["soon"] == 22
    checks["data_per_category_4"] = all(data["byCat"].get(c) == 4 for c in CATS)
    checks["data_live_per_category"] = (data["liveByCat"].get("brain") == 1 and data["liveByCat"].get("bet") == 1
                                        and all(data["liveByCat"].get(c, 0) == 0 for c in ["arcade", "duel", "character", "beat"]))
    checks["data_tools_7"] = data["tools"] == 7

    # 칩
    checks["chips_7"] = page.locator(".cat-chip").count() == 7
    chip_cats = page.evaluate("() => Array.from(document.querySelectorAll('.cat-chip')).map(b => b.getAttribute('data-category'))")
    checks["chip_order_all_plus_6"] = chip_cats == ["all"] + CATS
    checks["chip_all_pressed_default"] = page.get_attribute(".cat-chip[data-category='all']", "aria-pressed") == "true"
    checks["chip_labels_match"] = all(
        CAT_NAMES[c] in page.inner_text(f".cat-chip[data-category='{c}']") for c in CATS)
    checks["chip_counts_4_each"] = all(
        page.inner_text(f".cat-chip[data-category='{c}'] .cc").strip() == "4" for c in CATS)
    checks["chip_all_count_24"] = page.inner_text(".cat-chip[data-category='all'] .cc").strip() == "24"
    checks["home_summary_text"] = ("LIVE 2" in page.inner_text("#homeSummary") and "준비중 22" in page.inner_text("#homeSummary"))
    checks["cat_hint_default"] = "카테고리를 누르면" in page.inner_text("#catHint")

    # 블록·카드
    checks["blocks_6"] = page.locator(".cat-block").count() == 6
    checks["blocks_all_visible"] = page.locator(".cat-block:visible").count() == 6
    checks["cards_24"] = page.locator(".mcard").count() == 24
    checks["cards_live_2"] = page.locator(".mcard.live").count() == 2
    checks["cards_soon_22"] = page.locator(".mcard.soon").count() == 22
    checks["soon_badges_22"] = page.locator(".mcard.soon .badge.soon").count() == 22
    checks["live_badges_2"] = page.locator(".mcard.live .badge.live").count() == 2
    checks["block_counts"] = all(
        page.locator(f".cat-block[data-category='{c}'] .mcard").count() == 4 for c in CATS)
    checks["block_head_live_counts"] = (
        "LIVE 1" in page.inner_text("#cat-brain .cat-counts") and "LIVE 1" in page.inner_text("#cat-bet .cat-counts")
        and "LIVE 0" in page.inner_text("#cat-arcade .cat-counts") and "LIVE 0" in page.inner_text("#cat-beat .cat-counts"))

    # LIVE 카드 (기존 진입점 ID 유지)
    checks["enterBrain_live_brain_snap"] = (
        page.locator("#enterBrain.mcard.live .badge.live").count() == 1
        and page.get_attribute("#enterBrain", "href") == "brain-snap.html"
        and "뇌정지 1초 컷" in page.inner_text("#enterBrain"))
    checks["enterLadder_live_neon_ladder"] = (
        page.locator("#enterLadder.mcard.live .badge.live").count() == 1
        and page.get_attribute("#enterLadder", "href") == "neon-ladder.html"
        and "네온 비트 사다리 러시" in page.inner_text("#enterLadder"))
    ladder_text = page.inner_text("#enterLadder")
    checks["enterLadder_copy"] = ("지금 뽑기 시작" in ladder_text and "COMING SOON" not in ladder_text.upper())
    checks["hero_live_2"] = (
        page.locator(".hero-live a").count() == 2
        and page.get_attribute("#heroBrain", "href") == "brain-snap.html"
        and page.get_attribute("#heroLadder", "href") == "neon-ladder.html")

    # 예정/준비중 코너 식별
    snake = page.inner_text("[data-card-id='tail-snake']")
    checks["soon_tail_snake_card"] = ("꼬리 절단 스네이크" in snake and "COMING SOON" in snake.upper()
                                      and "다음 공개 1순위" in snake and "1등 거대 지렁이" in snake)
    checks["soon_tail_snake_in_arcade"] = page.locator("#cat-arcade [data-card-id='tail-snake']").count() == 1
    volley = page.inner_text("[data-card-id='sweetpotato-volley']")
    checks["soon_sweetpotato_volley_card"] = ("군고구마 vs 찐감자 1:1 배구" in volley and "신규 카테고리" in volley)
    checks["soon_sweetpotato_in_duel"] = page.locator("#cat-duel [data-card-id='sweetpotato-volley']").count() == 1
    charplay = page.inner_text("[data-card-id='character-play']")
    checks["soon_character_play_card"] = ("캐릭터·별명·관상 놀이터" in charplay and "코너3" in charplay
                                          and "무사진" in charplay)
    checks["soon_character_play_in_character"] = page.locator("#cat-character [data-card-id='character-play']").count() == 1
    checks["soon_beat_timing_card"] = page.locator("#cat-beat [data-card-id='beat-timing']").count() == 1

    # 지갑·오늘의 위젯
    checks["hub_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    checks["hub_ticket_initial_zero"] = page.inner_text("#ticketBalance").strip() == "0"
    checks["hub_wallet_note_has_ladder_rule"] = "코너2 사다리 완주" in page.inner_text("#walletNote")
    checks["hub_wallet_note_has_brain_rule"] = "코너1 정답" in page.inner_text("#walletNote")
    checks["hub_today_stats_initial"] = (
        page.inner_text("#statStreak").strip() == "0" and page.inner_text("#statBest").strip() == "–"
        and page.inner_text("#statTickets").strip() == "0")

    # 도구함
    checks["tool_links_7"] = page.locator(".tool-link").count() == 7
    checks["tool_hrefs"] = page.evaluate("""() => {
      const out = {}; document.querySelectorAll('.tool-link').forEach(a => { out[a.getAttribute('data-tool')] = a.getAttribute('href'); });
      return out;
    }""") == TOOL_HREFS
    tool_text = page.inner_text("#toolList")
    checks["tools_include_estimate_bogeyking"] = ("견적뚝딱" in tool_text and "보기왕 골프 정산기" in tool_text
                                                 and "골프·모임 N빵 정산기" in tool_text and "1분 원터치 퍼팅" in tool_text)
    checks["tools_section_label"] = "스텝바이스텝 미니 도구함" in page.inner_text(".tools-section")

    # 썸네일 24장 (게으른 로딩 포함) — 먼저 끝까지 스크롤
    scroll_all(page)
    imgs = image_report(page)
    checks["images_24_total"] = imgs["total"] == 24
    checks["images_24_loaded"] = imgs["loaded"] == 24
    checks["images_24_size_640x480"] = imgs["size640x480"] == 24
    checks["images_distinct_srcs"] = len(set(imgs["srcs"])) == 24
    checks["images_no_ext_remote"] = all(not s.startswith("http") for s in imgs["srcs"])

    shot(page, bag, "home_desktop_01_all.png", full_page=True)
    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_timeout(200)
    shot(page, bag, "home_desktop_02_top_viewport.png", full_page=False)

    # ── 2. 카테고리 필터 ──
    for cat in ["arcade", "character", "brain", "bet", "duel", "beat"]:
        page.click(f".cat-chip[data-category='{cat}']")
        page.wait_for_timeout(250)
        vis = page.locator(".cat-block:visible")
        checks[f"filter_{cat}_only_block"] = (vis.count() == 1 and vis.first.get_attribute("data-category") == cat)
        checks[f"filter_{cat}_pressed"] = (
            page.get_attribute(f".cat-chip[data-category='{cat}']", "aria-pressed") == "true"
            and page.get_attribute(".cat-chip[data-category='all']", "aria-pressed") == "false")
        checks[f"filter_{cat}_hash"] = page.evaluate("() => location.hash") == f"#cat-{cat}"
        checks[f"filter_{cat}_hint"] = CAT_NAMES[cat] in page.inner_text("#catHint")
        checks[f"filter_{cat}_event"] = wait_event(
            page, bag, "hub_category_select", 1,
            pred=lambda p, c=cat: p.get("category") == c and p.get("source") == "chip")
        ok, o = no_overflow(page)
        checks[f"filter_{cat}_no_overflow"] = ok
        if cat == "arcade":
            checks["filter_arcade_hint_soon"] = "준비 중" in page.inner_text("#catHint")
            checks["filter_arcade_cards_4"] = page.locator(".cat-block:visible .mcard").count() == 4
            shot(page, bag, "home_desktop_03_filter_arcade.png", full_page=True)
        if cat == "character":
            shot(page, bag, "home_desktop_04_filter_character.png", full_page=True)
        if cat == "brain":
            checks["filter_brain_live_1"] = page.locator(".cat-block:visible .mcard.live").count() == 1

    page.click(".cat-chip[data-category='all']")
    page.wait_for_timeout(250)
    checks["filter_all_blocks_visible"] = page.locator(".cat-block:visible").count() == 6
    checks["filter_all_hash_cleared"] = page.evaluate("() => location.hash") == ""
    checks["filter_all_event"] = wait_event(
        page, bag, "hub_category_select", 1,
        pred=lambda p: p.get("category") == "all" and p.get("count") == "24" and p.get("live") == "2")
    cat_events = [e["props"].get("category") for e in bag.events("hub_category_select")]
    checks["filter_events_all_6_plus_all"] = all(c in cat_events for c in CATS + ["all"])

    # 해시 딥링크 (#cat-duel) — 새 페이지에서 바로 필터 적용
    page2 = ctx.new_page()
    bag.attach(page2)
    before_cnt = len(bag.events("hub_category_select"))
    page2.goto(base + "#cat-duel", wait_until="load")
    page2.wait_for_timeout(600)
    vis2 = page2.locator(".cat-block:visible")
    checks["deeplink_duel_only"] = (vis2.count() == 1 and vis2.first.get_attribute("data-category") == "duel")
    checks["deeplink_duel_pressed"] = page2.get_attribute(".cat-chip[data-category='duel']", "aria-pressed") == "true"
    checks["deeplink_duel_no_select_event"] = len(bag.events("hub_category_select")) == before_cnt
    checks["deeplink_no_overflow"] = no_overflow(page2)[0]
    page2.close()

    # ── 3. COMING SOON 카드 안내(클릭·키보드) ──
    page.locator("[data-card-id='tail-snake']").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    page.click("[data-card-id='tail-snake']")
    page.wait_for_timeout(350)
    checks["soon_click_toast"] = page.locator("#pgToast.show").count() == 1 and "꼬리 절단 스네이크" in page.inner_text("#pgToast")
    checks["soon_click_no_nav"] = page.url.rstrip("/") == base.rstrip("/") or page.url.rstrip("/").endswith("/playground")
    checks["soon_click_event"] = wait_event(
        page, bag, "hub_module_click", 1,
        pred=lambda p: p.get("module") == "tail-snake" and p.get("category") == "arcade"
        and p.get("status") == "soon" and p.get("placement") == "card")
    page.locator("[data-card-id='reflex-button']").focus()
    page.keyboard.press("Enter")
    page.wait_for_timeout(300)
    checks["soon_keyboard_event"] = wait_event(
        page, bag, "hub_module_click", 1,
        pred=lambda p: p.get("module") == "reflex-button" and p.get("status") == "soon")
    checks["soon_keyboard_toast"] = "0.01초 눈치 버튼" in page.inner_text("#pgToast")

    # ── 4. 지갑: 보상형 의향(own) + 무료 티켓 ──
    page.evaluate("() => window.scrollTo(0, 0)")
    page.click("#rewardAdBtn")
    page.wait_for_timeout(300)
    checks["hub_reward_ad_intent"] = wait_event(
        page, bag, "reward_ad_intent", 1,
        pred=lambda p: p.get("ad_mode") == "own" and p.get("purpose") == "hub")
    checks["hub_reward_ad_no_grant_own"] = page.inner_text("#ticketBalance").strip() == "0"
    checks["hub_reward_modal_open"] = page.locator("#infoModal.open").count() == 1
    page.click("#infoModalOk")
    page.click("#freeAltBtn")
    page.wait_for_timeout(300)
    checks["hub_free_alt_granted"] = page.inner_text("#ticketBalance").strip() == "1"
    checks["hub_free_alt_event"] = wait_event(
        page, bag, "ticket_earn", 1, pred=lambda p: p.get("reason") == "free_alt")
    checks["hub_stat_tickets_1"] = page.inner_text("#statTickets").strip() == "1"

    # ── 5. 도구함 링크 클릭 (견적뚝딱) → hub_tool_click + 이동 ──
    page.locator(".tool-link[data-tool='estimate-maker']").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    page.click(".tool-link[data-tool='estimate-maker']")
    try:
        page.wait_for_url("**/estimate-maker.html", timeout=8000)
        checks["tool_click_navigates_estimate"] = True
    except Exception:
        checks["tool_click_navigates_estimate"] = False
    page.wait_for_load_state("load")
    checks["tool_destination_title"] = "견적" in page.title()
    page.go_back(wait_until="load")
    page.wait_for_timeout(700)
    checks["hub_back_after_tool"] = page.locator(".mcard").count() == 24
    checks["ticket_persisted_after_back"] = page.inner_text("#ticketBalance").strip() == "1"

    # ── 6. LIVE 진입: 히어로 → 뇌정지, 카드 → 사다리, 카드 → 뇌정지, 배너 → 뇌정지 ──
    page.click("#heroBrain")
    try:
        page.wait_for_url("**/brain-snap.html", timeout=8000)
        checks["hero_brain_navigates"] = True
    except Exception:
        checks["hero_brain_navigates"] = False
    page.wait_for_load_state("load")
    page.wait_for_timeout(500)
    checks["hero_brain_module_enter"] = wait_event(
        page, bag, "module_enter", 1,
        pred=lambda p: p.get("module") == "brain_snap" and p.get("source") == "hub")
    checks["brain_wallet_persisted"] = page.inner_text("#ticketChip").strip() == "1"
    page.go_back(wait_until="load")
    page.wait_for_timeout(700)

    page.click("#enterLadder")
    try:
        page.wait_for_url("**/neon-ladder.html", timeout=8000)
        checks["card_ladder_navigates"] = True
    except Exception:
        checks["card_ladder_navigates"] = False
    page.wait_for_load_state("load")
    page.wait_for_timeout(500)
    checks["card_ladder_module_enter"] = wait_event(
        page, bag, "module_enter", 1,
        pred=lambda p: p.get("module") == "neon_ladder" and p.get("source") == "hub")
    checks["ladder_wallet_persisted"] = page.inner_text("#ticketChip").strip() == "1"
    page.go_back(wait_until="load")
    page.wait_for_timeout(700)

    page.click("#enterBrain")
    page.wait_for_url("**/brain-snap.html", timeout=8000)
    page.wait_for_load_state("load")
    page.wait_for_timeout(500)
    checks["card_brain_module_enter"] = wait_event(
        page, bag, "module_enter", 2,
        pred=lambda p: p.get("module") == "brain_snap" and p.get("source") == "hub")
    page.go_back(wait_until="load")
    page.wait_for_timeout(700)

    page.locator("#bannerHouseLink").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    page.click("#bannerHouseLink")
    page.wait_for_url("**/brain-snap.html", timeout=8000)
    page.wait_for_load_state("load")
    page.wait_for_timeout(500)
    checks["banner_module_enter"] = wait_event(
        page, bag, "module_enter", 1,
        pred=lambda p: p.get("module") == "brain_snap" and p.get("source") == "hub_banner")

    ctx.close()
    return checks


def mobile_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 375, "height": 812}, device_scale_factor=2,
                              is_mobile=True, has_touch=True)
    page = ctx.new_page()
    bag.attach(page)

    page.goto(base, wait_until="load")
    page.wait_for_timeout(900)
    checks["m_title"] = "놀이터" in page.title()
    ok, o = no_overflow(page)
    checks["m_home_no_overflow"] = ok
    checks["m_viewport_375"] = page.evaluate("() => window.innerWidth") == 375

    # 2열 카드 그리드 (375px)
    boxes = page.evaluate("""() => {
      const cards = Array.from(document.querySelectorAll('#cat-brain .mcard'));
      return cards.slice(0, 3).map(c => { const r = c.getBoundingClientRect(); return {x: r.x, y: r.y, w: r.width, h: r.height}; });
    }""")
    checks["m_cards_2col_same_row"] = (len(boxes) == 3 and abs(boxes[0]["y"] - boxes[1]["y"]) < 3
                                       and boxes[1]["x"] > boxes[0]["x"] + 100)
    checks["m_cards_2col_wrap"] = (boxes[2]["y"] > boxes[0]["y"] + 100)
    checks["m_card_width_2col"] = (150 <= boxes[0]["w"] <= 185)

    # 터치 영역 (칩 ≥44px, 히어로 버튼 ≥44px)
    sizes = page.evaluate("""() => ({
      chips: Array.from(document.querySelectorAll('.cat-chip')).map(b => b.getBoundingClientRect().height),
      hero: Array.from(document.querySelectorAll('.hero-live a')).map(b => b.getBoundingClientRect().height)
    })""")
    checks["m_chip_touch_44"] = all(h >= 44 for h in sizes["chips"])
    checks["m_hero_touch_44"] = all(h >= 44 for h in sizes["hero"])
    checks["m_cards_24"] = page.locator(".mcard").count() == 24

    scroll_all(page, step=500, pause=70)
    imgs = image_report(page)
    checks["m_images_24_loaded"] = imgs["total"] == 24 and imgs["loaded"] == 24 and imgs["size640x480"] == 24
    ok, o = no_overflow(page)
    checks["m_home_full_no_overflow"] = ok
    shot(page, bag, "home_mobile_01_all_full.png", full_page=True)
    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_timeout(250)
    shot(page, bag, "home_mobile_02_top_viewport.png", full_page=False)

    # 터치 필터: 아케이드
    page.locator(".cat-chip[data-category='arcade']").tap()
    page.wait_for_timeout(350)
    vis = page.locator(".cat-block:visible")
    checks["m_filter_arcade_only"] = (vis.count() == 1 and vis.first.get_attribute("data-category") == "arcade")
    checks["m_filter_arcade_event"] = wait_event(
        page, bag, "hub_category_select", 1, pred=lambda p: p.get("category") == "arcade")
    ok, o = no_overflow(page)
    checks["m_filter_arcade_no_overflow"] = ok
    checks["m_filter_arcade_hash"] = page.evaluate("() => location.hash") == "#cat-arcade"
    checks["m_filter_arcade_card_2col"] = page.evaluate("""() => {
      const cs = Array.from(document.querySelectorAll('#cat-arcade .mcard'));
      const r = cs.slice(0,2).map(c => c.getBoundingClientRect());
      return r.length === 2 && Math.abs(r[0].y - r[1].y) < 3 && r[1].x > r[0].x + 100;
    }""")
    shot(page, bag, "home_mobile_03_filter_arcade.png", full_page=True)

    # 모바일 칩 4개 이상은 숨김(카드 밀도) — LIVE 카드에서 확인
    page.locator(".cat-chip[data-category='all']").tap()
    page.wait_for_timeout(300)
    checks["m_filter_all_visible_6"] = page.locator(".cat-block:visible").count() == 6
    checks["m_chips_hidden_4plus"] = page.evaluate("""() => {
      const ul = document.querySelector('#enterBrain .chips');
      layer = Array.from(ul.querySelectorAll('li'));
      return layer.filter(li => getComputedStyle(li).display !== 'none').length <= 3;
    }""")
    checks["m_filter_all_event"] = wait_event(
        page, bag, "hub_category_select", 1, pred=lambda p: p.get("category") == "all")

    # COMING SOON 카드 탭 → 안내 토스트 (이동 없음)
    page.locator("[data-card-id='sweetpotato-volley']").scroll_into_view_if_needed()
    page.wait_for_timeout(250)
    page.locator("[data-card-id='sweetpotato-volley']").tap()
    page.wait_for_timeout(350)
    checks["m_soon_tap_toast"] = page.locator("#pgToast.show").count() == 1 and "군고구마 vs 찐감자" in page.inner_text("#pgToast")
    shot(page, bag, "home_mobile_04_soon_toast.png", full_page=False)
    checks["m_soon_tap_event"] = wait_event(
        page, bag, "hub_module_click", 1,
        pred=lambda p: p.get("module") == "sweetpotato-volley" and p.get("status") == "soon")

    # 터치 진입: 뇌정지 → 뒤로 → 사다리(히어로)
    page.locator("#enterBrain").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    page.locator("#enterBrain").tap()
    try:
        page.wait_for_url("**/brain-snap.html", timeout=8000)
        checks["m_enter_brain_navigates"] = True
    except Exception:
        checks["m_enter_brain_navigates"] = False
    page.wait_for_load_state("load")
    page.wait_for_timeout(500)
    checks["m_enter_brain_module_enter"] = wait_event(
        page, bag, "module_enter", 1,
        pred=lambda p: p.get("module") == "brain_snap" and p.get("source") == "hub")
    page.go_back(wait_until="load")
    page.wait_for_timeout(700)

    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_timeout(200)
    page.locator("#heroLadder").tap()
    try:
        page.wait_for_url("**/neon-ladder.html", timeout=8000)
        checks["m_hero_ladder_navigates"] = True
    except Exception:
        checks["m_hero_ladder_navigates"] = False
    page.wait_for_load_state("load")
    page.wait_for_timeout(500)
    checks["m_hero_ladder_module_enter"] = wait_event(
        page, bag, "module_enter", 1,
        pred=lambda p: p.get("module") == "neon_ladder" and p.get("source") == "hub")
    ok, o = no_overflow(page)
    checks["m_ladder_no_overflow"] = ok

    ctx.close()
    return checks


def summarize_events(bag):
    entries = bag.all_entries()
    counts = {}
    for e in entries:
        n = e.get("en") or "(none)"
        counts[n] = counts.get(n, 0) + 1
    statuses = {}
    for b in bag.batches:
        st = str(b["status"])
        statuses[st] = statuses.get(st, 0) + 1
    return {
        "event_counts": counts,
        "collect_statuses": statuses,
        "collect_204": (statuses.get("204", 0) > 0 and all(k == "204" for k in statuses.keys())),
        "category_select_params": [
            {"category": e["props"].get("category"), "source": e["props"].get("source"),
             "count": e["props"].get("count"), "live": e["props"].get("live")}
            for e in entries if e.get("en") == "hub_category_select"],
        "module_click_params": [
            {"module": e["props"].get("module"), "category": e["props"].get("category"),
             "status": e["props"].get("status"), "placement": e["props"].get("placement")}
            for e in entries if e.get("en") == "hub_module_click"],
        "tool_click_params": [
            {"tool": e["props"].get("tool"), "placement": e["props"].get("placement")}
            for e in entries if e.get("en") == "hub_tool_click"],
        "module_enter_params": [
            {"module": e["props"].get("module"), "source": e["props"].get("source")}
            for e in entries if e.get("en") == "module_enter"],
        "ticket_earn_reasons": [e["props"].get("reason") for e in entries if e.get("en") == "ticket_earn"],
        "reward_ad_intent_params": [
            {"ad_mode": e["props"].get("ad_mode"), "purpose": e["props"].get("purpose")}
            for e in entries if e.get("en") == "reward_ad_intent"],
        "hub_view_params": [
            {"page": e["props"].get("page"), "ad_mode": e["props"].get("ad_mode"),
             "home_version": e["props"].get("home_version"), "categories": e["props"].get("categories"),
             "live": e["props"].get("live"), "soon": e["props"].get("soon")}
            for e in entries if e.get("en") == "hub_view"][:3],
        "bad_same_origin_responses": [
            r for r in bag.responses if r["status"] >= 400],
        "same_origin_response_count": len(bag.responses),
    }


def main():
    srv = None
    base = BASE_URL or f"http://127.0.0.1:{PORT}/playground/"
    origin = "{0.scheme}://{0.netloc}".format(urllib.parse.urlparse(base))
    if not BASE_URL:
        srv = serve()
    result = {"tag": TAG, "base_url": base, "started_at": time.strftime("%Y-%m-%d %H:%M:%S"),
              "checks": {}, "events": {}, "screenshots": [], "console_errors": [], "page_errors": []}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        dbag = Bag(origin)
        dchecks = desktop_flow(browser, base, dbag)
        mbag = Bag(origin)
        mchecks = mobile_flow(browser, base, mbag)
        browser.close()

    all_checks = {}
    all_checks.update(dchecks)
    all_checks.update(mchecks)
    failed = [k for k, v in all_checks.items() if not k.startswith("_") and v is False]
    result["checks"] = all_checks
    result["failed_checks"] = failed
    result["all_passed"] = len(failed) == 0
    ev_all = [summarize_events(dbag), summarize_events(mbag)]
    combined_counts = {}
    for ev in ev_all:
        for k, v in ev["event_counts"].items():
            combined_counts[k] = combined_counts.get(k, 0) + v
    required = ["hub_view", "hub_category_select", "hub_module_click", "module_enter",
                "ticket_earn", "reward_ad_intent"]
    mod_enter_pairs = set()
    mod_click_status = set()
    cat_selected = set()
    for ev in ev_all:
        for m in ev["module_enter_params"]:
            mod_enter_pairs.add((m.get("module"), m.get("source")))
        for m in ev["module_click_params"]:
            mod_click_status.add((m.get("status"), m.get("placement")))
        for c in ev["category_select_params"]:
            cat_selected.add(c.get("category"))
    bad_responses = ev_all[0]["bad_same_origin_responses"] + ev_all[1]["bad_same_origin_responses"]
    result["events"] = {
        "desktop": ev_all[0],
        "mobile": ev_all[1],
        "combined_event_counts": combined_counts,
        "required_events_present": {n: combined_counts.get(n, 0) > 0 for n in required},
        "module_enter_pairs": sorted([list(x) for x in mod_enter_pairs]),
        "module_enter_both_modules_and_banner": (("brain_snap", "hub") in mod_enter_pairs
                                                    and ("neon_ladder", "hub") in mod_enter_pairs
                                                    and ("brain_snap", "hub_banner") in mod_enter_pairs),
        "module_click_status_placement": sorted([list(x) for x in mod_click_status]),
        "categories_selected": sorted([x for x in cat_selected if x]),
        "all_6_categories_plus_all_selected": all(c in cat_selected for c in CATS + ["all"]),
        "collect_204_all": all(e["collect_204"] for e in ev_all),
        "bad_same_origin_responses": bad_responses,
    }
    result["screenshots"] = sorted(set(dbag.screenshots + mbag.screenshots))
    result["console_errors"] = dbag.console_errors + mbag.console_errors
    result["page_errors"] = dbag.page_errors + mbag.page_errors
    result["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({
        "tag": TAG, "base_url": base, "all_passed": result["all_passed"], "failed_checks": failed,
        "total_checks": len([k for k in all_checks if not k.startswith("_")]),
        "event_counts": combined_counts,
        "collect_204": result["events"]["collect_204_all"],
        "required_events_present": result["events"]["required_events_present"],
        "module_enter_pairs": result["events"]["module_enter_pairs"],
        "module_enter_both_modules_and_banner": result["events"]["module_enter_both_modules_and_banner"],
        "module_click_status_placement": result["events"]["module_click_status_placement"],
        "bad_same_origin_responses": bad_responses,
        "screenshots": result["screenshots"],
        "console_errors": result["console_errors"],
        "page_errors": result["page_errors"],
        "out": OUT,
    }, ensure_ascii=False, indent=2))
    if srv:
        srv.shutdown()
    return 0 if result["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
