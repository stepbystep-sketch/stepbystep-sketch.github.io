#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 Day5 「보기왕 스윙 순서 기억」(playground/swing-memory.html) + 허브 LIVE 10 로컬·라이브 전수 검증 (Playwright)

검증 항목 (제미나이 명세 v1.0 · 데이터 447행 · AI 팀 게시판 대화 1167·1168행)
  · 공통: JS 콘솔·페이지 에러 0 / 375·1280 가로 스크롤 0 / 같은 출처 4xx 0 / AdSense head·privacy 푸터·adMode=own / 100% 무제한·게스트
  · 첫 화면: 고정 룰 한 줄 '보기왕이 보여준 스윙 순서를 그대로 눌러라!' · 2×2 스윙 4포즈 미리보기 · 시작 버튼 · 내 최고기록 영역
  · 상태 머신: IDLE → ROUND_INTRO → PLAYING_SEQUENCE → WAITING_INPUT → ROUND_CLEAR → GAME_OVER
  · 판정 게이트 ①: WAITING_INPUT 외 전 상태 입력 잠금(핸들러 return + disabled + pointer-events none) + 타이머 정리
  · 판정 게이트 ②: pointerdown 단일 바인딩(click 미반응) + 80ms 디바운스 락 + 정답 길이 도달 즉시 동기 ROUND_CLEAR
  · 판정 게이트 ③: 역순 라운드 expectedSequence 배열 분리 비교(단방향) · 5R/8R/11R… 1.1초 예고 배너 + 상단 방향 인디케이터
  · 판정 게이트 ④: bestRound·bestScore·bestCorrectSteps 모두 Math.max 병합(낮은 기록 덮어쓰기 금지)
  · 난이도 곡선: steps(R)=R+2 · intervalMs=max(280,650-45*(R-1)) · active 65%(하한 180ms) · gap 최소 100ms → 1R~10R 표 실측 일치
  · 시퀀스: 매 라운드 랜덤 · 동일 타일 3연속 금지 · 1스텝 오답 즉시 종료 + 오답 0.35s 빨간 흔들림 + 정답 0.5s 초록 테두리
  · 결과: 보기왕 등급 5단계(0~2 / 3~4 / 5~7 / 8~9 / 10R+) · runScore=clearedRounds*100+currentRoundCorrectSteps · 1080×1350 PNG 카드 · NEW BEST
  · 기록: pg_records_v1.games.swing_memory(bestRound·bestScore·bestCorrectSteps·plays·lastPlayedAt) · 내 최고기록 하이라이트
  · GA4 4종: sm_start · sm_round_clear · sm_finish · sm_card_save (+ module_enter)
  · 허브: LIVE 10 · 준비중 17(총 27) · 두뇌·이미지 LIVE 2/4 · swing-memory 카드 · 썸네일 640×480 · 소개·sitemap
  · 동결: 기존 LIVE 9종 게임·공용 자산·privacy·ads.txt sha256 불변

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_swing_memory.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_swing_memory.py
"""
import base64
import functools
import hashlib
import http.server
import io
import json
import os
import socketserver
import struct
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
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-swing-memory-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-swing-memory-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8796)
BASE_URL = os.environ.get("PG_BASE_URL")
if BASE_URL:
    BASE = BASE_URL if BASE_URL.endswith("/") else BASE_URL + "/"
else:
    BASE = f"http://127.0.0.1:{PORT}/playground/"

GAME_URL = BASE + "swing-memory.html"
HUB_URL = BASE
SITE_BASE = BASE.replace("/playground/", "/")
PRIVACY_URL = SITE_BASE + "privacy.html"
SITEMAP_URL = SITE_BASE + "sitemap.xml"
ABOUT_URL = BASE + "about.html"

D = "window.__swingMemoryDebug"

BAD_COPY = ["잭팟", "환전", "도박", "현금 보상", "티켓이 부족"]
REQ_COPY = ["무료 오락용", "유료 결제 없음", "현금/상품/경품 없음", "개인정보 직접 수집 없음"]
RULE_ONE = "보기왕이 보여준 스윙 순서를 그대로 눌러라!"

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
LIVE9 = ["brain-snap", "neon-ladder", "bomb-timer", "tail-snake", "classic-snake", "sweetpotato-volley", "newyear-card", "stopwatch-5s", "bungeoppang-flip"]

# 명세 3.2 라운드별 파라미터표 (1R~10R)
SPEC_TABLE = [
    (1, 3, 650, 423, 227, False), (2, 4, 605, 393, 212, False), (3, 5, 560, 364, 196, False), (4, 6, 515, 335, 180, False),
    (5, 7, 470, 306, 164, True), (6, 8, 425, 276, 149, False), (7, 9, 380, 247, 133, False), (8, 10, 335, 218, 117, True),
    (9, 11, 290, 189, 101, False), (10, 12, 280, 180, 100, False),
]
SPEC_GRADES = [
    (0, 1, "🏌️", "워밍업 단계"), (1, 1, "🏌️", "워밍업 단계"), (2, 1, "🏌️", "워밍업 단계"), (3, 2, "⛳", "보기왕 수제자"), (4, 2, "⛳", "보기왕 수제자"),
    (5, 3, "🏆", "역순 돌파 골퍼"), (7, 3, "🏆", "역순 돌파 골퍼"), (8, 4, "🔥", "프로급 스윙 기억력"), (9, 4, "🔥", "프로급 스윙 기억력"),
    (10, 5, "👑", "전설의 스윙 마스터"), (14, 5, "👑", "전설의 스윙 마스터"),
]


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
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (verify)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, r.read()


def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def parse_collect_body(req):
    out = []
    body = req.post_data or ""
    url_q = urllib.parse.urlparse(req.url).query
    base_q = dict(urllib.parse.parse_qsl(url_q))
    lines = [ln for ln in body.replace("\r", "\n").split("\n") if ln.strip()] or [url_q]
    for ln in lines:
        q = dict(base_q) if ln == url_q else {}
        q.update(dict(urllib.parse.parse_qsl(ln)))
        out.append(q.get("en"))
    return out


class Bag:
    def __init__(self):
        self.console_errors = []
        self.page_errors = []
        self.bad_responses = []
        self.batches = []
        self.requests = []

    def attach(self, page):
        page.on("console", lambda m: self.console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: self.page_errors.append(str(e)))
        page.on("request", self._on_request)
        page.on("response", self._on_response)

    def _on_request(self, req):
        self.requests.append(req.url)
        if "/g/collect" in req.url or ("google-analytics.com" in req.url and "/collect" in req.url):
            try:
                self.batches.extend(parse_collect_body(req))
            except Exception:
                pass

    def _on_response(self, res):
        try:
            u = res.url
            if u.startswith(BASE) or u.startswith(SITE_BASE):
                if res.status >= 400 and not u.endswith("favicon.ico"):
                    self.bad_responses.append((res.status, u))
        except Exception:
            pass


RESULTS = []
FACTS = {}


def check(name, cond, detail=None):
    ok = bool(cond)
    RESULTS.append({"name": name, "ok": ok, "detail": detail})
    if not ok:
        sys.stderr.write(f"FAIL {name}: {json.dumps(detail, ensure_ascii=False)[:500]}\n")
    return ok


def js(page, code):
    return page.evaluate(code)


def snap(page):
    return js(page, D + ".snapshot()")


def adv(page, ms):
    return js(page, f"{D}.advance({ms})")


def tap(page, i):
    return js(page, f"{D}.tapTile({i})")


def manual_start(page):
    js(page, D + ".setManual(true)")
    js(page, D + ".startGame()")
    return snap(page)


def to_waiting(page):
    """현재 ROUND_INTRO에서 재생 완료 → WAITING_INPUT까지 시계 진행."""
    s = snap(page)
    s = adv(page, s["introMs"] + 5)
    if s["state"] != "PLAYING_SEQUENCE":
        return s
    total = (s["steps"] - 1) * s["intervalMs"] + s["activeMs"]
    s = adv(page, total + 10)
    return s


def play_correct(page, count=None):
    """WAITING_INPUT 상태에서 expectedSequence를 (count개만) 순서대로 정확히 탭."""
    s = snap(page)
    seq = s["expectedSequence"]
    vals = seq if count is None else seq[:count]
    for v in vals:
        adv(page, 100)
        s = tap(page, v)
    return s


def fail_after(page, partial=0):
    """현재 라운드에서 expectedSequence 앞 partial개 정확히 탭 후 오답 1회 → GAME_OVER."""
    s = snap(page)
    seq = s["expectedSequence"]
    for v in seq[:partial]:
        adv(page, 100)
        s = tap(page, v)
    adv(page, 100)
    wrong = (seq[partial] + 1) % 4
    s = tap(page, wrong)
    return s, wrong, seq[partial]


def main():
    t0 = time.time()
    srv = None if BASE_URL else serve_local()
    facts = FACTS
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # ═══════════════ 1) 동결 파일 sha256 ═══════════════
        frozen_ok = 0
        frozen_bad = {}
        for rel, want in FROZEN_FILES.items():
            if BASE_URL:
                try:
                    st, body = http_get(SITE_BASE + rel)
                    got = hashlib.sha256(body).hexdigest()
                except Exception as e:
                    got = f"ERR:{e}"
            else:
                got = sha256_file(os.path.join(REPO_ROOT, rel))
            if got == want:
                frozen_ok += 1
            else:
                frozen_bad[rel] = got
        facts["frozen"] = {"ok": frozen_ok, "total": len(FROZEN_FILES), "bad": frozen_bad}
        check("frozen_files_unchanged", frozen_ok == len(FROZEN_FILES), frozen_bad)

        local_game_hash = sha256_file(os.path.join(REPO_ROOT, "playground", "swing-memory.html"))
        facts["game_sha256_local"] = local_game_hash
        try:
            st_game, game_body = http_get(GAME_URL)
            game_live_hash = hashlib.sha256(game_body).hexdigest()
        except Exception as e:
            st_game, game_live_hash, game_body = 0, f"ERR:{e}", b""
        facts["game_http_status"] = st_game
        facts["game_sha256_served"] = game_live_hash
        check("game_url_http_200", st_game == 200, st_game)
        check("game_sha256_match", game_live_hash == local_game_hash, {"served": game_live_hash, "local": local_game_hash})

        # ═══════════════ 2) 375×812 메인 컨텍스트 — 로비 ═══════════════
        ctx = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True, accept_downloads=True)
        page = ctx.new_page()
        bag = Bag(); bag.attach(page)
        page.goto(GAME_URL, wait_until="load")
        page.wait_for_timeout(800)

        lobby = js(page, """(() => {
          const txt = document.body.innerText;
          const r = el => { const b = el.getBoundingClientRect(); return {x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.width),h:Math.round(b.height)}; };
          const prev = [...document.querySelectorAll('#swingPreview .sp-item')].map(e => ({t: e.innerText.replace(/\\s+/g,' '), cv: !!e.querySelector('canvas'), nw: e.querySelector('canvas').width, nh: e.querySelector('canvas').height}));
          return {
            title: document.title,
            rule: document.querySelector('.rule-one') ? document.querySelector('.rule-one').innerText.trim() : '',
            adsense: !!document.querySelector('script[src*="adsbygoogle.js"]'),
            privacy: !!document.querySelector('a[href*="privacy.html"]'),
            adMode: document.body.getAttribute('data-ad-mode'),
            startBtn: r(document.getElementById('startBtn')),
            startText: document.getElementById('startBtn').innerText,
            bestBoard: !!document.getElementById('bestBoard'), bestEmptyHidden: document.getElementById('bestEmpty').hidden,
            gameHidden: document.getElementById('gameView').hidden, resultHidden: document.getElementById('resultView').hidden,
            scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
            bad: ['잭팟','환전','도박','현금 보상','티켓이 부족'].filter(t => txt.includes(t)),
            req: ['무료 오락용','유료 결제 없음','현금/상품/경품 없음','개인정보 직접 수집 없음'].filter(t => !txt.includes(t)),
            hasUnlimited: txt.includes('100% 무제한') || txt.includes('무제한 플레이'),
            hasRule: txt.includes('난이도 곡선') && txt.includes('역순 라운드') && txt.includes('동일 타일 3연속 금지') && txt.includes('보기왕 등급 5단계') && txt.includes('Math.max'),
            preview: prev,
            muteBtn: r(document.getElementById('muteBtn')),
            previewImgs: document.querySelectorAll('#swingPreview canvas').length,
            logoLine: document.querySelector('.rule-one').textContent
          };
        })()""")
        facts["lobby"] = lobby
        check("lobby_title_has_game_name", "보기왕 스윙 순서 기억" in lobby["title"], lobby["title"])
        check("lobby_rule_one_line_exact", lobby["rule"] == RULE_ONE, lobby["rule"])
        check("lobby_adsense_head", lobby["adsense"], None)
        check("lobby_privacy_link", lobby["privacy"], None)
        check("lobby_ad_mode_own", lobby["adMode"] == "own", lobby["adMode"])
        check("lobby_start_btn_big", lobby["startBtn"]["h"] >= 56 and "시작" in lobby["startText"], lobby["startBtn"])
        check("lobby_best_board_empty", lobby["bestBoard"] and lobby["bestEmptyHidden"] is False, None)
        check("lobby_copy_no_bad", len(lobby["bad"]) == 0, lobby["bad"])
        check("lobby_copy_required", len(lobby["req"]) == 0, lobby["req"])
        check("lobby_unlimited_copy", lobby["hasUnlimited"], None)
        check("lobby_rules_listed", lobby["hasRule"], None)
        check("lobby_swing_preview_4poses", lobby["previewImgs"] == 4 and all(x["cv"] and x["t"].startswith(n) for x, n in zip(lobby["preview"], ["백스윙", "다운스윙", "임팩트", "피니시"])), lobby["preview"])
        check("lobby_375_no_hscroll", lobby["scrollW"] <= lobby["innerW"] + 1, [lobby["scrollW"], lobby["innerW"]])
        check("lobby_touch_targets", lobby["muteBtn"]["w"] >= 40 and lobby["muteBtn"]["h"] >= 40, lobby["muteBtn"])
        page.screenshot(path=os.path.join(SHOT_DIR, "sm_lobby_375.png"))

        # ═══════════════ 3) 시작 → 상태 머신 · 상수 ═══════════════
        js(page, D + ".setManual(true)")
        page.click("#startBtn")
        page.wait_for_timeout(60)
        s = snap(page)
        consts = js(page, D + ".constants")
        facts["constants"] = consts
        facts["start"] = {"state": s["state"], "round": s["round"], "steps": s["steps"], "intervalMs": s["intervalMs"], "activeMs": s["activeMs"], "gapMs": s["gapMs"], "banner": s["bannerText"], "dir": s["dirText"], "hud": s["hud"]}
        check("start_playing_round1_intro", s["mode"] == "playing" and s["state"] == "ROUND_INTRO" and s["round"] == 1 and s["gameHidden"] is False and s["lobbyHidden"] is True, s["state"])
        check("start_params_r1", s["steps"] == 3 and s["intervalMs"] == 650 and s["activeMs"] == 423 and s["gapMs"] == 227 and s["isReverse"] is False, facts["start"])
        check("start_sequence_valid", len(s["sequence"]) == 3 and all(0 <= v <= 3 for v in s["sequence"]), s["sequence"])
        check("start_banner_round1", "라운드 1" in s["bannerText"] and "3스텝" in s["bannerText"] and s["bannerHidden"] is False and "normal" in s["bannerClass"], [s["bannerText"], s["bannerClass"]])
        check("start_dir_indicator_normal", s["dirMode"] == "normal" and "정순 순서대로 (1 → 3)" in s["dirText"], s["dirText"])
        check("start_tiles_locked_disabled", all(t["disabled"] for t in s["tiles"]) and all("dim" in t["cls"] for t in s["tiles"]), [t["cls"] for t in s["tiles"]])
        check("start_hud", s["hud"]["round"] == "1R" and s["hud"]["steps"] == "0/3" and s["hud"]["score"] == "0", s["hud"])
        check("constants_spec", consts["DEBOUNCE_MS"] == 80 and consts["INTRO_MS_REVERSE"] == 1100 and consts["WRONG_SHAKE_MS"] == 350 and consts["ANSWER_SHOW_MS"] == 500 and consts["WRONG_FEEDBACK_MS"] == 500 and consts["GAME_KEY"] == "swing_memory" and consts["BOARD_ID"] == "swing_memory" and consts["REC_KEY"] == "pg_records_v1", consts)
        tiles_const = [(t["id"], t["name"], t["color"]) for t in consts["TILES"]]
        freqs = [t["freq"] for t in consts["TILES"]]
        check("tiles_4_spec", tiles_const == [("backswing", "백스윙", "#3B82F6"), ("downswing", "다운스윙", "#F59E0B"), ("impact", "임팩트", "#EF4444"), ("finish", "피니시", "#10B981")] and all(abs(a - b) < 0.1 for a, b in zip(freqs, [261.63, 329.63, 392.0, 523.25])), tiles_const + freqs)
        coach_ok = js(page, """(() => { const T = window.__swingMemoryDebug.constants.TILES.map(t => t.coach);
          return T[0].includes('어깨 턴 끝까지! 힘 빼고 천천히~') && T[1].includes('하체부터 꾹! 채찍처럼 내려온다!') && T[2].includes('딱! 스윗스팟 정타, 눈은 공에 고정!') && T[3].includes('벨트 버클 타깃! 3초 폼 유지~'); })()""")
        check("tiles_coach_copy_spec", coach_ok, None)
        check("tiles_2x2_fixed_order", js(page, "(() => { const c = [...document.querySelectorAll('#tileGrid .tile')].map(t => { const b = t.getBoundingClientRect(); return {id: t.getAttribute('data-id'), x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height)}; }); return c[0].id==='backswing' && c[1].id==='downswing' && c[2].id==='impact' && c[3].id==='finish' && c[0].y === c[1].y && c[2].y === c[3].y && c[0].x === c[2].x && c[1].x === c[3].x && c[0].x < c[1].x && c[0].y < c[2].y; })()"), None)

        # ① ROUND_INTRO 입력 잠금
        b0 = snap(page)["stats"]["lockedBlocked"]
        s = tap(page, 0)
        check("gate1_intro_tap_locked", s["state"] == "ROUND_INTRO" and s["inputIndex"] == 0 and s["stats"]["lockedBlocked"] == b0 + 1, [s["state"], s["stats"]["lockedBlocked"]])
        check("gate1_reject_tile_disabled_and_pe_none", js(page, "(() => { const t = document.querySelector('#tileGrid .tile'); const cs = getComputedStyle(t); return t.disabled === true && cs.pointerEvents === 'none'; })()"), None)

        # 인트로 700ms 경계 → PLAYING_SEQUENCE
        s = adv(page, 690)
        check("intro_700_still_intro_at_690", s["state"] == "ROUND_INTRO", [s["state"], s["clockMs"]])
        s = adv(page, 20)
        check("intro_to_playing_sequence", s["state"] == "PLAYING_SEQUENCE" and s["bannerHidden"] is True, s["state"])
        # 재생 중 입력 잠금 + DOM pointerdown 무시
        b1 = snap(page)["stats"]["lockedBlocked"]
        s = adv(page, 30)   # t=~30 → 첫 스텝 점등
        seq1 = s["sequence"]
        check("playback_first_lit", s["litTile"] == seq1[0] and "lit" in s["tiles"][seq1[0]]["cls"], [s["litTile"], seq1])
        dom_before = js(page, "window.__swingMemoryDebug.snapshot().inputIndex")
        page.locator("#tileGrid .tile").nth(seq1[0]).dispatch_event("pointerdown", {"button": 0, "pointerType": "touch"})
        s2 = snap(page)
        check("gate1_playback_pointerdown_ignored", s2["state"] == "PLAYING_SEQUENCE" and s2["inputIndex"] == 0 and s2["stats"]["lockedBlocked"] == b1 + 1, [s2["state"], s2["stats"]["lockedBlocked"]])
        # 점등 → 소등(gap) 구간 확인
        s = adv(page, 423 - 30 + 15)   # offset ≈ 438 > activeMs 423 → gap
        check("playback_gap_dark", s["state"] == "PLAYING_SEQUENCE" and s["litTile"] == -1, [s["litTile"], s["clockMs"]])
        # 두 번째 스텝 점등 = sequence[1]
        s = adv(page, 650 - 438 + 20)
        check("playback_second_lit", s["litTile"] == seq1[1], [s["litTile"], seq1])
        # 전체 재생 종료 → WAITING_INPUT
        s = adv(page, 3000)
        check("playback_to_waiting", s["state"] == "WAITING_INPUT" and s["expectedSequence"] == seq1 and s["inputIndex"] == 0, [s["state"], s["expectedSequence"], seq1])
        check("waiting_tiles_enabled", all(not t["disabled"] for t in s["tiles"]) and all("dim" not in t["cls"] for t in s["tiles"]), [t["cls"] for t in s["tiles"]])
        page.wait_for_timeout(60)
        page.screenshot(path=os.path.join(SHOT_DIR, "sm_waiting_375.png"))

        # ② pointerdown 단일 바인딩 (click 미반응) + 80ms 디바운스
        s = adv(page, 200)
        t_before = snap(page)["stats"]["taps"]
        page.locator("#tileGrid .tile").nth(seq1[0]).dispatch_event("click")
        s = snap(page)
        check("gate2_click_not_bound", s["stats"]["taps"] == t_before and s["inputIndex"] == 0 and s["state"] == "WAITING_INPUT", [s["stats"]["taps"], s["inputIndex"]])
        page.locator("#tileGrid .tile").nth(seq1[0]).dispatch_event("pointerdown", {"button": 0, "pointerType": "touch"})
        s = snap(page)
        check("gate2_pointerdown_single_tap", s["stats"]["taps"] == t_before + 1 and s["inputIndex"] == 1 and s["state"] == "WAITING_INPUT", [s["stats"]["taps"], s["inputIndex"], s["state"]])
        # 같은 시각(0ms 경과) 재탭 → 디바운스 차단
        db0 = s["stats"]["debounceBlocked"]
        s = tap(page, seq1[1])
        check("gate2_debounce_blocks_0ms", s["stats"]["debounceBlocked"] == db0 + 1 and s["inputIndex"] == 1, [s["stats"]["debounceBlocked"], s["inputIndex"]])
        s = adv(page, 79)
        s = tap(page, seq1[1])
        check("gate2_debounce_blocks_79ms", s["stats"]["debounceBlocked"] == db0 + 2 and s["inputIndex"] == 1, [s["stats"]["debounceBlocked"], s["inputIndex"]])
        s = adv(page, 2)   # 81ms
        s = tap(page, seq1[1])
        check("gate2_debounce_allows_81ms", s["inputIndex"] == 2 and s["state"] == "WAITING_INPUT", [s["inputIndex"], s["state"]])
        # 마지막 정답 → 동기 ROUND_CLEAR, 잔여 연타 무시
        s = adv(page, 100)
        s = tap(page, seq1[2])
        check("round_clear_sync_on_last_input", s["state"] == "ROUND_CLEAR" and s["clearedRounds"] == 1 and s["currentRoundCorrectSteps"] == 0 and s["runScore"] == 100, [s["state"], s["clearedRounds"], s["runScore"]])
        lb0 = s["stats"]["lockedBlocked"]
        s = tap(page, seq1[2])
        check("round_clear_extra_tap_ignored", s["state"] == "ROUND_CLEAR" and s["clearedRounds"] == 1 and s["stats"]["lockedBlocked"] == lb0 + 1, [s["state"], s["clearedRounds"]])
        check("round_clear_banner", "클리어" in s["bannerText"] and "clear" in s["bannerClass"] and s["bannerHidden"] is False, [s["bannerText"], s["bannerClass"]])
        page.wait_for_timeout(40)
        page.screenshot(path=os.path.join(SHOT_DIR, "sm_round_clear_375.png"))
        # ROUND_CLEAR 700ms → 다음 라운드 ROUND_INTRO (2R: 4스텝·605ms·393/212)
        s = adv(page, 690)
        check("clear_700_still_clear_at_690", s["state"] == "ROUND_CLEAR" and s["round"] == 1, [s["state"], s["round"]])
        s = adv(page, 20)
        check("clear_to_round2_intro", s["state"] == "ROUND_INTRO" and s["round"] == 2 and s["steps"] == 4 and s["intervalMs"] == 605 and s["activeMs"] == 393 and s["gapMs"] == 212 and s["isReverse"] is False, [s["state"], s["round"], s["steps"], s["intervalMs"], s["activeMs"], s["gapMs"]])
        check("round2_sequence_no_3run", js(page, D + ".validSequence(" + json.dumps(s["sequence"]) + ")"), s["sequence"])

        # ═══════════════ 4) 난이도 곡선 표 (1R~10R) + 시퀀스 규칙 ═══════════════
        table = js(page, """(() => { const D = window.__swingMemoryDebug; const out = [];
          for (let R = 1; R <= 10; R++) { const p = D.forceRoundParams(R); out.push([R, p.steps, p.intervalMs, p.activeMs, p.gapMs, p.reverse]); }
          return out; })()""")
        facts["spec_table"] = table
        check("difficulty_table_1_to_10_matches_spec", [tuple(r) for r in table] == SPEC_TABLE, table)
        far = js(page, "(() => { const D = window.__swingMemoryDebug; return [D.forceRoundParams(20), D.forceRoundParams(11), D.forceRoundParams(14)]; })()")
        facts["spec_table_far"] = far
        check("difficulty_floor_far_rounds", all(p["intervalMs"] == 280 and p["activeMs"] == 180 and p["gapMs"] == 100 and p["gapMs"] >= 100 for p in far) and [p["reverse"] for p in far] == [True, True, True], [(p["round"], p["intervalMs"], p["activeMs"], p["gapMs"], p["reverse"]) for p in far])
        check("reverse_round_pattern", js(page, "(() => { const D = window.__swingMemoryDebug; const r = []; for (let R=1; R<=20; R++) if (D.isReverseRound(R)) r.push(R); return r; })()") == [5, 8, 11, 14, 17, 20], None)
        check("gap_min_100_all_rounds", js(page, "(() => { const D = window.__swingMemoryDebug; for (let R=1; R<=60; R++) if (D.gapFor(R) < 100) return false; return true; })()"), None)
        seqaudit = js(page, """(() => { const D = window.__swingMemoryDebug; let n = 0, bad = 0, lenBad = 0, samples = [];
          for (let R = 1; R <= 12; R++) { for (let k = 0; k < 120; k++) { const s = D.genSequence(R); n++;
              if (!D.validSequence(s)) bad++;
              if (s.length !== D.stepsFor(R)) lenBad++;
              if (R === 1 && k < 3) samples.push(s.join(''));
              for (let i = 2; i < s.length; i++) if (s[i] === s[i-1] && s[i-1] === s[i-2]) bad++;
            } }
          const distinct = new Set(); for (let k = 0; k < 40; k++) distinct.add(D.genSequence(4).join(''));
          return {n, bad, lenBad, distinct: distinct.size, samples}; })()""")
        facts["sequence_audit"] = seqaudit
        check("sequence_random_valid_no_3run", seqaudit["bad"] == 0 and seqaudit["lenBad"] == 0 and seqaudit["n"] == 1440 and seqaudit["distinct"] >= 15, seqaudit)

        # ═══════════════ 5) 역순 라운드 (5R) ═══════════════
        SEQ5 = [0, 1, 2, 3, 2, 0, 3]
        s = js(page, f"{D}.jumpToRound(5, {json.dumps(SEQ5)})")
        facts["r5_intro"] = {"state": s["state"], "isReverse": s["isReverse"], "introMs": s["introMs"], "banner": s["bannerText"], "bannerClass": s["bannerClass"], "dir": s["dirText"], "dirMode": s["dirMode"], "hud": s["hud"], "steps": s["steps"], "intervalMs": s["intervalMs"], "activeMs": s["activeMs"], "gapMs": s["gapMs"]}
        check("r5_reverse_params", s["isReverse"] is True and s["introMs"] == 1100 and s["steps"] == 7 and s["intervalMs"] == 470 and s["activeMs"] == 306 and s["gapMs"] == 164, facts["r5_intro"])
        check("r5_reverse_banner_1100", "역순 라운드" in s["bannerText"] and "반대 순서" in s["bannerText"] and "reverse" in s["bannerClass"] and s["bannerHidden"] is False, [s["bannerText"], s["bannerClass"]])
        check("r5_reverse_dir_indicator", s["dirMode"] == "reverse" and "역순" in s["dirText"] and "(7 → 1)" in s["dirText"], s["dirText"])
        check("r5_hud_round_rev", s["hud"]["round"] == "5R" and s["hud"]["steps"] == "0/7", s["hud"])
        page.wait_for_timeout(60)
        page.screenshot(path=os.path.join(SHOT_DIR, "sm_reverse_intro_375.png"))
        s = adv(page, 1090)
        check("r5_still_intro_at_1090", s["state"] == "ROUND_INTRO", [s["state"], s["stateElapsed"]])
        s = adv(page, 20)
        check("r5_play_after_1100", s["state"] == "PLAYING_SEQUENCE", s["state"])
        # 재생 중 lit은 원래 sequence 순서
        s = adv(page, 30)
        check("r5_playback_uses_original_sequence", s["litTile"] == SEQ5[0], [s["litTile"], SEQ5])
        page.wait_for_timeout(40)
        page.screenshot(path=os.path.join(SHOT_DIR, "sm_reverse_play_375.png"))
        total5 = (7 - 1) * 470 + 306
        s = adv(page, total5 + 30 - 30 + 50)
        s = adv(page, 400)
        check("r5_waiting_input", s["state"] == "WAITING_INPUT", s["state"])
        check("gate3_expected_sequence_reversed", s["expectedSequence"] == list(reversed(SEQ5)) and s["sequence"] == SEQ5 and s["expectedSequence"] is not None, [s["expectedSequence"], SEQ5])
        # 역순인데 정순 첫 값(0)을 누르면 오답이어야 함 → correctTile = 3
        s = adv(page, 100)
        s = tap(page, SEQ5[0])
        check("gate3_reverse_direction_wrong_on_forward", s["state"] == "GAME_OVER" and s["inputIndex"] == 0 and s["correctTile"] == SEQ5[-1] and s["wrongTile"] == SEQ5[0], [s["state"], s["inputIndex"], s["correctTile"], s["wrongTile"]])
        # 다시 WAITING까지 가서 역순 정답 3개 맞추기
        s = js(page, f"{D}.jumpToRound(8, {json.dumps([1,2,3,0,1,2,3,0,1,2])})")
        s = to_waiting(page)
        check("r8_reverse_expected", s["isReverse"] is True and s["steps"] == 10 and s["intervalMs"] == 335 and s["activeMs"] == 218 and s["gapMs"] == 117 and s["expectedSequence"] == [2, 1, 0, 3, 2, 1, 0, 3, 2, 1], [s["expectedSequence"], s["intervalMs"]])
        s = play_correct(page, 4)
        check("r8_reverse_correct_partial", s["state"] == "WAITING_INPUT" and s["inputIndex"] == 4 and s["currentRoundCorrectSteps"] == 4 and s["runScore"] == 704, [s["state"], s["inputIndex"], s["runScore"]])
        page.wait_for_timeout(40)
        page.screenshot(path=os.path.join(SHOT_DIR, "sm_reverse_waiting_375.png"))
        check("r8_reverse_clears_to_round9", play_correct(page, 6)["state"] == "ROUND_CLEAR" and snap(page)["clearedRounds"] == 8, snap(page)["clearedRounds"])
        s = adv(page, 720)
        check("r9_normal_again", s["round"] == 9 and s["isReverse"] is False and s["introMs"] == 700 and s["dirMode"] == "normal" and s["steps"] == 11 and s["intervalMs"] == 290 and s["activeMs"] == 189 and s["gapMs"] == 101, [s["round"], s["isReverse"], s["intervalMs"], s["activeMs"], s["gapMs"]])

        # ═══════════════ 6) 실제 진행 체인: 1R→5R(역순)→6R 4스텝 오답 → 오답 즉시 종료 + 정답 표시 + 결과 ═══════════════
        js(page, D + ".startGame()")
        chain_rev5 = None
        for R in range(1, 6):
            s0 = snap(page)
            if R == 5:
                chain_rev5 = {"round": s0["round"], "isReverse": s0["isReverse"], "introMs": s0["introMs"], "dirMode": s0["dirMode"], "banner": s0["bannerText"], "steps": s0["steps"], "intervalMs": s0["intervalMs"]}
            s = to_waiting(page)
            if R == 5:
                chain_rev5["expected"] = s["expectedSequence"][:]
                chain_rev5["sequence"] = s["sequence"][:]
            play_correct(page)
            if R < 5:
                adv(page, 720)
        facts["chain_rev5"] = chain_rev5
        check("chain_r5_reverse_reached_and_clearable", chain_rev5 and chain_rev5["round"] == 5 and chain_rev5["isReverse"] is True and chain_rev5["introMs"] == 1100 and chain_rev5["dirMode"] == "reverse" and chain_rev5["expected"] == list(reversed(chain_rev5["sequence"])) and len(chain_rev5["sequence"]) == 7, chain_rev5)
        s = adv(page, 720)
        check("chain_round6_intro_after_reverse_clear", s["round"] == 6 and s["state"] == "ROUND_INTRO" and s["isReverse"] is False and s["clearedRounds"] == 5 and s["totalCorrectSteps"] == 25, [s["round"], s["state"], s["clearedRounds"], s["totalCorrectSteps"]])
        s = to_waiting(page)
        # 4스텝 맞히고 (clearedRounds=5 → 500) 5번째에서 오답 → runScore = 500 + 4 = 504 (명세 예시)
        s, wrong, want = fail_after(page, 4)
        facts["wrong_gate"] = {"state": s["state"], "wrongTile": s["wrongTile"], "correctTile": s["correctTile"], "cleared": s["clearedRounds"], "steps": s["currentRoundCorrectSteps"], "runScore": s["runScore"], "total": s["totalCorrectSteps"]}
        check("wrong_immediate_game_over", s["state"] == "GAME_OVER" and s["mode"] == "playing" and s["wrongTile"] == wrong and s["correctTile"] == want, facts["wrong_gate"])
        check("wrong_runscore_spec_example_504", s["clearedRounds"] == 5 and s["currentRoundCorrectSteps"] == 4 and s["runScore"] == 504, facts["wrong_gate"])
        check("wrong_tile_class_and_css_shake_035", "wrong" in s["tiles"][wrong]["cls"] and "answer" in s["tiles"][want]["cls"] and js(page, "!!(document.querySelector('#tileGrid .tile.wrong'))"), [s["tiles"][wrong]["cls"], s["tiles"][want]["cls"]])
        css_txt = js(page, "[...document.querySelectorAll('style')].map(s=>s.textContent).join('\\n')")
        check("css_wrong_shake_350ms_answer_pulse_500ms", "tileShake .35s" in css_txt and "answerPulse .5s" in css_txt, None)
        page.wait_for_timeout(60)
        page.screenshot(path=os.path.join(SHOT_DIR, "sm_wrong_375.png"))
        # GAME_OVER 중 입력 잠금 (즉시 종료)
        lb = s["stats"]["lockedBlocked"]
        s2 = tap(page, want)
        check("gate1_gameover_tap_locked", s2["state"] == "GAME_OVER" and s2["inputIndex"] == 4 and s2["stats"]["lockedBlocked"] == lb + 1, [s2["state"], s2["inputIndex"]])
        s = adv(page, 480)
        check("gameover_feedback_still_playing_at_480", s["mode"] == "playing" and s["resultHidden"] is True, [s["mode"], s["resultHidden"]])
        s = adv(page, 40)
        res = s["result"]
        facts["result1"] = res
        check("result_view_after_500ms", s["mode"] == "over" and s["resultHidden"] is False and s["gameHidden"] is True, s["mode"])
        check("result_fields_spec", res and res["score"] == 504 and res["clearedRounds"] == 5 and res["reachedRound"] == 6 and res["currentRoundCorrectSteps"] == 4 and res["totalCorrectSteps"] == 29 and res["bestRound"] == 5 and res["bestScore"] == 504 and res["grade"] == "역순 돌파 골퍼" and res["gradeEmoji"] == "🏆" and res["newBest"] is True, res)
        check("result_total_steps_sum", res["totalCorrectSteps"] == (3 + 4 + 5 + 6 + 7) + 4, res["totalCorrectSteps"])
        check("result_grade_line", "역순까지 꿰뚫다니" in res["gradeLine"], res["gradeLine"])
        check("result_new_best_ribbon", js(page, "document.getElementById('bestRibbon').hidden") is False and "NEW BEST!" in js(page, "document.getElementById('bestRibbon').textContent"), js(page, "document.getElementById('bestRibbon').textContent"))
        check("result_ui_fields", js(page, "({g: document.getElementById('resGrade').textContent, s: document.getElementById('resScore').innerText, r: document.getElementById('resReached').textContent, c: document.getElementById('resCleared').textContent, st: document.getElementById('resSteps').textContent, b: document.getElementById('resBestRound').textContent})") == {"g": "🏆 역순 돌파 골퍼", "s": "504점", "r": "6R", "c": "5", "st": "29", "b": "5R"}, js(page, "document.getElementById('resScore').innerText"))
        check("result_best_highlight_class", js(page, "document.getElementById('resBestRound').parentElement.classList.contains('hl')"), None)

        # 결과 카드
        card_info = js(page, """(() => { const c = document.getElementById('resultCanvas'); const u = window.__swingMemoryDebug.resultCardDataURL();
          return {w: c.width, h: c.height, len: u.length, url: u.slice(0, 22)}; })()""")
        url_card = js(page, D + ".resultCardDataURL()")
        png_bytes = base64.b64decode(url_card.split(",", 1)[1])
        sz = png_size(png_bytes)
        card_path = os.path.join(SHOT_DIR, "sm_result_card_1080x1350.png")
        with open(card_path, "wb") as f:
            f.write(png_bytes)
        facts["result_card"] = {"canvas": [card_info["w"], card_info["h"]], "png": sz, "bytes": len(png_bytes), "path": card_path}
        check("result_card_1080x1350", card_info["w"] == 1080 and card_info["h"] == 1350 and sz == (1080, 1350) and len(png_bytes) > 40000, facts["result_card"])
        # PNG에 여러 색이 있는지(빈 카드 아님) 간단 확인
        im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
        colors = im.resize((54, 68)).getcolors(maxcolors=10000)
        facts["result_card"]["colors"] = len(colors)
        check("result_card_has_content", len(colors) > 300, len(colors))
        page.wait_for_timeout(80)
        page.screenshot(path=os.path.join(SHOT_DIR, "sm_result_375.png"), full_page=True)
        # 저장 다운로드
        saved = {}
        try:
            with page.expect_download(timeout=6000) as dl:
                page.click("#saveCardBtn")
            dpath = os.path.join(SHOT_DIR, "sm_result_card_download.png")
            dl.value.save_as(dpath)
            db = open(dpath, "rb").read()
            saved = {"filename": dl.value.suggested_filename, "bytes": len(db), "png": png_size(db)}
        except Exception as e:
            saved = {"err": str(e)}
        facts["card_download"] = saved
        check("card_download_png", saved.get("bytes", 0) > 40000 and saved.get("png") == (1080, 1350) and "swing-memory" in saved.get("filename", ""), saved)

        # ═══════════════ 7) 기록 Math.max 병합 (게이트 ④) ═══════════════
        rec1 = js(page, "(() => { try { return JSON.parse(localStorage.getItem('pg_records_v1')).games.swing_memory; } catch(e){ return null; } })()")
        facts["record1"] = rec1
        check("record_localstorage_shape", rec1 and rec1["bestRound"] == 5 and rec1["bestScore"] == 504 and rec1["bestCorrectSteps"] == 29 and rec1["plays"] == 1 and rec1["lastScore"] == 504 and rec1["lastRound"] == 6 and rec1["grade"] == "역순 돌파 골퍼" and bool(rec1.get("lastPlayedAt")), rec1)
        # 다시 하기 → 1라운드에서 1스텝 맞히고 오답(낮은 기록) → 기존 최고 유지 + plays 증가
        page.click("#rematchBtn")
        page.wait_for_timeout(80)
        s = snap(page)
        check("rematch_starts_round1", s["mode"] == "playing" and s["round"] == 1 and s["state"] == "ROUND_INTRO" and s["clearedRounds"] == 0 and s["totalCorrectSteps"] == 0 and s["runScore"] == 0, [s["mode"], s["round"], s["state"]])
        s = to_waiting(page)
        s, wrong2, want2 = fail_after(page, 1)
        s = adv(page, 520)
        res2 = s["result"]
        rec2 = js(page, "(() => { try { return JSON.parse(localStorage.getItem('pg_records_v1')).games.swing_memory; } catch(e){ return null; } })()")
        facts["result2"] = res2; facts["record2"] = rec2
        check("second_run_low_score", res2 and res2["score"] == 1 and res2["clearedRounds"] == 0 and res2["reachedRound"] == 1 and res2["newBest"] is False and res2["bestRound"] == 5 and res2["bestScore"] == 504, res2)
        check("second_run_no_ribbon", js(page, "document.getElementById('bestRibbon').hidden") is True, None)
        check("gate4_record_mathmax_keeps_best", rec2 and rec2["bestRound"] == 5 and rec2["bestScore"] == 504 and rec2["bestCorrectSteps"] == 29 and rec2["plays"] == 2 and rec2["lastScore"] == 1 and rec2["lastRound"] == 1, rec2)
        check("gate4_hud_best_shows_record", snap(page)["result"]["bestRound"] == 5, None)
        # 0점 실패도 최고기록을 덮지 않음 (resetRecords 후 0점 1판 → best 0, plays 1)
        js(page, D + ".resetRecords()")
        js(page, D + ".setManual(true)")
        js(page, D + ".startGame()")
        s = to_waiting(page)
        s, _, _ = fail_after(page, 0)
        s = adv(page, 520)
        rec0 = js(page, "(() => { try { return JSON.parse(localStorage.getItem('pg_records_v1')).games.swing_memory; } catch(e){ return null; } })()")
        facts["record_zero"] = rec0
        check("zero_run_record_safe", rec0 and rec0["bestRound"] == 0 and rec0["bestScore"] == 0 and rec0["plays"] == 1 and rec0["lastScore"] == 0 and rec0["grade"] == "워밍업 단계", rec0)
        # 그 뒤 낮은/높은 기록 병합 검증용 기록 시드: bestRound 6 / bestScore 612 / bestCorrectSteps 33 → 2R에서 4스텝 맞히고 오답(104점) → 최고 유지
        js(page, """(() => { const all = JSON.parse(localStorage.getItem('pg_records_v1') || '{}'); all.games = all.games || {};
          all.games.swing_memory = {bestRound:6, bestScore:612, bestCorrectSteps:33, plays:3, lastPlayedAt:new Date().toISOString(), lastRound:7, lastCleared:5, lastScore:512, lastCorrectSteps:20, grade:'역순 돌파 골퍼', bestDate:new Date().toISOString(), updatedAt:new Date().toISOString()};
          localStorage.setItem('pg_records_v1', JSON.stringify(all)); })()""")
        js(page, D + ".startGame()")
        s = to_waiting(page)
        s = play_correct(page)   # R1 clear → R2
        s = adv(page, 720)
        s = to_waiting(page)
        s, _, _ = fail_after(page, 3)
        s = adv(page, 520)
        rec3 = js(page, "(() => { try { return JSON.parse(localStorage.getItem('pg_records_v1')).games.swing_memory; } catch(e){ return null; } })()")
        res3 = s["result"]
        facts["record3"] = rec3; facts["result3"] = res3
        check("merge_lower_score_not_overwrite", res3["score"] == 103 and rec3["bestScore"] == 612 and rec3["bestRound"] == 6 and rec3["bestCorrectSteps"] == 33 and rec3["plays"] == 4 and rec3["lastScore"] == 103 and res3["newBest"] is False, [res3["score"], rec3])
        check("result_shows_my_best_round_highlight", s["result"]["bestRound"] == 6 and js(page, "document.getElementById('resBestRound').textContent") == "6R", js(page, "document.getElementById('resBestRound').textContent"))

        # 등급 5단계 경계
        gm = js(page, "(() => { const D = window.__swingMemoryDebug; const out = []; for (let n of [0,1,2,3,4,5,7,8,9,10,14]) { const g = D.gradeFor(n); out.push([n, g.tier, g.emoji, g.name]); } return out; })()")
        facts["grades"] = gm
        check("grades_5_tiers_boundaries", [tuple(x) for x in gm] == SPEC_GRADES, gm)
        lines_ok = js(page, """(() => { const D = window.__swingMemoryDebug; return D.gradeFor(0).line.includes('백스윙부터 다시') && D.gradeFor(3).line.includes('스윙 리듬이 슬슬') && D.gradeFor(5).line.includes('역순까지 꿰뚫다니') && D.gradeFor(8).line.includes('거의 투어 프로') && D.gradeFor(10).line.includes('오늘 라운딩 주인공'); })()""")
        check("grade_lines_spec", lines_ok, None)

        # ═══════════════ 8) Auth 보드 · rules ═══════════════
        auth_info = js(page, """(() => { const A = window.PlaygroundAuth; return {board: !!(A && A.BOARDS && A.BOARDS.swing_memory), label: A.BOARDS.swing_memory && A.BOARDS.swing_memory.label, game: A.BOARDS.swing_memory && A.BOARDS.swing_memory.game, kind: A.BOARDS.swing_memory && A.BOARDS.swing_memory.kind, ver: A.VERSION}; })()""")
        facts["auth_board"] = auth_info
        check("auth_board_registered", auth_info["board"] is True and auth_info["label"] == "보기왕 스윙 순서 기억 · 최고 점수" and auth_info["game"] == "swing_memory" and auth_info["kind"] == "score" and auth_info["ver"] == "1.1.0", auth_info)
        auth_src = ""
        rules_src = ""
        try:
            if BASE_URL:
                _, auth_src_b = http_get(BASE + "assets/playground-auth.js"); auth_src = auth_src_b.decode("utf-8", "ignore")
                _, rules_b = http_get(BASE + "tools/firestore.rules"); rules_src = rules_b.decode("utf-8", "ignore")
            else:
                auth_src = open(os.path.join(REPO_ROOT, "playground", "assets", "playground-auth.js"), encoding="utf-8").read()
                rules_src = open(os.path.join(REPO_ROOT, "playground", "tools", "firestore.rules"), encoding="utf-8").read()
        except Exception as e:
            facts["auth_fetch_err"] = str(e)
        check("auth_mathmax_merge_branch", "gameKey === 'swing_memory'" in auth_src and "submitToBoard('swing_memory', smpayload)" in auth_src and "Math.max(smbr, Math.floor(Number(sd.best_round) || 0))" in auth_src and "localPayloadFor('score', 'all'" in auth_src, None)
        check("auth_leaderboard_format", "b.game === 'swing_memory'" in auth_src, None)
        check("rules_has_swing_memory_board", "b == 'swing_memory'" in rules_src and "isScoreBoard" in rules_src and "swing_memory" in rules_src.split("isScoreBoard")[1].split("isLadderBoard")[0], None)
        facts["rules_sha256_local"] = hashlib.sha256(rules_src.encode("utf-8")).hexdigest()
        check("rules_other_boards_intact", "b == 'bungeoppang_flip'" in rules_src and "b == 'neon_ladder'" in rules_src, None)

        check("main_375_console_errors_0", len(bag.console_errors) == 0, bag.console_errors[:5])
        check("main_375_page_errors_0", len(bag.page_errors) == 0, bag.page_errors[:5])
        check("main_375_same_origin_4xx_0", len(bag.bad_responses) == 0, bag.bad_responses[:5])
        ctx.close()

        # ═══════════════ 9) 375×667 원스크린 (스크롤 0 · 겹침 0 · 터치 ≥44px) ═══════════════
        ctx2 = browser.new_context(viewport={"width": 375, "height": 667}, has_touch=True)
        p2 = ctx2.new_page(); bag2 = Bag(); bag2.attach(p2)
        p2.goto(GAME_URL, wait_until="load")
        p2.wait_for_timeout(600)
        js(p2, D + ".setManual(true)")
        js(p2, D + ".startGame()")
        s = to_waiting(p2)
        js(p2, f"{D}.advance(150)")
        js(p2, f"{D}.tapTile({s['expectedSequence'][0]})")
        js(p2, f"{D}.advance(120)")
        p2.wait_for_timeout(80)
        p2.screenshot(path=os.path.join(SHOT_DIR, "sm_play_375x667.png"))
        lay = js(p2, """(() => {
          const R = el => { const b = el.getBoundingClientRect(); return {x:b.x, y:b.y, w:b.width, h:b.height, r:b.right, b:b.bottom}; };
          const overlap = (a, b) => !(a.r <= b.x + 0.5 || b.r <= a.x + 0.5 || a.b <= b.y + 0.5 || b.b <= a.y + 0.5);
          const tiles = [...document.querySelectorAll('.tile')].map(R);
          const hud = R(document.querySelector('.hud')), dir = R(document.getElementById('dirBar')), grid = R(document.getElementById('tileGrid'));
          const exit = R(document.getElementById('exitBtn'));
          const badge = [...document.querySelectorAll('.tile-badge')].map(e => ({sw: e.scrollWidth, cw: e.clientWidth, t: e.textContent}));
          const tileOverlap = [];
          for (let i=0;i<tiles.length;i++) for (let j=i+1;j<tiles.length;j++) if (overlap(tiles[i], tiles[j])) tileOverlap.push([i,j]);
          const inView = el => el.x >= -0.5 && el.y >= -0.5 && el.r <= window.innerWidth + 0.5 && el.b <= window.innerHeight + 0.5;
          return { vw: window.innerWidth, vh: window.innerHeight, scrollW: document.documentElement.scrollWidth, scrollH: document.documentElement.scrollHeight,
            hud, dir, grid, exit: {w: Math.round(exit.w), h: Math.round(exit.h), inView: inView(exit)},
            tiles: tiles.map(t => ({w: Math.round(t.w), h: Math.round(t.h), inView: inView(t)})),
            tileOverlap, overlapHudDir: overlap(hud, dir), overlapDirGrid: overlap(dir, grid),
            rowGaps: {hud_dir: dir.y - hud.b, dir_grid: grid.y - dir.b, grid_bottom: window.innerHeight - grid.b},
            badgeClip: badge.filter(b => b.sw > b.cw + 1), dirClip: (() => { const e = document.getElementById('dirBar'); return e.scrollWidth > e.clientWidth + 1; })() };
        })()""")
        facts["layout_375x667"] = lay
        check("onepage_375x667_no_scroll", lay["scrollW"] <= lay["vw"] + 1 and lay["scrollH"] <= lay["vh"] + 1, [lay["scrollW"], lay["scrollH"], lay["vw"], lay["vh"]])
        check("onepage_375x667_tiles_big_inview", all(t["inView"] and t["w"] >= 150 and t["h"] >= 150 for t in lay["tiles"]), lay["tiles"])
        check("onepage_375x667_exit_btn_44", lay["exit"]["inView"] and lay["exit"]["w"] >= 44 and lay["exit"]["h"] >= 44, lay["exit"])
        check("onepage_375x667_no_overlap", len(lay["tileOverlap"]) == 0 and not lay["overlapHudDir"] and not lay["overlapDirGrid"], [lay["tileOverlap"], lay["overlapHudDir"], lay["overlapDirGrid"]])
        check("onepage_375x667_rows_ordered", all(v >= -0.5 for v in lay["rowGaps"].values()), lay["rowGaps"])
        check("onepage_375x667_no_text_clip", len(lay["badgeClip"]) == 0 and lay["dirClip"] is False, [lay["badgeClip"], lay["dirClip"]])
        check("onepage_375x667_errors_0", len(bag2.console_errors) == 0 and len(bag2.page_errors) == 0, [bag2.console_errors[:3], bag2.page_errors[:3]])
        # 로비 375×667 가로 스크롤 0
        js(p2, D + ".toLobby()")
        p2.wait_for_timeout(60)
        check("lobby_375x667_no_hscroll", js(p2, "document.documentElement.scrollWidth <= window.innerWidth + 1"), js(p2, "document.documentElement.scrollWidth"))
        ctx2.close()

        # ═══════════════ 10) 1280×720 데스크톱 ═══════════════
        ctx3 = browser.new_context(viewport={"width": 1280, "height": 720})
        p3 = ctx3.new_page(); bag3 = Bag(); bag3.attach(p3)
        p3.goto(GAME_URL, wait_until="load")
        p3.wait_for_timeout(600)
        p3.screenshot(path=os.path.join(SHOT_DIR, "sm_lobby_1280.png"))
        js(p3, D + ".setManual(true)")
        p3.click("#startBtn")
        p3.wait_for_timeout(80)
        s = to_waiting(p3)
        js(p3, f"{D}.jumpToRound(5, [0,1,2,3,2,0,3])")
        js(p3, f"{D}.advance(1110)")
        js(p3, f"{D}.advance(40)")
        p3.wait_for_timeout(80)
        p3.screenshot(path=os.path.join(SHOT_DIR, "sm_play_1280x720.png"))
        lay3 = js(p3, """(() => {
          const grid = document.getElementById('tileGrid');
          const cols = getComputedStyle(grid).gridTemplateColumns.split(' ').filter(Boolean).length;
          const rows = getComputedStyle(grid).gridTemplateRows.split(' ').filter(Boolean).length;
          return {cols, rows, scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth, scrollH: document.documentElement.scrollHeight, innerH: window.innerHeight,
                  tiles: [...document.querySelectorAll('.tile')].map(m => { const b = m.getBoundingClientRect(); return {w: Math.round(b.width), h: Math.round(b.height), inView: b.top >= -0.5 && b.bottom <= window.innerHeight + 0.5, r: b.right <= window.innerWidth + 0.5}; })};
        })()""")
        facts["layout_1280x720"] = lay3
        check("desktop_1280_2x2_grid", lay3["cols"] == 2 and lay3["rows"] == 2 and all(m["inView"] and m["r"] and m["w"] >= 200 and m["h"] >= 200 for m in lay3["tiles"]), lay3["tiles"])
        check("desktop_1280_no_scroll", lay3["scrollW"] <= lay3["innerW"] + 1 and lay3["scrollH"] <= lay3["innerH"] + 1, [lay3["scrollW"], lay3["innerW"], lay3["scrollH"], lay3["innerH"]])
        check("desktop_1280_errors_0", len(bag3.console_errors) == 0 and len(bag3.page_errors) == 0, [bag3.console_errors[:3], bag3.page_errors[:3]])
        ctx3.close()

        # ═══════════════ 11) GA4 이벤트 (module_enter · sm_start · sm_round_clear · sm_finish · sm_card_save) ═══════════════
        ctx4 = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True, accept_downloads=True)
        ctx4.add_init_script("try{sessionStorage.setItem('pg_pending_module_enter', JSON.stringify({module:'swing_memory', source:'hub', t:Date.now()}));}catch(e){}")
        p4 = ctx4.new_page(); bag4 = Bag(); bag4.attach(p4)
        p4.goto(GAME_URL, wait_until="load")
        p4.wait_for_timeout(600)
        js(p4, D + ".setManual(true)")
        js(p4, D + ".startGame()")
        s = to_waiting(p4)
        s = play_correct(p4)          # 1R clear → sm_round_clear
        s = adv(p4, 720)
        s = to_waiting(p4)
        s, _, _ = fail_after(p4, 2)   # 2R에서 2스텝 맞히고 오답 → score 102
        s = adv(p4, 520)
        res4 = s["result"]
        p4.wait_for_timeout(120)
        try:
            with p4.expect_download(timeout=6000) as dl4:
                p4.click("#saveCardBtn")
            dl4.value.save_as(os.path.join(SHOT_DIR, "ga_card_save_download.png"))
        except Exception as e:
            facts["ga_save_dl"] = str(e)
        p4.wait_for_timeout(150)
        try:
            with p4.expect_download(timeout=5000) as dl5:
                p4.click("#shareBtn")
            dl5.value.save_as(os.path.join(SHOT_DIR, "ga_share_download.png"))
        except Exception as e:
            facts["ga_share_dl"] = str(e)
        p4.wait_for_timeout(250)
        dl_events = js(p4, "(window.dataLayer||[]).filter(a=>a&&a[0]==='event').map(a=>({name:a[1], params:a[2]||{}}))")
        net_events = [n for n in bag4.batches if n]
        names = sorted(set([e["name"] for e in dl_events] + net_events))
        facts["ga_events"] = {"datalayer": dl_events, "net": net_events, "names": names}
        allowed = {"page_view", "module_enter", "sm_start", "sm_round_clear", "sm_finish", "sm_card_save", "share"}
        check("ga_only_allowed_events", set(names) <= allowed and {"sm_start", "sm_round_clear", "sm_finish", "sm_card_save", "module_enter"} <= set(names), names)
        ev = lambda n: [e for e in dl_events if e["name"] == n]
        facts["ga_params"] = {n: ev(n)[:2] for n in ["module_enter", "sm_start", "sm_round_clear", "sm_finish", "sm_card_save"]}
        me = ev("module_enter"); bs = ev("sm_start"); rc = ev("sm_round_clear"); sf = ev("sm_finish"); sc = ev("sm_card_save")
        check("ga_module_enter", len(me) == 1 and me[0]["params"].get("module") == "swing_memory" and me[0]["params"].get("source") == "hub", me[:1])
        check("ga_sm_start", len(bs) == 1 and bs[0]["params"].get("ad_mode") == "own", bs[:1])
        check("ga_sm_round_clear", len(rc) == 1 and str(rc[0]["params"].get("round")) == "1" and str(rc[0]["params"].get("steps")) == "3" and str(rc[0]["params"].get("reverse")) == "0" and str(rc[0]["params"].get("score")) == "100", rc[:1])
        check("ga_sm_finish", len(sf) == 1 and str(sf[0]["params"].get("score")) == str(res4["score"]) and str(sf[0]["params"].get("cleared_rounds")) == "1" and str(sf[0]["params"].get("correct_steps")) == "5" and sf[0]["params"].get("grade") == res4["grade"] and "best_round" in sf[0]["params"], sf[:1])
        check("ga_sm_card_save", len(sc) >= 1 and sc[0]["params"].get("method") == "download" and str(sc[0]["params"].get("score")) == str(res4["score"]) and sc[0]["params"].get("grade") == res4["grade"] and any(e["params"].get("method") == "share" for e in sc), sc[:2])
        check("ga_errors_0", len(bag4.console_errors) == 0 and len(bag4.page_errors) == 0, [bag4.console_errors[:3], bag4.page_errors[:3]])
        ctx4.close()

        # ═══════════════ 12) 허브 LIVE 10 · 준비중 17 · 기존 LIVE 9종 무손상 ═══════════════
        ctx5 = browser.new_context(viewport={"width": 1280, "height": 900})
        ctx5.add_init_script("try{localStorage.setItem('pg_records_v1', JSON.stringify({games:{swing_memory:{bestRound:6,bestScore:612,bestCorrectSteps:33,plays:3,lastPlayedAt:new Date().toISOString(),lastRound:7,lastCleared:6,lastScore:612,lastCorrectSteps:33,grade:'역순 돌파 골퍼',bestDate:new Date().toISOString(),updatedAt:new Date().toISOString()}}}));}catch(e){}")
        p5 = ctx5.new_page(); bag5 = Bag(); bag5.attach(p5)
        p5.goto(HUB_URL, wait_until="load")
        p5.wait_for_timeout(800)
        hub = js(p5, """(() => {
          const H = window.PLAYGROUND_HOME;
          const cards = [...document.querySelectorAll('.nav-item[data-type=game]')];
          const live = cards.filter(c => c.getAttribute('data-status') === 'live').map(c => c.getAttribute('data-id'));
          const soon = cards.filter(c => c.getAttribute('data-status') === 'soon').map(c => c.getAttribute('data-id'));
          const groups = [...document.querySelectorAll('#railNav .nav-grouphead')].map(g => ({cat: g.getAttribute('data-cat'), txt: g.innerText.replace(/\\s+/g,' ')}));
          return {
            stats: document.getElementById('hubStats').textContent, summary: document.getElementById('drawerSummary').textContent,
            fAll: document.querySelector('.hh-filter[data-filter=all] span').textContent, fLive: document.querySelector('.hh-filter[data-filter=live] span').textContent, fTools: document.querySelector('.hh-filter[data-filter=tools] span').textContent,
            total: cards.length, live, soonCount: soon.length, modCount: H.modules.length,
            groups, metaDesc: document.querySelector('meta[name=description]').content.includes('LIVE 10종'), ogDesc: document.querySelector('meta[property="og:description"]').content.includes('LIVE 10종'),
            layout: document.body.getAttribute('data-hub-layout'), updated: H.updated,
            hasCommonWord: H.modules.some(m => m.id === 'common-word')
          };
        })()""")
        facts["hub"] = hub
        check("hub_live10_soon17_total27", hub["total"] == 27 and len(hub["live"]) == 10 and hub["soonCount"] == 17 and hub["modCount"] == 27, [hub["total"], len(hub["live"]), hub["soonCount"], hub["modCount"]])
        check("hub_stats_text", "LIVE 10" in hub["stats"] and "준비중 17" in hub["stats"] and hub["fAll"] == "27" and hub["fLive"] == "10", [hub["stats"], hub["fAll"], hub["fLive"]])
        check("hub_summary_text", "LIVE 10" in hub["summary"] and "준비중 17" in hub["summary"], hub["summary"])
        check("hub_live9_intact_plus_swing", set(hub["live"]) == set(LIVE9 + ["swing-memory"]), sorted(hub["live"]))
        check("hub_placeholder_converted_27", hub["hasCommonWord"] is False and "common-word" not in hub["live"], None)
        brain_g = [g for g in hub["groups"] if g["cat"] == "brain"]
        check("hub_brain_category_live2_of_4", brain_g and "LIVE 2/4" in brain_g[0]["txt"], brain_g)
        check("hub_meta_live10_copy", hub["metaDesc"] and hub["ogDesc"], [hub["metaDesc"], hub["ogDesc"]])
        check("hub_master_detail_layout", hub["layout"] == "master-detail-v1", hub["layout"])
        p5.evaluate("location.hash = '#game-swing-memory'")
        p5.wait_for_timeout(500)
        detail = js(p5, """(() => {
          const dt = document.querySelector('#detail .dt');
          const img = document.querySelector('#detail .dt-media img');
          const cta = document.getElementById('enter-swing-memory');
          return {
            id: dt && dt.getAttribute('data-id'), status: dt && dt.getAttribute('data-status'),
            title: dt && dt.querySelector('.dt-title').textContent,
            badges: dt ? [...dt.querySelectorAll('.dt-badge')].map(b => b.textContent) : [],
            ctaHref: cta && cta.getAttribute('href'), ctaText: cta && cta.innerText.replace(/\\s+/g,' '),
            img: img ? {src: img.getAttribute('src'), w: img.naturalWidth, h: img.naturalHeight} : null,
            rec: dt ? dt.querySelector('.dt-rec').innerText.replace(/\\s+/g,' ') : '',
            rankBtn: !!dt.querySelector('[data-act=rank]'),
            hook: dt ? dt.querySelector('.dt-hook') && dt.querySelector('.dt-hook').innerText : ''
          };
        })()""")
        facts["hub_detail"] = detail
        check("hub_swing_detail_live", detail["id"] == "swing-memory" and detail["status"] == "live" and detail["title"] == "보기왕 스윙 순서 기억" and "LIVE" in detail["badges"] and any("두뇌·이미지 2번째 LIVE" in b for b in detail["badges"]), detail)
        check("hub_swing_detail_cta", detail["ctaHref"] == "swing-memory.html" and "지금 플레이" in detail["ctaText"], [detail["ctaHref"], detail["ctaText"]])
        check("hub_swing_thumb_640x480", detail["img"] and detail["img"]["w"] == 640 and detail["img"]["h"] == 480 and "thumb-swing-memory.webp" in detail["img"]["src"], detail["img"])
        check("hub_swing_local_record_rows", "최고 라운드" in detail["rec"] and "6라운드" in detail["rec"] and "612점" in detail["rec"] and "33스텝" in detail["rec"] and "역순 돌파 골퍼" in detail["rec"], detail["rec"])
        check("hub_swing_rank_button", detail["rankBtn"] is True, None)
        p5.wait_for_timeout(400)
        p5.screenshot(path=os.path.join(SHOT_DIR, "hub_1280.png"))
        p5.click('.hh-filter[data-filter="live"]')
        p5.wait_for_timeout(300)
        live_only = js(p5, "[...document.querySelectorAll('#railNav .nav-item[data-type=game]')].filter(b => !b.hidden && b.offsetParent !== null).map(b => b.getAttribute('data-id'))")
        check("hub_live_filter_10", len(live_only) == 10 and "swing-memory" in live_only and all(x not in live_only for x in ["pixel-pic", "stroop-15"]), live_only)
        check("hub_1280_errors_0", len(bag5.console_errors) == 0 and len(bag5.page_errors) == 0 and len(bag5.bad_responses) == 0, [bag5.console_errors[:3], bag5.page_errors[:3], bag5.bad_responses[:3]])
        ctx5.close()

        # 허브 375 모바일
        ctx6 = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
        p6 = ctx6.new_page(); bag6 = Bag(); bag6.attach(p6)
        p6.goto(HUB_URL + "#game-swing-memory", wait_until="load")
        p6.wait_for_timeout(800)
        h6 = js(p6, "({sw: document.documentElement.scrollWidth, iw: window.innerWidth, stats: document.getElementById('hubStats').textContent, has: !!document.querySelector('.q-item[data-id=swing-memory]') || document.body.innerText.includes('보기왕 스윙 순서 기억')})")
        facts["hub_375"] = h6
        check("hub_375_ok", h6["sw"] <= h6["iw"] + 1 and "LIVE 10" in h6["stats"] and h6["has"], h6)
        p6.screenshot(path=os.path.join(SHOT_DIR, "hub_375.png"))
        check("hub_375_errors_0", len(bag6.console_errors) == 0 and len(bag6.page_errors) == 0, [bag6.console_errors[:3], bag6.page_errors[:3]])
        ctx6.close()

        # ═══════════════ 13) 허브 → 게임 진입(module_enter) 실경로 + 로비 복귀 링크 ═══════════════
        ctx7 = browser.new_context(viewport={"width": 375, "height": 812}, has_touch=True)
        p7 = ctx7.new_page(); bag7 = Bag(); bag7.attach(p7)
        p7.goto(HUB_URL + "#game-swing-memory", wait_until="load")
        p7.wait_for_timeout(700)
        p7.click("#enter-swing-memory")
        p7.wait_for_load_state("load")
        p7.wait_for_timeout(700)
        facts["hub_enter_url"] = p7.url
        check("hub_cta_navigates_to_game", p7.url.endswith("swing-memory.html") and "보기왕 스윙 순서 기억" in p7.title(), p7.url)
        me7 = js(p7, "(window.dataLayer||[]).filter(a=>a&&a[0]==='event'&&a[1]==='module_enter').map(a=>a[2]||{})")
        facts["hub_enter_event"] = me7
        check("hub_enter_module_enter_event", len(me7) == 1 and me7[0].get("module") == "swing_memory" and me7[0].get("source") != "", me7)
        p7.click(".pg-top .nav-link")
        p7.wait_for_load_state("load")
        p7.wait_for_timeout(600)
        check("game_hub_link_back", "/playground/" in p7.url and "swing-memory" not in p7.url, p7.url)
        check("hub_enter_errors_0", len(bag7.console_errors) == 0 and len(bag7.page_errors) == 0, [bag7.console_errors[:3], bag7.page_errors[:3]])
        ctx7.close()

        # ═══════════════ 14) about · sitemap ═══════════════
        try:
            st_ab, ab_body = http_get(ABOUT_URL)
            ab_txt = ab_body.decode("utf-8", "ignore")
        except Exception as e:
            st_ab, ab_txt = 0, ""
        check("about_live10_and_link", st_ab == 200 and "LIVE 10종" in ab_txt and "swing-memory.html" in ab_txt and "보기왕 스윙 순서 기억" in ab_txt, st_ab)
        try:
            st_sm, sm_body = http_get(SITEMAP_URL)
        except Exception:
            st_sm, sm_body = 0, b""
        sm_txt = sm_body.decode("utf-8", "ignore")
        check("sitemap_has_swing_memory", "playground/swing-memory.html" in sm_txt and "2026-12-27" in sm_txt, st_sm)
        facts["sitemap_ok"] = "playground/swing-memory.html" in sm_txt

        browser.close()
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
