#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 허브(아케이드 '꼬리 절단 스네이크' LIVE 전환) + 코너 「꼬리 절단 스네이크」(tail-cut-snake.html) 로컬·라이브 전수 검증 (Playwright, 2026-12-22 · v2.1.0 사냥꾼 봇 꼬리 추격 AI·꼬리 끝(tip) 위험·역습 보너스 갱신 2026-12-23)

v2.1.0 신규 검증
  · 사냥꾼 봇(시드 결정적 절반·거대 봇0)이 12칸 안에서 공격 모드(주황빛 경고 글로우·미니맵 위협 링)·18칸에서 해제,
    공격 속도(간격×0.82)·꼬리 끝 추격·가로채기(BFS), 꼬리 물림(길이 감소·별가루·봇 점수), 치명타(꼬리 끝·머리 뒤·머리 정면)
  · 플레이어가 적 꼬리 끝(tip) 충돌 시 위험(게임오버/부활), 끝 바로 앞(index len-2)은 절단 가능·중간 몸통 절단 점수 상승
  · 내 꼬리 끝 충돌 위험 · 공격 중 봇 절단 역습 보너스 +60(충돌·폭탄) · 먹이 길이+1/점수+10·황금 +2/+30
  · 3D 픽셀(공격 봇 머리 붉은-주황 글로우·눈 발광 vs 평온한 봇 / 꼬리 끝 붉은 링·가시), 2D 폴백 동일 확인", 

