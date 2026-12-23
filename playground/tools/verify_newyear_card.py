#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 「보기왕 새해 덕담 카드 메이커」(playground/newyear-card.html) + 허브 카드 로컬·라이브 전수 검증 (Playwright)

검증 항목 (604행 5종 퀄리티 게이트 + 명세 v1.1)
  · JS 콘솔·페이지 에러 0 / 데스크톱 1280 · 모바일 375 가로 스크롤 0 / 같은 출처 4xx 0 / GA4 collect 204
  · 허브: 캐릭터·변환 놀이 최초 LIVE 카드(#enter-newyear-card·href newyear-card.html·썸네일 640×480 WebP)
    카드 27 · LIVE 6 · 준비중 21 · 기존 LIVE 5종 무손상 · 캐릭터 칩 '지금 바로 1종!'
  · 홈: 4대상×3문구=12종 정확 텍스트·기본 표정/테마 매핑, 표정 6종(img 640×640 WebP·수동 변경), 테마 4종(수동 변경),
    별명 최대 10자·Canvas 전용·GA4/로컬스토리지 미전송·빈 별명 균형 보정, 100% 무제한(티켓·결제·가입 0),
    AdSense head·privacy 푸터·adMode=own 하우스 배너, word-break: keep-all
  · 운빨 덕담 랜덤 룰렛: 0.6초 회전·spinning/landed 클래스·희귀 등급 S/A/B 배지·등급 분포(15/35/50%)·폭죽 파티클·Web Audio·음소거
  · 3D 호일 틸트: pointermove·deviceorientation 반응, pointerleave 리셋, prefers-reduced-motion 정적 모드
  · 1080×1350 PNG: 12문구 전수 레이아웃(54~60px·3줄 이내·y=730~1030), CTA 34px 2줄(y=1170~1278)·프레임 겹침 0·대비 ≥4.5:1,
    다운로드 파일명 bogeyking-2027-card-{id}.png·실물 PNG 크기/치수
  · 저장·공유 후 동선: afterZone(핀볼·아기 뱀 크로스 프로모션 + 굿즈 fake-door 입력칸 0 모달 + ny_goods_intent/ny_playground_click),
    공유 텍스트·UTM(utm_source=card&utm_medium=share&utm_campaign=ny2027)
  · GA4: module_enter·ny_card_view·ny_phrase_select·ny_random_spin·card_roulette·ny_theme_change·ny_card_download·card_download·share·ny_card_share·ny_goods_intent·ny_playground_click
  · 모바일 375px: 2열 대상 탭·터치 탭·버튼 48px+·가로 스크롤 0·라이브 375px 스크린샷(downloads/newyear-card-375px.png)

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_newyear_card.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_newyear_card.py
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
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-newyear-card-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-newyear-card-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8796)
BASE_URL = os.environ.get("PG_BASE_URL")
EV_WAIT = 8000

SHARE_URL = "https://stepbystep-sketch.github.io/playground/newyear-card.html?utm_source=card&utm_medium=share&utm_campaign=ny2027"
SHARE_TEXT = "[보기왕 2027 새해 덕담 카드] 3초 만에 나만의 보기왕 새해 카드 만들기 🌅"
CTA_LINES = ["나도 3초 만에 덕담 카드 만들기 ▶", "stepbystep-sketch.github.io/playground"]

CATS = [
    ("golf", "골프·동반자"),
    ("family", "가족·어른"),
    ("work", "직장·동료"),
    ("friends", "친구·유머"),
]
PHRASES = [
    {"id": "ny-01", "category": "golf", "text": "2027년엔 OB 없이 페어웨이만! 올해 라운드도 잘 부탁해요 ⛳", "expr": "confident_thumb", "theme": "emerald_gold", "grade": "A"},
    {"id": "ny-02", "category": "golf", "text": "보기만 해도 대성공! 타수는 줄고 웃음은 늘어나는 한 해 되세요 😄", "expr": "happy_bogey", "theme": "sunrise_orange", "grade": "B"},
    {"id": "ny-03", "category": "golf", "text": "올해는 90타 탈출·버디 풍년! 지갑은 지키고 스코어만 낮추자 🏌️", "expr": "sparkle_fight", "theme": "neon_mint", "grade": "S"},
    {"id": "ny-04", "category": "family", "text": "2027년 새해, 건강이 최고입니다! 늘 웃음 가득한 한 해 보내세요 🌅", "expr": "polite_bow", "theme": "hanji_gold", "grade": "B"},
    {"id": "ny-05", "category": "family", "text": "올 한 해 고생 많으셨어요! 내년엔 바라는 일 다 술술 풀리길 응원합니다 🍀", "expr": "warm_heart", "theme": "sunrise_orange", "grade": "A"},
    {"id": "ny-06", "category": "family", "text": "복은 가득, 걱정은 제로! 온 가족이 평안하고 행복한 2027년 되세요 🧧", "expr": "polite_bow", "theme": "hanji_gold", "grade": "S"},
    {"id": "ny-07", "category": "work", "text": "2027년엔 칼퇴·연봉 상승·건강 3박자 다 잡으시길 응원합니다! 💼", "expr": "confident_thumb", "theme": "neon_mint", "grade": "B"},
    {"id": "ny-08", "category": "work", "text": "올해도 함께해서 든든했습니다. 새해엔 더 좋은 일만 가득하세요 ✨", "expr": "warm_heart", "theme": "emerald_gold", "grade": "A"},
    {"id": "ny-09", "category": "work", "text": "야근은 멀리, 보너스는 가까이! 2027년 꽃길만 걸으세요 🚀", "expr": "sparkle_fight", "theme": "neon_mint", "grade": "S"},
    {"id": "ny-10", "category": "friends", "text": "2027년엔 다이어트도, 저축도, 갓생도… 일단 새해 복부터 챙기자! 🎊", "expr": "cheeky_grin", "theme": "neon_mint", "grade": "S"},
    {"id": "ny-11", "category": "friends", "text": "내년에도 내 편 들어줄 거지? 2027년 우리 둘 다 대박 나자! 🔥", "expr": "warm_heart", "theme": "sunrise_orange", "grade": "A"},
    {"id": "ny-12", "category": "friends", "text": "아무 일 없어도 행복한 게 최고! 올해도 무사히, 유쾌하게 가보자고 🥳", "expr": "happy_bogey", "theme": "sunrise_orange", "grade": "B"},
]
PHRASE_BY_ID = {p["id"]: p for p in PHRASES}
EXPRS = ["confident_thumb", "happy_bogey", "sparkle_fight", "polite_bow", "warm_heart", "cheeky_grin"]
THEMES = ["emerald_gold", "sunrise_orange", "hanji_gold", "neon_mint"]
GRADE_POOLS = {
    "S": ["ny-03", "ny-06", "ny-09", "ny-10"],
    "A": ["ny-01", "ny-05", "ny-08", "ny-11"],
    "B": ["ny-02", "ny-04", "ny-07", "ny-12"],
}
GRADE_LABEL = {"S": "S등급 · 희귀 덕담", "A": "A등급 · 행운 덕담", "B": "B등급 · 기본 덕담"}

BAD_COPY = ["현금 보상", "환전", "도박", "배팅", "잭팟", "가입 필수", "결제 필수", "회원가입 필수"]
REQ_COPY = ["100% 무제한 무료", "결제·가입 없음", "실사진 수집 없음", "개인정보 직접 수집 없음", "Canvas 렌더링에만"]
REQ_FOOTER = ["100% 무제한 무료", "유료 결제 없음", "회원가입 없음", "실사진 수집 없음", "개인정보 직접 수집 없음", "Canvas 렌더링에만"]
NICK_PROBE = "ZZNICK9876"

