#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 Day7 「보기왕 핫팩 캐치」(playground/hotpack-catch.html) + 허브 LIVE 12 로컬·라이브 전수 검증 (Playwright)

검증 항목 (AI 팀 게시판 대화 1373~1375행 · Muse 제작본 + 제미나이 교차검토 반영)
  · 공통: JS 콘솔·페이지 에러 0 / 375·667·1280 가로 스크롤 0 / 같은 출처 4xx 0 / AdSense head·privacy 푸터·adMode=own / 100% 무제한·게스트
  · 첫 화면: 규칙 한 줄·3단계 난이도 미리보기(3칸)·시작 버튼·내 최고기록·기기 리더보드·커뮤니티 랭킹 버튼
  · 카피: 내부 메모 0('피클 배포'·'플러스원'·'배포 시') · '🌬️ 겨울 바람'·'🌟 황금 핫팩 +30점'·'(5연속 ×2 · 10연속 ×3)' · 허브 서브카피 '겨울 바람 뚫고 30초 동안 핫팩을 받아라!'
  · 난이도 3단계: 0~10초 스폰 900·낙하 140~190·얼음 15% → 10~20초 700·200~270·20% → 20~30초 520·280~370·25% (경계 10·20초)
  · 판정: 핫팩 +10·황금 +30·얼음 −15(0 미만 없음)·콤보 초기화·0.8초 동결(동결 중 캐치 불가)·콤보 ×2(5연속)·×3(10연속)·빗나간 핫팩 콤보 초기화(얼음은 유지)
  · 겨울 바람: 1.8초·첫 6~9초·이후 6~9초 간격·정규화 x 초당 0.10 이동·x 클램프 0.03~0.97·바구니 클램프 0.05~0.95
  · 드래그: pointerdown dragging=true + setPointerCapture(move는 dragging 기준·buttons 무관)·pointerup/cancel 해제·바구니 시작 위치 중앙(left:50%)
  · 등급 4단계: 250/450/700 경계(🏌️ 워밍업 단계 / ⛳ 보기왕 수제자 / 🔥 핫팩 마스터 / 👑 겨울 라운딩 지배자)
  · 30초 완주: 결과 화면·1080×1350 PNG 카드·NEW BEST·요약 4칸·다시 도전 리셋·중도 종료
  · 기록: pg_records_v1.games.hotpack_catch(best·bestScore·last·plays·bestCombo·history) Math.max 병합 · pg_board_hotpack_catch TOP5 · KST 날짜 · 새로고침 유지
  · 커뮤니티 랭킹: PlaygroundAuth BOARDS.hotpack_catch 등록·리더보드 모달 로드·reportResult guest 응답
  · 허브: LIVE 12 · 준비중 17(총 29) · 아케이드 LIVE 3/6 · hotpack-catch 카드·썸네일 640×480 · 랭킹 버튼 · 내 최고기록 행 · 진입 module_enter
  · 소개·sitemap 링크 / firestore.rules · 동결: 기존 LIVE 11종·공용 자산·privacy·ads.txt sha256 불변

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_hotpack_catch.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_hotpack_catch.py
"""
import base64
import functools
import hashlib
import http.server
import io
import json
import os
import socketserver
import sys
import threading
import time
import urllib.request

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
TAG = os.environ.get("PG_TAG") or ("live" if os.environ.get("PG_BASE_URL") else "local")
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-hotpack-catch-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-hotpack-catch-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8798)
BASE_URL = os.environ.get("PG_BASE_URL")
if BASE_URL:
    BASE = BASE_URL if BASE_URL.endswith("/") else BASE_URL + "/"
else:
    BASE = f"http://127.0.0.1:{PORT}/playground/"

GAME_URL = BASE + "hotpack-catch.html"
HUB_URL = BASE
SITE_BASE = BASE.replace("/playground/", "/")
PRIVACY_URL = SITE_BASE + "privacy.html"
SITEMAP_URL = SITE_BASE + "sitemap.xml"
ABOUT_URL = BASE + "about.html"

D = "window.__hotpackDebug"
LD = os.environ.get("LD_LIBRARY_PATH")

BAD_COPY = ["피클", "플러스원", "배포 시", "잭팟", "환전", "도박", "현금 보상", "티켓이 부족"]
REQ_COPY = ["무료 오락용", "유료 결제 없음", "현금/상품/경품 없음", "개인정보 직접 수집 없음"]

# 2026-12-28 Day6 배포 시점 sha256 — Day7에서 무변경이어야 하는 파일(기존 LIVE 11종 + 공용 + privacy/ads)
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
    "playground/bungeoppang-flip.html": "1e0d510840237b13751baa4a7c105c2f43cd5a96d949eeccecf388f25e4c627a",
    "playground/swing-memory.html": "30cc5ccae99c8d7860753cac5a9691161d7dcaf0883c6ee80e1a84c4de77eea3",
    "playground/putting-distance.html": "5d9ac24a2d59755e3b3dbe690bede161e8ab7ed17e6c0b80da54a48c74e85695",
    "playground/assets/playground-shared.js": "891e63aecc3ece89de1ad51e24ba23b29c066583d99376be5c4cdfcd93ee829c",
    "playground/assets/playground-shared.css": "71e6b4ce1d7e5d7a364b4b122e329c9c25d57b7436f8034d0eb344711fc0528d",
    "playground/contact.html": "89b7ff5a4e13094223a3be06101eae4b925b8ae38d4bade32cbe60cc15f0b684",
    "ads.txt": "ac32bf4700f49de613b7e41c4228c59f0502d26e882b0b82bd6e286b3c707ba1",
    "privacy.html": "d32e9f1708ec56a39fb2145424dab6573d5acfbc57d9343dec0661a26403ec43",
}

RESULTS = []
FACTS = {}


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
    req = urllib.request.Request(url, headers={"User-Agent": "playground-verify/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


def check(name, ok, detail=None):
    RESULTS.append({"name": name, "ok": bool(ok), "detail": detail})
    if not ok:
        print(f"  FAIL {name}: {str(detail)[:300]}")


def js(pg, expr):
    return pg.evaluate(expr)


class Bag:
    def __init__(self):
        self.console_errors = []
        self.page_errors = []
        self.bad_responses = []

    def attach(self, pg):
        pg.on("pageerror", lambda e: self.page_errors.append(str(e)))
        pg.on("console", lambda m: self.console_errors.append(m.text) if m.type == "error" else None)
        pg.on("response", lambda r: self.bad_responses.append(f"{r.status} {r.url}") if (r.status >= 400 and r.url.startswith(BASE.rsplit("/playground", 1)[0])) else None)


def shot(pg, name, full=False):
    p = os.path.join(SHOT_DIR, name)
    pg.screenshot(path=p, full_page=full)
    return p


def snap(pg):
    return js(pg, f"{D}.snapshot()")


def catch_item(pg, typ, x=0.5, H=None, advance_ms=30):
    """manual 모드: 바구니 위치 x에 아이템을 캐치 존에 직접 배치하고 advance."""
    if H is None:
        H = snap(pg)["fieldH"]
    pg.evaluate(f"{D}.spawnAt('{typ}', {x}, {H - 46 - 10}, 300)")
    return pg.evaluate(f"{D}.advance({advance_ms})")


def main():
    t0 = time.time()
    srv = None
    if not BASE_URL:
        srv = serve_local()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)

            # ══════════════ 1) 375×812: 로비·시작·화면 기본 ══════════════
            ctx = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            pg = ctx.new_page(); bag = Bag(); bag.attach(pg)
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(700)
            facts = FACTS
            facts["title"] = pg.title()
            check("page_title", "보기왕 핫팩 캐치" in facts["title"] and "놀이터" in facts["title"], facts["title"])
            check("debug_api", js(pg, f"!!{D}") is True)
            lob = js(pg, """(() => {
              const vis = el => !!el && !el.hidden && el.offsetParent !== null;
              const pp = [...document.querySelectorAll('#phasePreview .pp-item')];
              return {
                title: document.getElementById('hpTitle')?.innerText,
                rule: document.querySelector('.rule-one')?.innerText,
                start: vis(document.getElementById('startBtn')),
                preview: pp.length,
                ppText: pp.map(e => e.innerText.replace(/\\s+/g, ' ')),
                bestBoard: !!document.getElementById('bestBoard'),
                bestGrid: !!document.getElementById('bestGrid'),
                boardOl: !!document.getElementById('board'),
                rankBtn: !!document.getElementById('openRankBtn'),
                authPanel: !!document.querySelector('[data-pg-auth-panel]'),
                authTop: !!document.querySelector('[data-pg-auth-top]'),
                hubLink: document.querySelector('.pg-top .nav-link')?.getAttribute('href'),
                brandHref: document.querySelector('.pg-brand')?.getAttribute('href'),
                unlimited: document.body.innerText.includes('100% 무제한 플레이'),
                adsense: !!document.querySelector('script[src*="pagead2.googlesyndication.com"]'),
                privacy: !!document.querySelector('.pg-foot a[href*="privacy.html"]'),
                adMode: document.body.getAttribute('data-ad-mode'),
                scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
                canvas: document.querySelectorAll('canvas').length,
                authScript: !!document.querySelector('script[src*="playground-auth.js"]'),
                sharedScript: !!document.querySelector('script[src*="playground-shared.js"]'),
                sharedCss: !!document.querySelector('link[href*="playground-shared.css"]'),
                bodyText: document.body.innerText
              };
            })()""")
            facts["lobby"] = {k: v for k, v in lob.items() if k != "bodyText"}
            check("lobby_title", "보기왕" in (lob["title"] or "") and "핫팩 캐치" in (lob["title"] or ""), lob["title"])
            check("lobby_rule_one_subcopy", "겨울 바람 뚫고 30초 동안 핫팩을 받아라" in (lob["rule"] or ""), lob["rule"])
            check("lobby_start_btn", lob["start"] is True)
            check("lobby_preview_3phases", lob["preview"] == 3 and all(x in " ".join(lob["ppText"]) for x in ["0~10초", "10~20초", "20~30초", "0.52초", "280~370"]), lob["ppText"])
            check("lobby_best_rank_auth", lob["bestBoard"] and lob["bestGrid"] and lob["boardOl"] and lob["rankBtn"] and lob["authPanel"] and lob["authTop"], None)
            check("lobby_shared_assets", lob["sharedCss"] and lob["sharedScript"] and lob["authScript"], [lob["sharedCss"], lob["sharedScript"], lob["authScript"]])
            check("lobby_hub_links", lob["hubLink"] == "./" and lob["brandHref"] == "./", [lob["hubLink"], lob["brandHref"]])
            check("lobby_unlimited_copy", lob["unlimited"] is True)
            check("adsense_head_snippet", lob["adsense"] is True and lob["adMode"] == "own", [lob["adsense"], lob["adMode"]])
            check("privacy_footer_link", lob["privacy"] is True)
            check("lobby_375_no_hscroll", lob["scrollW"] <= lob["innerW"] + 1, [lob["scrollW"], lob["innerW"]])
            for copy in REQ_COPY:
                check(f"lobby_req_copy_{copy[:6]}", copy in lob["bodyText"], copy)
            for bad in BAD_COPY:
                check(f"lobby_no_bad_copy_{bad[:4]}", bad not in lob["bodyText"], bad)
            # Muse·제미나이 카피 유지
            check("copy_winter_wind", "🌬️ 겨울 바람" in lob["bodyText"] and "5연속 ×2 · 10연속 ×3" in lob["bodyText"], None)
            check("copy_gold_hotpack", "🌟 황금 핫팩 +30점" in lob["bodyText"], None)
            check("copy_no_internal_note", "피클 배포 시" not in lob["bodyText"] and "공통 모듈 연결" not in lob["bodyText"], None)
            check("copy_ice_rule", "−15점" in lob["bodyText"] and "0.8초" in lob["bodyText"] and "콤보 초기화" in lob["bodyText"], None)
            check("lobby_auth_state_signed_out", js(pg, "document.querySelector('[data-pg-auth-panel]')?.getAttribute('data-pg-auth-state')") == "signed-out", None)
            check("lobby_errors_0", len(bag.console_errors) == 0 and len(bag.page_errors) == 0, [bag.console_errors[:3], bag.page_errors[:3]])
            shot(pg, "lobby_375.png", full=True)

            # ══════════════ 2) 375×667 플레이 화면 한 화면·레이아웃 ══════════════
            ctx2 = browser.new_context(viewport={"width": 375, "height": 667}, has_touch=True)
            p2 = ctx2.new_page(); bag2 = Bag(); bag2.attach(p2)
            p2.goto(GAME_URL, wait_until="load"); p2.wait_for_timeout(600)
            p2.click("#startBtn"); p2.wait_for_timeout(350)
            lay = js(p2, """(() => {
              const f = document.getElementById('field'); const r = f.getBoundingClientRect();
              const b = document.getElementById('btn').getBoundingClientRect();
              const bk = document.getElementById('basket').getBoundingClientRect();
              const vw = innerWidth, vh = innerHeight;
              const s = window.__hotpackDebug.snapshot();
              return { cls: document.body.className, vw, vh, scrollW: document.documentElement.scrollWidth, scrollH: document.documentElement.scrollHeight,
                fieldH: Math.round(r.height), fieldW: Math.round(r.width), fieldTop: Math.round(r.top), fieldBottom: Math.round(r.bottom),
                btnBottom: Math.round(b.bottom), btnVisible: b.top >= 0 && b.bottom <= vh + 1,
                basketCenter: Math.round(bk.left + bk.width / 2), fieldCenter: Math.round(r.left + r.width / 2),
                basketLeft: s.basketLeft, fieldH2: s.fieldH, mode: s.mode, gameHidden: s.gameHidden, lobbyHidden: s.lobbyHidden,
                topHidden: getComputedStyle(document.querySelector('.pg-top')).display === 'none',
                footHidden: getComputedStyle(document.querySelector('.pg-foot')).display === 'none' };
            })()""")
            facts["layout_375x667"] = lay
            check("play_375x667_no_scroll", lay["scrollW"] <= lay["vw"] + 1 and lay["scrollH"] <= lay["vh"] + 1, [lay["scrollW"], lay["scrollH"]])
            check("play_375x667_field_440", 436 <= lay["fieldH2"] <= 444 and abs(lay["fieldH"] - lay["fieldH2"]) <= 2, [lay["fieldH"], lay["fieldH2"]])
            check("play_375x667_btn_in_view", lay["btnVisible"] is True, [lay["btnBottom"], lay["vh"]])
            check("play_375x667_basket_centered", abs(lay["basketCenter"] - lay["fieldCenter"]) <= 2 and abs(float(lay["basketLeft"].replace("px", "")) - lay["fieldW"] / 2) <= 1.5, [lay["basketCenter"], lay["fieldCenter"], lay["basketLeft"]])
            check("play_375x667_chrome_hidden", lay["topHidden"] and lay["footHidden"] and lay["gameHidden"] is False and lay["lobbyHidden"] is True, lay["cls"])
            shot(p2, "play_375x667.png")
            check("play_375x667_errors_0", len(bag2.console_errors) == 0 and len(bag2.page_errors) == 0, [bag2.console_errors[:2], bag2.page_errors[:2]])
            ctx2.close()

            # ══════════════ 3) 상수·난이도·등급 (manual) ══════════════
            pg.evaluate(f"{D}.setManual(true)")
            pg.evaluate(f"{D}.setAuto({{spawn:false, wind:false}})")
            s0 = js(pg, f"{D}.startGame()")
            check("start_enters_playing", s0["mode"] == "playing" and s0["lobbyHidden"] and not s0["gameHidden"] and s0["btnText"] == "플레이 중…" and s0["btnDisabled"] is True, {k: s0[k] for k in ["mode", "btnText", "btnDisabled"]})
            check("start_hud_texts", s0["time"] == "⏱ 30.0초" and s0["scoreText"] == "점수 0" and s0["comboText"] == "콤보 ×1" and s0["msg"] == "핫팩을 받아라!", [s0["time"], s0["scoreText"], s0["comboText"], s0["msg"]])
            check("start_basket_centered", abs(s0["bx"] - 0.5) < 1e-9 and abs(float(s0["basketLeft"].replace("px", "")) - s0["fieldW"] / 2) <= 1.5, [s0["bx"], s0["basketLeft"], s0["fieldW"]])
            check("start_basket_opacity_1", s0["basketOpacity"] == "1" and s0["frozen"] is False, [s0["basketOpacity"], s0["frozen"]])

            consts = js(pg, f"{D}.constants")
            facts["constants"] = consts
            check("const_duration_30", consts["DURATION"] == 30, consts["DURATION"])
            check("const_phases_exact", consts["PHASES"] == [
                {"until": 10, "spawn": 900, "vMin": 140, "vMax": 190, "ice": 0.15},
                {"until": 20, "spawn": 700, "vMin": 200, "vMax": 270, "ice": 0.20},
                {"until": 30, "spawn": 520, "vMin": 280, "vMax": 370, "ice": 0.25}], consts["PHASES"])
            check("const_scoring", consts["HOT_SCORE"] == 10 and consts["GOLD_SCORE"] == 30 and consts["GOLD_CHANCE"] == 0.08 and consts["ICE_PENALTY"] == 15 and consts["ICE_FREEZE_MS"] == 800, [consts["HOT_SCORE"], consts["GOLD_SCORE"], consts["GOLD_CHANCE"], consts["ICE_PENALTY"], consts["ICE_FREEZE_MS"]])
            check("const_catch_geometry", consts["CATCH_HALF"] == 0.11 and consts["CATCH_TOP"] == 18 and consts["CATCH_BOTTOM"] == 26 and consts["BASKET_Y_FROM_BOTTOM"] == 46 and consts["SPAWN_Y"] == -30, [consts["CATCH_HALF"], consts["CATCH_TOP"], consts["CATCH_BOTTOM"], consts["BASKET_Y_FROM_BOTTOM"]])
            check("const_wind", consts["WIND_MS"] == 1800 and consts["WIND_FIRST_MIN"] == 6000 and consts["WIND_FIRST_RANGE"] == 3000 and consts["WIND_GAP_MIN"] == 6000 and consts["WIND_GAP_RANGE"] == 3000 and consts["WIND_PUSH"] == 0.10, [consts["WIND_MS"], consts["WIND_FIRST_MIN"], consts["WIND_GAP_MIN"], consts["WIND_PUSH"]])
            check("const_clamps", consts["ITEM_X_MIN"] == 0.03 and consts["ITEM_X_MAX"] == 0.97 and consts["BASKET_X_MIN"] == 0.05 and consts["BASKET_X_MAX"] == 0.95, None)
            grades = consts["GRADES"]
            check("const_grades_4", len(grades) == 4 and [g["min"] for g in grades] == [0, 250, 450, 700] and [g["name"] for g in grades] == ["워밍업 단계", "보기왕 수제자", "핫팩 마스터", "겨울 라운딩 지배자"] and [g["emoji"] for g in grades] == ["🏌️", "⛳", "🔥", "👑"], [(g["min"], g["emoji"], g["name"]) for g in grades])

            # phase 경계
            pf = [(t, js(pg, f"{D}.phaseFor({t})")) for t in [0, 9.99, 10, 19.99, 20, 29.99]]
            facts["phase_boundaries"] = pf
            check("phase_boundary_10s", pf[1][1]["spawn"] == 900 and pf[1][1]["ice"] == 0.15 and pf[2][1]["spawn"] == 700 and pf[2][1]["ice"] == 0.20, [pf[1], pf[2]])
            check("phase_boundary_20s", pf[3][1]["spawn"] == 700 and pf[4][1]["spawn"] == 520 and pf[4][1]["ice"] == 0.25 and pf[5][1]["vMax"] == 370, [pf[3], pf[4]])
            # typeFor 임계값 (얼음 경계·황금 8% 경계)
            tf = {}
            for label, t, r in [("p1_ice_in", 5, 0.149), ("p1_gold_at_15", 5, 0.15), ("p1_gold_in", 5, 0.229), ("p1_hot_at_23", 5, 0.23),
                                ("p2_ice_in", 15, 0.199), ("p2_gold_in", 15, 0.279), ("p2_hot_at_28", 15, 0.28),
                                ("p3_ice_in", 25, 0.249), ("p3_gold_in", 25, 0.329), ("p3_hot_at_33", 25, 0.33)]:
                tf[label] = js(pg, f"{D}.typeFor({t}, {r})")
            facts["type_thresholds"] = tf
            check("type_thresholds_p1", tf["p1_ice_in"] == "ice" and tf["p1_gold_at_15"] == "gold" and tf["p1_gold_in"] == "gold" and tf["p1_hot_at_23"] == "hot", tf)
            check("type_thresholds_p2", tf["p2_ice_in"] == "ice" and tf["p2_gold_in"] == "gold" and tf["p2_hot_at_28"] == "hot", tf)
            check("type_thresholds_p3", tf["p3_ice_in"] == "ice" and tf["p3_gold_in"] == "gold" and tf["p3_hot_at_33"] == "hot", tf)
            # multFor
            mf = {c: js(pg, f"{D}.multFor({c})") for c in [0, 1, 4, 5, 9, 10, 25]}
            facts["mult"] = mf
            check("combo_mult_table", mf == {0: 1, 1: 1, 4: 1, 5: 2, 9: 2, 10: 3, 25: 3}, mf)
            # gradeFor 경계
            gf = {n: js(pg, f"{D}.gradeFor({n})")["name"] for n in [0, 249, 250, 449, 450, 699, 700, 1500]}
            facts["grade_boundaries"] = gf
            check("grade_boundaries", gf == {0: "워밍업 단계", 249: "워밍업 단계", 250: "보기왕 수제자", 449: "보기왕 수제자", 450: "핫팩 마스터", 699: "핫팩 마스터", 700: "겨울 라운딩 지배자", 1500: "겨울 라운딩 지배자"}, gf)

            # ══════════════ 4) 캐치·콤보·얼음·동결·미스 실측 ══════════════
            H = snap(pg)["fieldH"]
            s = catch_item(pg, "hot", H=H)
            check("catch_hot_10", s["score"] == 10 and s["combo"] == 1 and s["catches"] == 1 and s["msg"] == "🔥 캐치!" and s["scoreText"] == "점수 10" and s["comboText"] == "콤보 ×1 (1연속)", [s["score"], s["combo"], s["msg"], s["scoreText"], s["comboText"]])
            s = catch_item(pg, "gold", H=H)
            check("catch_gold_30", s["score"] == 40 and s["combo"] == 2 and s["golds"] == 1 and s["catches"] == 1 and s["msg"] == "🌟 황금 핫팩!", [s["score"], s["combo"], s["golds"], s["msg"]])
            s = catch_item(pg, "hot", H=H)  # combo 3 +10
            s = catch_item(pg, "hot", H=H)  # combo 4 +10
            s = catch_item(pg, "hot", H=H)  # combo 5 → ×2 +20
            check("combo_x2_at_5", s["score"] == 80 and s["combo"] == 5 and s["comboText"] == "콤보 ×2 (5연속)", [s["score"], s["combo"], s["comboText"]])
            s = catch_item(pg, "gold", H=H)  # combo 6 ×2 gold +60
            check("gold_x2_at_6", s["score"] == 140 and s["golds"] == 2, [s["score"], s["golds"]])
            # combo 7,8,9 (×2 +20 each) → 200
            for _ in range(3):
                s = catch_item(pg, "hot", H=H)
            check("combo_9_still_x2", s["combo"] == 9 and s["score"] == 200 and s["comboText"] == "콤보 ×2 (9연속)", [s["combo"], s["score"], s["comboText"]])
            s = catch_item(pg, "hot", H=H)  # combo 10 → ×3 +30
            check("combo_x3_at_10", s["score"] == 230 and s["combo"] == 10 and s["comboText"] == "콤보 ×3 (10연속)", [s["score"], s["combo"], s["comboText"]])
            s = catch_item(pg, "gold", H=H)  # combo 11 ×3 gold +90
            check("gold_x3_at_11", s["score"] == 320 and s["combo"] == 11 and s["maxCombo"] == 11, [s["score"], s["combo"], s["maxCombo"]])
            # 얼음: −15 · 콤보 초기화 · 0.8초 동결
            before = s["score"]
            s = catch_item(pg, "ice", H=H, advance_ms=10)
            facts["ice"] = {"before": before, "after": s["score"], "combo": s["combo"], "frozen": s["frozen"], "opacity": s["basketOpacity"], "msg": s["msg"]}
            check("ice_minus15_combo_reset", s["score"] == before - 15 and s["combo"] == 0 and s["ices"] == 1 and s["msg"] == "🧊 얼음! 바구니가 얼었어요" and s["comboText"] == "콤보 ×1", [s["score"], s["combo"], s["ices"], s["msg"]])
            check("ice_freeze_visual", s["frozen"] is True and s["basketOpacity"] == "0.4" and "frozen" in s["basketClass"], [s["frozen"], s["basketOpacity"], s["basketClass"]])
            fz_until = s["frozenUntil"]; fz_clock = s["clock"]
            check("ice_freeze_800ms_value", fz_until - fz_clock == 800, [fz_clock, fz_until])
            # 동결 중 핫팩은 잡히지 않음
            pg.evaluate(f"{D}.spawnAt('hot', 0.5, {H - 46 - 10}, 0)")
            s = pg.evaluate(f"{D}.advance(400)")
            check("frozen_blocks_catch_400", s["frozen"] is True and s["score"] == before - 15 and s["combo"] == 0 and s["itemCount"] == 1, [s["score"], s["combo"], s["itemCount"], s["frozen"]])
            s = pg.evaluate(f"{D}.advance(390)")
            check("frozen_still_at_790", s["frozen"] is True and s["itemCount"] == 1 and s["score"] == before - 15, [s["clock"] - fz_clock, s["itemCount"], s["score"]])
            s = pg.evaluate(f"{D}.advance(10)")
            check("freeze_ends_at_800_and_catches", s["frozen"] is False and s["itemCount"] == 0 and s["combo"] == 1 and s["score"] == before - 15 + 10 and s["basketOpacity"] == "1", [s["clock"] - fz_clock, s["itemCount"], s["combo"], s["score"], s["basketOpacity"]])
            # 점수 0 미만 없음
            s = pg.evaluate(f"{D}.advance(100)")
            js(pg, f"{D}.clearItems()")
            # 빗나간 핫팩 → 콤보 초기화
            pg.evaluate(f"{D}.spawnAt('hot', 0.05, {H - 70}, 600)")
            s = pg.evaluate(f"{D}.advance(300)")
            check("miss_hot_resets_combo", s["combo"] == 0 and s["missed"] == 1 and s["itemCount"] == 0, [s["combo"], s["missed"], s["itemCount"]])
            # 빗나간 얼음은 콤보 유지
            s = catch_item(pg, "hot", H=H)  # combo 1
            before = s["combo"]
            pg.evaluate(f"{D}.spawnAt('ice', 0.05, {H - 70}, 600)")
            s = pg.evaluate(f"{D}.advance(300)")
            check("miss_ice_keeps_combo", s["combo"] == before and s["missed"] == 1 and s["itemCount"] == 0, [s["combo"], s["missed"]])
            # 바구니 좌우 밖 아이템은 안 잡힘 (0.11 경계)
            js(pg, f"{D}.setBasket(0.5)"); js(pg, f"{D}.clearItems()")
            c_before = snap(pg)["catches"]
            pg.evaluate(f"{D}.spawnAt('hot', 0.63, {H - 46 - 10}, 300)")
            s = pg.evaluate(f"{D}.advance(30)")
            check("catch_half_011_outside", s["itemCount"] == 1 and s["catches"] == c_before, [s["itemCount"], s["catches"], c_before])
            js(pg, f"{D}.clearItems()")
            pg.evaluate(f"{D}.spawnAt('hot', 0.60, {H - 46 - 10}, 300)")
            s = pg.evaluate(f"{D}.advance(30)")
            check("catch_half_011_inside", s["itemCount"] == 0 and s["catches"] == c_before + 1, [s["itemCount"], s["catches"], c_before])
            # 얼음 −15는 0 미만으로 내려가지 않음 (새 판에서 확인)
            s = js(pg, f"{D}.toLobby()")
            js(pg, f"{D}.startGame()"); js(pg, f"{D}.setAuto({{spawn:false, wind:false}})")
            s = catch_item(pg, "ice", H=H)
            check("ice_score_floor_zero", s["score"] == 0 and s["ices"] == 1 and s["combo"] == 0, [s["score"], s["ices"]])
            pg.evaluate(f"{D}.advance(900)")  # 동결 해제
            # 바구니 클램프
            cl = [js(pg, f"{D}.setBasket({v})") for v in [-1, 0, 0.04, 0.5, 0.96, 1, 5]]
            check("basket_clamp_005_095", cl == [0.05, 0.05, 0.05, 0.5, 0.95, 0.95, 0.95], cl)

            # ══════════════ 5) 겨울 바람 실측 ══════════════
            js(pg, f"{D}.toLobby()"); js(pg, f"{D}.startGame()"); js(pg, f"{D}.setAuto({{spawn:false, wind:false}})")
            js(pg, f"{D}.setBasket(0.1)"); js(pg, f"{D}.clearItems()")
            s = js(pg, f"{D}.setWind(1, 1000)")
            check("wind_indicator_right", s["windText"] == "🌬️ 겨울 바람! →" and s["windActive"] is True, s["windText"])
            pg.evaluate(f"{D}.spawnAt('hot', 0.5, 200, 0)")
            s = pg.evaluate(f"{D}.advance(500)")
            it = js(pg, f"{D}.getItems()")
            facts["wind_push_right_500ms"] = it
            check("wind_push_010_per_s_right", it and 0.545 <= it[0]["x"] <= 0.555, it)
            s = pg.evaluate(f"{D}.advance(490)")
            check("wind_still_active_990", s["windActive"] is True and s["windText"] == "🌬️ 겨울 바람! →", [s["windActive"], s["windText"]])
            s = pg.evaluate(f"{D}.advance(20)")
            check("wind_ends_after_1800ms", s["windActive"] is False and s["windText"] == "", [s["windActive"], s["windText"], s["windUntil"] - s["clock"]])
            it = js(pg, f"{D}.getItems()")
            facts["wind_push_total"] = it
            check("wind_push_total_about_0099", it and 0.595 <= it[0]["x"] <= 0.603, it)
            # 왼쪽 바람 + x 클램프
            js(pg, f"{D}.clearItems()")
            js(pg, f"{D}.setWind(-1, 500)")
            s = snap(pg)
            check("wind_indicator_left", s["windText"] == "🌬️ ← 겨울 바람!", s["windText"])
            pg.evaluate(f"{D}.spawnAt('hot', 0.5, 200, 0)")
            s = pg.evaluate(f"{D}.advance(500)")
            it = js(pg, f"{D}.getItems()")
            check("wind_push_left", it and 0.445 <= it[0]["x"] <= 0.455, it)
            js(pg, f"{D}.clearItems()")
            js(pg, f"{D}.setWind(1, 500)")
            pg.evaluate(f"{D}.spawnAt('hot', 0.96, 200, 0)")
            s = pg.evaluate(f"{D}.advance(500)")
            it = js(pg, f"{D}.getItems()")
            check("item_x_clamp_097", it and abs(it[0]["x"] - 0.97) < 1e-9, it)
            # 자연 바람: 첫 돌풍 6~9초
            js(pg, f"{D}.toLobby()"); js(pg, f"{D}.startGame()"); js(pg, f"{D}.setAuto({{spawn:false, wind:true}})")
            s = pg.evaluate(f"{D}.advance(5900)")
            check("wind_not_before_6s", s["windEvents"] == 0, [s["windEvents"], s["clock"]])
            s = pg.evaluate(f"{D}.advance(3200)")
            check("first_wind_between_6_9s", s["windEvents"] == 1 and s["windUntil"] - (s["clock"] if s["windActive"] else 0) >= 0, [s["windEvents"], s["windUntil"], s["clock"]])
            # 자연 스폰: 시작 직후 첫 아이템
            js(pg, f"{D}.toLobby()"); js(pg, f"{D}.startGame()"); js(pg, f"{D}.setAuto({{spawn:true, wind:false}})")
            s = pg.evaluate(f"{D}.advance(50)")
            check("spawn_first_item_immediately", s["itemCount"] == 1, s["itemCount"])
            # 페이즈1 스폰 간격 900ms: 추가 스폰은 900ms 후
            s = pg.evaluate(f"{D}.advance(800)")  # 850ms total
            check("spawn_interval_phase1_900", s["itemCount"] == 1, [s["clock"], s["itemCount"]])
            s = pg.evaluate(f"{D}.advance(60)")   # 910ms
            check("spawn_second_at_900", s["itemCount"] == 2, [s["clock"], s["itemCount"]])

            # ══════════════ 6) 30초 완주 · 등급 · 기록 · 결과 카드 ══════════════
            js(pg, f"{D}.resetRecords()")
            js(pg, f"{D}.toLobby()")
            js(pg, f"{D}.setManual(true)"); js(pg, f"{D}.setAuto({{spawn:false, wind:false}})")
            s = js(pg, f"{D}.startGame()")
            # 계획: 핫팩 4(+10×4=40) → 5번째 ×2 +20 = 60 → gold 콤보6 ×2 +60 = 120 → hot 7,8,9 ×2 +60 = 180
            #       → hot 10번째 ×3 +30 = 210 → gold 11번째 ×3 +90 = 300 (⛳ 보기왕 수제자)
            for i in range(4):
                s = catch_item(pg, "hot", H=H)
            s = catch_item(pg, "hot", H=H)       # combo 5
            s = catch_item(pg, "gold", H=H)      # combo 6
            for i in range(3):
                s = catch_item(pg, "hot", H=H)   # combo 7,8,9
            s = catch_item(pg, "hot", H=H)       # combo 10
            s = catch_item(pg, "gold", H=H)      # combo 11
            facts["planned_round_score"] = {"score": s["score"], "combo": s["combo"], "catches": s["catches"], "golds": s["golds"], "clock": s["clock"]}
            check("planned_round_300", s["score"] == 300 and s["combo"] == 11 and s["catches"] == 9 and s["golds"] == 2, [s["score"], s["combo"], s["catches"], s["golds"]])
            remain = max(0, 30000 - s["clock"])
            s = pg.evaluate(f"{D}.advance({remain})")
            facts["finish"] = {k: s[k] for k in ["mode", "score", "finished", "msg", "resultHidden", "gameHidden", "lobbyHidden", "bestText", "bestChip"]}
            check("finish_at_30s", s["mode"] == "over" and s["finished"] is True and s["resultHidden"] is False and s["gameHidden"] is True and s["lobbyHidden"] is True, [s["mode"], s["finished"], s["resultHidden"]])
            check("finish_time_zero", s["time"] == "⏱ 0.0초", s["time"])
            r = s["result"]
            check("result_grade_300", r and r["score"] == 300 and r["grade"] == "보기왕 수제자" and r["gradeEmoji"] == "⛳" and r["newBest"] is True and r["bestScore"] == 300 and r["prevBest"] == 0, r)
            check("result_msg_new_best", s["msg"] == "🎉 신기록! 300점 — ⛳ 보기왕 수제자", s["msg"])
            check("finish_holds_after_8s", pg.evaluate(f"{D}.advance(8000)")["score"] == 300 and snap(pg)["result"]["score"] == 300, None)
            rec = s["records"]
            facts["records_after_1"] = rec
            check("records_saved_300", rec and rec["bestScore"] == 300 and rec["best"] == 300 and rec["lastScore"] == 300 and rec["last"] == 300 and rec["plays"] == 1 and rec["bestCombo"] == 11 and rec["bestCatches"] == 9 and rec["grade"] == "보기왕 수제자" and len(rec["history"]) == 1 and rec["history"][0]["score"] == 300, rec)
            db = s["deviceBoard"]
            check("device_board_saved_kst", len(db) == 1 and db[0]["score"] == 300 and len(db[0]["date"]) == 10 and db[0]["date"] == js(pg, f"{D}.kstDate()"), db)
            check("best_chip_updated", s["bestChip"] == "🏆 MY BEST 300점" and "최고 300점" in s["bestText"], [s["bestChip"], s["bestText"]])
            # 결과 화면 UI
            res_ui = js(pg, """(() => {
              return { grade: document.getElementById('resGrade').textContent, score: document.getElementById('resScore').textContent,
                ribbonHidden: document.getElementById('bestRibbon').hidden, ribbon: document.getElementById('bestRibbon').textContent,
                note: document.getElementById('resNote').textContent,
                catches: document.getElementById('resCatches').textContent, golds: document.getElementById('resGolds').textContent,
                combo: document.getElementById('resBestCombo').textContent, best: document.getElementById('resBestScore').textContent,
                canvasW: document.getElementById('resultCanvas').width, canvasH: document.getElementById('resultCanvas').height,
                authResultSlot: !!document.querySelector('[data-pg-auth-result]') };
            })()""")
            facts["result_ui"] = res_ui
            check("result_ui_values", res_ui["grade"] == "⛳ 보기왕 수제자" and res_ui["score"].startswith("300") and res_ui["ribbonHidden"] is False and "NEW BEST" in res_ui["ribbon"] and res_ui["catches"] == "9개" and res_ui["golds"] == "2개" and res_ui["combo"] == "11연속" and res_ui["best"] == "300점" and res_ui["canvasW"] == 1080 and res_ui["canvasH"] == 1350, res_ui)
            check("result_note_text", "핫팩 받는 감각이 살아났어요!" in res_ui["note"] and "잡은 핫팩 9개(황금 2개)" in res_ui["note"] and "최고 콤보 11연속" in res_ui["note"] and "이전 0점" in res_ui["note"], res_ui["note"])
            pg.wait_for_timeout(200)
            shot(pg, "result_375.png", full=True)
            data_url = js(pg, f"{D}.resultCardDataURL()")
            card_bytes = base64.b64decode(data_url.split(",", 1)[1])
            open(os.path.join(SHOT_DIR, "result_card_1080x1350.png"), "wb").write(card_bytes)
            im = Image.open(io.BytesIO(card_bytes))
            check("result_card_1080x1350_png", im.size == (1080, 1350) and len(card_bytes) > 30000 and data_url.startswith("data:image/png;base64,"), [im.size, len(card_bytes)])

            # 다시 도전 → 리셋 확인
            s = js(pg, f"{D}.retry()")
            check("retry_resets_round", s["mode"] == "playing" and s["score"] == 0 and s["combo"] == 0 and s["time"] == "⏱ 30.0초" and s["finished"] is False and s["itemCount"] == 0 and s["btnText"] == "플레이 중…" and s["msg"] == "핫팩을 받아라!", [s["mode"], s["score"], s["time"], s["msg"]])
            check("retry_keeps_best", s["bestChip"] == "🏆 MY BEST 300점" and s["records"]["bestScore"] == 300, s["bestChip"])
            # 2판째 낮은 점수 40 → Math.max 유지
            s = catch_item(pg, "hot", H=H); s = catch_item(pg, "hot", H=H); s = catch_item(pg, "hot", H=H)
            s = catch_item(pg, "gold", H=H)  # combo 4: +30 → 40+30=70? 계산: hot×3=30, gold@4 ×1=30 → 60
            facts["round2_score"] = s["score"]
            s = pg.evaluate(f"{D}.advance({max(0, 30000 - s['clock'])})")
            rec2 = s["records"]
            facts["records_after_2"] = rec2
            check("round2_score_60", s["score"] == 60 and rec2["plays"] == 2, [s["score"], rec2["plays"]])
            check("round2_mathmax_kept", s["result"]["newBest"] is False and s["result"]["bestScore"] == 300 and s["result"]["prevBest"] == 300 and rec2["bestScore"] == 300 and rec2["best"] == 300 and rec2["lastScore"] == 60 and rec2["plays"] == 2 and len(rec2["history"]) == 2 and rec2["history"][0]["score"] == 300 and rec2["history"][1]["score"] == 60, [s["result"]["newBest"], rec2["bestScore"], rec2["lastScore"], rec2["plays"], len(rec2["history"])])
            db2 = s["deviceBoard"]
            check("device_board_top5_sorted", len(db2) == 2 and db2[0]["score"] == 300 and db2[1]["score"] == 60, db2)
            check("ribbon_hidden_on_non_best", js(pg, "document.getElementById('bestRibbon').hidden") is True, None)

            # 중도 종료(giveUp): aborted true, 기록 저장
            s = js(pg, f"{D}.retry()")
            s = catch_item(pg, "hot", H=H)
            s = js(pg, f"{D}.giveUp()")
            check("giveup_aborted", s["mode"] == "over" and s["result"]["aborted"] is True and s["result"]["score"] == 10 and s["score"] == 10, [s["mode"], s["result"]["aborted"], s["score"]])
            check("giveup_note_midway", js(pg, "document.getElementById('resNote').textContent").find("중도 종료") >= 0, None)
            rec3 = s["records"]
            check("giveup_counts_play", rec3["plays"] == 3 and rec3["bestScore"] == 300 and rec3["lastScore"] == 10, [rec3["plays"], rec3["bestScore"], rec3["lastScore"]])

            # 새로고침 후 기록 유지
            pg.reload(wait_until="load"); pg.wait_for_timeout(600)
            s = snap(pg)
            check("reload_keeps_record", s["bestChip"] == "🏆 MY BEST 300점" and s["records"]["bestScore"] == 300 and s["bestText"].startswith("최고 300점") and "최근 10점" in s["bestText"] and "3판" in s["bestText"], [s["bestChip"], s["bestText"]])
            board_text = js(pg, "document.getElementById('board').innerText.replace(/\\s+/g,' ')")
            check("lobby_device_board_rendered", "300점" in board_text and "60점" in board_text and "10점" in board_text and "👑" in board_text, board_text)
            check("lobby_best_grid_3cells", js(pg, "document.querySelectorAll('#bestGrid .best-cell').length") == 3, None)

            # ══════════════ 7) 커뮤니티 랭킹 (PlaygroundAuth) ══════════════
            auth = js(pg, """(async () => {
              const A = window.PlaygroundAuth;
              const b = A.BOARDS.hotpack_catch;
              const guestRes = await A.reportResult({ boardId: 'hotpack_catch', score: 300, meta: { max_combo: 11, catches: 8, golds: 2, grade: '보기왕 수제자' } });
              return { version: A.VERSION, hasBoard: !!b, board: b, guestStatus: guestRes && guestRes.status,
                hasReport: typeof A.reportResult === 'function', hasRender: typeof A.renderLeaderboard === 'function' };
            })()""")
            facts["auth"] = auth
            check("auth_board_registered", auth["hasBoard"] is True and auth["board"]["game"] == "hotpack_catch" and auth["board"]["kind"] == "score" and auth["board"]["mode"] == "all" and "핫팩 캐치" in auth["board"]["label"], auth["board"])
            check("auth_report_guest_status", auth["guestStatus"] == "guest", auth["guestStatus"])
            check("auth_api_present", auth["hasReport"] and auth["hasRender"], auth)
            check("game_body_pg_game_attr", js(pg, "document.body.getAttribute('data-pg-game')") == "hotpack_catch", None)
            # 랭킹 모달 열기
            pg.click("#openRankBtn"); pg.wait_for_timeout(900)
            modal = js(pg, """(() => ({ open: !document.getElementById('rankModal').hidden, title: document.getElementById('rankModalTitle').textContent,
              listText: document.getElementById('globalList').innerText.replace(/\\s+/g,' ').slice(0, 200),
              items: document.querySelectorAll('#globalList .rec-item').length, empty: document.querySelectorAll('#globalList .rec-empty').length }))()""")
            facts["rank_modal"] = modal
            check("rank_modal_opens", modal["open"] is True and "핫팩 캐치" in modal["title"], [modal["open"], modal["title"]])
            check("rank_modal_renders_list", modal["items"] >= 0 and (modal["items"] > 0 or modal["empty"] >= 1), [modal["items"], modal["empty"], modal["listText"]])
            shot(pg, "rank_modal_375.png")
            pg.click("#closeRankBtn"); pg.wait_for_timeout(200)
            check("rank_modal_closes", js(pg, "document.getElementById('rankModal').hidden") is True, None)
            check("game_errors_0_after_all", len(bag.console_errors) == 0 and len(bag.page_errors) == 0, [bag.console_errors[:3], bag.page_errors[:3]])
            ctx.close()
            facts["game_sha256"] = hashlib.sha256(http_get(GAME_URL)[1]).hexdigest()

            # ══════════════ 8) 실시간 rAF + 드래그 (pointerdown dragging + capture · buttons 무관) ══════════════
            ctx_rt = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            pr = ctx_rt.new_page(); bag_rt = Bag(); bag_rt.attach(pr)
            pr.goto(GAME_URL, wait_until="load"); pr.wait_for_timeout(600)
            pr.click("#startBtn"); pr.wait_for_timeout(1200)
            st = snap(pr)
            facts["realtime_1_2s"] = {k: st[k] for k in ["mode", "time", "itemCount", "btnText", "basketLeft"]}
            check("rt_time_ticks", st["mode"] == "playing" and st["time"] != "⏱ 30.0초" and st["time"].startswith("⏱ 2"), st["time"])
            check("rt_spawns_items", st["itemCount"] >= 1, st["itemCount"])
            box = js(pr, "(() => { const r = document.getElementById('field').getBoundingClientRect(); return {x:r.left,y:r.top,w:r.width,h:r.height}; })()")
            cy = box["y"] + box["h"] * 0.5
            pr.mouse.move(box["x"] + box["w"] * 0.5, cy)
            pr.mouse.down()
            pr.mouse.move(box["x"] + box["w"] * 0.8, cy, steps=8); pr.wait_for_timeout(100)
            s = snap(pr)
            check("rt_drag_to_80", abs(s["bx"] - 0.8) < 0.01 and abs(float(s["basketLeft"].replace("px", "")) - s["fieldW"] * s["bx"]) <= 1.5 and abs(s["fieldW"] + 2 - box["w"]) <= 2, [s["bx"], s["basketLeft"], s["fieldW"]])
            pr.mouse.move(box["x"] + box["w"] * 0.2, cy, steps=8); pr.wait_for_timeout(100)
            s = snap(pr)
            check("rt_drag_to_20", abs(s["bx"] - 0.2) < 0.01, s["bx"])
            pr.mouse.move(box["x"] - 40, cy, steps=4); pr.wait_for_timeout(60)
            check("rt_drag_clamps_left", abs(snap(pr)["bx"] - 0.05) < 1e-9, snap(pr)["bx"])
            pr.mouse.move(box["x"] + box["w"] + 60, cy, steps=4); pr.wait_for_timeout(60)
            check("rt_drag_clamps_right", abs(snap(pr)["bx"] - 0.95) < 1e-9, snap(pr)["bx"])
            pr.mouse.move(box["x"] + box["w"] * 0.45, cy, steps=4); pr.wait_for_timeout(60)
            pr.mouse.up()
            pr.mouse.move(box["x"] + box["w"] * 0.9, cy, steps=4); pr.wait_for_timeout(100)
            s = snap(pr)
            check("rt_mouseup_releases_drag", abs(s["bx"] - 0.45) < 0.02, s["bx"])
            # 합성 pointer 이벤트: pointermove는 dragging 기준(buttons=0이어도 이동)
            syn = js(pr, """(() => {
              const f = document.getElementById('field'); const r = f.getBoundingClientRect();
              const ev = (type, clientX, buttons) => { const e = new PointerEvent(type, { clientX, clientY: r.top + 100, buttons: buttons === undefined ? 1 : buttons, pointerId: 7, bubbles: true, cancelable: true }); f.dispatchEvent(e); };
              ev('pointerdown', r.left + r.width * 0.7, 1);
              const a = window.__hotpackDebug.snapshot().bx;
              ev('pointermove', r.left + r.width * 0.3, 0);   // buttons=0 (모바일 e.buttons 끊김 재현)
              const b = window.__hotpackDebug.snapshot().bx;
              ev('pointerup', r.left + r.width * 0.3, 0);
              ev('pointermove', r.left + r.width * 0.9, 0);   // 해제 후에는 무시
              const c = window.__hotpackDebug.snapshot().bx;
              return { afterDown: a, afterMoveButtons0: b, afterUpMove: c };
            })()""")
            facts["synthetic_pointer"] = syn
            check("rt_pointerdown_sets_dragging", abs(syn["afterDown"] - 0.7) < 0.01, syn)
            check("rt_pointermove_ignores_buttons_flag", abs(syn["afterMoveButtons0"] - 0.3) < 0.01, syn)
            check("rt_pointerup_stops_drag", abs(syn["afterUpMove"] - 0.3) < 0.01, syn)
            # pointercancel도 해제
            syn2 = js(pr, """(() => {
              const f = document.getElementById('field'); const r = f.getBoundingClientRect();
              const ev = (type, clientX) => f.dispatchEvent(new PointerEvent(type, { clientX, clientY: r.top + 100, buttons: 1, pointerId: 8, bubbles: true, cancelable: true }));
              ev('pointerdown', r.left + r.width * 0.6);
              ev('pointercancel', r.left + r.width * 0.6);
              ev('pointermove', r.left + r.width * 0.2);
              return window.__hotpackDebug.snapshot().bx;
            })()""")
            check("rt_pointercancel_releases", abs(syn2 - 0.6) < 0.01, syn2)
            # pointer capture 호출 여부: setPointerCapture 가 호출됐는지 스파이
            cap = js(pr, """(() => {
              const f = document.getElementById('field'); let called = 0; const orig = f.setPointerCapture; f.setPointerCapture = function(id){ called++; try { return orig.call(f, id); } catch(e){} };
              const r = f.getBoundingClientRect();
              f.dispatchEvent(new PointerEvent('pointerdown', { clientX: r.left + r.width * 0.4, clientY: r.top + 100, buttons: 1, pointerId: 9, bubbles: true, cancelable: true }));
              f.dispatchEvent(new PointerEvent('pointerup', { clientX: r.left + r.width * 0.4, clientY: r.top + 100, buttons: 0, pointerId: 9, bubbles: true, cancelable: true }));
              f.setPointerCapture = orig; return called;
            })()""")
            check("rt_pointerdown_calls_setPointerCapture", cap == 1, cap)
            # CSS: field touch-action none · user-select none · touch-callout none
            css = js(pr, """(() => { const c = getComputedStyle(document.getElementById('field'));
              const st = [...document.querySelectorAll('style')].map(e=>e.textContent).join(' ');
              return { ta: c.touchAction, us: c.userSelect, wus: c.webkitUserSelect, calloutRule: st.indexOf('-webkit-touch-callout:none') >= 0 }; })()""")
            facts["field_css"] = css
            check("rt_field_touch_action_none", css["ta"] == "none", css["ta"])
            check("rt_field_user_select_none", css["us"] == "none", css["us"])
            check("rt_field_touch_callout_none", css["calloutRule"] is True, css)
            # 키보드 ←/→ 이동
            pr.focus("#field")
            kb = js(pr, """(() => { const f = document.getElementById('field'); const before = window.__hotpackDebug.snapshot().bx;
              f.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight', bubbles: true })); const right = window.__hotpackDebug.snapshot().bx;
              f.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowLeft', bubbles: true })); f.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowLeft', bubbles: true })); const left = window.__hotpackDebug.snapshot().bx;
              return { before, right, left }; })()""")
            check("rt_keyboard_arrows", kb["right"] > kb["before"] and kb["left"] < kb["right"], kb)
            # 종료 버튼 → 결과 (중도 종료)
            pr.click("#exitBtn"); pr.wait_for_timeout(400)
            s = snap(pr)
            check("rt_exit_ends_round", s["mode"] == "over" and s["resultHidden"] is False and s["result"]["aborted"] is True, [s["mode"], s["resultHidden"]])
            check("rt_errors_0", len(bag_rt.console_errors) == 0 and len(bag_rt.page_errors) == 0, [bag_rt.console_errors[:3], bag_rt.page_errors[:3]])
            ctx_rt.close()

            # ══════════════ 9) 1280×800 데스크톱 ══════════════
            ctx5 = browser.new_context(viewport={"width": 1280, "height": 800})
            p5 = ctx5.new_page(); bag5 = Bag(); bag5.attach(p5)
            p5.goto(GAME_URL, wait_until="load"); p5.wait_for_timeout(600)
            d1 = js(p5, "({sw: document.documentElement.scrollWidth, iw: innerWidth})")
            check("desktop_lobby_no_hscroll", d1["sw"] <= d1["iw"] + 1, d1)
            shot(p5, "lobby_1280.png")
            p5.click("#startBtn"); p5.wait_for_timeout(300)
            lay3 = js(p5, """(() => { const f = document.getElementById('field'); const r = f.getBoundingClientRect(); const b = document.getElementById('btn').getBoundingClientRect();
              const bk = document.getElementById('basket').getBoundingClientRect(); const s = window.__hotpackDebug.snapshot();
              return { sw: document.documentElement.scrollWidth, iw: innerWidth, fieldW: Math.round(r.width), fieldH: Math.round(r.height), fieldH2: s.fieldH,
                btnIn: b.top >= 0 && b.bottom <= innerHeight + 1, basketCenter: Math.round(bk.left + bk.width/2), fieldCenter: Math.round(r.left + r.width/2), basketLeft: s.basketLeft }; })()""")
            facts["desktop_play"] = lay3
            check("desktop_play_layout", lay3["sw"] <= lay3["iw"] + 1 and abs(lay3["fieldH"] - lay3["fieldH2"]) <= 2 and 436 <= lay3["fieldH2"] <= 444 and lay3["fieldW"] > 600 and lay3["btnIn"] is True and abs(lay3["basketCenter"] - lay3["fieldCenter"]) <= 2, lay3)
            shot(p5, "play_1280.png")
            check("desktop_errors_0", len(bag5.console_errors) == 0 and len(bag5.page_errors) == 0, [bag5.console_errors[:2], bag5.page_errors[:2]])
            ctx5.close()

            # ══════════════ 10) 허브 LIVE 12 · 카드 · 진입 · 기록 하이라이트 ══════════════
            ctx6 = browser.new_context(viewport={"width": 1280, "height": 800})
            p6 = ctx6.new_page(); bag6 = Bag(); bag6.attach(p6)
            p6.goto(HUB_URL + "#game-hotpack-catch", wait_until="load"); p6.wait_for_timeout(900)
            hub = js(p6, """(() => { const img = document.querySelector('.dt-media img');
              return { stats: document.getElementById('hubStats').textContent, dsum: document.getElementById('drawerSummary').textContent,
                filters: [...document.querySelectorAll('.hh-filter')].map(e=>e.textContent.replace(/\\s+/g,' ').trim()),
                title: document.querySelector('.dt-title')?.textContent, badges: [...document.querySelectorAll('.dt-head .dt-badge')].map(e=>e.textContent),
                cta: document.querySelector('.dt-cta')?.innerText.replace(/\\s+/g,' ').trim(), ctaHref: document.querySelector('.dt-cta')?.getAttribute('href'),
                hook: document.querySelector('.dt-hook')?.textContent,
                imgOk: !!img && img.complete && img.naturalWidth === 640 && img.getAttribute('src') === 'assets/home/thumb-hotpack-catch.webp',
                sw: document.documentElement.scrollWidth, iw: innerWidth, rankBtn: !!document.querySelector('.dt-sub [data-act=rank]'),
                arcadeNav: [...document.querySelectorAll('#railNav .nav-group')].filter(g=>g.dataset.cat==='arcade').map(g=>g.querySelector('.ng-count')?.textContent),
                rail: [...document.querySelectorAll('#railNav .nav-item[data-type=game]')].filter(e=>!e.hidden).map(e=>e.getAttribute('data-id'))}; })()""")
            facts["hub_1280"] = hub
            check("hub_stats_live12", "LIVE 12" in hub["stats"] and "준비중 17" in hub["stats"] and "LIVE 12" in hub["dsum"], [hub["stats"], hub["dsum"]])
            check("hub_filters_29_12", any("전체 29" in f for f in hub["filters"]) and any("LIVE만 12" in f for f in hub["filters"]) and any("도구함 7" in f for f in hub["filters"]), hub["filters"])
            check("hub_card_hotpack", hub["title"] == "보기왕 핫팩 캐치" and "LIVE" in hub["badges"] and "아케이드 3번째 LIVE" in hub["badges"], [hub["title"], hub["badges"]])
            check("hub_card_subcopy", "겨울 바람 뚫고 30초 동안 핫팩을 받아라!" in (hub["hook"] or ""), hub["hook"][:80] if hub["hook"] else None)
            check("hub_card_cta_thumb", "지금 플레이" in (hub["cta"] or "") and hub["ctaHref"] == "hotpack-catch.html" and hub["imgOk"] is True, [hub["cta"], hub["ctaHref"], hub["imgOk"]])
            check("hub_card_rank_button", hub["rankBtn"] is True)
            check("hub_arcade_live_3_of_6", hub["arcadeNav"] == ["LIVE 3/6"], hub["arcadeNav"])
            check("hub_1280_no_hscroll", hub["sw"] <= hub["iw"] + 1, [hub["sw"], hub["iw"]])
            check("hub_1280_errors_0", len(bag6.console_errors) == 0 and len(bag6.page_errors) == 0 and len(bag6.bad_responses) == 0, [bag6.console_errors[:3], bag6.page_errors[:3], bag6.bad_responses[:3]])
            shot(p6, "hub_1280.png")
            p6.click('.hh-filter[data-filter="live"]'); p6.wait_for_timeout(300)
            live_only = js(p6, "[...document.querySelectorAll('#railNav .nav-item[data-type=game]')].filter(b => !b.hidden && b.offsetParent !== null).map(b => b.getAttribute('data-id'))")
            check("hub_live_filter_12", len(live_only) == 12 and "hotpack-catch" in live_only and "putting-distance" in live_only and "pixel-pic" not in live_only, live_only)
            # 허브 → 게임 진입 + module_enter
            p6.goto(HUB_URL + "#game-hotpack-catch", wait_until="load"); p6.wait_for_timeout(700)
            p6.click("#enter-hotpack-catch"); p6.wait_for_load_state("load"); p6.wait_for_timeout(700)
            facts["hub_enter_url"] = p6.url
            check("hub_cta_navigates", p6.url.endswith("hotpack-catch.html") and "핫팩 캐치" in p6.title(), p6.url)
            me = js(p6, "(window.dataLayer||[]).filter(a=>a&&a[0]==='event'&&a[1]==='module_enter').map(a=>a[2]||{})")
            facts["module_enter"] = me
            check("hub_module_enter_event", len(me) == 1 and me[0].get("module") == "hotpack_catch" and me[0].get("source"), me)
            p6.click(".pg-top .nav-link"); p6.wait_for_load_state("load"); p6.wait_for_timeout(600)
            check("game_hub_link_back", "/playground/" in p6.url and "hotpack-catch" not in p6.url, p6.url)
            ctx6.close()

            # 허브 내 최고기록 하이라이트 (로컬 pg_records_v1 주입)
            ctx7 = browser.new_context(viewport={"width": 1280, "height": 800})
            p7 = ctx7.new_page(); bag7 = Bag(); bag7.attach(p7)
            p7.goto(HUB_URL, wait_until="load"); p7.wait_for_timeout(500)
            p7.evaluate("""localStorage.setItem('pg_records_v1', JSON.stringify({games:{hotpack_catch:{best:480, bestScore:480, last:480, lastScore:480, plays:3, bestCombo:9, bestCatches:20, grade:'핫팩 마스터', bestDate:'2026-12-29T08:00:00.000Z', history:[{score:480,combo:9,catches:20,date:'2026-12-29T08:00:00.000Z'}]}}}))""")
            p7.goto(HUB_URL + "#game-hotpack-catch", wait_until="load"); p7.wait_for_timeout(800)
            recp = js(p7, "document.querySelector('#detail .dt-rec')?.innerText.replace(/\\s+/g,' ')")
            facts["hub_record_block"] = recp
            check("hub_record_rows_hotpack", recp and "480점" in recp and "핫팩 마스터" in recp and "최고 콤보" in recp and "9연속" in recp and "3판" in recp, recp)
            # 허브 모바일 375
            ctx8 = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            p8 = ctx8.new_page(); bag8 = Bag(); bag8.attach(p8)
            p8.goto(HUB_URL + "#game-hotpack-catch", wait_until="load"); p8.wait_for_timeout(800)
            h8 = js(p8, "({sw: document.documentElement.scrollWidth, iw: innerWidth, stats: document.getElementById('hubStats').textContent, has: document.body.innerText.includes('보기왕 핫팩 캐치'), imgW: document.querySelector('.dt-media img')?.naturalWidth})")
            facts["hub_375"] = h8
            check("hub_375_ok", h8["sw"] <= h8["iw"] + 1 and "LIVE 12" in h8["stats"] and h8["has"] and h8["imgW"] == 640, h8)
            shot(p8, "hub_375.png")
            check("hub_375_errors_0", len(bag8.console_errors) == 0 and len(bag8.page_errors) == 0, [bag8.console_errors[:2], bag8.page_errors[:2]])
            ctx8.close(); ctx7.close()

            # ══════════════ 11) about · sitemap · 규칙 파일 · 동결 해시 ══════════════
            try:
                st_ab, ab_body = http_get(ABOUT_URL); ab_txt = ab_body.decode("utf-8", "ignore")
            except Exception:
                st_ab, ab_txt = 0, ""
            check("about_live12_and_link", st_ab == 200 and "LIVE 12종" in ab_txt and "hotpack-catch.html" in ab_txt and "보기왕 핫팩 캐치" in ab_txt, st_ab)
            try:
                st_sm, sm_body = http_get(SITEMAP_URL); sm_txt = sm_body.decode("utf-8", "ignore")
            except Exception:
                st_sm, sm_txt = 0, ""
            check("sitemap_has_hotpack_catch", "playground/hotpack-catch.html" in sm_txt and "2026-12-29" in sm_txt, st_sm)
            try:
                st_game, game_body = http_get(GAME_URL); game_txt = game_body.decode("utf-8", "ignore")
            except Exception:
                st_game, game_txt = 0, ""
            check("game_http_200", st_game == 200 and "hotpack_catch" in game_txt and "보기왕 핫팩 캐치" in game_txt, st_game)
            check("game_html_no_internal_notes", "피클" not in game_txt and "플러스원" not in game_txt and "공통 모듈 연결" not in game_txt, None)
            check("game_html_has_shared_wiring", 'data-pg-game="hotpack_catch"' in game_txt and "playground-auth.js" in game_txt and "playground-shared.js" in game_txt, None)
            facts["game_http_sha256"] = hashlib.sha256(game_body).hexdigest() if st_game == 200 else ""
            # 기존 LIVE 11종 게임 링크 HTTP 200 (라이브에서 실제 확인)
            live_pages = ["brain-snap.html", "swing-memory.html", "putting-distance.html", "neon-ladder.html", "bomb-timer.html", "tail-cut-snake.html", "classic-snake.html", "sweet-potato-volley.html", "newyear-card.html", "stopwatch-5s.html", "bungeoppang-flip.html", "hotpack-catch.html"]
            bad_links = []
            for lp in live_pages:
                try:
                    st_lp, _ = http_get(BASE + lp)
                    if st_lp != 200:
                        bad_links.append([lp, st_lp])
                except Exception as e:
                    bad_links.append([lp, str(e)[:40]])
            check("all_12_live_pages_200", len(bad_links) == 0, bad_links)
            try:
                st_pr, _ = http_get(PRIVACY_URL); check("privacy_http_200", st_pr == 200, st_pr)
            except Exception as e:
                check("privacy_http_200", False, str(e)[:60])

            if not BASE_URL:
                rules = open(os.path.join(HERE, "firestore.rules"), encoding="utf-8").read()
                check("firestore_rules_hotpack_catch", "b == 'hotpack_catch'" in rules and "hotpack_catch" in rules.split("function isScoreBoard")[1].split("function isLadderBoard")[0], None)
                frozen_bad = []
                for rel, want in FROZEN_FILES.items():
                    got = sha256_file(os.path.join(REPO_ROOT, rel))
                    if got != want:
                        frozen_bad.append([rel, got[:12], want[:12]])
                check("frozen_files_unchanged", len(frozen_bad) == 0, frozen_bad)
                facts["frozen_checked"] = len(FROZEN_FILES)

            browser.close()
    finally:
        if srv:
            srv.shutdown()

    passed = sum(1 for r in RESULTS if r["ok"])
    out = {"tag": TAG, "base": BASE, "time": time.strftime("%Y-%m-%d %H:%M:%S"), "passed": passed, "total": len(RESULTS),
           "failed": len(RESULTS) - passed, "tests": RESULTS, "facts": FACTS, "shot_dir": SHOT_DIR, "elapsed_sec": round(time.time() - t0, 1)}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"[{TAG}] PASS {passed}/{len(RESULTS)} — {OUT}")
    if passed != len(RESULTS):
        print("FAILED:", [r["name"] for r in RESULTS if not r["ok"]])
        sys.exit(1)


if __name__ == "__main__":
    main()