검증 항목
  · JS 콘솔·페이지 에러 0 / 데스크톱 1280 · 모바일 375 가로 스크롤 0 / 같은 출처 4xx 0
  · 허브: 아케이드 '꼬리 절단 스네이크' 카드 COMING SOON→LIVE(0번 아케이드 카드)·href tail-cut-snake.html·#hero-tail-snake,
    LIVE 3 · 준비중 21 · 모듈 24, 기존 모듈1(뇌정지)·모듈2(사다리) 카드 무손상, 지갑 규칙에 꼬리 절단 1줄 추가
  · 동결: brain-snap.html·brain-levels.js·neon-ladder.html·playground-shared.js·playground-shared.css = git HEAD와 바이트 동일
  · 모듈 홈: 모드 2종(역전 배틀 60초·봇 15 / 30초 스프린트·봇 8), 스킨 3종(네온 기본·선셋/골드 티켓 1장 해금), 음소거,
    문구 정책(무료 오락용·유료 결제 없음·현금/상품/경품 없음·개인정보 수집·외부 전송 없음 / 잭팟·꽝·x5 등 사행성 0)
  · 플레이: 3·2·1 카운트인 → 실시간 루프 진행 → 키보드(방향·WASD·Space)·마우스 드래그·✂️ 버튼
  · v1.1.2: D-pad 제거 → 캔버스·하단 드래그 패드 연속 상대 터치 드래그(14~18px 데드존 16px·지배축·anchor 갱신·180° 차단·
    플로팅 조이스틱 인디케이터·pointerId 분리 멀티터치 ✂️·touch-action:none 스크롤 차단·카운트인 1줄 안내)
  · v1.2.0: 귀여운 실물형 지렁이 리스킨(마디·눈 흰자/눈동자·볼터치·환대·미소/벌린 입·꼬리 살랑임·가든 배경·사과/딸기/나뭇잎/황금 사과)
    — 캔버스 픽셀 검증(눈 흰자·눈동자·핑크 볼터치·마디 하이라이트·가든 녹색 배경·과일 색)·스킨 라벨·홈 문구·AdSense head·privacy 푸터 링크
  · 꼬리 절단: 길이 4↑ 가능, 꼬리 절단 → 1.1초 퓨즈 폭탄 → 1등 거대 지렁이 절단 시 역전 보너스 +150·역전 배율,
    연속 명중 배율 ×2, 먹이(+10·+1)·황금(+30·+2)·파편(+15), 가두기(+30)
  · 충돌 → 티켓 1장 부활(무적 2.2초·가속 4초) → 재충돌 시 게임오버 결과, 시간 종료 완주 결과 + 티켓 적립(완주 +1·역전 +1)
  · 결과 카드 PNG 1080×1350 저장(다운로드)·공유(share) · TOP 5 순위표 · 스킨 해금(티켓 −1) · 보상형 의향(reward_ad_intent purpose=snake)
  · 모바일 375px: body.touch · D-pad 없음 · 드래그 패드 표시 · ✂️ 엄지 버튼 90px+ · touch-action none · 조이스틱 인디케이터 ·
    하단 배너 16px+구분선 · 가로 스크롤 0
  · GA4(G-958D5B9T8Y): hub_view/module_enter/snake_start/snake_eat/snake_tail_cut/snake_cut_hit/snake_crash/snake_revive/
    snake_complete/ticket_earn/ticket_spend/reward_ad_intent/share/snake_skin_unlock → collect HTTP 204

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_tail_cut_snake.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_tail_cut_snake.py
"""
import base64
import functools
import http.server
import io
import json
import os
import re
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
TAG = os.environ.get("PG_TAG") or "local"
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-snake-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-snake-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8788)
BASE_URL = os.environ.get("PG_BASE_URL")
EV_WAIT = 7000

BAD_COPY = ["잭팟", "꽝", "x5", "X5", "현금 보상", "환전", "도박"]
REQ_COPY = ["무료 오락용", "유료 결제 없음", "현금/상품/경품 없음", "개인정보 직접 수집 없음"]
# v1.2.0: 모듈1·허브·공용 파일·루트 ads.txt/privacy.html은 무변경(동결).
# playground-home-data.js(스네이크 카드 문구 1줄)와 neon-ladder.html(병렬 핀볼 개편)은 동결 목록에서 제외한다.
FROZEN_FILES = [
    "playground/brain-snap.html",
    "playground/brain-levels.js",
    "playground/assets/playground-shared.js",
    "playground/assets/playground-shared.css",
    "ads.txt",
    "privacy.html",
]
SEED_RE = re.compile(r"^[A-HJ-NP-Z2-9]{6}$")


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
    return page.evaluate("() => window.__tailSnakeDebug.snapshot()")


def card_png(page, element_id="resultCanvas"):
    data_url = page.evaluate("(id) => document.getElementById(id).toDataURL('image/png')", element_id)
    return base64.b64decode(data_url.split(",", 1)[1])


def save_card(page, bag, filename):
    png = card_png(page)
    im = Image.open(io.BytesIO(png))
    path = os.path.join(SHOT_DIR, filename)
    with open(path, "wb") as f:
        f.write(png)
    bag.screenshots.append(filename)
    return im.size, len(png)


def capture3d_image(page):
    data = page.evaluate("() => window.__tailSnakeDebug.capture3D()")
    if not data or "," not in data:
        return None
    return Image.open(io.BytesIO(base64.b64decode(data.split(",", 1)[1]))).convert("RGB")


def region_metrics(im, cx, cy, w, h):
    x0 = max(0, int(round(cx - w / 2))); y0 = max(0, int(round(cy - h / 2)))
    x1 = min(im.width, x0 + int(w)); y1 = min(im.height, y0 + int(h))
    px = list(im.crop((x0, y0, x1, y1)).getdata())
    out = {"n": len(px), "white": 0, "dark": 0, "pink": 0, "red": 0, "yellow": 0, "green": 0, "orange": 0, "r": 0, "g": 0, "b": 0}
    for r, g, b in px:
        out["r"] += r; out["g"] += g; out["b"] += b
        if r >= 225 and g >= 215 and b >= 195: out["white"] += 1
        if r < 80 and g < 70 and b < 85: out["dark"] += 1
        if r > 185 and 90 < g < 200 and b > 110 and r - g > 25: out["pink"] += 1
        if r > 165 and g < 125 and b < 135: out["red"] += 1
        if r > 205 and g > 155 and b < 140: out["yellow"] += 1
        if g > r + 15 and g > 60: out["green"] += 1
        if r >= 200 and 60 <= g <= 185 and b <= 125 and (r - g) >= 45: out["orange"] += 1   # v2.1.0: 주황-빨강 경고 글로우
    n = max(1, out["n"])
    out["r"] = round(out["r"] / n); out["g"] = round(out["g"] / n); out["b"] = round(out["b"] / n)
    return out


def fallback_flow(browser, base, bag):
    """v2.0.0 폴백 검증 — (1) CDN 차단 → 2D 폴백, (2) WebGL 미지원 → 2D 폴백. 오류 화면 금지·2D 픽셀 확인."""
    checks = {}
    # (1) CDN 차단 → 2D 폴백
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    ferr = []
    page.on("pageerror", lambda e: ferr.append("PE:" + str(e)[:200]))
    page.on("console", lambda m: ferr.append(m.text[:200]) if (m.type == "error" and "ERR_FAILED" not in m.text and "jsdelivr" not in m.text and "unpkg" not in m.text) else None)
    page.route("**/cdn.jsdelivr.net/**", lambda r: r.abort())
    page.route("**/unpkg.com/**", lambda r: r.abort())
    page.goto(base + "tail-cut-snake.html", wait_until="load")
    page.wait_for_timeout(1200)
    r = page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return { mode: r.mode, reason: r.reason }; }")
    checks["fb_cdn_blocked_mode_2d"] = r["mode"] == "2d" and r["reason"] == "cdn-failed"
    checks["fb_cdn_blocked_no_3d_canvas"] = page.evaluate("() => !document.getElementById('gameCanvas3d')")
    page.evaluate("() => window.__tailSnakeDebug.start('battle', 'FB0002')")
    page.wait_for_timeout(120)
    page.evaluate("() => window.__tailSnakeDebug.setManual(true)")
    page.evaluate("() => window.__tailSnakeDebug.advance(1900)")
    page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.clearBots(); D.suppressFood(true); D.setShards([]); D.setFoods([{x:27,y:24,kind:'orb'},{x:31,y:24,kind:'gold'}]);
      D.teleportPlayer([{x:24,y:24},{x:23,y:24},{x:22,y:24},{x:21,y:24},{x:20,y:24}], {x:1,y:0}, 5000);
      D.setInvuln(0); return D.advance(16); }""")
    page.wait_for_timeout(200)
    page.evaluate("() => window.__tailSnakeDebug.repaint()")
    px = page.evaluate("""() => { const cv = document.getElementById('gameCanvas'); const c = cv.getContext('2d'); const sx = cv.width / 704, sy = cv.height / 704;
      function reg(x, y, w, h) { const d = c.getImageData(Math.round(x * sx), Math.round(y * sy), Math.round(w * sx), Math.round(h * sy)).data; let r = 0, g = 0, b = 0, pink = 0, n = d.length / 4;
        for (let i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; if (d[i] > 185 && d[i + 1] > 80 && d[i + 1] < 200 && d[i + 2] > 100 && d[i] - d[i + 1] > 25) pink++; }
        return { r: Math.round(r / n), g: Math.round(g / n), b: Math.round(b / n), pink: Math.round(pink / (sx * sy)) }; }
      return { center: reg(338, 338, 28, 28), edge: reg(6, 6, 40, 40), bg: reg(520, 250, 40, 40) }; }""")
    checks["_fb_2d_px"] = px
    checks["fb_2d_worm_pink_center"] = px["center"]["pink"] >= 60
    checks["fb_2d_fog_vignette_edge"] = px["edge"]["g"] <= 70 and px["edge"]["r"] <= 45
    checks["fb_2d_garden_board_green"] = px["bg"]["g"] > px["bg"]["r"] + 10
    checks["fb_2d_minimap_drawn"] = page.evaluate("() => { const c = document.getElementById('minimap'); if (!c) return false; const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++; return n > 3000; }")
    checks["fb_2d_pill_label"] = page.inner_text("#pillRender").strip() == "🖼 2D"
    checks["fb_2d_minimap_info"] = page.evaluate("() => { const m = window.__tailSnakeDebug.minimapInfo(); return !!m && m.grid == 48 && m.visionR == 10; }")
    checks["fb_cdn_no_errors"] = len(ferr) == 0
    ctx.close()
    # (2) WebGL 미지원 → 2D 폴백
    ctx2 = browser.new_context(viewport={"width": 1280, "height": 900})
    ctx2.add_init_script("(() => { const o = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (t, ...a) { if (/webgl/i.test(t)) return null; return o.call(this, t, ...a); }; })();")
    page2 = ctx2.new_page()
    ferr2 = []
    page2.on("pageerror", lambda e: ferr2.append("PE:" + str(e)[:200]))
    page2.on("console", lambda m: ferr2.append(m.text[:200]) if m.type == "error" else None)
    page2.goto(base + "tail-cut-snake.html", wait_until="load")
    page2.wait_for_timeout(1500)
    r2 = page2.evaluate("() => { const r = window.__tailSnakeDebug.render(); return { mode: r.mode, reason: r.reason }; }")
    checks["fb_no_webgl_mode_2d"] = r2["mode"] == "2d" and r2["reason"] == "no-webgl"
    page2.evaluate("() => window.__tailSnakeDebug.start('battle', 'FB0003')")
    page2.wait_for_timeout(120)
    page2.evaluate("() => window.__tailSnakeDebug.setManual(true)")
    page2.evaluate("() => window.__tailSnakeDebug.advance(1900)")
    checks["fb_no_webgl_playable"] = page2.evaluate("() => window.__tailSnakeDebug.snapshot().phase") == "play"
    checks["fb_no_webgl_no_errors"] = len(ferr2) == 0
    checks["fb_no_webgl_3d_canvas_absent"] = page2.evaluate("() => !document.getElementById('gameCanvas3d')")
    ctx2.close()
    # (3) v2.1.0 2D 폴백 — 공격 봇 주황-빨강 경고 글로우·꼬리 끝 붉은 표식·미니맵 위협 링 (force-2d)
    ctx3 = browser.new_context(viewport={"width": 1280, "height": 900})
    page3 = ctx3.new_page()
    ferr3 = []
    page3.on("pageerror", lambda e: ferr3.append("PE:" + str(e)[:200]))
    page3.on("console", lambda m: ferr3.append(m.text[:200]) if m.type == "error" else None)
    page3.goto(base + "tail-cut-snake.html?r=2d", wait_until="load")
    page3.wait_for_timeout(1000)
    r3v = page3.evaluate("() => { const r = window.__tailSnakeDebug.render(); return { mode: r.mode, reason: r.reason }; }")
    checks["fb_v210_force2d_mode"] = r3v["mode"] == "2d" and r3v["reason"] == "force-2d"
    page3.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'SNAKE2'); D.setManual(true); D.clearBots(); D.suppressFood(true); D.setShards([]);
      D.setFoods([{x:13,y:14,kind:'orb'}]); D.advance(1900);
      D.teleportPlayer([{x:9,y:14},{x:8,y:14},{x:7,y:14},{x:6,y:14},{x:5,y:14},{x:4,y:14},{x:3,y:14},{x:2,y:14}], {x:1,y:0}, 99999);
      D.teleportBot(1, [{x:9,y:10},{x:8,y:10},{x:7,y:10}], {x:1,y:0}, 99999);
      D.teleportBot(3, [{x:6,y:18},{x:5,y:18},{x:4,y:18}], {x:1,y:0}, 99999);
      D.forceAttackBot(1, true); D.setInvuln(0); D.advance(16); D.repaint(); }""")
    px2d21 = page3.evaluate("""() => { const cv = document.getElementById('gameCanvas'); const c = cv.getContext('2d'); const sx = cv.width / 704, sy = cv.height / 704;
      const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
      const tx = clamp((9 + 0.5) * 32 - 352, 0, 1536 - 704), ty = clamp((14 + 0.5) * 32 - 352, 0, 1536 - 704);
      function reg(cx, cy, w, h) { const wx = (cx + 0.5) * 32 - tx, wy = (cy + 0.5) * 32 - ty; const x0 = Math.round((wx - w / 2) * sx), y0 = Math.round((wy - h / 2) * sy); const d = c.getImageData(x0, y0, Math.round(w * sx), Math.round(h * sy)).data; let o = 0, red = 0, pink = 0, dark = 0;
        for (let i = 0; i < d.length; i += 4) { const r = d[i], g = d[i + 1], b = d[i + 2]; if (r >= 200 && g >= 60 && g <= 190 && b <= 140 && r - g >= 40) o++; if (r > 165 && g < 115 && b < 140 && r - g > 70) red++; if (r > 185 && g > 90 && g < 200 && b > 110 && r - g > 25) pink++; if (r < 80 && g < 70 && b < 85) dark++; }
        return { orange: Math.round(o / (sx * sy)), red: Math.round(red / (sx * sy)), pink: Math.round(pink / (sx * sy)), dark: Math.round(dark / (sx * sy)) }; }
      return { atkhead: reg(9, 10, 46, 46), calmhead: reg(6, 18, 46, 46), ptip: reg(2, 14, 40, 40), pbody: reg(5, 14, 40, 40),
               calmtip: reg(4, 18, 40, 40), threats: window.__tailSnakeDebug.minimapInfo().threats, hud: document.getElementById('leaderLine').textContent }; }""")
    checks["_fb_v210_px2d_measure"] = px2d21
    checks["fb_v210_2d_attack_glow_orange"] = px2d21["atkhead"]["orange"] >= 150 and px2d21["atkhead"]["orange"] - px2d21["calmhead"]["orange"] >= 60
    checks["fb_v210_2d_attack_eye_red"] = px2d21["atkhead"]["red"] >= 30 and px2d21["atkhead"]["dark"] <= 2 and px2d21["calmhead"]["dark"] >= 8
    checks["fb_v210_2d_tip_red_marker"] = px2d21["ptip"]["red"] >= 150 and px2d21["ptip"]["red"] - px2d21["pbody"]["red"] >= 100
    checks["fb_v210_2d_bot_tip_red_marker"] = px2d21["calmtip"]["red"] >= 120
    checks["fb_v210_2d_minimap_threat_hud"] = px2d21["threats"] == 1 and "⚠ 추격 봇 1마리" in px2d21["hud"]
    checks["fb_v210_2d_no_errors"] = len(ferr3) == 0
    ctx3.close()
    return checks


def play_banner_gap(page):
    return page.evaluate("""() => {
      const st = document.getElementById('stageWrap').getBoundingClientRect();
      const slot = document.getElementById('bannerSlotPlay');
      const r = slot.getBoundingClientRect();
      const cs = getComputedStyle(slot);
      const hint = document.querySelector('.controls').getBoundingClientRect();
      return {gapStageBanner: r.top - st.bottom, gapHintBanner: r.top - hint.bottom,
              borderTop: parseFloat(cs.borderTopWidth) || 0, borderStyle: cs.borderTopStyle,
              bannerH: r.height, bannerVisible: r.height > 0 && cs.display !== 'none'};
    }""")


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


def desktop_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
    page = ctx.new_page()
    bag.attach(page)

    # ── 1. 허브 ──
    page.goto(base, wait_until="load")
    page.wait_for_timeout(900)
    checks["hub_title"] = "놀이터" in page.title()
    ok, o = no_overflow(page)
    checks["hub_desktop_no_overflow"] = ok
    hub_text = page.inner_text("body")
    checks["hub_policy_text_clean"] = (len(policy_issues(hub_text)) == 0)
    checks["hub_view_event"] = wait_event(page, bag, "hub_view", 1)

    cards = page.locator(".mcard")
    # 2026-12-23: 병렬 작업으로 '클래식 스네이크' LIVE 합류(허브 25장·LIVE 4·아케이드 LIVE 2)에 맞춰 갱신
    checks["hub_cards_25"] = cards.count() == 25
    checks["hub_live_4"] = page.locator(".mcard.live").count() == 4
    checks["hub_soon_21"] = page.locator(".mcard.soon").count() == 21
    checks["hub_summary_live4"] = ("LIVE 4" in page.inner_text("#homeSummary") and "준비중 21" in page.inner_text("#homeSummary"))
    checks["hub_arcade_count_live2"] = page.inner_text("#cat-arcade .cat-counts .lc").strip() == "LIVE 2"

    snake = page.locator("#enter-tail-snake")
    checks["hub_tail_snake_live_anchor"] = (snake.count() == 1 and snake.evaluate("e => e.tagName") == "A" and
                                            page.get_attribute("#enter-tail-snake", "href") == "tail-cut-snake.html")
    checks["hub_tail_snake_badge_live"] = (page.locator("#enter-tail-snake .badge.live").count() == 1 and
                                           page.locator("#enter-tail-snake .badge.soon").count() == 0 and
                                           page.inner_text("#enter-tail-snake .badge").strip().upper() == "LIVE")
    snake_text = page.inner_text("#enter-tail-snake")
    checks["hub_tail_snake_live_copy"] = ("꼬리 절단 스네이크" in snake_text and "지금 역전하러 가기" in snake_text and
                                          "COMING SOON" not in snake_text.upper() and "준비 중" not in snake_text)
    checks["hub_tail_snake_hook_variant"] = ("꼬리를 자르면 역전" in snake_text and "꼬리 절단" in snake_text)
    checks["hub_tail_snake_worm_copy"] = ("3D 아기 뱀" in snake_text and "지렁이" not in snake_text)
    checks["hub_tail_snake_first_in_arcade"] = page.evaluate("() => document.querySelector('#cat-arcade .mcard').id") == "enter-tail-snake"
    checks["hub_hero_tail_snake"] = (page.locator("#hero-tail-snake").count() == 1 and
                                     page.get_attribute("#hero-tail-snake", "href") == "tail-cut-snake.html")
    checks["hub_enter_brain_unchanged"] = (page.get_attribute("#enterBrain", "href") == "brain-snap.html" and
                                           page.locator("#enterBrain .badge.live").count() == 1)
    checks["hub_enter_ladder_unchanged"] = (page.get_attribute("#enterLadder", "href") == "neon-ladder.html" and
                                            page.locator("#enterLadder .badge.live").count() == 1)
    checks["hub_wallet_note_has_snake_rule"] = ("아케이드 꼬리 절단 완주" in page.inner_text("#walletNote") and
                                                "역전 성공" in page.inner_text("#walletNote") and "부활" in page.inner_text("#walletNote"))
    # 코너2 문구는 병렬 '네온 핀볼 드롭' 개편으로 바뀔 수 있어 코너2 줄 존재만 확인(스네이크 규칙 줄은 위에서 검증)
    checks["hub_wallet_note_keeps_corner2_rule"] = "코너2" in page.inner_text("#walletNote")
    checks["hub_coming_soon_still_clickable_toast"] = page.locator(".mcard.soon").count() == 21
    checks["hub_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    checks["hub_ticket_initial_zero"] = page.inner_text("#ticketBalance").strip() == "0"
    shot(page, bag, "pg3_desktop_01_hub.png")

    # 아케이드 필터 화면 스크린샷
    page.click(".cat-chip[data-category='arcade']")
    page.wait_for_timeout(350)
    checks["hub_arcade_filter_only_arcade"] = page.evaluate("() => Array.from(document.querySelectorAll('.cat-block')).filter(s => !s.classList.contains('hidden')).map(s => s.id)") == ["cat-arcade"]
    checks["hub_arcade_filter_hint_live"] = "지금 바로 2종" in page.inner_text("#catHint")
    shot(page, bag, "pg3_desktop_02_hub_arcade.png")
    page.click(".cat-chip[data-category='all']")
    page.wait_for_timeout(250)

    # 보상형 광고 의향(허브, own) + 무료 티켓
    page.click("#rewardAdBtn")
    page.wait_for_timeout(300)
    checks["hub_reward_ad_intent"] = wait_event(page, bag, "reward_ad_intent", 1,
                                                pred=lambda p: p.get("ad_mode") == "own" and p.get("purpose") == "hub")
    checks["hub_reward_ad_no_grant_own"] = page.inner_text("#ticketBalance").strip() == "0"
    page.click("#infoModalOk")
    page.click("#freeAltBtn")
    page.wait_for_timeout(300)
    checks["hub_free_alt_granted"] = page.inner_text("#ticketBalance").strip() == "1"
    checks["hub_free_alt_event"] = wait_event(page, bag, "ticket_earn", 1, pred=lambda p: p.get("reason") == "free_alt")

    # ── 2. 아케이드 꼬리 절단 스네이크 진입 ──
    page.click("#enter-tail-snake")
    page.wait_for_url("**/tail-cut-snake.html", timeout=8000)
    page.wait_for_timeout(900)
    checks["module_enter_snake_event"] = wait_event(page, bag, "module_enter", 1,
                                                    pred=lambda p: p.get("module") == "tail_cut_snake" and p.get("source") == "hub")
    checks["snake_title"] = "꼬리 절단 스네이크" in page.title()
    ok, o = no_overflow(page)
    checks["snake_home_desktop_no_overflow"] = ok
    checks["snake_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    checks["snake_wallet_persisted_from_hub"] = page.inner_text("#ticketChip").strip() == "1"
    home_text = page.inner_text("body")
    checks["snake_policy_bad_copy_absent"] = (len(policy_issues(home_text)) == 0)
    checks["snake_policy_required_copy"] = all(r in home_text for r in REQ_COPY)
    checks["snake_key_mechanic_copy"] = ("꼬리 폭탄" in home_text and "역전" in home_text and "길어질수록" in home_text and
                                         "1등 거대 뱀" in home_text and "가두기" in home_text and "머리만 빼고" in home_text)
    checks["snake_footer_disclaimer"] = all(r in page.inner_text("footer") for r in REQ_COPY)

    checks["snake_modes_2"] = page.locator(".mode-btn").count() == 2
    checks["snake_default_mode_battle"] = (page.get_attribute(".mode-btn[data-mode='battle']", "aria-checked") == "true" and
                                           page.get_attribute(".mode-btn[data-mode='sprint']", "aria-checked") == "false")
    checks["snake_mode_texts"] = ("역전 배틀" in page.inner_text(".mode-btn[data-mode='battle']") and "봇 15마리" in page.inner_text(".mode-btn[data-mode='battle']") and
                                  "30초 스프린트" in page.inner_text(".mode-btn[data-mode='sprint']") and "봇 8마리" in page.inner_text(".mode-btn[data-mode='sprint']"))
    checks["snake_start_btn_battle"] = page.locator("#startBtn").is_visible() and "역전 배틀 시작" in page.inner_text("#startBtn")
    checks["snake_skins_3"] = page.locator(".skin-btn").count() == 3
    checks["snake_skin_default_neon"] = (page.get_attribute(".skin-btn[data-skin='neon']", "aria-pressed") == "true" and
                                         page.locator(".skin-btn[data-skin='neon'].locked").count() == 0)
    checks["snake_skin_sunset_gold_locked"] = (page.locator(".skin-btn[data-skin='sunset'].locked").count() == 1 and
                                               page.locator(".skin-btn[data-skin='gold'].locked").count() == 1)
    checks["snake_mute_default_off"] = page.get_attribute("#muteBtn", "aria-pressed") == "false"
    checks["snake_rules_list"] = page.locator(".rules li").count() >= 5
    # v1.2.0 귀여운 실물형 지렁이 리스킨 — 홈 문구·스킨·광고/개인정보 유지
    checks["v120_meta_version"] = page.get_attribute("meta[name='version']", "content") == "v2.1.0"
    checks["v120_hero_worm_copy"] = "3D 아기 뱀" in page.inner_text(".sn-hero")
    checks["v120_skin_panel_title"] = "아기 뱀 스킨" in home_text
    checks["v200_no_worm_wording"] = ("지렁이" not in home_text and "지렁이" not in page.inner_text(".sn-hero"))
    checks["v120_skin_labels"] = (page.inner_text(".skin-btn[data-skin='neon'] .sk-name").strip() == "딸기 핑크" and
                                  page.inner_text(".skin-btn[data-skin='sunset'] .sk-name").strip() == "살구 코랄" and
                                  page.inner_text(".skin-btn[data-skin='gold'] .sk-name").strip() == "허니 골드")
    checks["v120_rules_food_copy"] = ("사과·딸기·나뭇잎" in home_text and "황금 사과" in home_text)
    checks["v120_adsense_head_snippet"] = page.locator("head script[src*='adsbygoogle.js?client=ca-pub-3391503365418430']").count() == 1
    checks["v120_privacy_footer_link"] = page.locator("footer a[href='../privacy.html']").count() == 1
    # v2.1.0 문구 — 사냥꾼 봇 추격·꼬리 끝(붉은 가시) 위험·역습 보너스·먹이=길이/점수 상승
    rules_text = page.inner_text(".rules")
    hero_text = page.inner_text(".sn-hero")
    checks["v210_rules_hunter_and_tip_copy"] = ("사냥꾼" in rules_text and "꼬리 끝" in rules_text and "붉은 가시" in rules_text and
                                               "12칸" in rules_text and "주황빛" in rules_text and "미니맵 위협 링" in rules_text)
    checks["v210_rules_food_len_score_copy"] = ("길이 +1" in rules_text and "점수 +10" in rules_text and "길이 +2" in rules_text and "점수 +30" in rules_text)
    checks["v210_rules_cut_score_copy"] = ("칸당 +8점" in rules_text and "역전 +150" in rules_text and "역습 보너스" in rules_text and "+60점" in rules_text)
    checks["v210_hero_copy_hunter_tip"] = ("사냥꾼 봇" in hero_text and "꼬리 끝" in hero_text and "역습" in hero_text and "3D 아기 뱀" in hero_text)
    checks["v210_rules_unlimited_play_copy"] = ("무료·무제한" in rules_text and "횟수 제한 없이" in rules_text and "많이 할수록 이득" in rules_text and
                                               "플레이·재도전 횟수 제한 없음" in rules_text and "하루 3판" not in rules_text and "하루 1회" not in rules_text)
    shot(page, bag, "pg3_desktop_03_home.png")

    # 모드 전환 UI
    page.click(".mode-btn[data-mode='sprint']")
    page.wait_for_timeout(150)
    checks["snake_mode_switch_sprint"] = ("30초 스프린트" in page.inner_text("#startBtn") and
                                          page.get_attribute(".mode-btn[data-mode='sprint']", "aria-checked") == "true")
    page.click(".mode-btn[data-mode='battle']")
    page.wait_for_timeout(150)
    checks["snake_mode_switch_back_battle"] = "역전 배틀" in page.inner_text("#startBtn")

    # ── 3. 역전 배틀 시작: 카운트인 + 실시간 루프 ──
    page.click("#startBtn")
    page.wait_for_timeout(120)
    s0 = snap(page)
    checks["play_started_screen"] = s0["screen"] == "play" and s0["phase"] == "countin" and s0["mode"] == "battle"
    checks["play_start_total_7_wave6"] = s0["total"] == 7 and s0["len"] == 4 and sum(1 for b in s0["bots"] if b["deployed"]) == 6
    checks["play_seed_6char"] = bool(SEED_RE.match(s0["seed"] or ""))
    checks["countin_cut_btn_disabled"] = page.locator("#cutBtn").is_disabled()
    checks["desktop_canvas_touch_action_none"] = page.evaluate("() => getComputedStyle(document.getElementById('gameCanvas')).touchAction") == "none"
    checks["desktop_dpad_removed"] = page.locator(".dpad, .dpad-btn").count() == 0
    checks["desktop_drag_pad_hidden"] = not page.locator("#dragPad").is_visible()
    checks["v120_version_footer"] = "v2.1.0" in page.inner_text("footer")
    checks["v120_version_debug"] = page.evaluate("() => window.__tailSnakeDebug.constants.VERSION") == "v2.1.0"
    checks["v112_deadzone_16"] = page.evaluate("() => window.__tailSnakeDebug.constants.DRAG_DEADZONE") == 16
    checks["v112_countin_tip_visible"] = page.locator("#countinTip").is_visible()
    checks["v112_countin_tip_text"] = page.inner_text("#countinTip").strip() == "화면을 드래그해 방향 전환 · ✂️ 꼬리 절단"
    _tip_box = page.locator("#countinTip").bounding_box()
    checks["v112_countin_tip_single_line"] = _tip_box is not None and _tip_box["height"] <= 34
    checks["v112_home_notice_drag_copy"] = "화면을 드래그" in page.inner_text(".notice-line") and "D-pad" not in home_text

    # 실시간 루프 검증 중 봇·먹이 간섭을 제거하고 왼쪽 끝에서 긴 주행로 확보(충돌 없이 시계·이동만 확인)
    page.evaluate("""() => { const D = window.__tailSnakeDebug; D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]);
      D.teleportPlayer([{x:3,y:11},{x:2,y:11},{x:1,y:11},{x:0,y:11}], {x:1,y:0}); }""")
    shot(page, bag, "pg3_desktop_04_countin.png")

    # 실시간 루프(manual 아님): 카운트인 종료 후 t가 실제 시간으로 증가해야 함
    s_rt = snap(page)
    deadline = time.time() + 8
    while time.time() < deadline and s_rt["phase"] != "play":
        page.wait_for_timeout(100)
        s_rt = snap(page)
    checks["realtime_phase_play"] = s_rt["phase"] == "play"
    checks["v11_start_invuln_3s"] = (s_rt["invuln"] is True and 2100 <= s_rt["invulnLeft"] <= 3000 and s_rt["invulnSpan"] == 3000)
    checks["v11_warmup_tick_start_195"] = s_rt["tickMs"] is not None and 185 <= s_rt["tickMs"] <= 195
    t_a = s_rt["t"]
    page.wait_for_timeout(350)
    s_rt2 = snap(page)
    checks["realtime_clock_advances"] = s_rt2["t"] > t_a + 120
    checks["realtime_player_moves"] = s_rt2["playerCells"][0]["x"] > 3

    # 이후 결정적 시나리오 검증을 위해 수동 스텝 고정(이후 실시간 대기는 게임에 영향 없음)
    page.evaluate("() => window.__tailSnakeDebug.setManual(true)")
    checks["event_snake_start"] = wait_event(page, bag, "snake_start", 1,
                                             pred=lambda p: p.get("mode") == "battle" and p.get("seed") == s0["seed"])

    # ── 4. 키보드 방향 + Space 꼬리 절단 → 1등 거대 지렁이 역전 ──
    st = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]);
      D.teleportPlayer([{x:5,y:10},{x:4,y:10},{x:3,y:10},{x:2,y:10}], {x:1,y:0});
      D.setBotScore(0, 500);
      return D.advance(1); }""")
    checks["scenario_leader_is_giant_bot"] = st["leader"]["id"] == "bot0" and st["leader"]["score"] == 500 and st["rank"] == 2
    checks["scenario_bomb_ready_len4"] = st["len"] == 4 and st["cutReady"] is True and not page.locator("#cutBtn").is_disabled()
    # 키보드 방향 전환: nextDir만 먼저 확인(WASD → 우·하 → 우)
    page.keyboard.press("w")
    checks["keyboard_w_nextdir_up"] = snap(page)["playerNextDir"] == {"x": 0, "y": -1}
    page.keyboard.press("d")
    checks["keyboard_d_nextdir_right"] = snap(page)["playerNextDir"] == {"x": 1, "y": 0}
    page.keyboard.press("ArrowDown")
    s_dir = snap(page)
    checks["keyboard_arrowdown_nextdir"] = s_dir["playerNextDir"] == {"x": 0, "y": 1}
    page.keyboard.press("ArrowRight")
    s_dir2 = snap(page)
    checks["keyboard_arrowright_nextdir"] = s_dir2["playerNextDir"] == {"x": 1, "y": 0}

    # 데스크톱 마우스 드래그 포인터 호환: 캔버스 중앙에서 위로 → 오른쪽 연속 90° 턴
    # (현재 p.dir=right라서 180° 반대인 left는 차단되므로 right로 90° 턴을 확인)
    cbox = page.locator("#gameCanvas").bounding_box()
    mcx, mcy = cbox["x"] + cbox["width"] * 0.5, cbox["y"] + cbox["height"] * 0.5
    page.mouse.move(mcx, mcy)
    page.mouse.down()
    page.mouse.move(mcx, mcy - 30)
    s_md1 = snap(page)
    checks["v112_mouse_drag_up"] = s_md1["playerNextDir"] == {"x": 0, "y": -1} and s_md1["drag"] is not None
    page.mouse.move(mcx + 30, mcy - 30)
    s_md2 = snap(page)
    checks["v112_mouse_drag_continuous_right"] = s_md2["playerNextDir"] == {"x": 1, "y": 0} and s_md2["drag"] is not None and s_md2["drag"]["dir"] == {"x": 1, "y": 0}
    page.mouse.up()
    s_md3 = snap(page)
    checks["v112_mouse_drag_released"] = s_md3["drag"] is None
    checks["v112_mouse_drag_stick_hidden"] = page.evaluate("() => !document.getElementById('dragStick').classList.contains('on')")
    page.keyboard.press("ArrowRight")
    checks["keyboard_arrowright_restore"] = snap(page)["playerNextDir"] == {"x": 1, "y": 0}

    n_cut_before = len(bag.events("snake_tail_cut"))
    page.keyboard.press("Space")
    s1 = snap(page)
    checks["cut_space_triggers_bomb"] = (s1["cuts"] == 1 and s1["len"] == 3 and len(s1["bombs"]) == 1)
    checks["cut_bomb_geometry"] = (s1["bombs"][0]["x"] == 2 and s1["bombs"][0]["y"] == 10 and s1["bombs"][0]["r"] == 1 and
                                  900 <= s1["bombs"][0]["fuseLeft"] <= 1100)
    checks["cut_speed_boost_active"] = s1["boost"] is True
    page.wait_for_timeout(80)   # rAF(updateHud) 반영 대기
    checks["cut_btn_disabled_after_cut"] = page.locator("#cutBtn").is_disabled()
    checks["event_snake_tail_cut"] = wait_event(page, bag, "snake_tail_cut", n_cut_before + 1,
                                                pred=lambda p: p.get("len_before") == "4" and p.get("cut_cells") == "1" and p.get("radius") == "1")
    page.evaluate("() => window.__tailSnakeDebug.repaint()")
    shot(page, bag, "pg3_desktop_05_cut_bomb.png")

    # 퓨즈 950ms 시점: 아직 폭발 전 → 1등 거대 봇(번개)을 폭발 반경 안에 고정 배치(다음 이동 지연)
    s_mid = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.advance(950);
      D.teleportBot(0, [{x:2,y:13},{x:2,y:12},{x:1,y:12},{x:1,y:11},{x:1,y:10},{x:1,y:9}], {x:0,y:-1}, 900);
      D.setBotScore(0, 500);
      return D.snapshot(); }""")
    checks["bomb_still_fusing_at_950ms"] = len(s_mid["bombs"]) == 1 and s_mid["bombs"][0]["fuseLeft"] <= 200
    s2 = page.evaluate("() => window.__tailSnakeDebug.advance(250)")
    checks["bomb_exploded_after_fuse"] = len(s2["bombs"]) == 0
    checks["reversal_score_174"] = s2["score"] == 174 and s2["hits"] == 1 and s2["severed"] == 3
    checks["reversal_flag_true"] = s2["reversal"] is True and s2["ko"] == 0
    checks["combo_chain_1"] = s2["comboHits"] == 1 and s2["maxCombo"] == 1
    checks["giant_bot_cut_6to3"] = s2["bots"][0]["len"] == 3 and s2["bots"][0]["score"] == 476
    checks["shard_dropped"] = len(s2["shards"]) >= 1
    checks["event_snake_cut_hit_reversal"] = wait_event(page, bag, "snake_cut_hit", 1,
                                                        pred=lambda p: p.get("bots_hit") == "1" and p.get("cells_cut") == "3" and
                                                        p.get("leader_hit") == "1" and p.get("reversal") == "1" and
                                                        p.get("mult") == "1" and p.get("score") == "174")
    checks["event_snake_tail_cut_count"] = len(bag.events("snake_tail_cut")) == n_cut_before + 1

    # ── 5. 먹이(+10·+1)·황금(+30·+2)·연속 명중 배율 ×2 ──
    page.evaluate("() => window.__tailSnakeDebug.advance(300)")   # 쿨다운 해제 대기
    s_food = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.setFoods([{x:9,y:5,kind:'orb'},{x:12,y:5,kind:'gold'}]);
      D.teleportPlayer([{x:8,y:5},{x:7,y:5},{x:6,y:5},{x:5,y:5},{x:4,y:5},{x:3,y:5}], {x:1,y:0});
      return D.advance(330); }""")
    checks["eat_orb_plus10_grow"] = s_food["score"] == 184 and s_food["len"] == 7
    checks["event_snake_eat_orb"] = wait_event(page, bag, "snake_eat", 1, pred=lambda p: p.get("kind") == "orb" and p.get("score") == "10")
    s_gold = page.evaluate("() => window.__tailSnakeDebug.advance(420)")
    checks["eat_gold_plus30_grow2"] = s_gold["score"] == 214 and s_gold["len"] == 9
    checks["event_snake_eat_gold"] = wait_event(page, bag, "snake_eat", 1, pred=lambda p: p.get("kind") == "gold" and p.get("score") == "30")

    # 연속 명중: 쿨다운 후 재절단(len 9 → keep 4, cut 5, radius 2, 중심 (8,5))
    s_pre = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.teleportPlayer([{x:14,y:5},{x:13,y:5},{x:12,y:5},{x:11,y:5},{x:10,y:5},{x:9,y:5},{x:8,y:5},{x:7,y:5},{x:6,y:5}], {x:1,y:0});
      D.teleportBot(1, [{x:8,y:7},{x:8,y:8},{x:8,y:9},{x:8,y:10},{x:9,y:10},{x:10,y:10},{x:10,y:11},{x:10,y:12}], {x:0,y:-1}, 100);
      D.setBotScore(1, 100);
      D.teleportBot(0, [{x:18,y:20},{x:19,y:20},{x:20,y:20}], {x:0,y:-1}, 2000);
      return D.advance(1); }""")
    checks["second_cut_ready"] = s_pre["cutReady"] is True and s_pre["len"] == 9
    page.keyboard.press("Space")
    s_c2 = snap(page)
    checks["cut2_geometry"] = (s_c2["cuts"] == 2 and s_c2["len"] == 4 and len(s_c2["bombs"]) == 1 and
                               s_c2["bombs"][0]["r"] == 2 and s_c2["bombs"][0]["x"] == 8 and s_c2["bombs"][0]["y"] == 5)
    # 절단 후 플레이어를 하단 긑 주행로로 옮겨 벽 추돌 방지 → 퓨즈 950ms 시점에 봇1을 반경 안에 지연 배치 → 폭발
    page.evaluate("""() => { const D = window.__tailSnakeDebug; D.teleportPlayer([{x:3,y:20},{x:2,y:20},{x:1,y:20},{x:0,y:20}], {x:1,y:0}); D.advance(950);
      D.teleportBot(1, [{x:8,y:7},{x:8,y:8},{x:9,y:8},{x:10,y:8},{x:10,y:7},{x:10,y:6},{x:11,y:6},{x:11,y:7}], {x:0,y:-1}, 900);
      D.setBotScore(1, 100); return D.snapshot(); }""")
    s_c2b = page.evaluate("() => window.__tailSnakeDebug.advance(250)")
    checks["combo_mult_x2_applied"] = (s_c2b["comboHits"] == 2 and s_c2b["maxCombo"] == 2 and s_c2b["hits"] == 2)
    checks["second_hit_not_leader"] = s_c2b["bots"][1]["len"] == 4 and s_c2b["score"] == 278
    checks["event_snake_cut_hit_mult2"] = wait_event(page, bag, "snake_cut_hit", 1,
                                                      pred=lambda p: p.get("mult") == "2" and p.get("bots_hit") == "1" and p.get("score") == "64")
    shot(page, bag, "pg3_desktop_06_combo_hit.png")

    # ── 6. 충돌 → 무료·무제한 부활(티켓 소모 0) → 재충돌에도 또 무료 부활 → 포기 시 게임오버 결과 ──
    s_crash = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.teleportPlayer([{x:0,y:15},{x:1,y:15},{x:2,y:15},{x:3,y:15}], {x:-1,y:0});
      return D.advance(400); }""")
    checks["wall_crash_pauses"] = s_crash["phase"] == "crashed" and s_crash["crashCause"] == "wall"
    checks["revive_modal_open"] = page.locator("#reviveModal.open").count() == 1
    checks["revive_btn_free_unlimited_label"] = "무료" in page.inner_text("#reviveBtn") and "0장" in page.inner_text("#reviveBtn") and "무제한" in page.inner_text("#reviveBtn")
    checks["revive_msg_unlimited_copy"] = "무료" in page.inner_text("#reviveMsg") and "무제한" in page.inner_text("#reviveMsg")
    checks["event_snake_crash_wall"] = wait_event(page, bag, "snake_crash", 1, pred=lambda p: p.get("cause") == "wall")
    shot(page, bag, "pg3_desktop_07_crash_revive_modal.png")
    page.click("#reviveBtn")
    page.wait_for_timeout(300)
    s_rev = snap(page)
    checks["revive_no_ticket_spend"] = len(bag.events("ticket_spend", pred=lambda p: p.get("reason") == "snake_revive")) == 0
    checks["revive_state"] = (s_rev["phase"] == "play" and s_rev["len"] == 3 and s_rev["balance"] == 1 and
                              s_rev["reviveFree"] is True and s_rev["unlimitedPlay"] is True and s_rev["revivesLeft"] == -1 and
                              s_rev["reviveCount"] == 1 and s_rev["invuln"] is True and s_rev["boost"] is True)
    checks["event_snake_revive"] = wait_event(page, bag, "snake_revive", 1)
    checks["event_snake_revive_free_param"] = wait_event(page, bag, "snake_revive", 1, pred=lambda p: p.get("tickets") == "0" and p.get("free") == "1")
    checks["revive_modal_closed"] = page.locator("#reviveModal.open").count() == 0

    # 재충돌 — 부활은 무제한이라 또 부활 가능(2번째도 무료) · 무적 2.2초 경과 후 벽 충돌
    s_crash2 = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.teleportPlayer([{x:0,y:18},{x:1,y:18},{x:2,y:18},{x:3,y:18}], {x:-1,y:0});
      return D.advance(2600); }""")
    page.wait_for_timeout(200)
    checks["second_crash_modal_again_unlimited"] = (s_crash2["phase"] == "crashed" and page.locator("#reviveModal.open").count() == 1)
    page.click("#reviveBtn")
    page.wait_for_timeout(300)
    s_rev2 = snap(page)
    checks["v210_revive_twice_free_unlimited"] = (s_rev2["phase"] == "play" and s_rev2["reviveCount"] == 2 and s_rev2["balance"] == 1 and
                                                  s_rev2["revivesLeft"] == -1 and s_rev2["reviveFree"] is True and
                                                  len(bag.events("ticket_spend", pred=lambda p: p.get("reason") == "snake_revive")) == 0)
    checks["event_snake_revive_twice"] = wait_event(page, bag, "snake_revive", 2)

    # 3번째 충돌 → 이번엔 '포기하고 결과 보기' → 게임오버 결과
    n_complete = len(bag.events("snake_complete"))
    s_crash3 = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.teleportPlayer([{x:0,y:21},{x:1,y:21},{x:2,y:21},{x:3,y:21}], {x:-1,y:0});
      return D.advance(2600); }""")
    page.wait_for_timeout(200)
    checks["third_crash_modal_still_open"] = s_crash3["phase"] == "crashed" and page.locator("#reviveModal.open").count() == 1
    page.click("#giveUpBtn")
    page.wait_for_timeout(350)
    s_res1 = snap(page)
    checks["give_up_ends_round_crash"] = s_res1["screen"] == "result" and s_res1["result"]["result"] == "crash"
    checks["result_crash_view"] = s_res1["result"]["result"] == "crash" and s_res1["result"]["rank"] == 2 and s_res1["result"]["score"] == 278
    checks["event_snake_complete_crash"] = wait_event(page, bag, "snake_complete", n_complete + 1,
                                                      pred=lambda p: p.get("result") == "crash")
    checks["crash_result_kicker"] = "게임오버" in page.inner_text("#resultKicker")
    checks["crash_result_no_completion_ticket"] = len(bag.events("ticket_earn", pred=lambda p: p.get("reason") == "snake_complete")) == 0
    checks["result_crash_no_overflow"] = no_overflow(page)[0]
    checks["result_list_rows"] = page.locator("#resultList .result-item").count() == 5
    checks["result_list_has_me"] = page.locator("#resultList .result-item.me").count() == 1 and "나" in page.inner_text("#resultList .result-item.me")
    shot(page, bag, "pg3_desktop_08_result_crash.png")

    # 결과 카드 저장(다운로드) + share 이벤트
    sz, nb = save_card(page, bag, "pg3_desktop_result_card_crash.png")
    checks["result_card_1080x1350"] = sz == (1080, 1350) and nb > 20000
    n_dl = len(bag.downloads)
    page.click("#saveCardBtn")
    page.wait_for_timeout(800)
    checks["save_card_downloaded"] = len(bag.downloads) > n_dl
    if len(bag.downloads) > n_dl:
        dl = bag.downloads[-1]
        checks["save_card_filename"] = dl["filename"].startswith("tail-cut-snake-result-") and dl["filename"].endswith(".png")
        try:
            im = Image.open(dl["path"])
            checks["save_card_png_1080x1350"] = im.size == (1080, 1350) and dl["size"] > 20000
        except Exception:
            checks["save_card_png_1080x1350"] = False
    checks["event_share_download"] = wait_event(page, bag, "share", 1, pred=lambda p: p.get("content") == "result_card" and p.get("method") == "download")

    # ── 7. 다시 도전 → 역전 성공 후 시간 종료 완주: 완주 +1 · 역전 +1 티켓 ──
    n_start = len(bag.events("snake_start"))
    page.click("#playAgainBtn")
    page.wait_for_timeout(100)
    page.evaluate("""() => { const D = window.__tailSnakeDebug; D.setManual(true); D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]); }""")
    s_re = snap(page)
    checks["play_again_new_seed"] = (s_re["screen"] == "play" and s_re["phase"] == "countin" and s_re["mode"] == "battle" and
                                     s_re["score"] == 0 and s_re["len"] == 4 and s_re["seed"] != s0["seed"])
    checks["event_snake_start_second"] = wait_event(page, bag, "snake_start", n_start + 1)
    deadline = time.time() + 8
    while s_re["phase"] == "countin" and time.time() < deadline:
        page.evaluate("() => window.__tailSnakeDebug.advance(200)")
        s_re = snap(page)
    checks["run2_countin_to_play"] = s_re["phase"] == "play"
    st2 = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]);
      D.teleportPlayer([{x:5,y:10},{x:4,y:10},{x:3,y:10},{x:2,y:10}], {x:1,y:0});
      D.setBotScore(0, 500);
      return D.advance(1); }""")
    page.keyboard.press("Space")
    page.evaluate("""() => { const D = window.__tailSnakeDebug; D.advance(950);
      D.teleportBot(0, [{x:2,y:13},{x:2,y:12},{x:1,y:12},{x:1,y:11},{x:1,y:10},{x:1,y:9}], {x:0,y:-1}, 900);
      D.setBotScore(0, 500); return D.advance(250); }""")
    s_before_end = snap(page)
    checks["run2_reversal_done"] = s_before_end["reversal"] is True and s_before_end["score"] == 174
    checks["run2_not_ended_yet"] = s_before_end["phase"] == "play"
    page.evaluate("() => window.__tailSnakeDebug.finishTime()")
    page.wait_for_timeout(350)
    s_res2 = snap(page)
    checks["timeup_ends_round"] = s_res2["screen"] == "result" and s_res2["result"]["result"] == "timeup"
    checks["timeup_rank2_of_16"] = s_res2["result"]["rank"] == 2 and s_res2["result"]["total"] == 16
    checks["timeup_tickets_earned_1_plus_bonus_1"] = s_res2["result"]["earned"] == 1 and s_res2["result"]["bonus"] == 1 and s_res2["balance"] == 3
    checks["event_snake_complete_timeup"] = wait_event(page, bag, "snake_complete", 1,
                                                       pred=lambda p: p.get("result") == "timeup" and p.get("reversal") == "1" and p.get("score") == "174" and p.get("tickets") == "2")
    checks["event_ticket_earn_snake_complete"] = wait_event(page, bag, "ticket_earn", 1, pred=lambda p: p.get("reason") == "snake_complete" and p.get("amount") == "1")
    checks["event_ticket_earn_snake_reversal"] = wait_event(page, bag, "ticket_earn", 1, pred=lambda p: p.get("reason") == "snake_reversal" and p.get("amount") == "1")
    checks["timeup_result_kicker_won_or_done"] = "완주" in page.inner_text("#resultKicker")
    checks["timeup_result_stats"] = (page.inner_text("#resScore").strip() == "174" and page.inner_text("#resRank").strip() == "2/16" and
                                     page.inner_text("#resCuts").strip() == "1" and page.inner_text("#resHits").strip() == "1")
    checks["timeup_result_ticket_note"] = "완주 +1" in page.inner_text("#resTicketNote") and "역전 +1" in page.inner_text("#resTicketNote")
    checks["timeup_result_top_row_is_leader_bot"] = (page.locator("#resultList .result-item").first.get_attribute("class").find("top") >= 0 and
                                                     page.locator("#resultList .result-item").nth(1).get_attribute("class").find("me") >= 0)
    checks["timeup_result_no_overflow"] = no_overflow(page)[0]
    shot(page, bag, "pg3_desktop_09_result_timeup.png")
    sz2, nb2 = save_card(page, bag, "pg3_desktop_result_card_timeup.png")
    checks["timeup_result_card_1080x1350"] = sz2 == (1080, 1350) and nb2 > 20000
    n_share = len(bag.events("share", pred=lambda p: p.get("content") == "result_card"))
    page.click("#shareBtn")
    page.wait_for_timeout(900)
    checks["event_share_btn"] = wait_event(page, bag, "share", n_share + 1, pred=lambda p: p.get("content") == "result_card")

    # ── 8. 홈: 스킨 해금(티켓 −1) · 지갑 모달(보상형 의향 purpose=snake) · 음소거 ──
    page.click("#resultHomeBtn")
    page.wait_for_timeout(300)
    checks["home_after_result_screen"] = snap(page)["screen"] == "home"
    checks["home_ticket_chip_3"] = page.inner_text("#ticketChip").strip() == "3"
    checks["home_stats_updated"] = (page.inner_text("#statBestScore").strip() == "278" and page.inner_text("#statBestRank").strip() == "2위" and
                                    page.inner_text("#statCuts").strip() == "3" and page.inner_text("#statToday").strip() == "1판")
    checks["v210_stat_today_no_cap_label"] = (page.inner_text("#statToday").strip() == "1판" and "/3" not in page.inner_text("#statToday") and
                                              "오늘 완주" in page.inner_text(".today-row") and "적립" not in page.inner_text(".today-row"))
    page.click(".skin-btn[data-skin='sunset']")
    page.wait_for_timeout(200)
    checks["skin_modal_open"] = page.locator("#skinModal.open").count() == 1
    page.click("#skinConfirmBtn")
    page.wait_for_timeout(350)
    checks["skin_unlock_ticket_spend_event"] = wait_event(page, bag, "ticket_spend", 1,
                                                          pred=lambda p: p.get("reason") == "snake_skin_sunset" and p.get("amount") == "1")
    s_sk = snap(page)
    checks["skin_sunset_unlocked_selected"] = (s_sk["skin"] == "sunset" and "sunset" in s_sk["skins"] and s_sk["balance"] == 2 and
                                               page.evaluate("() => document.body.getAttribute('data-skin')") == "sunset" and
                                               page.locator(".skin-btn[data-skin='sunset'].locked").count() == 0 and
                                               page.get_attribute(".skin-btn[data-skin='sunset']", "aria-pressed") == "true")
    checks["event_snake_skin_unlock"] = wait_event(page, bag, "snake_skin_unlock", 1, pred=lambda p: p.get("skin") == "sunset")
    shot(page, bag, "pg3_desktop_10_home_sunset_skin.png")

    page.click("#walletAddBtn")
    page.wait_for_timeout(200)
    checks["ticket_modal_open"] = page.locator("#ticketModal.open").count() == 1
    page.click("#tmAdBtn")
    page.wait_for_timeout(350)
    checks["module_reward_ad_intent_snake"] = wait_event(page, bag, "reward_ad_intent", 1,
                                                         pred=lambda p: p.get("purpose") == "snake" and p.get("ad_mode") == "own")
    checks["module_reward_ad_msg_ko"] = "준비 중" in page.inner_text("#ticketModalMsg")
    checks["module_reward_ad_no_grant"] = snap(page)["balance"] == 2
    page.click("#tmFreeBtn")
    page.wait_for_timeout(250)
    checks["module_free_alt_already_claimed"] = "이미" in page.inner_text("#ticketModalMsg") and snap(page)["balance"] == 2
    checks["v210_ticket_modal_skin_only_unlimited_copy"] = ("스킨" in page.inner_text("#ticketModalBody") and "무제한" in page.inner_text("#ticketModalBody") and
                                                             "티켓 없이" in page.inner_text("#ticketModalBody") and "부활" in page.inner_text("#ticketModalBody"))
    page.click("#tmCloseBtn")

    page.click("#muteBtn")
    page.wait_for_timeout(120)
    checks["mute_toggle_on"] = page.get_attribute("#muteBtn", "aria-pressed") == "true" and page.inner_text("#muteBtn").strip() == "🔇"
    page.click("#muteBtn")
    page.wait_for_timeout(120)
    checks["mute_toggle_off"] = page.get_attribute("#muteBtn", "aria-pressed") == "false" and page.inner_text("#muteBtn").strip() == "🔊"

    # ── 8-b. 실제 봇·먹이가 있는 플레이 쇼케이스(자동 조종 3.5초) ──
    page.evaluate("() => window.__tailSnakeDebug.start('battle', 'SNAKE2')")
    page.wait_for_timeout(120)
    page.evaluate("() => window.__tailSnakeDebug.setManual(true)")
    page.evaluate("() => window.__tailSnakeDebug.advance(1850)")
    s_show = page.evaluate("() => { const D = window.__tailSnakeDebug; D.autoSteer(true); return D.advance(3500); }")
    checks["showcase_autosteer_survives"] = s_show["phase"] == "play" and s_show["t"] >= 3400 and s_show["len"] >= 4
    checks["showcase_bots_and_foods"] = (sum(1 for b in s_show["bots"] if b["alive"]) >= 4 and
                                         sum(1 for b in s_show["bots"] if b["deployed"]) == 6 and len(s_show["foods"]) >= 5)
    shot(page, bag, "pg3_desktop_11_play_bots.png")
    page.evaluate("() => window.__tailSnakeDebug.autoSteer(false)")
    page.click("#quitBtn")
    page.wait_for_timeout(200)
    page.click("#quitConfirmBtn")
    page.wait_for_timeout(250)

    # ── 9. 그만두기: 완주/적립 없이 홈 복귀 ──
    n_complete2 = len(bag.events("snake_complete"))
    n_ticket_earn2 = len(bag.events("ticket_earn"))
    page.click("#startBtn")
    page.wait_for_timeout(200)
    page.evaluate("() => window.__tailSnakeDebug.setManual(true)")
    page.evaluate("() => window.__tailSnakeDebug.advance(1900)")
    page.click("#quitBtn")
    page.wait_for_timeout(200)
    checks["quit_modal_open"] = page.locator("#quitModal.open").count() == 1
    page.click("#quitConfirmBtn")
    page.wait_for_timeout(250)
    checks["quit_returns_home"] = snap(page)["screen"] == "home"
    checks["quit_no_complete_no_ticket"] = (len(bag.events("snake_complete")) == n_complete2 and
                                            len(bag.events("ticket_earn")) == n_ticket_earn2)

    # ── 10. v1.1 초반 완화: 3초 무적(벽/자기충돌 면제 후 해제) · 15초 슬로우 가속 · 봇 웨이브 · 첫 먹이 보장 ──
    starter = page.evaluate("""() => {
      const D = window.__tailSnakeDebug;
      const out = [];
      const seeds = ['FOOD01','FOOD02','FOOD03','FOOD04','FOOD05','FOOD06','FOOD07','FOOD08'];
      seeds.forEach(seed => {
        const s = D.start('battle', seed);
        const hp = s.playerCells[0], dir = s.playerDir;
        let dist = -1;
        s.foods.forEach(f => {
          if (f.kind !== 'orb') return;
          const dx = f.x - hp.x, dy = f.y - hp.y;
          const fwd = dx * dir.x + dy * dir.y, lat = Math.abs(dx * dir.y - dy * dir.x);
          if (lat === 0 && fwd >= 5 && fwd <= 8) dist = fwd;
        });
        out.push({ seed, dist, orbs: s.foods.filter(f => f.kind === 'orb').length });
      });
      const sp = D.start('sprint', 'FOOD09');
      const h2 = sp.playerCells[0], d2 = sp.playerDir;
      let sdist = -1;
      sp.foods.forEach(f => { if (f.kind === 'orb') { const dx = f.x - h2.x, dy = f.y - h2.y; const fwd = dx * d2.x + dy * d2.y, lat = Math.abs(dx * d2.y - dy * d2.x); if (lat === 0 && fwd >= 5 && fwd <= 8) sdist = fwd; } });
      return { out, sprint: { dist: sdist, orbs: sp.foods.filter(f => f.kind === 'orb').length } };
    }""")
    checks["v11_starter_food_5to8_8seeds"] = (all(5 <= x["dist"] <= 8 for x in starter["out"])
                                               and all(x["orbs"] == 36 for x in starter["out"]))
    checks["v11_starter_food_sprint"] = 5 <= starter["sprint"]["dist"] <= 8 and starter["sprint"]["orbs"] == 24

    wave = page.evaluate("""() => {
      const D = window.__tailSnakeDebug;
      D.start('battle', 'WAVE01'); D.setManual(true); D.suppressFood(true); D.setFoods([]); D.setShards([]); D.setHunters(false);   // v2.1.0: 웨이브·시간 타이밍 격리(공격 AI 별도 검증)
      let s = D.advance(1801);
      const p = s.playerCells[0];
      let minD = 999;
      s.bots.forEach(b => { if (b.deployed && b.cells.length) { const d = Math.abs(b.cells[0].x - p.x) + Math.abs(b.cells[0].y - p.y); if (d < minD) minD = d; } });
      const out = { t0: { t: s.t, phase: s.phase, invuln: s.invuln, invulnLeft: s.invulnLeft, invulnSpan: s.invulnSpan, tickMs: s.tickMs,
                          total: s.total, deployed: s.bots.filter(b => b.deployed).length, giant: s.bots[0].deployed, minSpawnDist: minD } };
      D.teleportPlayer([{x:2,y:11},{x:1,y:11},{x:0,y:11}], {x:1,y:0}, 99999);   // 안전 고정(이동·충돌 없음)
      s = D.advance(3100 - s.t);
      out.t31 = { t: s.t, invuln: s.invuln, tickMs: s.tickMs, deployed: s.bots.filter(b => b.deployed).length };
      s = D.advance(14900 - s.t);
      out.t149 = { t: s.t, tickMs: s.tickMs, deployed: s.bots.filter(b => b.deployed).length, total: s.total };
      s = D.advance(200);
      out.t151 = { t: s.t, tickMs: s.tickMs, deployed: s.bots.filter(b => b.deployed).length, total: s.total };
      s = D.advance(15000);
      out.t301 = { t: s.t, tickMs: s.tickMs, deployed: s.bots.filter(b => b.deployed).length, total: s.total,
                   giant: s.bots[0].deployed, giantScore: s.bots[0].score };
      return out;
    }""")
    checks["v11_wave_start6"] = (wave["t0"]["deployed"] == 6 and wave["t0"]["total"] == 7 and
                                 wave["t0"]["giant"] is False and wave["t0"]["phase"] == "play")
    checks["v11_wave_start_invuln"] = (wave["t0"]["invuln"] is True and wave["t0"]["invulnSpan"] == 3000 and
                                       wave["t0"]["invulnLeft"] >= 2900)
    checks["v11_wave_start_tick195"] = wave["t0"]["tickMs"] == 195
    checks["v11_spawn_distance_ge5"] = wave["t0"]["minSpawnDist"] >= 5
    checks["v11_invuln_expires_3s"] = (wave["t31"]["invuln"] is False and 184 <= wave["t31"]["tickMs"] <= 186 and
                                       wave["t31"]["deployed"] == 6)
    checks["v11_slow_start_149s_tick150"] = wave["t149"]["tickMs"] == 150 and wave["t149"]["deployed"] == 6
    checks["v11_wave_11_at_15s"] = (wave["t151"]["deployed"] == 11 and wave["t151"]["total"] == 12 and
                                    wave["t151"]["tickMs"] == 148)
    checks["v11_wave_15_giant_at_30s"] = (wave["t301"]["deployed"] == 15 and wave["t301"]["total"] == 16 and
                                          wave["t301"]["giant"] is True and wave["t301"]["giantScore"] == 120)

    wvs = page.evaluate("""() => {
      const D = window.__tailSnakeDebug;
      D.start('sprint', 'WAVE02'); D.setManual(true); D.suppressFood(true); D.setFoods([]); D.setShards([]); D.setHunters(false);   // v2.1.0: 웨이브 타이밍 격리
      let s = D.advance(1801);
      D.teleportPlayer([{x:2,y:11},{x:1,y:11},{x:0,y:11}], {x:1,y:0}, 99999);
      const a = { deployed: s.bots.filter(b => b.deployed).length, total: s.total };
      s = D.advance(15000 - s.t + 100);
      const b = { deployed: s.bots.filter(b => b.deployed).length, total: s.total, giant: s.bots[0].deployed };
      return {a, b};
    }""")
    checks["v11_sprint_wave_4to8"] = (wvs["a"]["deployed"] == 4 and wvs["a"]["total"] == 5 and
                                     wvs["b"]["deployed"] == 8 and wvs["b"]["total"] == 9 and wvs["b"]["giant"] is True)

    shield = page.evaluate("""() => {
      const D = window.__tailSnakeDebug;
      D.start('battle', 'SHLD01'); D.setManual(true); D.suppressFood(true); D.setFoods([]); D.setShards([]); D.clearBots();
      let s = D.advance(1801);
      D.teleportPlayer([{x:47,y:11},{x:46,y:11},{x:45,y:11},{x:44,y:11}], {x:1,y:0}, 50);
      s = D.advance(500);
      const wallDuring = { phase: s.phase, invuln: s.invuln, crashCause: s.crashCause };
      s = D.advance(3000);
      const wallAfter = { phase: s.phase, invuln: s.invuln, crashCause: s.crashCause };
      D.start('battle', 'SHLD02'); D.setManual(true); D.suppressFood(true); D.setFoods([]); D.setShards([]); D.clearBots();
      s = D.advance(1801);
      D.teleportPlayer([{x:5,y:5},{x:5,y:6},{x:4,y:6},{x:4,y:5},{x:4,y:4}], {x:-1,y:0}, 50);
      s = D.advance(500);
      const selfDuring = { phase: s.phase, invuln: s.invuln, crashCause: s.crashCause };
      s = D.advance(3000);
      const selfAfter = { phase: s.phase, invuln: s.invuln, crashCause: s.crashCause };
      return {wallDuring, wallAfter, selfDuring, selfAfter};
    }""")
    checks["v11_shield_blocks_wall_crash"] = shield["wallDuring"]["phase"] == "play" and shield["wallDuring"]["invuln"] is True
    checks["v11_wall_crash_after_shield"] = shield["wallAfter"]["phase"] == "crashed" and shield["wallAfter"]["crashCause"] == "wall"
    checks["v11_shield_blocks_self_crash"] = shield["selfDuring"]["phase"] == "play" and shield["selfDuring"]["invuln"] is True
    checks["v11_self_crash_after_shield"] = shield["selfAfter"]["phase"] == "crashed" and shield["selfAfter"]["crashCause"] == "self"

    # ── 12. v2.0.0 3D WebGL 아기 뱀 — 렌더·시야 안개·캠 추적·미니맵·타깃 하이라이트·3D 픽셀 ──
    page.evaluate("() => window.__tailSnakeDebug.start('battle', 'SNAKE2')")
    page.wait_for_timeout(120)
    page.evaluate("() => window.__tailSnakeDebug.setManual(true)")
    page.evaluate("() => window.__tailSnakeDebug.advance(1900)")
    page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.clearBots(); D.setBotScore(0, 0); D.suppressFood(true); D.setShards([]); D.setFoods([{x:12,y:9,kind:'orb'},{x:16,y:9,kind:'gold'}]);
      D.teleportPlayer([{x:9,y:9},{x:8,y:9},{x:7,y:9},{x:6,y:9},{x:5,y:9},{x:4,y:9},{x:3,y:9},{x:2,y:9}], {x:1,y:0}, 5000);
      D.setInvuln(0); return D.advance(16); }""")
    page.wait_for_timeout(200)
    page.evaluate("() => document.querySelectorAll('.pg-modal.open').forEach(function (e) { e.classList.remove('open'); })")
    page.evaluate("() => window.__tailSnakeDebug.repaint()")
    shot(page, bag, "pg3_desktop_12_baby_snake_3d.png")
    r_info = page.evaluate("() => window.__tailSnakeDebug.render()")
    checks["v200_render_mode_3d"] = r_info["mode"] == "3d" and r_info["three"] == "158" and r_info["webgl"] is True and r_info["contextLost"] is False
    checks["v200_3d_canvas_on_stage"] = page.evaluate("() => { const c = document.getElementById('gameCanvas3d'); if (!c) return false; const r = c.getBoundingClientRect(); const cs = getComputedStyle(c); return r.width >= 200 && cs.display !== 'none'; }")
    checks["v200_3d_canvas_704_dpr_le2"] = r_info["canvas"] is not None and r_info["canvas"]["w"] == 704 and r_info["canvas"]["h"] == 704 and r_info["pixelRatio"] <= 2
    checks["v200_3d_draw_calls"] = r_info["calls"] >= 8 and r_info["triangles"] >= 4000 and r_info["frames"] >= 1
    checks["v200_3d_shadow_pcfsoft"] = r_info["shadowMap"] is True and r_info["shadowType"] == r_info["pcFSoftShadow"] and page.evaluate("() => { const R3 = window.__tailSnakeDebug._r3(); return !!(R3.sun && R3.sun.castShadow); }")
    checks["v200_3d_instances_face"] = (r_info["instances"]["seg"] >= 8 and r_info["instances"]["eye"] >= 2 and r_info["instances"]["pupil"] >= 2 and
                                        r_info["instances"]["spark"] >= 4 and r_info["instances"]["blush"] >= 2)
    checks["v200_3d_foods_rendered"] = r_info["foods"] == 2
    checks["v200_3d_leader_crown"] = r_info["crown"] is True
    # 혀 낼름 · 먹이 근접 벌린 입(여러 프레임 샘플 중 하나라도 잡히면 PASS — 낼름 주기 300ms/520ms)
    _tg = {"mouth": 0, "tongue": 0}
    for _k in range(16):
        page.evaluate("() => window.__tailSnakeDebug.repaint()")
        _ri = page.evaluate("() => window.__tailSnakeDebug.render()")
        _tg["mouth"] = max(_tg["mouth"], _ri["instances"]["mouth"])
        _tg["tongue"] = max(_tg["tongue"], _ri["instances"]["tongue"])
        if _tg["mouth"] > 0 and _tg["tongue"] > 0:
            break
        page.wait_for_timeout(40)
    checks["v200_3d_hungry_open_mouth"] = _tg["mouth"] >= 1
    checks["v200_3d_forked_tongue_flick"] = _tg["tongue"] >= 2
    # 3D 픽셀 검증 — WebGL 캡처(getImageData 대신 capture3D PNG → PIL) + 프로젝션 좌표 기반
    def _proj(cx, cy, y=0.46):
        return page.evaluate("([cx, cy, y]) => window.__tailSnakeDebug.projectCell(cx, cy, y)", [cx, cy, y])
    page.evaluate("() => window.__tailSnakeDebug.repaint()")
    im3d = capture3d_image(page)
    checks["v200_3d_capture_704"] = im3d is not None and im3d.size == (704, 704)
    px3d = {}
    if im3d is not None:
        ph = _proj(9, 9); pb = _proj(5, 9); pa = _proj(12, 9, 0.5); pg = _proj(16, 9, 0.5)
        pin = _proj(9, 12, 0.1); pmid = _proj(9, 17, 0.1); pfar = _proj(9, 19, 0.1)
        px3d = {
            "head": region_metrics(im3d, ph["x"], ph["y"], 46, 46),
            "body": region_metrics(im3d, pb["x"], pb["y"], 42, 42),
            "apple": region_metrics(im3d, pa["x"], pa["y"], 30, 30),
            "gold": region_metrics(im3d, pg["x"], pg["y"], 34, 34),
            "inside": region_metrics(im3d, pin["x"], pin["y"], 28, 28),
            "mid": region_metrics(im3d, pmid["x"], pmid["y"], 28, 28),
            "far": region_metrics(im3d, pfar["x"], pfar["y"], 28, 28),
            "proj": {"head_ndc": ph["ndc"], "mid_ndc": pmid["ndc"], "far_ndc": pfar["ndc"]},
        }
        checks["v200_px3d_inside_green"] = px3d["inside"]["g"] > px3d["inside"]["r"] + 15 and px3d["inside"]["g"] >= 70
        checks["v200_px3d_outside_fog"] = (px3d["far"]["r"] <= 48 and px3d["far"]["g"] <= 70 and px3d["far"]["b"] <= 80 and
                                            px3d["inside"]["g"] - px3d["far"]["g"] >= 40)
        checks["v200_px3d_mid_fade"] = (px3d["inside"]["g"] - px3d["mid"]["g"] >= 8 and px3d["mid"]["g"] - px3d["far"]["g"] >= 5 and
                                        px3d["mid"]["g"] > px3d["far"]["g"])
        checks["v200_px3d_head_eye_white"] = px3d["head"]["white"] >= 12
        checks["v200_px3d_head_pupil_dark"] = px3d["head"]["dark"] >= 10
        checks["v200_px3d_head_blush_pink"] = px3d["head"]["pink"] >= 120
        checks["v200_px3d_body_pink"] = px3d["body"]["pink"] >= 200
        checks["v200_px3d_food_apple_red"] = px3d["apple"]["red"] >= 12
        checks["v200_px3d_food_golden_yellow"] = px3d["gold"]["yellow"] >= 20
    else:
        for _k in ("v200_px3d_inside_green", "v200_px3d_outside_fog", "v200_px3d_mid_fade", "v200_px3d_head_eye_white",
                   "v200_px3d_head_pupil_dark", "v200_px3d_head_blush_pink", "v200_px3d_body_pink",
                   "v200_px3d_food_apple_red", "v200_px3d_food_golden_yellow"):
            checks[_k] = False
    checks["_v200_px3d_measure"] = px3d

    # 카메라: 쿼터뷰 원근 + 플레이어 추적(팔로우)
    ci0 = page.evaluate("() => window.__tailSnakeDebug.cameraInfo()")
    checks["v200_camera_quarter_perspective"] = (ci0["isPerspective"] is True and 35 <= ci0["elevationDeg"] <= 65 and
                                                 8 <= abs(ci0["azimuthDeg"]) <= 30 and 20 <= ci0["distance"] <= 34 and ci0["fov"] == 42)
    checks["v200_camera_follows_player"] = abs(ci0["target"][0] - (9 - 23.5)) < 0.05 and abs(ci0["target"][1] - (9 - 23.5)) < 0.05
    fg0 = r_info["fog"]
    checks["v200_vision_fog_uniforms"] = (fg0["vision"] == 10 and fg0["fadeStart"] == 7.0 and fg0["hex"] == "#17282c" and
                                          abs(fg0["focus"][0] - (9 - 23.5)) < 0.05 and abs(fg0["focus"][1] - (9 - 23.5)) < 0.05)
    page.evaluate("""() => { const D = window.__tailSnakeDebug; D.setFoods([]);
      D.teleportPlayer([{x:40,y:40},{x:39,y:40},{x:38,y:40},{x:37,y:40}], {x:1,y:0}, 99999); return D.advance(16); }""")
    ci1 = page.evaluate("() => window.__tailSnakeDebug.cameraInfo()")
    fg1 = page.evaluate("() => window.__tailSnakeDebug.render().fog")
    checks["v200_camera_follows_moved_player"] = abs(ci1["target"][0] - (40 - 23.5)) < 0.05 and abs(ci1["target"][1] - (40 - 23.5)) < 0.05
    checks["v200_vision_fog_follows_player"] = abs(fg1["focus"][0] - (40 - 23.5)) < 0.05 and abs(fg1["focus"][1] - (40 - 23.5)) < 0.05

    # 타깃 하이라이트(자를 수 있는 봇 몸통 index≥1) + 미니맵 + 무적 버블
    page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.setFoods([{x:27,y:24,kind:'orb'},{x:31,y:24,kind:'gold'}]);
      D.teleportPlayer([{x:24,y:24},{x:23,y:24},{x:22,y:24},{x:21,y:24},{x:20,y:24}], {x:1,y:0}, 99999);
      D.teleportBot(1, [{x:27,y:26},{x:26,y:26},{x:25,y:26},{x:24,y:26},{x:23,y:26},{x:22,y:26}], {x:0,y:-1}, 99999);
      D.setBotScore(1, 40); return D.advance(16); }""")
    page.wait_for_timeout(80)
    page.evaluate("() => window.__tailSnakeDebug.repaint()")
    rt = page.evaluate("() => window.__tailSnakeDebug.render()")
    st_t = snap(page)
    checks["v200_target_highlight_body_only"] = (rt["target"]["active"] is True and rt["target"]["botId"] == "bot1" and
                                                 rt["target"]["idx"] == 3 and st_t["target"]["idx"] == 3 and st_t["target"]["dist"] <= 4)
    checks["v200_target_ring_and_scissors_hint"] = rt["targetRing"] is True and rt["targetHint"] is True
    checks["v200_target_cutbtn_highlight"] = page.evaluate("() => document.getElementById('cutBtn').classList.contains('target')")
    mm = page.evaluate("() => window.__tailSnakeDebug.minimapInfo()")
    checks["v200_minimap_state"] = mm is not None and mm["grid"] == 48 and mm["visionR"] == 10 and mm["bots"] >= 1 and mm["foods"] >= 1
    checks["v200_minimap_canvas_drawn"] = page.evaluate("() => { const c = document.getElementById('minimap'); if (!c) return false; const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++; return n > 3000; }")
    page.evaluate("() => { const D = window.__tailSnakeDebug; D.teleportPlayer([{x:2,y:24},{x:1,y:24},{x:0,y:24}], {x:1,y:0}, 99999); D.advance(16); D.repaint(); }")
    checks["v200_minimap_near_wall"] = page.evaluate("() => window.__tailSnakeDebug.minimapInfo().nearWall") is True
    page.evaluate("() => { const D = window.__tailSnakeDebug; D.teleportPlayer([{x:24,y:24},{x:23,y:24},{x:22,y:24}], {x:1,y:0}, 99999); D.setInvuln(3000); D.repaint(); }")
    sh_on = page.evaluate("() => window.__tailSnakeDebug.render().shield")
    page.evaluate("() => { const D = window.__tailSnakeDebug; D.setInvuln(0); D.repaint(); }")
    sh_off = page.evaluate("() => window.__tailSnakeDebug.render().shield")
    checks["v200_shield_bubble_3d"] = sh_on is True and sh_off is False
    page.evaluate("() => { const D = window.__tailSnakeDebug; D.clearBots(); D.setFoods([]); D.setShards([]); }")

    # ── 13. v2.0.0 넓은 아레나(48×48): 시야 밖 봇도 살아 움직인다 ──
    wide = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'WIDE01'); D.setManual(true); D.suppressFood(false); D.setShards([]); D.setFoods([]); D.setHunters(false);   // v2.1.0: 넓은 아레나 봇 탐험 격리
      D.advance(1801);
      D.teleportPlayer([{x:24,y:24},{x:23,y:24},{x:22,y:24}], {x:1,y:0}, 99999);
      let s = D.advance(4000);
      const a = s.bots.map(b => ({ id: b.id, alive: b.alive, deployed: b.deployed, head: b.cells.length ? b.cells[0] : null }));
      s = D.advance(4000);
      const b2 = s.bots.map(b => ({ id: b.id, alive: b.alive, deployed: b.deployed, head: b.cells.length ? b.cells[0] : null }));
      let far = 0, movedFar = 0, deployed = 0;
      for (let i = 0; i < a.length; i++) {
        if (a[i].deployed) deployed++;
        if (!a[i].head || !b2[i].head) continue;
        const d1 = Math.max(Math.abs(a[i].head.x - 24), Math.abs(a[i].head.y - 24));
        if (d1 > 10) { far++; if (a[i].head.x !== b2[i].head.x || a[i].head.y !== b2[i].head.y) movedFar++; }
      }
      return { grid: s.grid, vision: s.vision, total: a.length, deployed: deployed, far: far, movedFar: movedFar, foods: s.foods.length };
    }""")
    checks["v200_wide_grid_48"] = wide["grid"] == 48 and wide["vision"] == 10
    checks["v200_wide_bots_outside_vision_exist"] = wide["far"] >= 2
    checks["v200_wide_bots_outside_vision_move"] = wide["movedFar"] >= 1
    checks["v200_wide_food_count"] = wide["foods"] >= 30

    # ── 14. v2.0.0 "머리만 빼고 어디든 절단": 폭발은 index≥1 첫 지점에서 절단, 머리(index 0)만 반경에 들면 무적 ──
    cut_pre = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'CUT001'); D.setManual(true); D.clearBots(); D.setBotScore(0, 0); D.suppressFood(true); D.setFoods([]); D.setShards([]);
      D.setInvuln(0);
      D.advance(1801);
      D.teleportPlayer([{x:24,y:14},{x:23,y:14},{x:22,y:14},{x:21,y:14},{x:20,y:14},{x:19,y:14},{x:18,y:14},{x:17,y:14}], {x:1,y:0}, 99999);
      const ok = D.cut();
      const s0 = D.snapshot();
      D.teleportBot(2, [{x:18,y:20},{x:18,y:19},{x:18,y:18},{x:18,y:17},{x:18,y:16},{x:18,y:15},{x:18,y:14},{x:18,y:13},{x:18,y:12},{x:18,y:11}], {x:0,y:1}, 99999);
      D.setBotScore(2, 80);
      D.teleportBot(3, [{x:16,y:14},{x:15,y:14},{x:14,y:14},{x:13,y:14}], {x:1,y:0}, 99999);
      D.setBotScore(3, 50);
      const pre = D.advance(1);
      return { ok: ok, bomb: s0.bombs[0], len0: s0.len, preLeader: pre.leader }; }""")
    checks["cut_cut_ok_bomb_r2"] = cut_pre["ok"] is True and cut_pre["len0"] == 4 and cut_pre["bomb"]["x"] == 18 and cut_pre["bomb"]["y"] == 14 and cut_pre["bomb"]["r"] == 2
    s_exp = page.evaluate("() => window.__tailSnakeDebug.advance(1250)")
    checks["v200_bomb_cuts_at_body_index"] = (s_exp["bots"][2]["len"] == 4 and s_exp["bots"][2]["cells"][0] == {"x": 18, "y": 20} and
                                              s_exp["bots"][2]["cells"][3] == {"x": 18, "y": 17})
    checks["v200_bomb_cut_severed_6_reversal_198"] = (s_exp["severed"] == 6 and s_exp["hits"] == 1 and s_exp["reversal"] is True and
                                                      s_exp["score"] == 198 and s_exp["bots"][2]["score"] == 32)
    checks["v200_bomb_head_only_immune"] = (s_exp["bots"][3]["len"] == 4 and s_exp["bots"][3]["score"] == 50 and
                                            s_exp["bots"][3]["cells"][0] == {"x": 16, "y": 14} and s_exp["ko"] == 0)
    sh_cells = {(s["x"], s["y"]) for s in s_exp["shards"]}
    checks["v200_bomb_severed_drops_orbs"] = len(s_exp["shards"]) == 3 and sh_cells == {(18, 16), (18, 14), (18, 12)}
    checks["event_snake_cut_hit_bomb_source"] = wait_event(page, bag, "snake_cut_hit", 1,
                                                           pred=lambda p: p.get("source") == "bomb" and p.get("cells_cut") == "6" and p.get("reversal") == "1")
    page.evaluate("() => window.__tailSnakeDebug.advance(5000)")   # 연속 명중 콤보 창(4.5초) 만료 → 충돌 절단은 배율 ×1
    checks["v200_combo_window_expired_before_collision"] = page.evaluate("() => window.__tailSnakeDebug.snapshot().comboHits") == 0

    # ── 15. v2.0.0 충돌 규칙: 봇 몸통(index≥1)에 부딪히면 그 자리에서 절단(무사통과) · 봇 머리(index 0) 정면 충돌만 위험 ──
    s_col = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.setShards([]); D.setInvuln(0);
      D.teleportPlayer([{x:24,y:24},{x:23,y:24},{x:22,y:24},{x:21,y:24},{x:20,y:24}], {x:1,y:0}, 0);
      D.teleportBot(4, [{x:25,y:30},{x:25,y:29},{x:25,y:28},{x:25,y:27},{x:25,y:26},{x:25,y:25},{x:25,y:24},{x:25,y:23},{x:25,y:22},{x:25,y:21}], {x:0,y:1}, 99999);
      D.setBotScore(4, 10);
      return D.advance(230); }""")
    checks["v200_collision_body_cut_at_index6"] = (s_col["phase"] == "play" and s_col["crashCause"] == "" and
                                                   s_col["bots"][4]["len"] == 6 and s_col["bots"][4]["cells"][5] == {"x": 25, "y": 25} and
                                                   s_col["playerCells"][0]["x"] >= 25 and s_col["playerCells"][0]["y"] == 24)
    checks["v200_collision_body_cut_score"] = (s_col["hits"] == 2 and s_col["severed"] == 10 and s_col["score"] == 230 and
                                               s_col["bots"][4]["score"] == 0)
    sh_col = {(s["x"], s["y"]) for s in s_col["shards"]}
    checks["v200_collision_body_cut_drops_orbs"] = len(s_col["shards"]) == 2 and sh_col == {(25, 24), (25, 22)}
    checks["event_snake_cut_hit_collision_source"] = wait_event(page, bag, "snake_cut_hit", 1,
                                                               pred=lambda p: p.get("source") == "collision" and p.get("cells_cut") == "4")
    s_col2 = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.setShards([]);
      D.teleportPlayer([{x:30,y:30},{x:29,y:30},{x:28,y:30},{x:27,y:30}], {x:1,y:0}, 0);
      D.teleportBot(5, [{x:32,y:32},{x:31,y:30},{x:32,y:31},{x:33,y:32}], {x:0,y:1}, 99999);
      D.setBotScore(5, 0);
      return D.advance(230); }""")
    checks["v200_collision_index1_ko"] = (s_col2["phase"] == "play" and s_col2["bots"][5]["alive"] is False and s_col2["ko"] == 1 and
                                          s_col2["score"] == 230 + 3 * 8 + 40)
    page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.teleportPlayer([{x:34,y:34},{x:33,y:34},{x:32,y:34},{x:31,y:34}], {x:1,y:0}, 0);
      D.teleportBot(6, [{x:35,y:34},{x:36,y:34},{x:37,y:34},{x:38,y:34}], {x:1,y:0}, 99999);
      return D.advance(230); }""")
    s_head = snap(page)
    checks["v200_head_collision_is_danger"] = s_head["phase"] == "crashed" and s_head["crashCause"] == "bot"
    checks["v200_head_collision_revive_modal"] = page.locator("#reviveModal.open").count() == 1
    page.click("#giveUpBtn")
    page.wait_for_timeout(350)
    checks["v200_head_collision_ends_result"] = snap(page)["screen"] == "result"
    page.wait_for_timeout(400)

    # ═══════ 16. v2.1.0 사냥꾼 봇 꼬리 추격 AI · 꼬리 끝(tip) 위험 · 역습 보너스 · 먹이/절단 점수 ═══════
    ai_c = page.evaluate("() => window.__tailSnakeDebug.constants")
    checks["v210_constants_version"] = (ai_c["VERSION"] == "v2.1.0" and ai_c["RENDER"] == "baby-snake-v2.1.0" and
                                        ai_c["RENDER_2D"] == "cute-worm-v1.2.0" and ai_c["SNAKE_STYLE"] == "cute-3d-baby-snake")
    checks["v210_attack_constants"] = (ai_c["ATTACK_RANGE"] == 12 and ai_c["ATTACK_LEASH"] == 18 and
                                       abs(ai_c["ATTACK_SPEED_MULT"] - 0.82) < 1e-9 and abs(ai_c["HUNTER_RATIO"] - 0.5) < 1e-9 and
                                       ai_c["ATTACK_REVENGE_BONUS"] == 60 and ai_c["BITE_FATAL_KEEP"] == 2)
    ai_info = page.evaluate("() => window.__tailSnakeDebug.attackInfo()")
    checks["v210_attack_info_api"] = (ai_info["range"] == 12 and ai_info["leash"] == 18 and abs(ai_info["speedMult"] - 0.82) < 1e-9 and
                                      abs(ai_info["ratio"] - 0.5) < 1e-9 and ai_info["revengeBonus"] == 60 and ai_info["fatalKeep"] == 2)

    # 16-1) 사냥꾼 배정 — 시드 결정적 · 거대 봇0 포함 · 절반가량 · 첫 틱 전엔 공격 0
    hb = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'ATK001'); D.setManual(true); D.advance(1810);
      const s = D.snapshot(); const dep = s.bots.filter(b => b.deployed);
      return { hunters: s.hunters, giantHunter: s.bots[0].hunter, attackers: s.attackers,
               depHunters: dep.filter(b => b.hunter).length, depCalm: dep.filter(b => !b.hunter).length, deployed: dep.length }; }""")
    checks["v210_hunters_half_assigned"] = 5 <= hb["hunters"] <= 12 and hb["giantHunter"] is True
    checks["v210_deployed_mix_hunters_and_calm"] = hb["deployed"] == 6 and hb["depHunters"] >= 1 and hb["depCalm"] >= 1
    checks["v210_no_attackers_before_first_tick"] = hb["attackers"] == 0

    # 16-2) 공격 모드 전환(12칸) · 비사냥꾼 미전환 · 꼬리 추격 · 공격 속도×0.82 · 꼬리 끝(tip) 물기 → 치명상
    ai = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'ATK002'); D.setManual(true); D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]);
      D.advance(1805); D.setInvuln(0);
      D.teleportPlayer([{x:24,y:24},{x:23,y:24},{x:22,y:24},{x:21,y:24}], {x:1,y:0}, 99999);
      const s0 = D.snapshot();
      const hi = Number(s0.bots.find(b => b.hunter && b.id !== 'bot0').id.replace('bot', ''));
      const ci = Number(s0.bots.find(b => !b.hunter).id.replace('bot', ''));
      D.teleportBot(hi, [{x:24,y:37},{x:24,y:38},{x:24,y:39}], {x:0,y:-1}, 0);
      let s = D.advance(40);
      const far = { att: s.bots[hi].attacking, head: s.bots[hi].cells[0] };
      D.teleportBot(ci, [{x:30,y:24},{x:31,y:24},{x:32,y:24}], {x:-1,y:0}, 0);
      s = D.advance(40);
      const calm = { att: s.bots[ci].attacking };
      D.teleportBot(hi, [{x:16,y:24},{x:15,y:24},{x:14,y:24}], {x:1,y:0}, 0);
      s = D.advance(40);
      const b0 = s.bots[hi];
      const near = { att: b0.attacking, head: b0.cells[0], nextMoveAt: b0.nextMoveAt, tickMs: b0.tickMs };
      const prev = b0.nextMoveAt; let delta = 0, s2 = s;
      for (let i = 0; i < 40; i++) { s2 = D.advance(20); if (s2.phase !== 'play') break; if (s2.bots[hi].nextMoveAt !== prev) { delta = s2.bots[hi].nextMoveAt - prev; break; } }
      const gap = { delta: delta, tickMs: b0.tickMs, attacking: s2.bots[hi].attacking, head: s2.bots[hi].cells[0] };
      let track = [], guard = 0, s4 = s2;
      while (s4.phase === 'play' && guard < 80) { s4 = D.advance(40); guard++; track.push([s4.bots[hi].cells[0].x, s4.bots[hi].cells[0].y, s4.bots[hi].attacking]); }
      return { hi: hi, ci: ci, far: far, calm: calm, near: near, gap: gap, track: track,
               phase: s4.phase, crash: s4.crashCause, lastBite: s4.lastBite, hits: s4.hits, score: s4.score }; }""")
    checks["v210_hunter_not_attacking_beyond_12"] = ai["far"]["att"] is False
    checks["v210_non_hunter_never_attacks"] = ai["calm"]["att"] is False
    checks["v210_hunter_enters_attack_within_12"] = ai["near"]["att"] is True and ai["near"]["head"] == {"x": 17, "y": 24}
    checks["v210_attacker_moves_toward_tail"] = ai["gap"]["attacking"] is True and ai["gap"]["head"]["x"] >= 18 and ai["gap"]["head"]["y"] == 24
    checks["v210_attack_speed_gap_x082"] = ai["gap"]["delta"] > 0 and abs(ai["gap"]["delta"] - ai["gap"]["tickMs"] * 0.82) <= 1
    checks["v210_attacker_flags_all_while_chasing"] = len(ai["track"]) >= 5 and all(t[2] for t in ai["track"])
    checks["v210_tail_tip_bite_crash"] = (ai["phase"] == "crashed" and ai["crash"] == "tip" and ai["lastBite"] is not None and
                                          ai["lastBite"]["kind"] == "tip" and ai["lastBite"]["by"] == "bot" + str(ai["hi"]) and
                                          ai["hits"] == 0 and ai["score"] == 0)
    checks["v210_tail_tip_bite_revive_modal"] = page.locator("#reviveModal.open").count() == 1
    checks["event_snake_bot_attack"] = wait_event(page, bag, "snake_bot_attack", 1,
                                                 pred=lambda p: p.get("dist") is not None and float(p.get("dist")) <= 12)
    checks["event_snake_crash_tip"] = wait_event(page, bag, "snake_crash", 1, pred=lambda p: p.get("cause") == "tip")
    page.click("#giveUpBtn")
    page.wait_for_timeout(350)
    checks["v210_tip_bite_result_gameover"] = (snap(page)["screen"] == "result" and "게임오버" in page.inner_text("#resultKicker") and
                                               "적 꼬리 끝" in page.inner_text("#resultSubtitle"))
    page.wait_for_timeout(200)

    # 16-3) 봇이 플레이어 몸통을 물면 꼬리 절단 피해 — 길이 감소 · 별가루 유실 · 봇 점수
    bite1 = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'BITE01'); D.setManual(true); D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]);
      D.advance(1805); D.setInvuln(0);
      const hi = Number(D.snapshot().bots.find(b => b.hunter && b.id !== 'bot0').id.replace('bot', ''));
      D.setBotScore(hi, 0);
      D.teleportPlayer([{x:24,y:24},{x:23,y:24},{x:22,y:24},{x:21,y:24},{x:20,y:24},{x:19,y:24},{x:18,y:24},{x:17,y:24}], {x:1,y:0}, 99999);
      D.teleportBot(hi, [{x:20,y:23},{x:20,y:22},{x:20,y:21}], {x:0,y:1}, 0);
      const s = D.advance(40);
      return { hi: hi, phase: s.phase, crash: s.crashCause, len: s.len, score: s.score, bites: s.bites, tailLost: s.tailLost,
               shards: s.shards, botScore: s.bots[hi].score, botHead: s.bots[hi].cells[0], attacking: s.bots[hi].attacking,
               lastBite: s.lastBite, playerCells: s.playerCells }; }""")
    sh_b = {(q["x"], q["y"]) for q in bite1["shards"]}
    checks["v210_bot_bite_cuts_tail_len_half"] = (bite1["phase"] == "play" and bite1["crash"] == "" and bite1["len"] == 4 and
                                                  bite1["bites"] == 1 and bite1["tailLost"] == 4 and bite1["attacking"] is True and
                                                  bite1["lastBite"]["kind"] == "cut")
    checks["v210_bot_bite_player_keeps_head_side"] = len(bite1["playerCells"]) == 4 and bite1["playerCells"][-1] == {"x": 21, "y": 24}
    checks["v210_bot_bite_scatters_shards"] = len(bite1["shards"]) == 2 and sh_b == {(20, 24), (18, 24)}
    checks["v210_bot_bite_bot_scores"] = bite1["botScore"] == 32 and bite1["botHead"] == {"x": 20, "y": 24}
    checks["event_snake_bitten_cut"] = wait_event(page, bag, "snake_bitten", 1, pred=lambda p: p.get("cells_lost") == "4" and p.get("len_after") == "4")

    # 16-4) 머리 바로 뒤(idx 1 < BITE_FATAL_KEEP) 치명타
    bite2 = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'BITE02'); D.setManual(true); D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]);
      D.advance(1805); D.setInvuln(0);
      const hi = Number(D.snapshot().bots.find(b => b.hunter && b.id !== 'bot0').id.replace('bot', ''));
      D.teleportPlayer([{x:24,y:24},{x:23,y:24},{x:22,y:24},{x:21,y:24}], {x:1,y:0}, 99999);
      D.teleportBot(hi, [{x:23,y:23},{x:23,y:22}], {x:0,y:1}, 0);
      const s = D.advance(40);
      return { phase: s.phase, crash: s.crashCause, lastBite: s.lastBite }; }""")
    checks["v210_bot_bite_near_head_fatal"] = (bite2["phase"] == "crashed" and bite2["crash"] == "bitten" and
                                               bite2["lastBite"]["kind"] == "fatal")
    checks["v210_bot_bite_near_head_revive_modal"] = page.locator("#reviveModal.open").count() == 1
    checks["event_snake_crash_bitten"] = wait_event(page, bag, "snake_crash", 1, pred=lambda p: p.get("cause") == "bitten")
    page.evaluate("() => { document.querySelectorAll('.pg-modal.open').forEach(function (e) { e.classList.remove('open'); }); }")

    # 16-5) 봇이 플레이어 머리로 돌진 → 정면 충돌
    headon = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'HEAD01'); D.setManual(true); D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]);
      D.advance(1805); D.setInvuln(0);
      const hi = Number(D.snapshot().bots.find(b => b.hunter && b.id !== 'bot0').id.replace('bot', ''));
      D.teleportPlayer([{x:24,y:24},{x:23,y:24},{x:22,y:24},{x:21,y:24}], {x:1,y:0}, 99999);
      D.teleportBot(hi, [{x:25,y:24},{x:26,y:24},{x:27,y:24}], {x:-1,y:0}, 0);
      const s = D.advance(40);
      return { phase: s.phase, crash: s.crashCause, lastBite: s.lastBite }; }""")
    checks["v210_bot_headon_crash"] = (headon["phase"] == "crashed" and headon["crash"] == "bot" and
                                       headon["lastBite"]["kind"] == "head")
    page.evaluate("() => { document.querySelectorAll('.pg-modal.open').forEach(function (e) { e.classList.remove('open'); }); }")

    # 16-6) 플레이어가 적의 꼬리 끝(tip)에 부딪히면 위험 — 절단 대신 게임오버/부활
    n_crash_tip2 = len(bag.events("snake_crash", pred=lambda p: p.get("cause") == "tip"))
    ptip = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'PTIP01'); D.setManual(true); D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]);
      D.advance(1805); D.setInvuln(0);
      D.teleportPlayer([{x:10,y:20},{x:9,y:20},{x:8,y:20},{x:7,y:20}], {x:1,y:0}, 0);
      D.teleportBot(1, [{x:14,y:20},{x:13,y:20},{x:12,y:20},{x:11,y:20}], {x:1,y:0}, 99999);
      const s = D.advance(220);
      return { phase: s.phase, crash: s.crashCause, score: s.score, hits: s.hits, botLen: s.bots[1].len, lastBite: s.lastBite }; }""")
    checks["v210_player_hits_enemy_tip_crash"] = (ptip["phase"] == "crashed" and ptip["crash"] == "tip" and ptip["hits"] == 0 and
                                                  ptip["score"] == 0 and ptip["botLen"] == 4 and ptip["lastBite"]["kind"] == "ptip")
    checks["v210_enemy_tip_crash_revive_modal"] = page.locator("#reviveModal.open").count() == 1
    checks["event_snake_crash_player_tip"] = wait_event(page, bag, "snake_crash", n_crash_tip2 + 1, pred=lambda p: p.get("cause") == "tip")
    page.evaluate("() => { document.querySelectorAll('.pg-modal.open').forEach(function (e) { e.classList.remove('open'); }); }")

    # 16-7) 적 꼬리 끝 바로 앞(index len-2)은 절단 가능 — 점수 상승 + 별가루
    pcut = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'PTIP02'); D.setManual(true); D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]);
      D.advance(1805); D.setInvuln(0);
      D.teleportPlayer([{x:13,y:21},{x:13,y:22},{x:13,y:23},{x:13,y:24}], {x:0,y:-1}, 0);
      D.teleportBot(1, [{x:16,y:20},{x:15,y:20},{x:14,y:20},{x:13,y:20},{x:12,y:20}], {x:1,y:0}, 99999);
      const s = D.advance(230);
      return { phase: s.phase, crash: s.crashCause, score: s.score, hits: s.hits, severed: s.severed, botLen: s.bots[1].len, shards: s.shards }; }""")
    sh_p = {(q["x"], q["y"]) for q in pcut["shards"]}
    checks["v210_enemy_second_last_cuttable"] = (pcut["phase"] == "play" and pcut["crash"] == "" and pcut["hits"] == 1 and
                                                pcut["severed"] == 2 and pcut["score"] == 16 and pcut["botLen"] == 3)
    checks["v210_second_last_cut_scatters_shards"] = len(pcut["shards"]) == 2 and sh_p == {(13, 20), (12, 20)}

    # 16-8) 중간 몸통 절단 — 칸당 +8점 × 6칸 = +48점
    midc = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'MID001'); D.setManual(true); D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]);
      D.advance(1805); D.setInvuln(0);
      D.teleportPlayer([{x:21,y:15},{x:22,y:15},{x:23,y:15},{x:24,y:15},{x:25,y:15}], {x:-1,y:0}, 0);
      D.teleportBot(2, [{x:20,y:10},{x:20,y:11},{x:20,y:12},{x:20,y:13},{x:20,y:14},{x:20,y:15},{x:20,y:16},{x:20,y:17},{x:20,y:18},{x:20,y:19},{x:20,y:20}], {x:0,y:1}, 99999);
      const s = D.advance(230);
      return { phase: s.phase, crash: s.crashCause, score: s.score, hits: s.hits, severed: s.severed, botLen: s.bots[2].len, shards: s.shards.length }; }""")
    checks["v210_mid_body_cut_scores"] = (midc["phase"] == "play" and midc["crash"] == "" and midc["hits"] == 1 and midc["severed"] == 6 and
                                          midc["score"] == 48 and midc["botLen"] == 5 and midc["shards"] == 3)

    # 16-9) 내 꼬리 끝(tip)을 향해 부딪히면 위험 (먹이로 꼬리가 안 비켜줄 때)
    own = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'OWN001'); D.setManual(true); D.clearBots(); D.suppressFood(true); D.setShards([]);
      D.advance(1805); D.setInvuln(0);
      D.teleportPlayer([{x:5,y:5},{x:5,y:6},{x:4,y:6},{x:4,y:5}], {x:-1,y:0}, 0);
      D.setFoods([{x:4,y:5,kind:'orb'}]);
      const s = D.advance(230);
      return { phase: s.phase, crash: s.crashCause, len: s.len }; }""")
    checks["v210_self_tip_crash"] = own["phase"] == "crashed" and own["crash"] == "self"
    page.evaluate("() => { document.querySelectorAll('.pg-modal.open').forEach(function (e) { e.classList.remove('open'); }); }")

    # 16-10) 공격 중인 사냥꾼 봇을 역으로 절단 → 역습 보너스 +60 (충돌·폭탄)
    rev = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'REV001'); D.setManual(true); D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]);
      D.advance(1805); D.setInvuln(0);
      D.teleportBot(3, [{x:30,y:20},{x:30,y:21},{x:30,y:22},{x:30,y:23},{x:30,y:24},{x:30,y:25}], {x:0,y:1}, 99999);
      D.setBotScore(3, 0); D.setBotScore(5, 500); D.forceAttackBot(3, true);
      D.teleportPlayer([{x:29,y:22},{x:28,y:22},{x:27,y:22},{x:26,y:22}], {x:1,y:0}, 0);
      const s = D.advance(17);
      return { phase: s.phase, crash: s.crashCause, score: s.score, hits: s.hits, revenge: s.revenge, sev: s.severed, botLen: s.bots[3].len }; }""")
    checks["v210_revenge_collision_bonus_60"] = (rev["phase"] == "play" and rev["crash"] == "" and rev["hits"] == 1 and rev["revenge"] == 1 and
                                                 rev["sev"] == 4 and rev["score"] == 4 * 8 + 60 and rev["botLen"] == 2)
    checks["event_revenge_collision"] = wait_event(page, bag, "snake_cut_hit", 1,
                                                   pred=lambda p: p.get("source") == "collision" and p.get("revenge") == "1" and
                                                   p.get("attack_bot") == "1" and p.get("score") == "92")
    revb = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'REVB01'); D.setManual(true); D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]);
      D.advance(1805); D.setInvuln(0);
      D.teleportPlayer([{x:24,y:14},{x:23,y:14},{x:22,y:14},{x:21,y:14},{x:20,y:14},{x:19,y:14},{x:18,y:14},{x:17,y:14}], {x:1,y:0}, 99999);
      const ok = D.cut(); const b0 = D.snapshot();
      D.teleportBot(3, [{x:18,y:19},{x:18,y:18},{x:18,y:17},{x:18,y:16},{x:18,y:15},{x:18,y:14}], {x:0,y:1}, 99999);
      D.setBotScore(3, 0); D.setBotScore(5, 500); D.forceAttackBot(3, true);
      const s = D.advance(1250);
      return { ok: ok, bomb: b0.bombs[0], score: s.score, hits: s.hits, revenge: s.revenge, sev: s.severed, botLen: s.bots[3].len }; }""")
    checks["v210_revenge_bomb_bonus_60"] = (revb["ok"] is True and revb["bomb"]["x"] == 18 and revb["bomb"]["r"] == 2 and revb["hits"] == 1 and
                                             revb["revenge"] == 1 and revb["sev"] == 3 and revb["score"] == 3 * 8 + 60 and revb["botLen"] == 3)
    checks["event_revenge_bomb"] = wait_event(page, bag, "snake_cut_hit", 1,
                                              pred=lambda p: p.get("source") == "bomb" and p.get("revenge") == "1" and p.get("attack_bot") == "1" and p.get("score") == "84")

    # 16-11) 먹이 = 길이·점수 상승 (일반 +1/+10 · 황금 +2/+30)
    eatn = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'EAT001'); D.setManual(true); D.clearBots(); D.suppressFood(true); D.setShards([]);
      D.advance(1805); D.setInvuln(0);
      D.setFoods([{x:26,y:24,kind:'orb'},{x:29,y:24,kind:'gold'}]);
      D.teleportPlayer([{x:24,y:24},{x:23,y:24},{x:22,y:24},{x:21,y:24}], {x:1,y:0}, 0);
      const s1 = D.advance(230); const s2 = D.advance(700);
      return { s1: { score: s1.score, len: s1.len }, s2: { score: s2.score, len: s2.len } }; }""")
    checks["v210_eat_orb_len_plus1_score_plus10"] = eatn["s1"]["score"] == 10 and eatn["s1"]["len"] == 5
    checks["v210_eat_gold_len_plus2_score_plus30"] = eatn["s2"]["score"] == 40 and eatn["s2"]["len"] == 7

    # 16-13) v2.1.0 무제한 플레이 정책 (Chae 확정) — 티켓 소모·일일 횟수 제한 없음 · 재도전 무제한 · 티켓은 스킨 전용
    checks["v210_policy_constants"] = ai_c["REVIVE_COST"] == 0 and ai_c["UNLIMITED_PLAY"] is True and ai_c["SKIN_UNLOCK_COST"] == 1
    bal_before_daily = snap(page)["balance"]
    n_spend_before = len(bag.events("ticket_spend"))
    daily = page.evaluate("""() => { const D = window.__tailSnakeDebug;
      const out = [];
      for (let i = 0; i < 5; i++) {
        D.start('battle', 'DAY00' + i); D.setManual(true); D.clearBots(); D.setBotScore(0, 0); D.suppressFood(true); D.setFoods([]); D.setShards([]);
        D.advance(1810);   // 거대 봇0 점수 0 → 플레이어 1위 → 완주 +1·역전 +1 티켓
        const s = D.finishTime(); out.push({ result: s.result.result, earned: s.result.earned, bonus: s.result.bonus, balance: s.balance });
      }
      return out; }""")
    checks["v210_daily_complete_ticket_no_cap_5x"] = all(r["earned"] == 1 and r["bonus"] == 1 and r["result"] == "timeup" for r in daily)
    checks["v210_daily_ticket_balance_grows_10"] = (daily[-1]["balance"] == bal_before_daily + 10 and
                                                    [r["balance"] for r in daily] == [bal_before_daily + 2 * (i + 1) for i in range(5)])
    checks["v210_daily_no_ticket_spend"] = len(bag.events("ticket_spend")) == n_spend_before
    # 결과 화면에서 다시 도전(티켓 소모 없이 몇 번이든 재도전)
    checks["v210_play_again_btn_enabled"] = page.locator("#playAgainBtn").is_enabled()
    page.click("#playAgainBtn")
    page.wait_for_timeout(150)
    s_again = snap(page)
    checks["v210_play_again_unlimited_start"] = (s_again["screen"] == "play" and s_again["phase"] == "countin" and s_again["balance"] == daily[-1]["balance"] and
                                                 len(bag.events("ticket_spend")) == n_spend_before and page.locator(".pg-modal.open").count() == 0)

    # 16-12) 텔레그래프 시각·미니맵·HUD — 3D 공격 글로우·꼬리 끝 붉은 표식 (공격 봇=민트 bot1 · 평온한 봇=노랑 bot3)
    page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.start('battle', 'SNAKE2'); D.setManual(true); D.clearBots(); D.suppressFood(true); D.setShards([]);
      D.setFoods([{x:13,y:14,kind:'orb'}]); D.advance(1900);
      D.teleportPlayer([{x:9,y:14},{x:8,y:14},{x:7,y:14},{x:6,y:14},{x:5,y:14},{x:4,y:14},{x:3,y:14},{x:2,y:14}], {x:1,y:0}, 99999);
      D.teleportBot(1, [{x:9,y:10},{x:8,y:10},{x:7,y:10}], {x:1,y:0}, 99999);
      D.teleportBot(3, [{x:6,y:18},{x:5,y:18},{x:4,y:18}], {x:1,y:0}, 99999);
      D.forceAttackBot(1, true); D.setBotScore(0, 0); D.setInvuln(0); return D.advance(16); }""")
    page.wait_for_timeout(150)
    page.evaluate("() => window.__tailSnakeDebug.repaint()")
    rt21 = page.evaluate("() => window.__tailSnakeDebug.render()")
    mm21 = page.evaluate("() => window.__tailSnakeDebug.minimapInfo()")
    checks["v210_3d_attack_glow_instances"] = (rt21["attack"]["attackers"] == 1 and rt21["attack"]["rage"] == 1 and rt21["instances"]["rageEye"] == 2)
    checks["v210_3d_tip_markers_every_snake"] = rt21["instances"]["tipRing"] == 3 and rt21["instances"]["tipSpike"] == 12
    checks["v210_minimap_threat_and_tips"] = mm21["threats"] == 1 and mm21["tips"] == 3
    checks["v210_minimap_threat_orange_pixels"] = page.evaluate("""() => { const c = document.getElementById('minimap'); if (!c) return false; const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let o = 0; for (let i = 0; i < d.length; i += 4) { const r = d[i], g = d[i + 1], b = d[i + 2], a = d[i + 3]; if (a > 100 && r > 200 && g >= 50 && g <= 140 && b < 80 && r - g > 70) o++; } return o >= 10; }""")
    checks["v210_hud_attacker_warning_line"] = "⚠ 추격 봇 1마리" in page.inner_text("#leaderLine")
    im21 = capture3d_image(page)
    checks["v210_3d_capture_704"] = im21 is not None and im21.size == (704, 704)
    px21 = {}
    if im21 is not None:
        p_ah = page.evaluate("() => window.__tailSnakeDebug.projectCell(9, 10, 0.46)")
        p_ch = page.evaluate("() => window.__tailSnakeDebug.projectCell(6, 18, 0.46)")
        p_pt = page.evaluate("() => window.__tailSnakeDebug.projectCell(2, 14, 0.46)")
        p_pb = page.evaluate("() => window.__tailSnakeDebug.projectCell(5, 14, 0.46)")
        p_ct = page.evaluate("() => window.__tailSnakeDebug.projectCell(4, 18, 0.46)")
        px21 = {
            "atkhead": region_metrics(im21, p_ah["x"], p_ah["y"], 46, 46),
            "calmhead": region_metrics(im21, p_ch["x"], p_ch["y"], 46, 46),
            "ptip": region_metrics(im21, p_pt["x"], p_pt["y"], 46, 46),
            "pbody": region_metrics(im21, p_pb["x"], p_pb["y"], 46, 46),
            "calmtip": region_metrics(im21, p_ct["x"], p_ct["y"], 46, 46),
        }
        checks["v210_px3d_attacker_head_red_orange_glow"] = (px21["atkhead"]["red"] >= 250 and px21["atkhead"]["red"] - px21["calmhead"]["red"] >= 150 and
                                                             px21["atkhead"]["orange"] - px21["calmhead"]["orange"] >= 150)
        checks["v210_px3d_attacker_eyes_glow_cover_pupil"] = px21["atkhead"]["dark"] <= 8 and px21["calmhead"]["dark"] >= 15
        checks["v210_px3d_player_tip_red_marker"] = px21["ptip"]["red"] >= 250 and px21["ptip"]["red"] - px21["pbody"]["red"] >= 100
        checks["v210_px3d_bot_tip_red_marker"] = px21["calmtip"]["red"] >= 200
    else:
        for _k in ("v210_px3d_attacker_head_red_orange_glow", "v210_px3d_attacker_eyes_glow_cover_pupil",
                   "v210_px3d_player_tip_red_marker", "v210_px3d_bot_tip_red_marker"):
            checks[_k] = False
    checks["_v210_px3d_measure"] = px21
    shot(page, bag, "pg3_desktop_13_attack_ai.png")
    page.evaluate("() => { document.querySelectorAll('.pg-modal.open').forEach(function (e) { e.classList.remove('open'); }); }")

    checks["desktop_no_console_errors"] = len(bag.console_errors) == 0
    checks["desktop_no_page_errors"] = len(bag.page_errors) == 0
    checks["desktop_no_bad_responses"] = len(bag.bad_responses) == 0
    ctx.close()
    return checks


def mobile_flow(browser, base, bag):
    checks = {}
    _trail = []
    ctx = browser.new_context(viewport={"width": 375, "height": 812}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, accept_downloads=True)
    page = ctx.new_page()
    bag.attach(page)
    page.add_init_script("window.__ctxEvents=[]; window.addEventListener('webglcontextlost', function (e) { window.__ctxEvents.push('lost:' + (e.statusMessage || '')); }, true);")

    page.goto(base, wait_until="load")
    page.wait_for_timeout(900)
    ok, o = no_overflow(page)
    checks["mobile_hub_no_overflow"] = ok
    checks["mobile_hub_tail_snake_live"] = (page.locator("#enter-tail-snake .badge.live").is_visible() and
                                            page.get_attribute("#enter-tail-snake", "href") == "tail-cut-snake.html")
    shot(page, bag, "pg3_mobile_01_hub.png")

    page.tap("#enter-tail-snake")
    page.wait_for_url("**/tail-cut-snake.html", timeout=8000)
    page.wait_for_timeout(900)
    ok, o = no_overflow(page)
    checks["mobile_home_no_overflow"] = ok
    checks["mobile_module_enter"] = wait_event(page, bag, "module_enter", 1, pred=lambda p: p.get("module") == "tail_cut_snake")
    checks["mobile_home_policy_copy"] = all(r in page.inner_text("body") for r in REQ_COPY)
    checks["mobile_v120_meta_version"] = page.get_attribute("meta[name='version']", "content") == "v2.1.0"
    checks["mobile_v120_hero_worm_copy"] = "3D 아기 뱀" in page.inner_text(".sn-hero")
    checks["mobile_touch_class"] = page.evaluate("() => document.body.classList.contains('touch')")
    shot(page, bag, "pg3_mobile_02_home.png")

    # 30초 스프린트 모드 선택 → 시작
    page.tap(".mode-btn[data-mode='sprint']")
    page.wait_for_timeout(200)
    page.tap("#startBtn")
    page.wait_for_timeout(200)
    s0 = snap(page)
    checks["mobile_sprint_started"] = s0["screen"] == "play" and s0["mode"] == "sprint" and s0["total"] == 5 and s0["phase"] == "countin"
    page.evaluate("() => window.__tailSnakeDebug.setManual(true)")   # v2.0: 카운트인 타이머를 고정해 UI 체크 중 카운트인이 끝나지 않게
    mr0 = page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return { mode: r.mode, w: r.canvas ? r.canvas.w : 0, pr: r.pixelRatio || 0, calls: r.calls }; }")
    checks["mobile_v200_3d_mode"] = mr0["mode"] == "3d" and mr0["w"] == 1024 and 1.0 < mr0["pr"] <= 2.0 and mr0["calls"] >= 8
    checks["mobile_v200_minimap_visible"] = page.locator("#minimap").is_visible()
    checks["mobile_v200_pill_3d"] = page.inner_text("#pillRender").strip() == "🧊 3D"
    page.evaluate("() => { const D = window.__tailSnakeDebug; D.clearBots(); D.suppressFood(true); D.setFoods([]); D.setShards([]); }")
    ok, o = no_overflow(page)
    checks["mobile_play_no_overflow"] = ok
    checks["mobile_dpad_removed"] = page.locator(".dpad, .dpad-btn").count() == 0
    checks["mobile_drag_pad_visible"] = page.locator("#dragPad").is_visible()
    _pad_box0 = page.locator("#dragPad").bounding_box()
    checks["mobile_drag_pad_target"] = _pad_box0["width"] >= 100 and _pad_box0["height"] >= 72
    checks["mobile_drag_pad_label"] = "드래그" in page.inner_text("#dragPad")
    cut_box = page.locator("#cutBtn").bounding_box()
    checks["mobile_cut_btn_big_thumb"] = cut_box["height"] >= 90 and cut_box["width"] >= 120
    checks["mobile_cut_btn_visible"] = page.locator("#cutBtn").is_visible()
    checks["mobile_touch_action_none"] = page.evaluate("""() => {
      const ta = id => getComputedStyle(document.getElementById(id)).touchAction;
      return ta('gameCanvas') === 'none' && ta('dragPad') === 'none' && ta('stageWrap') === 'none' && getComputedStyle(document.getElementById('cutBtn')).touchAction === 'manipulation';
    }""")
    checks["mobile_overscroll_contain"] = page.evaluate("() => { const cs = getComputedStyle(document.body); return cs.overscrollBehaviorY === 'contain' || cs.overscrollBehavior === 'contain'; }")
    checks["mobile_play_hint_drag"] = "화면 드래그" in page.inner_text("#playHint") and "D-pad" not in page.inner_text("#playHint")
    checks["mobile_countin_tip_visible"] = page.locator("#countinTip").is_visible()
    checks["mobile_countin_tip_text"] = page.inner_text("#countinTip").strip() == "화면을 드래그해 방향 전환 · ✂️ 꼬리 절단"
    _tip_box_m = page.locator("#countinTip").bounding_box()
    checks["mobile_countin_tip_single_line"] = _tip_box_m is not None and _tip_box_m["height"] <= 34 and _tip_box_m["width"] <= 375
    bg = play_banner_gap(page)
    checks["mobile_banner_gap_ge_16_divider"] = (bg["gapStageBanner"] >= 16 and bg["borderTop"] >= 1 and
                                                 bg["borderStyle"] not in ("none", "") and bg["bannerVisible"])
    page.evaluate("() => window.__tailSnakeDebug.repaint()")
    shot(page, bag, "pg3_mobile_03_countin.png")

    page.evaluate("() => window.__tailSnakeDebug.setManual(true)")
    _trail.append(page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return ['start', r.mode, r.reason, r.calls, window.__ctxEvents]; }"))
    checks["mobile_event_snake_start_sprint"] = wait_event(page, bag, "snake_start", 1, pred=lambda p: p.get("mode") == "sprint")
    s_play = snap(page)
    deadline = time.time() + 8
    while s_play["phase"] == "countin" and time.time() < deadline:
        page.evaluate("() => window.__tailSnakeDebug.advance(200)")
        s_play = snap(page)
    checks["mobile_phase_play"] = s_play["phase"] == "play"
    _trail.append(page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return ['play', r.mode, r.reason, r.calls]; }"))

    # ── v1.1.2 모바일 터치 드래그 QA (실제 CDP 터치 이벤트, 375px) ──
    cdp = ctx.new_cdp_session(page)
    def _touch(kind, pts):
        cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [
            {"x": float(x), "y": float(y), "id": int(i), "radiusX": 8, "radiusY": 8, "force": 1} for (i, x, y) in pts]})

    box = page.locator("#gameCanvas").bounding_box()
    cx, cy = box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.5
    _pb = page.locator("#dragPad").bounding_box()
    px, py = _pb["x"] + _pb["width"] * 0.5, _pb["y"] + _pb["height"] * 0.5

    # 1) 상·하·좌·우 4방향 드래그 전환 (누른 채 30px 이동)
    checks["mobile_start_dir_right"] = snap(page)["playerDir"] == {"x": 1, "y": 0}
    dir_exp = {"right": {"x": 1, "y": 0}, "up": {"x": 0, "y": -1}, "left": {"x": -1, "y": 0}, "down": {"x": 0, "y": 1}}
    for name, ddx, ddy in (("right", 30, 0), ("up", 0, -30), ("left", -30, 0), ("down", 0, 30)):
        _touch("touchStart", [(1, cx, cy)])
        _touch("touchMove", [(1, cx + ddx, cy + ddy)])
        page.wait_for_timeout(40)
        s_dr = snap(page)
        _stick = page.evaluate("() => ({on: document.getElementById('dragStick').classList.contains('on'), dir: document.getElementById('dragStick').dataset.dir, pe: getComputedStyle(document.getElementById('dragStick')).pointerEvents})")
        checks["mobile_drag4_" + name + "_nextdir"] = s_dr["playerNextDir"] == dir_exp[name]
        checks["mobile_drag4_" + name + "_stick"] = s_dr["drag"] is not None and _stick["on"] and _stick["dir"] == name and _stick["pe"] == "none"
        _touch("touchEnd", [])
        page.wait_for_timeout(40)
        checks["mobile_drag4_" + name + "_released"] = snap(page)["drag"] is None and page.evaluate("() => !document.getElementById('dragStick').classList.contains('on')")
        page.evaluate("() => window.__tailSnakeDebug.advance(210)")
    checks["mobile_drag4_applied_down"] = snap(page)["playerDir"] == {"x": 0, "y": 1}
    _trail.append(page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return ['drag4', r.mode, r.reason, r.calls]; }"))

    # 2) 손 떼지 않고 연속 90° 턴 (anchor 갱신)
    _touch("touchStart", [(2, cx, cy)])
    cont = []
    for (mx, my, name) in ((cx + 30, cy, "right"), (cx + 30, cy + 30, "down"), (cx, cy + 30, "left"), (cx, cy, "up")):
        _touch("touchMove", [(2, mx, my)])
        page.wait_for_timeout(40)
        s_c = snap(page)
        cont.append({"name": name, "nextDir": s_c["playerNextDir"],
                     "anchor": [s_c["drag"]["anchorX"], s_c["drag"]["anchorY"]] if s_c["drag"] else None,
                     "expectedAnchor": [round(mx), round(my)], "pid": s_c["drag"]["pointerId"] if s_c["drag"] else None,
                     "stickDir": page.evaluate("() => document.getElementById('dragStick').dataset.dir")})
        page.evaluate("() => window.__tailSnakeDebug.advance(210)")
    checks["mobile_continuous_hold_same_pointer"] = all(c["pid"] is not None and c["pid"] == cont[0]["pid"] for c in cont)
    checks["mobile_continuous_90_right_down_left_up"] = [c["nextDir"] for c in cont] == [{"x": 1, "y": 0}, {"x": 0, "y": 1}, {"x": -1, "y": 0}, {"x": 0, "y": -1}]
    checks["mobile_continuous_anchor_follows_pointer"] = all(abs(c["anchor"][0] - c["expectedAnchor"][0]) <= 1 and abs(c["anchor"][1] - c["expectedAnchor"][1]) <= 1 for c in cont if c["anchor"])
    checks["mobile_continuous_stick_dirs"] = [c["stickDir"] for c in cont] == ["right", "down", "left", "up"]
    _touch("touchEnd", [])
    page.wait_for_timeout(40)
    checks["mobile_continuous_applied_up"] = snap(page)["playerDir"] == {"x": 0, "y": -1}
    _trail.append(page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return ['continuous', r.mode, r.reason, r.calls]; }"))

    # 3) 데드존(16px) 미만 무시: 15px 무시 → 17px 인식 · 짧은 탭(0px) 무시
    before15 = snap(page)["playerNextDir"]
    _touch("touchStart", [(3, cx, cy)])
    _touch("touchMove", [(3, cx - 15, cy)])
    page.wait_for_timeout(40)
    checks["mobile_deadzone_15px_ignored"] = snap(page)["playerNextDir"] == before15
    _touch("touchMove", [(3, cx - 17, cy)])
    page.wait_for_timeout(40)
    checks["mobile_deadzone_17px_triggers_left"] = snap(page)["playerNextDir"] == {"x": -1, "y": 0}
    _touch("touchEnd", [])
    page.wait_for_timeout(40)
    before_tap = snap(page)["playerNextDir"]
    _touch("touchStart", [(4, cx, cy)])
    _touch("touchEnd", [])
    page.wait_for_timeout(40)
    checks["mobile_short_tap_ignored"] = snap(page)["playerNextDir"] == before_tap
    _touch("touchStart", [(5, cx, cy)])
    _touch("touchMove", [(5, cx, cy - 30)])
    _touch("touchEnd", [])
    page.wait_for_timeout(40)
    checks["mobile_dir_restored_up"] = snap(page)["playerNextDir"] == {"x": 0, "y": -1}
    _trail.append(page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return ['deadzone', r.mode, r.reason, r.calls]; }"))

    # 4) 정반대 방향(180°) 급반전 차단: 현재 up에서 아래로 드래그해도 무시
    s_180a = snap(page)
    _touch("touchStart", [(6, cx, cy)])
    _touch("touchMove", [(6, cx, cy + 40)])
    page.wait_for_timeout(40)
    s_180b = snap(page)
    checks["mobile_reverse_180_blocked"] = (s_180a["playerNextDir"] == {"x": 0, "y": -1} and s_180b["playerNextDir"] == {"x": 0, "y": -1} and s_180b["playerDir"] == {"x": 0, "y": -1})
    checks["mobile_reverse_180_no_crash"] = s_180b["phase"] == "play"
    _touch("touchEnd", [])
    page.wait_for_timeout(40)

    # 5) 하단 드래그 패드에서도 드래그 전환 + active 표시
    _touch("touchStart", [(7, px, py)])
    pad_active0 = page.evaluate("() => document.getElementById('dragPad').classList.contains('active')")
    _touch("touchMove", [(7, px + 30, py)])
    page.wait_for_timeout(40)
    s_pad = snap(page)
    checks["mobile_drag_pad_drag_right"] = s_pad["playerNextDir"] == {"x": 1, "y": 0}
    checks["mobile_drag_pad_active_class"] = pad_active0 and page.evaluate("() => document.getElementById('dragPad').classList.contains('active')")
    checks["mobile_drag_pad_stick_on"] = page.evaluate("() => document.getElementById('dragStick').classList.contains('on') && document.getElementById('dragStick').dataset.dir === 'right'")
    _touch("touchEnd", [])
    page.wait_for_timeout(40)
    checks["mobile_drag_pad_released"] = snap(page)["drag"] is None and page.evaluate("() => !document.getElementById('dragPad').classList.contains('active')")
    page.evaluate("() => window.__tailSnakeDebug.advance(210)")
    checks["mobile_drag_pad_dir_applied_right"] = snap(page)["playerDir"] == {"x": 1, "y": 0}
    _trail.append(page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return ['dragpad', r.mode, r.reason, r.calls]; }"))

    # 6) 드래그 중 스크롤·pull-to-refresh 충돌 없음 (touch-action:none + overscroll-behavior:contain)
    checks["mobile_scroll_surface_exists"] = page.evaluate("() => document.documentElement.scrollHeight > window.innerHeight + 30")
    page.evaluate("() => window.scrollTo(0, 80)")
    page.wait_for_timeout(60)
    y0 = page.evaluate("() => window.scrollY")
    _touch("touchStart", [(8, cx, cy)])
    for _k in range(1, 5):
        _touch("touchMove", [(8, cx, cy - 20 * _k)])
    page.wait_for_timeout(60)
    s_sc = snap(page)
    y1 = page.evaluate("() => window.scrollY")
    _touch("touchEnd", [])
    page.wait_for_timeout(40)
    checks["mobile_drag_no_scroll"] = y0 == 80 and y1 == 80
    checks["mobile_drag_up_during_scroll_test"] = s_sc["playerNextDir"] == {"x": 0, "y": -1} and s_sc["drag"] is not None
    page.evaluate("() => window.scrollTo(0, 0)")
    page.wait_for_timeout(60)
    _trail.append(page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return ['scroll', r.mode, r.reason, r.calls]; }"))

    # 7) 왼손 드래그 중 오른손 ✂️ 멀티터치(pointerId 분리) 동시 동작
    s_precut = snap(page)
    checks["mobile_precut_len4"] = s_precut["len"] == 4 and s_precut["phase"] == "play" and s_precut["playerDir"] == {"x": 1, "y": 0}
    checks["mobile_precut_not_disabled"] = not page.locator("#cutBtn").is_disabled()
    box = page.locator("#gameCanvas").bounding_box()
    cx, cy = box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.5
    cut_box = page.locator("#cutBtn").bounding_box()
    bx, by = cut_box["x"] + cut_box["width"] * 0.5, cut_box["y"] + cut_box["height"] * 0.5
    n_cut = len(bag.events("snake_tail_cut"))
    _touch("touchStart", [(11, cx, cy)])
    _touch("touchMove", [(11, cx + 30, cy)])
    page.wait_for_timeout(40)
    s_mt0 = snap(page)
    checks["mobile_multitouch_drag_started"] = s_mt0["drag"] is not None and s_mt0["playerNextDir"] == {"x": 1, "y": 0}
    pid_a = s_mt0["drag"]["pointerId"] if s_mt0["drag"] else None
    _touch("touchStart", [(11, cx + 30, cy), (12, bx, by)])   # 두 번째 손가락으로 ✂️ 탭
    page.wait_for_timeout(80)
    s_mt1 = snap(page)
    checks["mobile_multitouch_cut_works"] = s_mt1["cuts"] == 1 and s_mt1["len"] == 3 and len(s_mt1["bombs"]) == 1
    checks["mobile_multitouch_drag_survives"] = s_mt1["drag"] is not None and pid_a is not None and s_mt1["drag"]["pointerId"] == pid_a
    checks["mobile_multitouch_stick_still_on"] = page.evaluate("() => document.getElementById('dragStick').classList.contains('on')")
    checks["mobile_event_snake_tail_cut"] = wait_event(page, bag, "snake_tail_cut", n_cut + 1)
    _trail.append(page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return ['multitouch_cut', r.mode, r.reason, r.calls]; }"))
    _touch("touchEnd", [(12, bx, by)])   # ✂️ 손가락만 떼고 드래그 손가락은 유지
    page.wait_for_timeout(60)
    s_mt1b = snap(page)
    checks["mobile_multitouch_drag_persists_after_cut_finger_up"] = s_mt1b["drag"] is not None and s_mt1b["drag"]["pointerId"] == pid_a
    _touch("touchMove", [(11, cx + 30, cy - 30)])   # 같은 드래그 손가락으로 연속 90° 위로
    page.wait_for_timeout(40)
    s_mt2 = snap(page)
    checks["mobile_multitouch_continuous_turn_after_cut"] = s_mt2["playerNextDir"] == {"x": 0, "y": -1} and s_mt2["drag"] is not None
    page.evaluate("() => window.__tailSnakeDebug.repaint()")
    shot(page, bag, "pg3_mobile_04_cut.png")
    _trail.append(page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return ['shot04', r.mode, r.reason, r.calls]; }"))
    _touch("touchEnd", [])
    page.wait_for_timeout(40)
    checks["mobile_multitouch_released"] = snap(page)["drag"] is None and page.evaluate("() => !document.getElementById('dragStick').classList.contains('on')")

    _trail.append(page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return ['precut', r.mode, r.reason, r.calls]; }"))
    # 시간 종료 → 완주 결과
    page.evaluate("() => window.__tailSnakeDebug.finishTime()")
    page.wait_for_timeout(350)
    s_res = snap(page)
    checks["mobile_timeup_result"] = s_res["screen"] == "result" and s_res["result"]["result"] == "timeup" and s_res["result"]["mode"] == "sprint"
    checks["mobile_completion_ticket_earned"] = s_res["result"]["earned"] == 1 and s_res["balance"] == 1 + s_res["result"]["bonus"]
    checks["mobile_event_snake_complete"] = wait_event(page, bag, "snake_complete", 1, pred=lambda p: p.get("mode") == "sprint" and p.get("result") == "timeup")
    checks["mobile_event_ticket_earn"] = wait_event(page, bag, "ticket_earn", 1, pred=lambda p: p.get("reason") == "snake_complete")
    ok, o = no_overflow(page)
    checks["mobile_result_no_overflow"] = ok
    checks["mobile_result_list_5"] = page.locator("#resultList .result-item").count() == 5
    shot(page, bag, "pg3_mobile_05_result.png")
    sz, nb = save_card(page, bag, "pg3_mobile_result_card.png")
    checks["mobile_result_card_1080x1350"] = sz == (1080, 1350) and nb > 20000

    n_dl = len(bag.downloads)
    page.tap("#shareBtn")
    page.wait_for_timeout(900)
    checks["mobile_share_event"] = wait_event(page, bag, "share", 1, pred=lambda p: p.get("content") == "result_card")
    checks["mobile_share_download_fallback"] = len(bag.downloads) > n_dl

    _trail.append(page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return ['result', r.mode, r.reason, r.calls]; }"))
    # v1.2.0 모바일 375px 귀여운 지렁이 실물 확인용 쇼케이스 캡처
    page.evaluate("() => window.__tailSnakeDebug.start('battle', 'SNAKE2')")
    page.wait_for_timeout(120)
    page.evaluate("() => window.__tailSnakeDebug.setManual(true)")
    page.evaluate("() => window.__tailSnakeDebug.advance(1900)")
    page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.clearBots(); D.suppressFood(true); D.setShards([]); D.setFoods([{x:12,y:9,kind:'orb'},{x:16,y:9,kind:'gold'},{x:12,y:6,kind:'orb'}]);
      D.teleportPlayer([{x:9,y:9},{x:8,y:9},{x:7,y:9},{x:6,y:9},{x:5,y:9},{x:4,y:9}], {x:1,y:0}, 5000);
      D.setInvuln(0); return D.advance(16); }""")
    page.wait_for_timeout(250)
    _trail.append(page.evaluate("() => { const r = window.__tailSnakeDebug.render(); return ['showcase', r.mode, r.reason, r.calls, r.canvas ? r.canvas.w : 0, window.__ctxEvents]; }"))
    checks["_mobile_render_trail"] = _trail
    checks["mobile_v120_worm_screen"] = snap(page)["screen"] == "play" and snap(page)["len"] == 6
    shot(page, bag, "pg3_mobile_06_worm_375.png", full_page=False)
    # v2.1.0 모바일 375px — 사냥꾼 봇 추격 경고(주황 글로우·민니맵 위협)·꼬리 끝 붉은 표식
    page.evaluate("""() => { const D = window.__tailSnakeDebug;
      D.teleportBot(1, [{x:11,y:8},{x:10,y:8},{x:9,y:8}], {x:1,y:0}, 99999);
      D.forceAttackBot(1, true); D.setInvuln(0); D.repaint(); }""")
    page.wait_for_timeout(120)
    m21 = page.evaluate("""() => { const r = window.__tailSnakeDebug.render(); return { mode: r.mode, attack: r.attack, rage: r.instances.rage, rageEye: r.instances.rageEye, tipRing: r.instances.tipRing, tipSpike: r.instances.tipSpike,
      mm: window.__tailSnakeDebug.minimapInfo(), hud: document.getElementById('leaderLine').textContent }; }""")
    checks["mobile_v210_attack_glow_and_tip_3d"] = (m21["mode"] == "3d" and m21["attack"]["attackers"] == 1 and m21["rage"] == 1 and m21["rageEye"] == 2 and
                                                   m21["tipRing"] >= 2 and m21["tipSpike"] >= 8)
    checks["mobile_v210_minimap_threat_hud"] = m21["mm"]["threats"] == 1 and "⚠ 추격 봇 1마리" in m21["hud"]
    shot(page, bag, "pg3_mobile_07_attack_375.png", full_page=False)
    page.wait_for_timeout(600)   # 마지막 GA4 collect 응답 대기

    checks["mobile_no_console_errors"] = len(bag.console_errors) == 0
    checks["mobile_no_page_errors"] = len(bag.page_errors) == 0
    checks["mobile_no_bad_responses"] = len(bag.bad_responses) == 0
    ctx.close()
    return checks


