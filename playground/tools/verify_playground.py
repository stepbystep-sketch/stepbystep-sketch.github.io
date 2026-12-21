#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 허브 + 모듈1 「뇌정지 1초 컷」 로컬·라이브 검증 (Playwright, 2026-12-21)

검증 항목
  · JS 콘솔·페이지 에러 0
  · 데스크톱 1280 / 모바일 375 가로 스크롤 없음
  · 허브: 3대 코너 카드(코너1 LIVE / 코너2·3 COMING SOON), 티켓 지갑, 보상형 광고 의향 버튼(own),
    무료 티켓 대안, 비침해 하단 배너 슬롯, 문구 정책(90% 통계 없음, IQ 측정 아님, AI 생성 일러스트 고지)
  · 모듈1: 데일리 5문제(3모드 전부 포함), 스트릭, 스포트라이트 힌트(티켓 차감·스폿 링), +10초 연장,
    티켓 부족 모달 → 광고 의향 클릭(own), 오답 탭 −3초, 해설 모달, 결과 카드 PNG 1080×1350 저장·공유,
    지옥 3문제 티켓 2장 해금·플레이, 시간 초과 경로(로컬 full)
  · GA4(G-958D5B9T8Y): collect 요청 en=hub_view/module_enter/ticket_earn/ticket_spend/reward_ad_intent/
    brain_start/brain_answer/brain_complete/share 및 HTTP 204 확인
    (gtag.js는 여러 이벤트를 POST 본문 여러 줄로 묶어 보내므로 줄 단위로 파싱하고 ep.*/epn.* 파라미터를 읽는다)

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_playground.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_playground.py
"""
import base64
import functools
import http.server
import io
import json
import os
import re
import socketserver
import sys
import threading
import time
import urllib.parse

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", "playground")
TAG = os.environ.get("PG_TAG") or "local"
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-result-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8787)
BASE_URL = os.environ.get("PG_BASE_URL")
FULL_LOCAL = (TAG == "local")
EV_WAIT = 7000  # gtag 배치 전송 대기(로컬·라이브)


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
    """gtag.js collect 요청 → 이벤트 레코드 리스트 (POST 본문은 여러 줄 배치일 수 있음)."""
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
    def __init__(self):
        self.console_errors = []
        self.page_errors = []
        self.batches = []  # {"entries":[...], "status": None}
        self.downloads = []
        self.screenshots = []

    def attach(self, page):
        page.on("console", lambda m: self.console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: self.page_errors.append(str(e)))
        page.on("request", self._on_request)
        page.on("response", self._on_response)
        page.on("download", self._on_download)

    def _on_request(self, req):
        url = req.url
        if "/g/collect" in url or ("google-analytics.com" in url and "/collect" in url):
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


def check_policy_text(text):
    issues = []
    if "90%" in text or "90％" in text:
        issues.append("contains 90% claim")
    if "IQ 테스트" in text or "아이큐 측정" in text:
        issues.append("contains IQ test claim")
    for m in re.findall(r"IQ 측정.{0,6}", text):
        if not (m.startswith("IQ 측정이 아닌") or m.startswith("IQ 측정 아님")):
            issues.append("IQ 측정 not negated: " + m)
    return issues


def shot(page, bag, name, full_page=True):
    path = os.path.join(SHOT_DIR, name)
    page.screenshot(path=path, full_page=full_page)
    bag.screenshots.append(name)
    return path


def pip(x, y, pts):
    inside = False
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def hit_point(level):
    a = level["answer"]
    if a["type"] == "circle":
        return a["cx"], a["cy"]
    pts = a["points"]
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    if pip(cx, cy, pts):
        return cx, cy
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for yy in range(min(ys), max(ys), 10):
        for xx in range(min(xs), max(xs), 10):
            if pip(xx, yy, pts):
                return xx, yy
    return cx, cy


def tap_stage(page, level, ix, iy, touch=False):
    page.locator("#stage").scroll_into_view_if_needed()
    page.wait_for_timeout(60)
    box = page.locator("#stage").bounding_box()
    x = box["x"] + (ix / level["imgW"]) * box["width"]
    y = box["y"] + (iy / level["imgH"]) * box["height"]
    if touch:
        page.touchscreen.tap(x, y)
    else:
        page.mouse.click(x, y)
    return x, y


def get_snapshot(page):
    return page.evaluate("window.__brainSnapDebug.snapshot()")


def get_level(page, lid):
    return page.evaluate("(id) => window.__brainSnapDebug.levelById(id)", lid)


def play_current_correct(page, bag, level, snap, touch=False):
    """현재 문제를 정답으로 맞힌다."""
    mode = snap["mode"]
    if mode == "zoomout":
        idx = level["answer"]["correctIndex"]
        page.click(f'#choices .choice-btn[data-idx="{idx}"]')
    else:
        cx, cy = hit_point(level)
        tap_stage(page, level, cx, cy, touch=touch)
    page.wait_for_selector("#explainModal.open", timeout=4000)
    page.wait_for_timeout(750)


def desktop_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    bag.attach(page)

    # ── 1. 허브 ──
    page.goto(base, wait_until="load")
    page.wait_for_timeout(900)
    checks["hub_title"] = "놀이터" in page.title()
    ok, o = no_overflow(page)
    checks["hub_desktop_no_overflow"] = ok
    checks["_hub_overflow"] = o
    hub_text = page.inner_text("body")
    checks["hub_policy_text_clean"] = (len(check_policy_text(hub_text)) == 0)
    checks["_hub_policy_issues"] = check_policy_text(hub_text)
    checks["hub_view_event"] = wait_event(page, bag, "hub_view", 1)

    cards = page.locator(".corner")
    checks["hub_three_corners"] = cards.count() == 3
    checks["corner1_live"] = (page.locator("#enterBrain .badge.live").count() == 1 and
                             page.get_attribute("#enterBrain", "href") == "brain-snap.html")
    soon_badges = page.locator(".corner .badge.soon").all_inner_texts()
    checks["corner2_3_coming_soon"] = len(soon_badges) == 2 and all("COMING SOON" in s.upper() for s in soon_badges)
    checks["hub_corner_titles"] = all(t in hub_text for t in ["뇌정지 1초 컷", "네온 비트 사다리 러시", "캐릭터·별명·관상 놀이터"])
    checks["hub_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own" and \
        page.get_attribute("body", "data-ad-mode") == "own"
    checks["hub_ticket_initial_zero"] = page.inner_text("#ticketBalance").strip() == "0"

    banner_ok = page.evaluate("""() => {
      const slot = document.getElementById('bannerSlot');
      const a = slot.querySelector('.pg-banner');
      if (!a) return {ok:false, reason:'no house banner'};
      const cs = getComputedStyle(slot);
      const pos = cs.position;
      const others = document.querySelector('.other-games').getBoundingClientRect();
      const ab = a.getBoundingClientRect();
      return {ok: (pos === 'static' || pos === 'relative') && ab.top >= others.bottom - 1 && ab.height > 40,
              pos: pos, bannerTop: ab.top, othersBottom: others.bottom, h: ab.height};
    }""")
    checks["hub_bottom_banner_nonintrusive"] = banner_ok["ok"]
    checks["_hub_banner"] = banner_ok

    shot(page, bag, "pg_desktop_01_hub.png")

    # 보상형 광고 의향 버튼(own): 의향 이벤트만 기록, 티켓 지급 없음
    page.click("#rewardAdBtn")
    page.wait_for_timeout(300)
    intent_ok = wait_event(page, bag, "reward_ad_intent", 1, pred=lambda p: p.get("ad_mode") == "own" and p.get("purpose") == "hub")
    checks["hub_reward_ad_intent_tracked"] = intent_ok
    checks["hub_reward_ad_own_no_grant"] = page.inner_text("#ticketBalance").strip() == "0"
    checks["hub_reward_ad_modal_shown"] = page.locator("#infoModal.open").count() == 1
    page.click("#infoModalOk")

    # 무료 티켓 대안: 하루 1장
    page.click("#freeAltBtn")
    page.wait_for_timeout(300)
    checks["hub_free_alt_granted"] = page.inner_text("#ticketBalance").strip() == "1"
    checks["hub_free_alt_button_disabled"] = page.is_disabled("#freeAltBtn") and "받음" in page.inner_text("#freeAltBtn")
    checks["hub_ticket_earn_event"] = wait_event(
        page, bag, "ticket_earn", 1, pred=lambda p: p.get("reason") == "free_alt" and p.get("amount") == "1")
    again = page.evaluate("() => window.Playground.claimFreeAlt()")
    checks["hub_free_alt_once_per_day"] = (again.get("granted") is False and again.get("reason") == "already_claimed_today")

    # ── 2. 코너1 진입 ──
    page.click("#enterBrain")
    page.wait_for_url("**/brain-snap.html", timeout=8000)
    page.wait_for_timeout(900)
    checks["module_enter_event"] = wait_event(
        page, bag, "module_enter", 1, pred=lambda p: p.get("module") == "brain_snap")
    ok, o = no_overflow(page)
    checks["brain_home_desktop_no_overflow"] = ok
    bs_text = page.inner_text("body")
    checks["brain_policy_text_clean"] = (len(check_policy_text(bs_text)) == 0)
    checks["_brain_policy_issues"] = check_policy_text(bs_text)
    checks["brain_policy_notice_present"] = ("실제 IQ 측정 아님" in bs_text and "AI 생성 일러스트" in bs_text and "3초 안에 찾기 도전" in bs_text)
    checks["brain_wallet_persisted_from_hub"] = page.inner_text("#ticketChip").strip() == "1"
    checks["brain_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    shot(page, bag, "pg_desktop_02_brain_home.png")

    # ── 3. 데일리 5문제 플레이 ──
    page.click("#startDailyBtn")
    page.wait_for_timeout(300)
    checks["brain_start_event"] = wait_event(page, bag, "brain_start", 1, pred=lambda p: p.get("run") == "daily")
    snap = get_snapshot(page)
    checks["daily_started"] = snap["screen"] == "play" and len(snap["runIds"]) == 5 and snap["runType"] == "daily"
    daily_modes = [get_level(page, lid)["mode"] for lid in snap["runIds"]]
    checks["daily_has_all_3_modes"] = set(daily_modes) == {"contradiction", "zoomout", "twist"}
    checks["_daily_order"] = snap["runIds"]

    tested = {"spotlight": False, "wrong_tap": False, "extend": False, "ticket_modal_ad": False,
              "zoomout_shot": False, "zoomout_hint": False}
    q_i = 0
    while True:
        snap = get_snapshot(page)
        if snap["screen"] != "play":
            break
        lid = snap["levelId"]
        level = get_level(page, lid)
        mode = snap["mode"]
        if q_i == 0:
            page.wait_for_timeout(400)
            shot(page, bag, "pg_desktop_03_brain_play_q1.png")
        if mode == "zoomout" and not tested["zoomout_shot"]:
            page.wait_for_timeout(1400)
            shot(page, bag, "pg_desktop_04_brain_zoomout.png")
            tested["zoomout_shot"] = True

        # ── 첫 문제: 힌트/연장 + 티켓 부족 모달(광고 의향) ──
        if q_i == 0:
            bal0 = snap["balance"]
            if mode != "zoomout":
                page.click("#hintBtn")
                page.wait_for_timeout(450)
                checks["hint_spends_ticket"] = get_snapshot(page)["balance"] == bal0 - 1
                checks["hint_spotlight_visible"] = page.locator("#spotlightSvg circle").count() >= 1 and \
                    "힌트:" in page.inner_text("#hintText")
                checks["hint_button_disabled"] = page.is_disabled("#hintBtn")
                checks["hint_ticket_spend_event"] = wait_event(
                    page, bag, "ticket_spend", 1, pred=lambda p: p.get("reason") == "hint" and p.get("amount") == "1")
                tested["spotlight"] = True
                page.click("#extendBtn")
                page.wait_for_selector("#ticketModal.open", timeout=3000)
                checks["ticket_modal_opens_on_insufficient"] = True
                checks["ticket_modal_free_alt_disabled_when_claimed"] = page.is_disabled("#tmFreeBtn")
                page.click("#tmAdBtn")
                page.wait_for_timeout(300)
                checks["ticket_modal_own_ad_intent"] = wait_event(
                    page, bag, "reward_ad_intent", 1, pred=lambda p: p.get("purpose") == "time_extend" and p.get("ad_mode") == "own")
                checks["ticket_modal_own_message"] = "의향만" in page.inner_text("#ticketModalMsg")
                page.click("#tmCloseBtn")
                page.wait_for_timeout(200)
                tested["ticket_modal_ad"] = True
            else:
                t_before = snap["totalTime"]
                page.click("#extendBtn")
                page.wait_for_timeout(400)
                s2 = get_snapshot(page)
                checks["extend_adds_10s"] = s2["totalTime"] == t_before + 10 and s2["balance"] == bal0 - 1
                checks["extend_button_disabled"] = page.is_disabled("#extendBtn")
                checks["extend_ticket_spend_event"] = wait_event(
                    page, bag, "ticket_spend", 1, pred=lambda p: p.get("reason") == "time_extend" and p.get("amount") == "1")
                tested["extend"] = True
                page.click("#hintBtn")
                page.wait_for_selector("#ticketModal.open", timeout=3000)
                checks["ticket_modal_opens_on_insufficient"] = True
                page.click("#tmAdBtn")
                page.wait_for_timeout(300)
                checks["ticket_modal_own_ad_intent"] = wait_event(
                    page, bag, "reward_ad_intent", 1, pred=lambda p: p.get("purpose") == "hint" and p.get("ad_mode") == "own")
                checks["ticket_modal_own_message"] = "의향만" in page.inner_text("#ticketModalMsg")
                page.click("#tmCloseBtn")
                page.wait_for_timeout(200)
                tested["ticket_modal_ad"] = True

        # ── 줌아웃 힌트(티켓 보유 시): 오답 2개 제거 ──
        if mode == "zoomout" and not tested["zoomout_hint"] and get_snapshot(page)["balance"] >= 1 and \
                not page.is_disabled("#hintBtn"):
            page.click("#hintBtn")
            page.wait_for_timeout(450)
            disabled_choices = page.locator("#choices .choice-btn:disabled").count()
            checks["zoomout_hint_removes_2_choices"] = disabled_choices == 2 and \
                "힌트:" in page.inner_text("#hintText") and get_snapshot(page)["balance"] == snap["balance"] - 1
            tested["zoomout_hint"] = True

        # ── 오답 탭 −3초 (첫 비줌아웃 문제) ──
        if mode != "zoomout" and not tested["wrong_tap"]:
            s_before = get_snapshot(page)
            tap_stage(page, level, 70, 70)
            page.wait_for_timeout(250)
            s_after = get_snapshot(page)
            checks["wrong_tap_penalizes_time"] = ("아니에요" in page.inner_text("#tapFeedback") and
                                                 s_after["timeLeft"] < s_before["timeLeft"] - 1.8)
            checks["wrong_tap_not_answered"] = s_after["answered"] is False
            tested["wrong_tap"] = True

        # ── 정답 처리 ──
        bal_before = get_snapshot(page)["balance"]
        play_current_correct(page, bag, level, snap)
        s_ans = get_snapshot(page)
        last_res = s_ans["results"][-1] if s_ans["results"] else {}
        checks[f"q{q_i+1}_correct"] = (s_ans["answered"] is True and last_res.get("correct") is True and
                                       last_res.get("id") == lid)
        if q_i == 0:
            checks["correct_adds_ticket"] = s_ans["balance"] == bal_before + 1
            checks["explain_modal_title"] = "정답" in page.inner_text("#explainTitle")
            checks["explain_modal_body"] = len(page.inner_text("#explainBody").strip()) > 5
            checks["explain_reward_badge"] = "티켓 +1" in page.inner_text("#explainReward")
            shot(page, bag, "pg_desktop_05_explain_modal.png", full_page=False)
        checks[f"q{q_i+1}_brain_answer_event"] = wait_event(
            page, bag, "brain_answer", 1,
            pred=lambda p, lid=lid, mode=mode: p.get("level") == lid and p.get("mode") == mode and str(p.get("correct")).lower() == "true")
        page.click("#nextBtn")
        page.wait_for_timeout(420)
        q_i += 1
        if q_i > 8:
            break

    # ── 4. 결과 화면 ──
    page.wait_for_selector("#screenResult:not([hidden])", timeout=4000)
    page.wait_for_timeout(400)
    checks["daily_result_screen"] = get_snapshot(page)["screen"] == "result"
    checks["daily_complete_event"] = wait_event(
        page, bag, "brain_complete", 1, pred=lambda p: p.get("run") == "daily" and p.get("correct") == "5")
    checks["daily_streak_1"] = page.inner_text("#resStreak").strip() == "1"
    checks["daily_review_5_items"] = page.locator("#reviewList .review-item").count() == 5
    checks["daily_5_correct"] = page.inner_text("#resCorrect").strip() == "5/5"
    ok, o = no_overflow(page)
    checks["result_desktop_no_overflow"] = ok
    shot(page, bag, "pg_desktop_06_result.png")

    # 결과 카드 PNG 1080×1350 (캔버스 실물 추출)
    card_data_url = page.evaluate("() => document.getElementById('resultCanvas').toDataURL('image/png')")
    png_bytes = base64.b64decode(card_data_url.split(",", 1)[1])
    card_path = os.path.join(SHOT_DIR, "pg_result_card_1080x1350.png")
    with open(card_path, "wb") as f:
        f.write(png_bytes)
    im = Image.open(io.BytesIO(png_bytes))
    checks["result_card_png_1080x1350"] = (im.size == (1080, 1350) and len(png_bytes) > 20000)
    checks["_result_card_size"] = [im.size[0], im.size[1], len(png_bytes)]
    bag.screenshots.append("pg_result_card_1080x1350.png")
    px_check = page.evaluate("""() => {
      const c = document.getElementById('resultCanvas');
      const ctx = c.getContext('2d');
      const d = ctx.getImageData(0, 0, c.width, c.height).data;
      let nonZero = 0, colored = 0;
      for (let i = 0; i < d.length; i += 4000) { if (d[i+3] > 0) nonZero++; if (d[i] > 60 || d[i+1] > 60 || d[i+2] > 60) colored++; }
      return {nonZero, colored};
    }""")
    checks["result_card_drawn"] = px_check["nonZero"] > 100 and px_check["colored"] > 50

    # PNG 저장 버튼
    dl_before = len(bag.downloads)
    page.click("#saveCardBtn")
    page.wait_for_timeout(900)
    checks["save_card_button_download"] = len(bag.downloads) > dl_before and bag.downloads[-1]["filename"].endswith(".png")
    checks["save_card_share_event"] = wait_event(
        page, bag, "share", 1, pred=lambda p: p.get("method") == "download" and p.get("content") == "result_card")
    # 공유 버튼 (헤드리스: 네이티브 공유 없음 → 다운로드+문구 복사 폴백)
    page.click("#shareBtn")
    page.wait_for_timeout(1000)
    checks["share_event_any"] = wait_event(page, bag, "share", 2)

    # ── 5. 지옥 3문제 해금·플레이 ──
    bal = get_snapshot(page)["balance"]
    checks["balance_before_hell_ge_2"] = bal >= 2
    page.click("#resultHellBtn")
    page.wait_for_timeout(600)
    s = get_snapshot(page)
    if s["screen"] != "play":
        page.click("#resultHellBtn")
        page.wait_for_timeout(600)
    checks["brain_start_hell_event"] = wait_event(page, bag, "brain_start", 1, pred=lambda p: p.get("run") == "hell")
    snap = get_snapshot(page)
    checks["hell_started"] = snap["screen"] == "play" and snap["runType"] == "hell" and len(snap["runIds"]) == 3
    hell_modes = [get_level(page, lid)["mode"] for lid in snap["runIds"]]
    checks["hell_has_all_3_modes"] = set(hell_modes) == {"contradiction", "zoomout", "twist"}
    checks["_hell_order"] = snap["runIds"]
    checks["hell_unlock_spends_2"] = wait_event(
        page, bag, "ticket_spend", 1, pred=lambda p: p.get("reason") == "hell_unlock" and p.get("amount") == "2")
    h_i = 0
    while True:
        snap = get_snapshot(page)
        if snap["screen"] != "play":
            break
        lid = snap["levelId"]
        level = get_level(page, lid)
        play_current_correct(page, bag, level, snap)
        checks[f"hell_q{h_i+1}_brain_answer_event"] = wait_event(
            page, bag, "brain_answer", 1,
            pred=lambda p, lid=lid, mode=snap["mode"]: p.get("level") == lid and p.get("mode") == mode and str(p.get("correct")).lower() == "true")
        page.click("#nextBtn")
        page.wait_for_timeout(420)
        h_i += 1
        if h_i > 6:
            break
    page.wait_for_selector("#screenResult:not([hidden])", timeout=4000)
    page.wait_for_timeout(400)
    checks["hell_complete_event"] = wait_event(
        page, bag, "brain_complete", 1, pred=lambda p: p.get("run") == "hell" and p.get("correct") == "3")
    checks["hell_result_3_of_3"] = page.inner_text("#resCorrect").strip() == "3/3"
    shot(page, bag, "pg_desktop_07_hell_result.png")
    checks["hell_reward_ticket_earn"] = wait_event(
        page, bag, "ticket_earn", 1, pred=lambda p: p.get("reason") == "hell_complete" and p.get("amount") == "2")

    # ── 6. 시간 초과 경로 + 그만두기 (로컬 full) ──
    if FULL_LOCAL:
        page.click("#retryBtn")
        page.wait_for_timeout(500)
        snap = get_snapshot(page)
        checks["retry_starts_run"] = snap["screen"] == "play"
        max_wait = (snap["totalTime"] or 20) + 6
        try:
            page.wait_for_selector("#explainModal.open", timeout=int(max_wait * 1000))
            page.wait_for_timeout(750)
            to_ok = True
        except Exception:
            to_ok = False
        checks["timeout_triggers_explain"] = to_ok and "시간 초과" in page.inner_text("#explainTitle")
        checks["timeout_brain_answer_false"] = wait_event(
            page, bag, "brain_answer", 1, pred=lambda p: p.get("reason") == "timeout" and str(p.get("correct")).lower() == "false")
        page.click("#nextBtn")
        page.wait_for_timeout(500)
        s = get_snapshot(page)
        if s["screen"] == "play":
            page.click("#quitBtn")
            page.wait_for_selector("#quitModal.open", timeout=2000)
            page.click("#quitConfirmBtn")
            page.wait_for_timeout(400)
        checks["quit_returns_home"] = get_snapshot(page)["screen"] == "home"

    ans_modes = set(e["props"].get("mode") for e in bag.events("brain_answer") if str(e["props"].get("correct")).lower() == "true")
    checks["brain_answer_3_modes_correct"] = ans_modes == {"contradiction", "zoomout", "twist"}
    checks["no_console_errors"] = len(bag.console_errors) == 0
    checks["no_page_errors"] = len(bag.page_errors) == 0
    page.wait_for_timeout(2500)  # 마지막 이벤트 배치 flush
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
    ok, o = no_overflow(page)
    checks["mobile_hub_no_overflow"] = ok
    checks["_mobile_hub_overflow"] = o
    shot(page, bag, "pg_mobile_01_hub.png")

    page.click("#freeAltBtn")
    page.wait_for_timeout(400)
    checks["mobile_free_alt"] = page.inner_text("#ticketBalance").strip() == "1"
    page.click("#enterBrain")
    page.wait_for_url("**/brain-snap.html", timeout=8000)
    page.wait_for_timeout(900)
    ok, o = no_overflow(page)
    checks["mobile_brain_home_no_overflow"] = ok
    shot(page, bag, "pg_mobile_02_brain_home.png")

    page.click("#startDailyBtn")
    page.wait_for_timeout(500)
    snap = get_snapshot(page)
    checks["mobile_daily_started"] = snap["screen"] == "play" and len(snap["runIds"]) == 5
    ok, o = no_overflow(page)
    checks["mobile_play_no_overflow"] = ok
    shot(page, bag, "pg_mobile_03_brain_play.png")

    q_i = 0
    zoom_shot = False
    while True:
        snap = get_snapshot(page)
        if snap["screen"] != "play":
            break
        lid = snap["levelId"]
        level = get_level(page, lid)
        mode = snap["mode"]
        if mode == "zoomout" and not zoom_shot:
            page.wait_for_timeout(1300)
            shot(page, bag, "pg_mobile_04_zoomout.png")
            zoom_shot = True
        ok, o = no_overflow(page)
        checks[f"mobile_q{q_i+1}_no_overflow"] = ok
        if q_i == 0 and mode != "zoomout":
            page.tap("#hintBtn")
            page.wait_for_timeout(450)
            checks["mobile_hint_spotlight"] = page.locator("#spotlightSvg circle").count() >= 1
        play_current_correct(page, bag, level, snap, touch=True)
        if q_i == 0:
            shot(page, bag, "pg_mobile_05_explain_modal.png", full_page=False)
        page.tap("#nextBtn")
        page.wait_for_timeout(420)
        q_i += 1
        if q_i > 7:
            break

    page.wait_for_selector("#screenResult:not([hidden])", timeout=4000)
    page.wait_for_timeout(500)
    ok, o = no_overflow(page)
    checks["mobile_result_no_overflow"] = ok
    checks["_mobile_result_overflow"] = o
    checks["mobile_result_5_of_5"] = page.inner_text("#resCorrect").strip() == "5/5"
    shot(page, bag, "pg_mobile_06_result.png")
    card_data_url = page.evaluate("() => document.getElementById('resultCanvas').toDataURL('image/png')")
    png_bytes = base64.b64decode(card_data_url.split(",", 1)[1])
    im = Image.open(io.BytesIO(png_bytes))
    checks["mobile_result_card_1080x1350"] = im.size == (1080, 1350) and len(png_bytes) > 20000
    mobile_card_path = os.path.join(SHOT_DIR, "pg_mobile_result_card_1080x1350.png")
    with open(mobile_card_path, "wb") as f:
        f.write(png_bytes)
    bag.screenshots.append("pg_mobile_result_card_1080x1350.png")
    checks["mobile_no_console_errors"] = len(bag.console_errors) == 0
    checks["mobile_no_page_errors"] = len(bag.page_errors) == 0
    page.wait_for_timeout(2500)  # 마지막 이벤트 배치 flush
    ctx.close()
    return checks


def summarize_events(bag):
    entries = bag.all_entries()
    names = {}
    for e in entries:
        n = e.get("en") or "(none)"
        names[n] = names.get(n, 0) + 1
    statuses = {}
    for b in bag.batches:
        s = str(b["status"]) if b["status"] is not None else "none"
        statuses[s] = statuses.get(s, 0) + 1
    ba = [e for e in entries if e.get("en") == "brain_answer"]
    return {
        "event_counts": names,
        "collect_http_statuses": statuses,
        "total_events": len(entries),
        "total_collect_requests": len(bag.batches),
        "brain_answer_params": [{"mode": e["props"].get("mode"), "correct": e["props"].get("correct"), "level": e["props"].get("level"), "reason": e["props"].get("reason")} for e in ba],
        "reward_ad_intent_params": [{"ad_mode": e["props"].get("ad_mode"), "purpose": e["props"].get("purpose")} for e in entries if e.get("en") == "reward_ad_intent"],
        "share_params": [{"method": e["props"].get("method"), "content": e["props"].get("content")} for e in entries if e.get("en") == "share"],
        "collect_204": statuses.get("204", 0) > 0 and all(k in ("200", "204") for k in statuses.keys()),
    }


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
        dchecks = desktop_flow(browser, base, dbag)
        mbag = Bag()
        mchecks = mobile_flow(browser, base, mbag)
        browser.close()

    all_checks = {}
    all_checks.update(dchecks)
    all_checks.update(mchecks)
    failed = [k for k, v in all_checks.items() if not k.startswith("_") and v is False]
    result["checks"] = all_checks
    result["failed_checks"] = failed
    result["all_passed"] = len(failed) == 0
    ev_d = summarize_events(dbag)
    ev_m = summarize_events(mbag)
    combined_counts = {}
    for src in (ev_d["event_counts"], ev_m["event_counts"]):
        for k, v in src.items():
            combined_counts[k] = combined_counts.get(k, 0) + v
    required = ["hub_view", "module_enter", "ticket_earn", "ticket_spend", "reward_ad_intent",
                "brain_start", "brain_answer", "brain_complete", "share"]
    result["events"] = {
        "desktop": ev_d,
        "mobile": ev_m,
        "combined_event_counts": combined_counts,
        "required_events_present": {n: combined_counts.get(n, 0) > 0 for n in required},
        "collect_204_all": ev_d["collect_204"] and ev_m["collect_204"],
    }
    result["screenshots"] = sorted(set(dbag.screenshots + mbag.screenshots))
    result["downloads"] = dbag.downloads + mbag.downloads
    result["console_errors"] = dbag.console_errors + mbag.console_errors
    result["page_errors"] = dbag.page_errors + mbag.page_errors
    result["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({
        "tag": TAG, "base_url": base, "all_passed": result["all_passed"], "failed_checks": failed,
        "event_counts": combined_counts,
        "collect_statuses": {"desktop": ev_d["collect_http_statuses"], "mobile": ev_m["collect_http_statuses"]},
        "collect_204": result["events"]["collect_204_all"],
        "required_events_present": result["events"]["required_events_present"],
        "screenshots": result["screenshots"], "console_errors": result["console_errors"], "page_errors": result["page_errors"],
        "out": OUT,
    }, ensure_ascii=False, indent=2))
    if srv:
        srv.shutdown()
    return 0 if result["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
