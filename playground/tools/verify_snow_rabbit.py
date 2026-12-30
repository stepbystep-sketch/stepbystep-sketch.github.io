#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 Day8 「보기왕 눈토끼 잡기」(playground/snow-rabbit.html) + 허브 LIVE 13 로컬·라이브 전수 검증 (Playwright)

검증 항목 (AI 팀 게시판 대화 1442~1444행 · Muse 제작본 + 제미나이 교차검토 보완 2건)
  · 공통: JS 콘솔·페이지 에러 0 / 375·667·1280 가로 스크롤 0 / 같은 출처 4xx 0 / AdSense head·privacy 푸터·adMode=own / 100% 무제한·게스트
  · 첫 화면: 규칙 한 줄·3단계 난이도 미리보기(3칸)·시작 버튼·내 최고기록·기기 리더보드·커뮤니티 랭킹 버튼
  · 카피: 내부 용어 0('피클'·'플러스원'·'제미나이'·'Muse') · '눈토끼 +10점'·'황금 토끼 +30점'·'−15점'·'(5연속 ×2 · 10연속 ×3)'·'토끼를 놓치면 콤보 초기화!'
  · 난이도 3단계: 0~10초 출현 850ms·노출 1100ms·얼음 12% → 10~20초 650·900·16% → 20~30초 480·700·20% (경계 10·20초)
  · 판정: 눈토끼 +10·황금 +30·얼음 −15(0 미만 없음)·콤보 초기화·콤보 ×2(5연속)·×3(10연속)·놓친 토끼 콤보 초기화(놓친 얼음은 유지)
  · 유령 타이머 없음: 탭 140ms 클리어 중 같은 구멍 재출현 → 새 토끼 유지·콤보 유지(세대 카운터), 노출 종료 시 1회만 놓침 처리
  · 등급 4단계: 320/550/800 경계(🏌️ 워밍업 단계 / ⛳ 보기왕 수제자 / 🐇 반사신경 고수 / 👑 눈토끼 사냥왕)
  · 30초 완주: 결과 화면·1080×1350 PNG 카드·NEW BEST·요약 4칸·다시 도전 리셋·중도 종료
  · 기록: pg_records_v1.games.snow_rabbit(best·bestScore·last·plays·bestCombo·history) Math.max 병합 · pg_board_snow_rabbit TOP5 · KST 날짜 · 새로고침 유지
  · 커뮤니티 랭킹: PlaygroundAuth BOARDS.snow_rabbit 등록·리더보드 모달 로드·reportResult guest 응답
  · 허브: LIVE 13 · 준비중 16(총 29) · 아케이드 LIVE 4/6 · snow-rabbit 카드·썸네일 640×480 · 랭킹 버튼 · 내 최고기록 행 · 진입 module_enter
  · 소개·sitemap 링크 / firestore.rules · 동결: 기존 LIVE 12종·공용 자산·privacy·ads.txt sha256 불변

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_snow_rabbit.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_snow_rabbit.py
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
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-snow-rabbit-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-snow-rabbit-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8799)
BASE_URL = os.environ.get("PG_BASE_URL")
if BASE_URL:
    BASE = BASE_URL if BASE_URL.endswith("/") else BASE_URL + "/"
else:
    BASE = f"http://127.0.0.1:{PORT}/playground/"

GAME_URL = BASE + "snow-rabbit.html"
HUB_URL = BASE
SITE_BASE = BASE.replace("/playground/", "/")
PRIVACY_URL = SITE_BASE + "privacy.html"
SITEMAP_URL = SITE_BASE + "sitemap.xml"
ABOUT_URL = BASE + "about.html"

D = "window.__snowDebug"

BAD_COPY = ["피클", "플러스원", "제미나이", "Muse", "배포 시", "잭팟", "환전", "도박", "현금 보상", "티켓이 부족"]
REQ_COPY = ["무료 오락용", "유료 결제 없음", "현금/상품/경품 없음", "개인정보 직접 수집 없음"]

# 2026-12-29 Day7 배포 시점 sha256 — Day8에서 무변경이어야 하는 파일(기존 LIVE 12종 + 공용 + privacy/ads)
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
    "playground/hotpack-catch.html": "11d9d20803e6e2aa83f466bf5b390d9a8b2776c3c11092d7749c62da77a27215",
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


def tap_hole(pg, typ, idx=0, advance_ms=10):
    """manual 모드: 지정 구멍에 아이템을 직접 띄우고 즉시 탭."""
    pg.evaluate(f"{D}.forceHole({idx}, '{typ}')")
    return pg.evaluate(f"{D}.tapHole({idx})")