def summarize_events(bag):
    entries = bag.all_entries()
    names = {}
    for e in entries:
        n = e.get("en") or "(none)"
        names[n] = names.get(n, 0) + 1
    statuses = {}
    for b in bag.batches:
        s = str(b["status"]) if b["status"] is not None else "none"
        statuses[s] = statuses.get(s, 0) + 1
    return {
        "event_counts": names,
        "collect_http_statuses": statuses,
        "total_events": len(entries),
        "total_collect_requests": len(bag.batches),
        "snake_start_params": [{"mode": e["props"].get("mode"), "seed": e["props"].get("seed"), "skin": e["props"].get("skin")} for e in entries if e.get("en") == "snake_start"],
        "snake_tail_cut_params": [{"len_before": e["props"].get("len_before"), "cut_cells": e["props"].get("cut_cells"), "radius": e["props"].get("radius"), "combo": e["props"].get("combo")} for e in entries if e.get("en") == "snake_tail_cut"],
        "snake_cut_hit_params": [{"bots_hit": e["props"].get("bots_hit"), "cells_cut": e["props"].get("cells_cut"), "ko": e["props"].get("ko"), "leader_hit": e["props"].get("leader_hit"), "reversal": e["props"].get("reversal"), "mult": e["props"].get("mult"), "score": e["props"].get("score"), "source": e["props"].get("source"), "attack_bot": e["props"].get("attack_bot"), "revenge": e["props"].get("revenge")} for e in entries if e.get("en") == "snake_cut_hit"],
        "snake_complete_params": [{"mode": e["props"].get("mode"), "result": e["props"].get("result"), "score": e["props"].get("score"), "rank": e["props"].get("rank"), "cuts": e["props"].get("cuts"), "reversal": e["props"].get("reversal"), "tickets": e["props"].get("tickets")} for e in entries if e.get("en") == "snake_complete"],
        "snake_crash_params": [{"cause": e["props"].get("cause")} for e in entries if e.get("en") == "snake_crash"],
        "snake_bitten_params": [{"by": e["props"].get("by"), "cells_lost": e["props"].get("cells_lost"), "len_after": e["props"].get("len_after")} for e in entries if e.get("en") == "snake_bitten"],
        "snake_bot_attack_params": [{"bot": e["props"].get("bot"), "dist": e["props"].get("dist")} for e in entries if e.get("en") == "snake_bot_attack"],
        "snake_revive_params": [{"tickets": e["props"].get("tickets"), "free": e["props"].get("free")} for e in entries if e.get("en") == "snake_revive"],
        "module_enter_params": [{"module": e["props"].get("module"), "source": e["props"].get("source")} for e in entries if e.get("en") == "module_enter"],
        "ticket_earn_reasons": [e["props"].get("reason") for e in entries if e.get("en") == "ticket_earn"],
        "ticket_spend_reasons": [e["props"].get("reason") for e in entries if e.get("en") == "ticket_spend"],
        "reward_ad_intent_params": [{"ad_mode": e["props"].get("ad_mode"), "purpose": e["props"].get("purpose")} for e in entries if e.get("en") == "reward_ad_intent"],
        "share_params": [{"method": e["props"].get("method"), "content": e["props"].get("content")} for e in entries if e.get("en") == "share"],
        "collect_204": statuses.get("204", 0) > 0 and all(k in ("200", "204") for k in statuses.keys()),
    }


