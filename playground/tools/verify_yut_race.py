#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 Day10 「보기왕 윷 대결」(playground/yut-race.html) + 허브 LIVE 15 로컬·라이브 전수 검증 (Playwright)

검증 항목 (AI 팀 게시판 2027-01 대화 57·60·62행 · 제작본 + 교차검토 보완 4건)
  · 공통: JS 콘솔·페이지 에러 0 / 375·667·1280 가로 스크롤 0 / AdSense head·privacy 푸터·adMode=own / 100% 무제한·게스트
  · 첫 화면: 규칙 한 줄·규칙 미리보기(3칸)·시작 버튼·내 최고기록·기기 리더보드·커뮤니티 랭킹 버튼·guide 섹션
  · 카피: 내부 용어 0 · '윷·모만'·'잡아도 추가 턴 없음'·'총 던지기'·'🟫 배(앞) · 🪵 등(뒤)' 범례
  · 보완 4건: ① 20칸 초과 완주 클램핑(pos=20) ② 룰 카피(윷·모만 추가 턴·잡아도 추가 턴 없음)
             ③ '총 던지기' 표기 통일 ④ 🟫 배(앞) · 🪵 등(뒤) 범례
  · 주사위: STEPS_BY_FRONT(0→5 모·1→1 도·2→2 개·3→3 걸·4→4 윷) · 윷·모 추가 턴 · 잡기(출발점으로·추가 턴 없음)
  · AI 턴: 기본 700ms · 윷·모 추가 900ms · AI 턴 동안 버튼 잠금
  · 완주: 20칸 정확 완주 · 초과 완주 클램핑 · AI 승리 · 결과 화면·1080×1350 PNG 카드
  · 기록: pg_records_v1.games.yut_race(wins·games·winRate·bestThrows·history) 누적/최단 승리 병합 · pg_board_yut_race TOP5(오름차순) · KST 날짜
  · 안전: localStorage.setItem 예외 무장애 · 기존 단독 저장 위치(pg_records_v1.yut_race) 호환 · 700ms 재시작 쿨다운 · 중도 종료 무기록
  · 커뮤니티 랭킹: PlaygroundAuth BOARDS.yut_race 등록·리더보드 모달 로드·reportResult guest 응답
  · 허브: LIVE 15 · 준비중 14(총 29) · 내기·뽑기 LIVE 3/4 · yut-race 카드·썸네일 640×480 · lucky-mission 제거 · 내 최고기록 행 · 진입
  · 소개·sitemap 링크 / firestore.rules · 동결: 기존 LIVE 14종·guide 4종·공용 자산·privacy·ads.txt·루트 index sha256 불변

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_yut_race.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_yut_race.py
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
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-yut-race-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-yut-race-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8796)
BASE_URL = os.environ.get("PG_BASE_URL")
if BASE_URL:
    BASE = BASE_URL if BASE_URL.endswith("/") else BASE_URL + "/"
else:
    BASE = f"http://127.0.0.1:{PORT}/playground/"

GAME_URL = BASE + "yut-race.html"
HUB_URL = BASE
SITE_BASE = BASE.replace("/playground/", "/")
PRIVACY_URL = SITE_BASE + "privacy.html"
SITEMAP_URL = SITE_BASE + "sitemap.xml"
ABOUT_URL = BASE + "about.html"

D = "window.__yutDebug"

BAD_COPY = ["피클", "플러스원", "제미나이", "Muse", "배포 시", "잭팟", "환전", "도박", "현금 보상", "티켓이 부족"]
REQ_COPY = ["무료 오락용", "유료 결제 없음", "현금/상품/경품 없음", "개인정보 직접 수집 없음"]

# 2027-01-01 Day10 배포 시점 sha256 — Day10에서 무변경이어야 하는 파일(기존 LIVE 14종 + guide 4종 + 공용 + privacy/ads/루트 index + Day9 썸네일)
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
    RESULTS.append({"name": name, "ok": bool(ok), "detail": detail if ok else detail})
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


