#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 허브 + 모듈1 「뇌정지 1초 컷」 이미지 직접 탭 UX v1.4 + 매 판 랜덤 출제 로컬·라이브 검증 (Playwright, 2026-12-22)

검증 항목
  · JS 콘솔·페이지 에러 0 / 데스크톱 1280 · 모바일 375 가로 스크롤 0
  · 허브: 3대 코너 카드, 티켓 지갑, 보상형 광고 의향(own), 무료 티켓 대안, 비침해 하단 배너,
    문구 정책(90% 통계 없음·IQ 측정 아님·AI 생성 일러스트 고지), '매 판 새 문제 랜덤 출제 (38문제)' 1줄 표기
  · 홈 하단 낡은 문구 정정: 샘플 8문제 시절 문구('순차 공개'·'8문제로 놀 수 있어요') 0, 38문제 라이브 표기
  · v1.4 이미지 직접 탭 UX:
    - 모드별 상단 질문 1줄 고정(모순 '이상한 곳을 직접 탭!' · 줌아웃 '정체를 알면 바로 탭!' · 발상 전환 '정답을 바로 탭!')
    - 모순 직접 탭 + 폴리곤/원 외곽 관대 패딩 +0.025 (bs-02는 아래 정상 그림자 방향 제외)
    - 줌아웃: 아래 선택지 박스 제거 → 이미지 하단 투명 글래스 오버레이 칩 4개 2×2 (2~5자 라벨)
    - 발상 전환: 사물형(bs-21·bs-23·bs-30) 실측 핫스팟 직접 탭 / 개념형은 4~8자 키워드 칩 오버레이
    - 힌트: 기본 숨김 → 💡 힌트 탭 시 이미지 상단 토스트 1줄(15자 이내) 3초 표시 (티켓 1장)
    - 해설: 강제 모달 제거 → 초록 펄스 링 + 1줄 핵심(25자 이내) 인라인 + 다음 ▶ 1탭 + 자세히 토글
    - 모바일 오탭 방지: 300ms 원형 리플 · 350ms 연타 잠금 · >12px 드래그 무시 · 배너 16px+구분선
  · 매 판 랜덤 출제: 38문제 ready 풀 · 3모드 균형(데일리 5 = 2·2·1, 지옥 3 = 각 1) ·
    최근 출제 15문제 localStorage 쿨다운(pg_brain_recent_v1) · 데일리/지옥 각 새 판마다 변동
  · GA4(G-958D5B9T8Y): hub_view/module_enter/ticket_earn/ticket_spend/reward_ad_intent/
    brain_start/brain_answer/brain_complete/share + HTTP 204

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

MODE_PROMPT = {
    "contradiction": "이상한 곳을 직접 탭!",
    "zoomout": "정체를 알면 바로 탭!",
    "twist": "정답을 바로 탭!",
}
RANDOM_LINE = "매 판 새 문제 랜덤 출제 (38문제)"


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
    if a.get("coord") == "normalized":
        pts = [[p[0] * level["imgW"], p[1] * level["imgH"]] for p in pts]
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    if pip(cx, cy, pts):
        return cx, cy
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)), 10):
        for xx in range(int(min(xs)), int(max(xs)), 10):
            if pip(xx, yy, pts):
                return xx, yy
    return cx, cy


def interaction_of(level):
    if level.get("hotspots"):
        return "hotspot"
    if level["answer"].get("type") == "choice":
        return "chip"
    return "tap"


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


def answer_current(page, level, touch=False):
    """현재 문제를 정답으로 맞힌다 (칩=정답 칩 클릭 · 핫스팟=정답 라벨/좌표 클릭 · 탭=정답 좌표 탭)."""
    inter = interaction_of(level)
    if inter == "chip":
        idx = level["answer"]["correctIndex"]
        page.locator(f'#chipOverlay .chip-btn[data-idx="{idx}"]').click()
    elif inter == "hotspot":
        ok = level["answer"]["correctIndex"]
        hs = next(h for h in level["hotspots"] if h.get("choiceIndex") == ok)
        page.locator(f'#hotspotLayer .hotspot-btn[data-hotspot="{hs["label"]}"]').click()
    else:
        cx, cy = hit_point(level)
        tap_stage(page, level, cx, cy, touch=touch)
    page.wait_for_timeout(520)


def prompt_metrics(page):
    return page.evaluate("""() => {
      const el = document.getElementById('promptText');
      const cs = getComputedStyle(el);
      const r = el.getBoundingClientRect();
      return {text: el.textContent, h: r.height, lh: parseFloat(cs.lineHeight) || (parseFloat(cs.fontSize) * 1.3),
              sw: el.scrollWidth, cw: el.clientWidth, ws: cs.whiteSpace};
    }""")


def chip_geometry(page):
    return page.evaluate("""() => {
      const st = document.getElementById('stage').getBoundingClientRect();
      const ov = document.getElementById('chipOverlay');
      const ob = ov.getBoundingClientRect();
      const cs = getComputedStyle(ov);
      const btns = Array.from(ov.querySelectorAll('.chip-btn')).map(b => {
        const r = b.getBoundingClientRect();
        return {text: b.textContent, cx: (r.left + r.right) / 2, cy: (r.top + r.bottom) / 2, w: r.width, h: r.height,
                left: r.left, right: r.right, top: r.top, bottom: r.bottom, disabled: b.disabled};
      });
      return {hidden: ov.hidden, visible: !ov.hidden && ob.width > 0 && ob.height > 0,
              stage: {left: st.left, right: st.right, top: st.top, bottom: st.bottom},
              ov: {left: ob.left, right: ob.right, top: ob.top, bottom: ob.bottom, w: ob.width, h: ob.height},
              bg: cs.backgroundColor, backdrop: cs.backdropFilter || cs.webkitBackdropFilter || '',
              overflowX: ov.scrollWidth > ov.clientWidth + 1, btns};
    }""")


def hotspot_geometry(page):
    return page.evaluate("""() => {
      const st = document.getElementById('stage').getBoundingClientRect();
      const hl = document.getElementById('hotspotLayer');
      const btns = Array.from(hl.querySelectorAll('.hotspot-btn')).map(b => {
        const r = b.getBoundingClientRect();
        return {label: b.textContent, left: r.left, right: r.right, top: r.top, bottom: r.bottom, w: r.width, h: r.height};
      });
      return {hidden: hl.hidden, stage: {left: st.left, right: st.right, top: st.top, bottom: st.bottom}, btns};
    }""")


def banner_gap(page):
    return page.evaluate("""() => {
      const st = document.getElementById('stage').getBoundingClientRect();
      const slot = document.getElementById('bannerSlotPlay');
      const r = slot.getBoundingClientRect();
      const cs = getComputedStyle(slot);
      const card = document.querySelector('.play-card').getBoundingClientRect();
      const ow = document.getElementById('chipOverlay');
      const ob = ow.hidden ? null : ow.getBoundingClientRect();
      return {gapStageBanner: r.top - st.bottom, gapCardBanner: r.top - card.bottom,
              borderTop: parseFloat(cs.borderTopWidth) || 0, borderStyle: cs.borderTopStyle,
              bannerH: r.height, bannerVisible: r.height > 0 && cs.display !== 'none',
              overlayBottom: ob ? ob.bottom : null, stageBottom: st.bottom};
    }""")