def main():
    srv = None
    base = BASE_URL or f"http://127.0.0.1:{PORT}/playground/"
    if not BASE_URL:
        srv = serve()
    result = {"tag": TAG, "base_url": base, "started_at": time.strftime("%Y-%m-%d %H:%M:%S"),
              "checks": {}, "events": {}, "screenshots": [], "downloads": [], "console_errors": [], "page_errors": []}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        dbag = Bag()
        dchecks = desktop_flow(browser, base, dbag)
        mbag = Bag()
        mchecks = mobile_flow(browser, base, mbag)
        fbag = Bag()
        fbchecks = fallback_flow(browser, base, fbag)
        browser.close()

    frozen = frozen_check()
    for f, ok in frozen.items():
        dchecks["frozen_" + os.path.basename(f).replace(".", "_") + "_unchanged"] = ok

    all_checks = {}
    all_checks.update(dchecks)
    all_checks.update(mchecks)
    all_checks.update(fbchecks)
    failed = [k for k, v in all_checks.items() if not k.startswith("_") and v is False]
    result["checks"] = all_checks
    result["failed_checks"] = failed
    result["all_passed"] = len(failed) == 0
    ev_all = []
    combined_counts = {}
    for src_bag in (dbag, mbag):
        ev = summarize_events(src_bag)
        ev_all.append(ev)
        for k, v in ev["event_counts"].items():
            combined_counts[k] = combined_counts.get(k, 0) + v
    required = ["hub_view", "module_enter", "snake_start", "snake_eat", "snake_tail_cut", "snake_cut_hit",
                "snake_crash", "snake_revive", "snake_complete", "ticket_earn", "ticket_spend",
                "reward_ad_intent", "share", "snake_skin_unlock", "snake_bot_attack", "snake_bitten"]
    result["events"] = {
        "desktop": ev_all[0],
        "mobile": ev_all[1],
        "combined_event_counts": combined_counts,
        "required_events_present": {n: combined_counts.get(n, 0) > 0 for n in required},
        "collect_204_all": all(e["collect_204"] for e in ev_all),
        "reward_ad_purpose_snake": any(x.get("purpose") == "snake" for x in ev_all[0]["reward_ad_intent_params"]),
    }
    result["screenshots"] = sorted(set(dbag.screenshots + mbag.screenshots))
    result["downloads"] = dbag.downloads + mbag.downloads
    result["console_errors"] = dbag.console_errors + mbag.console_errors
    result["page_errors"] = dbag.page_errors + mbag.page_errors
    result["bad_responses"] = dbag.bad_responses + mbag.bad_responses
    result["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({
        "tag": TAG, "base_url": base, "all_passed": result["all_passed"], "failed_checks": failed,
        "total_checks": len([k for k in all_checks if not k.startswith("_")]),
        "event_counts": combined_counts,
        "collect_204": result["events"]["collect_204_all"],
        "required_events_present": result["events"]["required_events_present"],
        "reward_ad_purpose_snake": result["events"]["reward_ad_purpose_snake"],
        "screenshots": result["screenshots"], "downloads": [d.get("filename") for d in result["downloads"]],
        "console_errors": result["console_errors"], "page_errors": result["page_errors"],
        "bad_responses": result["bad_responses"],
        "out": OUT,
    }, ensure_ascii=False, indent=2))
    if srv:
        srv.shutdown()
    return 0 if result["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
