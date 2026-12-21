#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""보기왕 골프 정산기 섹션 8 「2027 골프 90일 연습·스코어 트래커 (보기왕)」 fake-door 로컬·라이브 전수 검증 (Playwright, 2026-12-22)

검증 항목
  · JS 콘솔·페이지 에러 0 / 같은 출처 4xx 0 / 데스크톱 1280 · 모바일 375 가로 스크롤 0
  · 동결: playground/ 추적 파일 전체가 기준 커밋(37655d5)과 바이트 동일, 기존 정산기 섹션 1~7·Pro fake-door 무변경
  · 위치: 섹션 7(겨울 라운딩 방한템) 바로 아래 → 섹션 8 trackerCard 1개 → rulesNote details 순서, 카드/모달 복수 배치 0
  · 카드: 제목·배지·문구·버튼 카피 정확 일치, 입력칸 0
  · 모달: 기능 예시 3줄·가격 가설 표기·'사전 신청하기(곧 출시) · 결제 없음' 버튼·입력칸 0·안내 토스트·닫기(X/ESC/배경)
  · GA4(G-958D5B9T8Y): tracker_card_impression / tracker_card_click / tracker_card_modal_open / tracker_card_waitlist_click
    → collect HTTP 204, 파라미터 placement=settlement_bottom 단일(비식별), 참가자명·금액 등 입력값 유출 0
  · 노출: 카드가 뷰포트에 50% 이상 보인 첫 순간 1회만(재노출 중복 0), IntersectionObserver 미지원 시 scroll 폴백도 1회
  · 클릭 흐름: 카드 클릭 → tracker_card_click → 모달 열림 → tracker_card_modal_open → 사전 신청 → tracker_card_waitlist_click
  · 기존 정산기 기능 회귀 0: 온보딩 샘플·정산 결과·카톡 복사·라운드 저장·시즌 탭·Pro fake-door·카드 PNG 저장·공유·쿠팡 CTA
  · 기존 GA4 이벤트 10종 정의(화이트리스트 앞 10개) 유지 + UI 경유 10종 전부 수집

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_tracker_fakedoor.py
  TR_BASE_URL=https://stepbystep-sketch.github.io/bogeyking-golf-settlement.html TR_TAG=live python3 verify_tracker_fakedoor.py
