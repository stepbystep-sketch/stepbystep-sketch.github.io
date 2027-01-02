#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 Day11 「보기왕 고드름 피하기」(playground/icicle-dodge.html) + 허브 LIVE 16 로컬·라이브 전수 검증 (Playwright)

검증 항목 (AI 팀 게시판 2027-01 대화 156~158행 · 제작본 + 교차검토 필수 수정 2건 + 등급선 안A 550/900/1150 + 경미 2건)
  · 공통: JS 콘솔·페이지 에러 0 / 375·667·1280 가로 스크롤 0 / AdSense head·privacy 푸터·adMode=own / 100% 무제한·게스트
  · 첫 화면: 규칙 한 줄·난이도 미리보기 3칸·시작 버튼·내 최고기록·기기 리더보드·커뮤니티 랭킹 버튼·guide 섹션
  · 카피: 내부 용어 0 · 고드름 통과 +15·아슬 +25·눈송이 +20·황금 +40·생존 +5·하트 3개 1초 무적·등급 550/900/1150
  · 교차검토 수정: ① pointer-events:none + clientX-rect + setPointerCapture + dragging ② 몸통 구간 상시 충돌·무적 중 o.hit=true·통과/아슬은 !passed&&!hit&&y>playerTop+58 ③ 등급선 550/900/1150 ④ prevBest 선조회(동점 신기록 아님)·화살표 preventDefault
  · 조작: 실드래그(플레이어 위에서 시작해도 순간이동 없음)·←→ 키 이동·preventDefault
  · 로직: 30초·하트 3개·1초 무적·통과 +15·아슬 +25(34≤dist<72)·눈송이 +20·황금 +40(15%)·생존 1초 +5·3단계 가속(900/260→700/365→520/485)
  · 완주/하트 소진/중도 종료 · 결과 화면·1080×1350 PNG 카드
  · 기록: pg_records_v1.games.icicle_dodge(best·bestScore·last·plays·bestNears·grade·history) Math.max 병합 · pg_board_icicle_dodge TOP5 · KST 날짜
  · 안전: localStorage.setItem 예외 무장애 · 기존 단독 저장 위치(pg_records_v1.icicle_dodge) 호환
  · 커뮤니티 랭킹: PlaygroundAuth BOARDS.icicle_dodge 등록·리더보드 모달 로드·reportResult guest 응답
  · 허브: LIVE 16 · 준비중 13(총 29) · 아케이드 LIVE 5/6 · icicle-dodge 카드·썸네일 640×480 · gravity-runner 제거 · 내 최고기록 행 · 진입
  · 소개·sitemap 링크 / firestore.rules · 동결: 기존 LIVE 15종·guide 4종·공용 자산·privacy·ads.txt·루트 index sha256 불변

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_icicle_dodge.py
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_icicle_dodge.py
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
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-icicle-dodge-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-icicle-dodge-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8817)
BASE_URL = os.environ.get("PG_BASE_URL")
if BASE_URL:
    BASE = BASE_URL if BASE_URL.endswith("/") else BASE_URL + "/"
else:
    BASE = f"http://127.0.0.1:{PORT}/playground/"

GAME_URL = BASE + "icicle-dodge.html"
HUB_URL = BASE
SITE_BASE = BASE.replace("/playground/", "/")
PRIVACY_URL = SITE_BASE + "privacy.html"
SITEMAP_URL = SITE_BASE + "sitemap.xml"
ABOUT_URL = BASE + "about.html"

D = "window.__icDebug"

BAD_COPY = ["피클", "플러스원", "제미나이", "Muse", "배포 시", "잭팟", "환전", "도박", "현금 보상", "티켓이 부족"]
REQ_COPY = ["무료 오락용", "유료 결제 없음", "현금/상품/경품 없음", "개인정보 직접 수집 없음"]

# 2027-01-02 Day11 배포 시점 sha256 — Day11에서 무변경이어야 하는 파일(기존 LIVE 15종 + guide 4종 + 공용 + privacy/ads/루트 index + Day8~10 썸네일)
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
    "playground/newyear-bell.html": "3e84a6f61a35f11f6ee9705afbab78f193e8a337c43ff7f3942964d65d08b6f9",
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
    "playground/assets/home/thumb-newyear-bell.webp": "a168914b092d7f68df408b8682879ed2708020bc591d4fe992f29a6efce7df25",
    "playground/assets/home/thumb-snow-rabbit.webp": "eaeadb83cc26f81216b13ec7d87b04449397c7049ee8fd0aef10101c7fccc960",
    "playground/yut-race.html": "b3cd9c5e12209f58c5eb6bb413e2ddfb9858063307df6739732b8fcfddcdab44",
    "playground/assets/home/thumb-yut-race.webp": "389675861885c326425db7383659c7e5ce28096d8d2fdf8fa590b21fa52b5910",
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
        print("FAIL:", name, str(detail)[:300])


def js(page, expr):
    return page.evaluate(expr)


def snap(page):
    return page.evaluate(f"{D}.snapshot()")


def new_page(browser, vw=375, vh=812, touch=True, storage=None):
    ctx = browser.new_context(viewport={"width": vw, "height": vh}, has_touch=touch)
    if storage:
        ctx.add_init_script("(() => { try { localStorage.setItem('pg_records_v1', %s); } catch (e) {} })();" % json.dumps(json.dumps(storage)))
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(("pageerror", str(e)[:200])))
    pg.on("console", lambda m: errs.append(("console", m.text[:200])) if m.type == "error" else None)
    return ctx, pg, errs


def fresh(pg):
    """수동 모드에서 판을 초기화하고 시작한다 (자동 스폰 끔)."""
    pg.evaluate(f"{D}.toLobby()")
    pg.evaluate(f"{D}.setManual(true)")
    pg.evaluate(f"{D}.setAuto({{spawn:false}})")
    return pg.evaluate(f"{D}.startGame()")