def main():
    t0 = time.time()
    srv = None
    if not BASE_URL:
        srv = serve_local()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)

            # ══════════════ 1) 375×812: 로비·기본 ══════════════
            ctx = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            pg = ctx.new_page(); bag = Bag(); bag.attach(pg)
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(700)
            facts = FACTS
            facts["title"] = pg.title()
            check("page_title", "보기왕 눈토끼 잡기" in facts["title"] and "놀이터" in facts["title"], facts["title"])
            check("debug_api", js(pg, f"!!{D}") is True)
            lob = js(pg, """(() => {
              const vis = el => !!el && !el.hidden && el.offsetParent !== null;
              const pp = [...document.querySelectorAll('#phasePreview .pp-item')];
              return {
                title: document.getElementById('srTitle')?.innerText,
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
                holes: document.querySelectorAll('#grid .hole').length,
                authScript: !!document.querySelector('script[src*="playground-auth.js"]'),
                sharedScript: !!document.querySelector('script[src*="playground-shared.js"]'),
                sharedCss: !!document.querySelector('link[href*="playground-shared.css"]'),
                bodyText: document.body.innerText
              };
            })()""")
            facts["lobby"] = {k: v for k, v in lob.items() if k != "bodyText"}
            check("lobby_title", "보기왕" in (lob["title"] or "") and "눈토끼 잡기" in (lob["title"] or ""), lob["title"])
            check("lobby_rule_one_subcopy", "눈구멍에서 튀어나오는 눈토끼를 빠르게 탭하세요!" in (lob["rule"] or ""), lob["rule"])
            check("lobby_start_btn", lob["start"] is True)
            check("lobby_preview_3phases", lob["preview"] == 3 and all(x in " ".join(lob["ppText"]) for x in ["0~10초", "10~20초", "20~30초", "0.48초", "0.7초", "20%"]), lob["ppText"])
            check("lobby_best_rank_auth", lob["bestBoard"] and lob["bestGrid"] and lob["boardOl"] and lob["rankBtn"] and lob["authPanel"] and lob["authTop"], None)
            check("lobby_shared_assets", lob["sharedCss"] and lob["sharedScript"] and lob["authScript"], [lob["sharedCss"], lob["sharedScript"], lob["authScript"]])
            check("lobby_hub_links", lob["hubLink"] == "./" and lob["brandHref"] == "./", [lob["hubLink"], lob["brandHref"]])
            check("lobby_unlimited_copy", lob["unlimited"] is True)
            check("adsense_head_snippet", lob["adsense"] is True and lob["adMode"] == "own", [lob["adsense"], lob["adMode"]])
            check("privacy_footer_link", lob["privacy"] is True)
            check("lobby_375_no_hscroll", lob["scrollW"] <= lob["innerW"] + 1, [lob["scrollW"], lob["innerW"]])
            check("lobby_9_holes_built", lob["holes"] == 9, lob["holes"])
            for copy in REQ_COPY:
                check(f"lobby_req_copy_{copy[:6]}", copy in lob["bodyText"], copy)
            for bad in BAD_COPY:
                check(f"lobby_no_bad_copy_{bad[:4]}", bad not in lob["bodyText"], bad)
            # Muse·제미나이 보완 카피 유지
            check("copy_rule_tap", "눈토끼 +10점" in lob["bodyText"] and "황금 토끼 +30점" in lob["bodyText"] and "−15점" in lob["bodyText"], None)
            check("copy_combo_mult", "(5연속 ×2 · 10연속 ×3)" in lob["bodyText"], None)
            check("copy_miss_resets_combo", "토끼를 놓치면 콤보 초기화!" in lob["bodyText"], None)
            check("copy_grade_names", all(x in lob["bodyText"] for x in ["워밍업 단계", "보기왕 수제자", "반사신경 고수", "눈토끼 사냥왕"]), None)
            check("copy_no_internal_terms", all(x not in lob["bodyText"] for x in ["피클", "플러스원", "제미나이", "Muse", "공통 모듈 연결"]), None)
            check("lobby_auth_state_signed_out", js(pg, "document.querySelector('[data-pg-auth-panel]')?.getAttribute('data-pg-auth-state')") == "signed-out", None)
            check("lobby_errors_0", len(bag.console_errors) == 0 and len(bag.page_errors) == 0, [bag.console_errors[:3], bag.page_errors[:3]])
            shot(pg, "lobby_375.png", full=True)

            # ══════════════ 2) 375×667 플레이 화면 한 화면·레이아웃 ══════════════
            ctx2 = browser.new_context(viewport={"width": 375, "height": 667}, has_touch=True)
            p2 = ctx2.new_page(); bag2 = Bag(); bag2.attach(p2)
            p2.goto(GAME_URL, wait_until="load"); p2.wait_for_timeout(600)
            p2.click("#startBtn"); p2.wait_for_timeout(350)
            lay = js(p2, """(() => {
              const f = document.getElementById('field').getBoundingClientRect();
              const b = document.getElementById('btn').getBoundingClientRect();
              const g = document.getElementById('grid').getBoundingClientRect();
              const vw = innerWidth, vh = innerHeight;
              const s = window.__snowDebug.snapshot();
              return { cls: document.body.className, vw, vh, scrollW: document.documentElement.scrollWidth, scrollH: document.documentElement.scrollHeight,
                fieldH: Math.round(f.height), fieldW: Math.round(f.width), fieldTop: Math.round(f.top), fieldBottom: Math.round(f.bottom),
                gridH: Math.round(g.height), gridW: Math.round(g.width),
                btnBottom: Math.round(b.bottom), btnVisible: b.top >= 0 && b.bottom <= vh + 1,
                mode: s.mode, gameHidden: s.gameHidden, lobbyHidden: s.lobbyHidden, upCount: s.upCount,
                topHidden: getComputedStyle(document.querySelector('.pg-top')).display === 'none',
                footHidden: getComputedStyle(document.querySelector('.pg-foot')).display === 'none' };
            })()""")
            facts["layout_375x667"] = lay
            check("play_375x667_no_scroll", lay["scrollW"] <= lay["vw"] + 1 and lay["scrollH"] <= lay["vh"] + 1, [lay["scrollW"], lay["scrollH"]])
            check("play_375x667_field_fit", 350 <= lay["fieldH"] <= 375 and lay["fieldBottom"] <= lay["btnBottom"] and lay["fieldW"] >= 340, [lay["fieldH"], lay["fieldW"], lay["fieldBottom"]])
            check("play_375x667_grid_square", abs(lay["gridW"] - lay["gridH"]) <= 2, [lay["gridW"], lay["gridH"]])
            check("play_375x667_btn_in_view", lay["btnVisible"] is True, [lay["btnBottom"], lay["vh"]])
            check("play_375x667_chrome_hidden", lay["topHidden"] and lay["footHidden"] and lay["gameHidden"] is False and lay["lobbyHidden"] is True, lay["cls"])
            check("play_375x667_first_spawn_immediate", lay["upCount"] >= 1, lay["upCount"])
            shot(p2, "play_375x667.png")
            check("play_375x667_errors_0", len(bag2.console_errors) == 0 and len(bag2.page_errors) == 0, [bag2.console_errors[:2], bag2.page_errors[:2]])
            ctx2.close()

            # ══════════════ 3) 상수·난이도·등급 (manual) ══════════════
            pg.evaluate(f"{D}.toLobby()")
            pg.evaluate(f"{D}.setManual(true)")
            pg.evaluate(f"{D}.setAuto({{spawn:false}})")
            s0 = js(pg, f"{D}.startGame()")
            check("start_enters_playing", s0["mode"] == "playing" and s0["lobbyHidden"] and not s0["gameHidden"] and s0["btnText"] == "플레이 중…" and s0["btnDisabled"] is True, {k: s0[k] for k in ["mode", "btnText", "btnDisabled"]})
            check("start_hud_texts", s0["time"] == "⏱ 30.0초" and s0["scoreText"] == "점수 0" and s0["comboText"] == "콤보 ×1" and s0["msg"] == "눈토끼를 잡아라!", [s0["time"], s0["scoreText"], s0["comboText"], s0["msg"]])
            check("start_no_spawn_when_disabled", s0["upCount"] == 0, s0["upCount"])

            consts = js(pg, f"{D}.constants")
            facts["constants"] = consts
            check("const_duration_30", consts["DURATION"] == 30, consts["DURATION"])
            check("const_phases_exact", consts["PHASES"] == [
                {"until": 10, "spawn": 850, "visible": 1100, "ice": 0.12},
                {"until": 20, "spawn": 650, "visible": 900, "ice": 0.16},
                {"until": 30, "spawn": 480, "visible": 700, "ice": 0.20}], consts["PHASES"])
            check("const_scoring", consts["RABBIT_SCORE"] == 10 and consts["GOLD_SCORE"] == 30 and consts["GOLD_CHANCE"] == 0.08 and consts["ICE_PENALTY"] == 15 and consts["TAP_CLEAR_MS"] == 140 and consts["HOLE_COUNT"] == 9, [consts["RABBIT_SCORE"], consts["GOLD_SCORE"], consts["GOLD_CHANCE"], consts["ICE_PENALTY"], consts["TAP_CLEAR_MS"], consts["HOLE_COUNT"]])
            grades = consts["GRADES"]
            check("const_grades_4", len(grades) == 4 and [g["min"] for g in grades] == [0, 320, 550, 800] and [g["name"] for g in grades] == ["워밍업 단계", "보기왕 수제자", "반사신경 고수", "눈토끼 사냥왕"] and [g["emoji"] for g in grades] == ["🏌️", "⛳", "🐇", "👑"], [(g["min"], g["emoji"], g["name"]) for g in grades])

            pf = [(t, js(pg, f"{D}.phaseFor({t})")) for t in [0, 9.99, 10, 19.99, 20, 29.99]]
            facts["phase_boundaries"] = pf
            check("phase_boundary_10s", pf[1][1]["spawn"] == 850 and pf[1][1]["visible"] == 1100 and pf[1][1]["ice"] == 0.12 and pf[2][1]["spawn"] == 650 and pf[2][1]["visible"] == 900 and pf[2][1]["ice"] == 0.16, [pf[1], pf[2]])
            check("phase_boundary_20s", pf[3][1]["spawn"] == 650 and pf[4][1]["spawn"] == 480 and pf[4][1]["visible"] == 700 and pf[4][1]["ice"] == 0.20, [pf[3], pf[4]])
            tf = {}
            for label, t, r in [("p1_ice_in", 5, 0.119), ("p1_gold_at_12", 5, 0.12), ("p1_gold_in", 5, 0.199), ("p1_rabbit_at_20", 5, 0.20),
                                ("p2_ice_in", 15, 0.159), ("p2_gold_in", 15, 0.239), ("p2_rabbit_at_24", 15, 0.24),
                                ("p3_ice_in", 25, 0.199), ("p3_gold_in", 25, 0.279), ("p3_rabbit_at_28", 25, 0.28)]:
                tf[label] = js(pg, f"{D}.typeFor({t}, {r})")
            facts["type_thresholds"] = tf
            check("type_thresholds_p1", tf["p1_ice_in"] == "ice" and tf["p1_gold_at_12"] == "gold" and tf["p1_gold_in"] == "gold" and tf["p1_rabbit_at_20"] == "rabbit", tf)
            check("type_thresholds_p2", tf["p2_ice_in"] == "ice" and tf["p2_gold_in"] == "gold" and tf["p2_rabbit_at_24"] == "rabbit", tf)
            check("type_thresholds_p3", tf["p3_ice_in"] == "ice" and tf["p3_gold_in"] == "gold" and tf["p3_rabbit_at_28"] == "rabbit", tf)
            mf = {c: js(pg, f"{D}.multFor({c})") for c in [0, 1, 4, 5, 9, 10, 25]}
            facts["mult"] = mf
            check("combo_mult_table", mf == {0: 1, 1: 1, 4: 1, 5: 2, 9: 2, 10: 3, 25: 3}, mf)
            gf = {n: js(pg, f"{D}.gradeFor({n})")["name"] for n in [0, 319, 320, 549, 550, 799, 800, 1278]}
            facts["grade_boundaries"] = gf
            check("grade_boundaries", gf == {0: "워밍업 단계", 319: "워밍업 단계", 320: "보기왕 수제자", 549: "보기왕 수제자", 550: "반사신경 고수", 799: "반사신경 고수", 800: "눈토끼 사냥왕", 1278: "눈토끼 사냥왕"}, gf)

            # ══════════════ 4) 캐치·콤보·얼음·놓침 실측 ══════════════
            s = tap_hole(pg, "rabbit", 0)
            check("catch_rabbit_10", s["score"] == 10 and s["combo"] == 1 and s["catches"] == 1 and s["msg"] == "🐰 잡았다!" and s["scoreText"] == "점수 10" and s["comboText"] == "콤보 ×1 (1연속)" and s["holes"][0]["classes"].find("hit") >= 0, [s["score"], s["combo"], s["msg"], s["scoreText"], s["comboText"]])
            s = tap_hole(pg, "gold", 1)
            check("catch_gold_30", s["score"] == 40 and s["combo"] == 2 and s["golds"] == 1 and s["catches"] == 1 and s["msg"] == "🐇 황금 토끼!", [s["score"], s["combo"], s["golds"], s["msg"]])
            tap_hole(pg, "rabbit", 2)  # combo 3 +10 → 50
            tap_hole(pg, "rabbit", 3)  # combo 4 +10 → 60
            s = tap_hole(pg, "rabbit", 4)  # combo 5 → ×2 +20 → 80
            check("combo_x2_at_5", s["score"] == 80 and s["combo"] == 5 and s["comboText"] == "콤보 ×2 (5연속)", [s["score"], s["combo"], s["comboText"]])
            s = tap_hole(pg, "gold", 5)  # combo 6 ×2 gold +60 → 140
            check("gold_x2_at_6", s["score"] == 140 and s["golds"] == 2, [s["score"], s["golds"]])
            for i in range(3):
                s = tap_hole(pg, "rabbit", 6 + i)  # combo 7,8,9 ×2 +20 → 200
            check("combo_9_still_x2", s["combo"] == 9 and s["score"] == 200 and s["comboText"] == "콤보 ×2 (9연속)", [s["combo"], s["score"], s["comboText"]])
            s = tap_hole(pg, "rabbit", 0)  # combo 10 → ×3 +30 → 230
            check("combo_x3_at_10", s["score"] == 230 and s["combo"] == 10 and s["comboText"] == "콤보 ×3 (10연속)", [s["score"], s["combo"], s["comboText"]])
            s = tap_hole(pg, "gold", 1)  # combo 11 ×3 gold +90 → 320
            check("gold_x3_at_11", s["score"] == 320 and s["combo"] == 11 and s["maxCombo"] == 11, [s["score"], s["combo"], s["maxCombo"]])
            # 얼음: −15 · 콤보 초기화
            before = s["score"]
            s = tap_hole(pg, "ice", 2)
            facts["ice"] = {"before": before, "after": s["score"], "combo": s["combo"], "ices": s["ices"], "msg": s["msg"]}
            check("ice_minus15_combo_reset", s["score"] == before - 15 and s["combo"] == 0 and s["ices"] == 1 and s["msg"] == "🧊 얼음! 콤보 초기화" and s["comboText"] == "콤보 ×1", [s["score"], s["combo"], s["ices"], s["msg"]])
            check("ice_hole_bad_class", s["holes"][2]["classes"].find("bad") >= 0, s["holes"][2]["classes"])
            # 탭 후 140ms 클리어: 140ms 전에는 hit 클래스 유지, 140ms 뒤 정리
            s = pg.evaluate(f"{D}.advance(130)")
            check("tap_clear_holds_130ms", s["holes"][2]["classes"].find("bad") >= 0, s["holes"][2]["classes"])
            s = pg.evaluate(f"{D}.advance(20)")
            check("tap_clear_at_140ms", "bad" not in s["holes"][2]["classes"] and "up" not in s["holes"][2]["classes"], s["holes"][2]["classes"])
            # 탭한 빈 구멍 무시
            before_s = s["score"]
            s = pg.evaluate(f"{D}.tapHole(8)")
            check("tap_empty_hole_ignored", s["score"] == before_s and s["combo"] == 0, [s["score"], before_s])
            # 얼음 −15는 0 미만으로 내려가지 않음 (새 판)
            js(pg, f"{D}.toLobby()"); js(pg, f"{D}.startGame()"); js(pg, f"{D}.setAuto({{spawn:false}})")
            s = tap_hole(pg, "ice", 0)
            check("ice_score_floor_zero_fresh", s["score"] == 0 and s["ices"] == 1 and s["combo"] == 0, [s["score"], s["ices"]])
            # 놓친 토끼 → 콤보 초기화 / 놓친 얼음 → 콤보 유지
            s = tap_hole(pg, "rabbit", 1)  # combo 1, score 10
            check("combo_one_before_miss", s["combo"] == 1 and s["score"] == 10, [s["combo"], s["score"]])
            js(pg, f"{D}.forceHole(2, 'rabbit')")
            s = pg.evaluate(f"{D}.advance(1050)")  # 노출 1100ms 이전(보정 여유)
            check("miss_before_timeout_keeps", s["holes"][2]["type"] == "rabbit" and s["combo"] == 1 and s["missed"] == 0, [s["clock"], s["holes"][2]["type"], s["combo"]])
            s = pg.evaluate(f"{D}.advance(60)")
            facts["miss_rabbit"] = {"clock": s["clock"], "combo": s["combo"], "missed": s["missed"], "hole": s["holes"][2]}
            check("miss_rabbit_resets_combo", s["combo"] == 0 and s["missed"] == 1 and s["holes"][2]["type"] is None, [s["combo"], s["missed"], s["holes"][2]])
            s = tap_hole(pg, "rabbit", 3)  # combo 1
            js(pg, f"{D}.forceHole(4, 'ice')")
            s = pg.evaluate(f"{D}.advance(1100)")
            check("miss_ice_keeps_combo", s["combo"] == 1 and s["missed"] == 1 and s["holes"][4]["type"] is None, [s["combo"], s["missed"], s["holes"][4]["type"]])

            # ══════════════ 5) 유령 타이머 없음 (세대 카운터) ══════════════
            js(pg, f"{D}.toLobby()"); js(pg, f"{D}.startGame()"); js(pg, f"{D}.setAuto({{spawn:false}})")
            s = tap_hole(pg, "rabbit", 5)  # score 10, combo 1, clearAt = clock+140
            h5 = s["holes"][5]
            check("ghost_after_tap_state", h5["type"] is None and h5["clearAt"] == s["clock"] + 140 and s["combo"] == 1, [h5, s["clock"]])
            s = pg.evaluate(f"{D}.advance(50)")
            # 140ms 이전에 같은 구멍에 새 토끼 출현 (후반 480ms 가속 재당첨 시나리오)
            s = js(pg, f"{D}.forceHole(5, 'rabbit')")
            gen_new = s["holes"][5]["gen"]
            check("ghost_respawn_sets_new_until", s["holes"][5]["type"] == "rabbit" and s["holes"][5]["clearAt"] == 0 and s["holes"][5]["until"] == s["clock"] + 1100 and gen_new == h5["gen"] + 1, s["holes"][5])
            s = pg.evaluate(f"{D}.advance(120)")  # 원래 탭 클리어 시점(140ms) 경과
            facts["ghost_after_old_clear"] = {"clock": s["clock"], "hole": s["holes"][5], "combo": s["combo"], "missed": s["missed"], "score": s["score"]}
            check("ghost_new_rabbit_survives_old_clear", s["holes"][5]["type"] == "rabbit" and s["upCount"] == 1 and s["combo"] == 1 and s["missed"] == 0 and "up" in s["holes"][5]["classes"], [s["clock"], s["holes"][5], s["combo"], s["missed"]])
            # 새 토끼는 정상적으로 탭 가능
            s = pg.evaluate(f"{D}.tapHole(5)")
            check("ghost_new_rabbit_tappable", s["score"] == 20 and s["combo"] == 2 and s["catches"] == 2, [s["score"], s["combo"], s["catches"]])
            # 그 후 노출 시간(새 토끼 until) 종료 시 정확히 1회 놓침 처리
            js(pg, f"{D}.forceHole(5, 'rabbit')")
            s = pg.evaluate(f"{D}.advance(1090)")
            check("ghost_not_missed_early", s["holes"][5]["type"] == "rabbit" and s["missed"] == 0 and s["combo"] == 2, [s["clock"], s["holes"][5]["type"], s["missed"], s["combo"]])
            s = pg.evaluate(f"{D}.advance(20)")
            check("ghost_missed_once_at_visible_end", s["holes"][5]["type"] is None and s["missed"] == 1 and s["combo"] == 0, [s["clock"], s["holes"][5]["type"], s["missed"], s["combo"]])
            # 세대 검증: 탭 → 새 출현 → 다시 탭 → 140ms 클리어는 마지막 탭 기준
            s = tap_hole(pg, "rabbit", 6)  # tap, clearAt = +140
            s = pg.evaluate(f"{D}.advance(60)")
            s = tap_hole(pg, "gold", 6)  # 새 gold를 140ms 안에 즉시 탭 → clearAt = clock+140
            s = pg.evaluate(f"{D}.advance(90)")  # 첫 탭 기준 150ms 경과, 마지막 탭 기준 90ms
            check("ghost_last_tap_clear_respected", s["holes"][6]["type"] is None and ("hit" in s["holes"][6]["classes"]) and s["golds"] == 1, [s["clock"], s["holes"][6]["classes"], s["golds"]])
            s = pg.evaluate(f"{D}.advance(60)")
            check("ghost_last_tap_clears_at_140", "hit" not in s["holes"][6]["classes"], s["holes"][6]["classes"])

            # ══════════════ 6) 자연 스폰 간격 (850ms→650→480) ══════════════
            js(pg, f"{D}.toLobby()"); js(pg, f"{D}.setAuto({{spawn:true}})"); js(pg, f"{D}.startGame()")
            s = snap(pg)
            check("natural_first_spawn_immediate", s["spawns"] == 1 and s["upCount"] == 1 and s["nextSpawnAt"] == 850, [s["spawns"], s["upCount"], s["nextSpawnAt"]])
            s = pg.evaluate(f"{D}.advance(840)")
            check("natural_no_spawn_at_840", s["spawns"] == 1, [s["clock"], s["spawns"]])
            s = pg.evaluate(f"{D}.advance(20)")
            check("natural_spawn_at_850", s["spawns"] == 2 and s["nextSpawnAt"] == 1700, [s["clock"], s["spawns"], s["nextSpawnAt"]])
            # 30초 완주 (자연 스폰): 스폰 수 ~48회 · 탭 0 → 점수 0
            s = pg.evaluate(f"{D}.advance(31000)")
            facts["natural_full_round"] = {k: s[k] for k in ["mode", "clock", "spawns", "score", "missed", "resultHidden"]}
            check("natural_full_30s_finish", s["mode"] == "over" and s["resultHidden"] is False and s["score"] == 0 and 44 <= s["spawns"] <= 52, [s["mode"], s["spawns"], s["score"]])
            check("natural_full_no_stuck_holes", s["upCount"] == 0, s["upCount"])

            # ══════════════ 7) 30초 완주 · 등급 · 기록 · 결과 카드 ══════════════
            js(pg, f"{D}.resetRecords()")
            js(pg, f"{D}.toLobby()")
            js(pg, f"{D}.setManual(true)"); js(pg, f"{D}.setAuto({{spawn:false}})")
            s = js(pg, f"{D}.startGame()")
            # 계획: rabbit×4 = 40 → 5번째 ×2 +20 = 60 → gold 6번째 ×2 +60 = 120 → rabbit 7,8,9 ×2 +60 = 180
            #       → rabbit 10번째 ×3 +30 = 210 → gold 11번째 ×3 +90 = 300 → rabbit 12번째 ×3 +30 = 330 (⛳ 보기왕 수제자)
            for i in range(4):
                s = tap_hole(pg, "rabbit", i)
            s = tap_hole(pg, "rabbit", 4)   # combo 5
            s = tap_hole(pg, "gold", 5)     # combo 6
            for i in range(3):
                s = tap_hole(pg, "rabbit", 6 + i)  # combo 7,8,9
            s = tap_hole(pg, "rabbit", 0)   # combo 10
            s = tap_hole(pg, "gold", 1)     # combo 11
            s = tap_hole(pg, "rabbit", 2)   # combo 12
            facts["planned_round_score"] = {"score": s["score"], "combo": s["combo"], "catches": s["catches"], "golds": s["golds"], "clock": s["clock"]}
            check("planned_round_330", s["score"] == 330 and s["combo"] == 12 and s["catches"] == 10 and s["golds"] == 2, [s["score"], s["combo"], s["catches"], s["golds"]])
            remain = max(0, 30000 - s["clock"])
            s = pg.evaluate(f"{D}.advance({remain})")
            facts["finish"] = {k: s[k] for k in ["mode", "score", "finished", "msg", "resultHidden", "gameHidden", "lobbyHidden", "bestText", "bestChip"]}
            check("finish_at_30s", s["mode"] == "over" and s["finished"] is True and s["resultHidden"] is False and s["gameHidden"] is True and s["lobbyHidden"] is True, [s["mode"], s["finished"], s["resultHidden"]])
            check("finish_time_zero", s["time"] == "⏱ 0.0초", s["time"])
            r = s["result"]
            check("result_grade_330", r and r["score"] == 330 and r["grade"] == "보기왕 수제자" and r["gradeEmoji"] == "⛳" and r["newBest"] is True and r["bestScore"] == 330 and r["prevBest"] == 0, r)
            check("result_msg_new_best", s["msg"] == "🎉 신기록! 330점 — ⛳ 보기왕 수제자", s["msg"])
            check("finish_holds_after_8s", pg.evaluate(f"{D}.advance(8000)")["score"] == 330 and snap(pg)["result"]["score"] == 330, None)
            rec = s["records"]
            facts["records_after_1"] = rec
            check("records_saved_330", rec and rec["bestScore"] == 330 and rec["best"] == 330 and rec["lastScore"] == 330 and rec["last"] == 330 and rec["plays"] == 1 and rec["bestCombo"] == 12 and rec["bestCatches"] == 10 and rec["bestGolds"] == 2 and rec["grade"] == "보기왕 수제자" and len(rec["history"]) == 1 and rec["history"][0]["score"] == 330, rec)
            db = s["deviceBoard"]
            check("device_board_saved_kst", len(db) == 1 and db[0]["score"] == 330 and len(db[0]["date"]) == 10 and db[0]["date"] == js(pg, f"{D}.kstDate()"), db)
            check("best_chip_updated", s["bestChip"] == "🏆 MY BEST 330점" and "최고 330점" in s["bestText"], [s["bestChip"], s["bestText"]])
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
            check("result_ui_values", res_ui["grade"] == "⛳ 보기왕 수제자" and res_ui["score"].startswith("330") and res_ui["ribbonHidden"] is False and "NEW BEST" in res_ui["ribbon"] and res_ui["catches"] == "10개" and res_ui["golds"] == "2개" and res_ui["combo"] == "12연속" and res_ui["best"] == "330점" and res_ui["canvasW"] == 1080 and res_ui["canvasH"] == 1350, res_ui)
            check("result_note_text", "눈토끼 잡는 손놀림이 살아났어요!" in res_ui["note"] and "잡은 눈토끼 10개(황금 2개)" in res_ui["note"] and "최고 콤보 12연속" in res_ui["note"] and "이전 0점" in res_ui["note"], res_ui["note"])
            pg.wait_for_timeout(200)
            shot(pg, "result_375.png", full=True)
            data_url = js(pg, f"{D}.resultCardDataURL()")
            card_bytes = base64.b64decode(data_url.split(",", 1)[1])
            open(os.path.join(SHOT_DIR, "result_card_1080x1350.png"), "wb").write(card_bytes)
            im = Image.open(io.BytesIO(card_bytes))
            check("result_card_1080x1350_png", im.size == (1080, 1350) and len(card_bytes) > 30000 and data_url.startswith("data:image/png;base64,"), [im.size, len(card_bytes)])

            # 다시 도전 → 리셋 확인
            s = js(pg, f"{D}.retry()")
            check("retry_resets_round", s["mode"] == "playing" and s["score"] == 0 and s["combo"] == 0 and s["time"] == "⏱ 30.0초" and s["finished"] is False and s["upCount"] == 0 and s["btnText"] == "플레이 중…" and s["msg"] == "눈토끼를 잡아라!", [s["mode"], s["score"], s["time"], s["msg"]])
            check("retry_keeps_best", s["bestChip"] == "🏆 MY BEST 330점" and s["records"]["bestScore"] == 330, s["bestChip"])
            # 2판째 낮은 점수 50 → Math.max 유지
            tap_hole(pg, "rabbit", 0); tap_hole(pg, "rabbit", 1)
            s = tap_hole(pg, "gold", 2)  # combo 3 ×1: rabbit 10 + rabbit 10 + gold 30 = 50
            facts["round2_score"] = s["score"]
            s = pg.evaluate(f"{D}.advance({max(0, 30000 - s['clock'])})")
            rec2 = s["records"]
            facts["records_after_2"] = rec2
            check("round2_score_50", s["score"] == 50 and rec2["plays"] == 2, [s["score"], rec2["plays"]])
            check("round2_mathmax_kept", s["result"]["newBest"] is False and s["result"]["bestScore"] == 330 and s["result"]["prevBest"] == 330 and rec2["bestScore"] == 330 and rec2["best"] == 330 and rec2["lastScore"] == 50 and rec2["plays"] == 2 and len(rec2["history"]) == 2 and rec2["history"][0]["score"] == 330 and rec2["history"][1]["score"] == 50, [s["result"]["newBest"], rec2["bestScore"], rec2["lastScore"], rec2["plays"], len(rec2["history"])])
            db2 = s["deviceBoard"]
            check("device_board_top5_sorted", len(db2) == 2 and db2[0]["score"] == 330 and db2[1]["score"] == 50, db2)
            check("ribbon_hidden_on_non_best", js(pg, "document.getElementById('bestRibbon').hidden") is True, None)

            # 중도 종료(giveUp): aborted true, 기록 저장
            s = js(pg, f"{D}.retry()")
            s = tap_hole(pg, "rabbit", 0)
            s = js(pg, f"{D}.giveUp()")
            check("giveup_aborted", s["mode"] == "over" and s["result"]["aborted"] is True and s["result"]["score"] == 10 and s["score"] == 10, [s["mode"], s["result"]["aborted"], s["score"]])
            check("giveup_note_midway", js(pg, "document.getElementById('resNote').textContent").find("중도 종료") >= 0, None)
            rec3 = s["records"]
            check("giveup_counts_play", rec3["plays"] == 3 and rec3["bestScore"] == 330 and rec3["lastScore"] == 10, [rec3["plays"], rec3["bestScore"], rec3["lastScore"]])

            # 새로고침 후 기록 유지
            pg.reload(wait_until="load"); pg.wait_for_timeout(600)
            s = snap(pg)
            check("reload_keeps_record", s["bestChip"] == "🏆 MY BEST 330점" and s["records"]["bestScore"] == 330 and s["bestText"].startswith("최고 330점") and "최근 10점" in s["bestText"] and "3판" in s["bestText"], [s["bestChip"], s["bestText"]])
            board_text = js(pg, "document.getElementById('board').innerText.replace(/\\s+/g,' ')")
            check("lobby_device_board_rendered", "330점" in board_text and "50점" in board_text and "10점" in board_text and "👑" in board_text, board_text)
            check("lobby_best_grid_3cells", js(pg, "document.querySelectorAll('#bestGrid .best-cell').length") == 3, None)
            # Muse 단독 저장 위치(pg_records_v1.snow_rabbit) 호환 읽기
            legacy = js(pg, """(() => {
              localStorage.setItem('pg_records_v1', JSON.stringify({snow_rabbit: {best: 410, plays: 2, last: 120}}));
              return null;
            })()""")
            pg.reload(wait_until="load"); pg.wait_for_timeout(400)
            s = snap(pg)
            check("legacy_top_level_record_compat", s["bestChip"] == "🏆 MY BEST 410점" and s["records"]["bestScore"] == 410 and s["records"]["plays"] == 2, [s["bestChip"], s["records"]])
            js(pg, f"{D}.resetRecords()")

            # ══════════════ 8) 커뮤니티 랭킹 (PlaygroundAuth) ══════════════
            auth = js(pg, """(async () => {
              const A = window.PlaygroundAuth;
              const b = A.BOARDS.snow_rabbit;
              const guestRes = await A.reportResult({ boardId: 'snow_rabbit', score: 330, meta: { max_combo: 12, catches: 10, golds: 2, grade: '보기왕 수제자' } });
              return { version: A.VERSION, hasBoard: !!b, board: b, guestStatus: guestRes && guestRes.status,
                hasReport: typeof A.reportResult === 'function', hasRender: typeof A.renderLeaderboard === 'function' };
            })()""")
            facts["auth"] = auth
            check("auth_board_registered", auth["hasBoard"] is True and auth["board"]["game"] == "snow_rabbit" and auth["board"]["kind"] == "score" and auth["board"]["mode"] == "all" and "눈토끼 잡기" in auth["board"]["label"], auth["board"])
            check("auth_report_guest_status", auth["guestStatus"] == "guest", auth["guestStatus"])
            check("auth_api_present", auth["hasReport"] and auth["hasRender"], auth)
            check("game_body_pg_game_attr", js(pg, "document.body.getAttribute('data-pg-game')") == "snow_rabbit", None)
            pg.click("#openRankBtn"); pg.wait_for_timeout(900)
            modal = js(pg, """(() => ({ open: !document.getElementById('rankModal').hidden, title: document.getElementById('rankModalTitle').textContent,
              listText: document.getElementById('globalList').innerText.replace(/\\s+/g,' ').slice(0, 200),
              items: document.querySelectorAll('#globalList .rec-item').length, empty: document.querySelectorAll('#globalList .rec-empty').length }))()""")
            facts["rank_modal"] = modal
            check("rank_modal_opens", modal["open"] is True and "눈토끼 잡기" in modal["title"], [modal["open"], modal["title"]])
            check("rank_modal_renders_list", modal["items"] >= 0 and (modal["items"] > 0 or modal["empty"] >= 1), [modal["items"], modal["empty"], modal["listText"]])
            shot(pg, "rank_modal_375.png")
            pg.click("#closeRankBtn"); pg.wait_for_timeout(200)
            check("rank_modal_closes", js(pg, "document.getElementById('rankModal').hidden") is True, None)
            check("game_errors_0_after_all", len(bag.console_errors) == 0 and len(bag.page_errors) == 0, [bag.console_errors[:3], bag.page_errors[:3]])
            ctx.close()
            facts["game_sha256"] = hashlib.sha256(http_get(GAME_URL)[1]).hexdigest()

            # ══════════════ 9) 실시간 rAF + 실제 탭 (터치·마우스) ══════════════
            ctx_rt = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            pr = ctx_rt.new_page(); bag_rt = Bag(); bag_rt.attach(pr)
            pr.goto(GAME_URL, wait_until="load"); pr.wait_for_timeout(600)
            pr.click("#startBtn"); pr.wait_for_timeout(1200)
            st = snap(pr)
            facts["realtime_1_2s"] = {k: st[k] for k in ["mode", "time", "upCount", "btnText", "spawns"]}
            check("rt_time_ticks", st["mode"] == "playing" and st["time"] != "⏱ 30.0초" and st["time"].startswith("⏱ 2"), st["time"])
            check("rt_spawns_items", st["upCount"] >= 1, st["upCount"])
            # 실제 마우스 탭: 위에 올라온 구멍 하나를 클릭
            up_info = pr.evaluate("""(() => { const snap=window.__snowDebug.snapshot(); const i=snap.holes.findIndex(h=>h.type); if(i<0) return null;
              const el=document.querySelectorAll('#grid .hole')[i]; const r=el.getBoundingClientRect();
              return {i, x:r.left+r.width/2, y:r.top+r.height/2, type:snap.holes[i].type}; })()""")
            before = snap(pr)
            if up_info:
                pr.mouse.click(up_info["x"], up_info["y"]); pr.wait_for_timeout(120)
                after = snap(pr)
                changed = (after["score"] != before["score"]) or (after["combo"] != before["combo"]) or (after["ices"] != before["ices"])
                facts["rt_mouse_tap"] = {"up": up_info, "before": {"score": before["score"], "combo": before["combo"], "ices": before["ices"]}, "after": {"score": after["score"], "combo": after["combo"], "ices": after["ices"]}, "msg": after["msg"]}
                check("rt_mouse_tap_registered", changed and (after["msg"] in ["🐰 잡았다!", "🐇 황금 토끼!", "🧊 얼음! 콤보 초기화"]), facts["rt_mouse_tap"])
            else:
                check("rt_mouse_tap_registered", False, "no up hole")
            # 실제 터치 탭 (다음 출현을 잠깐 기다렸다가)
            try:
                pr.wait_for_function("window.__snowDebug.snapshot().holes.some(h => h.type !== null)", timeout=2500)
            except Exception:
                pass
            up_info2 = pr.evaluate("""(() => { const snap=window.__snowDebug.snapshot(); const i=snap.holes.findIndex(h=>h.type); if(i<0) return null;
              const el=document.querySelectorAll('#grid .hole')[i]; const r=el.getBoundingClientRect();
              return {i, x:r.left+r.width/2, y:r.top+r.height/2, type:snap.holes[i].type}; })()""")
            before2 = snap(pr)
            if up_info2:
                pr.touchscreen.tap(up_info2["x"], up_info2["y"]); pr.wait_for_timeout(120)
                after2 = snap(pr)
                changed2 = (after2["score"] != before2["score"]) or (after2["combo"] != before2["combo"]) or (after2["ices"] != before2["ices"]) or (after2["msg"] != before2["msg"])
                facts["rt_touch_tap"] = {"up": up_info2, "before": {"score": before2["score"], "combo": before2["combo"], "ices": before2["ices"], "msg": before2["msg"]}, "after": {"score": after2["score"], "combo": after2["combo"], "ices": after2["ices"], "msg": after2["msg"]}}
                check("rt_touch_tap_registered", changed2, facts["rt_touch_tap"])
            else:
                check("rt_touch_tap_registered", False, "no up hole")
            # CSS: hole touch-action manipulation · user-select 없음
            css = js(pr, """(() => { const c = getComputedStyle(document.querySelector('#grid .hole'));
              const st = [...document.querySelectorAll('style')].map(e=>e.textContent).join(' ');
              return { ta: c.touchAction, us: c.userSelect, calloutRule: st.indexOf('-webkit-touch-callout:none') >= 0 }; })()""")
            facts["hole_css"] = css
            check("rt_hole_touch_action", css["ta"] == "manipulation", css["ta"])
            check("rt_field_touch_callout_none", css["calloutRule"] is True, css)
            # 종료 버튼 → 결과 (중도 종료)
            pr.click("#exitBtn"); pr.wait_for_timeout(400)
            s = snap(pr)
            check("rt_exit_ends_round", s["mode"] == "over" and s["resultHidden"] is False and s["result"]["aborted"] is True, [s["mode"], s["resultHidden"]])
            check("rt_errors_0", len(bag_rt.console_errors) == 0 and len(bag_rt.page_errors) == 0, [bag_rt.console_errors[:3], bag_rt.page_errors[:3]])
            ctx_rt.close()

            # ══════════════ 10) 1280×800 데스크톱 ══════════════
            ctx5 = browser.new_context(viewport={"width": 1280, "height": 800})
            p5 = ctx5.new_page(); bag5 = Bag(); bag5.attach(p5)
            p5.goto(GAME_URL, wait_until="load"); p5.wait_for_timeout(600)
            d1 = js(p5, "({sw: document.documentElement.scrollWidth, iw: innerWidth})")
            check("desktop_lobby_no_hscroll", d1["sw"] <= d1["iw"] + 1, d1)
            shot(p5, "lobby_1280.png")
            p5.click("#startBtn"); p5.wait_for_timeout(300)
            lay3 = js(p5, """(() => { const f = document.getElementById('field'); const r = f.getBoundingClientRect(); const b = document.getElementById('btn').getBoundingClientRect();
              const g = document.getElementById('grid').getBoundingClientRect(); const s = window.__snowDebug.snapshot();
              return { sw: document.documentElement.scrollWidth, iw: innerWidth, sh: document.documentElement.scrollHeight, ih: innerHeight,
                fieldW: Math.round(r.width), fieldH: Math.round(r.height), gridW: Math.round(g.width), gridH: Math.round(g.height),
                btnIn: b.top >= 0 && b.bottom <= innerHeight + 1, up: s.upCount }; })()""")
            facts["desktop_play"] = lay3
            check("desktop_play_layout", lay3["sw"] <= lay3["iw"] + 1 and lay3["fieldW"] <= 660 and 420 <= lay3["fieldH"] <= 460 and abs(lay3["gridH"] - 420) <= 2 and lay3["btnIn"] is True and lay3["up"] >= 1, lay3)
            check("desktop_play_one_screen", lay3["sh"] <= lay3["ih"] + 1, [lay3["sh"], lay3["ih"]])
            shot(p5, "play_1280.png")
            check("desktop_errors_0", len(bag5.console_errors) == 0 and len(bag5.page_errors) == 0, [bag5.console_errors[:2], bag5.page_errors[:2]])
            ctx5.close()

            # ══════════════ 11) 허브 LIVE 13 · 카드 · 진입 · 기록 하이라이트 ══════════════
            ctx6 = browser.new_context(viewport={"width": 1280, "height": 800})
            p6 = ctx6.new_page(); bag6 = Bag(); bag6.attach(p6)
            p6.goto(HUB_URL + "#game-snow-rabbit", wait_until="load"); p6.wait_for_timeout(900)
            hub = js(p6, """(() => { const img = document.querySelector('.dt-media img');
              return { stats: document.getElementById('hubStats').textContent, dsum: document.getElementById('drawerSummary').textContent,
                filters: [...document.querySelectorAll('.hh-filter')].map(e=>e.textContent.replace(/\\s+/g,' ').trim()),
                title: document.querySelector('.dt-title')?.textContent, badges: [...document.querySelectorAll('.dt-head .dt-badge')].map(e=>e.textContent),
                cta: document.querySelector('.dt-cta')?.innerText.replace(/\\s+/g,' ').trim(), ctaHref: document.querySelector('.dt-cta')?.getAttribute('href'),
                hook: document.querySelector('.dt-hook')?.textContent,
                imgOk: !!img && img.complete && img.naturalWidth === 640 && img.getAttribute('src') === 'assets/home/thumb-snow-rabbit.webp',
                sw: document.documentElement.scrollWidth, iw: innerWidth, rankBtn: !!document.querySelector('.dt-sub [data-act=rank]'),
                arcadeNav: [...document.querySelectorAll('#railNav .nav-group')].filter(g=>g.dataset.cat==='arcade').map(g=>g.querySelector('.ng-count')?.textContent),
                rail: [...document.querySelectorAll('#railNav .nav-item[data-type=game]')].filter(e=>!e.hidden).map(e=>e.getAttribute('data-id')),
                shadowWorm: document.body.innerText.includes('그림자 지렁이') }; })()""")
            facts["hub_1280"] = hub
            check("hub_stats_live13", "LIVE 13" in hub["stats"] and "준비중 16" in hub["stats"] and "LIVE 13" in hub["dsum"] and "준비중 16" in hub["dsum"], [hub["stats"], hub["dsum"]])
            check("hub_filters_29_13", any("전체 29" in f for f in hub["filters"]) and any("LIVE만 13" in f for f in hub["filters"]) and any("도구함 7" in f for f in hub["filters"]), hub["filters"])
            check("hub_card_snow_rabbit", hub["title"] == "보기왕 눈토끼 잡기" and "LIVE" in hub["badges"] and "아케이드 4번째 LIVE" in hub["badges"], [hub["title"], hub["badges"]])
            check("hub_card_hook", "눈구멍에서 튀어나오는 눈토끼를 빠르게 탭" in (hub["hook"] or ""), (hub["hook"] or "")[:80])
            check("hub_card_cta_thumb", "지금 플레이" in (hub["cta"] or "") and hub["ctaHref"] == "snow-rabbit.html" and hub["imgOk"] is True, [hub["cta"], hub["ctaHref"], hub["imgOk"]])
            check("hub_card_rank_button", hub["rankBtn"] is True)
            check("hub_arcade_live_4_of_6", hub["arcadeNav"] == ["LIVE 4/6"], hub["arcadeNav"])
            check("hub_placeholder_shadow_worm_converted", hub["shadowWorm"] is False, None)
            check("hub_1280_no_hscroll", hub["sw"] <= hub["iw"] + 1, [hub["sw"], hub["iw"]])
            check("hub_1280_errors_0", len(bag6.console_errors) == 0 and len(bag6.page_errors) == 0 and len(bag6.bad_responses) == 0, [bag6.console_errors[:3], bag6.page_errors[:3], bag6.bad_responses[:3]])
            shot(p6, "hub_1280.png")
            p6.click('.hh-filter[data-filter="live"]'); p6.wait_for_timeout(300)
            live_only = js(p6, "[...document.querySelectorAll('#railNav .nav-item[data-type=game]')].filter(b => !b.hidden && b.offsetParent !== null).map(b => b.getAttribute('data-id'))")
            check("hub_live_filter_13", len(live_only) == 13 and "snow-rabbit" in live_only and "hotpack-catch" in live_only and "putting-distance" in live_only and "pixel-pic" not in live_only and "shadow-worm" not in live_only, live_only)
            # 허브 → 게임 진입 + module_enter
            p6.goto(HUB_URL + "#game-snow-rabbit", wait_until="load"); p6.wait_for_timeout(700)
            p6.click("#enter-snow-rabbit"); p6.wait_for_load_state("load"); p6.wait_for_timeout(700)
            facts["hub_enter_url"] = p6.url
            check("hub_cta_navigates", p6.url.endswith("snow-rabbit.html") and "눈토끼" in p6.title(), p6.url)
            me = js(p6, "(window.dataLayer||[]).filter(a=>a&&a[0]==='event'&&a[1]==='module_enter').map(a=>a[2]||{})")
            facts["module_enter"] = me
            droot = js(p6, "(window.dataLayer||[]).filter(a=>a&&a[0]==='event'&&a[1]==='module_enter').map(a=>JSON.stringify(a[2]||{}))")
            check("hub_module_enter_event", len(me) == 1 and 'snow_rabbit' in droot[0], droot)
            p6.click(".pg-top .nav-link"); p6.wait_for_load_state("load"); p6.wait_for_timeout(600)
            check("game_hub_link_back", "/playground/" in p6.url and "snow-rabbit" not in p6.url, p6.url)
            ctx6.close()

            # 허브 내 최고기록 하이라이트 (로컬 pg_records_v1 주입)
            ctx7 = browser.new_context(viewport={"width": 1280, "height": 800})
            p7 = ctx7.new_page(); bag7 = Bag(); bag7.attach(p7)
            p7.goto(HUB_URL, wait_until="load"); p7.wait_for_timeout(500)
            p7.evaluate("""localStorage.setItem('pg_records_v1', JSON.stringify({games:{snow_rabbit:{best:900, bestScore:900, last:900, lastScore:900, plays:3, bestCombo:14, bestCatches:34, bestGolds:5, grade:'눈토끼 사냥왕', bestDate:'2026-12-30T08:00:00.000Z', history:[{score:900,combo:14,catches:34,date:'2026-12-30T08:00:00.000Z'}]}}}))""")
            p7.goto(HUB_URL + "#game-snow-rabbit", wait_until="load"); p7.wait_for_timeout(800)
            recp = js(p7, "document.querySelector('#detail .dt-rec')?.innerText.replace(/\\s+/g,' ')")
            facts["hub_record_block"] = recp
            check("hub_record_rows_snow_rabbit", recp and "900점" in recp and "눈토끼 사냥왕" in recp and "최고 콤보" in recp and "14연속" in recp and "3판" in recp, recp)
            # 허브 모바일 375
            ctx8 = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            p8 = ctx8.new_page(); bag8 = Bag(); bag8.attach(p8)
            p8.goto(HUB_URL + "#game-snow-rabbit", wait_until="load"); p8.wait_for_timeout(800)
            h8 = js(p8, "({sw: document.documentElement.scrollWidth, iw: innerWidth, stats: document.getElementById('hubStats').textContent, has: document.body.innerText.includes('보기왕 눈토끼 잡기'), imgW: document.querySelector('.dt-media img')?.naturalWidth})")
            facts["hub_375"] = h8
            check("hub_375_ok", h8["sw"] <= h8["iw"] + 1 and "LIVE 13" in h8["stats"] and h8["has"] and h8["imgW"] == 640, h8)
            shot(p8, "hub_375.png")
            check("hub_375_errors_0", len(bag8.console_errors) == 0 and len(bag8.page_errors) == 0, [bag8.console_errors[:2], bag8.page_errors[:2]])
            ctx8.close(); ctx7.close()

            # ══════════════ 12) about · sitemap · 규칙 파일 · 동결 해시 ══════════════
            try:
                st_ab, ab_body = http_get(ABOUT_URL); ab_txt = ab_body.decode("utf-8", "ignore")
            except Exception:
                st_ab, ab_txt = 0, ""
            check("about_live13_and_link", st_ab == 200 and "LIVE 13종" in ab_txt and "snow-rabbit.html" in ab_txt and "보기왕 눈토끼 잡기" in ab_txt, st_ab)
            try:
                st_sm, sm_body = http_get(SITEMAP_URL); sm_txt = sm_body.decode("utf-8", "ignore")
            except Exception:
                st_sm, sm_txt = 0, ""
            check("sitemap_has_snow_rabbit", "playground/snow-rabbit.html" in sm_txt and "2026-12-30" in sm_txt, st_sm)
            try:
                st_game, game_body = http_get(GAME_URL); game_txt = game_body.decode("utf-8", "ignore")
            except Exception:
                st_game, game_txt = 0, ""
            check("game_http_200", st_game == 200 and "snow_rabbit" in game_txt and "보기왕 눈토끼 잡기" in game_txt, st_game)
            check("game_html_no_internal_notes", all(x not in game_txt for x in ["피클", "플러스원", "공통 모듈 연결"]), None)
            check("game_html_has_shared_wiring", 'data-pg-game="snow_rabbit"' in game_txt and "playground-auth.js" in game_txt and "playground-shared.js" in game_txt, None)
            facts["game_http_sha256"] = hashlib.sha256(game_body).hexdigest() if st_game == 200 else ""
            live_pages = ["brain-snap.html", "swing-memory.html", "putting-distance.html", "neon-ladder.html", "bomb-timer.html", "tail-cut-snake.html", "classic-snake.html", "sweet-potato-volley.html", "newyear-card.html", "stopwatch-5s.html", "bungeoppang-flip.html", "hotpack-catch.html", "snow-rabbit.html"]
            bad_links = []
            for lp in live_pages:
                try:
                    st_lp, _ = http_get(BASE + lp)
                    if st_lp != 200:
                        bad_links.append([lp, st_lp])
                except Exception as e:
                    bad_links.append([lp, str(e)[:40]])
            check("all_13_live_pages_200", len(bad_links) == 0, bad_links)
            try:
                st_pr, _ = http_get(PRIVACY_URL); check("privacy_http_200", st_pr == 200, st_pr)
            except Exception as e:
                check("privacy_http_200", False, str(e)[:60])

            if not BASE_URL:
                rules = open(os.path.join(HERE, "firestore.rules"), encoding="utf-8").read()
                check("firestore_rules_snow_rabbit", "b == 'snow_rabbit'" in rules and "snow_rabbit" in rules.split("function isScoreBoard")[1].split("function isLadderBoard")[0], None)
                frozen_bad = []
                for rel, want in FROZEN_FILES.items():
                    got = sha256_file(os.path.join(REPO_ROOT, rel))
                    if got != want:
                        frozen_bad.append([rel, got[:12], want[:12]])
                check("frozen_files_unchanged", len(frozen_bad) == 0, frozen_bad)
                facts["frozen_checked"] = len(FROZEN_FILES)
            # 홈 데이터 집계 가드 (로컬·라이브 모두 허브 페이지에서 확인)
            ctx9 = browser.new_context(viewport={"width": 1280, "height": 800})
            p9 = ctx9.new_page(); p9.goto(HUB_URL, wait_until="load"); p9.wait_for_timeout(600)
            hd = js(p9, "(() => { const m = window.PLAYGROUND_HOME.modules; return {total: m.length, live: m.filter(x=>x.status==='live').length, soon: m.filter(x=>x.status==='soon').length, sr: m.filter(x=>x.id==='snow-rabbit').map(x=>({status:x.status,href:x.href,moduleKey:x.moduleKey})), sw: m.some(x=>x.id==='shadow-worm') }; })()")
            facts["home_data"] = hd
            check("home_data_counts_29_13_16", hd["total"] == 29 and hd["live"] == 13 and hd["soon"] == 16 and hd["sr"] == [{"status": "live", "href": "snow-rabbit.html", "moduleKey": "snow_rabbit"}] and hd["sw"] is False, hd)
            ctx9.close()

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