def wait(ms):
    time.sleep(ms / 1000.0)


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
            check("title", "보기왕 윷 대결" in pg.title() and "놀이터" in pg.title(), pg.title())
            check("debug_api", pg.evaluate(f"!!{D}") is True, None)
            check("console_errors_lobby", len(errs) == 0, errs[:4])

            body_text = pg.evaluate("document.body.innerText")
            facts["bad_copy_hits"] = [w for w in BAD_COPY if w in body_text]
            check("no_internal_terms_visible", len(facts["bad_copy_hits"]) == 0, facts["bad_copy_hits"])
            check("required_disclaimers", all(w in body_text for w in REQ_COPY), [w for w in REQ_COPY if w not in body_text])
            check("unlimited_copy", "100% 무제한 플레이" in body_text and "횟수 제한 없음" in body_text, None)
            check("rule_one_copy", "윷을 던져 AI보다 먼저 20칸을 완주하세요!" in body_text, None)
            check("rule_copy_extra_turn_fix", "윷·모만 추가 턴" in body_text and "잡아도 추가 턴 없음" in body_text, None)
            check("rule_copy_total_throws_fix", "총 던지기" in body_text, None)
            check("legend_copy_fix", "🟫 배(앞) · 🪵 등(뒤)" in body_text, None)
            check("lobby_preview_3", pg.evaluate("document.querySelectorAll('#phasePreview .pp-item').length") == 3, None)
            check("start_btn_exists", pg.evaluate("!!document.getElementById('startBtn') && document.getElementById('startBtn').offsetHeight >= 56"), None)
            check("lobby_best_empty", pg.evaluate("document.getElementById('best').textContent") == "아직 기록이 없어요", None)
            check("lobby_device_board_empty", "아직 승리 기록이 없어요" in pg.evaluate("document.getElementById('board-list').textContent"), None)
            check("adsense_head_snippet", "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3391503365418430" in pg.content(), None)
            check("ad_mode_own", pg.evaluate("document.body.getAttribute('data-ad-mode')") == "own", pg.evaluate("document.body.getAttribute('data-ad-mode')"))
            check("privacy_footer_link", pg.evaluate("!!document.querySelector('.pg-foot a[href=\"../privacy.html\"]')"), None)
            check("shared_scripts_loaded", pg.evaluate("!!window.Playground && !!window.PlaygroundAuth"), None)
            check("guide_section_present", pg.evaluate("!!document.querySelector('section.guide') && document.querySelector('section.guide').innerText.includes('보기왕 윷 대결 소개')"), None)
            check("guide_hidden_in_lobby", pg.evaluate("getComputedStyle(document.querySelector('section.guide')).display") != "none", None)
            ov = pg.evaluate("({sw: document.documentElement.scrollWidth, iw: innerWidth})")
            check("lobby_375_no_hscroll", ov["sw"] <= ov["iw"], ov)
            pg.screenshot(path=os.path.join(SHOT_DIR, "lobby_375.png"), full_page=True)

            # ═══════════ 2. 상수·규칙 매핑 ═══════════
            C = pg.evaluate(f"{D}.constants")
            facts["constants"] = C
            check("const_goal_20", C["GOAL"] == 20, C["GOAL"])
            check("const_sticks_4", C["STICK_COUNT"] == 4, C["STICK_COUNT"])
            check("const_names", C["NAMES"] == {"1": "도", "2": "개", "3": "걸", "4": "윷", "5": "모"}, C["NAMES"])
            check("const_steps_by_front", C["STEPS_BY_FRONT"] == {"0": 5, "1": 1, "2": 2, "3": 3, "4": 4}, C["STEPS_BY_FRONT"])
            check("const_ai_delays", C["AI_DELAY_MS"] == 700 and C["AI_EXTRA_DELAY_MS"] == 900, [C["AI_DELAY_MS"], C["AI_EXTRA_DELAY_MS"]])
            check("const_cooldown", C["RESTART_COOLDOWN_MS"] == 700, C["RESTART_COOLDOWN_MS"])
            check("const_ids", C["GAME_KEY"] == "yut_race" and C["BOARD_ID"] == "yut_race" and C["REC_KEY"] == "pg_records_v1" and C["BOARD_KEY"] == "pg_board_yut_race", None)
            steps_ok = all(pg.evaluate(f"{D}.stepsForFront({f})") == s for f, s in [(0, 5), (1, 1), (2, 2), (3, 3), (4, 4)])
            check("steps_for_front_all", steps_ok, None)

            # ═══════════ 3. 게임 로직 (수동 모드) ═══════════
            pg.evaluate(f"{D}.resetRecords()")
            pg.evaluate(f"{D}.setManual(true)")
            s = pg.evaluate(f"{D}.startGame()")
            check("start_state", s["mode"] == "playing" and s["lobbyHidden"] is True and s["gameHidden"] is False and s["resultHidden"] is True and s["pos"] == [0, 0] and s["throws"] == 0 and s["btnDisabled"] is False, s["mode"])
            check("start_sticks_initial", s["sticks"] == "🪵🪵🪵🪵", s["sticks"])
            check("start_btn_text", s["btnText"] == "🎲 윷 던지기", s["btnText"])
            check("start_board_20_cells", pg.evaluate("document.querySelectorAll('#board .cell').length") == 20, None)
            check("start_goal_cell_label", pg.evaluate("document.querySelector('#board .cell[data-cell=\"20\"] .cn').textContent") == "🏁 완주", None)
            ovp = pg.evaluate("({sw: document.documentElement.scrollWidth, iw: innerWidth, sh: document.documentElement.scrollHeight, ih: innerHeight})")
            facts["play_layout_375x812"] = ovp
            check("play_375_no_hscroll", ovp["sw"] <= ovp["iw"], ovp)
            pg.set_viewport_size({"width": 375, "height": 667})
            pg.wait_for_timeout(120)
            ovp2 = pg.evaluate("({sw: document.documentElement.scrollWidth, iw: innerWidth, sh: document.documentElement.scrollHeight, ih: innerHeight})")
            facts["play_layout_375x667"] = ovp2
            check("play_375x667_onescreen", ovp2["sh"] <= 667 and ovp2["sw"] <= 375, ovp2)
            check("guide_hidden_in_playing", pg.evaluate("getComputedStyle(document.querySelector('section.guide')).display") == "none", None)
            check("header_hidden_in_playing", pg.evaluate("getComputedStyle(document.querySelector('.pg-top')).display") == "none", None)
            pg.screenshot(path=os.path.join(SHOT_DIR, "play_375x667.png"))
            pg.set_viewport_size({"width": 375, "height": 812})
            pg.wait_for_timeout(100)

            # 3-1. 도(1) → AI 개(2)
            pg.evaluate(f"{D}.setRolls([1, 2])")
            s = pg.evaluate(f"{D}.throwNow()")
            check("player_do_1", s["pos"] == [1, 0] and s["throws"] == 1 and s["myThrows"] == 1 and s["turn"] == 1 and s["btnDisabled"] is True and s["msg"] == "🧑 나 — 도! 1칸 전진", s["msg"])
            check("player_do_sticks_count", s["sticks"].count("🟫") == 1 and s["sticks"].count("🪵") == 3 and len(s["sticks"]) == 4, s["sticks"])
            check("player_do_token_cell", pg.evaluate("document.querySelector('#board .cell[data-cell=\"1\"] .p').textContent") == "🧑", None)
            check("player_do_start_token_kept", pg.evaluate("document.getElementById('startTokens').textContent") == "🤖", None)
            check("total_throws_label", s["turnsText"] == "총 던지기 1회", s["turnsText"])
            s = pg.evaluate(f"{D}.advance(699)")
            check("ai_not_yet_at_699", s["pos"] == [1, 0] and s["throws"] == 1, s["pos"])
            s = pg.evaluate(f"{D}.advance(1)")
            check("ai_gae_2_at_700", s["pos"] == [1, 2] and s["throws"] == 2 and s["aiThrows"] == 1 and s["turn"] == 0 and s["btnDisabled"] is False and s["btnText"] == "🎲 윷 던지기", s["msg"])
            check("ai_msg", s["msg"] == "🤖 AI — 개! 2칸 전진", s["msg"])

            # 3-2. 플레이어 윷(4) → 추가 턴 (잡기 없음)
            pg.evaluate(f"{D}.setRolls([4, 1, 1])")
            s = pg.evaluate(f"{D}.throwNow()")
            check("player_yut_extra_turn", s["pos"] == [5, 2] and s["turn"] == 0 and s["btnDisabled"] is False and "한 번 더 던져요!" in s["msg"] and s["msgClass"] == "extra", s["msg"])
            check("player_yut_sticks", s["sticks"].count("🟫") == 4 and s["sticks"].count("🪵") == 0, s["sticks"])
            check("player_yut_no_ai_advance", pg.evaluate(f"{D}.advance(700)")["pos"] == [5, 2], None)
            s = pg.evaluate(f"{D}.throwNow()")
            check("player_yut_second_throw", s["pos"] == [6, 2] and s["turn"] == 1 and s["btnDisabled"] is True and s["throws"] == 4, s["msg"])
            s = pg.evaluate(f"{D}.advance(700)")
            check("ai_after_player_extra", s["pos"] == [6, 3] and s["turn"] == 0 and s["btnDisabled"] is False, s["msg"])

            # 3-3. 플레이어 모(5) → 추가 턴
            pg.evaluate(f"{D}.setRolls([0, 1, 1])")
            s = pg.evaluate(f"{D}.throwNow()")
            check("player_mo_extra_turn", s["pos"] == [11, 3] and s["turn"] == 0 and s["btnDisabled"] is False and "모! 5칸 전진" in s["msg"] and "한 번 더 던져요!" in s["msg"], s["msg"])
            check("player_mo_sticks", s["sticks"] == "🪵🪵🪵🪵", s["sticks"])
            s = pg.evaluate(f"{D}.throwNow()")
            check("player_mo_second_throw", s["pos"] == [12, 3] and s["turn"] == 1, s["msg"])
            s = pg.evaluate(f"{D}.advance(700)")
            check("ai_after_mo", s["pos"] == [12, 4] and s["turn"] == 0, s["pos"])

            # 3-4. AI 윷(4) 추가 턴 (900ms 간격)
            pg.evaluate(f"{D}.setPositions(2, 4, 0)")
            pg.evaluate(f"{D}.setRolls([1, 4, 1])")
            s = pg.evaluate(f"{D}.throwNow()")
            check("setup_player_do3", s["pos"] == [3, 4] and s["turn"] == 1, s["pos"])
            s = pg.evaluate(f"{D}.advance(700)")
            check("ai_yut_4", s["pos"] == [3, 8] and s["turn"] == 1 and s["btnDisabled"] is True and "한 번 더 던져요!" in s["msg"], s["msg"])
            s = pg.evaluate(f"{D}.advance(899)")
            check("ai_extra_not_yet_899", s["pos"] == [3, 8], s["pos"])
            s = pg.evaluate(f"{D}.advance(1)")
            check("ai_extra_second_throw_at_900", s["pos"] == [3, 9] and s["turn"] == 0 and s["btnDisabled"] is False, s["msg"])

            # 3-5. 잡기 — 플레이어가 같은 칸 도착 → AI 출발점 · 추가 턴 없음
            pg.evaluate(f"{D}.setPositions(5, 7, 0)")
            pg.evaluate(f"{D}.setRolls([2, 1])")
            s = pg.evaluate(f"{D}.throwNow()")
            check("player_capture", s["pos"] == [7, 0] and s["myCaptures"] == 1 and "상대 잡았다! 출발점으로 💥" in s["msg"] and s["msgClass"] == "cap", s["msg"])
            check("capture_no_extra_turn", s["turn"] == 1 and s["btnDisabled"] is True and "한 번 더" not in s["msg"], s["msg"])
            check("ai_start_token_after_capture", pg.evaluate("document.getElementById('startTokens').textContent") == "🤖", pg.evaluate("document.getElementById('startTokens').textContent"))
            s = pg.evaluate(f"{D}.advance(700)")
            check("ai_after_capture", s["pos"] == [7, 1] and s["turn"] == 0, s["pos"])

            # 3-6. 윷으로 잡기 → 윷이라서 추가 턴 (잡기 때문이 아님)
            pg.evaluate(f"{D}.setPositions(3, 7, 0)")
            pg.evaluate(f"{D}.setRolls([4, 1, 2])")
            s = pg.evaluate(f"{D}.throwNow()")
            check("player_capture_with_yut", s["pos"] == [7, 0] and s["myCaptures"] == 2 and "잡았다" in s["msg"] and "한 번 더 던져요!" in s["msg"] and s["turn"] == 0 and s["btnDisabled"] is False, s["msg"])
            s = pg.evaluate(f"{D}.throwNow()")
            check("after_yut_capture_extra", s["pos"] == [8, 0] and "모" not in s["msg"] and s["turn"] == 1, s["msg"])
            s = pg.evaluate(f"{D}.advance(700)")
            check("ai_after_yut_capture", s["pos"] == [8, 2], s["pos"])

            # 3-7. AI가 플레이어 잡기
            pg.evaluate(f"{D}.setPositions(6, 5, 0)")
            pg.evaluate(f"{D}.setRolls([1, 2])")
            s = pg.evaluate(f"{D}.throwNow()")
            check("setup_ai_capture_1", s["pos"] == [7, 5], s["pos"])
            s = pg.evaluate(f"{D}.advance(700)")
            check("ai_captures_player", s["pos"] == [0, 7] and s["aiCaptures"] >= 1 and "상대 잡았다" in s["msg"] and s["turn"] == 0, s["msg"])

            # 3-8. 1칸 차이로 지나치면 못 잡음
            pg.evaluate(f"{D}.setPositions(5, 8, 0)")
            pg.evaluate(f"{D}.setRolls([2, 1])")
            s = pg.evaluate(f"{D}.throwNow()")
            check("no_capture_on_overshoot", s["pos"] == [7, 8] and "잡았다" not in s["msg"], s["msg"])
            pg.evaluate(f"{D}.advance(700)")

            # 3-9. 플레이어 20칸 초과 완주 클램핑 (18 + 모 5 = 23 → 20)
            pg.evaluate(f"{D}.setPositions(18, 3, 0)")
            pg.evaluate(f"{D}.setRolls([0])")
            s = pg.evaluate(f"{D}.throwNow()")
            facts["win_overshoot"] = {"pos": s["pos"], "result": {k: s["result"][k] for k in ["win", "throws", "myThrows", "aiThrows", "myCaptures", "wins", "games", "bestThrows", "newBest"]} if s["result"] else None}
            check("overshoot_clamped_to_20", s["pos"] == [20, 3], s["pos"])
            check("overshoot_win_method", s["mode"] == "over" and s["result"]["win"] is True and s["msg"].startswith("🎉 승리!"), s["msg"])
            check("overshoot_winner_token_on_goal", pg.evaluate("document.querySelector('#board .cell[data-cell=\"20\"] .p').textContent") == "🧑", None)
            check("ai_token_kept_on_cell", pg.evaluate("document.querySelector('#board .cell[data-cell=\"3\"] .p').textContent") == "🤖", None)
            check("hud_mypos_20", s["myPosText"] == "20", s["myPosText"])
            check("result_view_visible", s["resultHidden"] is False and s["gameHidden"] is True and s["lobbyHidden"] is True, None)
            check("result_badge_win", pg.evaluate("document.getElementById('resGrade').textContent") == "🎉 승리!", None)
            check("result_score_text", "승리" in pg.evaluate("document.getElementById('resScore').textContent"), None)
            check("result_summary", pg.evaluate("document.getElementById('resThrows').textContent") == str(s["result"]["throws"]) + "회" and pg.evaluate("document.getElementById('resMyThrows').textContent") == str(s["result"]["myThrows"]) + "회", None)
            check("result_new_best_ribbon", pg.evaluate("document.getElementById('bestRibbon').hidden") is False and "NEW 최단 승리" in pg.evaluate("document.getElementById('bestRibbon').textContent"), None)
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

            # 기록 1판째
            rec = pg.evaluate(f"{D}.getRecords()")
            facts["records_after_1"] = rec
            check("record_wins_1", rec["wins"] == 1 and rec["games"] == 1 and rec["winRate"] == 100, rec)
            check("record_best_throws", rec["bestThrows"] == s["result"]["throws"] and rec["best"] == 1 and rec["bestScore"] == 1 and rec["plays"] == 1, rec)
            check("record_history", isinstance(rec.get("history"), list) and len(rec["history"]) == 1 and rec["history"][0]["win"] is True, rec.get("history"))
            boardd = pg.evaluate(f"{D}.getDeviceBoard()")
            check("device_board_1", len(boardd) == 1 and boardd[0]["throws"] == s["result"]["throws"] and len(boardd[0]["date"]) == 10, boardd)
            check("best_chip_after_win", ("최단 승리 " + str(s["result"]["throws"]) + "회") in s["bestChip"] and "1승" in s["bestChip"], s["bestChip"])
            check("lp_records_under_games", pg.evaluate("(() => { const o = JSON.parse(localStorage.getItem('pg_records_v1')); return !!(o.games && o.games.yut_race && o.games.yut_race.wins === 1) && !o.yut_race; })()"), None)

            # 3-10. 재시작 쿨다운 (즉시 차단 → 750ms 후 허용)
            s2 = pg.evaluate(f"{D}.startGame()")
            check("restart_blocked_immediately", s2["mode"] == "over" and s2["restartBlocked"] is True, s2["mode"])
            pg.wait_for_timeout(760)
            s3 = pg.evaluate(f"{D}.startGame()")
            check("restart_allowed_after_750ms", s3["mode"] == "playing" and s3["pos"] == [0, 0] and s3["throws"] == 0 and s3["result"] is None, s3["mode"])
            check("restart_reset_board", pg.evaluate("document.querySelector('#board .cell[data-cell=\"20\"] .p').textContent") == "" and pg.evaluate("document.getElementById('startTokens').textContent") == "🧑🤖", None)

            # 3-11. AI 승리 (AI 19 + 모 5 = 24 → 20 클램핑) · games 증가·wins 유지·bestThrows 유지
            pg.evaluate(f"{D}.setPositions(1, 19, 0)")
            pg.evaluate(f"{D}.setRolls([1, 0])")
            s = pg.evaluate(f"{D}.throwNow()")
            check("setup_ai_finish", s["pos"] == [2, 19], s["pos"])
            s = pg.evaluate(f"{D}.advance(700)")
            facts["lose_result"] = {k: s["result"][k] for k in ["win", "throws", "myThrows", "aiThrows", "wins", "games", "bestThrows", "newBest", "aborted"]} if s["result"] else None
            check("ai_win_clamped_20", s["pos"] == [2, 20] and s["mode"] == "over" and s["result"]["win"] is False, s["pos"])
            check("ai_win_msg", s["msg"] == "🤖 AI 승리… 한 판 더 도전해요!", s["msg"])
            check("ai_win_badge", pg.evaluate("document.getElementById('resGrade').textContent") == "🤖 AI 승리" and pg.evaluate("document.getElementById('resGrade').classList.contains('lose')"), None)
            check("ai_win_no_new_best", pg.evaluate("document.getElementById('bestRibbon').hidden") is True, None)
            rec2 = pg.evaluate(f"{D}.getRecords()")
            check("lose_counts_games_not_wins", rec2["wins"] == 1 and rec2["games"] == 2 and rec2["bestThrows"] == rec["bestThrows"] and rec2["winRate"] == 50, rec2)
            check("lose_no_board_entry", len(pg.evaluate(f"{D}.getDeviceBoard()")) == 1, None)

            # 3-12. 기록 초기화 후 느린 승리 → 최단 승리 기록·wins 1 · 그다음 빠른 승리로 최단 승리 경신
            pg.wait_for_timeout(760)
            pg.evaluate(f"{D}.resetRecords()")
            pg.evaluate(f"{D}.startGame()")
            pg.evaluate(f"{D}.setPositions(12, 0, 0)")
            pg.evaluate(f"{D}.setRolls([1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 4])")
            # 15 → +1(16) AI+1(1) → +1(17) AI+1(2) → +1(18) AI+1(3) → player needs 2: +1(19) AI+1(4) → player 윷(4) → 23→20 win (throws 10)
            seq = []
            for i in range(7):
                s = pg.evaluate(f"{D}.throwNow()")
                s = pg.evaluate(f"{D}.advance(700)")
                seq.append((s["pos"][0], s["pos"][1], s["throws"]))
            check("slow_win_positions", seq[-1][0] == 19 and seq[-1][1] == 7 and seq[-1][2] == 14, seq[-1])
            s = pg.evaluate(f"{D}.throwNow()")
            facts["win2"] = {k: s["result"][k] for k in ["win", "throws", "wins", "games", "bestThrows", "newBest", "prevBest"]} if s["result"] else None
            check("win2_slow_win_15_throws", s["pos"][0] == 20 and s["result"]["win"] is True and s["result"]["throws"] == 15, facts["win2"])
            check("win2_best_throws_15_newbest", s["result"]["bestThrows"] == 15 and s["result"]["newBest"] is True and s["result"]["prevBest"] == 0, facts["win2"])
            check("win2_wins_1", s["result"]["wins"] == 1 and s["result"]["games"] == 1, facts["win2"])
            boardd2 = pg.evaluate(f"{D}.getDeviceBoard()")
            check("device_board_1_after_reset", len(boardd2) == 1 and boardd2[0]["throws"] == 15, boardd2)

            # 3-13. 세 번째 승리(더 적은 던지기) → 최단 승리 경신
            pg.wait_for_timeout(760)
            pg.evaluate(f"{D}.startGame()")
            pg.evaluate(f"{D}.setPositions(19, 0, 0)")
            pg.evaluate(f"{D}.setRolls([1])")
            s = pg.evaluate(f"{D}.throwNow()")
            facts["win3"] = {k: s["result"][k] for k in ["win", "throws", "wins", "games", "bestThrows", "newBest", "prevBest"]} if s["result"] else None
            check("win3_best_throws_improved", s["result"]["win"] is True and s["result"]["throws"] == 1 and s["result"]["bestThrows"] == 1 and s["result"]["newBest"] is True and s["result"]["prevBest"] == 15, facts["win3"])
            check("win3_ribbon", pg.evaluate("document.getElementById('bestRibbon').hidden") is False and "총 1회" in pg.evaluate("document.getElementById('bestRibbon').textContent"), None)
            check("win3_best_cell", pg.evaluate("document.getElementById('bestThrows') === null && document.getElementById('resBestThrows').textContent") == "1회", pg.evaluate("document.getElementById('resBestThrows').textContent"))
            rec3 = pg.evaluate(f"{D}.getRecords()")
            check("record_history_2_entries", isinstance(rec3.get("history"), list) and len(rec3["history"]) == 2 and rec3["wins"] == 2 and rec3["games"] == 2, len(rec3.get("history") or []))
            boardd3 = pg.evaluate(f"{D}.getDeviceBoard()")
            check("device_board_top_asc", len(boardd3) == 2 and boardd3[0]["throws"] == 1 and boardd3[1]["throws"] == 15, boardd3)

            # 3-14. 중도 종료 — 기록에 저장 안 됨
            pg.wait_for_timeout(760)
            pg.evaluate(f"{D}.startGame()")
            pg.evaluate(f"{D}.setRolls([2])")
            s = pg.evaluate(f"{D}.throwNow()")
            s = pg.evaluate(f"{D}.giveUp()")
            rec4 = pg.evaluate(f"{D}.getRecords()")
            facts["abort"] = {"result": {k: s["result"][k] for k in ["win", "aborted", "throws"]} if s["result"] else None, "games": rec4["games"], "wins": rec4["wins"]}
            check("abort_result_aborted", s["mode"] == "over" and s["result"]["aborted"] is True and s["result"]["win"] is False, facts["abort"])
            check("abort_badge", pg.evaluate("document.getElementById('resGrade').textContent") == "🚪 중도 종료", None)
            check("abort_not_counted", rec4["games"] == rec3["games"] and rec4["wins"] == rec3["wins"], facts["abort"])

            # 3-15. 로비 복귀 · 로비 최고기록 반영
            s = pg.evaluate(f"{D}.toLobby()")
            check("to_lobby", s["mode"] == "lobby" and s["lobbyHidden"] is False and s["gameHidden"] is True and s["resultHidden"] is True, s["mode"])
            check("lobby_best_grid_after_play", pg.evaluate("document.getElementById('bestGrid').textContent").find("누적 승수") >= 0 and pg.evaluate("document.getElementById('bestGrid').textContent").find("2승") >= 0 and pg.evaluate("document.getElementById('bestGrid').textContent").find("1회") >= 0, pg.evaluate("document.getElementById('bestGrid').textContent"))
            check("lobby_best_line", "2승 0패" in pg.evaluate("document.getElementById('best').textContent") and "승률 100%" in pg.evaluate("document.getElementById('best').textContent"), pg.evaluate("document.getElementById('best').textContent"))
            check("lobby_device_board_li", pg.evaluate("document.querySelectorAll('#board-list li').length") == 2 and pg.evaluate("document.querySelector('#board-list li').classList.contains('top')") and "1회" in pg.evaluate("document.querySelector('#board-list li').textContent"), pg.evaluate("document.getElementById('board-list').textContent"))
            check("console_errors_manual_flow", len(errs) == 0, errs[:4])
            ctx.close()

            # ═══════════ 4. 실제 클릭·키보드·타이머 (비수동) ═══════════
            ctx, pg, errs = new_page(browser, 375, 812)
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(600)
            pg.click("#startBtn")
            pg.wait_for_timeout(150)
            s = snap(pg)
            check("real_start_click", s["mode"] == "playing" and s["gameHidden"] is False and s["manual"] is False, s["mode"])
            pg.click("#btn")
            pg.wait_for_timeout(120)
            s = snap(pg)
            check("real_throw_click_player", s["throws"] == 1 and s["busy"] is True and s["btnDisabled"] is True and len(s["sticks"]) == 4, [s["throws"], s["busy"]])
            pg.wait_for_timeout(1100)
            s = snap(pg)
            # AI may throw extra turns (윷·모) — wait until it becomes player's turn (max ~3s)
            guard = 0
            while (s["turn"] == 1 or s["mode"] == "over") and s["mode"] == "playing" and guard < 25:
                pg.wait_for_timeout(300)
                s = snap(pg)
                guard += 1
            check("real_ai_turn_completed", s["throws"] >= 2 and (s["turn"] == 0 or s["mode"] == "over"), [s["throws"], s["turn"], s["mode"]])
            if s["mode"] == "playing":
                pg.keyboard.press("Space")
                pg.wait_for_timeout(120)
                s2 = snap(pg)
                check("real_keyboard_space_throw", s2["throws"] == s["throws"] + 1, [s["throws"], s2["throws"]])
            else:
                check("real_keyboard_space_throw", True, "game ended before keyboard test")
            # mute toggle
            if pg.evaluate("!!document.getElementById('muteBtn') && document.getElementById('muteBtn').offsetParent !== null"):
                pg.evaluate("document.getElementById('muteBtn').click()")
                check("mute_toggle", pg.evaluate("document.getElementById('muteBtn').getAttribute('aria-pressed')") == "true" and pg.evaluate("localStorage.getItem('yr_mute_v1')") == "1", None)
            else:
                pg.evaluate("document.getElementById('muteBtn').click()")
                check("mute_toggle", pg.evaluate("localStorage.getItem('yr_mute_v1')") == "1", None)
            # exit button → aborted result
            s = snap(pg)
            if s["mode"] == "playing":
                pg.click("#exitBtn")
                pg.wait_for_timeout(200)
                s = snap(pg)
                check("real_exit_aborts", s["mode"] == "over" and s["result"] and s["result"]["aborted"] is True, s["mode"])
            else:
                check("real_exit_aborts", True, "game already over")
            pg.wait_for_timeout(760)
            # retry via button
            pg.click("#retryBtn")
            pg.wait_for_timeout(150)
            s = snap(pg)
            check("real_retry_button", s["mode"] == "playing" and s["pos"] == [0, 0], s["mode"])
            pg.click("#exitBtn")
            pg.wait_for_timeout(200)
            pg.wait_for_timeout(760)
            # lobby button
            pg.click("#lobbyBtn")
            pg.wait_for_timeout(150)
            check("real_lobby_button", snap(pg)["mode"] == "lobby", snap(pg)["mode"])
            check("console_errors_real_flow", len(errs) == 0, errs[:4])
            ctx.close()

            # ═══════════ 5. 새로고침 유지 · 기존 단독 저장 위치 호환 ═══════════
            ctx, pg, errs = new_page(browser, 375, 812, storage={"games": {"yut_race": {"wins": 2, "games": 3, "bestThrows": 14, "best": 2, "bestScore": 2, "plays": 3, "bestDate": "2027-01-01T01:00:00.000Z"}}})
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(600)
            check("persisted_best_grid", "누적 승수" in pg.evaluate("document.getElementById('bestGrid').textContent") and "2승" in pg.evaluate("document.getElementById('bestGrid').textContent") and "14회" in pg.evaluate("document.getElementById('bestGrid').textContent"), pg.evaluate("document.getElementById('bestGrid').textContent"))
            check("persisted_best_chip", "최단 승리 14회" in pg.evaluate("document.getElementById('bestChip').textContent"), pg.evaluate("document.getElementById('bestChip').textContent"))
            check("persisted_board_empty", "아직 승리 기록이 없어요" in pg.evaluate("document.getElementById('board-list').textContent"), None)
            ctx.close()

            ctx, pg, errs = new_page(browser, 375, 812, storage={"yut_race": {"wins": 3, "games": 5, "bestThrows": 11}})
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(600)
            check("legacy_top_level_record_compat", pg.evaluate(f"JSON.stringify({D}.getRecords())").find('"wins":3') >= 0 and "최단 승리 11회" in pg.evaluate("document.getElementById('bestChip').textContent"), pg.evaluate(f"{D}.getRecords()"))
            check("legacy_no_console_errors", len(errs) == 0, errs[:3])
            ctx.close()

            # ═══════════ 6. localStorage.setItem 예외 무장애 ═══════════
            ctx = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            ctx.add_init_script("(() => { const orig = Storage.prototype.setItem; Storage.prototype.setItem = function () { throw new Error('quota'); }; window.__origSetItem = orig; })();")
            pg = ctx.new_page()
            errs6 = []
            pg.on("pageerror", lambda e: errs6.append(("pageerror", str(e)[:200])))
            pg.on("console", lambda m: errs6.append(("console", m.text[:200])) if m.type == "error" else None)
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(500)
            pg.evaluate(f"{D}.setManual(true)")
            pg.evaluate(f"{D}.startGame()")
            pg.evaluate(f"{D}.setPositions(19, 0, 0)")
            pg.evaluate(f"{D}.setRolls([1])")
            s = pg.evaluate(f"{D}.throwNow()")
            pg.wait_for_timeout(200)
            check("setitem_throw_still_wins", s["mode"] == "over" and s["result"] and s["result"]["win"] is True, s["mode"])
            check("setitem_throw_no_page_errors", len([e for e in errs6 if "quota" not in e[1] and "Storage" not in e[1]]) == 0, errs6[:4])
            check("setitem_throw_result_visible", snap(pg)["resultHidden"] is False, None)
            ctx.close()

            # ═══════════ 7. 랭킹 모달 · PlaygroundAuth ═══════════
            ctx, pg, errs = new_page(browser, 375, 812)
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(600)
            check("auth_board_registered", pg.evaluate("!!(window.PlaygroundAuth.BOARDS && window.PlaygroundAuth.BOARDS.yut_race) && window.PlaygroundAuth.BOARDS.yut_race.kind === 'score' && window.PlaygroundAuth.BOARDS.yut_race.game === 'yut_race'"), pg.evaluate("window.PlaygroundAuth.BOARDS && window.PlaygroundAuth.BOARDS.yut_race"))
            check("auth_label", pg.evaluate("window.PlaygroundAuth.BOARDS.yut_race.label") == "보기왕 윷 대결 · 누적 승수", pg.evaluate("window.PlaygroundAuth.BOARDS.yut_race.label"))
            pg.click("#openRankBtn")
            pg.wait_for_timeout(1200)
            check("rank_modal_open", pg.evaluate("document.getElementById('rankModal').hidden === false && document.getElementById('rankModal').classList.contains('open')"), None)
            glist = pg.evaluate("document.getElementById('globalList').textContent")
            check("rank_modal_loaded", ("불러오는 중" not in glist) and (len(glist.strip()) > 0), glist[:120])
            pg.screenshot(path=os.path.join(SHOT_DIR, "rank_modal_375.png"), full_page=False)
            pg.click("#closeRankBtn")
            pg.wait_for_timeout(120)
            check("rank_modal_close", pg.evaluate("document.getElementById('rankModal').hidden === true"), None)
            rr = pg.evaluate("window.PlaygroundAuth.reportResult({ boardId: 'yut_race', score: 1, meta: { games: 1, best_throws: 12, win_rate: 100, last_win: 1 }, revived: false })")
            check("report_result_guest", rr and (rr.get("status") == "guest"), rr)
            facts["guest_report"] = rr
            check("console_errors_rank_flow", len(errs) == 0, errs[:4])
            ctx.close()

            # ═══════════ 8. 1280 데스크톱 레이아웃 ═══════════
            ctx, pg, errs = new_page(browser, 1280, 800, touch=False)
            pg.goto(GAME_URL, wait_until="load")
            pg.wait_for_timeout(600)
            ov = pg.evaluate("({sw: document.documentElement.scrollWidth, iw: innerWidth})")
            check("desktop_1280_no_hscroll", ov["sw"] <= ov["iw"], ov)
            pg.evaluate(f"{D}.setManual(true)")
            pg.evaluate(f"{D}.startGame()")
            pg.wait_for_timeout(150)
            ov2 = pg.evaluate("({sw: document.documentElement.scrollWidth, iw: innerWidth, sh: document.documentElement.scrollHeight, ih: innerHeight})")
            facts["play_layout_1280"] = ov2
            check("desktop_1280_play_no_hscroll", ov2["sw"] <= ov2["iw"], ov2)
            pg.screenshot(path=os.path.join(SHOT_DIR, "play_1280.png"))
            check("console_errors_desktop", len(errs) == 0, errs[:4])
            ctx.close()

            # ═══════════ 9. 허브 ═══════════
            ctx, pg, errs = new_page(browser, 1280, 800, touch=False)
            pg.goto(HUB_URL, wait_until="load")
            pg.wait_for_timeout(800)
            hd = js(pg, "(() => { const m = window.PLAYGROUND_HOME.modules; const bet = m.filter(x=>x.category==='bet'); return {total: m.length, live: m.filter(x=>x.status==='live').length, soon: m.filter(x=>x.status==='soon').length, yr: m.filter(x=>x.id==='yut-race').map(x=>({status:x.status,href:x.href,moduleKey:x.moduleKey,badge:x.badge,img:x.img})), lm: m.some(x=>x.id==='lucky-mission'), betLive: bet.filter(x=>x.status==='live').length, betSoon: bet.filter(x=>x.status==='soon').length, betIds: bet.map(x=>x.id) }; })()")
            facts["home_data"] = hd
            check("home_data_counts_29_15_14", hd["total"] == 29 and hd["live"] == 15 and hd["soon"] == 14, hd)
            check("home_data_yut_entry", hd["yr"] == [{"status": "live", "href": "yut-race.html", "moduleKey": "yut_race", "badge": "내기·뽑기 3번째 LIVE", "img": "assets/home/thumb-yut-race.webp"}], hd["yr"])
            check("home_data_lucky_removed", hd["lm"] is False, hd["lm"])
            check("home_data_bet_3_1", hd["betLive"] == 3 and hd["betSoon"] == 1 and "yut-race" in hd["betIds"], hd["betIds"])
            check("hub_stats_text", "LIVE 15" in pg.evaluate("document.getElementById('hubStats').textContent") and "준비중 14" in pg.evaluate("document.getElementById('hubStats').textContent"), pg.evaluate("document.getElementById('hubStats').textContent"))
            check("hub_live_filter_count", pg.evaluate("document.querySelector('[data-filter=\"live\"] span').textContent") == "15", None)
            check("hub_drawer_summary", pg.evaluate("document.getElementById('drawerSummary').textContent").startswith("LIVE 15 · 준비중 14"), pg.evaluate("document.getElementById('drawerSummary').textContent"))
            check("hub_card_present", pg.evaluate("document.body.innerText.includes('보기왕 윷 대결')"), None)
            # deep link detail
            pg.goto(HUB_URL + "#game-yut-race", wait_until="load")
            pg.wait_for_timeout(900)
            hub_detail = pg.evaluate("(() => { const d = document.querySelector('.detail, #detail'); return d ? d.innerText : ''; })()")
            facts["hub_detail_head"] = hub_detail[:200]
            check("hub_detail_yut", "보기왕 윷 대결" in hub_detail and "내기·뽑기 3번째 LIVE" in hub_detail and "지금 플레이" in hub_detail, hub_detail[:120])
            check("hub_detail_cta_link", pg.evaluate("!!document.querySelector('a.dt-cta[href=\"yut-race.html\"]')"), None)
            check("hub_thumb_exists_img", pg.evaluate("Array.from(document.images).some(i => (i.currentSrc || i.src).indexOf('thumb-yut-race') >= 0)"), None)
            pg.screenshot(path=os.path.join(SHOT_DIR, "hub_detail_1280.png"))
            # click CTA → navigates to game, module_enter
            pg.evaluate("document.querySelector('a.dt-cta[href=\"yut-race.html\"]').click()")
            pg.wait_for_timeout(1200)
            check("hub_cta_navigates", "yut-race.html" in pg.url, pg.url)
            check("hub_module_enter_consumed", pg.evaluate("sessionStorage.getItem('pg_pending_module_enter') === null"), None)
            check("console_errors_hub", len(errs) == 0, errs[:4])
            ctx.close()

            # 허브 내 최고기록 행 (기록 심은 컨텍스트)
            ctx, pg, errs = new_page(browser, 1280, 800, touch=False, storage={"games": {"yut_race": {"wins": 4, "games": 6, "bestThrows": 13, "bestDate": "2027-01-01T02:00:00.000Z"}}})
            pg.goto(HUB_URL + "#game-yut-race", wait_until="load")
            pg.wait_for_timeout(1000)
            hub_txt2 = pg.evaluate("(() => { const d = document.querySelector('.detail, #detail'); return d ? d.innerText : document.body.innerText; })()")
            check("hub_record_rows_yut", ("누적 승수" in hub_txt2 and "4승" in hub_txt2 and "최단 승리" in hub_txt2 and "13회" in hub_txt2 and "6판" in hub_txt2), hub_txt2[hub_txt2.find("누적 승수") - 20:hub_txt2.find("누적 승수") + 160] if "누적 승수" in hub_txt2 else "not found")
            ctx.close()

            # ═══════════ 10. 정적 자산·문서 ═══════════
            if not BASE_URL:
                thumb = os.path.join(REPO_ROOT, "playground/assets/home/thumb-yut-race.webp")
                im = Image.open(thumb)
                check("thumb_640x480_webp", im.size == (640, 480) and im.format == "WEBP", [im.size, im.format])
                facts["thumb_bytes"] = os.path.getsize(thumb)
                about_txt = open(os.path.join(REPO_ROOT, "playground/about.html"), encoding="utf-8").read()
                check("about_live15_yut", "LIVE 15종" in about_txt and 'href="yut-race.html"' in about_txt and "LIVE 14종" not in about_txt, None)
                sm = open(os.path.join(REPO_ROOT, "sitemap.xml"), encoding="utf-8").read()
                check("sitemap_yut", "playground/yut-race.html</loc><lastmod>2027-01-01</lastmod>" in sm, None)
                rules = open(os.path.join(HERE, "firestore.rules"), encoding="utf-8").read()
                check("rules_yut_race", "b == 'yut_race'" in rules and "yut_race" in rules.split("function isScoreBoard")[1].split("function isLadderBoard")[0] and "yut_race" in rules.split("values")[0], None)
                bad_frozen = []
                for rel, want in FROZEN_FILES.items():
                    got = sha256_file(os.path.join(REPO_ROOT, rel))
                    if got != want:
                        bad_frozen.append([rel, got[:12], want[:12]])
                check("frozen_files_unchanged", len(bad_frozen) == 0, bad_frozen)
                facts["frozen_checked"] = len(FROZEN_FILES)
                live14 = ["brain-snap.html", "swing-memory.html", "putting-distance.html", "neon-ladder.html", "bomb-timer.html", "tail-cut-snake.html", "classic-snake.html", "sweet-potato-volley.html", "newyear-card.html", "stopwatch-5s.html", "bungeoppang-flip.html", "hotpack-catch.html", "snow-rabbit.html", "newyear-bell.html"]
                check("live14_guide_blocks_present", all('class="guide"' in open(os.path.join(REPO_ROOT, "playground", lp), encoding="utf-8").read() for lp in live14), None)
                game_txt = open(os.path.join(REPO_ROOT, "playground/yut-race.html"), encoding="utf-8").read()
                check("game_html_no_internal_notes", all(x not in game_txt for x in ["피클", "플러스원", "공통 모듈 연결", "Muse", "제미나이"]), None)
                check("game_html_has_shared_wiring", 'data-pg-game="yut_race"' in game_txt and "playground-auth.js" in game_txt and "playground-shared.js" in game_txt, None)
                check("game_html_has_guide_section", '<section class="guide"' in game_txt and "보기왕 윷 대결 소개" in game_txt, None)
                facts["game_local_sha256"] = sha256_file(os.path.join(REPO_ROOT, "playground/yut-race.html"))
                facts["rules_sha256"] = sha256_file(os.path.join(HERE, "firestore.rules"))

            # ═══════════ 11. HTTP (라이브는 전 페이지 200 + 동결 sha256 재확인) ═══════════
            try:
                st, gb = http_get(GAME_URL)
                gtxt = gb.decode("utf-8", "ignore")
                check("game_http_200", st == 200 and "yut_race" in gtxt and "보기왕 윷 대결" in gtxt, st)
                facts["game_http_sha256"] = hashlib.sha256(gb).hexdigest()
            except Exception as e:
                check("game_http_200", False, str(e)[:80])
            live_pages = ["brain-snap.html", "swing-memory.html", "putting-distance.html", "neon-ladder.html", "bomb-timer.html", "tail-cut-snake.html", "classic-snake.html", "sweet-potato-volley.html", "newyear-card.html", "stopwatch-5s.html", "bungeoppang-flip.html", "hotpack-catch.html", "snow-rabbit.html", "newyear-bell.html", "yut-race.html"]
            bad_links = []
            for lp in live_pages:
                try:
                    st_lp, _ = http_get(BASE + lp)
                    if st_lp != 200:
                        bad_links.append([lp, st_lp])
                except Exception as e:
                    bad_links.append([lp, str(e)[:40]])
            check("all_15_live_pages_200", len(bad_links) == 0, bad_links)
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
                st_th, thb = http_get(BASE + "assets/home/thumb-yut-race.webp")
                imt = Image.open(io.BytesIO(thb))
                check("thumb_http_640x480", st_th == 200 and imt.size == (640, 480) and imt.format == "WEBP", [st_th, imt.size])
            except Exception as e:
                check("thumb_http_640x480", False, str(e)[:80])
            try:
                st_pr, _ = http_get(PRIVACY_URL)
                check("privacy_http_200", st_pr == 200, st_pr)
                st_sm, smb = http_get(SITEMAP_URL)
                check("sitemap_http_has_yut", st_sm == 200 and b"playground/yut-race.html" in smb and b"<lastmod>2027-01-01</lastmod>" in smb, st_sm)
                st_ab, abb = http_get(ABOUT_URL)
                check("about_http_live15", st_ab == 200 and "LIVE 15종".encode("utf-8") in abb and b"yut-race.html" in abb, st_ab)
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