def check_question_ui(page, level, snap, checks, prefix, expect_fixed_prompt=True):
    """현재 문제의 이미지 직접 탭 UX DOM 검증."""
    mode = snap["mode"]
    inter = snap["interaction"]
    pm = prompt_metrics(page)
    if expect_fixed_prompt:
        checks[f"{prefix}_prompt_fixed"] = (pm["text"] == MODE_PROMPT.get(mode) and pm["h"] <= pm["lh"] * 1.5 + 1 and pm["sw"] <= pm["cw"] + 1
                                            and pm["ws"] == "nowrap")
    riddle_visible = page.locator("#riddleText").is_visible()
    if mode == "twist":
        checks[f"{prefix}_riddle_visible"] = riddle_visible and page.inner_text("#riddleText").strip() == (level.get("prompt") or "")
    else:
        checks[f"{prefix}_riddle_hidden"] = not riddle_visible
    checks[f"{prefix}_no_old_choices_box"] = page.locator("#choices").count() == 0
    checks[f"{prefix}_no_explain_modal"] = page.locator("#explainModal").count() == 0
    if inter == "chip":
        g = chip_geometry(page)
        labels = level.get("chips") or []
        checks[f"{prefix}_chips_visible_in_stage"] = g["visible"] and not g["hidden"]
        checks[f"{prefix}_chips_4"] = len(g["btns"]) == 4
        checks[f"{prefix}_chips_text_match"] = [b["text"] for b in g["btns"]] == labels
        def _clusters(vals, tol=5.0):
            out = []
            for v in sorted(vals):
                if not out or v - out[-1] > tol:
                    out.append(v)
            return out
        xs = _clusters([b["cx"] for b in g["btns"]])
        ys = _clusters([b["cy"] for b in g["btns"]])
        checks[f"{prefix}_chips_2x2"] = len(xs) == 2 and len(ys) == 2
        checks[f"{prefix}_chips_inside_stage"] = all(
            b["left"] >= g["stage"]["left"] - 1 and b["right"] <= g["stage"]["right"] + 1 and
            b["top"] >= g["stage"]["top"] - 1 and b["bottom"] <= g["stage"]["bottom"] + 1 and b["h"] >= 40
            for b in g["btns"])
        checks[f"{prefix}_chips_glass_overlay"] = (("blur" in (g["backdrop"] or "").lower() or "rgba(" in (g["bg"] or "")) and
                                                   g["ov"]["bottom"] <= g["stage"]["bottom"] + 1 and not g["overflowX"])
        if mode == "zoomout":
            checks[f"{prefix}_zoom_label_visible"] = page.locator("#zoomLabel").is_visible() and "보이는 범위" in page.inner_text("#zoomLabel")
            checks[f"{prefix}_zoom_chips_2_5_chars"] = len(labels) == 4 and all(2 <= len(x) <= 5 for x in labels)
        else:
            checks[f"{prefix}_twist_chips_4_8_chars"] = len(labels) == 4 and all(2 <= len(x) <= 8 for x in labels)
        checks[f"{prefix}_hotspot_layer_hidden"] = page.locator("#hotspotLayer").is_hidden()
    elif inter == "hotspot":
        g = hotspot_geometry(page)
        labels = [h["label"] for h in level.get("hotspots") or []]
        checks[f"{prefix}_hotspots_visible"] = not g["hidden"] and len(g["btns"]) == len(labels) and [b["label"] for b in g["btns"]] == labels
        checks[f"{prefix}_hotspots_inside_stage"] = all(
            b["left"] >= g["stage"]["left"] - 1 and b["right"] <= g["stage"]["right"] + 1 and
            b["top"] >= g["stage"]["top"] - 1 and b["bottom"] <= g["stage"]["bottom"] + 1
            for b in g["btns"])
        checks[f"{prefix}_chip_overlay_hidden"] = page.locator("#chipOverlay").is_hidden()
    else:
        checks[f"{prefix}_tap_stage"] = page.locator("#stage.tappable").count() == 1
        checks[f"{prefix}_chip_overlay_hidden"] = page.locator("#chipOverlay").is_hidden()
        checks[f"{prefix}_hotspot_layer_hidden"] = page.locator("#hotspotLayer").is_hidden()


