#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 Day9 「보기왕 새해 종 치기」(playground/newyear-bell.html) + 허브 LIVE 14 로컬·라이브 전수 검증 (Playwright)

검증 항목 (AI 팀 게시판 대화 1492~1494행 · Muse 제작본 + 제미나이 교차검토 보완 4건)
  · 공통: JS 콘솔·페이지 에러 0 / 375·667·1280 가로 스크롤 0 / 같은 출처 4xx 0 / AdSense head·privacy 푸터·adMode=own / 100% 무제한·게스트
  · 첫 화면: 규칙 한 줄·3단계 난이도 미리보기(3칸)·시작 버튼·내 최고기록·기기 리더보드·커뮤니티 랭킹 버튼·guide 섹션
  · 카피: 내부 용어 0('피클'·'플러스원'·'제미나이'·'Muse') · '퍼펙트 +30점'·'+15점'·'(5연속 ×2 · 10연속 ×3)'·'콤보 초기화'
  · 난이도 3단계: 0~10초 속도 0.55·폭 22% → 10~20초 0.80·16% → 20~30초 1.05·12% (경계 10·20초)
  · 판정: 퍼펙트(한가운데 w/6) +30 · 황금 구간(w/2) +15 · 빗나감 콤보 초기화 · 콤보 ×2(5연속)·×3(10연속) · 450ms 연타 잠금
  · 제미나이 보완 ① zoneW 상태 변수: 구간 전환(10·20초) 직후 화면 폭(22%·16%)으로 판정, 탭 후 새 폭(16%·12%)으로 전환
  · 제미나이 보완 ② finish() endedAt + 700ms 재시작 쿨다운(즉시 startGame/retry 차단, 750ms 후 허용)
  · 제미나이 보완 ③ localStorage.setItem try/catch(저장 예외에도 무장애) ④ #bell 터치→tap() 연결(실제 탭 실측)
  · 등급 4단계: 350/650/1000 경계(🏌️ 워밍업 단계 / ⛳ 보기왕 수제자 / 🔔 타이밍 고수 / 👑 제야의 종 장인)
  · 30초 완주: 결과 화면·1080×1350 PNG 카드·NEW BEST·요약 4칸·다시 도전 리셋·중도 종료
  · 기록: pg_records_v1.games.newyear_bell(best·bestScore·last·plays·bestCombo·history) Math.max 병합 · pg_board_newyear_bell TOP5 · KST 날짜 · 새로고침 유지 · Muse 단독 저장 위치 호환
  · 커뮤니티 랭킹: PlaygroundAuth BOARDS.newyear_bell 등록·리더보드 모달 로드·reportResult guest 응답
  · 허브: LIVE 14 · 준비중 15(총 29) · 박자·반응 LIVE 4/6 · newyear-bell 카드·썸네일 640×480 · 랭킹 버튼 · 내 최고기록 행 · 진입 module_enter
  · 소개·sitemap 링크 / firestore.rules · 동결: 기존 LIVE 13종·guide 4종·공용 자산·privacy·ads.txt·루트 index sha256 불변

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_newyear_bell.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_newyear_bell.py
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
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-newyear-bell-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-newyear-bell-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8798)
BASE_URL = os.environ.get("PG_BASE_URL")
if BASE_URL:
    BASE = BASE_URL if BASE_URL.endswith("/") else BASE_URL + "/"
else:
    BASE = f"http://127.0.0.1:{PORT}/playground/"

GAME_URL = BASE + "newyear-bell.html"
HUB_URL = BASE
SITE_BASE = BASE.replace("/playground/", "/")
PRIVACY_URL = SITE_BASE + "privacy.html"
SITEMAP_URL = SITE_BASE + "sitemap.xml"
ABOUT_URL = BASE + "about.html"

D = "window.__newyearDebug"

BAD_COPY = ["피클", "플러스원", "제미나이", "Muse", "배포 시", "잭팟", "환전", "도박", "현금 보상", "티켓이 부족"]
REQ_COPY = ["무료 오락용", "유료 결제 없음", "현금/상품/경품 없음", "개인정보 직접 수집 없음"]