"""
import functools
import hashlib
import http.server
import json
import os
import re
import socketserver
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = "bogeyking-golf-settlement.html"
BASE_COMMIT = os.environ.get("TR_BASE_COMMIT", "37655d5")
TAG = os.environ.get("TR_TAG") or ("live" if os.environ.get("TR_BASE_URL") else "local")
SHOT_DIR = os.environ.get("TR_SHOT_DIR") or os.path.join(HERE, "screenshots", f"tracker-fakedoor-{TAG}")
OUT = os.environ.get("TR_VERIFY_OUT") or os.path.join(HERE, f"verify-tracker-{TAG}.json")
PORT = int(os.environ.get("TR_PORT") or 8791)
BASE_URL = os.environ.get("TR_BASE_URL")
LOCAL_URL = f"http://127.0.0.1:{PORT}/{TARGET}"

OLD_EVENTS = ["golf_settle_calc", "card_download", "kakao_copy", "coupang_cta_click", "card_share",
              "round_save", "season_view", "share_card", "pro_modal_open", "pro_waitlist_click"]
NEW_EVENTS = ["tracker_card_impression", "tracker_card_click", "tracker_card_modal_open", "tracker_card_waitlist_click"]

TITLE = "📅 2027 골프 90일 연습·스코어 트래커 (보기왕)"
BADGE = "곧 출시 · 사전 수요조사"
COPY = "겨울 실내 연습·스크린골프 기록부터 90일 동안 연습·스코어 변화를 쌓는 보기왕 트래커 — 곧 출시 준비 중이에요. 관심만 알려주세요(결제·개인정보 없음)."
BTN = "관심 등록·미리보기 (곧 출시 · 결제 없음)"
WAIT_BTN = "사전 신청하기(곧 출시) · 결제 없음"
PLACEMENT = "settlement_bottom"

SENT_NAME = "유출방지테스트"
SENT_MEETING = "비밀모임명"
SENT_ITEM = "비밀지출품목"
SENT_AMOUNT = "987654"
SENTINELS = [SENT_NAME, SENT_MEETING, SENT_ITEM, SENT_AMOUNT]

FROZEN_FILES = [
    "playground/brain-snap.html",
    "playground/brain-levels.js",
    "playground/neon-ladder.html",
    "playground/tail-cut-snake.html",
    "playground/index.html",
    "playground/assets/playground-shared.js",
    "playground/assets/playground-shared.css",
    "playground/assets/playground-home-data.js",
]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(Quiet, directory=HERE)
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def norm(s):
    return re.sub(r"\s+", " ", (s or "")).strip()


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def git_show(path, commit=BASE_COMMIT):
    p = subprocess.run(["git", "-C", HERE, "show", f"{commit}:{path}"], capture_output=True)
    if p.returncode != 0:
        p2 = subprocess.run(["git", "-C", HERE, "show", f"HEAD:{path}"], capture_output=True)
        return p2.stdout if p2.returncode == 0 else None
    return p.stdout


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
    def __init__(self):
        self.console_errors = []
        self.page_errors = []
        self.batches = []
        self.collect_bodies = []
        self.downloads = []
        self.screenshots = []
        self.bad_responses = []

    def attach(self, page):
        page.on("console", lambda m: self.console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: self.page_errors.append(str(e) + " | " + (getattr(e, "stack", "") or "")))
        page.on("request", self._on_request)
        page.on("response", self._on_response)
        page.on("download", self._on_download)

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
        try:
            status = resp.status
        except Exception:
            return
        if "/g/collect" in url or ("google-analytics.com" in url and "/collect" in url):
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

    def events(self, name=None):
        return [e for e in self.all_entries() if name is None or e.get("en") == name]

    def count(self, name):
        return len(self.events(name))


def wait_for_event(page, bag, name, minimum=1, timeout_ms=6000):
    waited = 0
    while waited < timeout_ms:
        if bag.count(name) >= minimum:
            return True
        page.wait_for_timeout(200)
        waited += 200
    return bag.count(name) >= minimum


def wait_for_any_bag(page, bags, name, minimum=1, timeout_ms=6000):
    waited = 0
    while waited < timeout_ms:
        if sum(b.count(name) for b in bags) >= minimum:
            return True
        page.wait_for_timeout(200)
        waited += 200
    return sum(b.count(name) for b in bags) >= minimum


def shot(page, name, full_page=False):
    path = os.path.join(SHOT_DIR, name)
    page.screenshot(path=path, full_page=full_page)
    return path


def new_context(browser, width, height, mobile=False, clipboard=True, init_script=None):
    kwargs = {"viewport": {"width": width, "height": height}, "accept_downloads": True}
    if mobile:
        kwargs.update({"is_mobile": True, "has_touch": True, "device_scale_factor": 2})
    ctx = browser.new_context(**kwargs)
    if clipboard:
        try:
            ctx.grant_permissions(["clipboard-read", "clipboard-write"])
        except Exception:
            pass
    if init_script:
        ctx.add_init_script(init_script)
    return ctx


SHARE_STUB = """
(function(){
  window.__shareCalls = 0;
  try {
    navigator.share = function(opts){ window.__shareCalls++; return Promise.resolve(); };
    navigator.canShare = function(){ return true; };
  } catch (e) {}
})();
"""

FALLBACK_SCRIPT = """
(function(){
  try { Object.defineProperty(window, 'IntersectionObserver', { value: undefined, configurable: true, writable: true }); }
  catch (e) { try { window.IntersectionObserver = undefined; } catch (e2) {} }
})();
"""


def check_tracker_card_static(page):
    c = {}
    info = page.evaluate("""() => {
      const main = document.querySelector('main');
      const kids = Array.from(main.children);
      const ids = kids.map(k => k.id || k.tagName.toLowerCase());
      return {
        ids: ids,
        w: kids.findIndex(k => k.id === 'winterCta'),
        t: kids.findIndex(k => k.id === 'trackerCard'),
        r: kids.findIndex(k => k.id === 'rulesNote'),
        trackerCards: document.querySelectorAll('#trackerCard').length,
        trackerClass: document.querySelectorAll('.tracker-card').length,
        modals: document.querySelectorAll('#trackerModal').length
      };
    }""")
    c["card_position_after_winter_before_rules"] = (
        info["w"] >= 0 and info["t"] == info["w"] + 1 and info["r"] == info["t"] + 1)
    c["card_single_instance"] = info["trackerCards"] == 1 and info["trackerClass"] == 1 and info["modals"] == 1
    title = norm(page.locator("#trackerTitle").inner_text())
    c["card_title_exact"] = (TITLE in title) and title.startswith("8 ")
    c["card_badge_exact"] = norm(page.locator("#trackerCard .pill").inner_text()) == BADGE
    c["card_copy_exact"] = norm(page.locator("#trackerCard .aff-sub").inner_text()) == COPY
    c["card_button_exact"] = norm(page.locator("#trackerOpenBtn").inner_text()) == BTN
    c["card_zero_inputs"] = page.evaluate(
        "() => document.querySelectorAll('#trackerCard input, #trackerCard textarea, #trackerCard select').length") == 0
    c["card_one_button"] = page.evaluate("() => document.querySelectorAll('#trackerCard button').length") == 1
    return c


def impression_flow(page, bag):
    c = {}
    c["imp_zero_before_visible"] = (bag.count("tracker_card_impression") == 0 and
                                    page.evaluate("() => window.__bogeykingSettle.isTrackerImpressionSent()") is False)
    page.evaluate("() => document.getElementById('trackerCard').scrollIntoView({block: 'center'})")
    page.wait_for_timeout(600)
    c["imp_flag_true"] = page.evaluate("() => window.__bogeykingSettle.isTrackerImpressionSent()") is True
    c["imp_sent_when_50pct_visible"] = wait_for_event(page, bag, "tracker_card_impression", 1, 12000)
    page.wait_for_timeout(300)
    c["imp_exactly_once"] = bag.count("tracker_card_impression") == 1
    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_timeout(400)
    page.evaluate("() => document.getElementById('trackerCard').scrollIntoView({block: 'center'})")
    page.wait_for_timeout(700)
    c["imp_no_duplicate_after_reshow"] = bag.count("tracker_card_impression") == 1
    return c


def tracker_modal_flow(page, bag, prefix, shots=None, viewport_width=None):
    c = {}
    page.click("#trackerOpenBtn")
    page.wait_for_timeout(600)
    c[prefix + "modal_visible"] = (page.locator("#trackerModal").is_visible() and
                                   page.evaluate("() => !document.getElementById('trackerModal').classList.contains('hide')"))
    modal_text = norm(page.locator("#trackerModal .modal-panel").inner_text())
    c[prefix + "modal_title"] = "2027 골프 90일 연습·스코어 트래커 (보기왕)" in modal_text
    c[prefix + "modal_badge"] = BADGE in modal_text
    c[prefix + "modal_feature_lines_3"] = page.locator("#trackerModal .pm-features li").count() == 3
    c[prefix + "modal_price_hypothesis"] = ("가격 가설" in modal_text and "출시 전 가설" in modal_text)
    c[prefix + "modal_waitlist_btn_exact"] = norm(page.locator("#trackerWaitlistBtn").inner_text()) == WAIT_BTN
    c[prefix + "modal_zero_inputs"] = page.evaluate(
        "() => document.querySelectorAll('#trackerModal input, #trackerModal textarea, #trackerModal select').length") == 0
    if shots:
        shots.append(shot(page, shots_prefix(prefix) + "modal.png"))
        try:
            panel_path = os.path.join(SHOT_DIR, shots_prefix(prefix) + "modal_panel.png")
            page.locator("#trackerModal .modal-panel").screenshot(path=panel_path)
            shots.append(panel_path)
        except Exception:
            pass
    if viewport_width:
        box = page.locator("#trackerModal .modal-panel").bounding_box()
        c[prefix + "modal_fits_viewport"] = bool(box) and box["x"] >= -1 and (box["x"] + box["width"]) <= viewport_width + 1
        c[prefix + "modal_no_hscroll"] = page.evaluate(
            "() => document.documentElement.scrollWidth <= window.innerWidth")

    page.click("#trackerWaitlistBtn")
    page.wait_for_timeout(500)
    note_visible = page.locator("#trackerSurveyNote").is_visible()
    note_text = page.locator("#trackerSurveyNote").inner_text() if note_visible else ""
    c[prefix + "waitlist_note_shown"] = note_visible and ("사전 수요조사" in note_text)
    toast = page.evaluate("() => { const t = document.getElementById('toast'); return {show: t.classList.contains('show'), text: t.textContent}; }")
    c[prefix + "waitlist_toast_shown"] = bool(toast.get("show")) and ("실제 결제는 아직 없어요" in (toast.get("text") or ""))
    c[prefix + "waitlist_no_inputs_created"] = page.evaluate(
        "() => document.querySelectorAll('#trackerModal input, #trackerModal textarea, #trackerModal select').length") == 0
    if shots:
        shots.append(shot(page, shots_prefix(prefix) + "waitlist.png"))

    # GA4 collect는 gtag 배치 지연(~5초)이 있어 DOM 확인 후 이벤트를 충분히 기다린다
    c[prefix + "click_event_fired"] = wait_for_event(page, bag, "tracker_card_click", 1, 12000)
    c[prefix + "modal_open_event_fired"] = wait_for_event(page, bag, "tracker_card_modal_open", 1, 8000)
    c[prefix + "waitlist_event_fired"] = wait_for_event(page, bag, "tracker_card_waitlist_click", 1, 8000)

    page.click("#trackerModal .modal-x")
    page.wait_for_timeout(350)
    c[prefix + "modal_close_x"] = page.evaluate("() => document.getElementById('trackerModal').classList.contains('hide')")

    page.evaluate("() => window.__bogeykingSettle.openTrackerModal()")
    page.wait_for_timeout(300)
    esc_open = page.evaluate("() => !document.getElementById('trackerModal').classList.contains('hide')")
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    c[prefix + "modal_close_esc"] = bool(esc_open) and page.evaluate(
        "() => document.getElementById('trackerModal').classList.contains('hide')")

    page.evaluate("() => window.__bogeykingSettle.openTrackerModal()")
    page.wait_for_timeout(300)
    page.locator("#trackerModal .modal-backdrop").click(position={"x": 8, "y": 8})
    page.wait_for_timeout(300)
    c[prefix + "modal_close_backdrop"] = page.evaluate(
        "() => document.getElementById('trackerModal').classList.contains('hide')")
    return c


def shots_prefix(prefix):
    return "tracker_" + prefix.replace("m_", "mobile_").replace("d_", "desktop_")


def run_existing_regression(page, bag, prefix):
    c = {}
    page.evaluate("() => window.scrollTo(0, 0)")
    page.fill("#onbName", SENT_NAME)
    page.fill("#meetingName", SENT_MEETING)
    page.click("#onbTryBtn")
    page.wait_for_timeout(1300)
    c[prefix + "onb_result_visible"] = page.locator("#onbResult").is_visible()
    c[prefix + "sum_total_filled"] = page.evaluate(
        "() => { const t = document.getElementById('sumTotal').textContent.trim(); return !!t && t !== '–' && t !== '-'; }")
    c[prefix + "sum_per_person_filled"] = page.evaluate(
        "() => { const t = document.getElementById('sumPerPerson').textContent.trim(); return !!t && t !== '–' && t !== '-'; }")
    c[prefix + "member_rows_ge4"] = page.evaluate("() => document.querySelectorAll('#memberTbody tr').length") >= 4
    c[prefix + "transfers_nonempty"] = page.evaluate(
        "() => (document.getElementById('transfers').textContent || '').trim().length > 0")
    c[prefix + "kakao_text_nonempty"] = page.evaluate(
        "() => (document.getElementById('kakaoText').textContent || '').trim().length > 0")
    c[prefix + "no_hscroll_after_result"] = page.evaluate(
        "() => document.documentElement.scrollWidth <= window.innerWidth")

    page.click("#copyBtn")
    page.wait_for_timeout(300)
    page.click("#saveRoundBtn2")
    page.wait_for_timeout(450)
    c[prefix + "rounds_box_has_item"] = page.evaluate(
        "() => document.querySelectorAll('#roundsBox .round-item').length") >= 1

    page.click('.gtab[data-gtab="season"]')
    page.wait_for_timeout(350)
    c[prefix + "season_panel_visible"] = page.locator("#gpanelSeason").is_visible()
    page.click('.gtab[data-gtab="me"]')
    page.wait_for_timeout(250)

    page.click(".pro-chip")
    page.wait_for_timeout(400)
    c[prefix + "pro_modal_opens"] = page.locator("#proModal").is_visible()
    c[prefix + "pro_modal_zero_inputs"] = page.evaluate(
        "() => document.querySelectorAll('#proModal input, #proModal textarea, #proModal select').length") == 0
    page.click("#proWaitlistBtn")
    page.wait_for_timeout(300)
    c[prefix + "pro_note_shown"] = page.locator("#proSurveyNote").is_visible()
    page.click("#proModal .modal-x")
    page.wait_for_timeout(300)
    c[prefix + "pro_modal_closes"] = page.evaluate("() => document.getElementById('proModal').classList.contains('hide')")

    page.click("#saveCardBtn")
    page.wait_for_timeout(1200)
    c[prefix + "share_button_visible"] = page.locator("#shareCardBtn").is_visible()
    if c[prefix + "share_button_visible"]:
        page.click("#shareCardBtn")
        page.wait_for_timeout(900)

    page.evaluate("""() => {
      const a = document.querySelector('[data-coupang]');
      if (!a) return false;
      a.addEventListener('click', function (e) { e.preventDefault(); }, {once: true});
      a.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true}));
      return true;
    }""")
    page.wait_for_timeout(350)
    c[prefix + "no_hscroll_final"] = page.evaluate(
        "() => document.documentElement.scrollWidth <= window.innerWidth")

    # GA4 collect는 gtag 배치 지연(~5초) → 기존 이벤트 10종이 다 올 때까지 한 번만 기다린다
    waited = 0
    while waited < 16000:
        if all(bag.count(n) >= 1 for n in OLD_EVENTS):
            break
        page.wait_for_timeout(250)
        waited += 250
    page.wait_for_timeout(300)
    c[prefix + "calc_event"] = bag.count("golf_settle_calc") >= 1
    c[prefix + "kakao_copy_event"] = bag.count("kakao_copy") >= 1
    c[prefix + "round_save_event"] = bag.count("round_save") >= 1
    c[prefix + "season_view_event"] = bag.count("season_view") >= 1
    c[prefix + "pro_modal_open_event"] = bag.count("pro_modal_open") >= 1
    c[prefix + "pro_waitlist_event"] = bag.count("pro_waitlist_click") >= 1
    c[prefix + "card_download_event"] = bag.count("card_download") >= 1
    c[prefix + "share_card_download_event"] = any(
        (e.get("props") or {}).get("method") == "download" for e in bag.events("share_card"))
    c[prefix + "card_share_event"] = bag.count("card_share") >= 1
    c[prefix + "coupang_cta_click_event"] = bag.count("coupang_cta_click") >= 1
    return c


def fill_sentinels(page):
    page.fill("#onbName", SENT_NAME)
    page.fill("#meetingName", SENT_MEETING)
    page.fill("#expName", SENT_ITEM)
    page.fill("#expAmount", SENT_AMOUNT)
    page.evaluate("() => { const el = document.getElementById('expAmount'); if (el) el.dispatchEvent(new Event('input', {bubbles: true})); }")


def source_checks():
    c = {}
    cur_bytes = open(os.path.join(HERE, TARGET), "rb").read()
    cur = cur_bytes.decode("utf-8")
    base_bytes = git_show(TARGET)
    base = base_bytes.decode("utf-8") if base_bytes else ""

    # 1) 기존 섹션 1~7 마크업·카피 무변경 (HEAD 기준 <main> 시작 ~ rulesNote 직전까지가 원문 그대로 존재)
    m_start = base.find("<main>")
    m_end = base.find('<details class="use-note" id="rulesNote">')
    base_main_prefix = base[m_start:m_end] if (m_start >= 0 and m_end > m_start) else ""
    c["src_sections_1to7_markup_unchanged"] = bool(base_main_prefix) and (cur.count(base_main_prefix) == 1)

    # 2) Pro fake-door 모달 무변경
    p_start = base.find("<!-- Pro fake-door 모달")
    p_end = base.find("</div>\n\n<script>", p_start) if p_start >= 0 else -1
    base_pro_modal = base[p_start:p_end] if (p_start >= 0 and p_end > p_start) else ""
    c["src_pro_modal_unchanged"] = bool(base_pro_modal) and (cur.count(base_pro_modal) == 1)

    # 3) EVENT_NAMES: 기존 10개 순서 유지 + 신규 4종만 추가 (총 14)
    mm = re.search(r"var EVENT_NAMES = \[(.*?)\];", cur)
    names = re.findall(r"'([a-z0-9_]+)'", mm.group(1)) if mm else []
    c["src_event_names_old10_preserved"] = names[:10] == OLD_EVENTS
    c["src_event_names_new4_added"] = names[10:] == NEW_EVENTS and len(names) == 14
    c["src_placement_constant"] = ("TRACKER_PLACEMENT = 'settlement_bottom'" in cur)

    # 4) 트래커 카드·모달 1개씩만
    c["src_single_tracker_card_markup"] = (cur.count('id="trackerCard"') == 1 and cur.count('class="card tracker-card"') == 1)
    c["src_single_tracker_modal_markup"] = cur.count('id="trackerModal"') == 1
    stat_start = cur.find('<div class="modal-back hide" id="trackerModal"')
    stat_end = cur.find("\n<script>", stat_start)
    modal_chunk = cur[stat_start:stat_end] if (stat_start >= 0 and stat_end > stat_start) else ""
    c["src_tracker_modal_has_no_input_markup"] = bool(modal_chunk) and not re.search(r"<(input|textarea|select)\b", modal_chunk)

    # 5) 동결: playground/ 추적 파일 전체가 기준 커밋과 바이트 동일
    ls = subprocess.run(["git", "-C", HERE, "ls-files", "playground"], capture_output=True, text=True)
    files = [x for x in ls.stdout.splitlines() if x.strip()]
    unchanged = 0
    changed = []
    for f in files:
        base_blob = git_show(f)
        try:
            wb = open(os.path.join(HERE, f), "rb").read()
        except OSError:
            changed.append(f)
            continue
        if base_blob is not None and sha256_bytes(wb) == sha256_bytes(base_blob):
            unchanged += 1
        else:
            changed.append(f)
    c["src_playground_all_files_unchanged"] = (len(files) > 0 and len(changed) == 0)
    c["src_playground_unchanged_count_info"] = True
    for f in FROZEN_FILES:
        base_blob = git_show(f)
        wb = open(os.path.join(HERE, f), "rb").read() if os.path.exists(os.path.join(HERE, f)) else b""
        c["frozen_" + os.path.basename(f).replace(".", "_") + "_unchanged"] = (
            base_blob is not None and sha256_bytes(wb) == sha256_bytes(base_blob))
    c["_src_playground_files_total"] = len(files)
    c["_src_playground_files_unchanged"] = unchanged
    c["_src_playground_files_changed"] = changed
    c["_src_sha256"] = sha256_bytes(cur_bytes)
    return c, cur_bytes, base


def summarize_bag(bag):
    entries = bag.all_entries()
    statuses = {}
    for b in bag.batches:
        st = str(b["status"])
        statuses[st] = statuses.get(st, 0) + 1
    counts = {}
    for e in entries:
        en = e.get("en")
        if en:
            counts[en] = counts.get(en, 0) + 1
    tracker_entries = [e for e in entries if e.get("en") in NEW_EVENTS]
    tracker_status_by_event = {}
    for name in NEW_EVENTS:
        tracker_status_by_event[name] = [str(e.get("status")) for e in tracker_entries if e.get("en") == name]
    return {
        "total_collect_requests": len(bag.batches),
        "collect_http_statuses": statuses,
        "event_counts": counts,
        "tracker_event_counts": {n: counts.get(n, 0) for n in NEW_EVENTS},
        "existing_event_counts": {n: counts.get(n, 0) for n in OLD_EVENTS},
        "tracker_event_statuses": tracker_status_by_event,
        "tracker_event_props": [{"en": e["en"], "props": e["props"]} for e in tracker_entries],
        "collect_204_all": (len(statuses) > 0 and all(k in ("200", "204") for k in statuses.keys())),
        "console_errors": bag.console_errors,
        "page_errors": bag.page_errors,
        "bad_responses": bag.bad_responses,
        "downloads": [d.get("filename") for d in bag.downloads],
        "screenshots": bag.screenshots,
    }


def main():
    os.makedirs(SHOT_DIR, exist_ok=True)
    url = BASE_URL or LOCAL_URL
    srv = None if BASE_URL else serve()
    result = {
        "tag": TAG, "url": url, "started_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "checks": {}, "screenshots": [], "downloads": [],
        "console_errors": [], "page_errors": [], "bad_responses": [],
    }
    shots = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # --- 1) 데스크톱 1280: 기존 정산기 기능 회귀 ---
        dbag_reg = Bag()
        ctx = new_context(browser, 1280, 900, init_script=SHARE_STUB)
        page = ctx.new_page(); dbag_reg.attach(page)
        page.goto(url, wait_until="load"); page.wait_for_timeout(1200)
        dchecks_reg = run_existing_regression(page, dbag_reg, "d_")
        ctx.close()

        # --- 2) 데스크톱 1280: 트래커 카드 → 노출 → 모달 → 사전 신청 ---
        dbag = Bag()
        ctx = new_context(browser, 1280, 900, init_script=SHARE_STUB)
        page = ctx.new_page(); dbag.attach(page)
        page.goto(url, wait_until="load"); page.wait_for_timeout(1200)
        dchecks = {}
        dchecks["d_no_hscroll_top"] = page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth")
        fill_sentinels(page)
        dchecks["d_sentinels_entered"] = page.evaluate(
            "([n, m, i, a]) => document.getElementById('onbName').value === n && document.getElementById('meetingName').value === m && document.getElementById('expName').value === i && String(document.getElementById('expAmount').value) === a",
            [SENT_NAME, SENT_MEETING, SENT_ITEM, SENT_AMOUNT])
        dchecks.update(check_tracker_card_static(page))
        dchecks.update(impression_flow(page, dbag))
        shots.append(shot(page, "tracker_desktop_01_card.png"))
        try:
            card_path = os.path.join(SHOT_DIR, "tracker_desktop_02_card_element.png")
            page.locator("#trackerCard").screenshot(path=card_path)
            shots.append(card_path)
        except Exception:
            pass
        dchecks.update(tracker_modal_flow(page, dbag, "d_", shots=shots, viewport_width=1280))
        dchecks["d_no_hscroll_after_flow"] = page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth")
        # 이벤트 순서: impression → click → modal_open → waitlist
        dseq = [e["en"] for e in dbag.all_entries() if e.get("en") in NEW_EVENTS]
        dchecks["d_tracker_event_sequence_prefix"] = dseq[:4] == ["tracker_card_impression", "tracker_card_click",
                                                                  "tracker_card_modal_open", "tracker_card_waitlist_click"]
        dchecks["d_tracker_click_once"] = dbag.count("tracker_card_click") == 1
        dchecks["d_tracker_waitlist_once"] = dbag.count("tracker_card_waitlist_click") == 1
        ctx.close()

        # --- 3) 모바일 375: 기존 정산기 기능 회귀 ---
        mbag_reg = Bag()
        ctx = new_context(browser, 375, 812, mobile=True, init_script=SHARE_STUB)
        page = ctx.new_page(); mbag_reg.attach(page)
        page.goto(url, wait_until="load"); page.wait_for_timeout(1200)
        mchecks_reg = run_existing_regression(page, mbag_reg, "m_")
        ctx.close()

        # --- 4) 모바일 375: 트래커 카드 → 노출 → 모달 → 사전 신청 ---
        mbag = Bag()
        ctx = new_context(browser, 375, 812, mobile=True)
        page = ctx.new_page(); mbag.attach(page)
        page.goto(url, wait_until="load"); page.wait_for_timeout(1200)
        mchecks = {}
        mchecks["m_no_hscroll_top"] = page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth")
        fill_sentinels(page)
        mchecks.update(check_tracker_card_static(page))
        mchecks.update(impression_flow(page, mbag))
        box = page.locator("#trackerCard").bounding_box()
        mchecks["m_card_within_viewport"] = bool(box) and box["x"] >= -1 and (box["x"] + box["width"]) <= 376
        btn_box = page.locator("#trackerOpenBtn").bounding_box()
        mchecks["m_button_tap_height_ge44"] = bool(btn_box) and btn_box["height"] >= 44
        mchecks["m_no_hscroll_card"] = page.evaluate("() => document.documentElement.scrollWidth <= window.innerWidth")
        shots.append(shot(page, "tracker_mobile_01_card.png"))
        try:
            card_path = os.path.join(SHOT_DIR, "tracker_mobile_02_card_element.png")
            page.locator("#trackerCard").screenshot(path=card_path)
            shots.append(card_path)
        except Exception:
            pass
        mchecks.update(tracker_modal_flow(page, mbag, "m_", shots=shots, viewport_width=375))
        mseq = [e["en"] for e in mbag.all_entries() if e.get("en") in NEW_EVENTS]
        mchecks["m_tracker_event_sequence"] = mseq[:4] == ["tracker_card_impression", "tracker_card_click",
                                                            "tracker_card_modal_open", "tracker_card_waitlist_click"]
        ctx.close()

        # --- 5) IntersectionObserver 미지원 폴백: scroll 이벤트로 1회 노출 ---
        fbag = Bag()
        ctx = new_context(browser, 1280, 900, clipboard=False, init_script=FALLBACK_SCRIPT)
        page = ctx.new_page(); fbag.attach(page)
        page.goto(url, wait_until="load"); page.wait_for_timeout(1200)
        fchecks = {}
        fchecks["fallback_no_intersection_observer"] = page.evaluate("() => typeof window.IntersectionObserver !== 'function'")
        fchecks["fallback_imp_zero_before_visible"] = fbag.count("tracker_card_impression") == 0
        page.evaluate("() => document.getElementById('trackerCard').scrollIntoView({block: 'center'})")
        page.wait_for_timeout(900)
        fchecks["fallback_imp_sent_on_scroll"] = wait_for_event(page, fbag, "tracker_card_impression", 1, 12000)
        page.wait_for_timeout(400)
        fchecks["fallback_imp_exactly_once"] = fbag.count("tracker_card_impression") == 1
        page.evaluate("() => window.scrollTo(0, 0)")
        page.wait_for_timeout(300)
        page.evaluate("() => document.getElementById('trackerCard').scrollIntoView({block: 'center'})")
        page.wait_for_timeout(600)
        fchecks["fallback_imp_no_duplicate_after_reshow"] = fbag.count("tracker_card_impression") == 1
        ctx.close()

        # --- 6) 라이브 HTML 해시 일치(라이브 실행 시) ---
        live_checks = {}
        if BASE_URL:
            try:
                with urllib.request.urlopen(BASE_URL, timeout=30) as resp:
                    live_bytes = resp.read()
                    live_status = resp.status
                local_bytes = open(os.path.join(HERE, TARGET), "rb").read()
                live_checks["live_http_200"] = (live_status == 200)
                live_checks["live_html_matches_local_sha256"] = (sha256_bytes(live_bytes) == sha256_bytes(local_bytes))
                result["live_html_sha256"] = sha256_bytes(live_bytes)
                result["local_html_sha256"] = sha256_bytes(local_bytes)
            except Exception as e:
                live_checks["live_http_200"] = False
                live_checks["live_html_matches_local_sha256"] = False
                result["live_fetch_error"] = str(e)

        browser.close()

    # --- 소스/동결 체크 ---
    src, cur_bytes, base = source_checks()

    # --- 이벤트 분석 ---
    bags = {"desktop_regression": dbag_reg, "desktop_tracker": dbag, "mobile_regression": mbag_reg,
            "mobile_tracker": mbag, "fallback": fbag}
    summaries = {k: summarize_bag(v) for k, v in bags.items()}
    combined_counts = {}
    for s in summaries.values():
        for k, v in s["event_counts"].items():
            combined_counts[k] = combined_counts.get(k, 0) + v

    all_checks = {}
    all_checks.update(dchecks_reg); all_checks.update(dchecks)
    all_checks.update(mchecks_reg); all_checks.update(mchecks); all_checks.update(fchecks)
    all_checks.update(live_checks)
    for k, v in src.items():
        if not k.startswith("_"):
            all_checks[k] = v

    # 신규 GA4 4종: 전 이벤트 204 + placement 단일 + 비식별
    tracker_statuses = {}
    tracker_props = []
    for s in summaries.values():
        for en, sts in s["tracker_event_statuses"].items():
            tracker_statuses.setdefault(en, []).extend(sts)
        tracker_props.extend(s["tracker_event_props"])
    all_checks["ga4_new_events_all_present"] = all(combined_counts.get(n, 0) > 0 for n in NEW_EVENTS)
    all_checks["ga4_new_events_all_http_204"] = all(
        len(tracker_statuses.get(n, [])) > 0 and all(x == "204" for x in tracker_statuses.get(n, []))
        for n in NEW_EVENTS)
    all_checks["ga4_tracker_props_only_placement"] = (
        len(tracker_props) > 0 and all(list(p["props"].keys()) == ["placement"] and p["props"].get("placement") == PLACEMENT
                                       for p in tracker_props))
    all_checks["ga4_tracker_values_ascii_safe"] = all(
        re.fullmatch(r"[a-zA-Z0-9_-]{1,40}", str(v)) is not None for p in tracker_props for v in p["props"].values())

    # 기존 이벤트 10종: 정의 유지 + UI 경유 전부 수집(200/204)
    all_checks["ga4_existing_events_all_present"] = all(combined_counts.get(n, 0) > 0 for n in OLD_EVENTS)
    existing_status_bad = []
    for s in summaries.values():
        for e in []:
            pass
    for name, bag in bags.items():
        for b in bag.batches:
            for en in b["entries"]:
                if en.get("en") in OLD_EVENTS and str(b.get("status")) not in ("200", "204"):
                    existing_status_bad.append((name, en.get("en"), b.get("status")))
    all_checks["ga4_existing_events_status_ok"] = len(existing_status_bad) == 0

    # 노출 1회(페이지별) — desktop_tracker / mobile_tracker / fallback 각 1
    for name in ("desktop_tracker", "mobile_tracker", "fallback"):
        all_checks[f"ga4_{name}_impression_exactly_once"] = summaries[name]["tracker_event_counts"]["tracker_card_impression"] == 1

    # 입력값 유출 0 — 모든 collect 요청 원문+URL디코드 문자열에서 센티널 미검출
    blob_parts = []
    for bag in bags.values():
        for b in bag.collect_bodies:
            blob_parts.append(b)
            blob_parts.append(urllib.parse.unquote_plus(b))
    blob = "\n".join(blob_parts)
    leaked = [s for s in SENTINELS if s in blob]
    all_checks["ga4_no_input_value_leak"] = len(leaked) == 0
    # 트래커 이벤트 파라미터에는 한글 조각도 없어야 함
    all_checks["ga4_no_korean_in_tracker_props"] = all(
        re.search(r"[가-힣]", json.dumps(p, ensure_ascii=False)) is None for p in tracker_props)

    # 콘솔·페이지 에러 0, 같은 출처 4xx 0 (전 페이지)
    console_errors = [x for bag in bags.values() for x in bag.console_errors]
    page_errors = [x for bag in bags.values() for x in bag.page_errors]
    bad_responses = [x for bag in bags.values() for x in bag.bad_responses]
    all_checks["console_errors_zero"] = len(console_errors) == 0
    all_checks["page_errors_zero"] = len(page_errors) == 0
    all_checks["same_origin_4xx_zero"] = len(bad_responses) == 0
    all_checks["collect_http_204_all"] = all(s["collect_204_all"] for s in summaries.values())

    failed = [k for k, v in all_checks.items() if not k.startswith("_") and v is False]
    result["checks"] = all_checks
    result["failed_checks"] = failed
    result["all_passed"] = len(failed) == 0
    result["total_checks"] = len([k for k in all_checks if not k.startswith("_")])
    result["events"] = {
        "bag_summaries": summaries,
        "combined_event_counts": combined_counts,
        "required_new_events_present": {n: combined_counts.get(n, 0) > 0 for n in NEW_EVENTS},
        "required_existing_events_present": {n: combined_counts.get(n, 0) > 0 for n in OLD_EVENTS},
        "tracker_event_statuses": tracker_statuses,
        "tracker_event_props": tracker_props,
        "leaked_sentinels": leaked,
    }
    result["source_info"] = {k: v for k, v in src.items() if k.startswith("_")}
    result["screenshots"] = [s for s in shots if s]
    result["downloads"] = [d for bag in bags.values() for d in bag.downloads]
    result["console_errors"] = console_errors
    result["page_errors"] = page_errors
    result["bad_responses"] = bad_responses
    result["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({
        "tag": TAG, "url": url, "all_passed": result["all_passed"], "failed_checks": failed,
        "total_checks": result["total_checks"], "combined_event_counts": combined_counts,
        "tracker_event_statuses": tracker_statuses,
        "screenshots": result["screenshots"], "downloads": [d.get("filename") for d in result["downloads"]],
        "console_errors": console_errors, "page_errors": page_errors, "bad_responses": bad_responses,
        "out": OUT,
    }, ensure_ascii=False, indent=2))
    if srv:
        srv.shutdown()
    return 0 if result["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