def check_feedback(page, level, snap, checks, prefix):
    """정답/오답 직후 인라인 피드백(펄스 링 + 1줄 핵심 + 다음 ▶ + 자세히 토글)."""
    inter = snap["interaction"]
    checks[f"{prefix}_feedback_visible"] = page.locator("#feedbackPanel").is_visible() and snap["feedbackVisible"] is True
    key = page.inner_text("#fbKeyLine").strip()
    checks[f"{prefix}_keyline_matches"] = key == (level.get("keyLine") or "") and len(key) <= 25 and len(key) > 0
    checks[f"{prefix}_explanation_collapsed"] = page.locator("#fbExpl").is_hidden()
    next_label = page.inner_text("#nextBtn").strip()
    checks[f"{prefix}_next_single_tap"] = next_label in ("다음 ▶", "결과 보기 ▶") and page.locator("#nextBtn").is_visible()
    checks[f"{prefix}_detail_toggle"] = page.locator("#fbDetailBtn").is_visible()
    if inter == "chip":
        n_ok = page.locator("#chipOverlay .chip-btn.is-correct").count()
        checks[f"{prefix}_correct_chip_highlighted"] = n_ok == 1 and page.locator("#chipOverlay .chip-btn.is-correct").is_visible()
    else:
        checks[f"{prefix}_green_pulse_ring"] = page.locator("#answerSvg .pulse-ring").count() == 1
    if inter == "hotspot":
        checks[f"{prefix}_correct_hotspot_highlighted"] = page.locator("#hotspotLayer .hotspot-btn.is-correct").count() == 1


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
    hub_text = page.inner_text("body")
    checks["hub_policy_text_clean"] = (len(check_policy_text(hub_text)) == 0)
    checks["hub_random_pool_line"] = RANDOM_LINE in hub_text
    checks["hub_no_stale_8_problem_copy"] = ("8문제로 놀 수 있어요" not in hub_text and "순차 공개" not in hub_text and "날짜가 바뀌면" not in hub_text)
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
    shot(page, bag, "pg_desktop_01_hub.png")

    # 보상형 광고 의향 버튼(own)
    page.click("#rewardAdBtn")
    page.wait_for_timeout(300)
    checks["hub_reward_ad_intent_tracked"] = wait_event(page, bag, "reward_ad_intent", 1,
                                                        pred=lambda p: p.get("ad_mode") == "own" and p.get("purpose") == "hub")
    checks["hub_reward_ad_own_no_grant"] = page.inner_text("#ticketBalance").strip() == "0"
    checks["hub_reward_ad_modal_shown"] = page.locator("#infoModal.open").count() == 1
    page.click("#infoModalOk")

    # 무료 티켓 대안
    page.click("#freeAltBtn")
    page.wait_for_timeout(300)
    checks["hub_free_alt_granted"] = page.inner_text("#ticketBalance").strip() == "1"
    checks["hub_free_alt_button_disabled"] = page.is_disabled("#freeAltBtn") and "받음" in page.inner_text("#freeAltBtn")
    checks["hub_ticket_earn_event"] = wait_event(page, bag, "ticket_earn", 1,
                                                 pred=lambda p: p.get("reason") == "free_alt" and p.get("amount") == "1")
    again = page.evaluate("() => window.Playground.claimFreeAlt()")
    checks["hub_free_alt_once_per_day"] = (again.get("granted") is False and again.get("reason") == "already_claimed_today")

    # ── 2. 코너1 진입 ──
    page.click("#enterBrain")
    page.wait_for_url("**/brain-snap.html", timeout=8000)
    page.wait_for_timeout(900)
    checks["module_enter_event"] = wait_event(page, bag, "module_enter", 1, pred=lambda p: p.get("module") == "brain_snap")
    ok, o = no_overflow(page)
    checks["brain_home_desktop_no_overflow"] = ok
    bs_text = page.inner_text("body")
    checks["brain_policy_text_clean"] = (len(check_policy_text(bs_text)) == 0)
    checks["brain_policy_notice_present"] = ("실제 IQ 측정 아님" in bs_text and "AI 생성 일러스트" in bs_text and "3초 안에 찾기 도전" in bs_text)
    checks["brain_random_pool_line"] = page.inner_text("#randomPoolLine").strip() == RANDOM_LINE and page.locator("#randomPoolLine").is_visible()
    checks["brain_no_stale_copy"] = ("새 문제 30개" not in bs_text and "8문제로 놀 수 있어요" not in bs_text and "날짜가 바뀌면" not in bs_text
                                     and "30문제(제미나이 기획)는 이미지 준비" not in bs_text)
    checks["brain_live_38_copy"] = "38문제" in bs_text and "모두 라이브" in bs_text
    checks["brain_wallet_persisted_from_hub"] = page.inner_text("#ticketChip").strip() == "1"
    checks["brain_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    shot(page, bag, "pg_desktop_02_brain_home.png")

    # ── 2b. v1.3 30문제 + v1.4 UX 데이터 카탈로그 검증 ──
    catalog = page.evaluate("window.__brainSnapDebug.catalog()")
    gem = [c for c in catalog if c["source"] == "gemini-v1.3"]
    sample = [c for c in catalog if c["source"] == "sample"]
    checks["integrated_total_38"] = len(catalog) == 38 and len(gem) == 30 and len(sample) == 8
    checks["gemini_30_all_ready"] = len(gem) == 30 and all(c["ready"] and not c["imagePending"] for c in gem)
    checks["gemini_modes_10_each"] = all(sum(1 for c in gem if c["mode"] == m) == 10 for m in ("contradiction", "zoomout", "twist"))
    checks["gemini_choice_modes_ok"] = (all(c["hasChoices"] for c in gem if c["mode"] in ("zoomout", "twist")) and
                                        all(not c["hasChoices"] for c in gem if c["mode"] == "contradiction"))
    checks["sample_8_playable"] = all(c["ready"] for c in sample)
    checks["gemini_hell_ids"] = set(c["id"] for c in gem if c["set"] == "hell") == {"bs-09", "bs-10", "bs-20"}

    by_id = {c["id"]: c for c in catalog}
    checks["ux_interaction_counts"] = (
        sum(1 for c in catalog if c["mode"] == "contradiction" and c["interaction"] == "tap") == 13 and
        sum(1 for c in catalog if c["mode"] == "zoomout" and c["interaction"] == "chip") == 13 and
        set(c["id"] for c in catalog if c["mode"] == "twist" and c["interaction"] == "hotspot") == {"bs-21", "bs-23", "bs-30"} and
        set(c["id"] for c in catalog if c["mode"] == "twist" and c["interaction"] == "chip") ==
        {"bs-22", "bs-24", "bs-25", "bs-26", "bs-27", "bs-28", "bs-29"} and
        set(c["id"] for c in catalog if c["mode"] == "twist" and c["interaction"] == "tap") == {"bs-d5", "bs-h3"})
    checks["ux_all_short_hints_le_15"] = all(1 <= len(c["shortHint"]) <= 15 for c in catalog)
    checks["ux_all_keylines_le_25"] = all(1 <= len(c["keyLine"]) <= 25 for c in catalog)
    checks["ux_zoomout_chips_2_5"] = all(c["chipCount"] == 4 and all(2 <= len(x) <= 5 for x in c["chipLabels"])
                                         for c in catalog if c["mode"] == "zoomout")
    checks["ux_twist_chips_2_8"] = all(c["chipCount"] == 4 and all(2 <= len(x) <= 8 for x in c["chipLabels"])
                                       for c in catalog if c["mode"] == "twist" and c["interaction"] == "chip")
    checks["ux_hotspot_counts"] = (by_id["bs-21"]["hotspotCount"] == 4 and by_id["bs-23"]["hotspotCount"] == 4 and
                                   by_id["bs-30"]["hotspotCount"] == 6)
    checks["ux_bs02_pad_exclude_bottom"] = by_id["bs-02"].get("padExclude") == "bottom"
    checks["_ux_short_hint_max"] = max(len(c["shortHint"]) for c in catalog)
    checks["_ux_keyline_max"] = max(len(c["keyLine"]) for c in catalog)

    # 실물 이미지 30장
    img_dir = os.path.join(REPO_ROOT, "playground", "assets", "brain")
    img_info = {}
    img_ok = True
    for i in range(1, 31):
        fn = f"bs-{i:02d}.webp"
        p = os.path.join(img_dir, fn)
        if not os.path.exists(p):
            img_ok = False
            img_info[fn] = "missing"
            continue
        im = Image.open(p)
        img_info[fn] = [im.size[0], im.size[1], os.path.getsize(p), (im.format or "").upper()]
        if im.size != (1280, 960) or os.path.getsize(p) < 5000:
            img_ok = False
    checks["gemini_30_images_1280x960_webp"] = img_ok and len(img_info) == 30
    img_load = page.evaluate("""async () => {
      const out = [];
      for (let i = 1; i <= 30; i++) {
        const n = 'bs-' + String(i).padStart(2, '0');
        const im = new Image();
        const p = new Promise(res => { im.onload = () => res({id: n, ok: true, w: im.naturalWidth, h: im.naturalHeight}); im.onerror = () => res({id: n, ok: false}); });
        im.src = 'assets/brain/' + n + '.webp';
        out.push(await p);
      }
      return out;
    }""")
    checks["gemini_30_images_load_in_browser"] = (len(img_load) == 30 and
                                                   all(x.get("ok") and x.get("w") == 1280 and x.get("h") == 960 for x in img_load))

    # v1.3 정규화 JSON 필드 단위 대조 (원문 필드 보존 확인)
    norm_path = os.path.join(HERE, "gemini-v13-normalized.json")
    norm = {x["id"]: x for x in json.load(open(norm_path, encoding="utf-8"))}
    page_levels = {c["id"]: page.evaluate("(id) => window.__brainSnapDebug.levelById(id)", c["id"]) for c in gem}
    FIELDS = ["set", "mode", "source", "ready", "title", "prompt", "img", "imgW", "imgH", "timeLimit",
              "answer", "polygonStatus", "verifiedAfterImageGen", "hint", "explanation"]
    v13_mismatch = []
    for cid, lv in page_levels.items():
        exp = norm.get(cid)
        if exp is None:
            v13_mismatch.append([cid, "missing_in_normalized"])
            continue
        for f in FIELDS:
            if lv.get(f) != exp.get(f):
                v13_mismatch.append([cid, f, lv.get(f), exp.get(f)])
    checks["gemini_v13_reflected_all_30"] = len(page_levels) == 30 and len(v13_mismatch) == 0
    checks["_gemini_v13_mismatch"] = v13_mismatch

    lv01 = page_levels.get("bs-01", {})
    lv02 = page_levels.get("bs-02", {})
    lv03 = page_levels.get("bs-03", {})
    lv06 = page_levels.get("bs-06", {})
    lv07 = page_levels.get("bs-07", {})
    checks["gemini_paradox_verified_flags"] = all(page_levels[c["id"]].get("polygonStatus") == "pickle_cross_verified" and
                                                  page_levels[c["id"]].get("verifiedAfterImageGen") is True for c in gem if c["mode"] == "contradiction")
    checks["gemini_bs02_polygon_corrected"] = lv02.get("answer", {}).get("points") == [[0.245, 0.688], [0.51, 0.688], [0.51, 0.752], [0.245, 0.752]]
    checks["gemini_bs03_polygon_corrected"] = lv03.get("answer", {}).get("points") == [[0.26, 0.16], [0.75, 0.16], [0.75, 0.5], [0.26, 0.5]]
    checks["gemini_bs06_polygon_corrected"] = len(lv06.get("answer", {}).get("points", [])) == 10
    checks["gemini_v13_hints_bs01_bs07"] = (lv01.get("hint") == "벤치 왼쪽에 추운 겨울과 어울리지 않는 가전제품이 있어요." and
                                            lv07.get("hint") == "가운데 오아시스 물 위에 엉뚱한 동물이 있어요.")
    checks["gemini_v13_bs15_note_present"] = ("레터박스" in page_levels.get("bs-15", {}).get("note", "") and
                                              page_levels.get("bs-15", {}).get("answer", {}).get("focusNorm") == [0.5, 0.61] and
                                              page_levels.get("bs-15", {}).get("answer", {}).get("zoomStart") == 10)
    lv21 = page_levels.get("bs-21", {})
    checks["gemini_bs21_twist_choice"] = (lv21.get("mode") == "twist" and lv21["answer"]["type"] == "choice" and
                                           len(lv21["answer"]["choices"]) == 4 and lv21["answer"]["correctIndex"] == 2 and
                                           lv21.get("ready") is True)

    # ── 2c. 모순 관대 패딩 +0.025 · bs-02 아래쪽 제외 (debug.hitAnswer) ──
    pad_checks = page.evaluate("""() => {
      const D = window.__brainSnapDebug;
      const out = {pad: D.HIT_PAD, cases: {}};
      out.cases.bs01_inside = D.hitAnswer('bs-01', 0.32, 0.70);
      out.cases.bs01_pad_in_002 = D.hitAnswer('bs-01', 0.32, 0.53);   // top edge 0.55 - 0.02
      out.cases.bs01_pad_out_003 = D.hitAnswer('bs-01', 0.32, 0.52);  // top edge 0.55 - 0.03
      out.cases.bs02_inside = D.hitAnswer('bs-02', 0.37, 0.72);
      out.cases.bs02_top_pad = D.hitAnswer('bs-02', 0.37, 0.670);     // top edge 0.688 - 0.018
      out.cases.bs02_left_pad = D.hitAnswer('bs-02', 0.227, 0.72);    // left edge 0.245 - 0.018
      out.cases.bs02_bottom_excluded = D.hitAnswer('bs-02', 0.37, 0.770); // bottom edge 0.752 + 0.018 (정상 파란 우산 그림자 방향)
      out.cases.bs02_bottom_far = D.hitAnswer('bs-02', 0.37, 0.80);
      out.cases.bs_d2_inside = D.hitAnswer('bs-d2', 600/1280, 500/960);
      out.cases.bs_d2_circle_pad_in = D.hitAnswer('bs-d2', 600/1280 + 125/1280 + 0.02, 500/960);
      out.cases.bs_d2_circle_pad_out = D.hitAnswer('bs-d2', 600/1280 + 125/1280 + 0.03, 500/960);
      out.cases.bs06_outside_wall = D.hitAnswer('bs-06', 0.46, 0.20);
      return out;
    }""")
    checks["pad_constant_0025"] = abs(pad_checks["pad"] - 0.025) < 1e-9
    pc = pad_checks["cases"]
    checks["pad_bs01_inside_and_padded"] = pc["bs01_inside"] is True and pc["bs01_pad_in_002"] is True and pc["bs01_pad_out_003"] is False
    checks["pad_bs02_bottom_excluded"] = (pc["bs02_inside"] is True and pc["bs02_top_pad"] is True and pc["bs02_left_pad"] is True and
                                          pc["bs02_bottom_excluded"] is False and pc["bs02_bottom_far"] is False)
    checks["pad_bs_d2_circle"] = pc["bs_d2_inside"] is True and pc["bs_d2_circle_pad_in"] is True and pc["bs_d2_circle_pad_out"] is False
    checks["pad_bs06_not_bugged"] = pc["bs06_outside_wall"] is False
    checks["_pad_cases"] = pc

    # 모든 모순 폴리곤 문항의 외곽 0.02 패딩/0.03 제외를 파이썬 기하로 만든 샘플점으로 전수 검증
    def _seg_dist(px, py, a, b):
        x1, y1 = a; x2, y2 = b
        dx, dy = x2 - x1, y2 - y1
        l2 = dx * dx + dy * dy
        if l2 == 0:
            return ((px - x1) ** 2 + (py - y1) ** 2) ** 0.5
        t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / l2))
        qx, qy = x1 + t * dx, y1 + t * dy
        return ((px - qx) ** 2 + (py - qy) ** 2) ** 0.5

    pad_samples = []
    for cid in ["bs-01", "bs-02", "bs-03", "bs-04", "bs-05", "bs-06", "bs-07", "bs-08", "bs-09", "bs-10",
                "bs-d1", "bs-h1"]:
        lv = page_levels.get(cid) or get_level(page, cid)
        a = lv["answer"]
        if a.get("type") != "polygon":
            continue
        pts = a["points"]
        if a.get("coord") == "normalized":
            pn = pts
        else:
            pn = [[p[0] / lv["imgW"], p[1] / lv["imgH"]] for p in pts]
        cx = sum(p[0] for p in pn) / len(pn)
        cy = sum(p[1] for p in pn) / len(pn)
        maxy = max(p[1] for p in pn)
        found = None
        for i in range(len(pn)):
            p1 = pn[i]; p2 = pn[(i + 1) % len(pn)]
            mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
            ex, ey = p2[0] - p1[0], p2[1] - p1[1]
            ln = (ex * ex + ey * ey) ** 0.5
            if ln < 1e-6:
                continue
            nx, ny = -ey / ln, ex / ln
            if nx * (mx - cx) + ny * (my - cy) < 0:
                nx, ny = -nx, -ny

            def _probe(d):
                qx, qy = mx + nx * d, my + ny * d
                if pip(qx, qy, pn):
                    return None
                if cid == "bs-02" and lv.get("padExclude") == "bottom" and qy > maxy:
                    return None
                md = min(_seg_dist(qx, qy, pn[j], pn[(j + 1) % len(pn)]) for j in range(len(pn)))
                if abs(md - d) > 0.0015:
                    return None
                return [round(qx, 5), round(qy, 5)]

            q02 = _probe(0.02)
            q03 = _probe(0.03)
            if q02 and q03:
                found = (q02, q03)
                break
        if found:
            pad_samples.append([cid, found[0][0], found[0][1], found[1][0], found[1][1]])
    pad_res = page.evaluate("""(samples) => samples.map(s => ({id: s[0], padIn: window.__brainSnapDebug.hitAnswer(s[0], s[1], s[2]), padOut: window.__brainSnapDebug.hitAnswer(s[0], s[3], s[4])}))""", pad_samples)
    checks["pad_all_contradiction_polygons_sample_count"] = len(pad_samples) >= 10
    checks["pad_all_contradiction_polygons_hit"] = (len(pad_res) == len(pad_samples) and len(pad_samples) >= 10 and
                                                    all(r["padIn"] is True and r["padOut"] is False for r in pad_res))
    checks["_pad_samples"] = pad_res

    # ── 3. 데일리 5문제 플레이 (매 판 랜덤) ──
    page.click("#startDailyBtn")
    page.wait_for_timeout(350)
    deferred_events = [("brain_start_event", "brain_start", lambda p: p.get("run") == "daily")]
    snap = get_snapshot(page)
    checks["daily_started"] = snap["screen"] == "play" and len(snap["runIds"]) == 5 and snap["runType"] == "daily"
    first_daily_ids = list(snap["runIds"])
    ready_ids = set(c["id"] for c in catalog if c["ready"])
    checks["daily_uses_only_ready_levels"] = all(lid in ready_ids for lid in snap["runIds"])
    checks["daily_unique_ids"] = len(set(snap["runIds"])) == 5
    daily_modes = [get_level(page, lid)["mode"] for lid in snap["runIds"]]
    checks["daily_has_all_3_modes"] = set(daily_modes) == {"contradiction", "zoomout", "twist"}
    checks["daily_recent_cooldown_recorded"] = set(first_daily_ids).issubset(set(snap["recent"])) and len(snap["recent"]) <= 15
    checks["_daily_order"] = first_daily_ids

    bg = banner_gap(page)
    checks["play_banner_gap_ge_16_divider"] = (bg["gapStageBanner"] >= 16 and bg["gapCardBanner"] >= 16 and
                                               bg["borderTop"] >= 1 and bg["borderStyle"] not in ("none", "") and bg["bannerVisible"])
    checks["_play_banner_gap"] = bg

    tested = {"hint": False, "ticket_modal": False, "wrong_tap": False, "zoomout_shot": False}
    q_i = 0
    while True:
        snap = get_snapshot(page)
        if snap["screen"] != "play":
            break
        lid = snap["levelId"]
        level = get_level(page, lid)
        mode = snap["mode"]
        inter = snap["interaction"]
        check_question_ui(page, level, snap, checks, f"q{q_i+1}")

        if q_i == 0:
            page.wait_for_timeout(350)
            shot(page, bag, "pg_desktop_03_brain_play_q1.png")
        if mode == "zoomout" and not tested["zoomout_shot"]:
            page.wait_for_timeout(1300)
            shot(page, bag, "pg_desktop_04_brain_zoomout.png")
            tested["zoomout_shot"] = True

        # ── 첫 문제: 힌트 토스트(티켓 1장) + 시간 연장 티켓 부족 모달(광고 의향) ──
        if q_i == 0:
            bal0 = snap["balance"]
            page.click("#hintBtn")
            page.wait_for_timeout(300)
            s_hint = get_snapshot(page)
            checks["hint_spends_ticket"] = s_hint["balance"] == bal0 - 1
            checks["hint_toast_visible"] = s_hint["hintVisible"] is True and page.locator("#hintToast").is_visible()
            checks["hint_toast_text_short"] = (s_hint["hintToastText"] == (level.get("shortHint") or "") and
                                               len(s_hint["hintToastText"]) <= 15 and "힌트:" not in s_hint["hintToastText"])
            ht_style = page.evaluate("""() => { const t=document.getElementById('hintToast'); const cs=getComputedStyle(t); const r=t.getBoundingClientRect(); const st=document.getElementById('stage').getBoundingClientRect(); const lh=parseFloat(cs.lineHeight)||parseFloat(cs.fontSize)*1.35; return {ws: cs.whiteSpace, top: r.top, stageTop: st.top, h: r.height, fs: parseFloat(cs.fontSize), lh, sw: t.scrollWidth, cw: t.clientWidth}; }""")
            checks["hint_toast_one_line_top_of_image"] = (ht_style["ws"] == "nowrap" and ht_style["h"] <= ht_style["lh"] + 22 and ht_style["sw"] <= ht_style["cw"] + 1 and ht_style["top"] >= ht_style["stageTop"] - 1)
            checks["hint_no_old_spotlight"] = page.locator("#spotlightSvg").count() == 0
            if inter == "chip":
                checks["hint_no_choice_elimination"] = page.locator("#chipOverlay .chip-btn:disabled").count() == 0
            checks["hint_button_disabled"] = page.is_disabled("#hintBtn")
            deferred_events.append(("hint_ticket_spend_event", "ticket_spend",
                                    lambda p: p.get("reason") == "hint" and p.get("amount") == "1"))
            tested["hint"] = True
            # 시간 연장 → 잔액 0 → 티켓 모달 → 광고 의향 클릭
            page.click("#extendBtn")
            page.wait_for_selector("#ticketModal.open", timeout=3000)
            checks["ticket_modal_opens_on_insufficient"] = True
            checks["ticket_modal_free_alt_disabled_when_claimed"] = page.is_disabled("#tmFreeBtn")
            page.click("#tmAdBtn")
            page.wait_for_timeout(300)
            deferred_events.append(("ticket_modal_own_ad_intent", "reward_ad_intent",
                                    lambda p: p.get("purpose") == "time_extend" and p.get("ad_mode") == "own"))
            checks["ticket_modal_own_message"] = "의향만" in page.inner_text("#ticketModalMsg")
            page.click("#tmCloseBtn")
            page.wait_for_timeout(200)
            tested["ticket_modal"] = True

        # ── 오답 탭 −3초 (첫 터치형 문제) ──
        if inter in ("tap", "hotspot") and not tested["wrong_tap"]:
            s_before = get_snapshot(page)
            tap_stage(page, level, 70, 70)
            page.wait_for_timeout(280)
            s_after = get_snapshot(page)
            checks["wrong_tap_penalizes_time"] = ("아니에요" in page.inner_text("#tapFeedback") and
                                                 s_after["timeLeft"] < s_before["timeLeft"] - 1.8 and
                                                 s_after["timeLeft"] > s_before["timeLeft"] - 4.6)
            checks["wrong_tap_not_answered"] = s_after["answered"] is False
            tested["wrong_tap"] = True
            page.wait_for_timeout(400)

        # ── 정답 처리 ──
        bal_before = get_snapshot(page)["balance"]
        answer_current(page, level)
        s_ans = get_snapshot(page)
        last_res = s_ans["results"][-1] if s_ans["results"] else {}
        checks[f"q{q_i+1}_correct"] = (s_ans["answered"] is True and last_res.get("correct") is True and
                                       last_res.get("id") == lid)
        check_feedback(page, level, s_ans, checks, f"q{q_i+1}")

        if q_i == 0:
            checks["correct_adds_ticket"] = s_ans["balance"] == bal_before + 1
            checks["feedback_reward_badge"] = "티켓 +1" in page.inner_text("#fbReward")
            # 자세히 토글 → 전체 해설 인라인 표시
            page.click("#fbDetailBtn")
            page.wait_for_timeout(150)
            checks["detail_toggle_expands_explanation"] = (page.locator("#fbExpl").is_visible() and
                                                           page.inner_text("#fbExpl").strip() == (level.get("explanation") or ""))
            checks["detail_toggle_button_label"] = "접기" in page.inner_text("#fbDetailBtn")
            shot(page, bag, "pg_desktop_05_feedback_detail.png", full_page=False)
            for check_name, ev_name, ev_pred in deferred_events:
                checks[check_name] = wait_event(page, bag, ev_name, 1, pred=ev_pred)

        checks[f"q{q_i+1}_brain_answer_event"] = wait_event(
            page, bag, "brain_answer", 1,
            pred=lambda p, lid=lid, mode=mode: p.get("level") == lid and p.get("mode") == mode and str(p.get("correct")).lower() == "true")

        # 다음 ▶ 1탭 진행
        page.click("#nextBtn")
        page.wait_for_timeout(450)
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

    card_data_url = page.evaluate("() => document.getElementById('resultCanvas').toDataURL('image/png')")
    png_bytes = base64.b64decode(card_data_url.split(",", 1)[1])
    card_path = os.path.join(SHOT_DIR, "pg_result_card_1080x1350.png")
    with open(card_path, "wb") as f:
        f.write(png_bytes)
    im = Image.open(io.BytesIO(png_bytes))
    checks["result_card_png_1080x1350"] = (im.size == (1080, 1350) and len(png_bytes) > 20000)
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

    dl_before = len(bag.downloads)
    page.click("#saveCardBtn")
    page.wait_for_timeout(900)
    checks["save_card_button_download"] = len(bag.downloads) > dl_before and bag.downloads[-1]["filename"].endswith(".png")
    checks["save_card_share_event"] = wait_event(
        page, bag, "share", 1, pred=lambda p: p.get("method") == "download" and p.get("content") == "result_card")
    page.click("#shareBtn")
    page.wait_for_timeout(1000)
    checks["share_event_any"] = wait_event(page, bag, "share", 2)

    # ── 5. 지옥 3문제 해금·플레이 (매 판 랜덤 3문제 · 3모드 각 1) ──
    bal = get_snapshot(page)["balance"]
    checks["balance_before_hell_ge_2"] = bal >= 2
    recent_before_hell = set(get_snapshot(page)["recent"])
    page.click("#resultHellBtn")
    page.wait_for_timeout(600)
    s = get_snapshot(page)
    if s["screen"] != "play":
        page.click("#resultHellBtn")
        page.wait_for_timeout(600)
    checks["brain_start_hell_event"] = wait_event(page, bag, "brain_start", 1, pred=lambda p: p.get("run") == "hell")
    snap = get_snapshot(page)
    first_hell_ids = list(snap["runIds"])
    checks["hell_started"] = snap["screen"] == "play" and snap["runType"] == "hell" and len(snap["runIds"]) == 3
    hell_modes = [get_level(page, lid)["mode"] for lid in snap["runIds"]]
    checks["hell_has_all_3_modes"] = set(hell_modes) == {"contradiction", "zoomout", "twist"}
    checks["hell_no_daily_repeat_in_recent"] = len(set(first_hell_ids) & recent_before_hell) == 0
    checks["_hell_order"] = first_hell_ids
    checks["hell_unlock_spends_2"] = wait_event(
        page, bag, "ticket_spend", 1, pred=lambda p: p.get("reason") == "hell_unlock" and p.get("amount") == "2")
    h_i = 0
    while True:
        snap = get_snapshot(page)
        if snap["screen"] != "play":
            break
        lid = snap["levelId"]
        level = get_level(page, lid)
        mode = snap["mode"]
        check_question_ui(page, level, snap, checks, f"hell_q{h_i+1}")
        answer_current(page, level)
        s_h = get_snapshot(page)
        check_feedback(page, level, s_h, checks, f"hell_q{h_i+1}")
        checks[f"hell_q{h_i+1}_brain_answer_event"] = wait_event(
            page, bag, "brain_answer", 1,
            pred=lambda p, lid=lid, mode=mode: p.get("level") == lid and p.get("mode") == mode and str(p.get("correct")).lower() == "true")
        page.click("#nextBtn")
        page.wait_for_timeout(450)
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

    # ── 6. 매 판 랜덤 변동 (새 판마다 새 문제 조합 · 최근 15문제 쿨다운 · 지옥도 변동) ──
    daily_sets = [first_daily_ids]
    hell_sets = [first_hell_ids]
    page.click("#resultHomeBtn")
    page.wait_for_timeout(400)
    checks["home_after_result"] = get_snapshot(page)["screen"] == "home"
    for k in range(3):
        recent_now = set(get_snapshot(page)["recent"])
        page.click("#startDailyBtn")
        page.wait_for_timeout(300)
        sn = get_snapshot(page)
        ids = list(sn["runIds"])
        daily_sets.append(ids)
        checks[f"random_daily_run{k+2}_new_set"] = (len(ids) == 5 and set(get_level(page, x)["mode"] for x in ids) == {"contradiction", "zoomout", "twist"} and
                                                    len(set(ids) & recent_now) == 0 and set(ids) != set(daily_sets[-2]))
        page.click("#quitBtn")
        page.wait_for_selector("#quitModal.open", timeout=2000)
        page.click("#quitConfirmBtn")
        page.wait_for_timeout(300)
        checks[f"random_daily_run{k+2}_quit_home"] = get_snapshot(page)["screen"] == "home"
    checks["random_daily_sets_vary"] = len(set(frozenset(x) for x in daily_sets)) >= 3
    checks["_daily_sets"] = daily_sets
    # 지옥 새 판 변동 (해금 유지 상태에서 시작 버튼)
    for k in range(2):
        recent_now = set(get_snapshot(page)["recent"])
        page.click("#startHellBtn")
        page.wait_for_timeout(300)
        sn = get_snapshot(page)
        ids = list(sn["runIds"])
        hell_sets.append(ids)
        checks[f"random_hell_run{k+2}_new_set"] = (len(ids) == 3 and set(get_level(page, x)["mode"] for x in ids) == {"contradiction", "zoomout", "twist"} and
                                                    len(set(ids) & recent_now) == 0 and set(ids) != set(hell_sets[-2]))
        page.click("#quitBtn")
        page.wait_for_selector("#quitModal.open", timeout=2000)
        page.click("#quitConfirmBtn")
        page.wait_for_timeout(300)
    checks["random_hell_sets_vary"] = len(set(frozenset(x) for x in hell_sets)) == 3
    checks["_hell_sets"] = hell_sets
    rec = page.evaluate("() => window.__brainSnapDebug.recent()")
    checks["random_recent_capped_15"] = len(rec) <= 15 and len(rec) > 0 and len(set(rec)) == len(rec)
    checks["_recent_end"] = rec

    # ── 7. 시간 초과 경로 + 그만두기 (로컬 full) ──
    if FULL_LOCAL:
        page.evaluate("() => window.__brainSnapDebug.startRunWith('daily', ['bs-01'])")
        page.wait_for_timeout(400)
        snap = get_snapshot(page)
        checks["timeout_run_started"] = snap["screen"] == "play" and snap["levelId"] == "bs-01"
        max_wait = (snap["totalTime"] or 18) + 6
        try:
            page.wait_for_selector("#feedbackPanel:not([hidden])", timeout=int(max_wait * 1000))
            page.wait_for_timeout(300)
            to_ok = True
        except Exception:
            to_ok = False
        checks["timeout_triggers_feedback"] = to_ok and "시간 초과" in page.inner_text("#fbTitle")
        checks["timeout_shows_pulse_ring"] = page.locator("#answerSvg .pulse-ring").count() == 1
        checks["timeout_explanation_collapsed"] = page.locator("#fbExpl").is_hidden()
        checks["timeout_brain_answer_false"] = wait_event(
            page, bag, "brain_answer", 1, pred=lambda p: p.get("reason") == "timeout" and str(p.get("correct")).lower() == "false")
        page.click("#nextBtn")
        page.wait_for_timeout(450)
        checks["timeout_last_next_goes_result"] = get_snapshot(page)["screen"] == "result"
        page.click("#resultHomeBtn")
        page.wait_for_timeout(300)

    ans_modes = set(e["props"].get("mode") for e in bag.events("brain_answer") if str(e["props"].get("correct")).lower() == "true")
    checks["brain_answer_3_modes_correct"] = ans_modes == {"contradiction", "zoomout", "twist"}
    checks["no_console_errors"] = len(bag.console_errors) == 0
    checks["no_page_errors"] = len(bag.page_errors) == 0
    page.wait_for_timeout(2500)
    ctx.close()
    return checks