# 2026-12-31 업무115(db42e97) 배포 시점 sha256 — Day9에서 무변경이어야 하는 파일(기존 LIVE 13종 + guide 4종 + 공용 + privacy/ads/루트 index)
FROZEN_FILES = {
    "playground/brain-snap.html": "702bd8c1fc42ac9c4a1b1deda1993ab7a64f55bf47deaad30d5d0122692d4a92",
    "playground/brain-levels.js": "b0a34d2c62c5c787a6ff2703a0a8705ea1af60296b6e83fb3b4b03191febdf6e",
    "playground/neon-ladder.html": "f7f1fb5e5a72bb06170475569d224d99495c7b23eb2a1d881056de611958e117",
    "playground/tail-cut-snake.html": "65237af6b3c3c4854ab5cc23d00db370a8346fb977f661a79d949228579db505",
    "playground/classic-snake.html": "b7195358ec576104971eb9844477dca546f68134191d9ff939415305157a6277",
    "playground/stopwatch-5s.html": "a3ee38dad74ea7a012bdc06879c2709921ed77ecab6d94416abedef8aa978d17",
    "playground/newyear-card.html": "7da4de2c2185e3b462b703dfdf593b04d79443bd6bee1f2335739d690a9c7c25",
    "playground/bomb-timer.html": "2608f7d396edab366d95745e3e1fcfe947ef24b90b847085efc104bc9e71e666",
    "playground/sweet-potato-volley.html": "62a73a9ac976d876d5b3917e8e96fc8ff7e1f7c7df5a286d4caf6ca01eb2ee85",
    "playground/bungeoppang-flip.html": "f369ac672d19f32e4345a36017774b0cc0204e363ffc2eaaa39c588f422cadfd",
    "playground/swing-memory.html": "4b3ef331b92cfd8088c3115328cb8c5451d2bdf0fe00cbe99802ac48f0a5d3d3",
    "playground/putting-distance.html": "8443cc81deac2d7afbd58479fcb4637462c0dc7802585c2839b0c7d480074cae",
    "playground/hotpack-catch.html": "6b0d16ba7c8ad4f6b981b6b5b4314d13ec7d192fa1458003993c8d4bae3235c5",
    "playground/snow-rabbit.html": "ddbbd1a4eb3bd589a26cb8ebdc126d4ef73ccb91089720f7652a2ff371e2fa00",
    "playground/guide-bogeyking.html": "e085818da3d95c1ff3c70e3199ebd06f1ffc8124074298a4e33424934b3e95ba",
    "playground/guide-golf.html": "895daba3eed4aac41e2e987f5f262aa58641826475aff4f38c6abf6530ef558f",
    "playground/guide-winter.html": "2beb919b89d4bf7a3d4427e8918ff72710615e797b5f34877e963a287c34ccb3",
    "playground/guide-devnotes.html": "aed471a095195a6d65df54ccda2aa756cb3ff69b0263fe284f36b142f42e41b5",
    "playground/contact.html": "b1f2b9749bd159b6e44675a7cd00c52c4f512609fc8489dd7266def305beef45",
    "playground/assets/playground-shared.js": "891e63aecc3ece89de1ad51e24ba23b29c066583d99376be5c4cdfcd93ee829c",
    "playground/assets/playground-shared.css": "71e6b4ce1d7e5d7a364b4b122e329c9c25d57b7436f8034d0eb344711fc0528d",
    "ads.txt": "ac32bf4700f49de613b7e41c4228c59f0502d26e882b0b82bd6e286b3c707ba1",
    "privacy.html": "d32e9f1708ec56a39fb2145424dab6573d5acfbc57d9343dec0661a26403ec43",
    "index.html": "3a9fb6d3ebbb9f1d1406377f482f3262a54883c0d1318f46abd8942c92724e58",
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


def tap_at(pg, err):
    """manual: 현재 zone 기준으로 지정 오차(err %) 위치에 바늘을 두고 tap() 호출."""
    pg.evaluate(f"{D}.forceZone(50)")
    pg.evaluate(f"{D}.setNeedle({50 + err})")
    return pg.evaluate(f"{D}.tapNow()")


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
            check("page_title", "보기왕 새해 종 치기" in facts["title"] and "놀이터" in facts["title"], facts["title"])
            check("debug_api", js(pg, f"!!{D}") is True)
            lob = js(pg, """(() => {
              const vis = el => !!el && !el.hidden && el.offsetParent !== null;
              const pp = [...document.querySelectorAll('#phasePreview .pp-item')];
              return {
                title: document.getElementById('nbTitle')?.innerText,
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
                guide: !!document.querySelector('section.guide') && document.querySelector('section.guide').innerText.includes('보기왕 새해 종 치기'),
                authScript: !!document.querySelector('script[src*="playground-auth.js"]'),
                sharedScript: !!document.querySelector('script[src*="playground-shared.js"]'),
                sharedCss: !!document.querySelector('link[href*="playground-shared.css"]'),
                bodyText: document.body.innerText
              };
            })()""")
            facts["lobby"] = {k: v for k, v in lob.items() if k != "bodyText"}
            check("lobby_title", "보기왕" in (lob["title"] or "") and "새해 종 치기" in (lob["title"] or ""), lob["title"])
            check("lobby_rule_one_subcopy", "빨간 바늘이 황금 구간에 들어왔을 때 종을 치세요!" in (lob["rule"] or ""), lob["rule"])
            check("lobby_start_btn", lob["start"] is True)
            check("lobby_preview_3phases", lob["preview"] == 3 and all(x in " ".join(lob["ppText"]) for x in ["0~10초", "10~20초", "20~30초", "0.55", "0.80", "1.05", "22%", "16%", "12%"]), lob["ppText"])
            check("lobby_best_rank_auth", lob["bestBoard"] and lob["bestGrid"] and lob["boardOl"] and lob["rankBtn"] and lob["authPanel"] and lob["authTop"], None)
            check("lobby_shared_assets", lob["sharedCss"] and lob["sharedScript"] and lob["authScript"], [lob["sharedCss"], lob["sharedScript"], lob["authScript"]])
            check("lobby_hub_links", lob["hubLink"] == "./" and lob["brandHref"] == "./", [lob["hubLink"], lob["brandHref"]])
            check("lobby_unlimited_copy", lob["unlimited"] is True)
            check("adsense_head_snippet", lob["adsense"] is True and lob["adMode"] == "own", [lob["adsense"], lob["adMode"]])
            check("privacy_footer_link", lob["privacy"] is True)
            check("lobby_guide_section", lob["guide"] is True)
            check("lobby_375_no_hscroll", lob["scrollW"] <= lob["innerW"] + 1, [lob["scrollW"], lob["innerW"]])
            for copy in REQ_COPY:
                check(f"lobby_req_copy_{copy[:6]}", copy in lob["bodyText"], copy)
            for bad in BAD_COPY:
                check(f"lobby_no_bad_copy_{bad[:4]}", bad not in lob["bodyText"], bad)
            # Muse·제미나이 보완 카피 유지
            check("copy_rule_scores", "퍼펙트 +30점" in lob["bodyText"] and "황금 구간" in lob["bodyText"] and "+15점" in lob["bodyText"], None)
            check("copy_combo_mult", "(5연속 ×2 · 10연속 ×3)" in lob["bodyText"], None)
            check("copy_miss_resets_combo", "콤보 초기화" in lob["bodyText"], None)
            check("copy_grade_names", all(x in lob["bodyText"] for x in ["워밍업 단계", "보기왕 수제자", "타이밍 고수", "제야의 종 장인"]), None)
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
              const t = document.getElementById('track').getBoundingClientRect();
              const z = document.getElementById('zone');
              const vw = innerWidth, vh = innerHeight;
              const s = window.__newyearDebug.snapshot();
              return { cls: document.body.className, vw, vh, scrollW: document.documentElement.scrollWidth, scrollH: document.documentElement.scrollHeight,
                fieldH: Math.round(f.height), fieldW: Math.round(f.width), fieldTop: Math.round(f.top), fieldBottom: Math.round(f.bottom),
                trackH: Math.round(t.height), trackW: Math.round(t.width),
                btnBottom: Math.round(b.bottom), btnVisible: b.top >= 0 && b.bottom <= vh + 1,
                mode: s.mode, gameHidden: s.gameHidden, lobbyHidden: s.lobbyHidden, zoneW: s.zoneW,
                zoneStyleW: z.style.width, markerLeft: s.markerLeft,
                topHidden: getComputedStyle(document.querySelector('.pg-top')).display === 'none',
                footHidden: getComputedStyle(document.querySelector('.pg-foot')).display === 'none',
                guideHidden: getComputedStyle(document.querySelector('section.guide')).display === 'none' };
            })()""")
            facts["layout_375x667"] = lay
            check("play_375x667_no_scroll", lay["scrollW"] <= lay["vw"] + 1 and lay["scrollH"] <= lay["vh"] + 1, [lay["scrollW"], lay["scrollH"]])
            check("play_375x667_field_fit", 180 <= lay["fieldH"] <= 320 and lay["fieldBottom"] <= lay["btnBottom"] and lay["fieldW"] >= 340, [lay["fieldH"], lay["fieldW"], lay["fieldBottom"]])
            check("play_375x667_track_size", lay["trackW"] >= 300 and 55 <= lay["trackH"] <= 90, [lay["trackW"], lay["trackH"]])
            check("play_375x667_btn_in_view", lay["btnVisible"] is True, [lay["btnBottom"], lay["vh"]])
            check("play_375x667_chrome_hidden", lay["topHidden"] and lay["footHidden"] and lay["guideHidden"] and lay["gameHidden"] is False and lay["lobbyHidden"] is True, lay["cls"])
            check("play_375x667_zone_initial_22", lay["zoneW"] == 22 and lay["zoneStyleW"] == "22%", [lay["zoneW"], lay["zoneStyleW"]])
            shot(p2, "play_375x667.png")
            check("play_375x667_errors_0", len(bag2.console_errors) == 0 and len(bag2.page_errors) == 0, [bag2.console_errors[:2], bag2.page_errors[:2]])
            ctx2.close()

            # ══════════════ 3) 상수·난이도·등급 (manual) ══════════════
            pg.evaluate(f"{D}.toLobby()")
            pg.evaluate(f"{D}.setManual(true)")
            s0 = js(pg, f"{D}.startGame()")
            check("start_enters_playing", s0["mode"] == "playing" and s0["lobbyHidden"] and not s0["gameHidden"] and s0["btnText"] == "🔔 지금 쳐! (여기를 눌러도 돼요)" and s0["btnDisabled"] is False, {k: s0[k] for k in ["mode", "btnText", "btnDisabled"]})
            check("start_hud_texts", s0["time"] == "⏱ 30.0초" and s0["scoreText"] == "점수 0" and s0["comboText"] == "콤보 ×1" and s0["msg"] == "황금 구간에서 쳐라!", [s0["time"], s0["scoreText"], s0["comboText"], s0["msg"]])
            check("start_zone_inside_range", 25 <= s0["zoneC"] <= 75 and s0["zoneW"] == 22, [s0["zoneC"], s0["zoneW"]])

            consts = js(pg, f"{D}.constants")
            facts["constants"] = consts
            check("const_duration_30", consts["DURATION"] == 30, consts["DURATION"])
            check("const_phases_exact", consts["PHASES"] == [
                {"until": 10, "speed": 0.55, "width": 22},
                {"until": 20, "speed": 0.80, "width": 16},
                {"until": 30, "speed": 1.05, "width": 12}], consts["PHASES"])
            check("const_scoring", consts["PERFECT_SCORE"] == 30 and consts["GOLD_SCORE"] == 15 and consts["TAP_DEBOUNCE_MS"] == 450 and consts["RESTART_COOLDOWN_MS"] == 700, [consts["PERFECT_SCORE"], consts["GOLD_SCORE"], consts["TAP_DEBOUNCE_MS"], consts["RESTART_COOLDOWN_MS"]])
            grades = consts["GRADES"]
            check("const_grades_4", len(grades) == 4 and [g["min"] for g in grades] == [0, 350, 650, 1000] and [g["name"] for g in grades] == ["워밍업 단계", "보기왕 수제자", "타이밍 고수", "제야의 종 장인"] and [g["emoji"] for g in grades] == ["🏌️", "⛳", "🔔", "👑"], [(g["min"], g["emoji"], g["name"]) for g in grades])

            pf = [(t, js(pg, f"{D}.phaseFor({t})")) for t in [0, 9.99, 10, 19.99, 20, 29.99]]
            facts["phase_boundaries"] = pf
            check("phase_boundary_10s", pf[1][1]["speed"] == 0.55 and pf[1][1]["width"] == 22 and pf[2][1]["speed"] == 0.80 and pf[2][1]["width"] == 16, [pf[1], pf[2]])
            check("phase_boundary_20s", pf[3][1]["speed"] == 0.80 and pf[3][1]["width"] == 16 and pf[4][1]["speed"] == 1.05 and pf[4][1]["width"] == 12, [pf[3], pf[4]])
            mf = {c: js(pg, f"{D}.multFor({c})") for c in [0, 1, 4, 5, 9, 10, 25]}
            facts["mult"] = mf
            check("combo_mult_table", mf == {0: 1, 1: 1, 4: 1, 5: 2, 9: 2, 10: 3, 25: 3}, mf)
            gf = {n: js(pg, f"{D}.gradeFor({n})")["name"] for n in [0, 349, 350, 649, 650, 999, 1000, 1500]}
            facts["grade_boundaries"] = gf
            check("grade_boundaries", gf == {0: "워밍업 단계", 349: "워밍업 단계", 350: "보기왕 수제자", 649: "보기왕 수제자", 650: "타이밍 고수", 999: "타이밍 고수", 1000: "제야의 종 장인", 1500: "제야의 종 장인"}, gf)

            # ══════════════ 4) 판정: 퍼펙트 +30 · 황금 +15 · 빗나감 · 콤보 배율 · 450ms 잠금 ══════════════
            w = 22
            pg.evaluate(f"{D}.forceZone(50)")
            pg.evaluate(f"{D}.setNeedle(50)")
            s = pg.evaluate(f"{D}.tapNow()")
            facts["perfect_tap"] = {k: s[k] for k in ["score", "combo", "perfects", "hits", "misses", "msg", "scoreText", "comboText", "zoneW"]}
            check("tap_perfect_plus30", s["score"] == 30 and s["combo"] == 1 and s["perfects"] == 1 and s["hits"] == 1 and s["misses"] == 0 and s["msg"] == "🎯 퍼펙트! 댕~" and s["scoreText"] == "점수 30" and s["comboText"] == "콤보 ×1 (1연속)", facts["perfect_tap"])
            # 450ms 연타 잠금: 200ms 뒤 탭은 무시
            s = pg.evaluate(f"{D}.advance(200)")
            s = tap_at(pg, 0)
            check("tap_debounce_blocks_within_450", s["score"] == 30 and s["combo"] == 1 and s["taps"] == 1, [s["score"], s["combo"], s["taps"], s["clock"]])
            s = pg.evaluate(f"{D}.advance(300)")   # 누적 500ms ≥ 450
            s = tap_at(pg, w * 0.3)                # err 6.6 → 퍼펙트(3.67) 초과, 황금(11) 이내
            check("tap_gold_plus15", s["score"] == 45 and s["combo"] == 2 and s["hits"] == 2 and s["perfects"] == 1 and s["msg"] == "🔔 딩! 성공" and s["comboText"] == "콤보 ×1 (2연속)", [s["score"], s["combo"], s["msg"], s["comboText"]])
            # 경계: w/6 직전/직후 · w/2 직전/직후 (새 판)
            js(pg, f"{D}.toLobby()"); js(pg, f"{D}.startGame()")
            s = tap_at(pg, w / 6 - 0.02)   # 퍼펙트 경계 안
            check("boundary_perfect_inside", s["perfects"] == 1 and s["score"] == 30 and s["combo"] == 1, [s["score"], s["perfects"]])
            s = pg.evaluate(f"{D}.advance(500)")
            s = tap_at(pg, w / 6 + 0.02)   # 퍼펙트 밖 → 황금
            check("boundary_above_perfect_is_gold", s["perfects"] == 1 and s["hits"] == 2 and s["score"] == 45 and s["combo"] == 2, [s["score"], s["perfects"], s["hits"], s["combo"]])
            s = pg.evaluate(f"{D}.advance(500)")
            s = tap_at(pg, w / 2 - 0.02)   # 황금 경계 안
            check("boundary_gold_inside", s["hits"] == 3 and s["score"] == 60 and s["combo"] == 3, [s["score"], s["hits"], s["combo"]])
            s = pg.evaluate(f"{D}.advance(500)")
            s = tap_at(pg, w / 2 + 0.02)   # 황금 밖 → 빗나감
            check("boundary_outside_is_miss", s["hits"] == 3 and s["score"] == 60 and s["combo"] == 0 and s["misses"] == 1 and s["msg"] == "💨 빗나갔다! 콤보 초기화" and s["comboText"] == "콤보 ×1", [s["score"], s["combo"], s["misses"], s["msg"], s["comboText"]])
            # 콤보 배율: 1~4 ×1(+15) · 5~9 ×2(+30) · 10~ ×3(+45)
            js(pg, f"{D}.toLobby()"); js(pg, f"{D}.startGame()")
            seq = []
            for i in range(1, 12):
                if i > 1:
                    s = pg.evaluate(f"{D}.advance(500)")
                s = tap_at(pg, w * 0.3)
                seq.append((i, s["score"], s["combo"], s["comboText"]))
            facts["combo_sequence_gold"] = seq
            check("combo_x2_at_5", seq[3][1] == 60 and seq[4][1] == 90 and seq[4][2] == 5 and seq[4][3] == "콤보 ×2 (5연속)", seq[4])
            check("combo_x2_through_9", seq[8][1] == 210 and seq[8][3] == "콤보 ×2 (9연속)", seq[8])
            check("combo_x3_at_10", seq[9][1] == 255 and seq[9][2] == 10 and seq[9][3] == "콤보 ×3 (10연속)", seq[9])
            check("combo_x3_at_11", seq[10][1] == 300 and seq[10][3] == "콤보 ×3 (11연속)", seq[10])
            s = pg.evaluate(f"{D}.advance(500)")
            s = tap_at(pg, 0)   # 퍼펙트 ×3 +90 → 390
            check("perfect_x3_at_12", s["score"] == 390 and s["combo"] == 12 and s["maxCombo"] == 12, [s["score"], s["combo"], s["maxCombo"]])
            s = pg.evaluate(f"{D}.advance(500)")
            s = tap_at(pg, w / 2 + 1)   # 빗나감 → 콤보 0, 점수 유지
            check("miss_keeps_score_resets_combo", s["score"] == 390 and s["combo"] == 0 and s["misses"] == 1 and s["maxCombo"] == 12, [s["score"], s["combo"], s["misses"]])

            # ══════════════ 5) 제미나이 보완 ① zoneW 시각-판정 폭 일치 (10초·20초 경계) ══════════════
            js(pg, f"{D}.toLobby()"); js(pg, f"{D}.startGame()")
            s = snap(pg)
            check("zonew_initial_22", s["zoneW"] == 22 and s["zoneC"] >= 25, [s["zoneW"], s["zoneC"]])
            s = pg.evaluate(f"{D}.advance(9990)")
            check("zonew_before_10s_still_22", s["zoneW"] == 22, [s["clock"], s["zoneW"]])
            s = pg.evaluate(f"{D}.advance(20)")   # t=10.01 → 단계는 16%로 전환됐지만 화면 폭은 아직 22%
            facts["zonew_at_10s_transition"] = {"clock": s["clock"], "zoneW": s["zoneW"], "phase": js(pg, f"{D}.phaseFor({s['clock']/1000})")}
            check("zonew_after_10s_boundary_still_22_visual", s["clock"] == 10010 and s["zoneW"] == 22 and s["phaseAcc"] > 0, [s["clock"], s["zoneW"]])
            s = tap_at(pg, 10)   # err 10: 22% 기준 w/2=11 → 성공 / 16% 기준 w/2=8 → 빗나감
            facts["zonew_tap_err10_after_10s"] = {k: s[k] for k in ["score", "combo", "hits", "misses", "zoneW"]}
            check("zonew_judges_by_visual_width_22", s["hits"] == 1 and s["misses"] == 0 and s["score"] == 15 and s["combo"] == 1, facts["zonew_tap_err10_after_10s"])
            check("zonew_newzone_after_tap_becomes_16", s["zoneW"] == 16, s["zoneW"])
            s = pg.evaluate(f"{D}.advance(500)")
            s = tap_at(pg, 10)   # 이제 16% 기준: w/2=8 → 빗나감
            check("zonew_after_newzone_16_misses_err10", s["misses"] == 1 and s["hits"] == 1 and s["combo"] == 0, [s["hits"], s["misses"], s["combo"]])
            # 20초 경계: zoneW 16 유지 → 12% 전환 후에도 16으로 판정
            s = pg.evaluate(f"{D}.advance({max(0, 20010 - s['clock'])})")
            check("zonew_at_20s_still_16_visual", s["clock"] == 20010 and s["zoneW"] == 16, [s["clock"], s["zoneW"]])
            s = tap_at(pg, 7)    # err 7: 16% 기준 w/2=8 → 성공 / 12% 기준 w/2=6 → 빗나감
            check("zonew_judges_16_after_20s", s["hits"] == 2 and s["misses"] == 1, [s["hits"], s["misses"], s["score"]])
            check("zonew_newzone_after_20s_becomes_12", s["zoneW"] == 12, s["zoneW"])
            s = pg.evaluate(f"{D}.advance(500)")
            s = tap_at(pg, 7)    # 12% 기준: w/2=6 → 빗나감
            check("zonew_12_misses_err7", s["misses"] == 2 and s["hits"] == 2, [s["hits"], s["misses"]])

            # ══════════════ 6) 제미나이 보완 ② 700ms 재시작 쿨다운 ══════════════
            js(pg, f"{D}.resetRecords()")
            js(pg, f"{D}.toLobby()")
            s = js(pg, f"{D}.startGame()")
            s = pg.evaluate(f"{D}.advance(31000)")
            check("finish_at_30s_from_manual", s["mode"] == "over" and s["finished"] is True and s["resultHidden"] is False and s["time"] == "⏱ 0.0초", [s["mode"], s["time"], s["resultHidden"]])
            check("cooldown_flag_right_after_finish", s["restartBlocked"] is True, s["restartBlocked"])
            s_b = js(pg, f"{D}.startGame()")
            check("cooldown_blocks_immediate_start", s_b["mode"] == "over" and s_b["playing"] is False and s_b["restartBlocked"] is True, [s_b["mode"], s_b["playing"]])
            s_b2 = js(pg, f"{D}.retry()")
            check("cooldown_blocks_immediate_retry", s_b2["mode"] == "over" and s_b2["playing"] is False, s_b2["mode"])
            pg.wait_for_timeout(760)
            s_a = js(pg, f"{D}.startGame()")
            check("cooldown_allows_after_750ms", s_a["mode"] == "playing" and s_a["playing"] is True and s_a["score"] == 0 and s_a["time"] == "⏱ 30.0초", [s_a["mode"], s_a["score"], s_a["time"]])
            js(pg, f"{D}.toLobby()")

            # ══════════════ 7) 30초 완주 · 등급 · 기록 · 결과 카드 ══════════════
            js(pg, f"{D}.resetRecords()")
            js(pg, f"{D}.toLobby()")
            js(pg, f"{D}.setManual(true)")
            s = js(pg, f"{D}.startGame()")
            # 계획: gold×4(+15→60) → perfect 5번째 ×2 +60=120 → gold 6~9 ×2 +30=240 → perfect 10번째 ×3 +90=330 → gold 11번째 ×3 +45=375 (⛳ 보기왕 수제자)
            plan = ["g", "g", "g", "g", "p", "g", "g", "g", "g", "p", "g"]
            for i, kind in enumerate(plan):
                if i > 0:
                    s = pg.evaluate(f"{D}.advance(500)")
                s = tap_at(pg, 0 if kind == "p" else w * 0.3)
            facts["planned_round"] = {"score": s["score"], "combo": s["combo"], "perfects": s["perfects"], "hits": s["hits"], "misses": s["misses"], "clock": s["clock"]}
            check("planned_round_375", s["score"] == 375 and s["combo"] == 11 and s["perfects"] == 2 and s["hits"] == 11 and s["misses"] == 0, facts["planned_round"])
            remain = max(0, 30000 - s["clock"])
            s = pg.evaluate(f"{D}.advance({remain})")
            facts["finish"] = {k: s[k] for k in ["mode", "score", "finished", "msg", "resultHidden", "gameHidden", "lobbyHidden", "bestText", "bestChip", "time"]}
            check("finish_at_30s", s["mode"] == "over" and s["finished"] is True and s["resultHidden"] is False and s["gameHidden"] is True and s["lobbyHidden"] is True, [s["mode"], s["finished"], s["resultHidden"]])
            check("finish_time_zero", s["time"] == "⏱ 0.0초", s["time"])
            r = s["result"]
            check("result_grade_375", r and r["score"] == 375 and r["grade"] == "보기왕 수제자" and r["gradeEmoji"] == "⛳" and r["newBest"] is True and r["bestScore"] == 375 and r["prevBest"] == 0, r)
            check("result_msg_new_best", s["msg"] == "🎉 신기록! 375점 — ⛳ 보기왕 수제자", s["msg"])
            rec = s["records"]
            facts["records_after_1"] = rec
            check("records_saved_375", rec and rec["bestScore"] == 375 and rec["best"] == 375 and rec["lastScore"] == 375 and rec["last"] == 375 and rec["plays"] == 1 and rec["bestCombo"] == 11 and rec["bestPerfects"] == 2 and rec["bestHits"] == 11 and rec["grade"] == "보기왕 수제자" and len(rec["history"]) == 1 and rec["history"][0]["score"] == 375, rec)
            db = s["deviceBoard"]
            check("device_board_saved_kst", len(db) == 1 and db[0]["score"] == 375 and len(db[0]["date"]) == 10 and db[0]["date"] == js(pg, f"{D}.kstDate()"), db)
            check("best_chip_updated", s["bestChip"] == "🏆 MY BEST 375점" and "최고 375점" in s["bestText"], [s["bestChip"], s["bestText"]])
            res_ui = js(pg, """(() => {
              return { grade: document.getElementById('resGrade').textContent, score: document.getElementById('resScore').textContent,
                ribbonHidden: document.getElementById('bestRibbon').hidden, ribbon: document.getElementById('bestRibbon').textContent,
                note: document.getElementById('resNote').textContent,
                perfects: document.getElementById('resPerfect').textContent, hits: document.getElementById('resHits').textContent,
                combo: document.getElementById('resBestCombo').textContent, best: document.getElementById('resBestScore').textContent,
                canvasW: document.getElementById('resultCanvas').width, canvasH: document.getElementById('resultCanvas').height,
                authResultSlot: !!document.querySelector('[data-pg-auth-result]') };
            })()""")
            facts["result_ui"] = res_ui
            check("result_ui_values", res_ui["grade"] == "⛳ 보기왕 수제자" and res_ui["score"].startswith("375") and res_ui["ribbonHidden"] is False and "NEW BEST" in res_ui["ribbon"] and res_ui["perfects"] == "2번" and res_ui["hits"] == "11번" and res_ui["combo"] == "11연속" and res_ui["best"] == "375점" and res_ui["canvasW"] == 1080 and res_ui["canvasH"] == 1350, res_ui)
            check("result_note_text", "제야의 종을 울리는 박자가 잡혔어요!" in res_ui["note"] and "퍼펙트 2번·성공 11번·빗나감 0번" in res_ui["note"] and "최고 콤보 11연속" in res_ui["note"] and "이전 0점" in res_ui["note"], res_ui["note"])
            pg.wait_for_timeout(200)
            shot(pg, "result_375.png", full=True)
            data_url = js(pg, f"{D}.resultCardDataURL()")
            card_bytes = base64.b64decode(data_url.split(",", 1)[1])
            open(os.path.join(SHOT_DIR, "result_card_1080x1350.png"), "wb").write(card_bytes)
            im = Image.open(io.BytesIO(card_bytes))
            check("result_card_1080x1350_png", im.size == (1080, 1350) and len(card_bytes) > 30000 and data_url.startswith("data:image/png;base64,"), [im.size, len(card_bytes)])

            # 다시 도전 → 리셋 (쿨다운 700ms 경과 후)
            pg.wait_for_timeout(760)
            s = js(pg, f"{D}.retry()")
            check("retry_resets_round", s["mode"] == "playing" and s["score"] == 0 and s["combo"] == 0 and s["time"] == "⏱ 30.0초" and s["finished"] is False and s["msg"] == "황금 구간에서 쳐라!" and s["zoneW"] == 22, [s["mode"], s["score"], s["time"], s["msg"]])
            check("retry_keeps_best", s["bestChip"] == "🏆 MY BEST 375점" and s["records"]["bestScore"] == 375, s["bestChip"])
            # 2판째 낮은 점수 30 → Math.max 유지
            tap_at(pg, w * 0.3)
            s = pg.evaluate(f"{D}.advance(500)")
            s = tap_at(pg, w * 0.3)
            facts["round2_score"] = s["score"]
            check("round2_score_30", s["score"] == 30 and s["combo"] == 2, [s["score"], s["combo"]])
            s = pg.evaluate(f"{D}.advance({max(0, 30000 - s['clock'])})")
            rec2 = s["records"]
            facts["records_after_2"] = rec2
            check("round2_mathmax_kept", s["result"]["newBest"] is False and s["result"]["bestScore"] == 375 and s["result"]["prevBest"] == 375 and rec2["bestScore"] == 375 and rec2["best"] == 375 and rec2["lastScore"] == 30 and rec2["plays"] == 2 and len(rec2["history"]) == 2 and rec2["history"][0]["score"] == 375 and rec2["history"][1]["score"] == 30, [s["result"]["newBest"], rec2["bestScore"], rec2["lastScore"], rec2["plays"], len(rec2["history"])])
            db2 = s["deviceBoard"]
            check("device_board_top5_sorted", len(db2) == 2 and db2[0]["score"] == 375 and db2[1]["score"] == 30, db2)
            check("ribbon_hidden_on_non_best", js(pg, "document.getElementById('bestRibbon').hidden") is True, None)

            # 중도 종료(giveUp): aborted true, 기록 저장
            pg.wait_for_timeout(760)
            s = js(pg, f"{D}.retry()")
            s = tap_at(pg, w * 0.3)   # +15
            s = js(pg, f"{D}.giveUp()")
            check("giveup_aborted", s["mode"] == "over" and s["result"]["aborted"] is True and s["result"]["score"] == 15 and s["score"] == 15, [s["mode"], s["result"]["aborted"], s["score"]])
            check("giveup_note_midway", js(pg, "document.getElementById('resNote').textContent").find("중도 종료") >= 0, None)
            rec3 = s["records"]
            check("giveup_counts_play", rec3["plays"] == 3 and rec3["bestScore"] == 375 and rec3["lastScore"] == 15, [rec3["plays"], rec3["bestScore"], rec3["lastScore"]])

            # 새로고침 후 기록 유지
            pg.evaluate(f"{D}.setManual(false)")
            pg.reload(wait_until="load"); pg.wait_for_timeout(600)
            s = snap(pg)
            check("reload_keeps_record", s["bestChip"] == "🏆 MY BEST 375점" and s["records"]["bestScore"] == 375 and s["bestText"].startswith("최고 375점") and "최근 15점" in s["bestText"] and "3판" in s["bestText"], [s["bestChip"], s["bestText"]])
            board_text = js(pg, "document.getElementById('board').innerText.replace(/\\s+/g,' ')")
            check("lobby_device_board_rendered", "375점" in board_text and "30점" in board_text and "15점" in board_text and "👑" in board_text, board_text)
            check("lobby_best_grid_3cells", js(pg, "document.querySelectorAll('#bestGrid .best-cell').length") == 3, None)
            # Muse 단독 저장 위치(pg_records_v1.newyear_bell) 호환 읽기
            js(pg, """(() => {
              localStorage.setItem('pg_records_v1', JSON.stringify({newyear_bell: {best: 410, plays: 2, last: 120}}));
              return null;
            })()""")
            pg.reload(wait_until="load"); pg.wait_for_timeout(400)
            s = snap(pg)
            check("legacy_top_level_record_compat", s["bestChip"] == "🏆 MY BEST 410점" and s["records"]["bestScore"] == 410 and s["records"]["plays"] == 2, [s["bestChip"], s["records"]])
            js(pg, f"{D}.resetRecords()")

            # ══════════════ 8) 커뮤니티 랭킹 (PlaygroundAuth) ══════════════
            auth = js(pg, """(async () => {
              const A = window.PlaygroundAuth;
              const b = A.BOARDS.newyear_bell;
              const guestRes = await A.reportResult({ boardId: 'newyear_bell', score: 375, meta: { max_combo: 11, perfects: 2, hits: 11, grade: '보기왕 수제자' } });
              return { version: A.VERSION, hasBoard: !!b, board: b, guestStatus: guestRes && guestRes.status,
                hasReport: typeof A.reportResult === 'function', hasRender: typeof A.renderLeaderboard === 'function' };
            })()""")
            facts["auth"] = auth
            check("auth_board_registered", auth["hasBoard"] is True and auth["board"]["game"] == "newyear_bell" and auth["board"]["kind"] == "score" and auth["board"]["mode"] == "all" and "새해 종 치기" in auth["board"]["label"], auth["board"])
            check("auth_report_guest_status", auth["guestStatus"] == "guest", auth["guestStatus"])
            check("auth_api_present", auth["hasReport"] and auth["hasRender"], auth)
            check("game_body_pg_game_attr", js(pg, "document.body.getAttribute('data-pg-game')") == "newyear_bell", None)
            pg.click("#openRankBtn"); pg.wait_for_timeout(900)
            modal = js(pg, """(() => ({ open: !document.getElementById('rankModal').hidden, title: document.getElementById('rankModalTitle').textContent,
              listText: document.getElementById('globalList').innerText.replace(/\\s+/g,' ').slice(0, 200),
              items: document.querySelectorAll('#globalList .rec-item').length, empty: document.querySelectorAll('#globalList .rec-empty').length }))()""")
            facts["rank_modal"] = modal
            check("rank_modal_opens", modal["open"] is True and "새해 종 치기" in modal["title"], [modal["open"], modal["title"]])
            check("rank_modal_renders_list", modal["items"] >= 0 and (modal["items"] > 0 or modal["empty"] >= 1), [modal["items"], modal["empty"], modal["listText"]])
            shot(pg, "rank_modal_375.png")
            pg.click("#closeRankBtn"); pg.wait_for_timeout(200)
            check("rank_modal_closes", js(pg, "document.getElementById('rankModal').hidden") is True, None)
            check("game_errors_0_after_all", len(bag.console_errors) == 0 and len(bag.page_errors) == 0, [bag.console_errors[:3], bag.page_errors[:3]])
            ctx.close()
            facts["game_sha256"] = hashlib.sha256(http_get(GAME_URL)[1]).hexdigest()

            # ══════════════ 9) 실시간 rAF + 실제 마우스·터치·키보드 탭 (제미나이 보완 ④ #bell 포함) ══════════════
            ctx_rt = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            pr = ctx_rt.new_page(); bag_rt = Bag(); bag_rt.attach(pr)
            pr.goto(GAME_URL, wait_until="load"); pr.wait_for_timeout(600)
            js(pr, "window.scrollTo(0,0)")
            pr.click("#startBtn"); pr.wait_for_timeout(1000)
            st = snap(pr)
            facts["realtime_1s"] = {k: st[k] for k in ["mode", "time", "phaseAcc", "needle", "btnText"]}
            check("rt_time_ticks", st["mode"] == "playing" and st["time"] != "⏱ 30.0초" and st["time"].startswith("⏱ 2"), st["time"])
            check("rt_needle_moves", st["phaseAcc"] > 0 and st["needle"] != 50.0, [st["phaseAcc"], st["needle"]])
            m1 = js(pr, "document.getElementById('marker').style.left")
            pr.wait_for_timeout(260)
            m2 = js(pr, "document.getElementById('marker').style.left")
            check("rt_marker_dom_updates", m1 != m2, [m1, m2])
            # 마우스 탭: 트랙 중앙 클릭 → taps +1
            tr = js(pr, "(() => { const r = document.getElementById('track').getBoundingClientRect(); return {x: r.left + r.width/2, y: r.top + r.height/2}; })()")
            b0 = snap(pr)
            pr.mouse.click(tr["x"], tr["y"]); pr.wait_for_timeout(120)
            b1 = snap(pr)
            facts["rt_mouse_track_tap"] = {"before": b0["taps"], "after": b1["taps"], "msg": b1["msg"]}
            check("rt_mouse_track_tap_registered", b1["taps"] == b0["taps"] + 1 and b1["msg"] in ["🎯 퍼펙트! 댕~", "🔔 딩! 성공", "💨 빗나갔다! 콤보 초기화"], facts["rt_mouse_track_tap"])
            pr.wait_for_timeout(500)
            # 터치 탭: #bell 중앙을 터치 → taps +1 (제미나이 보완 ④)
            bell = js(pr, "(() => { const r = document.getElementById('bell').getBoundingClientRect(); return {x: r.left + r.width/2, y: r.top + r.height/2, w: Math.round(r.width), h: Math.round(r.height)}; })()")
            c0 = snap(pr)
            pr.touchscreen.tap(bell["x"], bell["y"]); pr.wait_for_timeout(30)
            ring_now = js(pr, "document.getElementById('bell').classList.contains('ring')")
            pr.wait_for_timeout(120)
            c1 = snap(pr)
            facts["rt_touch_bell_tap"] = {"bellBox": bell, "before": c0["taps"], "after": c1["taps"], "msg": c1["msg"]}
            check("rt_touch_bell_tap_registered", c1["taps"] == c0["taps"] + 1, facts["rt_touch_bell_tap"])
            check("rt_bell_ring_class_toggled", ring_now is True, ring_now)
            pr.wait_for_timeout(400)
            # 버튼 탭: #btn 중앙 클릭 → taps +1
            btn = js(pr, "(() => { const r = document.getElementById('btn').getBoundingClientRect(); return {x: r.left + r.width/2, y: r.top + r.height/2}; })()")
            d0 = snap(pr)
            pr.mouse.click(btn["x"], btn["y"]); pr.wait_for_timeout(150)
            d1 = snap(pr)
            check("rt_button_tap_registered", d1["taps"] == d0["taps"] + 1, [d0["taps"], d1["taps"]])
            pr.wait_for_timeout(520)
            # 키보드 스페이스 → taps +1
            e0 = snap(pr)
            pr.keyboard.press("Space"); pr.wait_for_timeout(120)
            e1 = snap(pr)
            check("rt_keyboard_space_tap", e1["taps"] == e0["taps"] + 1, [e0["taps"], e1["taps"]])
            # CSS: 필드 user-select/touch-callout · 트랙 touch-action
            css = js(pr, """(() => { const f = getComputedStyle(document.getElementById('field')); const t = getComputedStyle(document.getElementById('track'));
              const st = [...document.querySelectorAll('style')].map(e=>e.textContent).join(' ');
              return { fta: f.touchAction, fus: f.userSelect, tta: t.touchAction, calloutRule: st.indexOf('-webkit-touch-callout:none') >= 0 }; })()""")
            facts["field_css"] = css
            check("rt_field_touch_css", css["fta"] == "manipulation" and css["fus"] == "none" and css["tta"] == "manipulation" and css["calloutRule"] is True, css)
            # 종료 버튼 → 결과 (중도 종료)
            pr.click("#exitBtn"); pr.wait_for_timeout(400)
            s = snap(pr)
            check("rt_exit_ends_round", s["mode"] == "over" and s["resultHidden"] is False and s["result"]["aborted"] is True, [s["mode"], s["resultHidden"]])
            check("rt_errors_0", len(bag_rt.console_errors) == 0 and len(bag_rt.page_errors) == 0, [bag_rt.console_errors[:3], bag_rt.page_errors[:3]])
            ctx_rt.close()

            # ══════════════ 9-b) 제미나이 보완 ③ localStorage.setItem 예외에도 무장애 ══════════════
            ctx_ls = browser.new_context(viewport={"width": 375, "height": 812})
            ctx_ls.add_init_script("Storage.prototype.setItem = function(){ throw new Error('QuotaExceededError (simulated)'); };")
            pl = ctx_ls.new_page(); bag_ls = Bag(); bag_ls.attach(pl)
            pl.goto(GAME_URL, wait_until="load"); pl.wait_for_timeout(600)
            js(pl, f"{D}.setManual(true)")
            js(pl, f"{D}.startGame()")
            js(pl, f"{D}.forceZone(50)"); js(pl, f"{D}.setNeedle(50)")
            sl = js(pl, f"{D}.tapNow()")
            sl = js(pl, f"{D}.advance(31000)")
            facts["ls_exception_round"] = {k: sl[k] for k in ["mode", "score", "msg"]}
            check("ls_exception_finish_ok", sl["mode"] == "over" and sl["score"] == 30 and "신기록" in sl["msg"] and len(sl["deviceBoard"]) == 0 and sl["records"] is None, facts["ls_exception_round"])
            check("ls_exception_errors_0", len(bag_ls.console_errors) == 0 and len(bag_ls.page_errors) == 0, [bag_ls.console_errors[:3], bag_ls.page_errors[:3]])
            ctx_ls.close()

            # ══════════════ 10) 1280×800 데스크톱 ══════════════
            ctx5 = browser.new_context(viewport={"width": 1280, "height": 800})
            p5 = ctx5.new_page(); bag5 = Bag(); bag5.attach(p5)
            p5.goto(GAME_URL, wait_until="load"); p5.wait_for_timeout(600)
            d1 = js(p5, "({sw: document.documentElement.scrollWidth, iw: innerWidth})")
            check("desktop_lobby_no_hscroll", d1["sw"] <= d1["iw"] + 1, d1)
            shot(p5, "lobby_1280.png")
            p5.click("#startBtn"); p5.wait_for_timeout(300)
            lay3 = js(p5, """(() => { const f = document.getElementById('field'); const r = f.getBoundingClientRect(); const b = document.getElementById('btn').getBoundingClientRect();
              const g = document.getElementById('track').getBoundingClientRect(); const s = window.__newyearDebug.snapshot();
              return { sw: document.documentElement.scrollWidth, iw: innerWidth, sh: document.documentElement.scrollHeight, ih: innerHeight,
                fieldW: Math.round(r.width), fieldH: Math.round(r.height), trackW: Math.round(g.width), trackH: Math.round(g.height),
                btnIn: b.top >= 0 && b.bottom <= innerHeight + 1, needleSet: s.markerLeft !== '' }; })()""")
            facts["desktop_play"] = lay3
            check("desktop_play_layout", lay3["sw"] <= lay3["iw"] + 1 and lay3["fieldW"] <= 660 and 180 <= lay3["fieldH"] <= 320 and lay3["trackW"] >= 600 and 55 <= lay3["trackH"] <= 90 and lay3["btnIn"] is True and lay3["needleSet"] is True, lay3)
            check("desktop_play_one_screen", lay3["sh"] <= lay3["ih"] + 1, [lay3["sh"], lay3["ih"]])
            shot(p5, "play_1280.png")
            check("desktop_errors_0", len(bag5.console_errors) == 0 and len(bag5.page_errors) == 0, [bag5.console_errors[:2], bag5.page_errors[:2]])
            ctx5.close()

            # ══════════════ 11) 허브 LIVE 14 · 카드 · 진입 · 기록 하이라이트 ══════════════
            ctx6 = browser.new_context(viewport={"width": 1280, "height": 800})
            p6 = ctx6.new_page(); bag6 = Bag(); bag6.attach(p6)
            p6.goto(HUB_URL + "#game-newyear-bell", wait_until="load"); p6.wait_for_timeout(900)
            hub = js(p6, """(() => { const img = document.querySelector('.dt-media img');
              return { stats: document.getElementById('hubStats').textContent, dsum: document.getElementById('drawerSummary').textContent,
                filters: [...document.querySelectorAll('.hh-filter')].map(e=>e.textContent.replace(/\\s+/g,' ').trim()),
                title: document.querySelector('.dt-title')?.textContent, badges: [...document.querySelectorAll('.dt-head .dt-badge')].map(e=>e.textContent),
                cta: document.querySelector('.dt-cta')?.innerText.replace(/\\s+/g,' ').trim(), ctaHref: document.querySelector('.dt-cta')?.getAttribute('href'),
                hook: document.querySelector('.dt-hook')?.textContent,
                imgOk: !!img && img.complete && img.naturalWidth === 640 && img.getAttribute('src') === 'assets/home/thumb-newyear-bell.webp',
                sw: document.documentElement.scrollWidth, iw: innerWidth, rankBtn: !!document.querySelector('.dt-sub [data-act=rank]'),
                beatNav: [...document.querySelectorAll('#railNav .nav-group')].filter(g=>g.dataset.cat==='beat').map(g=>g.querySelector('.ng-count')?.textContent),
                arcadeNav: [...document.querySelectorAll('#railNav .nav-group')].filter(g=>g.dataset.cat==='arcade').map(g=>g.querySelector('.ng-count')?.textContent),
                rail: [...document.querySelectorAll('#railNav .nav-item[data-type=game]')].filter(e=>!e.hidden).map(e=>e.getAttribute('data-id')),
                tenSecondsGone: document.body.innerText.includes('눈감고 10.00초 멈추기') }; })()""")
            facts["hub_1280"] = hub
            check("hub_stats_live14", "LIVE 14" in hub["stats"] and "준비중 15" in hub["stats"] and "LIVE 14" in hub["dsum"] and "준비중 15" in hub["dsum"], [hub["stats"], hub["dsum"]])
            check("hub_filters_29_14", any("전체 29" in f for f in hub["filters"]) and any("LIVE만 14" in f for f in hub["filters"]) and any("도구함 3" in f for f in hub["filters"]), hub["filters"])
            check("hub_card_newyear_bell", hub["title"] == "보기왕 새해 종 치기" and "LIVE" in hub["badges"] and "박자·반응 4번째 LIVE" in hub["badges"], [hub["title"], hub["badges"]])
            check("hub_card_hook", "빨간 바늘이 황금 구간에 들어왔을 때 종을 쳐라" in (hub["hook"] or ""), (hub["hook"] or "")[:80])
            check("hub_card_cta_thumb", "지금 플레이" in (hub["cta"] or "") and hub["ctaHref"] == "newyear-bell.html" and hub["imgOk"] is True, [hub["cta"], hub["ctaHref"], hub["imgOk"]])
            check("hub_card_rank_button", hub["rankBtn"] is True)
            check("hub_beat_live_4_of_6", hub["beatNav"] == ["LIVE 4/6"], hub["beatNav"])
            check("hub_arcade_live_4_of_6_unchanged", hub["arcadeNav"] == ["LIVE 4/6"], hub["arcadeNav"])
            check("hub_placeholder_ten_seconds_converted", hub["tenSecondsGone"] is False, None)
            check("hub_1280_no_hscroll", hub["sw"] <= hub["iw"] + 1, [hub["sw"], hub["iw"]])
            check("hub_1280_errors_0", len(bag6.console_errors) == 0 and len(bag6.page_errors) == 0 and len(bag6.bad_responses) == 0, [bag6.console_errors[:3], bag6.page_errors[:3], bag6.bad_responses[:3]])
            shot(p6, "hub_1280.png")
            p6.click('.hh-filter[data-filter="live"]'); p6.wait_for_timeout(300)
            live_only = js(p6, "[...document.querySelectorAll('#railNav .nav-item[data-type=game]')].filter(b => !b.hidden && b.offsetParent !== null).map(b => b.getAttribute('data-id'))")
            check("hub_live_filter_14", len(live_only) == 14 and "newyear-bell" in live_only and "snow-rabbit" in live_only and "putting-distance" in live_only and "pixel-pic" not in live_only and "ten-seconds" not in live_only, live_only)
            # 허브 → 게임 진입 + module_enter
            p6.goto(HUB_URL + "#game-newyear-bell", wait_until="load"); p6.wait_for_timeout(700)
            p6.click("#enter-newyear-bell"); p6.wait_for_load_state("load"); p6.wait_for_timeout(700)
            facts["hub_enter_url"] = p6.url
            check("hub_cta_navigates", p6.url.endswith("newyear-bell.html") and "새해 종 치기" in p6.title(), p6.url)
            me = js(p6, "(window.dataLayer||[]).filter(a=>a&&a[0]==='event'&&a[1]==='module_enter').map(a=>a[2]||{})")
            facts["module_enter"] = me
            droot = js(p6, "(window.dataLayer||[]).filter(a=>a&&a[0]==='event'&&a[1]==='module_enter').map(a=>JSON.stringify(a[2]||{}))")
            check("hub_module_enter_event", len(me) == 1 and 'newyear_bell' in droot[0], droot)
            p6.click(".pg-top .nav-link"); p6.wait_for_load_state("load"); p6.wait_for_timeout(600)
            check("game_hub_link_back", "/playground/" in p6.url and "newyear-bell" not in p6.url, p6.url)
            ctx6.close()

            # 허브 내 최고기록 하이라이트 (로컬 pg_records_v1 주입)
            ctx7 = browser.new_context(viewport={"width": 1280, "height": 800})
            p7 = ctx7.new_page(); bag7 = Bag(); bag7.attach(p7)
            p7.goto(HUB_URL, wait_until="load"); p7.wait_for_timeout(500)
            p7.evaluate("""localStorage.setItem('pg_records_v1', JSON.stringify({games:{newyear_bell:{best:1200, bestScore:1200, last:1200, lastScore:1200, plays:3, bestCombo:18, bestPerfects:14, bestHits:31, grade:'제야의 종 장인', bestDate:'2026-12-31T08:00:00.000Z', history:[{score:1200,combo:18,perfects:14,date:'2026-12-31T08:00:00.000Z'}]}}}))""")
            p7.goto(HUB_URL + "#game-newyear-bell", wait_until="load"); p7.wait_for_timeout(800)
            recp = js(p7, "document.querySelector('#detail .dt-rec')?.innerText.replace(/\\s+/g,' ')")
            facts["hub_record_block"] = recp
            check("hub_record_rows_newyear_bell", recp and "1200점" in recp and "제야의 종 장인" in recp and "최고 콤보" in recp and "18연속" in recp and "3판" in recp, recp)
            # 허브 모바일 375
            ctx8 = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            p8 = ctx8.new_page(); bag8 = Bag(); bag8.attach(p8)
            p8.goto(HUB_URL + "#game-newyear-bell", wait_until="load"); p8.wait_for_timeout(800)
            h8 = js(p8, "({sw: document.documentElement.scrollWidth, iw: innerWidth, stats: document.getElementById('hubStats').textContent, has: document.body.innerText.includes('보기왕 새해 종 치기'), imgW: document.querySelector('.dt-media img')?.naturalWidth})")
            facts["hub_375"] = h8
            check("hub_375_ok", h8["sw"] <= h8["iw"] + 1 and "LIVE 14" in h8["stats"] and h8["has"] and h8["imgW"] == 640, h8)
            shot(p8, "hub_375.png")
            check("hub_375_errors_0", len(bag8.console_errors) == 0 and len(bag8.page_errors) == 0, [bag8.console_errors[:2], bag8.page_errors[:2]])
            ctx8.close(); ctx7.close()

            # ══════════════ 12) about · sitemap · 규칙 파일 · 동결 해시 · 가이드 4종 ══════════════
            try:
                st_ab, ab_body = http_get(ABOUT_URL); ab_txt = ab_body.decode("utf-8", "ignore")
            except Exception:
                st_ab, ab_txt = 0, ""
            check("about_live14_and_link", st_ab == 200 and "LIVE 14종" in ab_txt and "newyear-bell.html" in ab_txt and "보기왕 새해 종 치기" in ab_txt, st_ab)
            try:
                st_sm, sm_body = http_get(SITEMAP_URL); sm_txt = sm_body.decode("utf-8", "ignore")
            except Exception:
                st_sm, sm_txt = 0, ""
            check("sitemap_has_newyear_bell", "playground/newyear-bell.html" in sm_txt and "2026-12-31" in sm_txt, st_sm)
            try:
                st_game, game_body = http_get(GAME_URL); game_txt = game_body.decode("utf-8", "ignore")
            except Exception:
                st_game, game_txt = 0, ""
            check("game_http_200", st_game == 200 and "newyear_bell" in game_txt and "보기왕 새해 종 치기" in game_txt, st_game)
            check("game_html_no_internal_notes", all(x not in game_txt for x in ["피클", "플러스원", "공통 모듈 연결"]), None)
            check("game_html_has_shared_wiring", 'data-pg-game="newyear_bell"' in game_txt and "playground-auth.js" in game_txt and "playground-shared.js" in game_txt, None)
            check("game_html_has_guide_section", '<section class="guide"' in game_txt and "보기왕 새해 종 치기 소개" in game_txt, None)
            facts["game_http_sha256"] = hashlib.sha256(game_body).hexdigest() if st_game == 200 else ""
            live_pages = ["brain-snap.html", "swing-memory.html", "putting-distance.html", "neon-ladder.html", "bomb-timer.html", "tail-cut-snake.html", "classic-snake.html", "sweet-potato-volley.html", "newyear-card.html", "stopwatch-5s.html", "bungeoppang-flip.html", "hotpack-catch.html", "snow-rabbit.html", "newyear-bell.html"]
            bad_links = []
            for lp in live_pages:
                try:
                    st_lp, _ = http_get(BASE + lp)
                    if st_lp != 200:
                        bad_links.append([lp, st_lp])
                except Exception as e:
                    bad_links.append([lp, str(e)[:40]])
            check("all_14_live_pages_200", len(bad_links) == 0, bad_links)
            guide_pages = ["guide-bogeyking.html", "guide-golf.html", "guide-winter.html", "guide-devnotes.html"]
            bad_guides = []
            guide_sha = {}
            for gp in guide_pages:
                try:
                    st_gp, gb = http_get(BASE + gp)
                    guide_sha[gp] = hashlib.sha256(gb).hexdigest()
                    if st_gp != 200 or guide_sha[gp] != FROZEN_FILES["playground/" + gp]:
                        bad_guides.append([gp, st_gp, guide_sha[gp][:12]])
                except Exception as e:
                    bad_guides.append([gp, str(e)[:40]])
            facts["guide_sha256"] = {k: v[:16] for k, v in guide_sha.items()}
            check("guide_4_pages_200_and_unchanged", len(bad_guides) == 0, bad_guides)
            try:
                st_pr, _ = http_get(PRIVACY_URL); check("privacy_http_200", st_pr == 200, st_pr)
            except Exception as e:
                check("privacy_http_200", False, str(e)[:60])

            if not BASE_URL:
                rules = open(os.path.join(HERE, "firestore.rules"), encoding="utf-8").read()
                check("firestore_rules_newyear_bell", "b == 'newyear_bell'" in rules and "newyear_bell" in rules.split("function isScoreBoard")[1].split("function isLadderBoard")[0], None)
                frozen_bad = []
                for rel, want in FROZEN_FILES.items():
                    got = sha256_file(os.path.join(REPO_ROOT, rel))
                    if got != want:
                        frozen_bad.append([rel, got[:12], want[:12]])
                check("frozen_files_unchanged", len(frozen_bad) == 0, frozen_bad)
                facts["frozen_checked"] = len(FROZEN_FILES)
                # 로컬 guide 섹션 블록을 가진 기존 LIVE 13종 모두 유지 확인
                check("live13_guide_blocks_present", all('class="guide"' in open(os.path.join(REPO_ROOT, "playground", lp), encoding="utf-8").read() for lp in live_pages[:13]), None)
            else:
                # 라이브: 기존 LIVE 13종·공용·가이드 4종·privacy·ads·루트 index sha256 불변 재확인
                live_frozen_bad = []
                for rel, want in FROZEN_FILES.items():
                    url = BASE + rel[len("playground/"):] if rel.startswith("playground/") else SITE_BASE + rel
                    try:
                        st_f, fb = http_get(url)
                        got = hashlib.sha256(fb).hexdigest()
                        if st_f != 200 or got != want:
                            live_frozen_bad.append([rel, st_f, got[:12], want[:12]])
                    except Exception as e:
                        live_frozen_bad.append([rel, str(e)[:40]])
                check("live_frozen_files_unchanged", len(live_frozen_bad) == 0, live_frozen_bad)
                facts["live_frozen_checked"] = len(FROZEN_FILES)

            # 홈 데이터 집계 가드 (로컬·라이브 모두 허브 페이지에서 확인)
            ctx9 = browser.new_context(viewport={"width": 1280, "height": 800})
            p9 = ctx9.new_page(); p9.goto(HUB_URL, wait_until="load"); p9.wait_for_timeout(600)
            hd = js(p9, "(() => { const m = window.PLAYGROUND_HOME.modules; const beat = m.filter(x=>x.category==='beat'); return {total: m.length, live: m.filter(x=>x.status==='live').length, soon: m.filter(x=>x.status==='soon').length, nb: m.filter(x=>x.id==='newyear-bell').map(x=>({status:x.status,href:x.href,moduleKey:x.moduleKey,badge:x.badge,img:x.img})), ts: m.some(x=>x.id==='ten-seconds'), beatLive: beat.filter(x=>x.status==='live').length, beatSoon: beat.filter(x=>x.status==='soon').length }; })()")
            facts["home_data"] = hd
            check("home_data_counts_29_14_15", hd["total"] == 29 and hd["live"] == 14 and hd["soon"] == 15 and hd["nb"] == [{"status": "live", "href": "newyear-bell.html", "moduleKey": "newyear_bell", "badge": "박자·반응 4번째 LIVE", "img": "assets/home/thumb-newyear-bell.webp"}] and hd["ts"] is False and hd["beatLive"] == 4 and hd["beatSoon"] == 2, hd)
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