# 병렬(Auth) 작업과 무관한 동결 공용 자산만 해시 비교(내가 건드리지 않았음 확인)
FROZEN_FILES = [
    "playground/brain-snap.html",
    "playground/brain-levels.js",
    "playground/assets/playground-shared.js",
    "playground/assets/playground-shared.css",
    "ads.txt",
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
        self.all_requests = []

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
        try:
            post = req.post_data or ""
        except Exception:
            post = ""
        if url.startswith("http"):
            self.all_requests.append({"url": url[:500], "post": post[:6000]})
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
    return page.evaluate("() => window.__newyearCardDebug.snapshot()")


def layout(page):
    return page.evaluate("() => window.__newyearCardDebug.layout()")


def card_png(page):
    data_url = page.evaluate("() => window.__newyearCardDebug.canvasDataURL()")
    return base64.b64decode(data_url.split(",", 1)[1])


def save_png(png, name, bag):
    path = os.path.join(SHOT_DIR, name)
    with open(path, "wb") as f:
        f.write(png)
    bag.screenshots.append(name)
    return path


def png_info(png):
    im = Image.open(io.BytesIO(png))
    return im.format, im.size, len(png)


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


def check_layout(checks, prefix, lay, nick=None):
    ph = lay["phrase"]
    checks[prefix + "_font_54_60"] = 54 <= ph["fontSize"] <= 60
    checks[prefix + "_lines_le3"] = 1 <= ph["lineCount"] <= 3
    checks[prefix + "_block_730_1030"] = ph["blockTop"] >= 730 and ph["blockBottom"] <= 1030
    checks[prefix + "_lineheight_1_38"] = abs(ph["lineHeight"] - round(ph["fontSize"] * 1.38, 2)) <= 0.02
    # 토큰 개행(keep-all): 각 줄이 단어 중간에서 시작하지 않음(텍스트 공백 토큰 연결 검증)
    joined = " ".join(l["text"] for l in ph["lines"])
    checks[prefix + "_text_intact"] = joined == ph["text"] and all(l["x"] >= 72 and l["x"] + l["w"] <= 1008 for l in ph["lines"])
    # no orphan emoji-only last line
    last = ph["lines"][-1]["text"]
    checks[prefix + "_no_orphan_emoji_line"] = not (len(ph["lines"]) > 1 and not any(ch.isalnum() for ch in last))
    cap = lay["capsule"]
    checks[prefix + "_capsule_72_140"] = cap["y"] == 72 and cap["h"] == 68 and cap["x"] >= 72 and cap["x"] + cap["w"] <= 1008 and cap["fontSize"] == 32
    checks[prefix + "_capsule_text"] = cap["text"] == "2027 NEW YEAR · 보기왕 덕담 카드"
    ch = lay["charRect"]
    checks[prefix + "_char_500"] = ch["w"] == 500 and ch["h"] == 500 and ch["x"] == 290
    cta = lay["cta"]
    checks[prefix + "_cta_box_1170_1278"] = cta["x"] == 72 and cta["y"] == 1170 and cta["w"] == 936 and cta["h"] == 108
    checks[prefix + "_cta_34px"] = cta["fontSize"] == 34
    checks[prefix + "_cta_2lines"] = [l["text"] for l in cta["lines"]] == CTA_LINES
    checks[prefix + "_cta_inside_box"] = all(l["x"] >= cta["x"] and l["x"] + l["w"] <= cta["x"] + cta["w"] and
                                              l["y"] >= cta["y"] and l["y"] + l["h"] <= cta["y"] + cta["h"] for l in cta["lines"])
    checks[prefix + "_cta_safe_72"] = all(l["x"] >= 72 and l["x"] + l["w"] <= 1008 and l["y"] >= 72 and l["y"] + l["h"] <= 1278 for l in cta["lines"])
    checks[prefix + "_cta_no_frame_overlap"] = (lay["ctaOverlapFrame"] is False) and (lay["ctaOutOfSafe"] is False)
    # 프레임 스트로크 내부 경계와 CTA 라인 박스 사이 실간격(px)
    sx = lay["frame"]["strokeInner"]["x"]; sy = lay["frame"]["strokeInner"]["y"]
    ex = sx + lay["frame"]["strokeInner"]["w"]; ey = sy + lay["frame"]["strokeInner"]["h"]
    gaps = [min(l["x"] - sx, l["y"] - sy, ex - (l["x"] + l["w"]), ey - (l["y"] + l["h"])) for l in cta["lines"]]
    lay["ctaFrameGapMin"] = round(min(gaps), 1) if gaps else 0
    checks[prefix + "_cta_frame_gap_ge20"] = lay["ctaFrameGapMin"] >= 20
    checks[prefix + "_cta_contrast_4_5"] = cta["contrast"] >= 4.5
    if nick is None:
        checks[prefix + "_from_hidden"] = lay["from"] is None
    else:
        fr = lay["from"]
        checks[prefix + "_from_visible"] = bool(fr) and fr["text"] == "From. " + nick
        checks[prefix + "_from_box_1050_1120"] = bool(fr) and fr["y"] >= 1050 and fr["y"] + fr["h"] <= 1120 and fr["x"] >= 72 and fr["x"] + fr["w"] <= 1008
    return lay


def open_module(page, base, bag, checks):
    """허브에서 진입(module_enter 검증 포함)."""
    page.goto(base, wait_until="load")
    page.wait_for_timeout(900)
    page.click("#enter-newyear-card")
    page.wait_for_url("**/newyear-card.html", timeout=9000)
    page.wait_for_timeout(800)
    checks["module_enter_event"] = wait_event(page, bag, "module_enter", 1,
                                              pred=lambda p: p.get("module") == "newyear_card" and p.get("source") == "hub")


def desktop_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True,
                              permissions=["clipboard-read", "clipboard-write"])
    page = ctx.new_page()
    bag.attach(page)

    # ── 1. 허브 ──
    page.goto(base, wait_until="load")
    page.wait_for_timeout(900)
    checks["hub_title"] = "놀이터" in page.title()
    ok, o = no_overflow(page)
    checks["hub_desktop_no_overflow"] = ok
    checks["hub_cards_27"] = page.locator(".mcard").count() == 27
    checks["hub_live_6"] = page.locator(".mcard.live").count() == 6
    checks["hub_soon_21"] = page.locator(".mcard.soon").count() == 21
    checks["hub_summary_live6"] = ("LIVE 6" in page.inner_text("#homeSummary") and "준비중 21" in page.inner_text("#homeSummary"))
    ny = page.locator("#enter-newyear-card")
    checks["hub_newyear_live_anchor"] = (ny.count() == 1 and ny.evaluate("e => e.tagName") == "A" and
                                         page.get_attribute("#enter-newyear-card", "href") == "newyear-card.html")
    checks["hub_newyear_badge_live"] = (page.locator("#enter-newyear-card .badge.live").count() == 1 and
                                        page.locator("#enter-newyear-card .badge.soon").count() == 0 and
                                        page.inner_text("#enter-newyear-card .badge").strip().upper() == "LIVE")
    ny_text = page.inner_text("#enter-newyear-card")
    checks["hub_newyear_copy"] = ("보기왕 새해 덕담 카드 메이커" in ny_text and "지금 덕담 카드 만들기" in ny_text and
                                  "COMING SOON" not in ny_text.upper() and "준비 중" not in ny_text)
    checks["hub_newyear_hook"] = all(t in ny_text for t in ["2027 새해 덕담 12종", "운빨 덕담 랜덤 룰렛", "0.6초", "희귀 등급", "1080×1350"])
    checks["hub_newyear_chips"] = all(c in ny_text for c in ["2027 덕담 12종", "운빨 룰렛·희귀 등급", "보기왕 표정 6종", "1080×1350 카드 PNG"])
    checks["hub_newyear_thumb_640"] = page.evaluate("""() => { const im = document.querySelector('#enter-newyear-card img');
      return !!im && im.getAttribute('src') === 'assets/home/thumb-newyear-card.webp' && im.complete && im.naturalWidth === 640 && im.naturalHeight === 480; }""")
    checks["hub_character_first_card"] = page.evaluate("() => { const ids = Array.from(document.querySelectorAll('#cat-character .mcard')).map(e => e.getAttribute('data-card-id')); return ids[0] === 'newyear-card' && ids.length === 5; }")
    checks["hub_character_live_1_soon_4"] = (page.locator("#cat-character .mcard.live").count() == 1 and page.locator("#cat-character .mcard.soon").count() == 4)
    checks["hub_other_live_intact"] = (
        page.get_attribute("#enterBrain", "href") == "brain-snap.html" and
        page.get_attribute("#enterLadder", "href") == "neon-ladder.html" and
        page.get_attribute("#enter-tail-snake", "href") == "tail-cut-snake.html" and
        page.get_attribute("#enter-classic-snake", "href") == "classic-snake.html" and
        page.get_attribute("#enter-stopwatch-5s", "href") == "stopwatch-5s.html" and
        page.locator(".mcard.live .badge.live").count() == 6
    )
    checks["hub_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    shot(page, bag, "ny_desktop_01_hub.png")
    page.click(".cat-chip[data-category='character']")
    page.wait_for_timeout(350)
    checks["hub_character_chip_hint_live"] = ("보기왕 새해 덕담 카드 메이커" in page.inner_text("#cat-character") and "지금 바로 1종" in page.inner_text("#catHint"))
    shot(page, bag, "ny_desktop_02_hub_character.png")
    page.click(".cat-chip[data-category='all']")
    page.wait_for_timeout(200)

    # ── 2. 허브 카드 클릭 → 모듈 진입 ──
    page.click("#enter-newyear-card")
    page.wait_for_url("**/newyear-card.html", timeout=9000)
    page.wait_for_timeout(800)
    checks["module_enter_event"] = wait_event(page, bag, "module_enter", 1,
                                              pred=lambda p: p.get("module") == "newyear_card" and p.get("source") == "hub")
    checks["ny_card_view_event"] = wait_event(page, bag, "ny_card_view", 1)
    checks["ny_title"] = "보기왕 새해 덕담 카드 메이커" in page.title()
    ok, o = no_overflow(page)
    checks["ny_desktop_no_overflow"] = ok
    checks["ny_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    home_text = page.inner_text("body")
    checks["ny_policy_bad_copy_absent"] = (len(policy_issues(home_text)) == 0)
    checks["ny_policy_required_copy"] = all(r in home_text for r in REQ_COPY)
    checks["ny_footer_disclaimer"] = all(r in page.inner_text("footer") for r in REQ_FOOTER)
    checks["ny_meta_version"] = page.get_attribute("meta[name='version']", "content") == "v1.0.0"
    checks["ny_footer_version"] = "v1.0.0" in page.inner_text("footer")
    checks["ny_debug_version"] = (page.evaluate("() => window.__newyearCardDebug.constants.VERSION") == "v1.0.0" and
                                  page.evaluate("() => window.__newyearCardDebug.constants.RENDER") == "newyear-card-v1.0.0")
    checks["ny_adsense_head_snippet"] = page.locator("head script[src*='adsbygoogle.js?client=ca-pub-3391503365418430']").count() == 1
    checks["ny_privacy_footer_link"] = page.locator("footer a[href='../privacy.html']").count() == 1
    checks["ny_home_banner_house"] = (page.locator("#bannerSlot .pg-banner").count() == 1 and
                                      page.get_attribute("#bannerSlot .pg-banner", "href") == "./")
    checks["ny_unlimited_copy"] = all(t in home_text for t in ["100% 무제한 무료", "생성 횟수 제한 없음", "티켓·결제·가입 없음", "100% 무제한 무료"])
    checks["ny_no_ticket_wallet"] = page.locator(".ticket-chip, #ticketChip, #walletAddBtn, .pg-wallet").count() == 0
    checks["ny_no_payment_join_buttons"] = page.evaluate("""() => Array.from(document.querySelectorAll('button, a')).filter(e => {
      const t = (e.textContent || '').trim(); return /결제하기|구매하기|가입하기|회원가입|로그인하기|Google로 계속하기/.test(t); }).length === 0""")
    checks["ny_wordbreak_keepall"] = page.evaluate("""() => { const els = [document.body, ...document.querySelectorAll('.ny-hero p, .phrase-card .p-text, .rules li, .preview-note, .roulette-note, .ny-sec h2, #nickNote')];
      return els.length > 5 && els.every(e => getComputedStyle(e).wordBreak === 'keep-all'); }""")
    checks["ny_images_ready"] = page.evaluate("() => window.__newyearCardDebug.imagesReady()") is True
    s = snap(page)
    checks["ny_initial_state"] = (s["category"] == "golf" and s["phraseId"] == "ny-01" and s["expr"] == "confident_thumb" and
                                  s["theme"] == "emerald_gold" and s["canvas"] == {"w": 1080, "h": 1350})
    checks["ny_mute_default"] = (page.get_attribute("#muteBtn", "aria-pressed") == "false" and page.inner_text("#muteBtn").strip() == "🔊")
    checks["ny_audio_not_created_before_gesture"] = s["audioCreated"] is False
    checks["ny_afterzone_hidden_initial"] = s["afterZoneVisible"] is False and not page.locator("#afterZone").is_visible()
    checks["ny_goods_modal_hidden_initial"] = (s["goodsModalOpen"] is False and not page.locator("#goodsModal").is_visible())
    # 에셋 실물: 6표정 640×640 WebP + 썸네일
    expr_srcs = page.evaluate("() => Array.from(document.querySelectorAll('.expr-btn img')).map(i => [i.getAttribute('src'), i.naturalWidth, i.naturalHeight])")
    checks["ny_expr_btn_6"] = page.locator(".expr-btn").count() == 6 and [x[0] for x in expr_srcs] == [f"assets/newyear/expr-{k}.webp" for k in EXPRS]
    checks["ny_expr_assets_640"] = all(x[1] == 640 and x[2] == 640 for x in expr_srcs)
    checks["ny_theme_btn_4"] = page.locator(".theme-btn").count() == 4
    checks["ny_cat_tabs_4"] = page.evaluate("() => Array.from(document.querySelectorAll('.cat-btn')).map(b => b.getAttribute('data-category'))") == [c[0] for c in CATS]
    checks["ny_hero_copy"] = all(t in home_text for t in ["보기왕 새해 덕담 카드", "4대상 × 3종 = 새해 덕담 12종", "보기왕 표정 6종", "배경 테마 4종", "운빨 덕담 랜덤 룰렛"])
    checks["ny_rules_copy"] = all(t in page.inner_text(".rules") for t in ["4대상 × 3종 = 덕담 12종", "0.6초", "S(희귀·15%)", "1080×1350 (4:5) 카드 PNG", "72px", "Canvas 렌더링에만", "100% 무제한 무료", "이모티콘 원화"])
    shot(page, bag, "ny_desktop_03_home.png")

    # 뮤트 토글
    page.click("#muteBtn"); page.wait_for_timeout(120)
    s = snap(page)
    checks["ny_mute_on"] = (s["muted"] is True and page.get_attribute("#muteBtn", "aria-pressed") == "true" and page.inner_text("#muteBtn").strip() == "🔇")
    checks["ny_audio_created_after_gesture"] = s["audioCreated"] is True
    page.click("#muteBtn"); page.wait_for_timeout(100)
    checks["ny_mute_off"] = (snap(page)["muted"] is False and page.inner_text("#muteBtn").strip() == "🔊")

    # ── 3. 12문구 × 4대상 전수 + 레이아웃/PNG ──
    seen = []
    phrase_layouts = {}
    sample_ids = {"ny-01", "ny-03", "ny-04", "ny-05", "ny-09"}
    for cat, cat_name in CATS:
        page.click(f".cat-btn[data-category='{cat}']")
        page.wait_for_timeout(180)
        pages_cat = [p for p in PHRASES if p["category"] == cat]
        cards = page.evaluate("() => Array.from(document.querySelectorAll('.phrase-card')).map(b => b.getAttribute('data-phrase-id'))")
        checks[f"cat_{cat}_phrases_3"] = cards == [p["id"] for p in pages_cat]
        checks[f"cat_{cat}_label"] = cat_name in page.inner_text("#phraseCatLabel")
        card_texts = page.evaluate("() => Array.from(document.querySelectorAll('.phrase-card .p-text')).map(e => e.textContent)")
        checks[f"cat_{cat}_texts_exact"] = card_texts == [p["text"] for p in pages_cat]
        checks[f"cat_{cat}_meta_mapped"] = page.evaluate("""() => Array.from(document.querySelectorAll('.phrase-card')).every(c => c.querySelector('.p-meta') && c.querySelector('.p-meta').textContent.includes('표정') && c.querySelector('.p-meta').textContent.includes('테마'))""")
        s = snap(page)
        first = pages_cat[0]
        checks[f"cat_{cat}_auto_first"] = (s["phraseId"] == first["id"] and s["expr"] == first["expr"] and s["theme"] == first["theme"])
        for p in pages_cat:
            page.click(f".phrase-card[data-phrase-id='{p['id']}']")
            page.wait_for_timeout(130)
            s = snap(page)
            seen.append(s["phraseId"])
            checks[f"phrase_{p['id']}_select_defaults"] = (s["phraseId"] == p["id"] and s["category"] == cat and
                                                          s["expr"] == p["expr"] and s["theme"] == p["theme"] and s["phraseText"] == p["text"])
            checks[f"phrase_{p['id']}_active_ui"] = (page.get_attribute(f".phrase-card[data-phrase-id='{p['id']}']", "aria-pressed") == "true" and
                                                     page.locator(".phrase-card.active").count() == 1 and
                                                     page.get_attribute(f".expr-btn[data-expr='{p['expr']}']", "aria-pressed") == "true" and
                                                     page.get_attribute(f".theme-btn[data-theme='{p['theme']}']", "aria-pressed") == "true")
            checks[f"phrase_{p['id']}_preview_grade"] = page.get_attribute("#previewGrade", "data-grade") == p["grade"]
            lay = layout(page)
            check_layout(checks, f"lay_{p['id']}", lay)
            phrase_layouts[p["id"]] = {"fontSize": lay["phrase"]["fontSize"], "lineCount": lay["phrase"]["lineCount"],
                                        "lines": [l["text"] for l in lay["phrase"]["lines"]], "ctaContrast": lay["cta"]["contrast"],
                                        "ctaFrameGapMin": lay["ctaFrameGapMin"]}
            png = card_png(page)
            fmt, size, nbytes = png_info(png)
            checks[f"png_{p['id']}_1080x1350"] = (fmt == "PNG" and size == (1080, 1350) and nbytes > 40000)
            if p["id"] in sample_ids:
                save_png(png, f"ny_card_sample_{p['id']}_{p['theme']}.png", bag)
    checks["ny_all_12_phrases_seen"] = sorted(seen) == sorted(PHRASE_BY_ID.keys()) and len(seen) == 12
    ph_ev_ok = wait_event(page, bag, "ny_phrase_select", 12, timeout_ms=7000)
    psel = bag.events("ny_phrase_select")
    checks["ny_phrase_select_events"] = ph_ev_ok and len(psel) >= 12
    checks["ny_phrase_select_params"] = (len(psel) >= 12 and all(p["props"].get("phrase_id") and p["props"].get("category") for p in psel))
    checks["_ny_phrase_select_sample"] = [p["props"] for p in psel[:3]]

    # ── 4. 테마 4종 수동 변경 + 대비 ──
    page.evaluate("() => window.__newyearCardDebug.selectPhrase('ny-01')")
    page.wait_for_timeout(120)
    contrast_by_theme = {}
    for th in THEMES:
        page.click(f".theme-btn[data-theme='{th}']")
        page.wait_for_timeout(130)
        s = snap(page)
        lay = layout(page)
        contrast_by_theme[th] = lay["cta"]["contrast"]
        checks[f"theme_{th}_selected"] = (s["theme"] == th and page.get_attribute(f".theme-btn[data-theme='{th}']", "aria-pressed") == "true")
        checks[f"theme_{th}_cta_contrast"] = lay["cta"]["contrast"] >= 4.5
        checks[f"theme_{th}_layout_ok"] = (not lay["ctaOverlapFrame"]) and (not lay["ctaOutOfSafe"]) and lay["phrase"]["lineCount"] <= 3
    th_ev_ok = True
    for th in THEMES:
        th_ev_ok = wait_event(page, bag, "ny_theme_change", 1, pred=lambda p, t=th: p.get("theme_id") == t) and th_ev_ok
    checks["ny_theme_change_events"] = th_ev_ok and all(len(bag.events("ny_theme_change", pred=lambda p, t=th: p.get("theme_id") == t)) >= 1 for th in THEMES)
    checks["_theme_contrasts"] = contrast_by_theme
    # 표정 수동 변경 → 캔버스 변화, 문구 재선택 시 기본 매핑 복귀
    page.evaluate("() => window.__newyearCardDebug.selectPhrase('ny-01')")
    page.wait_for_timeout(120)
    before_data = page.evaluate("() => window.__newyearCardDebug.canvasDataURL()")
    page.click(".expr-btn[data-expr='cheeky_grin']")
    page.wait_for_timeout(140)
    s = snap(page)
    after_data = page.evaluate("() => window.__newyearCardDebug.canvasDataURL()")
    checks["expr_manual_select"] = s["expr"] == "cheeky_grin" and page.get_attribute(".expr-btn[data-expr='cheeky_grin']", "aria-pressed") == "true"
    checks["expr_manual_canvas_changed"] = before_data != after_data
    page.click(".phrase-card[data-phrase-id='ny-02']")
    page.wait_for_timeout(130)
    s = snap(page)
    checks["phrase_reselect_resets_mapping"] = s["expr"] == "happy_bogey" and s["theme"] == "sunrise_orange"

    # ── 5. 별명: 최대 10자·Canvas 전용·여백 보정 ──
    page.evaluate("() => window.__newyearCardDebug.selectPhrase('ny-01')")
    page.wait_for_timeout(120)
    lay_no = layout(page)
    checks["nick_empty_no_from"] = lay_no["from"] is None
    no_nick_top = lay_no["phrase"]["blockTop"]
    page.fill("#nickInput", NICK_PROBE + "X")
    page.wait_for_timeout(150)
    s = snap(page)
    checks["nick_maxlength_10"] = (s["nickname"] == NICK_PROBE and page.input_value("#nickInput") == NICK_PROBE and page.inner_text("#nickCount").strip() == "10 / 10")
    lay_nick = layout(page)
    check_layout(checks, "nick", lay_nick, nick=NICK_PROBE)
    checks["nick_phrase_shift_up"] = (lay_nick["phrase"]["blockTop"] < no_nick_top - 10 and lay_nick["phrase"]["blockBottom"] <= 1030)
    nick_png = card_png(page)
    save_png(nick_png, "ny_card_sample_nickname_ny-01.png", bag)
    fmt, size, nbytes = png_info(nick_png)
    checks["nick_png_ok"] = (fmt == "PNG" and size == (1080, 1350))
    # 별명이 입력된 상태에서 저장 → GA4에는 별명 '텍스트' 0, 불린 플래그(nickname_used=1)만
    n_dl_nick = len(bag.downloads)
    page.click("#saveBtn")
    page.wait_for_timeout(800)
    checks["nick_save_download"] = (len(bag.downloads) == n_dl_nick + 1 and bag.downloads[-1].get("filename") == "bogeyking-2027-card-ny-01.png")
    nick_ev_ok = wait_event(page, bag, "ny_card_download", 1, timeout_ms=7000, pred=lambda p: str(p.get("nickname_used")) == "1")
    checks["nick_save_event_flag_only"] = nick_ev_ok
    checks["nick_save_ga4_no_text"] = all("ZZNICK" not in json.dumps(e.get("params", {}), ensure_ascii=False) for e in bag.all_entries())
    # 새로고침으로 상태 초기화(이후 공백·빈 별명·룰렛·afterZone 흐름 독립 검증)
    page.reload(wait_until="load")
    page.wait_for_timeout(1000)
    checks["reload_resets_state"] = (snap(page)["phraseId"] == "ny-01" and snap(page)["nickname"] == "" and snap(page)["afterZoneVisible"] is False and
                                     page.evaluate("() => window.__newyearCardDebug.imagesReady()") is True)
    lay_no = layout(page)
    no_nick_top = lay_no["phrase"]["blockTop"]
    # 공백만 입력 → 미표시
    page.fill("#nickInput", "   ")
    page.wait_for_timeout(120)
    lay_sp = layout(page)
    checks["nick_spaces_hidden"] = (snap(page)["nicknameUsed"] is False and lay_sp["from"] is None and abs(lay_sp["phrase"]["blockTop"] - no_nick_top) < 1)
    page.fill("#nickInput", "")
    page.wait_for_timeout(120)
    lay_clear = layout(page)
    checks["nick_clear_restores_balance"] = (snap(page)["nickname"] == "" and lay_clear["from"] is None and abs(lay_clear["phrase"]["blockTop"] - no_nick_top) < 1)

    # ── 6. 운빨 덕담 랜덤 룰렛 ──
    page.evaluate("() => window.__newyearCardDebug.selectPhrase('ny-01')")
    page.wait_for_timeout(120)
    page.locator("#rouletteBox").scroll_into_view_if_needed()
    page.wait_for_timeout(150)
    t0 = time.time()
    page.click("#rouletteBtn")
    page.wait_for_timeout(130)
    s_mid = snap(page)
    win_cls = page.get_attribute("#reelWindow", "class")
    btn_dis = page.evaluate("() => document.getElementById('rouletteBtn').disabled")
    checks["roulette_spinning_state"] = (s_mid["spinning"] is True)
    checks["roulette_spinning_class"] = ("spinning" in (win_cls or ""))
    checks["roulette_btn_disabled_during_spin"] = btn_dis is True
    page.wait_for_function("() => window.__newyearCardDebug.snapshot().spinning === false", timeout=4000)
    elapsed_spin = time.time() - t0
    page.wait_for_timeout(120)
    s_end = snap(page)
    checks["roulette_0_6s"] = 0.55 <= elapsed_spin <= 2.5
    checks["roulette_result_state"] = (s_end["lastRoulette"] is not None and s_end["spinCount"] == 1)
    lr = s_end["lastRoulette"] or {}
    rp = PHRASE_BY_ID.get(lr.get("phraseId"))
    checks["roulette_applies_phrase_defaults"] = (bool(rp) and s_end["phraseId"] == rp["id"] and s_end["category"] == rp["category"] and
                                                  s_end["expr"] == rp["expr"] and s_end["theme"] == rp["theme"] and s_end["phraseText"] == rp["text"])
    checks["roulette_reel_landed_text"] = (s_end["reelText"] == rp["text"] and "landed" in (page.get_attribute("#reelWindow", "class") or ""))
    checks["roulette_grade_badge_visible"] = (s_end["gradeBadge"]["hidden"] is False and s_end["gradeBadge"]["grade"] == rp["grade"] and
                                              GRADE_LABEL[rp["grade"]] in s_end["gradeBadge"]["text"] and page.locator("#rouletteResult").is_visible())
    checks["roulette_grade_copy"] = bool(s_end["gradeBadge"]["copy"]) and ("등급" in s_end["gradeBadge"]["copy"] or "덕담" in s_end["gradeBadge"]["copy"])
    checks["roulette_particles_spawned"] = s_end["particles"] > 0
    checks["roulette_audio_created"] = s_end["audioCreated"] is True
    checks["roulette_events"] = (wait_event(page, bag, "ny_random_spin", 1) and wait_event(page, bag, "card_roulette", 1))
    checks["roulette_event_params"] = (all(p["props"].get("phrase_id") and p["props"].get("grade") for p in bag.events("ny_random_spin")) and
                                       all(p["props"].get("phrase_id") and p["props"].get("grade") for p in bag.events("card_roulette")))
    checks["roulette_btn_reenabled"] = (page.evaluate("() => document.getElementById('rouletteBtn').disabled") is False and
                                        page.inner_text("#rouletteBtn").strip().startswith("🎰"))

    # 강제 S/A/B 결과 배지
    for pid, grade in [("ny-03", "S"), ("ny-01", "A"), ("ny-02", "B")]:
        page.evaluate("(id) => window.__newyearCardDebug.spin(id)", pid)
        page.wait_for_function("() => window.__newyearCardDebug.snapshot().spinning === false", timeout=4000)
        page.wait_for_timeout(120)
        s = snap(page)
        checks[f"roulette_grade_{grade}_badge"] = (s["gradeBadge"]["hidden"] is False and s["gradeBadge"]["grade"] == grade and
                                                   GRADE_LABEL[grade] in s["gradeBadge"]["text"] and s["lastRoulette"]["grade"] == grade and
                                                   s["lastRoulette"]["phraseId"] == pid and s["phraseId"] == pid)
        checks[f"roulette_grade_{grade}_copy"] = len(s["gradeBadge"]["copy"]) > 0
        if grade == "S":
            page.wait_for_timeout(200)
            page.locator("#rouletteBox").scroll_into_view_if_needed()
            page.wait_for_timeout(150)
            shot(page, bag, "ny_desktop_04_roulette_S.png", full_page=False)
    # 등급 분포·풀 무결성 (1200회)
    dist = page.evaluate("""() => { const d = window.__newyearCardDebug; const c = {S: 0, A: 0, B: 0};
      const pools = {S: ['ny-03','ny-06','ny-09','ny-10'], A: ['ny-01','ny-05','ny-08','ny-11'], B: ['ny-02','ny-04','ny-07','ny-12']};
      const bad = []; const seen = {};
      for (let i = 0; i < 1200; i++) { const p = d.pickRandom(); c[p.grade]++; seen[p.id] = (seen[p.id] || 0) + 1; if (!pools[p.grade].includes(p.id)) bad.push(p.id); }
      return {c: c, bad: bad, seen: seen}; }""")
    cs = dist["c"]
    checks["rarity_pool_integrity"] = len(dist["bad"]) == 0 and len(dist["seen"]) == 12
    checks["rarity_dist_S_15pct"] = 0.09 <= cs["S"] / 1200 <= 0.21
    checks["rarity_dist_A_35pct"] = 0.28 <= cs["A"] / 1200 <= 0.42
    checks["rarity_dist_B_50pct"] = 0.42 <= cs["B"] / 1200 <= 0.58
    checks["_rarity_dist"] = cs

    # ── 7. 3D 호일 틸트 (마우스 + 자이로) ──
    page.evaluate("() => window.__newyearCardDebug.resetTilt()")
    page.locator("#cardStage").scroll_into_view_if_needed()
    page.wait_for_timeout(250)
    box = page.locator("#cardStage").bounding_box()
    page.mouse.move(box["x"] + box["width"] * 0.9, box["y"] + box["height"] * 0.1)
    page.wait_for_timeout(180)
    tilt = snap(page)["tilt"]
    tf = page.evaluate("() => document.getElementById('cardTilt').style.transform")
    mx = page.evaluate("() => document.getElementById('cardTilt').style.getPropertyValue('--mx')")
    checks["tilt_pointermove_reacts"] = (abs(tilt["ry"]) > 3 and abs(tilt["rx"]) > 2 and "rotateX(" in tf and "rotateY(" in tf)
    checks["tilt_foil_var_moves"] = mx not in ("", "32%")
    page.mouse.move(box["x"] - 40, box["y"] - 40)
    page.wait_for_timeout(150)
    tilt_reset = snap(page)["tilt"]
    checks["tilt_pointerleave_resets"] = abs(tilt_reset["rx"]) < 0.01 and abs(tilt_reset["ry"]) < 0.01
    gyro = page.evaluate("""() => { const e = new Event('deviceorientation');
      Object.defineProperty(e, 'gamma', {value: 30}); Object.defineProperty(e, 'beta', {value: 70}); window.dispatchEvent(e);
      return window.__newyearCardDebug.snapshot().tilt; }""")
    checks["tilt_deviceorientation_reacts"] = abs(gyro["rx"]) > 1 and abs(gyro["ry"]) > 1
    page.evaluate("() => window.__newyearCardDebug.resetTilt()")

    # ── 8. 저장(PNG 다운로드) → afterZone · fake-door ──
    page.evaluate("() => window.__newyearCardDebug.selectPhrase('ny-01')")
    page.wait_for_timeout(120)
    n_dl = len(bag.downloads)
    page.click("#saveBtn")
    page.wait_for_timeout(900)
    checks["save_triggers_download"] = (len(bag.downloads) == n_dl + 1 and bag.downloads[-1].get("filename") == "bogeyking-2027-card-ny-01.png")
    if len(bag.downloads) > n_dl:
        d = bag.downloads[-1]
        d_png = Image.open(d["path"]) if d.get("path") else None
        checks["save_download_png_1080x1350"] = bool(d_png) and d_png.format == "PNG" and d_png.size == (1080, 1350) and d.get("size", 0) > 100000
    else:
        checks["save_download_png_1080x1350"] = False
    checks["save_events"] = (wait_event(page, bag, "ny_card_download", 1) and wait_event(page, bag, "card_download", 1))
    nd = bag.events("ny_card_download")
    checks["save_event_params"] = (len(nd) > 0 and nd[-1]["props"].get("phrase_id") == "ny-01" and nd[-1]["props"].get("theme_id") == "emerald_gold"
                                   and nd[-1]["props"].get("nickname_used") in ("0", 0, "1", 1))
    page.wait_for_timeout(150)
    s = snap(page)
    checks["afterzone_revealed_after_save"] = s["afterZoneVisible"] is True and page.locator("#afterZone").is_visible()
    az_text = page.inner_text("#afterZone")
    checks["afterzone_promo_copy"] = ("네온 핀볼 드롭 v1.2" in az_text and "3D 아기 뱀 v2.1" in az_text and
                                      page.get_attribute("#promoPinball", "href") == "neon-ladder.html" and
                                      page.get_attribute("#promoSnake", "href") == "tail-cut-snake.html")
    checks["afterzone_goods_copy"] = "이 보기왕 표정으로 머그·스티커가 나온다면?" in az_text
    page.locator("#afterZone").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    shot(page, bag, "ny_desktop_05_afterzone.png")
    # 굿즈 fake-door
    page.click("#goodsBtn")
    page.wait_for_timeout(200)
    s = snap(page)
    gtext = page.inner_text("#goodsModal")
    checks["goods_modal_opens"] = (s["goodsModalOpen"] is True and page.locator("#goodsModal").is_visible())
    checks["goods_modal_copy"] = ("2027 출시 준비 중" in gtext and "관심 눌러주셔서 감사합니다" in gtext)
    checks["goods_modal_no_inputs"] = page.locator("#goodsModal input, #goodsModal textarea, #goodsModal select").count() == 0
    checks["ny_goods_intent_event"] = wait_event(page, bag, "ny_goods_intent", 1)
    shot(page, bag, "ny_desktop_06_goods_modal.png", full_page=False)
    page.keyboard.press("Escape")
    page.wait_for_timeout(150)
    checks["goods_modal_esc_closes"] = (snap(page)["goodsModalOpen"] is False and not page.locator("#goodsModal").is_visible())
    page.click("#goodsBtn"); page.wait_for_timeout(120)
    page.locator("#goodsModal").click(position={"x": 6, "y": 6}); page.wait_for_timeout(150)
    checks["goods_modal_backdrop_closes"] = snap(page)["goodsModalOpen"] is False
    # 크로스 프로모션 클릭 계측(이동은 preventDefault로 막고 이벤트만 확인)
    page.evaluate("""() => { document.getElementById('promoPinball').addEventListener('click', e => e.preventDefault());
      document.getElementById('promoSnake').addEventListener('click', e => e.preventDefault()); }""")
    page.click("#promoPinball"); page.wait_for_timeout(200)
    page.click("#promoSnake"); page.wait_for_timeout(200)
    pg_ev_ok = (wait_event(page, bag, "ny_playground_click", 1, pred=lambda p: p.get("target_game") == "neon_ladder") and
                wait_event(page, bag, "ny_playground_click", 1, pred=lambda p: p.get("target_game") == "tail_cut_snake"))
    checks["ny_playground_click_events"] = pg_ev_ok and (len(bag.events("ny_playground_click", pred=lambda p: p.get("target_game") == "neon_ladder")) >= 1 and
                                                           len(bag.events("ny_playground_click", pred=lambda p: p.get("target_game") == "tail_cut_snake")) >= 1)

    # ── 9. 공유(Web Share 폴백: PNG 저장 + 문구 복사 + UTM) ──
    page.evaluate("() => window.__newyearCardDebug.selectPhrase('ny-06')")
    page.wait_for_timeout(150)
    n_dl = len(bag.downloads)
    page.click("#shareBtn")
    page.wait_for_timeout(1200)
    checks["share_fallback_download"] = (len(bag.downloads) == n_dl + 1 and bag.downloads[-1].get("filename") == "bogeyking-2027-card-ny-06.png")
    try:
        clip = page.evaluate("() => navigator.clipboard.readText()")
    except Exception:
        clip = ""
    checks["share_text_and_utm_copied"] = (SHARE_TEXT in clip and SHARE_URL in clip and "utm_source=card" in clip and "utm_medium=share" in clip and "utm_campaign=ny2027" in clip)
    checks["share_events"] = (wait_event(page, bag, "share", 1) and wait_event(page, bag, "ny_card_share", 1))
    sh = bag.events("share")
    ns = bag.events("ny_card_share")
    checks["share_event_params"] = (len(sh) > 0 and sh[-1]["props"].get("content") == "newyear_card" and bool(sh[-1]["props"].get("method")) and
                                    len(ns) > 0 and ns[-1]["props"].get("phrase_id") == "ny-06" and ns[-1]["props"].get("theme_id") == "hanji_gold" and bool(ns[-1]["props"].get("method")))
    checks["_share_clipboard"] = clip[:220]

    # ── 10. 별명 프라이버시: 전송 페이로드·저장소 0건 ──
    page.wait_for_timeout(500)
    leak_req = [r for r in bag.all_requests if ("ZZNICK" in r["url"] or "ZZNICK" in r["post"])]
    ga_bad = []
    for e in bag.all_entries():
        blob = json.dumps(e.get("params", {}), ensure_ascii=False) + json.dumps(e.get("props", {}), ensure_ascii=False)
        if "ZZNICK" in blob:
            ga_bad.append(e.get("en"))
    checks["nick_flag_present_in_download_event"] = any(str(e.get("props", {}).get("nickname_used")) == "1" for e in bag.all_entries() if e.get("en") == "ny_card_download")
    checks["nick_not_in_any_request"] = len(leak_req) == 0
    checks["nick_not_in_ga4_payloads"] = len(ga_bad) == 0
    # 허용: nickname_used(0/1 불린 플래그)만 예외 — 별명 '텍스트' 파라미터는 0개
    nick_keys = [k for e in bag.all_entries() for k in e.get("props", {}).keys() if "nick" in k.lower() and k != "nickname_used"]
    nick_flag_vals = [e["props"].get("nickname_used") for e in bag.all_entries() if "nickname_used" in e.get("props", {})]
    checks["nick_not_in_ga4_params_keys"] = (len(nick_keys) == 0 and all(str(v) in ("0", "1") for v in nick_flag_vals))
    checks["_nick_flag_vals"] = nick_flag_vals
    storage_dump = page.evaluate("""() => { const out = {};
      try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); out['LS:' + k] = localStorage.getItem(k); } } catch (e) {}
      try { for (let i = 0; i < sessionStorage.length; i++) { const k = sessionStorage.key(i); out['SS:' + k] = sessionStorage.getItem(k); } } catch (e) {}
      return JSON.stringify(out); }""")
    checks["nick_not_in_web_storage"] = "ZZNICK" not in storage_dump
    checks["nick_not_in_page_url"] = NICK_PROBE not in page.url
    checks["console_clean_desktop"] = len(bag.console_errors) == 0 and len(bag.page_errors) == 0
    checks["_phrase_layouts"] = phrase_layouts
    page.wait_for_timeout(700)
    ctx.close()
    return checks, bag


def mobile_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 375, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True,
                              accept_downloads=True, permissions=["clipboard-read", "clipboard-write"])
    page = ctx.new_page()
    bag.attach(page)
    page.goto(base + "newyear-card.html", wait_until="load")
    page.wait_for_timeout(1000)
    checks["mobile_title"] = "보기왕 새해 덕담 카드 메이커" in page.title()
    ok, o = no_overflow(page)
    checks["mobile_no_overflow"] = ok
    checks["mobile_images_ready"] = page.evaluate("() => window.__newyearCardDebug.imagesReady()") is True
    checks["mobile_cat_grid_2col"] = page.evaluate("() => getComputedStyle(document.getElementById('catTabs')).gridTemplateColumns.trim().split(/\\s+/).length === 2")
    checks["mobile_expr_grid_3col"] = page.evaluate("() => getComputedStyle(document.getElementById('exprGrid')).gridTemplateColumns.trim().split(/\\s+/).length === 3")
    checks["mobile_theme_grid_2col"] = page.evaluate("() => getComputedStyle(document.getElementById('themeGrid')).gridTemplateColumns.trim().split(/\\s+/).length === 2")
    # 터치 타깃 크기
    sizes = page.evaluate("""() => { const q = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return {w: Math.round(r.width), h: Math.round(r.height)}; };
      return {roulette: q('#rouletteBtn'), cat: q('.cat-btn'), phrase: q('.phrase-card'), expr: q('.expr-btn'), theme: q('.theme-btn'), save: q('#saveBtn'), share: q('#shareBtn'), nick: q('#nickInput')}; }""")
    checks["_mobile_sizes"] = sizes
    checks["mobile_touch_targets"] = all([sizes["roulette"]["h"] >= 48, sizes["cat"]["h"] >= 60, sizes["phrase"]["h"] >= 80,
                                          sizes["expr"]["h"] >= 80, sizes["theme"]["h"] >= 60, sizes["save"]["h"] >= 48, sizes["share"]["h"] >= 48])
    checks["mobile_nick_width"] = sizes["nick"]["w"] >= 200
    cw = page.evaluate("() => { const r = document.getElementById('cardCanvas').getBoundingClientRect(); return {w: Math.round(r.width), h: Math.round(r.height), iw: window.innerWidth}; }")
    checks["mobile_card_fits"] = cw["w"] <= cw["iw"] - 20 and abs((cw["h"] / cw["w"]) - 1.25) < 0.02
    checks["mobile_wordbreak_keepall"] = page.evaluate("() => getComputedStyle(document.body).wordBreak === 'keep-all'")
    shot(page, bag, "ny_mobile_01_home.png")

    # 룰렛 터치 탭 → 결과
    page.locator("#rouletteBox").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    shot(page, bag, "ny_mobile_02_step1.png", full_page=False)
    page.tap("#rouletteBtn")
    page.wait_for_timeout(150)
    checks["mobile_spinning_after_tap"] = snap(page)["spinning"] is True
    page.wait_for_function("() => window.__newyearCardDebug.snapshot().spinning === false", timeout=4000)
    page.wait_for_timeout(150)
    s = snap(page)
    checks["mobile_roulette_result"] = (s["lastRoulette"] is not None and s["gradeBadge"]["hidden"] is False and
                                        GRADE_LABEL[s["lastRoulette"]["grade"]] in s["gradeBadge"]["text"])
    # 모바일에서 3D 틸트(자이로) 반응
    gyro = page.evaluate("""() => { const e = new Event('deviceorientation');
      Object.defineProperty(e, 'gamma', {value: -30}); Object.defineProperty(e, 'beta', {value: 70}); window.dispatchEvent(e);
      return window.__newyearCardDebug.snapshot().tilt; }""")
    checks["mobile_deviceorientation_reacts"] = abs(gyro["ry"]) > 1
    page.evaluate("() => window.__newyearCardDebug.resetTilt()")

    # 미리보기로 스크롤 → 저장 탭
    page.locator("#step4Title").scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    shot(page, bag, "ny_mobile_03_preview.png", full_page=False)
    n_dl = len(bag.downloads)
    page.tap("#saveBtn")
    page.wait_for_timeout(900)
    checks["mobile_save_download"] = (len(bag.downloads) == n_dl + 1 and bag.downloads[-1].get("filename", "").startswith("bogeyking-2027-card-") and bag.downloads[-1].get("filename", "").endswith(".png"))
    if len(bag.downloads) > n_dl and bag.downloads[-1].get("path"):
        d_png = Image.open(bag.downloads[-1]["path"])
        checks["mobile_save_png_1080x1350"] = d_png.size == (1080, 1350)
    else:
        checks["mobile_save_png_1080x1350"] = False
    checks["mobile_afterzone_visible"] = snap(page)["afterZoneVisible"] is True and page.locator("#afterZone").is_visible()
    # 굿즈 fake-door 터치
    page.locator("#goodsBtn").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    page.tap("#goodsBtn")
    page.wait_for_timeout(220)
    checks["mobile_goods_modal_opens"] = snap(page)["goodsModalOpen"] is True and page.locator("#goodsModal").is_visible()
    checks["mobile_goods_modal_no_inputs"] = page.locator("#goodsModal input, #goodsModal textarea, #goodsModal select").count() == 0
    shot(page, bag, "ny_mobile_04_goods_modal.png", full_page=False)
    page.tap("#goodsClose")
    page.wait_for_timeout(150)
    checks["mobile_goods_modal_closes"] = snap(page)["goodsModalOpen"] is False
    # 공유(폴백)
    page.locator("#shareBtn").scroll_into_view_if_needed()
    page.wait_for_timeout(150)
    n_dl = len(bag.downloads)
    page.tap("#shareBtn")
    page.wait_for_timeout(1200)
    checks["mobile_share_fallback"] = len(bag.downloads) == n_dl + 1
    checks["mobile_share_event"] = wait_event(page, bag, "ny_card_share", 1)
    ok, o = no_overflow(page)
    checks["mobile_no_overflow_after_flow"] = ok
    checks["console_clean_mobile"] = len(bag.console_errors) == 0 and len(bag.page_errors) == 0

    # 라이브 375px 대표 스크린샷: 룰렛 S 결과 + 카드 미리보기가 보이는 지점
    page.wait_for_timeout(3200)  # 토스트 사라짐
    if TAG == "live":
        dl = os.path.join(WORKSPACE, "downloads", "newyear-card-375px.png")
        os.makedirs(os.path.dirname(dl), exist_ok=True)
        page.evaluate("""() => { const el = document.getElementById('step4Title'); const y = el.getBoundingClientRect().top + window.scrollY - 12; window.scrollTo({top: y, behavior: 'instant'}); }""")
        page.wait_for_timeout(350)
        page.screenshot(path=dl, full_page=False)
        bag.screenshots.append("downloads/newyear-card-375px.png")
    elif os.environ.get("PG_MOBILE_SHOT"):
        page.wait_for_timeout(200)
        page.evaluate("""() => { const el = document.getElementById('step4Title'); const y = el.getBoundingClientRect().top + window.scrollY - 12; window.scrollTo({top: y, behavior: 'instant'}); }""")
        page.wait_for_timeout(350)
        page.screenshot(path=os.environ["PG_MOBILE_SHOT"], full_page=False)
        bag.screenshots.append(os.environ["PG_MOBILE_SHOT"])
    ctx.close()
    return checks, bag


def reduced_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page = ctx.new_page()
    bag.attach(page)
    page.goto(base + "newyear-card.html", wait_until="load")
    page.wait_for_timeout(900)
    checks["reduced_flag"] = snap(page)["reducedMotion"] is True
    page.locator("#cardStage").scroll_into_view_if_needed()
    page.wait_for_timeout(200)
    box = page.locator("#cardStage").bounding_box()
    page.mouse.move(box["x"] + box["width"] * 9 / 10, box["y"] + box["height"] / 10)
    page.wait_for_timeout(200)
    tilt = snap(page)["tilt"]
    tf = page.evaluate("() => document.getElementById('cardTilt').style.transform")
    checks["reduced_tilt_static"] = abs(tilt["rx"]) < 0.01 and abs(tilt["ry"]) < 0.01 and tf in ("", "none")
    page.click("#rouletteBtn")
    page.wait_for_function("() => window.__newyearCardDebug.snapshot().spinning === false", timeout=4000)
    page.wait_for_timeout(150)
    s = snap(page)
    checks["reduced_spin_still_works"] = (s["lastRoulette"] is not None and s["gradeBadge"]["hidden"] is False)
    checks["reduced_no_particles"] = s["particles"] == 0
    checks["console_clean_reduced"] = len(bag.console_errors) == 0 and len(bag.page_errors) == 0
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
        "module_enter_params": [e["props"] for e in entries if e.get("en") == "module_enter"],
        "ny_card_view_params": [e["props"] for e in entries if e.get("en") == "ny_card_view"],
        "ny_random_spin_params": [e["props"] for e in entries if e.get("en") == "ny_random_spin"],
        "card_roulette_params": [e["props"] for e in entries if e.get("en") == "card_roulette"],
        "ny_card_download_params": [e["props"] for e in entries if e.get("en") == "ny_card_download"],
        "card_download_params": [e["props"] for e in entries if e.get("en") == "card_download"],
        "share_params": [e["props"] for e in entries if e.get("en") == "share"],
        "ny_card_share_params": [e["props"] for e in entries if e.get("en") == "ny_card_share"],
        "ny_goods_intent_params": [e["props"] for e in entries if e.get("en") == "ny_goods_intent"],
        "ny_playground_click_params": [e["props"] for e in entries if e.get("en") == "ny_playground_click"],
        "ny_theme_change_params": [e["props"] for e in entries if e.get("en") == "ny_theme_change"],
        "ny_phrase_select_count": len([e for e in entries if e.get("en") == "ny_phrase_select"]),
        "ny_phrase_select_params_sample": [e["props"] for e in entries if e.get("en") == "ny_phrase_select"][:4],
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
        browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
        dbag = Bag()
        dchecks, dbag = desktop_flow(browser, base, dbag)
        mbag = Bag()
        mchecks, mbag = mobile_flow(browser, base, mbag)
        rbag = Bag()
        rchecks, rbag = reduced_flow(browser, base, rbag)
        browser.close()

    if TAG == "local":
        frozen = frozen_check()
        for f, ok in frozen.items():
            dchecks["frozen_" + os.path.basename(f).replace(".", "_").replace("-", "_") + "_unchanged"] = ok
        # 신규 에셋 실물 확인
        for k in EXPRS:
            ap = os.path.join(REPO_ROOT, "playground", "assets", "newyear", f"expr-{k}.webp")
            dchecks[f"asset_expr_{k}_exists"] = os.path.isfile(ap) and os.path.getsize(ap) > 10000
        th_p = os.path.join(REPO_ROOT, "playground", "assets", "home", "thumb-newyear-card.webp")
        dchecks["asset_thumb_exists"] = os.path.isfile(th_p) and os.path.getsize(th_p) > 5000

    all_checks = {}
    all_checks.update(dchecks)
    all_checks.update(mchecks)
    all_checks.update(rchecks)
    failed = [k for k, v in all_checks.items() if not k.startswith("_") and v is False]
    result["checks"] = all_checks
    result["failed_checks"] = failed
    result["all_passed"] = len(failed) == 0

    ev_all = []
    combined_counts = {}
    for src_bag in (dbag, mbag, rbag):
        ev = summarize_events(src_bag)
        ev_all.append(ev)
        for k, v in ev["event_counts"].items():
            combined_counts[k] = combined_counts.get(k, 0) + v
    required = ["module_enter", "ny_card_view", "ny_phrase_select", "ny_random_spin", "card_roulette",
                "ny_theme_change", "ny_card_download", "card_download", "share", "ny_card_share",
                "ny_goods_intent", "ny_playground_click"]
    result["events"] = {
        "desktop": ev_all[0],
        "mobile": ev_all[1],
        "reduced": ev_all[2],
        "combined_event_counts": combined_counts,
        "required_events_present": {n: combined_counts.get(n, 0) > 0 for n in required},
        "collect_204_all": all(e["collect_204"] for e in ev_all),
        "module_enter_ok": any(p.get("module") == "newyear_card" and p.get("source") == "hub" for p in ev_all[0]["module_enter_params"]),
    }
    result["screenshots"] = sorted(set(dbag.screenshots + mbag.screenshots + rbag.screenshots))
    result["downloads"] = dbag.downloads + mbag.downloads
    result["console_errors"] = dbag.console_errors + mbag.console_errors + rbag.console_errors
    result["page_errors"] = dbag.page_errors + mbag.page_errors + rbag.page_errors
    result["bad_responses"] = dbag.bad_responses + mbag.bad_responses + rbag.bad_responses
    result["bad_requests"] = dbag.bad_requests + mbag.bad_requests + rbag.bad_requests
    result["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({
        "tag": TAG, "base_url": base, "all_passed": result["all_passed"], "failed_checks": failed,
        "total_checks": len([k for k in all_checks if not k.startswith("_")]),
        "event_counts": combined_counts,
        "required_events_present": result["events"]["required_events_present"],
        "collect_204": result["events"]["collect_204_all"],
        "module_enter_ok": result["events"]["module_enter_ok"],
        "theme_contrasts": all_checks.get("_theme_contrasts"),
        "rarity_dist": all_checks.get("_rarity_dist"),
        "screenshots": result["screenshots"], "downloads": [d.get("filename") for d in result["downloads"]],
        "console_errors": result["console_errors"], "page_errors": result["page_errors"],
        "bad_responses": result["bad_responses"], "out": OUT,
    }, ensure_ascii=False, indent=2))
    if srv:
        srv.shutdown()
    return 0 if result["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
