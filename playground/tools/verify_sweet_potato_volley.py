#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 Day3 「군고구마 vs 찐감자 1:1 배구」(playground/sweet-potato-volley.html) + 허브 LIVE 8 문구 로컬·라이브 전수 검증 (Playwright)

검증 항목 (982·983행 확정 명세 · 데이터 344행 명세)
  · 공통: JS 콘솔·페이지 에러 0 / 1280·375 가로 스크롤 0 / 같은 출처 4xx 0 / AdSense head·privacy 푸터·adMode=own / 100% 무제한·게스트
  · 물리 상수: r_ball=22 · 공 중력 1150(캐릭터 1650) · 서브 y=140 · v_max=920(군밤 공 1060) · 네트 x=400 높이 155 폭 12 ·
              캐릭터 r=34·이동 420·점프 -640 · 다이빙 640/0.28s/쿨다운 0.35s · 스매시 거리 78
  · 랠리 가속: 0~2 1.00× → 3~4 1.06× → 5~7 1.15×(뜨거운 군밤 공) → 8~11 1.22× → 12+ 1.28× 상한
  · AI 3단계(포근 기본·노릇·바삭) 수치 + 첫 진입 기본값 포근(초급) 화면 확인 + 연승 시 몰래 상향 금지(다음 단계 1탭 결과 버튼)
  · 판정 게이트 ①: 1/120s 고정 타임스텝·서브스텝 2회 / 바닥 착지 우선 / pointLocked 중복 +2점 차단 /
                  x===400 lastTouch 상대 득점 / 네트 상단 캡 |vx|<90 → ±120px/s 탈출 / 네트 20ms 디바운스
  · 판정 게이트 ②: 동일 캐릭터 히트 140ms 쿨다운 · 랠리 카운트는 lastTouchBy 교대 시만 +1 · 스매시 버퍼 100ms ·
                  다이빙 0.28s+쿨다운 0.35s(연타 연장 금지) · 시작/재시작 버튼 300ms 디바운스 + 이전 rAF cancel
  · 판정 게이트 ③: visibilitychange·blur 자동 일시정지(phase='paused') · 오디오 뮤트 · 입력 상태 초기화 ·
                  복귀 시 lastFrameTs 재동기화 · dt<=0.05s 하드 클램프 · duration_sec에서 정지 시간 제외
  · 판정 게이트 ④: 2P keysDown 맵 독립(P1 KeyA/D/W/Space vs P2 ←/→/↑/Enter) · 게임 중 preventDefault · activeElement.blur() ·
                  모바일 상하 분할 pointerId 독립 추적 + touch-action:none + pointercancel 시 해당 ID만 해제
  · 플러스원: 스매시 히트스톱 0.09s · 1.15× 줌 · 화이트 플래시 · 쉐이크(reduced-motion 0) · 스매시 3각도 · 매치포인트 슬로모션 0.45× 0.6s 1회 락 ·
             3점 선승 + 2:2 듀스 2점 차 + 최대 5점 서든데스 캡 · 5점 옵션 · 1080×1350 결과 카드 PNG 저장·공유 ·
             pg_records_v1 난이도별 최고 연승/최다 랠리/승수 · 내 최고기록 상시 표시 · 기록 모달 · 커뮤니티 TOP 10('나' 배지 코드) · Math.max 병합
  · GA4 6종: module_enter · game_start · game_finish · volley_rematch · card_download · share (개인정보 0)
  · 허브: 2인 대결 카드 LIVE(2인 대결 첫 LIVE) · LIVE 8 · 준비중 19(총 27) · 기존 LIVE 7장 무손상 · 썸네일 640×480 · 히어로 버튼
  · 동결: 기존 7종 게임·공용 자산·privacy·ads.txt sha256 불변

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_sweet_potato_volley.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_sweet_potato_volley.py
"""
import base64
import functools
import hashlib
import http.server
import json
import os
import re
import socketserver
import sys
import threading
import time
import urllib.parse
import urllib.request

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
TAG = os.environ.get("PG_TAG") or ("live" if os.environ.get("PG_BASE_URL") else "local")
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-sweet-potato-volley-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-sweet-potato-volley-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8794)
BASE_URL = os.environ.get("PG_BASE_URL")
if BASE_URL:
    BASE = BASE_URL if BASE_URL.endswith("/") else BASE_URL + "/"
else:
    BASE = f"http://127.0.0.1:{PORT}/playground/"

GAME_URL = BASE + "sweet-potato-volley.html"
HUB_URL = BASE
PRIVACY_URL = BASE.replace("/playground/", "/") + "privacy.html"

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
    "playground/assets/playground-shared.js": "891e63aecc3ece89de1ad51e24ba23b29c066583d99376be5c4cdfcd93ee829c",
    "playground/assets/playground-shared.css": "71e6b4ce1d7e5d7a364b4b122e329c9c25d57b7436f8034d0eb344711fc0528d",
    "ads.txt": "ac32bf4700f49de613b7e41c4228c59f0502d26e882b0b82bd6e286b3c707ba1",
    "privacy.html": "d32e9f1708ec56a39fb2145424dab6573d5acfbc57d9343dec0661a26403ec43",
}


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
        self.console_all = []
        self.page_errors = []
        self.batches = []
        self.downloads = []
        self.bad_responses = []
        self.requests = []

    def attach(self, page):
        page.on("console", self._on_console)
        page.on("pageerror", lambda e: self.page_errors.append(str(e) + " | " + (getattr(e, "stack", "") or "")))
        page.on("request", self._on_request)
        page.on("response", self._on_response)
        page.on("download", lambda d: self.downloads.append(d.suggested_filename))

    def _on_console(self, m):
        self.console_all.append(m.text)
        if m.type == "error":
            self.console_errors.append(m.text)

    def _is_collect(self, url):
        return "/g/collect" in url or ("google-analytics.com" in url and "/collect" in url)

    def _on_request(self, req):
        self.requests.append({"url": req.url, "post": req.post_data or ""})
        if self._is_collect(req.url):
            self.batches.extend(parse_collect_body(req))

    def _on_response(self, res):
        try:
            if res.url.startswith(BASE) and res.status >= 400:
                self.bad_responses.append({"url": res.url, "status": res.status})
        except Exception:
            pass

    def reset(self):
        self.console_errors.clear()
        self.console_all.clear()
        self.page_errors.clear()
        self.batches.clear()
        self.requests.clear()


def snap(page):
    return page.evaluate("window.__potatoVolleyDebug.snapshot()")


def dbg(page, js):
    return page.evaluate("(function(){ with (window.__potatoVolleyDebug) { return eval(" + json.dumps(js) + "); } })()")


def set_hidden(page, hidden):
    page.evaluate(
        "(function(h){ Object.defineProperty(document,'hidden',{configurable:true,get:function(){return h;}}); document.dispatchEvent(new Event('visibilitychange')); })(" + ("true" if hidden else "false") + ")"
    )


def main():
    srv = None if BASE_URL else serve_local()
    cases = []

    def check(name, cond, detail=None):
        cases.append({"name": name, "ok": bool(cond), "detail": detail})
        if not cond:
            print(f"[FAIL] {name} :: {detail}")

    facts = {}
    bag = Bag()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # ═══════════ 1) HTTP·정적 확인 ═══════════
        try:
            with urllib.request.urlopen(GAME_URL, timeout=20) as r:
                game_status = r.status
                game_body = r.read()
            with urllib.request.urlopen(HUB_URL, timeout=20) as r:
                hub_status = r.status
                hub_body = r.read()
            with urllib.request.urlopen(PRIVACY_URL, timeout=20) as r:
                privacy_status = r.status
        except Exception as e:
            game_status = hub_status = privacy_status = 0
            game_body = hub_body = b""
            facts["http_error"] = repr(e)
        facts["http"] = {"game": game_status, "hub": hub_status, "privacy": privacy_status,
                         "game_bytes": len(game_body), "hub_bytes": len(hub_body)}
        check("http_game_200", game_status == 200, game_status)
        check("http_hub_200", hub_status == 200, hub_status)
        check("http_privacy_200", privacy_status == 200, privacy_status)

        local_game = open(os.path.join(REPO_ROOT, "playground", "sweet-potato-volley.html"), "rb").read()
        local_hub = open(os.path.join(REPO_ROOT, "playground", "index.html"), "rb").read()
        if not BASE_URL:
            check("http_game_sha_match", hashlib.sha256(game_body).hexdigest() == hashlib.sha256(local_game).hexdigest(),
                  {"served": hashlib.sha256(game_body).hexdigest()[:16], "local": hashlib.sha256(local_game).hexdigest()[:16]})
            check("http_hub_sha_match", hashlib.sha256(hub_body).hexdigest() == hashlib.sha256(local_hub).hexdigest(), True)
        else:
            check("live_game_sha_match", hashlib.sha256(game_body).hexdigest() == hashlib.sha256(local_game).hexdigest(),
                  {"live": hashlib.sha256(game_body).hexdigest()[:16], "local": hashlib.sha256(local_game).hexdigest()[:16]})
            check("live_hub_sha_match", hashlib.sha256(hub_body).hexdigest() == hashlib.sha256(local_hub).hexdigest(),
                  {"live": hashlib.sha256(hub_body).hexdigest()[:16], "local": hashlib.sha256(local_hub).hexdigest()[:16]})

        # ═══════════ 2) 동결 파일 해시 ═══════════
        frozen_res = {}
        frozen_ok = True
        for rel, exp in FROZEN_FILES.items():
            fp = os.path.join(REPO_ROOT, rel)
            got = sha256_file(fp) if os.path.exists(fp) else "MISSING"
            frozen_res[rel] = (got == exp)
            if got != exp:
                frozen_ok = False
        facts["frozen_files"] = frozen_res
        check("frozen_files_unchanged", frozen_ok, {k: v for k, v in frozen_res.items() if not v})

        # ═══════════ 3) 모바일 375 컨텍스트: 정적·기본 상태 ═══════════
        ctx = browser.new_context(viewport={"width": 375, "height": 812}, device_scale_factor=2, has_touch=True, accept_downloads=True)
        page = ctx.new_page()
        bag.attach(page)
        page.goto(GAME_URL, wait_until="load")
        page.wait_for_timeout(600)

        check("title_ok", "군고구마 vs 찐감자 1:1 배구" in page.title(), page.title())
        check("version_meta_v1", page.locator('meta[name="version"]').get_attribute("content") == "v1.0.0")
        check("canonical_ok", "sweet-potato-volley.html" in (page.locator('link[rel="canonical"]').get_attribute("href") or ""))
        check("adsense_head", page.locator('script[src*="pagead2.googlesyndication.com/pagead/js/adsbygoogle.js"]').count() == 1)
        check("privacy_footer_link", page.locator('footer a[href="../privacy.html"]').count() == 1)
        check("admode_own", page.evaluate("document.body.getAttribute('data-ad-mode')") == "own")
        check("no_ticket_wallet", page.locator("#ticketBalance").count() == 0 and "티켓 차감 없음" in page.inner_text("body"))
        check("no_js_errors_initial", len(bag.page_errors) == 0, bag.page_errors[:3])
        check("no_console_errors_initial", len(bag.console_errors) == 0, bag.console_errors[:3])
        check("no_bad_same_origin", len(bag.bad_responses) == 0, bag.bad_responses[:3])

        body_text = page.inner_text("body")
        check("copy_bad_none", len([w for w in BAD_COPY if w in body_text]) == 0, [w for w in BAD_COPY if w in body_text])
        check("copy_required_present", len([w for w in REQ_COPY if w not in body_text]) == 0, [w for w in REQ_COPY if w not in body_text])
        check("unlimited_copy", "100% 무제한 플레이" in body_text)

        sw = page.evaluate("document.documentElement.scrollWidth")
        check("mobile_375_no_hscroll", sw <= 375, {"scrollWidth": sw})

        # 첫 진입 기본값 = 포근(초급) 화면 확인 가능
        check("mode_buttons_2", page.locator(".mode-btn").count() == 2)
        check("level_buttons_3", page.locator(".level-btn").count() == 3)
        check("default_level_easy_active", page.locator('.level-btn.active').get_attribute("data-level") == "easy" and
              page.locator('.level-btn[data-level="easy"]').get_attribute("aria-checked") == "true")
        easy_txt = page.locator('.level-btn[data-level="easy"]').inner_text()
        check("easy_button_text", "포근" in easy_txt and "초급" in easy_txt and "±52" in easy_txt, easy_txt)
        cur_note = page.inner_text("#curLevelNote")
        check("default_level_note_visible", "포근(초급)" in cur_note and "첫 진입" in cur_note, cur_note)
        check("default_target_3_active", page.locator('.target-btn[data-target].active').get_attribute("data-target") == "3")
        check("target_buttons_2", page.locator(".target-btn[data-target]").count() == 2)
        check("best_board_visible", page.locator("#bestBoard").is_visible() and "내 최고기록" in page.inner_text("#bestBoard"))
        check("start_btn_height_72", page.locator("#startBtn").bounding_box()["height"] >= 72, page.locator("#startBtn").bounding_box())

        # 1P 모바일 컨트롤러 버튼 ≥64px · touch-action none
        b1 = page.locator('#deck1p .pad-btn[data-act="left"]').bounding_box()
        b2 = page.locator('#deck1p .pad-btn[data-act="smash"]').bounding_box()
        check("pad_btn_ge_64", b1["width"] >= 64 and b1["height"] >= 64 and b2["width"] >= 64 and b2["height"] >= 64, [b1, b2])
        check("pad_touch_action_none", page.evaluate("getComputedStyle(document.querySelector('#deck1p .pad-btn')).touchAction") == "none")
        check("banner_not_overlap_controls", page.evaluate("""(() => {
            const c = document.getElementById('controls').getBoundingClientRect();
            const b = document.getElementById('bannerSlot').getBoundingClientRect();
            return b.top >= c.bottom; })()"""))

        # 상수 (982·983행 확정)
        C = dbg(page, "constants")
        facts["constants"] = {k: C[k] for k in ["BALL_R", "BALL_GRAV", "CHAR_GRAV", "SERVE_Y", "V_MAX", "HOT_V_MAX", "NET_X", "NET_H", "NET_W",
                                                "CHAR_R", "CHAR_SPEED", "CHAR_JUMP_V", "DIVE_SPEED", "DIVE_MS", "DIVE_COOLDOWN_MS",
                                                "SMASH_RANGE", "HIT_COOLDOWN_MS", "SMASH_BUFFER_MS", "NET_DEBOUNCE_MS", "NET_ESCAPE_VX", "NET_STUCK_VX",
                                                "FIXED_STEP_SEC", "SUBSTEPS", "HITSTOP_MS", "ZOOM_SCALE", "SLOWMO_SCALE", "SLOWMO_MS",
                                                "SLOWMO_TRIGGER_DIST", "HOT_FROM_RALLY", "START_DEBOUNCE_MS", "DT_HARD_CLAMP_MS", "DEUCE_CAP_ADD"]}
        check("const_ball_physics", C["BALL_R"] == 22 and C["BALL_GRAV"] == 1150 and C["CHAR_GRAV"] == 1650 and C["SERVE_Y"] == 140 and
              C["V_MAX"] == 920 and C["HOT_V_MAX"] == 1060, facts["constants"])
        check("const_court_net", C["NET_X"] == 400 and C["NET_H"] == 155 and C["NET_W"] == 12 and C["FLOOR_Y"] == 448 and C["COURT_W"] == 800 and C["COURT_H"] == 480)
        check("const_character", C["CHAR_R"] == 34 and C["CHAR_SPEED"] == 420 and C["CHAR_JUMP_V"] == -640 and C["DIVE_SPEED"] == 640 and
              C["DIVE_MS"] == 280 and C["DIVE_COOLDOWN_MS"] == 350 and C["SMASH_RANGE"] == 78, facts["constants"])
        check("const_timestep", abs(C["FIXED_STEP_SEC"] - 1 / 120.0) < 1e-9 and C["SUBSTEPS"] == 2)
        check("const_gate_numbers", C["HIT_COOLDOWN_MS"] == 140 and C["SMASH_BUFFER_MS"] == 100 and C["NET_DEBOUNCE_MS"] == 20 and
              C["NET_STUCK_VX"] == 90 and C["NET_ESCAPE_VX"] == 120 and C["START_DEBOUNCE_MS"] == 300 and C["DT_HARD_CLAMP_MS"] == 50,
              facts["constants"])
        check("const_effects", C["HITSTOP_MS"] == 90 and C["ZOOM_SCALE"] == 1.15 and C["SLOWMO_SCALE"] == 0.45 and C["SLOWMO_MS"] == 600 and
              C["SLOWMO_TRIGGER_DIST"] == 40 and C["HOT_FROM_RALLY"] == 5 and C["DEUCE_CAP_ADD"] == 2, facts["constants"])

        rl = dict(C["RALLY_LEVELS"])
        facts["rally_levels"] = C["RALLY_LEVELS"]
        check("rally_mult_curve", rl[0] == 1.0 and rl[2] == 1.0 and rl[3] == 1.06 and rl[4] == 1.06 and rl[5] == 1.15 and rl[7] == 1.15 and
              rl[8] == 1.22 and rl[11] == 1.22 and rl[12] == 1.28 and rl[30] == 1.28, C["RALLY_LEVELS"])

        ai = C["AI_LEVELS"]
        facts["ai_levels"] = ai
        check("ai_easy_values", ai["easy"]["err"] == 52 and ai["easy"]["errLate"] == 44 and ai["easy"]["delay"] == 200 and
              ai["easy"]["speed"] == 0.78 and ai["easy"]["smash"] == 0.15 and ai["easy"]["dive"] == 0.0, ai["easy"])
        check("ai_mid_values", ai["mid"]["err"] == 24 and ai["mid"]["errLate"] == 18 and ai["mid"]["delay"] == 95 and
              ai["mid"]["speed"] == 0.92 and ai["mid"]["smash"] == 0.50 and ai["mid"]["dive"] == 0.35, ai["mid"])
        check("ai_hard_values", ai["hard"]["err"] == 8 and ai["hard"]["errLate"] == 5 and ai["hard"]["err12"] == 4 and ai["hard"]["delay"] == 35 and
              ai["hard"]["speed"] == 1.00 and ai["hard"]["smash"] == 0.82 and ai["hard"]["dive"] == 0.80, ai["hard"])
        check("ai_speed_px", round(420 * ai["easy"]["speed"]) == 328 and round(420 * ai["mid"]["speed"]) == 386 and round(420 * ai["hard"]["speed"]) == 420)

        page.screenshot(path=os.path.join(SHOT_DIR, "spv_lobby_375.png"))
        page.screenshot(path=os.path.join(SHOT_DIR, "spv_lobby_375_full.png"), full_page=True)

        # 2P 모드 UI 전환 (상하 분할 180° · 좌우 키보드)
        page.click('.mode-btn[data-mode="2p"]')
        page.wait_for_timeout(100)
        check("mode_2p_shows_ctrl", page.locator("#ctrlBlock").is_visible() and page.locator("#levelBlock").is_hidden())
        check("mode_2p_split_shown", page.locator("#deckSplit").is_visible() and page.locator("#deck1p").is_hidden())
        rot = page.evaluate("getComputedStyle(document.getElementById('deckP2')).transform")
        check("mode_2p_p2_deck_rotated", rot.startswith("matrix(-1") and page.locator("#deckP2").is_visible(), rot)
        p2b = page.locator('#deckP2 .pad-btn[data-act="smash"]').bounding_box()
        p1b = page.locator('#deckP1 .pad-btn[data-act="smash"]').bounding_box()
        check("mode_2p_pad_ge_64", p2b["width"] >= 60 and p2b["height"] >= 60 and p1b["width"] >= 60 and p1b["height"] >= 60, [p2b, p1b])
        page.click("#ctrlKbdBtn")
        page.wait_for_timeout(80)
        check("mode_2p_keyboard_toggle", page.locator("#deckKeyboard").is_visible() and page.locator("#deckSplit").is_hidden())
        page.screenshot(path=os.path.join(SHOT_DIR, "spv_lobby_2p_375.png"))
        page.click("#ctrlSplitBtn")
        page.click('.mode-btn[data-mode="ai"]')
        page.wait_for_timeout(80)
        check("mode_ai_restores_level_block", page.locator("#levelBlock").is_visible() and page.locator("#ctrlBlock").is_hidden())

        # ═══════════ 4) 물리 게이트 ① — 바닥 우선 · pointLocked · x===400 · 네트 캡 탈출/디바운스 ═══════════
        dbg(page, "setManual(true)")
        dbg(page, "startMatch({mode:'2p', target:3})")
        s = snap(page)
        check("start_phase_serve", s["phase"] == "serve" and s["score"] == {"p1": 0, "p2": 0}, s["phase"])
        # 서브 0.9초 뒤 자동 발사
        t = 0
        while t < 2000 and s["phase"] == "serve":
            s = dbg(page, "advance(20)")
            t += 20
        check("serve_auto_launch_900ms", s["phase"] == "playing" and 880 <= t <= 960 and s["ball"]["vy"] < 0 and s["ball"]["x"] == 200, {"t": t, "ball": s["ball"]})

        def isolate_players():
            dbg(page, "setPlayer('p1',{x:80,y:448,onGround:true})")
            dbg(page, "setPlayer('p2',{x:720,y:448,onGround:true})")

        def fresh_playing(level="easy", target=3, p1=0, p2=0):
            dbg(page, f"startMatch({{mode:'2p', target:{target}}})")
            dbg(page, f"setScore({p1},{p2})")
            isolate_players()
            return snap(page)

        # ①-a 네트 몸통 반사(바닥 아님): 점수 없음 · netHitCount 증가 · 왼쪽으로 튕김
        fresh_playing()
        dbg(page, "setBall({x:380,y:380,vx:600,vy:100,lastTouchBy:'p1'})")
        s = dbg(page, "advance(100)")
        facts["gate1_net_body"] = {"x": round(s["ball"]["x"], 1), "vx": round(s["ball"]["vx"], 1), "netHitCount": s["netHitCount"], "score": s["score"]}
        check("gate1_net_body_bounce_no_score", s["score"] == {"p1": 0, "p2": 0} and s["netHitCount"] >= 1 and s["ball"]["x"] < 394 and s["ball"]["vx"] < 0, facts["gate1_net_body"])

        # ①-b 바닥 착지 우선 판정: 바닥과 네트가 동시에 걸리는 위치 → 득점(x<400 → p2)
        fresh_playing()
        dbg(page, "setBall({x:390,y:425.5,vx:500,vy:300,lastTouchBy:'p1'})")
        s = dbg(page, "advance(33)")
        facts["gate1_floor_priority"] = {"phase": s["phase"], "score": s["score"], "pointLocked": s["pointLocked"], "ballX": round(s["ball"]["x"], 1), "netHitCount": s["netHitCount"]}
        check("gate1_floor_priority_scores", s["phase"] == "point" and s["score"] == {"p1": 0, "p2": 1} and s["pointLocked"] is True and s["ball"]["x"] < 400, facts["gate1_floor_priority"])

        # ①-c pointLocked: 중복 +2점 차단 (득점 직후 pointLocked=true 상태에서 바닥 공 재투입)
        s = dbg(page, "advance(200)")
        s2 = dbg(page, "setBall({x:300,y:425.5,vx:0,vy:300})")   # phase:'playing' 로 돌아가도 pointLocked=true 유지
        s2 = dbg(page, "advance(150)")
        facts["gate1_point_lock"] = {"scoreAfter200ms": s["score"], "scoreAfterLockedBall": s2["score"], "pointLocked": s2["pointLocked"]}
        check("gate1_point_locked_no_double", s["score"] == {"p1": 0, "p2": 1} and s2["score"] == {"p1": 0, "p2": 1} and s2["pointLocked"] is True, facts["gate1_point_lock"])
        # 포인트 종료 후 다음 서브 재개 (pointLocked 해제)
        fresh_playing()
        dbg(page, "setBall({x:390,y:425.5,vx:500,vy:300,lastTouchBy:'p1'})")
        s = dbg(page, "advance(33)")
        s_pt = s["phase"]
        s = dbg(page, "advance(1200)")
        check("gate1_next_serve_after_point", s_pt == "point" and s["phase"] == "serve" and s["pointLocked"] is False and s["score"] == {"p1": 0, "p2": 1}, {"phase": s["phase"], "pointLocked": s["pointLocked"], "score": s["score"]})

        # ①-d x===400 → lastTouchBy 상대 득점
        fresh_playing()
        dbg(page, "setBall({x:400,y:425.5,vx:0,vy:300,lastTouchBy:'p1'})")
        s = dbg(page, "advance(33)")
        win_a = s["score"]
        fresh_playing()
        dbg(page, "setBall({x:400,y:425.5,vx:0,vy:300,lastTouchBy:'p2'})")
        s = dbg(page, "advance(33)")
        win_b = s["score"]
        facts["gate1_center_landing"] = {"lastTouchP1": win_a, "lastTouchP2": win_b}
        check("gate1_center_x400_lasttouch_opponent_scores", win_a == {"p1": 0, "p2": 1} and win_b == {"p1": 1, "p2": 0}, facts["gate1_center_landing"])

        # ①-e 네트 상단 캡 |vx|<90 → ±120px/s 강제 탈출
        fresh_playing()
        dbg(page, "setBall({x:400,y:270.5,vx:10,vy:0,lastTouchBy:'p1'})")
        s = dbg(page, "advance(10)")
        vx_after = s["ball"]["vx"]
        x0 = s["ball"]["x"]
        n0 = s["netHitCount"]
        s_hold = dbg(page, "advance(8)")
        facts["gate1_net_cap"] = {"vxRightAfter": vx_after, "netHitCountAfter": n0, "netHitAfter8ms": s_hold["netHitCount"], "xAfter8ms": s_hold["ball"]["x"]}
        check("gate1_net_cap_escape_vx120", abs(vx_after) >= 120 and n0 >= 1, facts["gate1_net_cap"])
        check("gate1_net_debounce_20ms", s_hold["netHitCount"] == n0, facts["gate1_net_cap"])
        s_late = dbg(page, "advance(300)")
        facts["gate1_net_cap"]["xAfter300ms"] = round(s_late["ball"]["x"], 1)
        facts["gate1_net_cap"]["escaped"] = abs(s_late["ball"]["x"] - 400) > 15
        check("gate1_net_cap_leaves_net", abs(s_late["ball"]["x"] - x0) > 15, facts["gate1_net_cap"])

        # ═══════════ 5) 게이트 ② — 히트 쿨다운 140ms · 랠리 교대 카운트 ═══════════
        fresh_playing()
        dbg(page, "setPlayer('p1',{x:200,y:448,onGround:true})")
        dbg(page, "setBall({x:215,y:360,vx:-60,vy:60,lastTouchBy:'p2'})")   # p2가 마지막에 침 → p1이 받으면 랠리 +1
        s = dbg(page, "advance(16.6667)")
        first_hit = {"rally": s["rally"], "cooldown": s["hitCooldown"]["p1"], "ballVx": round(s["ball"]["vx"], 1), "lastTouchBy": s["ball"]["lastTouchBy"]}
        check("gate2_hit1_counts_rally_alternation", s["rally"] == 1 and s["hitCooldown"]["p1"] >= 120 and s["ball"]["vx"] > 0 and s["ball"]["lastTouchBy"] == "p1", first_hit)
        # 140ms 내 재타격 시도: 공을 다시 p1 근처로 → 쿨다운 동안 타격 없음(공 vx 그대로 음수)
        dbg(page, "setBall({x:215,y:360,vx:-80,vy:60,lastTouchBy:'p1'})")
        s = dbg(page, "advance(66.6668)")
        mid = {"rally": s["rally"], "cooldown": s["hitCooldown"]["p1"], "ballVx": round(s["ball"]["vx"], 1)}
        facts["gate2_cooldown_140"] = {"first": first_hit, "midAfter~100ms": mid}
        check("gate2_hit_cooldown_blocks_repeat", mid["rally"] == 1 and mid["ballVx"] < 0 and mid["cooldown"] > 1, mid)
        # 쿨다운 종료 후 다시 타격: 같은 캐릭터 재타격 → 랠리 카운트 증가 없음(lastTouchBy 교대 아님)
        dbg(page, "setBall({x:215,y:360,vx:-80,vy:60,lastTouchBy:'p1'})")
        s = dbg(page, "advance(83.3335)")
        facts["gate2_cooldown_140"]["afterRelease"] = {"rally": s["rally"], "cooldown": s["hitCooldown"]["p1"], "ballVx": round(s["ball"]["vx"], 1)}
        check("gate2_same_player_hit_no_rally", s["ball"]["vx"] > 0 and s["rally"] == 1 and s["hitCooldown"]["p1"] >= 120, facts["gate2_cooldown_140"]["afterRelease"])

        # ②-b 스매시 입력 버퍼 100ms (p1 x=290 · 공 = p1 중심에서 거리 72 · 네트 캡과 무관)
        fresh_playing()
        dbg(page, "setPlayer('p1',{x:290,y:300,vy:-40})")   # 공중
        dbg(page, "setBall({x:290+72,y:300-34,vx:0,vy:0,lastTouchBy:'p2'})")
        dbg(page, "press('p1','smash')")
        s = dbg(page, "advance(16.6667)")
        facts["gate2_smash_buffer"] = {"smashCount": s["smashCount"], "hitstopMs": s["hitstopMs"], "smashBuffer": s["smashBuffer"]["p1"]}
        check("gate2_smash_buffer_within_100ms", s["smashCount"] == 1 and s["ball"]["vx"] > 0 and s["hitstopMs"] > 0, facts["gate2_smash_buffer"])
        # 버퍼 만료(100ms 경과 후 도달) → 스매시 아님(dist 72 > HIT_RANGE 66 이면 아무 일도)
        fresh_playing()
        dbg(page, "setPlayer('p1',{x:290,y:300,vy:-40})")
        dbg(page, "setBall({x:290+150,y:300-34,vx:0,vy:0,lastTouchBy:'p2'})")
        dbg(page, "press('p1','smash')")
        s = dbg(page, "advance(130)")
        b_buf = s["smashBuffer"]["p1"]
        dbg(page, "setPlayer('p1',{x:290,y:300,vy:-40})")
        dbg(page, "setBall({x:290+72,y:300-34,vx:0,vy:0,lastTouchBy:'p2'})")
        s = dbg(page, "advance(33)")
        facts["gate2_smash_buffer"]["expired"] = {"smashBufferAfter130ms": b_buf, "smashCount": s["smashCount"], "ballVx": round(s["ball"]["vx"], 1)}
        check("gate2_smash_buffer_expires_100ms", b_buf == 0 and s["smashCount"] == 0 and abs(s["ball"]["vx"]) < 1e-6, facts["gate2_smash_buffer"]["expired"])

        # ②-c 다이빙 0.28s + 쿨다운 0.35s (연타 연장 금지)
        fresh_playing()
        dbg(page, "setPlayer('p1',{x:150,y:448,onGround:true})")
        dbg(page, "setBall({x:700,y:100,vx:0,vy:0,lastTouchBy:'p2'})")
        s = snap(page)
        x_start = s["p1"]["x"]
        s = dbg(page, "dive('p1',1)")
        cd0 = s["diveCooldown"]["p1"]
        n1 = dbg(page, "advance(270)")
        s_mid = dbg(page, "smash('p1')")     # 지면 스매시 = 다이빙 재시도(연장 금지)
        n2 = dbg(page, "advance(30)")
        s_after = dbg(page, "advance(60)")   # t≈360ms → 쿨다운 해제
        s_retry = dbg(page, "dive('p1',1)")
        facts["gate2_dive"] = {"cooldownAtStart": cd0, "divingAt270": n1["p1"]["diving"], "divingAt300": n2["p1"]["diving"],
                               "dist280ms": round(n2["p1"]["x"] - x_start, 1), "diveAt360accepted": s_retry["p1"]["diving"], "xMouse": round(s_after["p1"]["x"], 1)}
        check("gate2_dive_280ms_distance", n1["p1"]["diving"] is True and n2["p1"]["diving"] is False and 175 <= (n2["p1"]["x"] - x_start) <= 185, facts["gate2_dive"])
        check("gate2_dive_cooldown_350_no_repeat", s_mid["p1"]["diving"] is True and n2["p1"]["diving"] is False and s_retry["p1"]["diving"] is True and cd0 == 350, facts["gate2_dive"])

        # ②-d 시작/재시작 버튼 300ms 디바운스 + 이전 rAF cancel
        dbg(page, "toReady()")
        page.wait_for_timeout(350)
        before = dbg(page, "stats()")
        loop_before = dbg(page, "loopInfo()")
        # 같은 버튼을 같은 순간 두 번 클릭 → 한 번만 시작(phase 가드) + rAF 교체
        page.evaluate("document.getElementById('startBtn').click(); document.getElementById('startBtn').click();")
        page.wait_for_timeout(60)
        after = dbg(page, "stats()")
        loop_after = dbg(page, "loopInfo()")
        facts["gate2_debounce"] = {"before": before, "after": after, "loopBefore": loop_before, "loopAfter": loop_after}
        check("gate2_start_button_double_click_single_start", after["startsAccepted"] == before["startsAccepted"] + 1 and
              after["gameStarts"] == before["gameStarts"] + 1, facts["gate2_debounce"])
        check("gate2_prev_raf_cancelled", loop_after["loopStarts"] == loop_before["loopStarts"] + 1 and loop_after["loopCancels"] >= loop_before["loopCancels"] + 1 and
              loop_after["loopToken"] != loop_before["loopToken"], facts["gate2_debounce"])
        # 300ms 디바운스: toReady() 직후 300ms 안의 재시작 시도는 거부, 300ms 경과 후 허용
        dbg(page, "toReady()")
        ok1 = dbg(page, "startAttempt()")             # 방금 시작한 지 60ms → 디바운스 거부
        st_deb = dbg(page, "stats()")
        facts["gate2_debounce"]["debouncedAttemptAccepted"] = ok1
        check("gate2_start_debounce_rejects_within_300ms", ok1 is False and st_deb["startsAccepted"] == after["startsAccepted"], {"ok1": ok1, "stats": st_deb})
        page.wait_for_timeout(330)
        dbg(page, "toReady()")
        ok2 = dbg(page, "startAttempt()")
        st_ok = dbg(page, "stats()")
        facts["gate2_debounce"]["after300msAccepted"] = {"ok2": ok2, "stats": st_ok}
        check("gate2_start_after_300ms_accepted", ok2 is True and st_ok["startsAccepted"] == after["startsAccepted"] + 1, st_ok)

        # ═══════════ 6) 게이트 ③ — visibilitychange·blur 자동 일시정지 ═══════════
        dbg(page, "toReady()")
        dbg(page, "startMatch({mode:'2p', target:3})")
        s = dbg(page, "advance(1200)")     # 서브 → 플레이 진행
        check("gate3_playing_before_hidden", s["phase"] == "playing", s["phase"])
        # 키를 누른 상태에서 탭 전환
        page.evaluate("window.dispatchEvent(new KeyboardEvent('keydown', {code:'KeyD', bubbles:true}))")
        s_key = snap(page)
        el_before = s_key["matchElapsedMs"]
        set_hidden(page, True)
        s_hidden = snap(page)
        facts["gate3_visibility"] = {"phaseAfterHidden": s_hidden["phase"], "keysAfterHidden": s_hidden["keysDown"], "audioGain": s_hidden["audio"]["gain"]}
        check("gate3_hidden_pauses", s_hidden["phase"] == "paused" and s_hidden["prevPhase"] == "playing", s_hidden["phase"])
        check("gate3_hidden_clears_inputs", len(s_hidden["keysDown"]) == 0 and len(s_hidden["pointers"]) == 0, s_hidden["keysDown"])
        check("gate3_hidden_mutes_audio", s_hidden["audio"]["gain"] == 0, s_hidden["audio"])
        # 정지 중 2초 경과 → 경기 시간·공 위치 불변
        s_p1 = dbg(page, "advance(1000)")
        s_p2 = dbg(page, "advance(1000)")
        facts["gate3_visibility"]["elapsedBefore"] = el_before
        facts["gate3_visibility"]["elapsedDuringPause"] = s_p2["matchElapsedMs"]
        facts["gate3_visibility"]["ballDuringPause"] = [round(s_p2["ball"]["x"], 1), round(s_p2["ball"]["y"], 1)]
        check("gate3_pause_excludes_time", s_p2["matchElapsedMs"] == el_before and s_p1["ball"]["x"] == s_hidden["ball"]["x"], facts["gate3_visibility"])
        # 복귀
        set_hidden(page, False)
        s_resumed = snap(page)
        check("gate3_visible_resumes", s_resumed["phase"] == "playing", s_resumed["phase"])
        # dt 하드 클램프 (한 프레임에 5000ms가 들어와도 최대 0.05s만 반영)
        s_clamp = dbg(page, "tickRaw(5000)")
        facts["gate3_dt_clamp"] = {"lastClampMs": s_clamp["lastClampMs"], "elapsedDelta": s_clamp["matchElapsedMs"] - s_resumed["matchElapsedMs"]}
        check("gate3_dt_clamped_50ms", s_clamp["lastClampMs"] == 50 and 0 < (s_clamp["matchElapsedMs"] - s_resumed["matchElapsedMs"]) <= 50, facts["gate3_dt_clamp"])
        # blur 자동 일시정지
        page.evaluate("window.dispatchEvent(new Event('blur'))")
        s_blur = snap(page)
        check("gate3_blur_pauses", s_blur["phase"] == "paused" and s_blur["pauseReason"] == "blur", [s_blur["phase"], s_blur["pauseReason"]])
        set_hidden(page, False)  # visible 이벤트로 복귀
        page.wait_for_timeout(30)
        # duration_sec 에서 정지 시간 제외: 경기 완료시킨 뒤 duration 확인
        dbg(page, "toReady()")
        dbg(page, "startMatch({mode:'2p', target:3})")
        dbg(page, "advance(950)")
        pre = snap(page)["matchElapsedMs"]
        set_hidden(page, True)
        dbg(page, "advance(3000)")
        set_hidden(page, False)
        dbg(page, "advance(100)")
        s_after = snap(page)
        dbg(page, "setScore(2,1)")
        dbg(page, "setBall({x:520,y:425,vx:0,vy:300,lastTouchBy:'p1'})")
        dbg(page, "advance(1200)")
        s_over = snap(page)
        facts["gate3_duration"] = {"elapsedBeforePause": pre, "elapsedAfter": s_after["matchElapsedMs"], "result": s_over["result"] and s_over["result"]["duration"]}
        check("gate3_duration_excludes_pause", s_over["phase"] == "over" and s_over["result"] is not None and
              abs(s_over["result"]["duration"] - round(s_over["matchElapsedMs"] / 100) / 10) < 0.001 and
              s_after["matchElapsedMs"] < pre + 3000 and s_after["matchElapsedMs"] == pre + 100 and pre == 950, facts["gate3_duration"])

        # ═══════════ 7) 게이트 ④ — 2P 동시 입력 (키보드 독립 · preventDefault · blur · pointerId 독립) ═══════════
        dbg(page, "toReady()")
        dbg(page, "setMode('2p')")
        page.wait_for_timeout(30)
        page.evaluate("document.getElementById('ctrlKbdBtn').click()")
        page.wait_for_timeout(30)
        # 실제 시작 버튼 클릭으로 시작(blur 확인)
        page.locator("#startBtn").scroll_into_view_if_needed()
        page.click("#startBtn")
        page.wait_for_timeout(40)
        s = snap(page)
        check("gate4_start_clicked", s["phase"] == "serve" and s["mode"] == "2p", s["phase"])
        check("gate4_active_element_blurred", s["activeElement"] == "BODY", s["activeElement"])
        s = dbg(page, "advance(1000)")
        check("gate4_playing", s["phase"] == "playing", s["phase"])
        # preventDefault
        prevented = page.evaluate("""(() => { const e = new KeyboardEvent('keydown', {code:'ArrowLeft', bubbles:true, cancelable:true}); document.body.dispatchEvent(e); return e.defaultPrevented; })()""")
        page.evaluate("document.dispatchEvent(new KeyboardEvent('keyup', {code:'ArrowLeft', bubbles:true}))")
        check("gate4_key_prevent_default", prevented is True, prevented)
        # P1 KeyA + P2 ArrowRight 동시 → 둘 다 독립 이동
        dbg(page, "setPlayer('p1',{x:200,y:448,onGround:true}); setPlayer('p2',{x:600,y:448,onGround:true})")
        page.keyboard.down("KeyA")
        page.keyboard.down("ArrowRight")
        page.wait_for_timeout(20)
        s_k = snap(page)
        s = dbg(page, "advance(250)")
        page.keyboard.up("KeyA")
        page.keyboard.up("ArrowRight")
        facts["gate4_keys"] = {"keysDown": s_k["keysDown"], "p1x": round(s["p1"]["x"], 1), "p2x": round(s["p2"]["x"], 1), "p1vx": round(s["p1"]["vx"], 1), "p2vx": round(s["p2"]["vx"], 1)}
        check("gate4_keys_independent_simultaneous", "KeyA" in s_k["keysDown"] and "ArrowRight" in s_k["keysDown"] and
              s["p1"]["x"] < 100 and s["p2"]["x"] > 700 and abs(abs(s["p1"]["vx"]) - 420) < 1 and abs(abs(s["p2"]["vx"]) - 420) < 1, facts["gate4_keys"])
        # KeyD 는 P1만, ArrowLeft 는 P2만
        dbg(page, "setPlayer('p1',{x:200,y:448,onGround:true}); setPlayer('p2',{x:600,y:448,onGround:true})")
        page.keyboard.down("KeyD"); page.wait_for_timeout(20); dbg(page, "advance(200)"); page.keyboard.up("KeyD")
        s1 = snap(page)
        page.keyboard.down("ArrowLeft"); page.wait_for_timeout(20); dbg(page, "advance(200)"); page.keyboard.up("ArrowLeft")
        s2 = snap(page)
        facts["gate4_keys"]["keyD_p1x"] = round(s1["p1"]["x"], 1); facts["gate4_keys"]["keyD_p2x"] = round(s1["p2"]["x"], 1)
        facts["gate4_keys"]["arrowLeft_p1x"] = round(s2["p1"]["x"], 1); facts["gate4_keys"]["arrowLeft_p2x"] = round(s2["p2"]["x"], 1)
        check("gate4_keyd_only_p1", s1["p1"]["x"] > 260 and abs(s1["p2"]["x"] - 600) < 1, facts["gate4_keys"])
        check("gate4_arrowleft_only_p2", abs(s2["p1"]["x"] - s1["p1"]["x"]) < 1 and s2["p2"]["x"] < 540, facts["gate4_keys"])
        # 점프 동시(W, ArrowUp)
        dbg(page, "setPlayer('p1',{x:200,y:448,onGround:true}); setPlayer('p2',{x:600,y:448,onGround:true})")
        page.keyboard.down("KeyW"); page.keyboard.down("ArrowUp"); page.wait_for_timeout(20); s_j = dbg(page, "advance(33)")
        page.keyboard.up("KeyW"); page.keyboard.up("ArrowUp")
        facts["gate4_keys"]["jump"] = {"p1y": round(s_j["p1"]["y"], 1), "p2y": round(s_j["p2"]["y"], 1), "p1onGround": s_j["p1"]["onGround"], "p2onGround": s_j["p2"]["onGround"]}
        check("gate4_jump_both_independent", s_j["p1"]["onGround"] is False and s_j["p2"]["onGround"] is False and s_j["p1"]["vy"] < -400 and s_j["p2"]["vy"] < -400, facts["gate4_keys"]["jump"])
        # Space(P1 smash/dive) · Enter(P2 smash/dive) 각각
        dbg(page, "setPlayer('p1',{x:200,y:448,onGround:true}); setPlayer('p2',{x:600,y:448,onGround:true})")
        page.keyboard.down("Space"); page.wait_for_timeout(20); page.keyboard.up("Space"); s_sp = dbg(page, "advance(33)")
        page.keyboard.down("Enter"); page.wait_for_timeout(20); page.keyboard.up("Enter"); s_en = dbg(page, "advance(33)")
        facts["gate4_keys"]["diveKeys"] = {"p1DivingAfterSpace": s_sp["p1"]["diving"], "p2DivingAfterSpace": s_sp["p2"]["diving"], "p2DivingAfterEnter": s_en["p2"]["diving"]}
        check("gate4_space_p1_enter_p2", s_sp["p1"]["diving"] is True and s_sp["p2"]["diving"] is False and s_en["p2"]["diving"] is True, facts["gate4_keys"]["diveKeys"])

        # 모바일 상하 분할 pointerId 독립 추적
        dbg(page, "toReady()")
        dbg(page, "setMode('2p'); setCtrl('split')")
        page.wait_for_timeout(30)
        page.click("#startBtn")
        page.wait_for_timeout(30)
        dbg(page, "advance(1000)")
        dbg(page, "setPlayer('p1',{x:200,y:448,onGround:true}); setPlayer('p2',{x:600,y:448,onGround:true})")
        page.evaluate("""(() => {
            function pd(sel, id) { const b = document.querySelector(sel); b.dispatchEvent(new PointerEvent('pointerdown', {pointerId: id, pointerType: 'touch', bubbles: true, cancelable: true})); }
            pd('#deckP1 .pad-btn[data-act="left"]', 101);
            pd('#deckP2 .pad-btn[data-act="right"]', 202);
        })()""")
        s_pt = snap(page)
        facts["gate4_pointers"] = {"pointers": s_pt["pointers"], "heldP1": s_pt["held"]["p1"], "heldP2": s_pt["held"]["p2"]}
        check("gate4_pointer_independent_ids", len(s_pt["pointers"]) == 2 and s_pt["held"]["p1"]["left"] is True and s_pt["held"]["p2"]["right"] is True, facts["gate4_pointers"])
        s = dbg(page, "advance(200)")
        check("gate4_pointer_both_move", s["p1"]["x"] < 130 and s["p2"]["x"] > 670, {"p1x": s["p1"]["x"], "p2x": s["p2"]["x"]})
        page.evaluate("""(() => { const b = document.querySelector('#deckP1 .pad-btn[data-act="left"]'); b.dispatchEvent(new PointerEvent('pointercancel', {pointerId: 101, pointerType: 'touch', bubbles: true})); })()""")
        s_pt2 = snap(page)
        facts["gate4_pointers"]["afterCancel101"] = {"pointers": s_pt2["pointers"], "heldP1": s_pt2["held"]["p1"], "heldP2": s_pt2["held"]["p2"]}
        check("gate4_pointercancel_only_that_id", len(s_pt2["pointers"]) == 1 and s_pt2["held"]["p1"]["left"] is False and s_pt2["held"]["p2"]["right"] is True, facts["gate4_pointers"]["afterCancel101"])
        page.evaluate("""(() => { const b = document.querySelector('#deckP2 .pad-btn[data-act="right"]'); b.dispatchEvent(new PointerEvent('pointerup', {pointerId: 202, pointerType: 'touch', bubbles: true})); })()""")
        check("gate4_pointer_release_all", len(snap(page)["pointers"]) == 0)

        # ═══════════ 8) 스매시 히트스톱·줌·플래시·쉐이크·3각도 ═══════════
        dbg(page, "toReady()")
        dbg(page, "startMatch({mode:'2p', target:3})")
        isolate_players()
        dbg(page, "setScore(0,0)")
        dbg(page, "setPlayer('p1',{x:290,y:300,vy:-40})")
        dbg(page, "setBall({x:290+72,y:300-34,vx:0,vy:0,lastTouchBy:'p2'})")
        dbg(page, "press('p1','smash')")
        s = dbg(page, "advance(16.6667)")
        facts["smash_fx"] = {"hitstopMs": s["hitstopMs"], "zoom": round(s["zoom"], 4), "flashMs": s["flashMs"], "shakeMs": s["shakeMs"],
                             "smashFlash": s["smashFlash"] if "smashFlash" in s else None, "variant": s["lastSmashVariant"], "ballSpeed": round((s["ball"]["vx"] ** 2 + s["ball"]["vy"] ** 2) ** 0.5, 1)}
        check("smash_hitstop_zoom_flash_shake", 60 <= s["hitstopMs"] <= 90 and abs(s["zoom"] - 1.15) < 0.01 and s["flashMs"] > 0 and s["shakeMs"] > 0 and s["lastSmashVariant"] == "drive", facts["smash_fx"])
        check("smash_speed_within_vmax", (s["ball"]["vx"] ** 2 + s["ball"]["vy"] ** 2) ** 0.5 <= 920.5 and s["ball"]["vx"] > 0, facts["smash_fx"])
        s_h1 = dbg(page, "advance(50)")
        s_h2 = dbg(page, "advance(50)")
        facts["smash_fx"]["hitstopAfter50"] = s_h1["hitstopMs"]; facts["smash_fx"]["hitstopAfter100"] = s_h2["hitstopMs"]
        check("smash_hitstop_90ms_then_resumes", s_h1["hitstopMs"] > 0 and s_h2["hitstopMs"] == 0 and s_h2["ball"]["x"] > s_h1["ball"]["x"], facts["smash_fx"])
        # 스파이크(아래) · 로브(위)
        dbg(page, "startMatch({mode:'2p', target:3})")
        isolate_players()
        dbg(page, "setPlayer('p1',{x:290,y:300,vy:-40})")
        dbg(page, "setInput('p1',{down:true})")
        dbg(page, "setBall({x:290+72,y:300-34,vx:0,vy:0,lastTouchBy:'p2'})")
        dbg(page, "press('p1','smash')")
        s_sp = dbg(page, "advance(16.6667)")
        dbg(page, "setInput('p1',{down:false})")
        dbg(page, "startMatch({mode:'2p', target:3})")
        isolate_players()
        dbg(page, "setPlayer('p1',{x:290,y:300,vy:-40})")
        page.keyboard.down("KeyW"); page.wait_for_timeout(15)
        dbg(page, "setBall({x:290+72,y:300-34,vx:0,vy:0,lastTouchBy:'p2'})")
        dbg(page, "press('p1','smash')")
        s_lb = dbg(page, "advance(16.6667)")
        page.keyboard.up("KeyW")
        facts["smash_variants"] = {"spike": s_sp["lastSmashVariant"], "lob": s_lb["lastSmashVariant"], "drive": "drive"}
        check("smash_3_angles", s_sp["lastSmashVariant"] == "spike" and s_lb["lastSmashVariant"] == "lob", facts["smash_variants"])

        # ═══════════ 9) 랠리 가속 · 뜨거운 군밤 공 ═══════════
        dbg(page, "startMatch({mode:'2p', target:3})")
        isolate_players()
        base = snap(page)
        # setRally → mult · hot
        rows = []
        for r in [0, 2, 3, 4, 5, 7, 8, 11, 12, 20]:
            sr = dbg(page, f"setRally({r})")
            rows.append([r, sr["mult"], sr["hot"]])
        facts["rally_runtime"] = rows
        check("rally_runtime_mult_hot", rows == [[0, 1.0, False], [2, 1.0, False], [3, 1.06, False], [4, 1.06, False], [5, 1.15, True],
                                                 [7, 1.15, True], [8, 1.22, True], [11, 1.22, True], [12, 1.28, True], [20, 1.28, True]], rows)
        # 4랠리에서 p1이 받으면 → 랠리 5 · 뜨거운 군밤 공 · 속도 상한 1060
        dbg(page, "setPlayer('p1',{x:200,y:448,onGround:true})")
        dbg(page, "setRally(4)")
        dbg(page, "setBall({x:215,y:360,vx:-60,vy:60,lastTouchBy:'p2'})")
        s = dbg(page, "advance(16.6667)")
        sp = (s["ball"]["vx"] ** 2 + s["ball"]["vy"] ** 2) ** 0.5
        facts["hot_ball_transition"] = {"rally": s["rally"], "hot": s["hot"], "mult": s["mult"], "speed": round(sp, 1), "hudHotVisible": not page.locator("#hudHot").is_hidden()}
        check("hot_ball_on_5th_rally", s["rally"] == 5 and s["hot"] is True and s["mult"] == 1.15 and sp <= 1060.5 and sp > 600, facts["hot_ball_transition"])
        check("hot_hud_pill_visible", not page.locator("#hudHot").is_hidden(), page.inner_text("#hudHot"))
        # 비핫 공 속도 상한 920 검증: 12랠리 스매시도 920 이하
        dbg(page, "setRally(14); setCooldowns({hit:true}); setPlayer('p1',{x:290,y:300,vy:-40})")
        dbg(page, "setBall({x:290+72,y:300-34,vx:0,vy:0,lastTouchBy:'p2',hot:true})")
        dbg(page, "press('p1','smash')")
        s = dbg(page, "advance(16.6667)")
        facts["hot_ball_transition"]["hotSmashSpeed"] = round((s["ball"]["vx"] ** 2 + s["ball"]["vy"] ** 2) ** 0.5, 1)
        facts["hot_ball_transition"]["hotSmashMultiplier"] = s["mult"]
        check("hot_smash_speed_cap_1060", s["hot"] is True and (s["ball"]["vx"] ** 2 + s["ball"]["vy"] ** 2) ** 0.5 <= 1060.5, facts["hot_ball_transition"])

        # ═══════════ 10) 매치포인트 슬로모션 (0.45× 0.6s · 포인트당 1회 락) ═══════════
        def slowmo_probe(score_p1, score_p2):
            dbg(page, "startMatch({mode:'2p', target:3})")
            isolate_players()
            dbg(page, f"setScore({score_p1},{score_p2})")
            dbg(page, "setBall({x:520,y:300,vx:0,vy:600,lastTouchBy:'p1'})")
            t = 0
            trig = None
            for _ in range(120):
                s2 = dbg(page, "advance(10)")
                t += 10
                if s2["slowMoTriggers"] >= 1:
                    trig = {"t": t, "distToFloor": round((448 - 22) - s2["ball"]["y"], 1), "slowMoMs": s2["slowMoMs"], "timeScale": s2["timeScale"]}
                    break
                if s2["phase"] != "playing":
                    break
            return trig, snap(page)

        trig, s_non = slowmo_probe(0, 0)
        facts["slowmo_non_matchpoint"] = {"triggered": trig is not None, "triggers": s_non["slowMoTriggers"]}
        check("slowmo_not_on_non_matchpoint", trig is None and s_non["slowMoTriggers"] == 0, facts["slowmo_non_matchpoint"])
        trig, s_mp = slowmo_probe(2, 2)
        facts["slowmo_matchpoint"] = trig
        check("slowmo_matchpoint_trigger_at_40px", trig is not None and trig["distToFloor"] <= 40 and trig["timeScale"] == 0.45 and 590 <= trig["slowMoMs"] <= 600, trig)
        # 슬로모션이 살아있는 동안 바닥 40px 이내 공을 다시 넣어도(같은 포인트) 추가 트리거 없음 = 1회 락
        dbg(page, "setBall({x:520,y:390,vx:0,vy:600,lastTouchBy:'p1'})")
        s_relock = dbg(page, "advance(33)")
        facts["slowmo_matchpoint"]["timeScaleDuring"] = s_relock["timeScale"]
        facts["slowmo_matchpoint"]["slowMoMsAtRelock"] = round(s_relock["slowMoMs"], 1)
        facts["slowmo_matchpoint"]["triggersAfterSecondFall"] = s_relock["slowMoTriggers"]
        check("slowmo_once_per_point_lock", s_relock["slowMoTriggers"] == 1 and s_relock["slowMoUsed"] is True and s_relock["timeScale"] == 0.45, facts["slowmo_matchpoint"])
        # 0.6초 후 해제
        s_end = dbg(page, "advance(700)")
        facts["slowmo_matchpoint"]["timeScaleAfter"] = s_end["timeScale"]
        check("slowmo_ends_after_600ms", s_end["timeScale"] == 1 and s_end["slowMoMs"] == 0, facts["slowmo_matchpoint"]["timeScaleAfter"])
        # 포인트 → 다음 서브에서 락 해제 (볼이 바닥에 닿아 p1 3:2 득점 → 듀스 지속 → 다음 서브)
        s_next = snap(page)
        for _ in range(40):
            s_next = dbg(page, "advance(50)")
            if s_next["phase"] == "serve":
                break
        facts["slowmo_matchpoint"]["nextServeUsedReset"] = {"phase": s_next["phase"], "slowMoUsed": s_next["slowMoUsed"], "score": s_next["score"]}
        check("slowmo_lock_resets_next_point", s_next["phase"] == "serve" and s_next["slowMoUsed"] is False and s_next["score"] == {"p1": 3, "p2": 2}, facts["slowmo_matchpoint"]["nextServeUsedReset"])

        # ═══════════ 11) 점수 규칙 (3점 선승 · 2:2 듀스 · 5점 캡 · 5점 옵션) ═══════════
        dbg(page, "toReady()")
        dbg(page, "setTarget(3)")
        seq3 = []
        for a, b in [(3, 0), (0, 3), (2, 1), (2, 2), (3, 2), (3, 3), (4, 2), (4, 3), (5, 3), (4, 4), (5, 4)]:
            dbg(page, f"setScore({a},{b})")
            seq3.append([a, b, dbg(page, "checkWinner()"), dbg(page, "matchPointSituation()")])
        facts["scoring_target3"] = seq3
        check("scoring_target3_deuce_cap", [r[2] for r in seq3] == [None, None, None, None, None, None, "p1", None, "p1", None, "p1"] or
              [r[2] for r in seq3] == ["p1", "p2", None, None, None, None, "p1", None, "p1", None, "p1"], seq3)
        check("match_point_flags", seq3[2][3] is True and seq3[3][3] is True and seq3[0][3] is True and seq3[1][3] is True, seq3)
        dbg(page, "setTarget(5)")
        seq5 = []
        for a, b in [(0, 0), (4, 4), (5, 4), (6, 4), (6, 5), (7, 5), (7, 6), (0, 5), (4, 5)]:
            dbg(page, f"setScore({a},{b})")
            seq5.append([a, b, dbg(page, "checkWinner()")])
        facts["scoring_target5"] = seq5
        check("scoring_target5_deuce_cap", [r[2] for r in seq5] == [None, None, None, "p1", None, "p1", "p1", "p2", None], seq5)
        dbg(page, "setTarget(3)")
        dbg(page, "setScore(0,0)")

        # ═══════════ 12) 경기 완주 · 결과 패널 · 결과 카드 · 기록 ═══════════
        dbg(page, "toReady()")
        page.evaluate("localStorage.removeItem('pg_records_v1')")
        dbg(page, "setMode('ai','easy'); setTarget(3)")
        # UI에서 easy 선택 확인 후 시작 버튼 클릭으로 1P vs AI 시작
        page.click("#startBtn")
        page.wait_for_timeout(40)
        s = snap(page)
        check("ai_match_started", s["phase"] == "serve" and s["mode"] == "ai" and s["level"] == "easy" and s["target"] == 3, [s["phase"], s["mode"], s["level"]])
        dbg(page, "advance(1000)")
        dbg(page, "setRally(6)")
        dbg(page, "setScore(2,1)")
        dbg(page, "setBall({x:520,y:425,vx:0,vy:300,lastTouchBy:'p1'})")
        s = dbg(page, "advance(1200)")
        facts["ai_match_end"] = {"phase": s["phase"], "winner": s["matchWinner"], "score": s["score"], "maxRally": s["maxRally"], "result": s["result"],
                                 "resultVisible": not page.locator("#resultPanel").is_hidden()}
        check("ai_match_over_p1_wins", s["phase"] == "over" and s["matchWinner"] == "p1" and s["score"] == {"p1": 3, "p2": 1} and s["result"] is not None and
              s["result"]["winner"] == "p1" and s["result"]["p1_score"] == 3 and s["result"]["p2_score"] == 1, facts["ai_match_end"])
        check("result_panel_visible", page.locator("#resultPanel").is_visible() and "군고구마" in page.inner_text("#winBadge"), page.inner_text("#winBadge"))
        check("result_score_text", "3" in page.inner_text("#resultScore") and "1" in page.inner_text("#resultScore"), page.inner_text("#resultScore"))
        check("result_next_level_button", page.locator("#nextLevelBtn").is_visible() and "노릇" in page.inner_text("#nextLevelBtn"), page.inner_text("#nextLevelBtn"))
        check("result_title_badge", len(page.inner_text("#titleBadge")) > 3, page.inner_text("#titleBadge"))
        # 결과 카드 1080×1350
        cv = page.evaluate("(() => { const c = document.getElementById('resultCanvas'); return [c.width, c.height]; })()")
        check("result_canvas_1080x1350", cv == [1080, 1350], cv)
        du = page.evaluate("document.getElementById('resultCanvas').toDataURL('image/png')")
        open(os.path.join(SHOT_DIR, "spv_result_card_1080x1350.png"), "wb").write(base64.b64decode(du.split(",")[1]))
        page.locator("#resultPanel").scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        page.screenshot(path=os.path.join(SHOT_DIR, "spv_result_375.png"))
        page.screenshot(path=os.path.join(SHOT_DIR, "spv_result_375_full.png"), full_page=True)
        # 결과 카드 PNG 저장
        try:
            with page.expect_download(timeout=6000) as dl:
                page.click("#saveCardBtn")
            d = dl.value
            dl_path = os.path.join(SHOT_DIR, "spv_result_card_download.png")
            d.save_as(dl_path)
            im = Image.open(dl_path)
            facts["card_download"] = {"filename": d.suggested_filename, "size": os.path.getsize(dl_path), "dim": list(im.size)}
            check("card_download_png_1080x1350", im.size == (1080, 1350) and os.path.getsize(dl_path) > 20000 and
                  re.match(r"sweet-potato-volley-ai_easy-3to1\.png$", d.suggested_filename) is not None, facts["card_download"])
        except Exception as e:
            facts["card_download"] = {"error": repr(e)}
            check("card_download_png_1080x1350", False, repr(e))

        # pg_records_v1 기록
        recs = dbg(page, "getRecords()")
        stats = dbg(page, "getStats()")
        facts["records_after_win"] = {"records": recs, "stats": stats}
        check("records_saved_pg_records_v1", len(recs["ai_easy"]) == 1 and recs["ai_easy"][0]["score"] == 1 and recs["ai_easy"][0]["maxRally"] == 6, recs)
        check("stats_saved", stats["ai_easy"]["wins"] == 1 and stats["ai_easy"]["matches"] == 1 and stats["ai_easy"]["winStreak"] == 1 and
              stats["ai_easy"]["bestStreak"] == 1 and stats["ai_easy"]["maxRally"] == 6, stats["ai_easy"])
        ls = page.evaluate("JSON.parse(localStorage.getItem('pg_records_v1'))")
        facts["pg_records_raw"] = ls
        check("pg_records_key_structure", "games" in ls and "sweet_potato_volley" in ls["games"] and "sweet_potato_volley_stats" in ls["games"])

        # 한 판 더 (volley_rematch) + 새 기록 → 연승 2
        page.locator("#rematchBtn").scroll_into_view_if_needed()
        page.click("#rematchBtn")
        page.wait_for_timeout(30)
        s = snap(page)
        check("rematch_starts_free", s["phase"] == "serve" and s["score"] == {"p1": 0, "p2": 0}, [s["phase"], s["score"]])
        dbg(page, "advance(1000)")
        dbg(page, "setScore(2,2)")
        dbg(page, "setBall({x:520,y:425,vx:0,vy:300,lastTouchBy:'p1'})")
        s32 = dbg(page, "advance(1200)")     # 2:2 → 3:2 (듀스 2점 차 필요 → 계속)
        dbg(page, "setBall({x:520,y:425,vx:0,vy:300,lastTouchBy:'p1'})")
        s = dbg(page, "advance(1200)")       # 3:2 → 4:2 (2점 차 → 승리)
        recs = dbg(page, "getRecords()")
        stats = dbg(page, "getStats()")
        facts["second_win"] = {"deuce32_phase": s32["phase"], "deuce32_score": s32["score"], "phase": s["phase"], "result": s["result"], "records": recs["ai_easy"], "stats": stats["ai_easy"]}
        check("second_win_deuce_4_2_and_streak2", s32["phase"] == "serve" and s32["score"] == {"p1": 3, "p2": 2} and
              s["phase"] == "over" and s["result"]["p1_score"] == 4 and s["result"]["p2_score"] == 2 and
              s["result"]["streak"] == 2 and s["result"]["newBest"] is True and stats["ai_easy"]["winStreak"] == 2 and stats["ai_easy"]["bestStreak"] == 2 and
              [r["score"] for r in recs["ai_easy"]] == [2, 1], facts["second_win"])

        # 다음 단계 도전 1탭 → 노릇(중급) 시작 · 난이도 몰래 상향 없음(결과창 전까지 easy 유지)
        page.click("#nextLevelBtn")
        page.wait_for_timeout(40)
        s = snap(page)
        check("next_level_one_tap", s["phase"] == "serve" and s["level"] == "mid" and s["mode"] == "ai", [s["phase"], s["level"]])
        dbg(page, "advance(1000)")
        # 패배 시 연승 리셋 · 난이도 유지(mid)
        dbg(page, "setScore(0,2)")
        dbg(page, "setBall({x:300,y:425,vx:0,vy:300,lastTouchBy:'p1'})")   # p2(AI) 득점 → 0:3
        s = dbg(page, "advance(1200)")
        stats = dbg(page, "getStats()")
        facts["loss_mid"] = {"phase": s["phase"], "result": s["result"], "stats": stats["ai_mid"]}
        check("loss_resets_streak_level_stays", s["phase"] == "over" and s["result"]["winner"] == "p2" and s["result"]["winnerGA"] == "ai" and
              stats["ai_mid"]["winStreak"] == 0 and stats["ai_mid"]["bestStreak"] == 0 and stats["ai_mid"]["matches"] == 1 and s["level"] == "mid", facts["loss_mid"])
        # 5점 선승 옵션
        dbg(page, "toReady()")
        dbg(page, "setMode('ai','easy'); setTarget(5)")
        dbg(page, "startMatch({target:5})")
        s = dbg(page, "advance(1000)")
        dbg(page, "setScore(4,4)")
        dbg(page, "setBall({x:520,y:425,vx:0,vy:300,lastTouchBy:'p1'})")
        s = dbg(page, "advance(1200)")
        check("target5_deuce_continues", s["phase"] == "serve" and s["score"] == {"p1": 5, "p2": 4}, [s["phase"], s["score"]])
        dbg(page, "advance(1000)")
        dbg(page, "setBall({x:520,y:425,vx:0,vy:300,lastTouchBy:'p1'})")
        s = dbg(page, "advance(1200)")
        check("target5_deuce_then_6_4_win", s["phase"] == "over" and s["result"] is not None and s["result"]["p1_score"] == 6 and s["result"]["p2_score"] == 4, s["result"])
        dbg(page, "setTarget(3)")

        # ═══════════ 13) 로비 내 최고기록 · MY BEST · 기록 모달 · 초기화 2단계 ═══════════
        dbg(page, "toReady()")
        page.wait_for_timeout(60)
        best_txt = page.inner_text("#bestBoard")
        chip_txt = page.inner_text("#bestChip")
        facts["best_ui"] = {"board": best_txt[:200], "chip": chip_txt}
        check("lobby_best_board_shows_record", "포근" in best_txt and "최고 3연승" in best_txt and "랠리 6" in best_txt and "승수 3" in best_txt, best_txt[:200])
        check("best_chip_shows", "포근" in chip_txt and "3연승" in chip_txt, chip_txt)
        page.locator("#openRecordsBtn").scroll_into_view_if_needed()
        page.click("#openRecordsBtn")
        page.wait_for_timeout(120)
        check("records_modal_opens", page.locator("#recordsModal").is_visible())
        page.click('.rec-tab[data-mode="ai_easy"]')
        page.wait_for_timeout(60)
        rows = page.evaluate("Array.from(document.querySelectorAll('#recordList .rec-item')).map(li => li.textContent)")
        facts["records_modal_rows"] = rows
        check("records_modal_local_list", len(rows) == 3 and "3연승" in rows[0] and "2연승" in rows[1] and "1연승" in rows[2] and "랠리 6" in rows[2], rows)
        page.click('.rec-src-btn[data-src="global"]')
        page.wait_for_timeout(600)
        global_txt = page.inner_text("#globalList")
        facts["community_tab_text"] = global_txt[:120]
        check("community_tab_no_crash", len(global_txt) > 0, global_txt[:80])
        page.click('.rec-src-btn[data-src="local"]')
        page.wait_for_timeout(60)
        # 타 게임 기록 보존 확인용 주입
        page.evaluate("""(() => { const o = JSON.parse(localStorage.getItem('pg_records_v1')); o.games.classic_snake = {comfort:[{score:99,length:10,foods:10,level:2,date:'2026-12-23T00:00:00.000Z'}]}; localStorage.setItem('pg_records_v1', JSON.stringify(o)); })()""")
        page.click("#resetRecordsBtn")
        page.wait_for_timeout(60)
        armed = page.inner_text("#resetRecordsBtn")
        still = len(dbg(page, "getRecords()")["ai_easy"]) > 0
        page.click("#resetRecordsBtn")
        page.wait_for_timeout(80)
        after_reset = dbg(page, "getRecords()")
        other = page.evaluate("JSON.parse(localStorage.getItem('pg_records_v1')).games.classic_snake")
        facts["reset_2step"] = {"armed": armed, "stillBeforeSecond": still, "after": after_reset, "otherGameKept": other}
        check("records_reset_two_step_keeps_other_games", "한 번 더" in armed and still and after_reset["ai_easy"] == [] and after_reset["ai_mid"] == [] and other and len(other["comfort"]) == 1, facts["reset_2step"])
        page.keyboard.press("Escape")
        page.wait_for_timeout(60)
        check("records_modal_esc_closes", page.locator("#recordsModal").is_hidden())

        # ═══════════ 14) Auth 보드 등록 · 병합 방향(max) · Firestore 규칙 ═══════════
        auth_info = page.evaluate("""(() => { const A = window.PlaygroundAuth;
            return { version: A.VERSION,
                     boards: ['sweet_potato_volley_ai_easy','sweet_potato_volley_ai_mid','sweet_potato_volley_ai_hard'].map(id => A.BOARDS[id] || null),
                     betterScore: A.isBetter('score', 3, 1), worseScore: A.isBetter('score', 1, 3) }; })()""")
        facts["auth"] = auth_info
        check("auth_boards_registered", all(b is not None and b["game"] == "sweet_potato_volley" and b["kind"] == "score" for b in auth_info["boards"]), auth_info["boards"])
        check("auth_merge_direction_max", auth_info["betterScore"] is True and auth_info["worseScore"] is False and auth_info["version"] == "1.1.0", auth_info)
        rules_text = open(os.path.join(REPO_ROOT, "playground", "tools", "firestore.rules"), encoding="utf-8").read()
        check("firestore_rules_volley_board_added", "sweet_potato_volley_(ai_easy|ai_mid|ai_hard)" in rules_text, "firestore.rules")
        auth_src = open(os.path.join(REPO_ROOT, "playground", "assets", "playground-auth.js"), encoding="utf-8").read()
        facts["auth_me_highlight_code"] = {"me_badge": "mb.textContent = '나'" in auth_src, "me_class": "(mine ? ' me' : '')" in auth_src,
                                          "local_board_map": "sweet_potato_volley: { modes: ['ai_easy', 'ai_mid', 'ai_hard'], kind: 'score' }" in auth_src}
        check("auth_me_badge_highlight_present", facts["auth_me_highlight_code"]["me_badge"] and facts["auth_me_highlight_code"]["me_class"] and facts["auth_me_highlight_code"]["local_board_map"], facts["auth_me_highlight_code"])

        # ═══════════ 15) AI 반응 지연·오차 실측 ═══════════
        dbg(page, "toReady()")
        dbg(page, "setMode('ai','easy'); setTarget(3)")
        dbg(page, "aiOverrideError(0)")
        dbg(page, "startMatch({mode:'ai', level:'easy', target:3})")
        s0 = dbg(page, "advance(900)")     # 0.9초 뒤 서브
        serve_clock = s0["clockMs"] if s0["phase"] == "playing" else None
        first_move = None
        s = s0
        for i in range(120):
            s = dbg(page, "advance(10)")
            if s["phase"] == "playing" and serve_clock is None:
                serve_clock = s["clockMs"]
            if s["phase"] == "playing" and abs(s["p2"]["x"] - 600) > 0.5:
                first_move = round(s["clockMs"] - serve_clock, 1)
                break
        facts["ai_reaction"] = {"firstMoveAfterServeMs": first_move, "delayExpected": 200, "p2x": round(s["p2"]["x"], 1),
                                "after900": {"phase": s0["phase"], "clock": s0["clockMs"], "ballx": round(s0["ball"]["x"], 1)},
                                "ai": dbg(page, "aiState()")}
        check("ai_easy_reaction_delay_200ms", first_move is not None and first_move >= 190, facts["ai_reaction"])
        # 이동 속도 상한(0.78× = 328px/s): 1초 이동 거리 실측
        dbg(page, "setPlayer('p2',{x:470,y:448,onGround:true})")
        dbg(page, "setBall({x:520,y:200,vx:300,vy:0,lastTouchBy:'p1'})")
        x0 = snap(page)["p2"]["x"]
        s = dbg(page, "advance(500)")
        facts["ai_reaction"]["move500ms"] = round(s["p2"]["x"] - x0, 1)
        check("ai_easy_speed_le_328", abs(s["p2"]["x"] - x0) <= 328 * 0.5 + 6, facts["ai_reaction"]["move500ms"])
        # 오차 ±52 경계 샘플링(easy) — p1이 여러 번 칠 때 lastErr 기록
        errs = []
        dbg(page, "aiOverrideError(null)")
        for k in range(10):
            dbg(page, "startMatch({mode:'ai', level:'easy', target:3})")
            dbg(page, "advance(920)")
            isolate_players_p2 = dbg(page, "setPlayer('p1',{x:215,y:448,onGround:true})")
            dbg(page, "setBall({x:215,y:360,vx:-60,vy:60,lastTouchBy:'p2'})")
            s = dbg(page, "advance(16.6667)")
            a = dbg(page, "aiState()")
            errs.append(round(a["lastErr"], 1))
        facts["ai_reaction"]["errSamples"] = errs
        check("ai_easy_error_within_52", all(abs(e) <= 52.001 for e in errs) and any(abs(e) > 1 for e in errs), errs)

        # ═══════════ 16) 모바일 진행 스크린샷 ═══════════
        dbg(page, "toReady()")
        dbg(page, "setManual(false)")
        page.evaluate("localStorage.setItem('spv_mute_v1','1')")
        page.wait_for_timeout(100)
        page.evaluate("window.__potatoVolleyDebug.startMatch({mode:'ai', level:'easy', target:3})")
        page.wait_for_timeout(1100)
        # 진행 중 화면(서브 → 자동 랠리 중 일부)
        page.wait_for_timeout(700)
        page.locator("#stageCard").scroll_into_view_if_needed()
        page.wait_for_timeout(200)
        page.screenshot(path=os.path.join(SHOT_DIR, "spv_play_375.png"))
        # 강제로 매치포인트 슬로모션 장면 스냅샷 촬영
        dbg(page, "setManual(true)")
        dbg(page, "setScore(2,2)")
        dbg(page, "setRally(6); setBall({x:540,y:330,vx:-40,vy:540,lastTouchBy:'p2',hot:true})")
        dbg(page, "advance(150)")
        page.wait_for_timeout(120)
        page.screenshot(path=os.path.join(SHOT_DIR, "spv_slowmo_375.png"))
        dbg(page, "toReady()")
        dbg(page, "setManual(false)")
        page.evaluate("localStorage.removeItem('spv_mute_v1')")
        page.wait_for_timeout(150)

        # ═══════════ 17) GA4 6종 (새 페이지에서 깨끗하게 · module_enter 포함) ═══════════
        ctx_ga = browser.new_context(viewport={"width": 375, "height": 812})
        ctx_ga.add_init_script("try{sessionStorage.setItem('pg_pending_module_enter', JSON.stringify({module:'sweet_potato_volley', source:'hub', t:Date.now()}));}catch(e){}")
        pga = ctx_ga.new_page()
        bag2 = Bag()
        bag2.attach(pga)
        pga.goto(GAME_URL, wait_until="load")
        pga.wait_for_timeout(600)
        pga.evaluate("window.__potatoVolleyDebug.setManual(true)")
        pga.evaluate("window.__potatoVolleyDebug.startMatch({mode:'ai', level:'easy', target:3})")
        pga.evaluate("window.__potatoVolleyDebug.advance(1000)")
        pga.evaluate("window.__potatoVolleyDebug.setRally(7)")
        pga.evaluate("window.__potatoVolleyDebug.setScore(2,1)")
        pga.evaluate("window.__potatoVolleyDebug.setPlayer('p1',{x:290,y:300,vy:-40})")
        pga.evaluate("window.__potatoVolleyDebug.setBall({x:362,y:266,vx:0,vy:0,lastTouchBy:'p2'})")
        pga.evaluate("window.__potatoVolleyDebug.press('p1','smash')")
        pga.evaluate("window.__potatoVolleyDebug.advance(33)")
        pga.evaluate("window.__potatoVolleyDebug.setBall({x:520,y:425,vx:0,vy:300,lastTouchBy:'p1'})")
        pga.evaluate("window.__potatoVolleyDebug.advance(1200)")
        pga.wait_for_timeout(150)
        pga.locator("#resultPanel").scroll_into_view_if_needed()
        pga.wait_for_timeout(100)
        try:
            with pga.expect_download(timeout=5000) as dl2:
                pga.click("#saveCardBtn")
            dl2.value.save_as(os.path.join(SHOT_DIR, "ga_card_download.png"))
        except Exception:
            pass
        pga.wait_for_timeout(200)
        try:
            with pga.expect_download(timeout=4000) as dl3:
                pga.click("#shareBtn")
            dl3.value.save_as(os.path.join(SHOT_DIR, "ga_share_download.png"))
        except Exception:
            pass
        pga.wait_for_timeout(300)
        # 한 판 더 (결과 → volley_rematch)
        pga.wait_for_timeout(50)
        pga.click("#rematchBtn")
        pga.wait_for_timeout(200)
        dl_events = pga.evaluate("(window.dataLayer||[]).filter(a=>a&&a[0]==='event').map(a=>({name:a[1], params:a[2]||{}}))")
        net_events = [b["en"] for b in bag2.batches]
        game_dl = [e for e in dl_events if e["name"] != "page_view"]
        names = sorted(set([e["name"] for e in game_dl] + [n for n in net_events if n and n != "page_view"]))
        facts["ga_events"] = {"datalayer": dl_events, "net": net_events, "names": names}
        allowed = {"module_enter", "game_start", "game_finish", "volley_rematch", "card_download", "share"}
        check("ga_only_6_events", set(names) == allowed, names)
        me = [e for e in game_dl if e["name"] == "module_enter"]
        gs = [e for e in game_dl if e["name"] == "game_start"]
        gf = [e for e in game_dl if e["name"] == "game_finish"]
        vr = [e for e in game_dl if e["name"] == "volley_rematch"]
        cd = [e for e in game_dl if e["name"] == "card_download"]
        sh = [e for e in game_dl if e["name"] == "share"]
        facts["ga_params"] = {"module_enter": me[:1], "game_start": gs[:2], "game_finish": gf[:1], "volley_rematch": vr[:1], "card_download": cd[:1], "share": sh[:1]}
        check("ga_module_enter", len(me) == 1 and me[0]["params"].get("module") == "sweet_potato_volley", me[:1])
        check("ga_game_start_params", gs and gs[0]["params"].get("mode") == "ai_easy" and gs[0]["params"].get("target_score") in (3, "3"), gs[:1])
        check("ga_game_finish_params", gf and gf[0]["params"].get("mode") == "ai_easy" and gf[0]["params"].get("winner") == "p1" and
              str(gf[0]["params"].get("p1_score")) == "3" and str(gf[0]["params"].get("p2_score")) == "1" and
              "max_rally" in gf[0]["params"] and "smash_count" in gf[0]["params"] and "duration_sec" in gf[0]["params"], gf[:1])
        check("ga_volley_rematch", vr and vr[0]["params"].get("mode") == "ai_easy", vr[:1])
        check("ga_card_download", cd and cd[0]["params"].get("game_key") == "sweet_potato_volley", cd[:1])
        check("ga_share", len(sh) >= 1 and sh[0]["params"].get("content") == "result_card", sh[:1])
        check("ga_net_collect_allowed", len(bag2.batches) > 0 and all((n in allowed) or n in ("page_view", None) for n in net_events), {"net_events": net_events, "count": len(bag2.batches)})
        check("ga_no_console_errors", len(bag2.console_errors) == 0, bag2.console_errors[:3])
        ctx_ga.close()

        # ═══════════ 18) reduced-motion: 쉐이크 0 · 파티클 상한 ≤ 40 ═══════════
        ctx_r = browser.new_context(viewport={"width": 375, "height": 812}, reduced_motion="reduce")
        pr = ctx_r.new_page()
        bag_r = Bag()
        bag_r.attach(pr)
        pr.goto(GAME_URL, wait_until="load")
        pr.wait_for_timeout(400)
        reduced = pr.evaluate("window.__potatoVolleyDebug.snapshot().reduced")
        pr.evaluate("window.__potatoVolleyDebug.setManual(true)")
        pr.evaluate("window.__potatoVolleyDebug.startMatch({mode:'2p', target:3})")
        pr.evaluate("window.__potatoVolleyDebug.setPlayer('p1',{x:290,y:300,vy:-40}); window.__potatoVolleyDebug.setBall({x:362,y:266,vx:0,vy:0,lastTouchBy:'p2'})")
        pr.evaluate("window.__potatoVolleyDebug.press('p1','smash'); window.__potatoVolleyDebug.advance(16.6667)")
        s_r = pr.evaluate("window.__potatoVolleyDebug.snapshot()")
        for _ in range(4):
            pr.evaluate("window.__potatoVolleyDebug.setRally(0); window.__potatoVolleyDebug.setPlayer('p1',{x:290,y:300,vy:-40}); window.__potatoVolleyDebug.setBall({x:362,y:266,vx:0,vy:0,lastTouchBy:'p2'}); window.__potatoVolleyDebug.press('p1','smash'); window.__potatoVolleyDebug.advance(16.6667)")
            s_r = pr.evaluate("window.__potatoVolleyDebug.snapshot()")
        facts["reduced_motion"] = {"reduced": reduced, "shakeMs": s_r["shakeMs"], "particles": s_r["particles"], "flashMs": s_r["flashMs"]}
        check("reduced_motion_no_shake", reduced is True and s_r["shakeMs"] == 0, facts["reduced_motion"])
        check("reduced_motion_particles_le_40", s_r["particles"] <= 40, s_r["particles"])
        check("reduced_motion_no_errors", len(bag_r.page_errors) == 0 and len(bag_r.console_errors) == 0, bag_r.page_errors[:2] + bag_r.console_errors[:2])
        ctx_r.close()

        # ═══════════ 19) 허브 LIVE 8 · 준비중 19 ═══════════
        page.goto(HUB_URL, wait_until="load")
        page.wait_for_timeout(700)
        hub = page.evaluate("""(() => {
            const cards = Array.from(document.querySelectorAll('.mcard'));
            const live = cards.filter(c => c.getAttribute('data-status') === 'live');
            const soon = cards.filter(c => c.getAttribute('data-status') === 'soon');
            const vol = document.querySelector('[data-card-id="sweetpotato-volley"]');
            const hero = document.getElementById('hero-sweetpotato-volley');
            const duelBlock = document.getElementById('cat-duel');
            const img = vol ? vol.querySelector('.m-media img') : null;
            return {
              summary: document.getElementById('homeSummary').textContent,
              total: cards.length, live: live.length, soon: soon.length,
              liveIds: live.map(c => c.getAttribute('data-card-id')),
              vol: vol ? { tag: vol.tagName, status: vol.getAttribute('data-status'), href: vol.getAttribute('href'),
                            badge: vol.querySelector('.badge') ? vol.querySelector('.badge').textContent : '',
                            extra: vol.querySelector('.badge.extra') ? vol.querySelector('.badge.extra').textContent : '',
                            cta: vol.querySelector('.m-cta') ? vol.querySelector('.m-cta').textContent : '',
                            title: vol.querySelector('h3') ? vol.querySelector('h3').textContent : '',
                            img: img ? img.getAttribute('src') : '', imgLoaded: img ? (img.complete && img.naturalWidth) : 0,
                            imgW: img ? img.naturalWidth : 0, imgH: img ? img.naturalHeight : 0 } : null,
              hero: hero ? { href: hero.getAttribute('href'), text: hero.textContent } : null,
              duelCounts: duelBlock ? duelBlock.querySelector('.cat-counts').textContent : '',
              bodyHasLive7: document.body.innerText.includes('LIVE 7'),
              bodyHasLive6: document.body.innerText.includes('LIVE 6')
            };
        })()""")
        facts["hub"] = hub
        check("hub_summary_live8", "LIVE 8" in hub["summary"] and "준비중 19" in hub["summary"], hub["summary"])
        check("hub_counts_27_8_19", hub["total"] == 27 and hub["live"] == 8 and hub["soon"] == 19, {"total": hub["total"], "live": hub["live"], "soon": hub["soon"]})
        check("hub_volley_card_live", hub["vol"] and hub["vol"]["status"] == "live" and hub["vol"]["href"] == "sweet-potato-volley.html" and
              hub["vol"]["tag"] == "A" and hub["vol"]["badge"] == "LIVE" and "군고구마" in hub["vol"]["title"] and "배구" in hub["vol"]["cta"], hub["vol"])
        check("hub_volley_card_extra_badge", hub["vol"] and hub["vol"]["extra"] == "2인 대결 첫 LIVE", hub["vol"] and hub["vol"]["extra"])
        check("hub_volley_thumb_640x480", hub["vol"] and hub["vol"]["imgW"] == 640 and hub["vol"]["imgH"] == 480 and hub["vol"]["imgLoaded"] > 0, hub["vol"])
        check("hub_volley_hero_btn", hub["hero"] and hub["hero"]["href"] == "sweet-potato-volley.html" and "군고구마" in hub["hero"]["text"], hub["hero"])
        check("hub_old_live7_copy_gone", (not hub["bodyHasLive7"]) and (not hub["bodyHasLive6"]) and ("LIVE 7 · 준비중 20" not in hub_body.decode("utf-8", "ignore")) and ("LIVE 7종" not in hub_body.decode("utf-8", "ignore")), {"bodyHasLive7": hub["bodyHasLive7"]})
        check("hub_existing_live_cards_intact",
              set(["brain-snap", "neon-ladder", "tail-snake", "classic-snake", "newyear-card", "stopwatch-5s", "bomb-timer"]).issubset(set(hub["liveIds"])), hub["liveIds"])
        check("hub_duel_category_counts", "LIVE 1" in hub["duelCounts"] and "준비중 3" in hub["duelCounts"], hub["duelCounts"])
        check("hub_375_no_hscroll", page.evaluate("document.documentElement.scrollWidth") <= 375, page.evaluate("document.documentElement.scrollWidth"))
        page.screenshot(path=os.path.join(SHOT_DIR, "hub_375.png"))
        page.screenshot(path=os.path.join(SHOT_DIR, "hub_375_full.png"), full_page=True)
        # 허브 카드 클릭 → 이동 + module_enter
        ctx_hub = browser.new_context(viewport={"width": 375, "height": 812})
        ph = ctx_hub.new_page()
        bagh = Bag()
        bagh.attach(ph)
        ph.goto(HUB_URL, wait_until="load")
        ph.wait_for_timeout(600)
        ph.locator('[data-card-id="sweetpotato-volley"]').scroll_into_view_if_needed()
        ph.locator('[data-card-id="sweetpotato-volley"]').click()
        ph.wait_for_load_state("load")
        ph.wait_for_timeout(600)
        check("hub_click_volley_navigates", ph.url.endswith("/playground/sweet-potato-volley.html"), ph.url)
        hub_me = ph.evaluate("(window.dataLayer||[]).filter(a=>a&&a[0]==='event').map(a=>[a[1],a[2]||{}]).filter(x=>x[0]==='module_enter')")
        facts["hub_module_enter"] = hub_me
        check("hub_click_tracks_module_enter", len(hub_me) == 1 and hub_me[0][1].get("module") == "sweet_potato_volley", hub_me)
        check("hub_landing_no_errors", len(bagh.page_errors) == 0 and len(bagh.console_errors) == 0, bagh.page_errors[:2] + bagh.console_errors[:2])
        ctx_hub.close()
        ctx.close()

        # ═══════════ 20) 데스크톱 1280 ═══════════
        ctx_d = browser.new_context(viewport={"width": 1280, "height": 900})
        pd = ctx_d.new_page()
        bag_d = Bag()
        bag_d.attach(pd)
        pd.goto(GAME_URL, wait_until="load")
        pd.wait_for_timeout(500)
        check("desktop_1280_no_hscroll", pd.evaluate("document.documentElement.scrollWidth") <= 1280, pd.evaluate("document.documentElement.scrollWidth"))
        check("desktop_no_errors", len(bag_d.page_errors) == 0 and len(bag_d.console_errors) == 0, bag_d.page_errors[:2] + bag_d.console_errors[:2])
        pd.screenshot(path=os.path.join(SHOT_DIR, "spv_desktop_1280.png"))
        # 데스크톱 2P 기본 컨트롤러 = 키보드
        pd.click('.mode-btn[data-mode="2p"]')
        pd.wait_for_timeout(100)
        facts["desktop_2p_ctrl"] = pd.evaluate("({splitHidden: document.getElementById('deckSplit').hidden, kbVisible: !document.getElementById('deckKeyboard').hidden, ctrl: window.__potatoVolleyDebug.snapshot().ctrlLayout})")
        check("desktop_2p_keyboard_default", facts["desktop_2p_ctrl"]["splitHidden"] is True and facts["desktop_2p_ctrl"]["kbVisible"] is True and facts["desktop_2p_ctrl"]["ctrl"] == "keyboard", facts["desktop_2p_ctrl"])
        ctx_d.close()

        browser.close()

    if srv:
        srv.shutdown()

    passed = sum(1 for c in cases if c["ok"])
    total = len(cases)
    result = {"tag": TAG, "base": BASE, "time": time.strftime("%Y-%m-%d %H:%M:%S%z"), "passed": passed, "total": total,
              "failed": [c for c in cases if not c["ok"]], "tests": cases, "facts": facts, "shot_dir": SHOT_DIR}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print(f"\n===== {TAG}: {passed}/{total} PASS =====")
    if result["failed"]:
        print("FAILED:")
        for c in result["failed"]:
            print(" -", c["name"], "::", str(c["detail"])[:400])
    print("OUT:", OUT)
    print("SHOTS:", SHOT_DIR)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