def ux_flow(browser, base, bag):
    """v1.4 이미지 직접 탭 UX 결정적 검증 (debug.startRunWith로 특정 문제 고정)."""
    checks = {}
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    bag.attach(page)
    page.goto(base + "brain-snap.html", wait_until="load")
    page.wait_for_timeout(800)
    page.evaluate("() => window.Playground.addTickets(5, 'test')")
    page.wait_for_timeout(200)

    # ── A. 줌아웃 칩: 힌트 토스트 3초 자동 숨김 + 정답 칩 + 펄스 ──
    page.evaluate("() => window.__brainSnapDebug.startRunWith('daily', ['bs-11'])")
    page.wait_for_timeout(1100)   # 줌아웃 연출
    snap = get_snapshot(page)
    lv = get_level(page, "bs-11")
    checks["ux_zoom_started"] = snap["levelId"] == "bs-11" and snap["interaction"] == "chip"
    check_question_ui(page, lv, snap, checks, "ux_zoom")
    shot(page, bag, "pg_desktop_08_ux_zoomout_chips.png")
    g = chip_geometry(page)
    checks["ux_zoom_chips_2x2_labels"] = [b["text"] for b in g["btns"]] == ["농구공", "귤껍질", "당근", "스펀지"]
    # 힌트: 3초 토스트 → 자동 숨김
    bal0 = get_snapshot(page)["balance"]
    page.click("#hintBtn")
    page.wait_for_timeout(250)
    checks["ux_hint_toast_shown"] = page.locator("#hintToast").is_visible() and page.inner_text("#hintToast").strip() == lv["shortHint"]
    checks["ux_hint_spends_1"] = get_snapshot(page)["balance"] == bal0 - 1
    page.wait_for_timeout(3200)
    checks["ux_hint_toast_autohide_3s"] = page.locator("#hintToast").is_hidden()
    snap = get_snapshot(page)
    checks["ux_hint_does_not_answer"] = snap["answered"] is False and snap["screen"] == "play"
    # 정답 칩 클릭
    answer_current(page, lv)
    s1 = get_snapshot(page)
    checks["ux_zoom_correct_chip"] = s1["answered"] is True and s1["results"][-1]["correct"] is True and s1["results"][-1]["reason"] == "choice"
    check_feedback(page, lv, s1, checks, "ux_zoom")
    checks["ux_last_next_label"] = page.inner_text("#nextBtn").strip() == "결과 보기 ▶"
    shot(page, bag, "pg_desktop_09_ux_zoomout_feedback.png", full_page=False)
    page.click("#nextBtn")
    page.wait_for_timeout(400)
    checks["ux_single_question_run_ends_result"] = get_snapshot(page)["screen"] == "result"

    # ── B. 발상 전환 개념형 (bs-22) 키워드 칩 + 오답 칩 경로 ──
    page.evaluate("() => window.__brainSnapDebug.startRunWith('daily', ['bs-22'])")
    page.wait_for_timeout(500)
    snap = get_snapshot(page)
    lv22 = get_level(page, "bs-22")
    checks["ux_twist_chip_started"] = snap["interaction"] == "chip" and snap["mode"] == "twist"
    check_question_ui(page, lv22, snap, checks, "ux_twist22")
    checks["ux_twist22_chips_labels"] = snap["chipLabels"] == ["1등", "2등", "3등", "공동1등"]
    shot(page, bag, "pg_desktop_10_ux_twist_chip.png")
    page.locator('#chipOverlay .chip-btn[data-idx="0"]').click()   # 오답 (1등)
    page.wait_for_timeout(450)
    s22 = get_snapshot(page)
    checks["ux_twist22_wrong_chip"] = (s22["answered"] is True and s22["results"][-1]["correct"] is False and
                                       page.locator("#chipOverlay .chip-btn.is-wrong").count() == 1 and
                                       page.locator("#chipOverlay .chip-btn.is-correct").count() == 1)
    checks["ux_twist22_feedback_bad"] = "아쉬워요" in page.inner_text("#fbTitle")
    check_feedback(page, lv22, s22, checks, "ux_twist22_bad")
    page.click("#nextBtn")
    page.wait_for_timeout(400)

    # ── C. 발상 전환 사물형 핫스팟 (bs-21·bs-23·bs-30) ──
    page.evaluate("() => window.__brainSnapDebug.startRunWith('daily', ['bs-21', 'bs-23', 'bs-30'])")
    page.wait_for_timeout(500)
    snap = get_snapshot(page)
    lv21 = get_level(page, "bs-21")
    checks["ux_hs21_started"] = snap["levelId"] == "bs-21" and snap["interaction"] == "hotspot"
    check_question_ui(page, lv21, snap, checks, "ux_hs21")
    checks["ux_hs21_labels"] = snap["hotspotLabels"] == ["수박", "사과", "복숭아", "딸기"]
    shot(page, bag, "pg_desktop_11_ux_hotspot_fruits.png")
    # 핫스팟 좌표 실측 검증: 오답(사과) 영역 → −3초, 정답(수박) 영역 → 정답
    hs_chk = page.evaluate("""() => {
      const D = window.__brainSnapDebug;
      return {apple: D.hitHotspot('bs-21', 0.225, 0.78), watermelon: D.hitHotspot('bs-21', 0.875, 0.87),
              peach: D.hitHotspot('bs-21', 0.74, 0.80), strawberry: D.hitHotspot('bs-21', 0.5, 0.55),
              outside: D.hitHotspot('bs-21', 0.08, 0.08)};
    }""")
    checks["ux_hs21_hitmap"] = (hs_chk["apple"] == "사과" and hs_chk["watermelon"] == "수박" and hs_chk["peach"] == "복숭아" and
                                hs_chk["strawberry"] == "딸기" and hs_chk["outside"] is None)
    t0 = get_snapshot(page)["timeLeft"]
    tap_stage(page, lv21, 0.225 * 1280, 0.78 * 960)   # 사과 → 오답
    page.wait_for_timeout(280)
    s_after_wrong = get_snapshot(page)
    checks["ux_hs21_wrong_object_penalty"] = (not s_after_wrong["answered"] and "아니에요" in page.inner_text("#tapFeedback") and
                                              s_after_wrong["timeLeft"] < t0 - 1.8 and
                                              page.locator(".hotspot-btn.is-wrong").count() == 1)
    page.wait_for_timeout(400)
    tap_stage(page, lv21, 0.875 * 1280, 0.87 * 960)   # 수박 → 정답
    page.wait_for_timeout(500)
    s21 = get_snapshot(page)
    checks["ux_hs21_correct_object_tap"] = s21["answered"] is True and s21["results"][-1]["correct"] is True and s21["results"][-1]["reason"] == "tap"
    check_feedback(page, lv21, s21, checks, "ux_hs21")
    shot(page, bag, "pg_desktop_12_ux_hotspot_feedback.png", full_page=False)
    page.click("#nextBtn")
    page.wait_for_timeout(450)

    snap = get_snapshot(page)
    lv23 = get_level(page, "bs-23")
    checks["ux_hs23_started"] = snap["levelId"] == "bs-23" and snap["interaction"] == "hotspot"
    check_question_ui(page, lv23, snap, checks, "ux_hs23")
    hs23 = page.evaluate("""() => { const D=window.__brainSnapDebug; return {match: D.hitHotspot('bs-23', 0.64, 0.83), candle: D.hitHotspot('bs-23', 0.49, 0.57), lantern: D.hitHotspot('bs-23', 0.635, 0.45), stove: D.hitHotspot('bs-23', 0.245, 0.55), outside: D.hitHotspot('bs-23', 0.08, 0.95)}; }""")
    checks["ux_hs23_hitmap"] = (hs23["match"] == "성냥" and hs23["candle"] == "촛불" and hs23["lantern"] == "호롱불" and
                                hs23["stove"] == "난로" and hs23["outside"] is None)
    shot(page, bag, "pg_desktop_13_ux_hotspot_matchstick.png")
    page.locator('#hotspotLayer .hotspot-btn[data-hotspot="성냥"]').click()
    page.wait_for_timeout(500)
    s23 = get_snapshot(page)
    checks["ux_hs23_correct_label_tap"] = s23["answered"] is True and s23["results"][-1]["correct"] is True
    check_feedback(page, lv23, s23, checks, "ux_hs23")
    page.click("#nextBtn")
    page.wait_for_timeout(450)

    snap = get_snapshot(page)
    lv30 = get_level(page, "bs-30")
    checks["ux_hs30_started"] = snap["levelId"] == "bs-30" and snap["interaction"] == "hotspot" and len(snap["hotspotLabels"]) == 6
    check_question_ui(page, lv30, snap, checks, "ux_hs30")
    hs30 = page.evaluate("""() => { const D=window.__brainSnapDebug; return {c1: D.hitHotspot('bs-30', 0.13, 0.55), c2: D.hitHotspot('bs-30', 0.28, 0.55), c5: D.hitHotspot('bs-30', 0.72, 0.55), c6: D.hitHotspot('bs-30', 0.87, 0.55), outside: D.hitHotspot('bs-30', 0.5, 0.9)}; }""")
    checks["ux_hs30_hitmap"] = (hs30["c1"] == "1번" and hs30["c2"] == "2번" and hs30["c5"] == "5번" and hs30["c6"] == "6번" and hs30["outside"] is None)
    shot(page, bag, "pg_desktop_14_ux_hotspot_cups.png")
    page.locator('#hotspotLayer .hotspot-btn[data-hotspot="2번"]').click()
    page.wait_for_timeout(500)
    s30 = get_snapshot(page)
    checks["ux_hs30_correct_cup_tap"] = s30["answered"] is True and s30["results"][-1]["correct"] is True
    check_feedback(page, lv30, s30, checks, "ux_hs30")
    page.click("#nextBtn")
    page.wait_for_timeout(450)
    checks["ux_hotspot_run_completes_3"] = get_snapshot(page)["screen"] == "result" and page.inner_text("#resCorrect").strip() == "3/3"

    checks["ux_no_console_errors"] = len(bag.console_errors) == 0
    checks["ux_no_page_errors"] = len(bag.page_errors) == 0
    page.wait_for_timeout(1500)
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
    checks["mobile_hub_random_line"] = RANDOM_LINE in page.inner_text("body")
    shot(page, bag, "pg_mobile_01_hub.png")

    page.click("#freeAltBtn")
    page.wait_for_timeout(400)
    checks["mobile_free_alt"] = page.inner_text("#ticketBalance").strip() == "1"
    page.click("#enterBrain")
    page.wait_for_url("**/brain-snap.html", timeout=8000)
    page.wait_for_timeout(900)
    ok, o = no_overflow(page)
    checks["mobile_brain_home_no_overflow"] = ok
    checks["mobile_brain_random_pool_line"] = page.inner_text("#randomPoolLine").strip() == RANDOM_LINE and page.locator("#randomPoolLine").is_visible()
    shot(page, bag, "pg_mobile_02_brain_home.png")

    page.click("#startDailyBtn")
    page.wait_for_timeout(500)
    snap = get_snapshot(page)
    checks["mobile_daily_started"] = snap["screen"] == "play" and len(snap["runIds"]) == 5
    ok, o = no_overflow(page)
    checks["mobile_play_no_overflow"] = ok
    shot(page, bag, "pg_mobile_03_brain_play.png")

    bg = banner_gap(page)
    checks["mobile_banner_gap_ge_16_divider"] = (bg["gapStageBanner"] >= 16 and bg["gapCardBanner"] >= 16 and
                                                 bg["borderTop"] >= 1 and bg["borderStyle"] not in ("none", "") and bg["bannerVisible"])

    q_i = 0
    zoom_shot = False
    twist_chip_shot = False
    hotspot_shot = False
    while True:
        snap = get_snapshot(page)
        if snap["screen"] != "play":
            break
        lid = snap["levelId"]
        level = get_level(page, lid)
        mode = snap["mode"]
        inter = snap["interaction"]
        ok, o = no_overflow(page)
        checks[f"mobile_q{q_i+1}_no_overflow"] = ok
        check_question_ui(page, level, snap, checks, f"mobile_q{q_i+1}")
        if mode == "zoomout" and not zoom_shot:
            page.wait_for_timeout(1300)
            shot(page, bag, "pg_mobile_04_zoomout_chips.png")
            g = chip_geometry(page)
            checks["mobile_zoom_chips_fit_2x2"] = (len(g["btns"]) == 4 and len(set(round(b["cx"]) for b in g["btns"])) == 2 and
                                                   len(set(round(b["cy"]) for b in g["btns"])) == 2 and
                                                   all(b["left"] >= g["stage"]["left"] - 1 and b["right"] <= g["stage"]["right"] + 1 and
                                                       b["h"] >= 40 for b in g["btns"]))
            zoom_shot = True
        if mode == "twist" and inter == "chip" and not twist_chip_shot:
            shot(page, bag, "pg_mobile_05_twist_chips.png")
            twist_chip_shot = True
        if inter == "hotspot" and not hotspot_shot:
            shot(page, bag, "pg_mobile_06_hotspot.png")
            hotspot_shot = True
        if q_i == 0:
            page.tap("#hintBtn")
            page.wait_for_timeout(280)
            checks["mobile_hint_toast"] = page.locator("#hintToast").is_visible() and len(page.inner_text("#hintToast").strip()) <= 15
        answer_current(page, level, touch=True)
        s_ans = get_snapshot(page)
        checks[f"mobile_q{q_i+1}_correct"] = s_ans["answered"] is True and s_ans["results"][-1]["correct"] is True
        check_feedback(page, level, s_ans, checks, f"mobile_q{q_i+1}")
        if q_i == 0:
            shot(page, bag, "pg_mobile_07_feedback.png", full_page=False)
        page.tap("#nextBtn")
        page.wait_for_timeout(450)
        q_i += 1
        if q_i > 7:
            break

    page.wait_for_selector("#screenResult:not([hidden])", timeout=4000)
    page.wait_for_timeout(500)
    ok, o = no_overflow(page)
    checks["mobile_result_no_overflow"] = ok
    checks["mobile_result_5_of_5"] = page.inner_text("#resCorrect").strip() == "5/5"
    shot(page, bag, "pg_mobile_08_result.png")
    card_data_url = page.evaluate("() => document.getElementById('resultCanvas').toDataURL('image/png')")
    png_bytes = base64.b64decode(card_data_url.split(",", 1)[1])
    im = Image.open(io.BytesIO(png_bytes))
    checks["mobile_result_card_1080x1350"] = im.size == (1080, 1350) and len(png_bytes) > 20000
    mobile_card_path = os.path.join(SHOT_DIR, "pg_mobile_result_card_1080x1350.png")
    with open(mobile_card_path, "wb") as f:
        f.write(png_bytes)
    bag.screenshots.append("pg_mobile_result_card_1080x1350.png")

    # ── 모바일 375px 오탭 방지: 300ms 리플 · 350ms 연타 잠금 · >12px 드래그 무시 ──
    page.evaluate("() => window.Playground.addTickets(3, 'test')")
    page.evaluate("() => window.__brainSnapDebug.startRunWith('daily', ['bs-01'])")
    page.wait_for_timeout(450)
    lv01 = get_level(page, "bs-01")
    box = page.locator("#stage").bounding_box()
    hx = box["x"] + (0.32 * 1280 / 1280) * box["width"]
    hy = box["y"] + (0.70 * 960 / 960) * box["height"]
    wx = box["x"] + (70 / 1280) * box["width"]
    wy = box["y"] + (70 / 960) * box["height"]
    # 드래그 >12px → 탭 무시
    page.mouse.move(hx, hy); page.mouse.down(); page.mouse.move(hx + 40, hy + 12, steps=4); page.mouse.up()
    page.wait_for_timeout(200)
    s_drag = get_snapshot(page)
    checks["mobile_drag_over_12px_ignored"] = (s_drag["answered"] is False and page.inner_text("#tapFeedback").strip() == "")
    # 300ms 리플
    page.mouse.move(wx, wy); page.mouse.down()
    page.wait_for_timeout(30)
    ripple = page.evaluate("""() => { const r=document.querySelector('.tap-ripple'); if(!r) return null; const cs=getComputedStyle(r); return {dur: cs.animationDuration, cls: r.className}; }""")
    checks["mobile_ripple_300ms_shown"] = ripple is not None and ripple["dur"] == "0.3s" and "tap-ripple" in ripple["cls"]
    page.mouse.up()
    page.wait_for_timeout(120)
    s_wrong = get_snapshot(page)
    checks["mobile_wrong_tap_penalty"] = (s_wrong["answered"] is False and "아니에요" in page.inner_text("#tapFeedback"))
    t1 = s_wrong["timeLeft"]
    # 350ms 연타 잠금: 직후 두 번째 탭 → 무시
    page.mouse.click(wx, wy)
    page.wait_for_timeout(160)
    s_dbl = get_snapshot(page)
    checks["mobile_double_tap_350ms_locked"] = (t1 - s_dbl["timeLeft"]) < 1.2   # 3초 추가 차감이면 ~3.1초 감소
    page.wait_for_timeout(450)
    # 정답 탭
    page.touchscreen.tap(hx, hy)
    page.wait_for_timeout(520)
    s_ok = get_snapshot(page)
    checks["mobile_touch_tap_correct"] = s_ok["answered"] is True and s_ok["results"][-1]["correct"] is True
    checks["mobile_touch_feedback_visible"] = page.locator("#feedbackPanel").is_visible() and page.locator("#fbKeyLine").inner_text().strip() == lv01["keyLine"]
    checks["mobile_touch_pulse_ring"] = page.locator("#answerSvg .pulse-ring").count() == 1
    shot(page, bag, "pg_mobile_09_feedback_tap.png", full_page=False)

    # 모바일 핫스팟·칩 탭 동작
    page.evaluate("() => window.__brainSnapDebug.startRunWith('daily', ['bs-21'])")
    page.wait_for_timeout(450)
    lv21 = get_level(page, "bs-21")
    box = page.locator("#stage").bounding_box()
    page.touchscreen.tap(box["x"] + 0.875 * box["width"], box["y"] + 0.87 * box["height"])
    page.wait_for_timeout(520)
    checks["mobile_hotspot_touch_correct"] = get_snapshot(page)["results"][-1]["correct"] is True
    page.wait_for_timeout(300)
    shot(page, bag, "pg_mobile_10_hotspot_feedback.png", full_page=False)
    page.evaluate("() => window.__brainSnapDebug.startRunWith('daily', ['bs-11'])")
    page.wait_for_timeout(450)
    page.tap('#chipOverlay .chip-btn[data-idx="0"]')
    page.wait_for_timeout(520)
    checks["mobile_chip_touch_correct"] = get_snapshot(page)["results"][-1]["correct"] is True
    checks["mobile_gesture_no_overflow"] = no_overflow(page)[0]

    checks["mobile_no_console_errors"] = len(bag.console_errors) == 0
    checks["mobile_no_page_errors"] = len(bag.page_errors) == 0
    page.wait_for_timeout(2500)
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
        ubag = Bag()
        uchecks = ux_flow(browser, base, ubag)
        mbag = Bag()
        mchecks = mobile_flow(browser, base, mbag)
        browser.close()

    all_checks = {}
    all_checks.update(dchecks)
    all_checks.update(uchecks)
    all_checks.update(mchecks)
    failed = [k for k, v in all_checks.items() if not k.startswith("_") and v is False]
    result["checks"] = all_checks
    result["failed_checks"] = failed
    result["all_passed"] = len(failed) == 0
    ev_all = []
    combined_counts = {}
    for src_bag in (dbag, ubag, mbag):
        ev = summarize_events(src_bag)
        ev_all.append(ev)
        for k, v in ev["event_counts"].items():
            combined_counts[k] = combined_counts.get(k, 0) + v
    required = ["hub_view", "module_enter", "ticket_earn", "ticket_spend", "reward_ad_intent",
                "brain_start", "brain_answer", "brain_complete", "share"]
    result["events"] = {
        "desktop": ev_all[0],
        "ux": ev_all[1],
        "mobile": ev_all[2],
        "combined_event_counts": combined_counts,
        "required_events_present": {n: combined_counts.get(n, 0) > 0 for n in required},
        "collect_204_all": all(e["collect_204"] for e in ev_all),
    }
    result["screenshots"] = sorted(set(dbag.screenshots + ubag.screenshots + mbag.screenshots))
    result["downloads"] = dbag.downloads + ubag.downloads + mbag.downloads
    result["console_errors"] = dbag.console_errors + ubag.console_errors + mbag.console_errors
    result["page_errors"] = dbag.page_errors + ubag.page_errors + mbag.page_errors
    result["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({
        "tag": TAG, "base_url": base, "all_passed": result["all_passed"], "failed_checks": failed,
        "event_counts": combined_counts,
        "collect_statuses": {"desktop": ev_all[0]["collect_http_statuses"], "ux": ev_all[1]["collect_http_statuses"], "mobile": ev_all[2]["collect_http_statuses"]},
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