def main():
    t0 = time.time()
    srv = None
    if not BASE_URL:
        srv = serve_local()
    facts = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            # ═══════════ 1. 로비 (375×812) ═══════════
            ctx, pg, errs = new_page(browser, 375, 812)
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(700)
            check("title", "보기왕 고드름 피하기" in pg.title() and "놀이터" in pg.title(), pg.title())
            check("debug_api", pg.evaluate(f"!!{D}") is True, None)
            check("console_errors_lobby", len(errs) == 0, errs[:4])

            body_text = pg.evaluate("document.body.innerText")
            facts["bad_copy_hits"] = [w for w in BAD_COPY if w in body_text]
            check("no_internal_terms_visible", len(facts["bad_copy_hits"]) == 0, facts["bad_copy_hits"])
            check("required_disclaimers", all(w in body_text for w in REQ_COPY), [w for w in REQ_COPY if w not in body_text])
            check("unlimited_copy", "100% 무제한 플레이" in body_text and "횟수 제한 없음" in body_text, None)
            check("rule_one_copy", "30초 동안 드래그로 고드름을 피하고 눈송이를 모으세요!" in body_text, None)
            check("rule_copy_scores", all(x in body_text for x in ["고드름 통과 +15점", "아슬아슬 +25점", "눈송이 +20점", "황금 눈송이 +40점", "1초 생존 +5점"]), None)
            check("rule_copy_hearts", "하트 −1" in body_text and "❤️ 3개" in body_text and "1초 무적" in body_text, None)
            check("rule_copy_3phase", "3단계 가속" in body_text, None)
            check("rule_copy_grades_550_900_1150", "550" in body_text and "900" in body_text and "1150" in body_text and "골드 보기왕" in body_text, None)
            check("lobby_preview_3", pg.evaluate("document.querySelectorAll('#phasePreview .pp-item').length") == 3, None)
            check("start_btn_exists", pg.evaluate("!!document.getElementById('startBtn') && document.getElementById('startBtn').offsetHeight >= 56"), None)
            check("lobby_best_empty", pg.evaluate("document.getElementById('best').textContent") == "아직 기록이 없어요", None)
            check("lobby_device_board_empty", "아직 기록이 없어요" in pg.evaluate("document.getElementById('board-list').textContent"), None)
            check("adsense_head_snippet", "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3391503365418430" in pg.content(), None)
            check("ad_mode_own", pg.evaluate("document.body.getAttribute('data-ad-mode')") == "own", pg.evaluate("document.body.getAttribute('data-ad-mode')"))
            check("privacy_footer_link", pg.evaluate("!!document.querySelector('.pg-foot a[href=\\\"../privacy.html\\\"]')"), None)
            check("shared_scripts_loaded", pg.evaluate("!!window.Playground && !!window.PlaygroundAuth"), None)
            check("guide_section_present", pg.evaluate("!!document.querySelector('section.guide') && document.querySelector('section.guide').innerText.includes('보기왕 고드름 피하기 소개')"), None)
            check("guide_visible_in_lobby", pg.evaluate("getComputedStyle(document.querySelector('section.guide')).display") != "none", None)
            ov = pg.evaluate("({sw: document.documentElement.scrollWidth, iw: innerWidth})")
            check("lobby_375_no_hscroll", ov["sw"] <= ov["iw"], ov)
            # 화살표 preventDefault — 로비에서는 막지 않음
            pd_lobby = pg.evaluate("(() => { const e = new KeyboardEvent('keydown', {key:'ArrowRight', bubbles:true, cancelable:true}); const r = document.dispatchEvent(e); return {canceled: !r, prevented: e.defaultPrevented}; })()")
            check("arrow_not_prevented_in_lobby", pd_lobby["prevented"] is False, pd_lobby)
            pg.evaluate("document.dispatchEvent(new KeyboardEvent('keyup', {key:'ArrowRight', bubbles:true}))")
            pg.screenshot(path=os.path.join(SHOT_DIR, "lobby_375.png"), full_page=True)

            # ═══════════ 2. 상수·규칙 매핑 ═══════════
            C = pg.evaluate(f"{D}.constants")
            facts["constants"] = C
            check("const_duration_30", C["DURATION"] == 30, C["DURATION"])
            check("const_hearts_3", C["HEARTS_MAX"] == 3, C["HEARTS_MAX"])
            check("const_invuln_1000", C["INVULN_MS"] == 1000, C["INVULN_MS"])
            check("const_phases", C["PHASES"] == [{"until": 10, "spawn": 900, "speed": 260}, {"until": 20, "spawn": 700, "speed": 365}, {"until": 30, "spawn": 520, "speed": 485}], C["PHASES"])
            check("const_flake", C["FLAKE_SPAWN_MS"] == 2200 and abs(C["FLAKE_SPEED_MULT"] - 0.62) < 1e-9 and abs(C["GOLD_CHANCE"] - 0.15) < 1e-9, [C["FLAKE_SPAWN_MS"], C["FLAKE_SPEED_MULT"], C["GOLD_CHANCE"]])
            check("const_scores", [C["PASS_SCORE"], C["NEAR_SCORE"], C["FLAKE_SCORE"], C["GOLD_SCORE"], C["SURVIVE_SCORE"]] == [15, 25, 20, 40, 5], [C["PASS_SCORE"], C["NEAR_SCORE"], C["FLAKE_SCORE"], C["GOLD_SCORE"], C["SURVIVE_SCORE"]])
            check("const_geometry", C["PLAYER_HALF"] == 34 and C["NEAR_BAND"] == 72 and C["FLAKE_HALF"] == 46 and C["ICICLE_H"] == 58 and C["FLAKE_H"] == 34, None)
            check("const_key_speed", abs(C["KEY_SPEED"] - 0.42) < 1e-9, C["KEY_SPEED"])
            check("const_ids", C["GAME_KEY"] == "icicle_dodge" and C["BOARD_ID"] == "icicle_dodge" and C["REC_KEY"] == "pg_records_v1" and C["BOARD_KEY"] == "pg_board_icicle_dodge", None)
            check("const_grades", [g["min"] for g in C["GRADES"]] == [0, 550, 900, 1150] and [g["name"] for g in C["GRADES"]] == ["눈사람 수습생", "브론즈 보기왕", "실버 보기왕", "골드 보기왕"], C["GRADES"])
            ph_ok = all(pg.evaluate(f"{D}.phaseFor({t})")["spawn"] == s and pg.evaluate(f"{D}.phaseFor({t})")["speed"] == v for t, s, v in [(0, 900, 260), (9.99, 900, 260), (10, 700, 365), (19.99, 700, 365), (20, 520, 485), (29.9, 520, 485)])
            check("phase_for_boundaries", ph_ok, None)
            gr_ok = all(pg.evaluate(f"{D}.gradeFor({n})")["name"] == nm for n, nm in [(0, "눈사람 수습생"), (549, "눈사람 수습생"), (550, "브론즈 보기왕"), (899, "브론즈 보기왕"), (900, "실버 보기왕"), (1149, "실버 보기왕"), (1150, "골드 보기왕"), (2000, "골드 보기왕")])
            check("grade_for_550_900_1150", gr_ok, None)

            # ═══════════ 3. 교차검토 수정 정적 확인 (소스) ═══════════
            if not BASE_URL:
                src = open(os.path.join(REPO_ROOT, "playground/icicle-dodge.html"), encoding="utf-8").read()
            else:
                _, sb = http_get(GAME_URL)
                src = sb.decode("utf-8", "ignore")
            facts["game_src_len"] = len(src)
            check("src_pointer_events_none", "#player{" in src and "pointer-events:none" in src and ".ground{pointer-events:none" in src, None)
            check("src_clientx_rect", "e.clientX - stage.getBoundingClientRect().left" in src, None)
            check("src_set_pointer_capture", "stage.setPointerCapture(e.pointerId)" in src, None)
            check("src_body_band_collision", "tipY >= playerTop + 14 && o.y <= playerTop + 54" in src, None)
            check("src_hit_flag_before_invuln", "o.hit = true;" in src and "if (clock >= invulnUntil)" in src, None)
            check("src_pass_only_not_hit", "!o.passed && !o.hit && o.y > playerTop + 58" in src, None)
            check("src_arrow_prevent_default", "if (playing) e.preventDefault();" in src, None)
            check("src_prevbest_before_save", "var prevBest = Math.max(0, Math.floor(Number(cur.bestScore)" in src and "var isNewBest = runScore > prevBest;" in src, None)
            check("src_grades_1150", "min: 550" in src and "min: 900" in src and "min: 1150" in src, None)
            check("src_near_band_copy", "아슬아슬" in src and "+25" in src and "아슬! +25" in src, None)

            # ═══════════ 4. 게임 로직 (수동 모드) ═══════════
            pg.evaluate(f"{D}.resetRecords()")
            pg.evaluate(f"{D}.setManual(true)")
            pg.evaluate(f"{D}.setAuto({{spawn:false}})")
            s = pg.evaluate(f"{D}.startGame()")
            check("start_state", s["mode"] == "playing" and s["lobbyHidden"] is True and s["gameHidden"] is False and s["resultHidden"] is True and s["score"] == 0 and s["hearts"] == 3 and s["objs"] == [] and s["clock"] == 0, s["mode"])
            check("start_time_text", s["time"] == "⏱ 30.0초", s["time"])
            check("start_hearts_text", s["heartsText"] == "❤️❤️❤️", s["heartsText"])
            check("start_score_text", s["scoreText"] == "점수 0", s["scoreText"])
            check("start_player_center", abs(s["px"] - s["W"] / 2) < 1.5, [s["px"], s["W"]])
            check("start_stage_size", s["W"] > 300 and s["H"] > 300, [s["W"], s["H"]])
            check("player_pointer_events_none", pg.evaluate("getComputedStyle(document.getElementById('player')).pointerEvents") == "none", None)
            check("ground_pointer_events_none", pg.evaluate("getComputedStyle(document.querySelector('#stage .ground')).pointerEvents") == "none", None)
            check("stage_touch_action_none", pg.evaluate("getComputedStyle(document.getElementById('stage')).touchAction") == "none", None)
            ovp = pg.evaluate("({sw: document.documentElement.scrollWidth, iw: innerWidth, sh: document.documentElement.scrollHeight, ih: innerHeight})")
            facts["play_layout_375x812"] = ovp
            check("play_375_no_hscroll", ovp["sw"] <= ovp["iw"], ovp)
            pg.set_viewport_size({"width": 375, "height": 667})
            pg.wait_for_timeout(160)
            ovp2 = pg.evaluate("({sw: document.documentElement.scrollWidth, iw: innerWidth, sh: document.documentElement.scrollHeight, ih: innerHeight})")
            facts["play_layout_375x667"] = ovp2
            check("play_375x667_onescreen", ovp2["sh"] <= 667 and ovp2["sw"] <= 375, ovp2)
            check("guide_hidden_in_playing", pg.evaluate("getComputedStyle(document.querySelector('section.guide')).display") == "none", None)
            check("header_hidden_in_playing", pg.evaluate("getComputedStyle(document.querySelector('.pg-top')).display") == "none", None)
            pg.screenshot(path=os.path.join(SHOT_DIR, "play_375x667.png"))
            pg.set_viewport_size({"width": 375, "height": 812})
            pg.wait_for_timeout(140)

            # 4-1. 화살표 키 이동 + preventDefault (playing)
            s0 = snap(pg)
            pg.keyboard.down("ArrowRight")
            s = pg.evaluate(f"{D}.advance(200)")
            pg.keyboard.up("ArrowRight")
            check("key_right_moves", abs((s["px"] - s0["px"]) - 84) < 2.0, [s0["px"], s["px"]])
            pg.keyboard.down("ArrowLeft")
            s = pg.evaluate(f"{D}.advance(200)")
            pg.keyboard.up("ArrowLeft")
            check("key_left_moves", abs(s["px"] - s0["px"]) < 2.0, [s0["px"], s["px"]])
            pd_play = pg.evaluate("(() => { const e = new KeyboardEvent('keydown', {key:'ArrowLeft', bubbles:true, cancelable:true}); document.dispatchEvent(e); document.dispatchEvent(new KeyboardEvent('keyup', {key:'ArrowLeft', bubbles:true})); return e.defaultPrevented; })()")
            check("arrow_prevented_in_playing", pd_play is True, pd_play)
            # 드래그 좌표: setPx 는 34~W-34 로 클램프
            s = pg.evaluate(f"{D}.setPx(5)")
            check("px_clamp_left", abs(s["px"] - 34) < 0.01, s["px"])
            s = pg.evaluate(f"{D}.setPx(99999)")
            check("px_clamp_right", abs(s["px"] - (s["W"] - 34)) < 0.01, [s["px"], s["W"]])

            # 4-2. 통과 +15 (원거리)
            s = fresh(pg)
            pt = s["playerTop"]
            pg.evaluate(f"{D}.setPx(60)")
            pg.evaluate(f"{D}.forceIcicle(300, {pt + 40}, 600)")
            s = pg.evaluate(f"{D}.advance(30)")
            check("pass_not_yet_at_body_end", s["score"] == 0 and s["passes"] == 0, [s["score"], s["passes"]])
            s = pg.evaluate(f"{D}.advance(10)")
            check("pass_15", s["score"] == 15 and s["passes"] == 1 and s["nears"] == 0 and s["msg"] == "고드름 통과 +15", [s["score"], s["passes"], s["nears"], s["msg"]])
            s = pg.evaluate(f"{D}.advance(120)")
            check("pass_counted_once", s["passes"] == 1 and s["score"] == 15, [s["passes"], s["score"]])

            # 4-3. 아슬아슬 +25 (34 <= dist < 72)
            s = fresh(pg)
            pt = s["playerTop"]
            pg.evaluate(f"{D}.setPx(60)")
            pg.evaluate(f"{D}.forceIcicle(110, {pt + 40}, 600)")
            s = pg.evaluate(f"{D}.advance(40)")
            check("near_25", s["score"] == 25 and s["nears"] == 1 and s["passes"] == 0 and s["msg"] == "아슬아슬! +25" and s["msgClass"] == "near", [s["score"], s["nears"], s["msg"]])
            check("near_no_damage", s["hearts"] == 3 and s["hits"] == 0, [s["hearts"], s["hits"]])
            # 경계: dist 72 → 아슬 아님(+15), dist 34 → 아슬(+25)
            s = fresh(pg)
            pt = s["playerTop"]
            pg.evaluate(f"{D}.setPx(60)")
            pg.evaluate(f"{D}.forceIcicle(132, {pt + 40}, 600)")
            s = pg.evaluate(f"{D}.advance(40)")
            check("near_band_edge_72_is_pass", s["passes"] == 1 and s["nears"] == 0 and s["score"] == 15, [s["passes"], s["nears"], s["score"]])
            s = fresh(pg)
            pt = s["playerTop"]
            pg.evaluate(f"{D}.setPx(60)")
            pg.evaluate(f"{D}.forceIcicle(94, {pt + 40}, 600)")
            s = pg.evaluate(f"{D}.advance(40)")
            check("near_band_edge_34_is_near", s["nears"] == 1 and s["passes"] == 0 and s["score"] == 25 and s["hearts"] == 3, [s["passes"], s["nears"], s["score"], s["hearts"]])

            # 4-4. 몸통 구간 충돌 · 1초 무적 · 무적 중 o.hit=true(+15 차단)
            s = fresh(pg)
            pt = s["playerTop"]
            pg.evaluate(f"{D}.setPx(100)")
            pg.evaluate(f"{D}.forceIcicle(100, {pt - 30}, 600)")
            s = pg.evaluate(f"{D}.advance(10)")
            check("hit_body_band", s["hearts"] == 2 and s["hits"] == 1 and s["invulnActive"] is True and s["heartsText"] == "❤️❤️🖤", [s["hearts"], s["hits"], s["heartsText"]])
            check("hit_msg_and_class", "하트 −1" in s["msg"] and s["msgClass"] == "hit", [s["msg"], s["msgClass"]])
            check("hit_no_pass_score", s["score"] == 0 and s["passes"] == 0, [s["score"], s["passes"]])
            check("hit_invuln_class", "invuln" in s["playerClass"], s["playerClass"])
            # 무적 중 정면 충돌: 하트 그대로, o.hit=true → 통과 점수 없음
            pg.evaluate(f"{D}.forceIcicle(100, {pt - 30}, 600)")
            s = pg.evaluate(f"{D}.advance(10)")
            check("invuln_second_hit_no_heart_loss", s["hearts"] == 2 and s["hits"] == 1, [s["hearts"], s["hits"]])
            hit_flags = [o for o in s["objs"] if o["type"] == "icicle"]
            check("invuln_hit_flag_true", len(hit_flags) == 2 and all(o["hit"] is True for o in hit_flags), hit_flags)
            s = pg.evaluate(f"{D}.advance(300)")
            check("invuln_icicles_no_pass_score", s["passes"] == 0 and s["nears"] == 0 and s["score"] == 0, [s["passes"], s["nears"], s["score"]])
            s = pg.evaluate(f"{D}.advance(700)")
            check("invuln_expires_after_1000ms", s["invulnActive"] is False and "invuln" not in s["playerClass"], [s["clock"], s["invulnUntil"], s["invulnActive"]])
            check("survival_tick_5", s["score"] == 5, [s["score"], s["clock"]])
            # 무적 종료 후 재피격 → 하트 1
            pg.evaluate(f"{D}.forceIcicle(100, {pt - 30}, 600)")
            s = pg.evaluate(f"{D}.advance(10)")
            check("hit_again_after_invuln", s["hearts"] == 1 and s["hits"] == 2, [s["hearts"], s["hits"]])

            # 4-5. 하트 소진 → hit 종료
            s = pg.evaluate(f"{D}.advance(1000)")
            check("invuln_expires_again", s["invulnActive"] is False, [s["clock"], s["invulnUntil"]])
            pg.evaluate(f"{D}.forceIcicle(100, {pt - 30}, 600)")
            s = pg.evaluate(f"{D}.advance(10)")
            facts["hit_finish"] = {"score": s["score"], "result": s["result"]}
            check("hearts_zero_finish", s["mode"] == "over" and s["result"] is not None and s["result"]["reason"] == "hit" and s["result"]["hearts"] == 0, [s["mode"], s["result"] and s["result"]["reason"]])
            check("hit_finish_msg", "하트 소진!" in s["msg"], s["msg"])
            check("result_view_visible", s["resultHidden"] is False and s["gameHidden"] is True and s["lobbyHidden"] is True, None)
            check("result_grade_badge", pg.evaluate("document.getElementById('resGrade').textContent") == "⛄ 눈사람 수습생", pg.evaluate("document.getElementById('resGrade').textContent"))
            check("result_score_text", pg.evaluate("document.getElementById('resScore').textContent") == str(s["result"]["score"]) + "점", pg.evaluate("document.getElementById('resScore').textContent"))
            check("result_new_best_ribbon", pg.evaluate("document.getElementById('bestRibbon').hidden") is False and "NEW BEST" in pg.evaluate("document.getElementById('bestRibbon').textContent"), None)
            check("result_objs_cleared", s["objCount"] == 0, s["objCount"])
            rec1 = pg.evaluate(f"{D}.getRecords()")
            facts["records_after_hit"] = rec1
            check("record_1_saved", rec1["bestScore"] == s["result"]["score"] and rec1["best"] == s["result"]["score"] and rec1["lastScore"] == s["result"]["score"] and rec1["plays"] == 1 and rec1["grade"] == "눈사람 수습생", rec1)
            check("record_1_history", isinstance(rec1.get("history"), list) and len(rec1["history"]) == 1 and rec1["history"][0]["hits"] == 3, rec1.get("history"))
            db1 = pg.evaluate(f"{D}.getDeviceBoard()")
            check("device_board_1", len(db1) == 1 and db1[0]["score"] == s["result"]["score"] and db1[0]["date"] == pg.evaluate(f"{D}.kstDate()") and len(db1[0]["date"]) == 10, db1)
            check("lp_records_under_games", pg.evaluate("(() => { const o = JSON.parse(localStorage.getItem('pg_records_v1')); return !!(o.games && o.games.icicle_dodge && o.games.icicle_dodge.bestScore >= 0) && !o.icicle_dodge; })()"), None)

            # 4-6. 30초 완주(생존 +5/초 ×30 = 150) · 등급·카드
            s = pg.evaluate(f"{D}.retry()")
            check("retry_after_over", s["mode"] == "playing" and s["score"] == 0 and s["hearts"] == 3 and s["clock"] == 0 and s["result"] is None, s["mode"])
            s = pg.evaluate(f"{D}.advance(990)")
            check("survive_not_yet_990", s["score"] == 0, [s["score"], s["clock"]])
            s = pg.evaluate(f"{D}.advance(10)")
            check("survive_5_at_1000", s["score"] == 5, [s["score"], s["clock"]])
            s = pg.evaluate(f"{D}.advance(29000)")
            facts["time_finish"] = {"score": s["score"], "clock": s["clock"], "result": {k: s["result"][k] for k in ["score", "reason", "newBest", "bestScore", "prevBest", "grade", "plays", "hearts"]} if s["result"] else None}
            check("time_finish_at_30s", s["mode"] == "over" and s["result"]["reason"] == "time" and abs(s["clock"] - 30000) < 1, [s["mode"], s["clock"], s["result"] and s["result"]["reason"]])
            check("time_finish_score_150", s["score"] == 150 and s["result"]["score"] == 150, [s["score"], s["result"]["score"]])
            check("time_finish_time_text", s["time"] == "⏱ 0.0초", s["time"])
            check("time_finish_new_best", s["result"]["newBest"] is True and s["result"]["prevBest"] == 10 and s["result"]["bestScore"] == 150, facts["time_finish"]["result"])
            check("time_finish_msg", s["msg"].startswith("🎉 신기록! 30초 완주! 150점"), s["msg"])
            check("result_card_canvas_1080x1350", pg.evaluate("document.getElementById('resultCanvas').width === 1080 && document.getElementById('resultCanvas').height === 1350"), None)
            durl = pg.evaluate(f"{D}.resultCardDataURL()")
            png_bytes = base64.b64decode(durl.split(",", 1)[1]) if durl.startswith("data:image/png;base64,") else b""
            facts["result_card_png_bytes"] = len(png_bytes)
            check("result_card_png_data", durl.startswith("data:image/png;base64,") and len(png_bytes) > 20000, len(png_bytes))
            try:
                im = Image.open(io.BytesIO(png_bytes))
                check("result_card_png_1080x1350", im.size == (1080, 1350), im.size)
            except Exception as e:
                check("result_card_png_1080x1350", False, str(e)[:80])
            pg.wait_for_timeout(250)
            pg.screenshot(path=os.path.join(SHOT_DIR, "result_375.png"), full_page=True)
            rec2 = pg.evaluate(f"{D}.getRecords()")
            check("record_2_after_time", rec2["bestScore"] == 150 and rec2["plays"] == 2 and rec2["lastScore"] == 150 and rec2["bestNears"] == 0 and len(rec2["history"]) == 2 and rec2["history"][0]["score"] == 150 and rec2["history"][1]["score"] == 10, rec2)
            db2 = pg.evaluate(f"{D}.getDeviceBoard()")
            check("device_board_sorted_desc", len(db2) == 2 and db2[0]["score"] == 150 and db2[1]["score"] == 10, db2)
            check("best_chip_150", s["bestChip"] == "🏆 MY BEST 150점", s["bestChip"])

            # 4-7. 동점은 신기록 아님 (prevBest 선조회)
            s = pg.evaluate(f"{D}.retry()")
            s = pg.evaluate(f"{D}.advance(30000)")
            check("tie_not_new_best", s["result"]["score"] == 150 and s["result"]["newBest"] is False and s["result"]["prevBest"] == 150 and s["result"]["bestScore"] == 150, {k: s["result"][k] for k in ["score", "newBest", "prevBest", "bestScore"]})
            check("tie_ribbon_hidden", pg.evaluate("document.getElementById('bestRibbon').hidden") is True, None)
            check("tie_msg_not_new_best", s["msg"].startswith("30초 완주! 150점") and "신기록" not in s["msg"], s["msg"])
            rec3 = pg.evaluate(f"{D}.getRecords()")
            check("record_3_plays", rec3["plays"] == 3 and rec3["bestScore"] == 150 and len(rec3["history"]) == 3, [rec3["plays"], rec3["bestScore"], len(rec3["history"])])

            # 4-8. 눈송이 +20 / 황금 +40 / 범위 밖은 미획득 / 신기록(아슬 포함) → 중도 종료
            s = pg.evaluate(f"{D}.retry()")
            pt = s["playerTop"]
            pg.evaluate(f"{D}.setPx(100)")
            pg.evaluate(f"{D}.forceFlake(120, {pt + 10}, 100, false)")
            s = pg.evaluate(f"{D}.advance(10)")
            check("flake_20", s["flakes"] == 1 and s["golds"] == 0 and s["score"] == 20 and s["msg"] == "❄️ 눈송이 +20", [s["flakes"], s["golds"], s["score"], s["msg"]])
            pg.evaluate(f"{D}.forceFlake(300, {pt + 10}, 100, false)")
            s = pg.evaluate(f"{D}.advance(10)")
            check("flake_out_of_range_missed", s["flakes"] == 1, s["flakes"])
            pg.evaluate(f"{D}.forceFlake(120, {pt + 10}, 100, true)")
            s = pg.evaluate(f"{D}.advance(10)")
            check("gold_40", s["golds"] == 1 and s["score"] == 60 and s["msg"] == "✨ 황금 눈송이! +40", [s["golds"], s["score"], s["msg"]])
            pg.evaluate(f"{D}.forceFlake(120, {pt + 10}, 100, true)")
            s = pg.evaluate(f"{D}.advance(10)")
            pg.evaluate(f"{D}.forceFlake(120, {pt + 10}, 100, true)")
            s = pg.evaluate(f"{D}.advance(10)")
            check("three_golds_total", s["golds"] == 3 and s["flakes"] == 1 and s["score"] == 140, [s["golds"], s["flakes"], s["score"]])
            pg.evaluate(f"{D}.setPx(60)")
            pg.evaluate(f"{D}.forceIcicle(110, {pt + 40}, 600)")
            s = pg.evaluate(f"{D}.advance(40)")
            # 140 + 25 = 165 (생존 1000ms 미도달)
            cur_score = s["score"]
            check("score_after_golds_near", cur_score == 165 and s["nears"] == 1, [s["nears"], cur_score])
            s = pg.evaluate(f"{D}.giveUp()")
            facts["abort_finish"] = {k: s["result"][k] for k in ["score", "aborted", "newBest", "bestScore", "prevBest", "nears", "flakes", "golds"]} if s["result"] else None
            check("abort_result_aborted", s["mode"] == "over" and s["result"]["aborted"] is True and s["result"]["reason"] == "abort", s["result"] and s["result"]["reason"])
            check("abort_badge", pg.evaluate("document.getElementById('resGrade').textContent") == "🚪 중도 종료", pg.evaluate("document.getElementById('resGrade').textContent"))
            check("abort_new_best_165", s["result"]["newBest"] is True and s["result"]["bestScore"] == 165 and s["result"]["prevBest"] == 150, facts["abort_finish"])
            check("abort_ribbon", pg.evaluate("document.getElementById('bestRibbon').hidden") is False and "최고 165점" in pg.evaluate("document.getElementById('bestRibbon').textContent"), pg.evaluate("document.getElementById('bestRibbon').textContent"))
            rec4 = pg.evaluate(f"{D}.getRecords()")
            check("record_4_nears_flakes", rec4["bestScore"] == 165 and rec4["plays"] == 4 and rec4["bestNears"] == 1 and rec4["bestFlakes"] == 1 and rec4["bestGolds"] == 3, rec4)
            db4 = pg.evaluate(f"{D}.getDeviceBoard()")
            check("device_board_top_165", len(db4) == 4 and db4[0]["score"] == 165 and db4[1]["score"] == 150, db4)

            # 4-9. 로비 복귀 · 최고기록 반영
            s = pg.evaluate(f"{D}.toLobby()")
            check("to_lobby", s["mode"] == "lobby" and s["lobbyHidden"] is False and s["gameHidden"] is True and s["resultHidden"] is True, s["mode"])
            bg = pg.evaluate("document.getElementById('bestGrid').textContent")
            check("lobby_best_grid_after_play", ("최고 점수" in bg and "165점" in bg and "아슬아슬" in bg and "1번" in bg and "플레이" in bg and "4판" in bg), bg)
            check("lobby_best_line", "최고 165점" in pg.evaluate("document.getElementById('best').textContent") and "4판" in pg.evaluate("document.getElementById('best').textContent"), pg.evaluate("document.getElementById('best').textContent"))
            check("lobby_device_board_li", pg.evaluate("document.querySelectorAll('#board-list li').length") == 4 and pg.evaluate("document.querySelector('#board-list li').classList.contains('top')") and "165점" in pg.evaluate("document.querySelector('#board-list li').textContent"), pg.evaluate("document.getElementById('board-list').textContent"))
            check("console_errors_manual_flow", len(errs) == 0, errs[:4])

            # 4-10. 스폰 커브 (자동 스폰 켜고 수동 진행)
            s = fresh(pg)
            pg.evaluate(f"{D}.setAuto({{spawn:true}})")
            s = pg.evaluate(f"{D}.advance(300)")
            ic1 = [o for o in s["objs"] if o["type"] == "icicle"]
            check("spawn_first_icicle_by_300ms", len(ic1) == 1 and 234 <= ic1[0]["vy"] <= 299, s["objs"])
            s = pg.evaluate(f"{D}.advance(900)")
            ic2 = [o for o in s["objs"] if o["type"] == "icicle"]
            fls = [o for o in s["objs"] if o["type"] in ("flake", "gold")]
            check("spawn_second_icicle_and_flake_by_1200ms", len(ic2) >= 2 and len(fls) >= 1, {"icicles": len(ic2), "flakes": len(fls), "clock": s["clock"]})
            # 3단계 속도 경계 — phaseFor 로 확인했고, 후반 스폰 속도 범위는 상수로 확인
            pg.evaluate(f"{D}.setAuto({{spawn:false}})")
            ctx.close()

            # ═══════════ 5. 실제 클릭·드래그·타이머 (비수동) ═══════════
            ctx, pg, errs = new_page(browser, 375, 812)
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(600)
            pg.click("#startBtn")
            pg.wait_for_timeout(120)
            s = snap(pg)
            check("real_start_click", s["mode"] == "playing" and s["gameHidden"] is False and s["manual"] is False, s["mode"])
            s0 = snap(pg)
            check("real_start_px_center", abs(s0["px"] - s0["W"] / 2) < 2, [s0["px"], s0["W"]])
            box = pg.evaluate("(() => { const r = document.getElementById('stage').getBoundingClientRect(); return {x:r.left, y:r.top, w:r.width, h:r.height}; })()")
            # 플레이어 위(중앙)에서 드래그 시작 — 예전 offsetX 버그라면 x=34 로 튐
            cx = box["x"] + box["w"] / 2
            cy = box["y"] + box["h"] - 42 - 32
            pg.mouse.move(cx, cy)
            pg.mouse.down()
            pg.mouse.move(box["x"] + 80, cy, steps=4)
            pg.wait_for_timeout(60)
            s = snap(pg)
            check("drag_from_player_no_teleport", abs(s["px"] - 80) <= 3, [round(s["px"], 1), 80])
            pg.mouse.move(box["x"] + 280, cy, steps=6)
            pg.wait_for_timeout(60)
            s = snap(pg)
            check("drag_follows_pointer", abs(s["px"] - 280) <= 3, [round(s["px"], 1), 280])
            pg.mouse.up()
            pg.wait_for_timeout(60)
            # 드래그를 뗀 뒤에는 손을 따라오지 않음
            px_after = snap(pg)["px"]
            pg.mouse.move(box["x"] + 60, cy, steps=3)
            pg.wait_for_timeout(60)
            check("drag_ends_on_pointerup", abs(snap(pg)["px"] - px_after) <= 1, [px_after, snap(pg)["px"]])
            # 키보드 실제 입력
            s0 = snap(pg)
            pg.keyboard.down("ArrowLeft")
            pg.wait_for_timeout(200)
            pg.keyboard.up("ArrowLeft")
            s = snap(pg)
            check("real_keyboard_left_moves", s["px"] < s0["px"] - 30, [s0["px"], s["px"]])
            # 실제 타이머: 시간 감소 · 스폰
            pg.wait_for_timeout(1200)
            s = snap(pg)
            t_left = float(s["time"].replace("⏱", "").replace("초", "").strip())
            check("real_timer_counts_down", s["clock"] >= 0 and t_left < 30.0, [s["time"], s["clock"]])
            check("real_spawn_happens", s["spawns"] >= 1 or s["objCount"] >= 1, [s["spawns"], s["objCount"]])
            check("real_hearts_valid", s["hearts"] in (1, 2, 3), s["hearts"])
            # sound toggle
            pg.evaluate("document.getElementById('muteBtn').click()")
            check("mute_toggle", pg.evaluate("localStorage.getItem('ic_mute_v1')") == "1", None)
            # exit → abort result
            if snap(pg)["mode"] == "playing":
                pg.click("#exitBtn")
                pg.wait_for_timeout(250)
            s = snap(pg)
            check("real_exit_aborts", s["mode"] == "over" and s["result"] is not None and s["result"]["aborted"] is True, [s["mode"], s["result"] and s["result"]["reason"]])
            # retry via button
            pg.click("#retryBtn")
            pg.wait_for_timeout(150)
            s = snap(pg)
            check("real_retry_button", s["mode"] == "playing" and s["score"] == 0 and s["hearts"] == 3, s["mode"])
            pg.click("#exitBtn")
            pg.wait_for_timeout(250)
            pg.click("#lobbyBtn")
            pg.wait_for_timeout(150)
            check("real_lobby_button", snap(pg)["mode"] == "lobby", snap(pg)["mode"])
            check("console_errors_real_flow", len(errs) == 0, errs[:4])
            ctx.close()

            # ═══════════ 6. 새로고침 유지 · 기존 단독 저장 위치 호환 ═══════════
            ctx, pg, errs = new_page(browser, 375, 812, storage={"games": {"icicle_dodge": {"bestScore": 930, "best": 930, "lastScore": 410, "last": 410, "plays": 4, "bestNears": 12, "bestFlakes": 20, "bestGolds": 3, "grade": "실버 보기왕", "bestDate": "2027-01-02T01:00:00.000Z"}}})
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(600)
            bg = pg.evaluate("document.getElementById('bestGrid').textContent")
            check("persisted_best_grid", "최고 점수" in bg and "930점" in bg and "실버 보기왕" in bg and "12번" in bg and "4판" in bg, bg)
            check("persisted_best_chip", pg.evaluate("document.getElementById('bestChip').textContent") == "🏆 MY BEST 930점", pg.evaluate("document.getElementById('bestChip').textContent"))
            check("persisted_board_empty", "아직 기록이 없어요" in pg.evaluate("document.getElementById('board-list').textContent"), None)
            ctx.close()

            ctx, pg, errs = new_page(browser, 375, 812, storage={"icicle_dodge": {"best": 410, "games": 2, "last": 120}})
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(600)
            check("legacy_top_level_record_compat", pg.evaluate(f"JSON.stringify({D}.getRecords())").find('"bestScore":410') >= 0 and pg.evaluate("document.getElementById('bestChip').textContent") == "🏆 MY BEST 410점", pg.evaluate(f"{D}.getRecords()"))
            check("legacy_reads_games_count", pg.evaluate(f"{D}.getRecords()")["plays"] == 2, pg.evaluate(f"{D}.getRecords()"))
            ctx.close()

            # ═══════════ 7. localStorage.setItem 예외 무장애 ═══════════
            ctx = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            ctx.add_init_script("(() => { const orig = Storage.prototype.setItem; Storage.prototype.setItem = function () { throw new Error('quota'); }; window.__origSetItem = orig; })();")
            pg = ctx.new_page()
            errs7 = []
            pg.on("pageerror", lambda e: errs7.append(("pageerror", str(e)[:200])))
            pg.on("console", lambda m: errs7.append(("console", m.text[:200])) if m.type == "error" else None)
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(500)
            pg.evaluate(f"{D}.setManual(true)")
            pg.evaluate(f"{D}.setAuto({{spawn:false}})")
            pg.evaluate(f"{D}.startGame()")
            pt = snap(pg)["playerTop"]
            pg.evaluate(f"{D}.setPx(100)")
            pg.evaluate(f"{D}.forceFlake(120, {pt + 10}, 100, true)")
            pg.evaluate(f"{D}.advance(10)")
            s = pg.evaluate(f"{D}.giveUp()")
            pg.wait_for_timeout(200)
            check("setitem_throw_still_finishes", s["mode"] == "over" and s["result"] is not None and s["score"] == 40, [s["mode"], s["score"]])
            check("setitem_throw_no_page_errors", len([e for e in errs7 if "quota" not in e[1] and "Storage" not in e[1]]) == 0, errs7[:4])
            check("setitem_throw_result_visible", snap(pg)["resultHidden"] is False, None)
            ctx.close()

            # ═══════════ 8. 랭킹 모달 · PlaygroundAuth ═══════════
            ctx, pg, errs = new_page(browser, 375, 812)
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(600)
            check("auth_board_registered", pg.evaluate("!!(window.PlaygroundAuth.BOARDS && window.PlaygroundAuth.BOARDS.icicle_dodge) && window.PlaygroundAuth.BOARDS.icicle_dodge.kind === 'score' && window.PlaygroundAuth.BOARDS.icicle_dodge.game === 'icicle_dodge'"), pg.evaluate("window.PlaygroundAuth.BOARDS && window.PlaygroundAuth.BOARDS.icicle_dodge"))
            check("auth_label", pg.evaluate("window.PlaygroundAuth.BOARDS.icicle_dodge.label") == "보기왕 고드름 피하기 · 최고 점수", pg.evaluate("window.PlaygroundAuth.BOARDS.icicle_dodge && window.PlaygroundAuth.BOARDS.icicle_dodge.label"))
            check("auth_detect_game_from_path", pg.evaluate("(() => { try { return window.PlaygroundAuth.detectGameFromPath ? window.PlaygroundAuth.detectGameFromPath('/playground/icicle-dodge.html') : 'n/a'; } catch (e) { return 'err'; } })()") in ("icicle_dodge", "n/a"), pg.evaluate("document.body.getAttribute('data-pg-game')"))
            pg.click("#openRankBtn")
            pg.wait_for_timeout(1200)
            check("rank_modal_open", pg.evaluate("document.getElementById('rankModal').hidden === false && document.getElementById('rankModal').classList.contains('open')"), None)
            glist = pg.evaluate("document.getElementById('globalList').textContent")
            check("rank_modal_loaded", ("불러오는 중" not in glist) and (len(glist.strip()) > 0), glist[:120])
            pg.screenshot(path=os.path.join(SHOT_DIR, "rank_modal_375.png"), full_page=False)
            pg.click("#closeRankBtn")
            pg.wait_for_timeout(120)
            check("rank_modal_close", pg.evaluate("document.getElementById('rankModal').hidden === true"), None)
            rr = pg.evaluate("window.PlaygroundAuth.reportResult({ boardId: 'icicle_dodge', score: 930, meta: { nears: 5, flakes: 8, golds: 2, grade: '실버 보기왕' }, revived: false })")
            check("report_result_guest", rr and (rr.get("status") == "guest"), rr)
            facts["guest_report"] = rr
            check("console_errors_rank_flow", len(errs) == 0, errs[:4])
            ctx.close()

            # ═══════════ 9. 1280 데스크톱 레이아웃 ═══════════
            ctx, pg, errs = new_page(browser, 1280, 800, touch=False)
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(600)
            ov = pg.evaluate("({sw: document.documentElement.scrollWidth, iw: innerWidth})")
            check("desktop_1280_no_hscroll", ov["sw"] <= ov["iw"], ov)
            pg.evaluate(f"{D}.setManual(true)")
            pg.evaluate(f"{D}.setAuto({{spawn:false}})")
            pg.evaluate(f"{D}.startGame()")
            pg.wait_for_timeout(150)
            ov2 = pg.evaluate("({sw: document.documentElement.scrollWidth, iw: innerWidth, sh: document.documentElement.scrollHeight, ih: innerHeight})")
            facts["play_layout_1280"] = ov2
            check("desktop_1280_play_no_hscroll", ov2["sw"] <= ov2["iw"], ov2)
            pg.screenshot(path=os.path.join(SHOT_DIR, "play_1280.png"))
            check("console_errors_desktop", len(errs) == 0, errs[:4])
            ctx.close()

            # ═══════════ 10. 허브 ═══════════
            ctx, pg, errs = new_page(browser, 1280, 800, touch=False)
            pg.goto(HUB_URL, wait_until="load")
            pg.wait_for_timeout(800)
            hd = js(pg, "(() => { const m = window.PLAYGROUND_HOME.modules; const arc = m.filter(x=>x.category==='arcade'); return {total: m.length, live: m.filter(x=>x.status==='live').length, soon: m.filter(x=>x.status==='soon').length, ic: m.filter(x=>x.id==='icicle-dodge').map(x=>({status:x.status,href:x.href,moduleKey:x.moduleKey,badge:x.badge,img:x.img})), gr: m.some(x=>x.id==='gravity-runner'), arcLive: arc.filter(x=>x.status==='live').length, arcSoon: arc.filter(x=>x.status==='soon').length, arcIds: arc.map(x=>x.id) }; })()")
            facts["home_data"] = hd
            check("home_data_counts_29_16_13", hd["total"] == 29 and hd["live"] == 16 and hd["soon"] == 13, hd)
            check("home_data_icicle_entry", hd["ic"] == [{"status": "live", "href": "icicle-dodge.html", "moduleKey": "icicle_dodge", "badge": "아케이드 5번째 LIVE", "img": "assets/home/thumb-icicle-dodge.webp"}], hd["ic"])
            check("home_data_gravity_removed", hd["gr"] is False, hd["gr"])
            check("home_data_arcade_5_1", hd["arcLive"] == 5 and hd["arcSoon"] == 1 and "icicle-dodge" in hd["arcIds"], hd["arcIds"])
            check("hub_stats_text", "LIVE 16" in pg.evaluate("document.getElementById('hubStats').textContent") and "준비중 13" in pg.evaluate("document.getElementById('hubStats').textContent"), pg.evaluate("document.getElementById('hubStats').textContent"))
            check("hub_live_filter_count", pg.evaluate("document.querySelector('[data-filter=\\\"live\\\"] span').textContent") == "16", pg.evaluate("document.querySelector('[data-filter=\\\"live\\\"] span').textContent"))
            check("hub_drawer_summary", pg.evaluate("document.getElementById('drawerSummary').textContent").startswith("LIVE 16 · 준비중 13"), pg.evaluate("document.getElementById('drawerSummary').textContent"))
            check("hub_card_present", pg.evaluate("document.body.innerText.includes('보기왕 고드름 피하기')"), None)
            pg.goto(HUB_URL + "#game-icicle-dodge", wait_until="load")
            pg.wait_for_timeout(900)
            hub_detail = pg.evaluate("(() => { const d = document.querySelector('.detail, #detail'); return d ? d.innerText : ''; })()")
            facts["hub_detail_head"] = hub_detail[:200]
            check("hub_detail_icicle", "보기왕 고드름 피하기" in hub_detail and "아케이드 5번째 LIVE" in hub_detail and "지금 플레이" in hub_detail, hub_detail[:160])
            check("hub_detail_cta_link", pg.evaluate("!!document.querySelector('a.dt-cta[href=\\\"icicle-dodge.html\\\"]')"), None)
            check("hub_thumb_exists_img", pg.evaluate("Array.from(document.images).some(i => (i.currentSrc || i.src).indexOf('thumb-icicle-dodge') >= 0)"), None)
            pg.screenshot(path=os.path.join(SHOT_DIR, "hub_detail_1280.png"))
            pg.evaluate("document.querySelector('a.dt-cta[href=\\\"icicle-dodge.html\\\"]').click()")
            pg.wait_for_timeout(1200)
            check("hub_cta_navigates", "icicle-dodge.html" in pg.url, pg.url)
            check("hub_module_enter_consumed", pg.evaluate("sessionStorage.getItem('pg_pending_module_enter') === null"), None)
            check("console_errors_hub", len(errs) == 0, errs[:4])
            ctx.close()

            # 허브 내 최고기록 행
            ctx, pg, errs = new_page(browser, 1280, 800, touch=False, storage={"games": {"icicle_dodge": {"bestScore": 930, "best": 930, "lastScore": 410, "plays": 4, "bestNears": 12, "grade": "실버 보기왕", "bestDate": "2027-01-02T02:00:00.000Z"}}})
            pg.goto(HUB_URL + "#game-icicle-dodge", wait_until="load")
            pg.wait_for_timeout(1000)
            hub_txt2 = pg.evaluate("(() => { const d = document.querySelector('.detail, #detail'); return d ? d.innerText : document.body.innerText; })()")
            check("hub_record_rows_icicle", ("최고 점수" in hub_txt2 and "930점" in hub_txt2 and "아슬아슬" in hub_txt2 and "12번" in hub_txt2 and "4판" in hub_txt2), hub_txt2[hub_txt2.find("최고 점수") - 20:hub_txt2.find("최고 점수") + 160] if "최고 점수" in hub_txt2 else "not found")
            ctx.close()

            # ═══════════ 11. 정적 자산·문서 ═══════════
            if not BASE_URL:
                thumb = os.path.join(REPO_ROOT, "playground/assets/home/thumb-icicle-dodge.webp")
                im = Image.open(thumb)
                check("thumb_640x480_webp", im.size == (640, 480) and im.format == "WEBP", [im.size, im.format])
                facts["thumb_bytes"] = os.path.getsize(thumb)
                about_txt = open(os.path.join(REPO_ROOT, "playground/about.html"), encoding="utf-8").read()
                check("about_live16_icicle", "LIVE 16종" in about_txt and 'href="icicle-dodge.html"' in about_txt and "LIVE 15종" not in about_txt, None)
                sm = open(os.path.join(REPO_ROOT, "sitemap.xml"), encoding="utf-8").read()
                check("sitemap_icicle", "playground/icicle-dodge.html</loc><lastmod>2027-01-02</lastmod>" in sm, None)
                rules = open(os.path.join(HERE, "firestore.rules"), encoding="utf-8").read()
                check("rules_icicle_dodge", "b == 'icicle_dodge'" in rules and "icicle_dodge" in rules.split("function isScoreBoard")[1].split("function isLadderBoard")[0] and "icicle_dodge" in rules.split("values")[0], None)
                bad_frozen = []
                for rel, want in FROZEN_FILES.items():
                    got = sha256_file(os.path.join(REPO_ROOT, rel))
                    if got != want:
                        bad_frozen.append([rel, got[:12], want[:12]])
                check("frozen_files_unchanged", len(bad_frozen) == 0, bad_frozen)
                facts["frozen_checked"] = len(FROZEN_FILES)
                live15 = ["brain-snap.html", "swing-memory.html", "putting-distance.html", "neon-ladder.html", "bomb-timer.html", "tail-cut-snake.html", "classic-snake.html", "sweet-potato-volley.html", "newyear-card.html", "stopwatch-5s.html", "bungeoppang-flip.html", "hotpack-catch.html", "snow-rabbit.html", "newyear-bell.html", "yut-race.html"]
                check("live15_guide_blocks_present", all('class="guide"' in open(os.path.join(REPO_ROOT, "playground", lp), encoding="utf-8").read() for lp in live15), None)
                game_txt = open(os.path.join(REPO_ROOT, "playground/icicle-dodge.html"), encoding="utf-8").read()
                check("game_html_no_internal_notes", all(x not in game_txt for x in ["피클", "플러스원", "공통 모듈 연결", "Muse", "제미나이"]), None)
                check("game_html_has_shared_wiring", 'data-pg-game="icicle_dodge"' in game_txt and "playground-auth.js" in game_txt and "playground-shared.js" in game_txt, None)
                check("game_html_has_guide_section", '<section class="guide"' in game_txt and "보기왕 고드름 피하기 소개" in game_txt, None)
                facts["game_local_sha256"] = sha256_file(os.path.join(REPO_ROOT, "playground/icicle-dodge.html"))
                facts["rules_sha256"] = sha256_file(os.path.join(HERE, "firestore.rules"))

            # ═══════════ 12. HTTP ═══════════
            try:
                st, gb = http_get(GAME_URL)
                gtxt = gb.decode("utf-8", "ignore")
                check("game_http_200", st == 200 and "icicle_dodge" in gtxt and "보기왕 고드름 피하기" in gtxt, st)
                facts["game_http_sha256"] = hashlib.sha256(gb).hexdigest()
            except Exception as e:
                check("game_http_200", False, str(e)[:80])
            live_pages = ["brain-snap.html", "swing-memory.html", "putting-distance.html", "neon-ladder.html", "bomb-timer.html", "tail-cut-snake.html", "classic-snake.html", "sweet-potato-volley.html", "newyear-card.html", "stopwatch-5s.html", "bungeoppang-flip.html", "hotpack-catch.html", "snow-rabbit.html", "newyear-bell.html", "yut-race.html", "icicle-dodge.html"]
            bad_links = []
            for lp in live_pages:
                try:
                    st_lp, _ = http_get(BASE + lp)
                    if st_lp != 200:
                        bad_links.append([lp, st_lp])
                except Exception as e:
                    bad_links.append([lp, str(e)[:40]])
            check("all_16_live_pages_200", len(bad_links) == 0, bad_links)
            guide_pages = ["guide-bogeyking.html", "guide-golf.html", "guide-winter.html", "guide-devnotes.html"]
            bad_guides = []
            for gp in guide_pages:
                try:
                    st_gp, ggb = http_get(BASE + gp)
                    if st_gp != 200 or hashlib.sha256(ggb).hexdigest() != FROZEN_FILES["playground/" + gp]:
                        bad_guides.append([gp, st_gp])
                except Exception as e:
                    bad_guides.append([gp, str(e)[:40]])
            check("guide_4_pages_200_and_unchanged", len(bad_guides) == 0, bad_guides)
            try:
                st_th, thb = http_get(BASE + "assets/home/thumb-icicle-dodge.webp")
                imt = Image.open(io.BytesIO(thb))
                check("thumb_http_640x480", st_th == 200 and imt.size == (640, 480) and imt.format == "WEBP", [st_th, imt.size])
            except Exception as e:
                check("thumb_http_640x480", False, str(e)[:80])
            try:
                st_pr, _ = http_get(PRIVACY_URL)
                check("privacy_http_200", st_pr == 200, st_pr)
                st_sm, smb = http_get(SITEMAP_URL)
                check("sitemap_http_has_icicle", st_sm == 200 and b"playground/icicle-dodge.html" in smb and b"<lastmod>2027-01-02</lastmod>" in smb, st_sm)
                st_ab, abb = http_get(ABOUT_URL)
                check("about_http_live16", st_ab == 200 and "LIVE 16종".encode("utf-8") in abb and b"icicle-dodge.html" in abb, st_ab)
            except Exception as e:
                check("static_http_checks", False, str(e)[:80])
            if BASE_URL:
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

            browser.close()
        finally:
            if srv:
                srv.shutdown()

    passed = sum(1 for r in RESULTS if r["ok"])
    out = {"tag": TAG, "base": BASE, "time": time.strftime("%Y-%m-%d %H:%M:%S"), "passed": passed, "total": len(RESULTS),
           "failed": len(RESULTS) - passed, "tests": RESULTS, "facts": facts, "shot_dir": SHOT_DIR, "elapsed_sec": round(time.time() - t0, 1)}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"[{TAG}] PASS {passed}/{len(RESULTS)} — {OUT}")
    if passed != len(RESULTS):
        print("FAILED:", [r["name"] for r in RESULTS if not r["ok"]])
        sys.exit(1)


if __name__ == "__main__":
    main()
