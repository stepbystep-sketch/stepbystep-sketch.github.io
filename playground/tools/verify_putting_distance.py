#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 Day6 「보기왕 퍼팅 거리감 챌린지」(playground/putting-distance.html) + 허브 LIVE 11 로컬·라이브 전수 검증 (Playwright)

검증 항목 (AI 팀 게시판 대화 1291~1294행 · 제미나이 필수 패치 5건 · A안 5홀 1버튼)
  · 공통: JS 콘솔·페이지 에러 0 / 375·667·1280 가로 스크롤 0 / 같은 출처 4xx 0 / AdSense head·privacy 푸터·adMode=own / 100% 무제한·게스트
  · 첫 화면: 규칙 한 줄·5홀 난이도 미리보기(5칸)·시작 버튼·내 최고기록 영역
  · 패치①: finish() 후 finished=true 유지·최종 점수 문구가 덮어쓰이지 않음(추가 advance에도 불변)·'다시 도전' 탭 시에만 리셋
  · 패치②: dt 기반 파워 속도 1~2홀 70%/s · 3~4홀 85%/s · 5홀 105%/s (manual advance 1,000ms 실측) + 실시간 rAF 홀드 실측
  · 패치③: charging 가드(멀티터치 중복 가속 0)·pointercancel 시 release·버튼 touch-action: none·user-select: none·-webkit-touch-callout: none
  · 패치④: 바람 비례계수 base*(1+wind*0.15)·Math.max(0,...) 클램핑·distToY 단일 좌표계(홀/공 일치)·
            홀인 1~2홀 0.25m / 3~5홀 0.20m 경계·립아웃 0.20~0.35m 연출
  · 패치⑤: 난이도 곡선 1~2홀 2~3.5m·바람0 → 3~4홀 3.5~5.5m·±0.8 → 5홀 5.5~7.5m·±1.0 (홀별 400회 샘플)
  · 5홀 완주: 홀인/립아웃/미스 혼합 계획 → 합계 448점(싱글 퍼터)·결과 화면·1080×1350 PNG 카드·홀별 결과
  · 기록: pg_records_v1.games.putting_distance(bestScore·bestHoleIns·plays·history) · Math.max 병합(낮은 판 덮어쓰기 금지) · 새로고침 유지
  · 커뮤니티 랭킹: PlaygroundAuth BOARDS.putting_distance 등록·리더보드 모달 로드 오류 0·reportResult guest 응답
  · 허브: LIVE 11 · 준비중 17(총 28) · 박자·반응 LIVE 3/6 · putting-distance 카드·썸네일 640×480 · 랭킹 버튼 · 내 최고기록 행
  · 소개·sitemap 링크 / 2×2 미리보기 수정: swing-memory 로비 미리보기 2열(2×2)·4포즈 유지·가로 스크롤 0
  · 동결: 기존 LIVE 9종 게임(swing-memory 제외)·공용 자산·privacy·ads.txt sha256 불변

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_putting_distance.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_putting_distance.py
"""
import base64
import functools
import hashlib
import http.server
import io
import json
import os
import re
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
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-putting-distance-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-putting-distance-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8797)
BASE_URL = os.environ.get("PG_BASE_URL")
if BASE_URL:
    BASE = BASE_URL if BASE_URL.endswith("/") else BASE_URL + "/"
else:
    BASE = f"http://127.0.0.1:{PORT}/playground/"

GAME_URL = BASE + "putting-distance.html"
HUB_URL = BASE
SWING_URL = BASE + "swing-memory.html"
SITE_BASE = BASE.replace("/playground/", "/")
PRIVACY_URL = SITE_BASE + "privacy.html"
SITEMAP_URL = SITE_BASE + "sitemap.xml"
ABOUT_URL = BASE + "about.html"

D = "window.__puttingDebug"
LD = os.environ.get("LD_LIBRARY_PATH")

BAD_COPY = ["잭팟", "환전", "도박", "현금 보상", "티켓이 부족"]
REQ_COPY = ["무료 오락용", "유료 결제 없음", "현금/상품/경품 없음", "개인정보 직접 수집 없음"]

# 2026-12-27 Day5 배포 시점 sha256 — Day6에서 무변경이어야 하는 파일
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


def play_hole(pg, *, dist, wind, err_target, shot_name=None, power_pct=None):
    """manual 모드에서 현재 홀 파라미터를 강제하고 목표 오차(err_target)·또는 지정 파워(power_pct)로 퍼팅."""
    pg.evaluate(f"{D}.setHole({dist}, {wind})")
    hn = js(pg, f"{D}.snapshot()")["hole"]
    pw = power_pct if power_pct is not None else js(pg, f"{D}.powerFor({dist + err_target}, {wind})")
    pw = max(0.0, min(100.0, pw))
    sp = js(pg, f"{D}.speedFor({hn})")
    ms = pw / sp * 1000.0
    pg.evaluate(f"{D}.charge()")
    pg.evaluate(f"{D}.advance({ms:.3f})")
    s = js(pg, f"{D}.release()")
    if shot_name:
        pg.wait_for_timeout(120)
        shot(pg, shot_name)
    return s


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
            check("page_title", "보기왕 퍼팅 거리감 챌린지" in facts["title"] and "놀이터" in facts["title"], facts["title"])
            check("debug_api", js(pg, f"!!{D}") is True)
            lob = js(pg, """(() => {
              const vis = el => !!el && !el.hidden && el.offsetParent !== null;
              const hp = [...document.querySelectorAll('#holePreview .hp-item')];
              return {
                title: document.getElementById('pdTitle')?.innerText,
                rule: document.querySelector('.rule-one')?.innerText,
                start: vis(document.getElementById('startBtn')),
                preview: hp.length,
                hpText: hp.map(e => e.innerText.replace(/\\s+/g, ' ')),
                bestBoard: !!document.getElementById('bestBoard'),
                rankBtn: !!document.getElementById('openRankBtn'),
                authPanel: !!document.querySelector('[data-pg-auth-panel]'),
                authTop: !!document.querySelector('[data-pg-auth-top]'),
                unlimited: document.body.innerText.includes('100% 무제한 플레이'),
                adsense: !!document.querySelector('script[src*="pagead2.googlesyndication.com"]'),
                privacy: !!document.querySelector('.pg-foot a[href*="privacy.html"]'),
                adMode: document.body.getAttribute('data-ad-mode'),
                scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
                canvas: document.querySelectorAll('canvas').length,
                bodyText: document.body.innerText
              };
            })()""")
            facts["lobby"] = {k: v for k, v in lob.items() if k != "bodyText"}
            check("lobby_title", "보기왕" in (lob["title"] or "") and "퍼팅 거리감 챌린지" in (lob["title"] or ""), lob["title"])
            check("lobby_rule_one", "꾹 눌렀다 떼면" in (lob["rule"] or "") and "홀컵에 딱 붙여라" in (lob["rule"] or ""), lob["rule"])
            check("lobby_start_btn", lob["start"] is True)
            check("lobby_preview_5", lob["preview"] == 5 and all(x in " ".join(lob["hpText"]) for x in ["1홀", "5홀", "5.5~7.5m", "강풍"]), lob["hpText"])
            check("lobby_best_rank_auth", lob["bestBoard"] and lob["rankBtn"] and lob["authPanel"] and lob["authTop"], None)
            check("lobby_unlimited_copy", lob["unlimited"] is True)
            check("adsense_head_snippet", lob["adsense"] is True and lob["adMode"] == "own", [lob["adsense"], lob["adMode"]])
            check("privacy_footer_link", lob["privacy"] is True)
            check("lobby_375_no_hscroll", lob["scrollW"] <= lob["innerW"] + 1, [lob["scrollW"], lob["innerW"]])
            for copy in REQ_COPY:
                check(f"lobby_req_copy_{copy[:6]}", copy in lob["bodyText"], copy)
            for bad in BAD_COPY:
                check(f"lobby_no_bad_copy_{bad[:4]}", bad not in lob["bodyText"], bad)
            check("lobby_errors_0", len(bag.console_errors) == 0 and len(bag.page_errors) == 0, [bag.console_errors[:3], bag.page_errors[:3]])
            shot(pg, "lobby_375.png", full=True)

            # ══════════════ 2) 375×667 플레이 화면 한 화면·레이아웃 ══════════════
            ctx2 = browser.new_context(viewport={"width": 375, "height": 667}, has_touch=True)
            p2 = ctx2.new_page(); bag2 = Bag(); bag2.attach(p2)
            p2.goto(GAME_URL, wait_until="load"); p2.wait_for_timeout(600)
            p2.click("#startBtn"); p2.wait_for_timeout(350)
            lay = js(p2, """(() => {
              const g = document.getElementById('green'); const r = g.getBoundingClientRect();
              const b = document.getElementById('btn').getBoundingClientRect();
              const vw = innerWidth, vh = innerHeight;
              return { mode: document.body.className, vw, vh, scrollW: document.documentElement.scrollWidth, scrollH: document.documentElement.scrollHeight,
                greenH: Math.round(r.height), greenW: Math.round(r.width), greenPos: [Math.round(r.top), Math.round(r.bottom)],
                btnBottom: Math.round(b.bottom), btnTop: Math.round(b.top), btnVisible: b.top >= 0 && b.bottom <= vh + 1,
                btnW: Math.round(b.width), btnH: Math.round(b.height), greenH2: window.__puttingDebug.snapshot().greenH };
            })()""")
            facts["layout_375x667"] = lay
            check("play_375x667_no_scroll", lay["scrollW"] <= lay["vw"] + 1 and lay["scrollH"] <= lay["vh"] + 1, [lay["scrollW"], lay["scrollH"]])
            check("play_375x667_green_visible", lay["greenH"] >= 240 and lay["greenH"] <= 460, lay["greenH"])
            check("play_375x667_btn_in_view", lay["btnVisible"] is True, [lay["btnTop"], lay["btnBottom"], lay["vh"]])
            check("play_375x667_greenH_matches", abs(lay["greenH2"] - lay["greenH"]) <= 2, [lay["greenH"], lay["greenH2"]])
            shot(p2, "play_375x667.png")
            check("play_375x667_errors_0", len(bag2.console_errors) == 0 and len(bag2.page_errors) == 0, [bag2.console_errors[:2], bag2.page_errors[:2]])
            ctx2.close()

            # ══════════════ 3) 패치 5건·판정 실측 (manual) ══════════════
            pg.evaluate(f"{D}.setManual(true)")
            s0 = js(pg, f"{D}.startGame()")
            check("start_enters_playing", s0["mode"] == "playing" and s0["hole"] == 1 and s0["score"] == 0 and s0["lobbyHidden"] and not s0["gameHidden"], {k: s0[k] for k in ["mode", "hole", "score"]})
            consts = js(pg, f"{D}.constants")
            facts["constants"] = consts
            check("const_speeds", consts["SPEEDS"] == [70, 70, 85, 85, 105], consts["SPEEDS"])
            check("const_tols", consts["TOLS"] == [0.25, 0.25, 0.20, 0.20, 0.20], consts["TOLS"])
            check("const_wind_k", consts["WIND_K"] == 0.15 and consts["LIP_TOL"] == 0.35 and consts["MAX_DIST"] == 8 and consts["HOLE_COUNT"] == 5, [consts["WIND_K"], consts["LIP_TOL"], consts["MAX_DIST"], consts["HOLE_COUNT"]])

            # 패치② dt 기반 속도: 1홀 70%/s
            js(pg, f"{D}.setHole(3.0, 0)")
            pg.evaluate(f"{D}.charge()")
            s = pg.evaluate(f"{D}.advance(1000)")
            facts["speed_h1"] = s["power"]
            check("speed_h1_70_per_s", abs(s["power"] - 70) < 0.05, s["power"])
            # charging 가드 (패치③): 중복 charge 호출해도 power 2배 아님
            pg.evaluate(f"{D}.charge()")
            s = pg.evaluate(f"{D}.advance(200)")
            check("charging_guard_single_loop", abs(s["power"] - 84) < 0.05, s["power"])
            # 100% 상한 후 반전
            s = pg.evaluate(f"{D}.advance(230)")
            check("power_cap_100_bounce", s["power"] == 100 and s["dir"] == -1, [s["power"], s["dir"]])
            s = pg.evaluate(f"{D}.advance(400)")
            check("power_reverse_down", abs(s["power"] - 72) < 0.05 and s["dir"] == -1, s["power"])
            # release로 홀 종료 후 다음 홀
            s = pg.evaluate(f"{D}.release()")
            s = pg.evaluate(f"{D}.advance(1450)")
            check("next_hole_after_1400ms", s["hole"] == 2 and s["playing"] and abs(s["power"]) < 1e-9, [s["hole"], s["playing"], s["power"]])
            # 2홀도 70%/s (500ms → 35%)
            pg.evaluate(f"{D}.charge()")
            s = pg.evaluate(f"{D}.advance(500)")
            facts["speed_h2"] = s["power"]
            check("speed_h2_70_per_s", abs(s["power"] - 35) < 0.05, s["power"])
            pg.evaluate(f"{D}.release()")
            s = pg.evaluate(f"{D}.advance(1450)")
            check("next_hole_3", s["hole"] == 3 and s["playing"], s["hole"])
            # 3홀 85%/s
            js(pg, f"{D}.setHole(3.5, 0)")
            pg.evaluate(f"{D}.charge()")
            s = pg.evaluate(f"{D}.advance(1000)")
            facts["speed_h3"] = s["power"]
            check("speed_h34_85_per_s", abs(s["power"] - 85) < 0.05, s["power"])
            pg.evaluate(f"{D}.release()")
            s = pg.evaluate(f"{D}.advance(1450)")
            check("next_hole_4", s["hole"] == 4 and s["playing"], s["hole"])
            # 4홀 85%/s
            pg.evaluate(f"{D}.charge()")
            s = pg.evaluate(f"{D}.advance(1000)")
            check("speed_h4_85_per_s", abs(s["power"] - 85) < 0.05, s["power"])
            pg.evaluate(f"{D}.release()")
            s = pg.evaluate(f"{D}.advance(1450)")
            check("next_hole_5", s["hole"] == 5 and s["playing"], s["hole"])
            # 5홀 105%/s: 500ms → 52.5%, 960ms → 100% 도달·반전 (70%/s면 67.2, 85%/s면 81.6)
            pg.evaluate(f"{D}.charge()")
            s = pg.evaluate(f"{D}.advance(500)")
            facts["speed_h5_500ms"] = s["power"]
            check("speed_h5_105_per_s", abs(s["power"] - 52.5) < 0.05, s["power"])
            s = pg.evaluate(f"{D}.advance(460)")
            check("speed_h5_reaches_100_at_960ms", s["power"] == 100 and s["dir"] == -1, [s["power"], s["dir"]])
            pg.evaluate(f"{D}.release()")
            s = pg.evaluate(f"{D}.advance(1450)")
            check("round_finish_after_hole5", s["mode"] == "over" and s["finished"] is True and not s["resultHidden"], [s["mode"], s["finished"], s["resultHidden"]])
            # 패치①: finish 후 최종 점수 유지(추가 시간 경과에도 덮어쓰기 없음)
            final_msg = s["msg"]; final_score = s["score"]; final_result_score = s["result"]["score"]
            s = pg.evaluate(f"{D}.advance(8000)")
            facts["finish_hold"] = {"msg": s["msg"], "score": s["score"], "finished": s["finished"], "btn": s["btnText"]}
            check("patch1_finish_keeps_score", s["finished"] is True and s["score"] == final_score and s["result"]["score"] == final_result_score, [s["score"], final_score])
            check("patch1_final_msg_not_overwritten", s["msg"] == final_msg and "최종" in s["msg"] and "꾹 눌러" not in s["msg"], s["msg"])
            check("patch1_btn_retry_label", s["btnText"] == "🔄 다시 도전", s["btnText"])
            check("result_visible_after_finish", s["resultHidden"] is False and s["gameHidden"] is True and s["lobbyHidden"] is True, [s["resultHidden"], s["gameHidden"]])
            # 다시 도전 → 리셋 확인
            s = js(pg, f"{D}.retry()")
            check("patch1_retry_resets", s["mode"] == "playing" and s["hole"] == 1 and s["score"] == 0 and s["finished"] is False and len(s["holeResults"]) == 0 and s["msg"].startswith("꾹 눌러"), [s["mode"], s["hole"], s["score"], s["finished"], s["msg"]])
            check("retry_btn_text_restored", "꾹 눌러 파워" in s["btnText"], s["btnText"])

            # 패치③ pointercancel: manual에서 charge 후 pointercancel 이벤트 → release 동작
            js(pg, f"{D}.setHole(3.0, 0)")
            pg.evaluate(f"{D}.charge()")
            pg.evaluate(f"{D}.advance(300)")
            pg.evaluate("window.dispatchEvent(new PointerEvent('pointercancel'))")
            s = js(pg, f"{D}.snapshot()")
            check("patch3_pointercancel_releases", s["charging"] is False and s["playing"] is False and len(s["holeResults"]) == 1, [s["charging"], s["playing"], len(s["holeResults"])])
            pg.evaluate(f"{D}.advance(1450)")
            # 버튼 CSS 3종
            css = js(pg, """(() => { const c = getComputedStyle(document.getElementById('btn'));
              const st = [...document.querySelectorAll('style')].map(e=>e.textContent).join(' ');
              const k = st.indexOf('.pg-btn.putt-btn{'); const seg = k >= 0 ? st.slice(k, st.indexOf('}', k) + 1) : '';
              const calloutRule = k >= 0 && seg.indexOf('-webkit-touch-callout:none') >= 0;
              return { ta:c.touchAction, us:c.userSelect, wus:c.webkitUserSelect, tc:c.webkitTouchCallout || getComputedStyle(document.getElementById('btn')).getPropertyValue('-webkit-touch-callout'), calloutRule: calloutRule }; })()""")
            facts["btn_css"] = css
            check("patch3_btn_touch_action_none", css["ta"] == "none", css["ta"])
            check("patch3_btn_user_select_none", css["us"] == "none", css["us"])
            check("patch3_btn_touch_callout_none", css["wus"] == "none" and (css["calloutRule"] is True or css["tc"] == "none"), css)

            # 패치④ 단일 좌표계: distToY(0)·홀·공 위치 일치
            s = js(pg, f"{D}.setHole(4.0, 0)")
            geo = js(pg, f"""(() => {{ const s={D}.snapshot(); return {{greenH:s.greenH, y0:s.y0, yDist:s.yDist, holeTop:s.holeTop, flagTop:s.flagTop, ballBottom:s.ballBottom, d4:{D}.distToY(4), d8:{D}.distToY(8), d0:{D}.distToY(0)}}; }})()""")
            facts["geometry"] = geo
            check("patch4_distToY_monotonic", abs(geo["d0"] - (geo["greenH"] - 28)) < 0.11 and abs(geo["d8"] - 64) < 0.11 and geo["d0"] > geo["d4"] > geo["d8"], geo)
            check("patch4_hole_at_distToY", abs(geo["holeTop"] - geo["yDist"]) < 0.11 and abs(geo["flagTop"] - (geo["yDist"] - 34)) < 0.11, [geo["holeTop"], geo["yDist"], geo["flagTop"]])
            check("patch4_ball_start_at_0m", abs(geo["ballBottom"] - (geo["greenH"] - geo["d0"] - 13)) < 0.11, [geo["ballBottom"], geo["d0"], geo["greenH"]])
            # distToY 클램핑 (음수·8 초과)
            clamp = js(pg, f"[{D}.distToY(-5), {D}.distToY(0), {D}.distToY(20), {D}.distToY(8)]")
            check("patch4_distToY_clamped", clamp[0] == clamp[1] and clamp[2] == clamp[3] and clamp[1] > clamp[3], clamp)

            # 패치④ 바람 비례·클램핑: 파워 50% → base 4.0m · 순풍 +1.0 → 4.0*(1+0.15)=4.6m
            s = play_hole(pg, dist=4.0, wind=1.0, err_target=0, power_pct=50)
            hr = s["holeResults"][-1]
            facts["wind_plus"] = hr
            check("patch4_wind_plus_15pct", abs(hr["power"] - 50) < 0.05 and abs(hr["rolled"] - 4.6) < 0.02, [hr["power"], hr["rolled"]])
            s = pg.evaluate(f"{D}.advance(1450)")
            check("hole_advance_after_wind", s["hole"] == 3, s["hole"])
            # 0 파워 + 순풍 → rolled 0 (음수·1m 굴러감 금지)
            s = play_hole(pg, dist=4.0, wind=1.0, err_target=0, power_pct=0)
            hr = s["holeResults"][-1]
            facts["wind_zero_power"] = hr
            check("patch4_zero_power_wind_clamped", hr["rolled"] == 0 and hr["err"] == 4.0 and hr["pts"] == 0, [hr["rolled"], hr["err"], hr["pts"]])
            s = pg.evaluate(f"{D}.advance(1450)")
            check("hole_advance_after_zero", s["hole"] == 4, s["hole"])
            # 역풍 -1.0: 파워 50% → 4.0*0.85=3.4m → dist 3.4 홀인
            s = play_hole(pg, dist=3.4, wind=-1.0, err_target=0, power_pct=50)
            hr = s["holeResults"][-1]
            facts["wind_minus"] = hr
            check("patch4_wind_minus_15pct", abs(hr["power"] - 50) < 0.05 and abs(hr["rolled"] - 3.4) < 0.02 and hr["holeIn"] is True, [hr["power"], hr["rolled"], hr["holeIn"]])
            s = pg.evaluate(f"{D}.advance(1450)")
            check("after_wind_tests_hole5", s["hole"] == 5 and s["playing"] is True, [s["hole"], s["mode"]])
            # 중도 종료 후 다시 도전 → 홀 1 리셋
            js(pg, f"{D}.giveUp()")
            s = js(pg, f"{D}.snapshot()")
            check("giveup_finishes_over", s["mode"] == "over" and s["finished"] is True, s["mode"])

            # 홀인 경계: 1~2홀 0.25m / 3~5홀 0.20m · 립아웃 0.20~0.35m
            js(pg, f"{D}.retry()")
            check("retry_after_giveup_hole1", js(pg, f"{D}.snapshot()")["hole"] == 1)
            # 1홀: err 0.24 → 홀인
            s = play_hole(pg, dist=3.0, wind=0, err_target=0.24)
            hr = s["holeResults"][-1]
            check("tol_h12_024_holein", hr["holeIn"] is True and hr["pts"] == 100 and "홀인" in s["msg"], [hr["err"], hr["holeIn"], hr["pts"], s["msg"]])
            pg.evaluate(f"{D}.advance(1450)")
            # 2홀: err 0.26 → 립아웃(0.25 초과·0.35 이내) 91점
            s = play_hole(pg, dist=3.0, wind=0, err_target=0.26)
            hr = s["holeResults"][-1]
            check("tol_h12_026_lipout", hr["holeIn"] is False and hr["lipOut"] is True and hr["pts"] == 91 and "립아웃" in s["msg"], [hr["err"], hr["holeIn"], hr["lipOut"], hr["pts"], s["msg"]])
            pg.evaluate(f"{D}.advance(1450)")
            # 3홀: err 0.19 → 홀인
            s = play_hole(pg, dist=4.0, wind=0, err_target=0.19)
            hr = s["holeResults"][-1]
            check("tol_h345_019_holein", hr["holeIn"] is True and hr["pts"] == 100, [hr["err"], hr["holeIn"]])
            pg.evaluate(f"{D}.advance(1450)")
            # 4홀: err 0.21 → 립아웃(0.20 초과·0.35 이내) 93점
            s = play_hole(pg, dist=4.0, wind=0, err_target=0.21)
            hr = s["holeResults"][-1]
            check("tol_h345_021_lipout", hr["holeIn"] is False and hr["lipOut"] is True and hr["pts"] == 93 and "립아웃" in s["msg"], [hr["err"], hr["holeIn"], hr["lipOut"], hr["pts"], s["msg"]])
            pg.evaluate(f"{D}.advance(1450)")
            # 5홀: err 0.36 → 립아웃 아님(일반 미스)
            s = play_hole(pg, dist=5.0, wind=0, err_target=0.36)
            hr = s["holeResults"][-1]
            check("tol_lipout_upper_036_not_lip", hr["holeIn"] is False and hr["lipOut"] is False and hr["pts"] == 87 and "립아웃" not in s["msg"], [hr["err"], hr["lipOut"], hr["pts"], s["msg"]])
            pg.evaluate(f"{D}.advance(1450)")
            check("edge_run_finished", js(pg, f"{D}.snapshot()")["mode"] == "over")

            # 패치⑤ 난이도 곡선 분포 샘플
            dist = js(pg, f"""(() => {{ const out = {{}}; for (let h=1; h<=5; h++) {{ let mn=99, mx=-99, wmn=9, wmx=-9, bad=0;
                for (let i=0;i<400;i++) {{ const p = {D}.rollHoleParams(h); mn=Math.min(mn,p.dist); mx=Math.max(mx,p.dist); wmn=Math.min(wmn,p.wind); wmx=Math.max(wmx,p.wind);
                  if (h<=2 && !(p.dist>=2 && p.dist<=3.5 && p.wind===0)) bad++;
                  if (h>=3 && h<=4 && !(p.dist>=3.5 && p.dist<=5.5 && Math.abs(p.wind)<=0.8)) bad++;
                  if (h===5 && !(p.dist>=5.5 && p.dist<=7.5 && Math.abs(p.wind)<=1.0)) bad++; }}
                out[h] = {{mn:+mn.toFixed(2), mx:+mx.toFixed(2), wmn:+wmn.toFixed(1), wmx:+wmx.toFixed(1), bad}}; }} return out; }})()""")
            facts["difficulty_curve"] = dist
            check("patch5_curve_ranges", all(dist[str(h)]["bad"] == 0 for h in range(1, 6)), dist)
            check("patch5_curve_spread", dist["1"]["mn"] < 2.4 and dist["1"]["mx"] > 3.1 and dist["5"]["mn"] < 6.0 and dist["5"]["mx"] > 7.0 and dist["5"]["wmn"] <= -0.8 and dist["5"]["wmx"] >= 0.8, dist)

            # 등급 경계
            grades = js(pg, "[0,179,180,299,300,399,400,479,480,500].map(n=>[n, window.__puttingDebug.gradeFor(n).tier, window.__puttingDebug.gradeFor(n).name])")
            facts["grades"] = grades
            exp = {0: 1, 179: 1, 180: 2, 299: 2, 300: 3, 399: 3, 400: 4, 479: 4, 480: 5, 500: 5}
            check("grade_boundaries", all(g[1] == exp[g[0]] for g in grades), grades)
            ctx.close()

            # ══════════════ 4) 5홀 완주 → 결과·기록·Math.max 병합·재도전 ══════════════
            ctx3 = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            p3 = ctx3.new_page(); bag3 = Bag(); bag3.attach(p3)
            p3.goto(GAME_URL, wait_until="load"); p3.wait_for_timeout(500)
            p3.evaluate(f"{D}.setManual(true)")
            p3.evaluate(f"{D}.startGame()")
            plan = [(1, 3.0, 0.0, 0.0), (2, 3.0, 0.0, 0.28), (3, 4.5, 0.6, 0.0), (4, 5.0, -0.8, 1.2), (5, 6.5, -0.5, 0.0)]
            expected_pts = [100, 90, 100, 58, 100]
            got = []
            for i, (hn, dd, ww, ee) in enumerate(plan):
                s = play_hole(p3, dist=dd, wind=ww, err_target=ee, shot_name="hole_shot_375.png" if i == 2 else None)
                hr = s["holeResults"][-1]
                got.append({k: hr[k] for k in ["hole", "dist", "wind", "power", "rolled", "err", "pts", "holeIn", "lipOut"]})
                if i == 4:
                    p3.wait_for_timeout(100)
                    shot(p3, "hole5_holed_375.png")
                s = p3.evaluate(f"{D}.advance(1450)")
                if i == 4:
                    facts["final_run"] = {"msg": s["msg"], "score": s["score"], "finished": s["finished"], "mode": s["mode"], "holeResults": s["holeResults"], "result": s["result"]}
            check("run5_hole_scores", [g["pts"] for g in got] == expected_pts, [g["pts"] for g in got])
            check("run5_holeins_3", sum(1 for g in got if g["holeIn"]) == 3 and sum(1 for g in got if g["lipOut"]) == 1, got)
            s = js(p3, f"{D}.snapshot()")
            check("run5_total_448", s["score"] == 448 and s["mode"] == "over" and s["finished"] is True and s["result"]["score"] == 448, [s["score"], s["mode"], s["result"]["score"]])
            check("run5_grade_single_putter", s["result"]["grade"] == "싱글 퍼터" and s["result"]["gradeTier"] == 4, s["result"]["grade"])
            check("run5_final_msg", "448" in s["msg"] and "최종" in s["msg"], s["msg"])
            # 결과 화면 UI
            rui = js(p3, """({grade:document.getElementById('resGrade').textContent, score:document.getElementById('resScore').innerText.replace(/\\s+/g,' '),
               ins:document.getElementById('resHoleIns').textContent, avg:document.getElementById('resAvg').textContent, best:document.getElementById('resBestScore').textContent,
               ribbon: document.getElementById('bestRibbon').hidden ? '' : document.getElementById('bestRibbon').textContent,
               row: [...document.querySelectorAll('#resHoleRow .res-hole')].map(e=>e.innerText.replace(/\\s+/g,' ')),
               canvas: [document.getElementById('resultCanvas').width, document.getElementById('resultCanvas').height],
               retry: !!document.getElementById('retryBtn'), save: !!document.getElementById('saveCardBtn'), share: !!document.getElementById('shareBtn'),
               sw: document.documentElement.scrollWidth, iw: innerWidth})""")
            facts["result_ui"] = rui
            check("result_ui_grade_score", "싱글 퍼터" in rui["grade"] and "448" in rui["score"], [rui["grade"], rui["score"]])
            check("result_ui_summary", rui["ins"] == "3/5" and rui["best"] == "448점" and "NEW BEST" in rui["ribbon"], rui)
            check("result_ui_holes_5", len(rui["row"]) == 5 and "⛳ 100점" in rui["row"][0] and "90점" in rui["row"][1], rui["row"])
            check("result_canvas_1080x1350", rui["canvas"] == [1080, 1350], rui["canvas"])
            check("result_375_no_hscroll", rui["sw"] <= rui["iw"] + 1, [rui["sw"], rui["iw"]])
            shot(p3, "result_375.png", full=True)
            data_url = p3.evaluate(f"{D}.resultCardDataURL()")
            png_bytes = base64.b64decode(data_url.split(",")[1])
            with open(os.path.join(SHOT_DIR, "result_card_1080x1350.png"), "wb") as f:
                f.write(png_bytes)
            im = Image.open(io.BytesIO(png_bytes))
            check("result_card_png_1080x1350", im.size == (1080, 1350) and len(png_bytes) > 30000, [im.size, len(png_bytes)])
            # localStorage 기록
            rec_json = js(p3, "JSON.parse(localStorage.getItem('pg_records_v1')).games.putting_distance")
            facts["record_1"] = rec_json
            check("record_pg_records_v1", rec_json is not None and rec_json["bestScore"] == 448 and rec_json["bestHoleIns"] == 3 and rec_json["plays"] == 1 and rec_json["grade"] == "싱글 퍼터", rec_json)
            check("record_history_saved", isinstance(rec_json.get("history"), list) and len(rec_json["history"]) == 1 and rec_json["history"][0]["score"] == 448, rec_json.get("history"))
            # GA4 이벤트
            ev = js(p3, "(window.dataLayer||[]).filter(a=>a&&a[0]==='event').map(a=>a[1])")
            facts["ga4_events"] = ev
            check("ga4_pd_events", ev.count("pd_start") >= 1 and ev.count("pd_hole") == 5 and ev.count("pd_finish") == 1, ev)

            # 다시 도전 → 낮은 점수 판(최고기록 하향 금지 Math.max)
            s = js(p3, f"{D}.retry()")
            check("retry_starts_clean", s["mode"] == "playing" and s["hole"] == 1 and s["score"] == 0 and len(s["holeResults"]) == 0 and s["resultHidden"] is True, [s["mode"], s["hole"], s["score"], s["resultHidden"]])
            for hn in range(1, 6):
                s = play_hole(p3, dist=2.0, wind=0, err_target=1.2)  # 58점씩 → 290점
                s = p3.evaluate(f"{D}.advance(1450)")
            rec2 = js(p3, "JSON.parse(localStorage.getItem('pg_records_v1')).games.putting_distance")
            facts["record_2"] = rec2
            check("run2_score_290", s["score"] == 290 and s["mode"] == "over", [s["score"], s["mode"]])
            check("record_max_no_downgrade", rec2["bestScore"] == 448 and rec2["bestHoleIns"] == 3 and rec2["plays"] == 2 and rec2["lastScore"] == 290, rec2)
            check("record_history_len2", len(rec2["history"]) == 2 and rec2["history"][0]["score"] == 448, rec2["history"])
            check("run2_not_new_best", s["result"]["newBest"] is False and "NEW BEST" not in js(p3, "document.getElementById('bestRibbon').hidden ? '' : document.getElementById('bestRibbon').textContent"), s["result"]["newBest"])
            # 새로고침 유지
            p3.reload(wait_until="load"); p3.wait_for_timeout(600)
            after = js(p3, """({chip:document.getElementById('bestChip').textContent, cells:[...document.querySelectorAll('#bestGrid .best-cell')].map(e=>e.innerText.replace(/\\s+/g,' ')), hist:document.querySelectorAll('#localBoard .rec-item').length, empty:document.getElementById('bestEmpty').hidden})""")
            facts["after_reload"] = after
            check("reload_keeps_record", "448" in after["chip"] and any("448점" in c for c in after["cells"]) and any("3/5" in c for c in after["cells"]) and after["hist"] == 2 and after["empty"] is True, after)

            # 커뮤니티 랭킹 모듈(게스트) — 모달 로드 오류 0
            auth = js(p3, """({hasBoard: !!(window.PlaygroundAuth && window.PlaygroundAuth.BOARDS && window.PlaygroundAuth.BOARDS.putting_distance),
               label: window.PlaygroundAuth.BOARDS.putting_distance.label, kind: window.PlaygroundAuth.BOARDS.putting_distance.kind,
               better: window.PlaygroundAuth.isBetter('score', 450, 448), worse: window.PlaygroundAuth.isBetter('score', 440, 448)})""")
            facts["auth_boards"] = auth
            check("auth_board_putting_distance", auth["hasBoard"] and auth["kind"] == "score" and "퍼팅 거리감" in auth["label"] and auth["better"] is True and auth["worse"] is False, auth)
            p3.click("#openRankBtn")
            p3.wait_for_timeout(2200)
            rank = js(p3, """({open:!document.getElementById('rankModal').hidden, items: document.querySelectorAll('#globalList li').length,
               text:(document.getElementById('globalList').innerText||'').slice(0,120), overlayErr: !!document.querySelector('.pg-au-lb-error'), loading: !!document.querySelector('.pg-au-lb-loading')})""")
            facts["rank_modal"] = rank
            check("rank_modal_opens_no_error", rank["open"] is True and rank["items"] >= 1 and rank["overlayErr"] is False and rank["loading"] is False, rank)
            shot(p3, "rank_modal_375.png")
            p3.click("#closeRankBtn")
            rep = p3.evaluate("window.PlaygroundAuth.reportResult({boardId:'putting_distance', score:100, meta:{hole_ins:1, best_hole_ins:1, grade:'그린 입문자'}})")
            facts["report_guest"] = rep
            check("report_result_guest_no_error", rep and rep.get("status") in ("guest", "no_nickname"), rep)
            check("run_ctx_errors_0", len(bag3.console_errors) == 0 and len(bag3.page_errors) == 0, [bag3.console_errors[:3], bag3.page_errors[:3]])
            ctx3.close()

            # ══════════════ 5) 실시간 rAF 홀드(실제 포인터) ══════════════
            ctx4 = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            p4 = ctx4.new_page(); bag4 = Bag(); bag4.attach(p4)
            p4.goto(GAME_URL, wait_until="load"); p4.wait_for_timeout(500)
            p4.click("#startBtn"); p4.wait_for_timeout(250)
            box = js(p4, """(() => { const r = document.getElementById('btn').getBoundingClientRect(); return {x: r.left + r.width/2, y: r.top + r.height/2}; })()""")
            p4.mouse.move(box["x"], box["y"])
            p4.mouse.down()
            p4.wait_for_timeout(400)
            mid = js(p4, f"{D}.snapshot()")
            p4.mouse.up()
            p4.wait_for_timeout(120)
            after_hold = js(p4, f"{D}.snapshot()")
            facts["realtime_hold"] = {"midPower": mid["power"], "chargingMid": mid["charging"], "powerUsed": after_hold["holeResults"][-1]["power"] if after_hold["holeResults"] else None, "mode": after_hold["mode"]}
            check("realtime_pointer_hold_charges", mid["charging"] is True and 12 <= mid["power"] <= 45, mid["power"])
            check("realtime_pointer_release_putts", len(after_hold["holeResults"]) == 1 and after_hold["playing"] is False, after_hold["holeResults"][:1])
            check("realtime_run_errors_0", len(bag4.console_errors) == 0 and len(bag4.page_errors) == 0, [bag4.console_errors[:3], bag4.page_errors[:3]])
            ctx4.close()

            # ══════════════ 6) 1280×720 플레이 화면 레이아웃 ══════════════
            ctx5 = browser.new_context(viewport={"width": 1280, "height": 720})
            p5 = ctx5.new_page(); bag5 = Bag(); bag5.attach(p5)
            p5.goto(GAME_URL, wait_until="load"); p5.wait_for_timeout(500)
            p5.click("#startBtn"); p5.wait_for_timeout(300)
            lay3 = js(p5, """(() => { const g = document.getElementById('green').getBoundingClientRect(); const s = window.__puttingDebug.snapshot();
              const b = document.getElementById('btn').getBoundingClientRect();
              return {sw: document.documentElement.scrollWidth, iw: innerWidth, sh: document.documentElement.scrollHeight, ih: innerHeight,
                greenH: Math.round(g.height), greenW: Math.round(g.width), greenH2: s.greenH, btnIn: b.bottom <= innerHeight + 1 && b.top >= 0}; })()""")
            facts["layout_1280x720"] = lay3
            check("play_1280x720_no_scroll", lay3["sw"] <= lay3["iw"] + 1 and lay3["sh"] <= lay3["ih"] + 1, [lay3["sw"], lay3["sh"]])
            check("play_1280x720_green_matches", abs(lay3["greenH"] - lay3["greenH2"]) <= 2 and lay3["greenH"] >= 260 and lay3["btnIn"] is True, lay3)
            shot(p5, "play_1280x720.png")
            check("play_1280_errors_0", len(bag5.console_errors) == 0 and len(bag5.page_errors) == 0, [bag5.console_errors[:2], bag5.page_errors[:2]])
            ctx5.close()

            # ══════════════ 7) 허브 LIVE 11 · 카드 · 기록 하이라이트 · 진입 ══════════════
            ctx6 = browser.new_context(viewport={"width": 1280, "height": 800})
            p6 = ctx6.new_page(); bag6 = Bag(); bag6.attach(p6)
            p6.goto(HUB_URL + "#game-putting-distance", wait_until="load"); p6.wait_for_timeout(900)
            hub = js(p6, """(() => { const img = document.querySelector('.dt-media img');
              return {stats: document.getElementById('hubStats').textContent, dsum: document.getElementById('drawerSummary').textContent,
                filters: [...document.querySelectorAll('.hh-filter')].map(e=>e.textContent.replace(/\\s+/g,' ').trim()),
                title: document.querySelector('.dt-title')?.textContent, badges: [...document.querySelectorAll('.dt-head .dt-badge')].map(e=>e.textContent),
                cta: document.querySelector('.dt-cta')?.innerText.replace(/\\s+/g,' ').trim(), imgOk: !!img && img.complete && img.naturalWidth === 640,
                sw: document.documentElement.scrollWidth, iw: innerWidth, rankBtn: !!document.querySelector('.dt-sub [data-act=rank]'),
                rail: [...document.querySelectorAll('#railNav .nav-item[data-type=game]')].filter(e=>!e.hidden).map(e=>e.getAttribute('data-id'))}; })()""")
            facts["hub_1280"] = hub
            check("hub_stats_live11", "LIVE 11" in hub["stats"] and "준비중 17" in hub["stats"] and "LIVE 11" in hub["dsum"], [hub["stats"], hub["dsum"]])
            check("hub_filters_28_11", any("전체 28" in f for f in hub["filters"]) and any("LIVE만 11" in f for f in hub["filters"]), hub["filters"])
            check("hub_card_putting", hub["title"] == "보기왕 퍼팅 거리감 챌린지" and "LIVE" in hub["badges"] and "박자·반응 3번째 LIVE" in hub["badges"], [hub["title"], hub["badges"]])
            check("hub_card_cta_thumb", "지금 플레이" in (hub["cta"] or "") and hub["imgOk"] is True, [hub["cta"], hub["imgOk"]])
            check("hub_card_rank_button", hub["rankBtn"] is True)
            check("hub_1280_no_hscroll", hub["sw"] <= hub["iw"] + 1, [hub["sw"], hub["iw"]])
            check("hub_1280_errors_0", len(bag6.console_errors) == 0 and len(bag6.page_errors) == 0 and len(bag6.bad_responses) == 0, [bag6.console_errors[:3], bag6.page_errors[:3], bag6.bad_responses[:3]])
            shot(p6, "hub_1280.png")
            p6.click('.hh-filter[data-filter="live"]'); p6.wait_for_timeout(300)
            live_only = js(p6, "[...document.querySelectorAll('#railNav .nav-item[data-type=game]')].filter(b => !b.hidden && b.offsetParent !== null).map(b => b.getAttribute('data-id'))")
            check("hub_live_filter_11", len(live_only) == 11 and "putting-distance" in live_only and "pixel-pic" not in live_only, live_only)
            # 허브 → 게임 진입 + module_enter
            p6.goto(HUB_URL + "#game-putting-distance", wait_until="load"); p6.wait_for_timeout(700)
            p6.click("#enter-putting-distance"); p6.wait_for_load_state("load"); p6.wait_for_timeout(700)
            facts["hub_enter_url"] = p6.url
            check("hub_cta_navigates", p6.url.endswith("putting-distance.html") and "퍼팅 거리감" in p6.title(), p6.url)
            me = js(p6, "(window.dataLayer||[]).filter(a=>a&&a[0]==='event'&&a[1]==='module_enter').map(a=>a[2]||{})")
            facts["module_enter"] = me
            check("hub_module_enter_event", len(me) == 1 and me[0].get("module") == "putting_distance" and me[0].get("source"), me)
            p6.click(".pg-top .nav-link"); p6.wait_for_load_state("load"); p6.wait_for_timeout(600)
            check("game_hub_link_back", "/playground/" in p6.url and "putting-distance" not in p6.url, p6.url)
            ctx6.close()

            # 허브 내 최고기록 하이라이트 (로컬 pg_records_v1 주입)
            ctx7 = browser.new_context(viewport={"width": 1280, "height": 800})
            p7 = ctx7.new_page(); bag7 = Bag(); bag7.attach(p7)
            p7.goto(HUB_URL, wait_until="load"); p7.wait_for_timeout(500)
            p7.evaluate("""localStorage.setItem('pg_records_v1', JSON.stringify({games:{putting_distance:{bestScore:448, bestHoleIns:3, plays:2, grade:'싱글 퍼터', bestDate:'2026-12-28T08:00:00.000Z', history:[{score:448,holeIns:3,date:'2026-12-28T08:00:00.000Z'},{score:290,holeIns:0,date:'2026-12-28T08:05:00.000Z'}]}}}))""")
            p7.goto(HUB_URL + "#game-putting-distance", wait_until="load"); p7.wait_for_timeout(800)
            recp = js(p7, "document.querySelector('#detail .dt-rec')?.innerText.replace(/\\s+/g,' ')")
            facts["hub_record_block"] = recp
            check("hub_record_rows_putting", recp and "448점 / 500" in recp and "3/5" in recp and "2판" in recp and "싱글 퍼터" in recp, recp)
            # 허브 모바일 375
            ctx8 = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            p8 = ctx8.new_page(); bag8 = Bag(); bag8.attach(p8)
            p8.goto(HUB_URL + "#game-putting-distance", wait_until="load"); p8.wait_for_timeout(800)
            h8 = js(p8, "({sw: document.documentElement.scrollWidth, iw: innerWidth, stats: document.getElementById('hubStats').textContent, has: document.body.innerText.includes('보기왕 퍼팅 거리감 챌린지')})")
            facts["hub_375"] = h8
            check("hub_375_ok", h8["sw"] <= h8["iw"] + 1 and "LIVE 11" in h8["stats"] and h8["has"], h8)
            shot(p8, "hub_375.png")
            check("hub_375_errors_0", len(bag8.console_errors) == 0 and len(bag8.page_errors) == 0, [bag8.console_errors[:2], bag8.page_errors[:2]])
            ctx8.close(); ctx7.close()

            # ══════════════ 8) 2×2 미리보기 수정 (swing-memory) ══════════════
            ctx9 = browser.new_context(viewport={"width": 1280, "height": 800})
            p9 = ctx9.new_page(); bag9 = Bag(); bag9.attach(p9)
            p9.goto(SWING_URL, wait_until="load"); p9.wait_for_timeout(700)
            sw1280 = js(p9, """(() => { const g = document.getElementById('swingPreview'); const st = getComputedStyle(g);
              const it = [...g.querySelectorAll('.sp-item')].map(e=>{const r=e.getBoundingClientRect();return [Math.round(r.left),Math.round(r.top)]});
              return {cols: st.gridTemplateColumns.split(' ').filter(Boolean).length, items: it.length, row1: it.filter(i=>i[1]===it[0][1]).length, row2: it.filter(i=>i[1]!==it[0][1]).length,
                cv: g.querySelectorAll('canvas').length, sw: document.documentElement.scrollWidth, iw: innerWidth}; })()""")
            facts["swing_preview_1280"] = sw1280
            check("swing_preview_2x2_1280", sw1280["cols"] == 2 and sw1280["row1"] == 2 and sw1280["row2"] == 2 and sw1280["cv"] == 4, sw1280)
            check("swing_preview_1280_no_hscroll", sw1280["sw"] <= sw1280["iw"] + 1, [sw1280["sw"], sw1280["iw"]])
            shot(p9, "swing_preview_2x2_1280.png")
            check("swing_preview_errors_0", len(bag9.console_errors) == 0 and len(bag9.page_errors) == 0, [bag9.console_errors[:2], bag9.page_errors[:2]])
            ctx9.close()
            ctx10 = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
            p10 = ctx10.new_page(); p10.goto(SWING_URL, wait_until="load"); p10.wait_for_timeout(700)
            sw375 = js(p10, """(() => { const g = document.getElementById('swingPreview'); const st = getComputedStyle(g);
              const it = [...g.querySelectorAll('.sp-item')].map(e=>Math.round(e.getBoundingClientRect().top));
              return {cols: st.gridTemplateColumns.split(' ').filter(Boolean).length, row1: it.filter(t=>t===it[0]).length, row2: it.filter(t=>t!==it[0]).length, sw: document.documentElement.scrollWidth, iw: innerWidth}; })()""")
            facts["swing_preview_375"] = sw375
            check("swing_preview_2x2_375", sw375["cols"] == 2 and sw375["row1"] == 2 and sw375["row2"] == 2 and sw375["sw"] <= sw375["iw"] + 1, sw375)
            ctx10.close()

            # ══════════════ 9) about · sitemap · 규칙 파일 · 동결 해시 ══════════════
            try:
                st_ab, ab_body = http_get(ABOUT_URL); ab_txt = ab_body.decode("utf-8", "ignore")
            except Exception:
                st_ab, ab_txt = 0, ""
            check("about_live11_and_link", st_ab == 200 and "LIVE 11종" in ab_txt and "putting-distance.html" in ab_txt and "보기왕 퍼팅 거리감 챌린지" in ab_txt, st_ab)
            try:
                st_sm, sm_body = http_get(SITEMAP_URL); sm_txt = sm_body.decode("utf-8", "ignore")
            except Exception:
                st_sm, sm_txt = 0, ""
            check("sitemap_has_putting_distance", "playground/putting-distance.html" in sm_txt and "2026-12-28" in sm_txt, st_sm)
            try:
                st_game, game_body = http_get(GAME_URL); game_txt = game_body.decode("utf-8", "ignore")
            except Exception:
                st_game, game_txt = 0, ""
            check("game_http_200", st_game == 200 and "putting_distance" in game_txt, st_game)
            facts["game_sha256"] = hashlib.sha256(game_body).hexdigest() if st_game == 200 else ""

            if not BASE_URL:
                rules = open(os.path.join(HERE, "firestore.rules"), encoding="utf-8").read()
                check("firestore_rules_putting_distance", "b == 'putting_distance'" in rules and "putting_distance" in rules, None)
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
