#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 Day2 「폭탄 돌리기 타이머」(playground/bomb-timer.html) + 허브 LIVE 7 문구 로컬·라이브 전수 검증 (Playwright)

검증 항목 (791·792행 확정 명세)
  · 공통: JS 콘솔·페이지 에러 0 / 1280·375 가로 스크롤 0 / 같은 출처 4xx 0 / AdSense head·privacy 푸터·adMode=own
  · 명세: 프리셋 3종(짧게 12~22s·보통 18~36s·길게 28~52s) 실측 범위 / 4단계 경계(65·35·12%) /
          틱 간격 0.95→0.80 / 0.62→0.44 / 0.32→0.20 / 0.18→0.11s 구간 내 선형 보간 /
          스피드 릴레이 링(1~3패스 4.5s → 4~7패스 −0.25s → 8패스~ −0.20s, 하한 2.2s)
  · 체크리스트 ①: 종료 경합 차단(isExploded 선잠금 · 폭발 시점 패스 +1 없음)
  · 체크리스트 ②: 400ms 디바운스(딤) + pointer 이동 >12px 드래그 무시 + touch-action: manipulation
  · 체크리스트 ③: visibilitychange hidden 동안 타이머 정지 · 복귀 후 이어서 진행(즉사 폭주 0)
  · 체크리스트 ④: DOM/aria/data-*/콘솔에 잔여 초 노출 0(?? 고정) · vibrate/AudioContext try/catch 래핑
  · 플러스원: 4단계 심박·글로우·햅틱 / MY BEST 근접(신기록 1회 남음)·돌파(NEW BEST)·결과 패널 Δ /
              3모드 + 파티 주제 50선 + 1080×1350 결과 카드 PNG 저장
  · 기록: pg_records_v1 모드별 TOP5(패스 많은 순 · max 병합) · 초기화 2단계 · PlaygroundAuth 보드 등록
  · GA4: game_start / game_finish / new_record / card_download 4종만 · 직접입력 벌칙 텍스트 전송 0
  · 허브: 폭탄 돌리기 타이머 카드 LIVE · LIVE 7 · 준비중 20(총 27) · 기존 LIVE 6장 무손상 · 썸네일 640×480
  · 동결: 기존 6종 게임·공용 자산·privacy·ads.txt sha256 불변
  · 스톱워치 병합 방향 코드 확인(Math.min) 라인 기록

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_bomb_timer.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_bomb_timer.py
"""
import functools
import hashlib
import http.server
import io
import json
import math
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
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-bomb-timer-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-bomb-timer-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8796)
BASE_URL = os.environ.get("PG_BASE_URL")
if BASE_URL:
    BASE = BASE_URL if BASE_URL.endswith("/") else BASE_URL + "/"
else:
    BASE = f"http://127.0.0.1:{PORT}/playground/"

BOMB_URL = BASE + "bomb-timer.html"
HUB_URL = BASE
PRIVACY_URL = BASE.replace("/playground/", "/") + "privacy.html"

BAD_COPY = ["잭팟", "환전", "도박", "x5", "X5", "현금 보상"]
REQ_COPY = ["무료 오락용", "유료 결제 없음", "현금/상품/경품 없음", "개인정보 직접 수집 없음"]

FROZEN_FILES = {
    "playground/brain-snap.html": "cbe94e30bb2f2309ff59ecdf306da40497e0aab4f697d33216fa6839447a0d27",
    "playground/brain-levels.js": "b0a34d2c62c5c787a6ff2703a0a8705ea1af60296b6e83fb3b4b03191febdf6e",
    "playground/neon-ladder.html": "621083c63bfff64a4e66bdb3b98f4eec8ece13196076e867a60ebd521b1e0f0f",
    "playground/tail-cut-snake.html": "c7792a204de43b5ba7583ba6b6085924ffca1f1af05cac0ee5213bd3cdea1791",
    "playground/classic-snake.html": "93e6fe6124bb4901661b4056cd26b037e12cafe15a382bb8ed7e9d61881b6318",
    "playground/stopwatch-5s.html": "1afe61e92b17e1eeead1f5c98ad7abf63f37504959409b2850c99b9fae6082fa",
    "playground/newyear-card.html": "d47cb04fb20730936e91712935a3a839dcc453fde6fa06c561298a207215ea4f",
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
    return page.evaluate("window.__bombTimerDebug.snapshot()")


def ev(page, js):
    return page.evaluate(js)


def main():
    srv = None if BASE_URL else serve_local()
    cases = []

    def check(name, cond, detail=None):
        cases.append({"name": name, "ok": bool(cond), "detail": detail})
        mark = "PASS" if cond else "FAIL"
        if not cond:
            print(f"[{mark}] {name} :: {detail}")

    facts = {}
    bag = Bag()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # ═══════════ 1) HTTP·정적 확인 (로컬 또는 라이브) ═══════════
        try:
            with urllib.request.urlopen(BOMB_URL, timeout=20) as r:
                bomb_status = r.status
                bomb_body = r.read()
            with urllib.request.urlopen(HUB_URL, timeout=20) as r:
                hub_status = r.status
                hub_body = r.read()
            with urllib.request.urlopen(PRIVACY_URL, timeout=20) as r:
                privacy_status = r.status
        except Exception as e:
            bomb_status = hub_status = privacy_status = 0
            bomb_body = hub_body = b""
            facts["http_error"] = repr(e)
        facts["http"] = {"bomb": bomb_status, "hub": hub_status, "privacy": privacy_status,
                         "bomb_bytes": len(bomb_body), "hub_bytes": len(hub_body)}
        check("http_bomb_200", bomb_status == 200, bomb_status)
        check("http_hub_200", hub_status == 200, hub_status)
        check("http_privacy_200", privacy_status == 200, privacy_status)

        if not BASE_URL:
            local_bomb = open(os.path.join(REPO_ROOT, "playground", "bomb-timer.html"), "rb").read()
            local_hub = open(os.path.join(REPO_ROOT, "playground", "index.html"), "rb").read()
            check("http_bomb_sha_match", hashlib.sha256(bomb_body).hexdigest() == hashlib.sha256(local_bomb).hexdigest(),
                  {"served": hashlib.sha256(bomb_body).hexdigest()[:16], "local": hashlib.sha256(local_bomb).hexdigest()[:16]})
            check("http_hub_sha_match", hashlib.sha256(hub_body).hexdigest() == hashlib.sha256(local_hub).hexdigest(), True)
        else:
            local_bomb = open(os.path.join(REPO_ROOT, "playground", "bomb-timer.html"), "rb").read()
            local_hub = open(os.path.join(REPO_ROOT, "playground", "index.html"), "rb").read()
            check("live_bomb_sha_match", hashlib.sha256(bomb_body).hexdigest() == hashlib.sha256(local_bomb).hexdigest(),
                  {"live": hashlib.sha256(bomb_body).hexdigest()[:16], "local": hashlib.sha256(local_bomb).hexdigest()[:16]})
            check("live_hub_sha_match", hashlib.sha256(hub_body).hexdigest() == hashlib.sha256(local_hub).hexdigest(),
                  {"live": hashlib.sha256(hub_body).hexdigest()[:16], "local": hashlib.sha256(local_hub).hexdigest()[:16]})

        # ═══════════ 2) 동결 파일 해시 ═══════════
        frozen_res = {}
        frozen_ok = True
        for rel, exp in FROZEN_FILES.items():
            fp = os.path.join(REPO_ROOT, rel)
            got = sha256_file(fp) if os.path.exists(fp) else "MISSING"
            frozen_res[rel] = got == exp
            if got != exp:
                frozen_ok = False
        facts["frozen_files"] = frozen_res
        check("frozen_files_unchanged", frozen_ok, {k: v for k, v in frozen_res.items() if not v})

        # ═══════════ 3) 스톱워치 병합 방향(Math.min) 코드 확인 ═══════════
        st_path = os.path.join(REPO_ROOT, "playground", "stopwatch-5s.html")
        auth_path = os.path.join(REPO_ROOT, "playground", "assets", "playground-auth.js")
        rules_path = os.path.join(REPO_ROOT, "playground", "tools", "firestore.rules")
        st_lines = open(st_path, encoding="utf-8").read().splitlines()
        auth_lines = open(auth_path, encoding="utf-8").read().splitlines()
        rule_lines = open(rules_path, encoding="utf-8").read().splitlines()

        def find_lines(lines, pattern):
            rx = re.compile(pattern)
            return [(i + 1, ln.strip()) for i, ln in enumerate(lines) if rx.search(ln)]

        st_cmp = find_lines(st_lines, r"function cmpRec|a\.absDiffMs\) \|\| 0\) - \(Number\(b\.absDiffMs|entry\.absDiffMs < prevBest")
        auth_cmp = find_lines(auth_lines, r"function isBetter|kind === 'absDiff'\) return Number\(nextValue\) < Number\(prevValue\)|function localCompare|a\.absDiffMs\) \|\| 0\) - \(Number\(b\.absDiffMs")
        rules_cmp = find_lines(rule_lines, r"function isImprovement|isStopwatchBoard\(boardId\) \? next\.value < prev\.value")
        facts["stopwatch_merge_direction"] = {
            "direction": "Math.min (absDiffMs 낮을수록 상위)",
            "stopwatch_lines": st_cmp,
            "auth_lines": auth_cmp,
            "rules_lines": rules_cmp,
        }
        ok_min = (any("a.absDiffMs" in t and "b.absDiffMs" in t for _, t in st_cmp)
                  and any("entry.absDiffMs < prevBest" in t for _, t in st_cmp)
                  and any("Number(nextValue) < Number(prevValue)" in t for _, t in auth_cmp)
                  and any("next.value < prev.value" in t for _, t in rules_cmp))
        check("stopwatch_merge_is_min", ok_min, facts["stopwatch_merge_direction"])

        # ═══════════ 4) 모바일 375 컨텍스트: 정적·기본 상태 ═══════════
        ctx = browser.new_context(viewport={"width": 375, "height": 812}, device_scale_factor=2, has_touch=True, accept_downloads=True)
        page = ctx.new_page()
        bag.attach(page)
        page.goto(BOMB_URL, wait_until="load")
        page.wait_for_timeout(600)

        check("title_ok", "폭탄 돌리기 타이머" in page.title(), page.title())
        check("version_meta_v1", page.locator('meta[name="version"]').get_attribute("content") == "v1.0.0")
        check("canonical_ok", "bomb-timer.html" in (page.locator('link[rel="canonical"]').get_attribute("href") or ""))
        check("adsense_head", page.locator('script[src*="pagead2.googlesyndication.com/pagead/js/adsbygoogle.js"]').count() == 1)
        check("privacy_footer_link", page.locator('footer a[href="../privacy.html"]').count() == 1)
        check("admode_own", page.evaluate("document.body.getAttribute('data-ad-mode')") == "own")
        check("no_ticket_wallet", page.locator("#ticketBalance").count() == 0 and "티켓 차감 없음" in page.inner_text("body"))
        check("no_js_errors_initial", len(bag.page_errors) == 0, bag.page_errors[:3])
        check("no_console_errors_initial", len(bag.console_errors) == 0, bag.console_errors[:3])
        check("no_bad_same_origin", len(bag.bad_responses) == 0, bag.bad_responses[:3])

        body_text = page.inner_text("body")
        bad = [w for w in BAD_COPY if w in body_text]
        miss = [w for w in REQ_COPY if w not in body_text]
        check("copy_bad_none", len(bad) == 0, bad)
        check("copy_required_present", len(miss) == 0, miss)
        check("unlimited_copy", "100% 무제한 플레이" in body_text)

        # 가로 스크롤 0 (375)
        sw = page.evaluate("document.documentElement.scrollWidth")
        check("mobile_375_no_hscroll", sw <= 375, {"scrollWidth": sw, "innerWidth": 375})

        # 옵션 UI
        check("mode_buttons_3", page.locator(".mode-btn").count() == 3)
        check("preset_buttons_3", page.locator("[data-preset]").count() == 3)
        check("penalty_buttons_4", page.locator(".penalty-btn").count() == 4)
        check("big_btn_height_72", page.locator("#actionBtn").bounding_box()["height"] >= 72,
              page.locator("#actionBtn").bounding_box())
        check("btn_touch_action_manipulation", page.evaluate("getComputedStyle(document.getElementById('actionBtn')).touchAction") == "manipulation")
        dial_box = page.locator("#bombWrap").bounding_box()
        check("dial_size_ge_220", dial_box["width"] >= 220 and abs(dial_box["width"] - dial_box["height"]) < 2, dial_box)

        # 상수·곡선 (순수 함수)
        consts = ev(page, "window.__bombTimerDebug.constants")
        facts["constants"] = consts
        check("preset_bounds", consts["PRESETS"] == {"short": [12000, 22000], "normal": [18000, 36000], "long": [28000, 52000]}, consts["PRESETS"])
        tick_pts = ev(page, """(() => { const d = window.__bombTimerDebug;
            return [1, 0.825, 0.65, 0.5, 0.35, 0.235, 0.12, 0.06, 0].map(r => Math.round(d.tickIntervalForRatio(r) * 100) / 100); })()""")
        facts["tick_endpoints"] = tick_pts
        # 정확한 지점: r=1→950, r=.65→800, r=.35→440, r=.12→200, r=0→110 (0.12 미만 구간은 0에서 110)
        tick_exact = ev(page, """(() => { const d = window.__bombTimerDebug;
            return { r1: d.tickIntervalForRatio(1), r065: d.tickIntervalForRatio(0.65), r035: d.tickIntervalForRatio(0.35),
                     r012: d.tickIntervalForRatio(0.12), r0: d.tickIntervalForRatio(0), r05: d.tickIntervalForRatio(0.5) }; })()""")
        facts["tick_exact"] = tick_exact
        check("tick_exact_values",
              abs(tick_exact["r1"] - 950) < 0.01 and abs(tick_exact["r065"] - 800) < 0.01 and
              abs(tick_exact["r035"] - 440) < 0.01 and abs(tick_exact["r012"] - 200) < 0.01 and
              abs(tick_exact["r0"] - 110) < 0.01 and abs(tick_exact["r05"] - 530) < 0.01, tick_exact)
        # 구간 내 단조 감소(같은 단계 안에서만 — 단계 경계에서는 의도적 점프: 0.80→0.62 등)
        mono = ev(page, """(() => { const d = window.__bombTimerDebug; let ok = true;
            for (let s = 0; s < 100; s++) { const r1 = s / 100, r2 = (s + 1) / 100;
              if (d.stageForRatio(r1) !== d.stageForRatio(r2)) continue;
              const a = d.tickIntervalForRatio(r1), b = d.tickIntervalForRatio(r2);
              if (b < a - 1e-9) ok = false; }
            return ok; })()""")
        check("tick_monotonic_within_stage", mono is True)
        stages_pts = ev(page, """(() => { const d = window.__bombTimerDebug;
            return [1, 0.65, 0.6499, 0.35, 0.3499, 0.12, 0.1199, 0].map(r => d.stageForRatio(r)); })()""")
        facts["stage_boundaries"] = stages_pts
        check("stage_boundaries", stages_pts == ["SAFE", "SAFE", "HURRY", "HURRY", "DANGER", "DANGER", "CRITICAL", "CRITICAL"], stages_pts)

        ring_pts = ev(page, """(() => { const d = window.__bombTimerDebug;
            return [1,2,3,4,5,6,7,8,9,10,13,14,15,20,40].map(k => d.ringLimitForPass(k)); })()""")
        facts["ring_limits"] = ring_pts
        check("ring_rule_values", ring_pts == [4500, 4500, 4500, 4250, 4000, 3750, 3500, 3300, 3100, 2900, 2300, 2200, 2200, 2200, 2200], ring_pts)

        topics = ev(page, "window.__bombTimerDebug.topics()")
        facts["topics_count"] = len(topics)
        facts["topics_cats"] = sorted(set(t.split("|")[0] for t in topics))
        check("topics_50", len(topics) == 50, len(topics))
        check("topics_5_categories_10_each", all(sum(1 for t in topics if t.startswith(c + "|")) == 10 for c in ["음식·카페", "일상·직장", "여행·장소", "엔터·취미", "말장난·순발력"]))

        # 주제 교체 + 자유 모드 숨김
        t0 = page.inner_text("#topicText")
        page.click("#topicSwapBtn")
        page.wait_for_timeout(80)
        t1 = page.inner_text("#topicText")
        check("topic_swap_changes", t0 != t1 and len(t1) > 2, [t0, t1])
        page.click('.mode-btn[data-mode="free"]')
        page.wait_for_timeout(100)
        check("free_mode_hides_topic", page.locator("#topicCard").is_hidden() and page.locator("#topicFreeNote").is_visible())
        page.click('.mode-btn[data-mode="speed"]')
        page.wait_for_timeout(100)
        check("speed_mode_shows_topic", page.locator("#topicCard").is_visible())
        page.click('.mode-btn[data-mode="classic"]')
        page.wait_for_timeout(100)

        # 준비 화면 스크린샷
        page.screenshot(path=os.path.join(SHOT_DIR, "bomb_ready_375.png"))
        page.screenshot(path=os.path.join(SHOT_DIR, "bomb_ready_375_full.png"), full_page=True)

        # ═══════════ 5) 프리셋 범위 실측 (숨김 타이머 무작위) ═══════════
        ev(page, "window.__bombTimerDebug.setManual(true)")
        preset_obs = {}
        for pr in ["short", "normal", "long"]:
            vals = []
            for _ in range(4):
                ev(page, f"window.__bombTimerDebug.start({{mode:'free', preset:'{pr}'}})")
                elapsed = 0
                while elapsed < 60000:
                    s = page.evaluate("window.__bombTimerDebug.advance(100)")
                    elapsed += 100
                    if s["phase"] != "running":
                        break
                vals.append(elapsed)
                check(f"preset_{pr}_no_pass0_record", s["result"] is not None and s["result"]["passes"] == 0 and s["result"]["reason"] == "bomb", s.get("result"))
            lo, hi = consts["PRESETS"][pr]
            ok = all(lo <= v <= hi + 100 for v in vals)
            preset_obs[pr] = {"samples_ms": vals, "range_ms": [lo, hi], "ok": ok}
            check(f"preset_{pr}_range_observed", ok, vals)
        facts["preset_observed"] = preset_obs

        # ═══════════ 6) 실시간 진행 관측: 단계 전환 + 틱 가속 ═══════════
        ev(page, "window.__bombTimerDebug.start({mode:'free', targetMs:10000})")
        tick_times = []
        stage_changes = []
        last_tick = 0
        last_stage = None
        elapsed = 0
        for i in range(1, 1001):
            s = page.evaluate("window.__bombTimerDebug.advance(10)")
            elapsed += 10
            if last_stage is None:
                last_stage = s["stage"]
                stage_changes.append({"elapsed_ms": 0, "stage": s["stage"]})
            if s["stage"] != last_stage:
                last_stage = s["stage"]
                stage_changes.append({"elapsed_ms": elapsed, "stage": s["stage"]})
            if s["tickCount"] > last_tick:
                for _ in range(s["tickCount"] - last_tick):
                    tick_times.append(elapsed)
                last_tick = s["tickCount"]
            if s["phase"] != "running":
                break
        tick_deltas = [tick_times[0]] + [tick_times[i] - tick_times[i - 1] for i in range(1, len(tick_times))]
        facts["observed_ticks_target_10000"] = {
            "tick_count": len(tick_times), "tick_times_ms": tick_times, "tick_deltas_ms": tick_deltas,
            "stage_changes": stage_changes, "exploded_at_ms": elapsed,
        }
        check("observed_stage_transitions",
              [x["stage"] for x in stage_changes] == ["SAFE", "HURRY", "DANGER", "CRITICAL"] and
              3400 <= stage_changes[1]["elapsed_ms"] <= 3600 and 6400 <= stage_changes[2]["elapsed_ms"] <= 6600 and
              8700 <= stage_changes[3]["elapsed_ms"] <= 8900, stage_changes)
        check("observed_explosion_at_target", elapsed == 10000, elapsed)
        check("observed_tick_non_increasing", all(tick_deltas[i] <= tick_deltas[i - 1] + 1 for i in range(1, len(tick_deltas))), tick_deltas)
        # 관측 틱 간격 vs 이론값(구간 내 선형 보간)
        max_err = 0
        for idx, t in enumerate(tick_times):
            ratio_at_prev = max(0.0, (10000 - (tick_times[idx - 1] if idx else 0)) / 10000.0)
            exp_iv = ev(page, f"window.__bombTimerDebug.tickIntervalForRatio({ratio_at_prev})")
            max_err = max(max_err, abs(tick_deltas[idx] - exp_iv))
        facts["observed_ticks_target_10000"]["max_abs_err_vs_curve_ms"] = round(max_err, 2)
        check("observed_tick_matches_curve", max_err <= 15, max_err)
        check("observed_tick_first_last", 940 <= tick_deltas[0] <= 970 and 100 <= tick_deltas[-1] <= 130, [tick_deltas[0], tick_deltas[-1]])
        win = {"SAFE(0-1s)": sum(1 for t in tick_times if t <= 1000), "HURRY(3.5-4.5s)": sum(1 for t in tick_times if 3500 <= t <= 4500),
               "DANGER(6.6-7.6s)": sum(1 for t in tick_times if 6600 <= t <= 7600), "CRITICAL(8.9-9.9s)": sum(1 for t in tick_times if 8900 <= t <= 9900)}
        facts["tick_rate_windows"] = win
        wv = list(win.values())
        check("tick_rate_ascending", wv[0] <= wv[1] <= wv[2] <= wv[3] and wv[3] > wv[0], win)

        # ═══════════ 7) 체크리스트 ① 종료 경합 차단 ═══════════
        ev(page, "localStorage.removeItem('pg_records_v1')")
        s = ev(page, "window.__bombTimerDebug.start({mode:'classic', targetMs:1000}); window.__bombTimerDebug.advance(1000)")
        after_pass = ev(page, "window.__bombTimerDebug.pass()")
        race_res = ev(page, "window.__bombTimerDebug.snapshot()")
        facts["race_1_explode_then_pass"] = {"after_advance": {"phase": s["phase"], "passes": s["passes"], "isExploded": s["isExploded"]},
                                             "after_late_pass": {"phase": after_pass["phase"], "passes": after_pass["passes"]}}
        check("race_explode_locks_before_pass", s["phase"] == "stopped" and s["isExploded"] and s["passes"] == 0 and
              after_pass["passes"] == 0 and race_res["passes"] == 0, facts["race_1_explode_then_pass"])

        # 폭발 직전 패스는 인정 → 직후 패스 중복 없음
        ev(page, "window.__bombTimerDebug.start({mode:'classic', targetMs:2000}); window.__bombTimerDebug.advance(1999)")
        p1 = ev(page, "window.__bombTimerDebug.pass()")
        p2 = ev(page, "window.__bombTimerDebug.advance(1)")     # remaining 0 → explode
        p3 = ev(page, "window.__bombTimerDebug.pass()")
        facts["race_2_pass_at_1999_then_explode"] = {
            "after_pass": {"passes": p1["passes"], "phase": p1["phase"]},
            "after_explode": {"passes": p2["passes"], "phase": p2["phase"], "result": p2["result"]["passes"] if p2["result"] else None},
            "after_post_pass": {"passes": p3["passes"]},
        }
        check("race_pass_before_zero_counts_once", p1["passes"] == 1 and p1["phase"] == "running" and
              p2["phase"] == "stopped" and p2["result"] and p2["result"]["passes"] == 1 and p3["passes"] == 1,
              facts["race_2_pass_at_1999_then_explode"])

        # 같은 시점(잔여 <=0)에 패스가 먼저 들어온 경우 → 폭발만 잠그고 +1 없음
        ev(page, "window.__bombTimerDebug.start({mode:'classic', targetMs:2000}); window.__bombTimerDebug.advance(1500)")
        rp = ev(page, "window.__bombTimerDebug.racePass(7)")
        rp2 = ev(page, "window.__bombTimerDebug.pass()")
        facts["race_3_pass_after_zero_deadline"] = {"after_racePass": {"phase": rp["phase"], "passes": rp["passes"], "isExploded": rp["isExploded"],
                                                                         "result": rp["result"]["passes"] if rp["result"] else None},
                                                     "after_more_pass": rp2["passes"]}
        check("race_pass_at_or_after_zero_no_increment", rp["phase"] == "stopped" and rp["isExploded"] and rp["passes"] == 0 and
              rp["result"] and rp["result"]["passes"] == 0 and rp2["passes"] == 0, facts["race_3_pass_after_zero_deadline"])

        # ═══════════ 8) 체크리스트 ② 디바운스·드래그 (실시간) ═══════════
        ev(page, "window.__bombTimerDebug.setManual(false)")
        ev(page, "window.__bombTimerDebug.start({mode:'classic', targetMs:60000})")
        page.locator("#actionBtn").scroll_into_view_if_needed()
        page.wait_for_timeout(120)
        box = page.locator("#actionBtn").bounding_box()
        cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        page.mouse.click(cx, cy)
        page.wait_for_timeout(40)
        s1 = snap(page)
        page.wait_for_timeout(80)
        op = page.evaluate("parseFloat(getComputedStyle(document.getElementById('actionBtn')).opacity)")
        page.mouse.click(cx, cy)
        page.wait_for_timeout(30)
        s2 = snap(page)
        page.wait_for_timeout(420)
        cool_after = snap(page)["cooling"]
        page.mouse.click(cx, cy)
        page.wait_for_timeout(40)
        s3 = snap(page)
        page.wait_for_timeout(460)
        # 드래그 >12px 무시
        page.mouse.move(cx, cy)
        page.mouse.down()
        page.mouse.move(cx + 26, cy + 6, steps=5)
        page.mouse.up()
        page.wait_for_timeout(40)
        s4 = snap(page)
        # 미세 이동(5px)은 탭으로 인정
        page.mouse.move(cx, cy)
        page.mouse.down()
        page.mouse.move(cx + 5, cy + 2, steps=2)
        page.mouse.up()
        page.wait_for_timeout(40)
        s5 = snap(page)
        facts["debounce_drag"] = {
            "after_click1": {"passes": s1["passes"], "cooling": s1["cooling"]},
            "cooling_opacity_120ms": op,
            "immediate_click2_passes": s2["passes"],
            "cooling_after_470ms": cool_after,
            "click_after_cooldown_passes": s3["passes"],
            "drag_26px_passes": s4["passes"],
            "move_5px_passes": s5["passes"],
            "touch_action": page.evaluate("getComputedStyle(document.getElementById('actionBtn')).touchAction"),
        }
        check("debounce_first_pass_counts", s1["passes"] == 1 and s1["cooling"] is True, facts["debounce_drag"])
        check("debounce_visual_dim", op < 0.95, op)
        check("debounce_immediate_second_ignored", s2["passes"] == 1, s2["passes"])
        check("debounce_releases_after_400ms", cool_after is False and s3["passes"] == 2, facts["debounce_drag"])
        check("drag_gt_12px_ignored", s4["passes"] == 2, s4["passes"])
        check("micro_move_counts_as_tap", s5["passes"] == 3, s5["passes"])
        check("touch_action_manipulation", facts["debounce_drag"]["touch_action"] == "manipulation")

        # 진행 중 옵션 잠금 + 주제 교체 가능 + 커스텀 입력 Space 가드
        check("options_disabled_while_running", page.locator(".mode-btn").first.is_disabled() and page.locator("[data-preset]").first.is_disabled())
        check("topic_swap_enabled_while_running", not page.locator("#topicSwapBtn").is_disabled())
        tt0 = page.inner_text("#topicText")
        page.click("#topicSwapBtn")
        page.wait_for_timeout(60)
        check("topic_swap_works_while_running", page.inner_text("#topicText") != tt0)

        # 모바일 터치 탭 (좌표 재계산)
        page.wait_for_timeout(460)
        page.locator("#actionBtn").scroll_into_view_if_needed()
        page.wait_for_timeout(100)
        box = page.locator("#actionBtn").bounding_box()
        cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        before_tap = snap(page)["passes"]
        page.touchscreen.tap(cx, cy)
        page.wait_for_timeout(60)
        after_tap = snap(page)["passes"]
        facts["touch_tap"] = {"before": before_tap, "after": after_tap}
        check("touch_tap_passes", after_tap == before_tap + 1, facts["touch_tap"])

        # Space 패스
        page.wait_for_timeout(460)
        page.evaluate("document.activeElement && document.activeElement.blur()")
        page.keyboard.press("Space")
        page.wait_for_timeout(50)
        sp = snap(page)["passes"]
        check("space_key_passes", sp == after_tap + 1, {"after_tap": after_tap, "after_space": sp})
        facts["button_after_running"] = {"btnText": snap(page)["btnText"], "bannerHidden": snap(page)["bannerHidden"]}
        check("banner_hidden_while_running", snap(page)["bannerHidden"] is True)

        # ═══════════ 9) 체크리스트 ③ 백그라운드 탭 전환 ═══════════
        ev(page, "window.__bombTimerDebug.start({mode:'free', targetMs:1500})")
        page.wait_for_timeout(300)
        pre_vis = snap(page)
        ev(page, "Object.defineProperty(document,'hidden',{configurable:true,get:()=>true}); document.dispatchEvent(new Event('visibilitychange'))")
        page.wait_for_timeout(1800)
        during_vis = snap(page)
        ev(page, "Object.defineProperty(document,'hidden',{configurable:true,get:()=>false}); document.dispatchEvent(new Event('visibilitychange'))")
        page.wait_for_timeout(120)
        after_vis = snap(page)
        page.wait_for_timeout(1500)
        final_vis = snap(page)
        facts["visibility"] = {
            "before_hidden": {"phase": pre_vis["phase"], "tickCount": pre_vis["tickCount"]},
            "after_1800ms_hidden": {"phase": during_vis["phase"], "tickCount": during_vis["tickCount"], "isExploded": during_vis["isExploded"]},
            "just_resumed": {"phase": after_vis["phase"], "tickCount": after_vis["tickCount"], "isExploded": after_vis["isExploded"]},
            "after_resume_1500ms": {"phase": final_vis["phase"], "tickCount": final_vis["tickCount"], "isExploded": final_vis["isExploded"]},
        }
        check("visibility_hidden_pauses_no_explosion",
              pre_vis["phase"] == "running" and during_vis["phase"] == "running" and not during_vis["isExploded"] and
              after_vis["phase"] == "running" and not after_vis["isExploded"], facts["visibility"])
        check("visibility_hidden_no_tick_runaway", during_vis["tickCount"] == pre_vis["tickCount"], facts["visibility"])
        check("visibility_resume_continues_and_explodes_later",
              final_vis["phase"] == "stopped" and final_vis["isExploded"], facts["visibility"])

        # ═══════════ 10) 체크리스트 ④ 난독화·권한 가드 ═══════════
        ev(page, "window.__bombTimerDebug.setManual(true)")
        ev(page, "window.__bombTimerDebug.start({mode:'classic', targetMs:23456}); window.__bombTimerDebug.advance(5000)")
        leak_scan = page.evaluate("""(() => {
            const txt = document.body.innerText;
            const attrs = [];
            document.querySelectorAll('*').forEach(el => { for (const a of el.attributes) attrs.push(a.name + '=' + a.value); });
            return { txt, attrs, remain: document.getElementById('remainBadge').textContent,
                     dialAria: document.getElementById('bombCanvas').getAttribute('aria-label'),
                     snapKeys: Object.keys(window.__bombTimerDebug.snapshot()) };
        })()""")
        s_leak = snap(page)
        hay = leak_scan["txt"] + "\n" + "\n".join(leak_scan["attrs"]) + "\n" + json.dumps(s_leak, ensure_ascii=False) + "\n" + "\n".join(bag.console_all)
        tokens = ["23456", "23.456", "23.45", "23.4", "23.5", "18456", "18.456", "18.45", "18.4", "18.5"]
        hits = [t for t in tokens if t in hay]
        bad_keys = [k for k in leak_scan["snapKeys"] if re.search(r"(remaining|elapsedMs|targetMs|ratio|missile|deadline)", k, re.I)]
        facts["obfuscation"] = {"remain_text": leak_scan["remain"], "token_hits": hits, "snapshot_keys": leak_scan["snapKeys"], "bad_snapshot_keys": bad_keys}
        check("no_remaining_seconds_in_dom_attrs_snapshot_console", len(hits) == 0 and leak_scan["remain"] == "??" and len(bad_keys) == 0, facts["obfuscation"])
        check("snapshot_has_no_remaining_or_target", not any(k in leak_scan["snapKeys"] for k in ["remaining", "remainingMs", "elapsedMs", "targetMs", "bombTotalMs", "ratio"]),
              leak_scan["snapKeys"])

        # 스크린샷: 진행 중(신기록 근접 리본·DANGER 등)
        ev(page, "localStorage.setItem('pg_records_v1', JSON.stringify({version:1,games:{bomb_timer:{classic:[{passes:5,score:5,mode:'classic',date:'2026-12-23T00:00:00.000Z'}],free:[],speed:[]}}}))")
        ev(page, "window.__bombTimerDebug.start({mode:'classic', targetMs:10000}); window.__bombTimerDebug.advance(3600)")
        for _ in range(4):
            page.evaluate("window.__bombTimerDebug.advance(400); window.__bombTimerDebug.pass()")
        page.wait_for_timeout(120)
        page.locator("#stageCard").scroll_into_view_if_needed()
        page.wait_for_timeout(250)
        page.screenshot(path=os.path.join(SHOT_DIR, "bomb_running_375.png"))
        ev(page, "window.__bombTimerDebug.advance(3000)")
        page.wait_for_timeout(120)
        page.screenshot(path=os.path.join(SHOT_DIR, "bomb_danger_375.png"))
        ev(page, "window.__bombTimerDebug.advance(1000)")
        page.wait_for_timeout(120)
        page.screenshot(path=os.path.join(SHOT_DIR, "bomb_critical_375.png"))

        # ═══════════ 11) MY BEST 근접·돌파 + 결과 Δ ═══════════
        ev(page, "window.__bombTimerDebug.start({mode:'classic', targetMs:20000})")
        page.locator("#actionBtn").scroll_into_view_if_needed()
        page.wait_for_timeout(80)
        btn_y_before = page.locator("#actionBtn").bounding_box()["y"]
        live_obs = []
        for i in range(7):
            r = page.evaluate("window.__bombTimerDebug.advance(400), window.__bombTimerDebug.pass()")
            live_obs.append({"passes": r["passes"], "ribbon": r["liveRibbon"], "proximity": r["proximityShown"], "newBest": r["liveNewBest"]})
        page.wait_for_timeout(80)
        btn_y_after = page.locator("#actionBtn").bounding_box()["y"]
        facts["ribbon_layout_shift_px"] = round(abs(btn_y_after - btn_y_before), 2)
        check("ribbon_no_layout_shift", abs(btn_y_after - btn_y_before) < 1.0, facts["ribbon_layout_shift_px"])
        res = ev(page, "window.__bombTimerDebug.advance(20000)")
        dom_res = page.evaluate("""(() => ({ passes: document.getElementById('resPasses').textContent, best: document.getElementById('resBest').textContent,
            delta: document.getElementById('resDelta').textContent, mode: document.getElementById('resMode').textContent,
            note: document.getElementById('recordNote').textContent, penalty: document.getElementById('penaltyResult').textContent,
            boom: document.getElementById('boomLine').textContent, ribbon: document.getElementById('bestRibbon').hidden ? '' : document.getElementById('bestRibbon').textContent }))()""")
        facts["live_best"] = {"passes_seq": live_obs, "result": res["result"], "dom": dom_res}
        check("live_best_proximity_at_best_minus_1", live_obs[3]["passes"] == 4 and live_obs[3]["ribbon"] == "🔥 신기록 1회 남음!", live_obs[3])
        check("live_best_breakthrough", live_obs[5]["passes"] == 6 and live_obs[5]["ribbon"] == "🏆 NEW BEST!" and live_obs[5]["newBest"] is True, live_obs[5])
        check("result_new_best_delta",
              res["result"]["newBest"] is True and res["result"]["delta"] == 2 and res["result"]["prevBest"] == 5 and res["result"]["best"] == 7,
              res["result"])
        check("result_dom_delta_and_ribbon",
              dom_res["delta"] == "+2" and dom_res["best"] == "7회" and dom_res["passes"] == "7회" and "NEW RECORD" in dom_res["note"] and
              "NEW RECORD" in dom_res["ribbon"] and "총 7회 패스 끝에 폭발!" in dom_res["boom"] and "커피 쏘기 당첨!" in dom_res["penalty"], dom_res)

        # 결과 패널·카드 스크린샷 + PNG 다운로드
        page.locator("#resultPanel").scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        page.screenshot(path=os.path.join(SHOT_DIR, "bomb_result_375.png"))
        page.screenshot(path=os.path.join(SHOT_DIR, "bomb_result_375_full.png"), full_page=True)
        cv = page.evaluate("(() => { const c = document.getElementById('resultCanvas'); return [c.width, c.height]; })()")
        check("result_canvas_1080x1350", cv == [1080, 1350], cv)
        import base64
        du = page.evaluate("document.getElementById('resultCanvas').toDataURL('image/png')")
        card_path = os.path.join(SHOT_DIR, "bomb_result_card_1080x1350.png")
        open(card_path, "wb").write(base64.b64decode(du.split(",")[1]))
        try:
            with page.expect_download(timeout=6000) as dl:
                page.click("#saveCardBtn")
            d = dl.value
            dl_path = os.path.join(SHOT_DIR, "bomb_result_card_download.png")
            d.save_as(dl_path)
            im = Image.open(dl_path)
            facts["card_download"] = {"filename": d.suggested_filename, "size": os.path.getsize(dl_path), "dim": list(im.size)}
            check("card_download_png_1080x1350", im.size == (1080, 1350) and os.path.getsize(dl_path) > 20000 and
                  re.match(r"bomb-timer-classic-7pass\.png$", d.suggested_filename) is not None, facts["card_download"])
        except Exception as e:
            facts["card_download"] = {"error": repr(e)}
            check("card_download_png_1080x1350", False, repr(e))
        check("card_download_ga_event", any(b["en"] == "card_download" for b in bag.batches) or
              "card_download" in page.evaluate("(window.dataLayer||[]).filter(a=>a&&a[0]==='event').map(a=>a[1])"))

        # 두 번째 라운드: 신기록 아님 + Δ 음수 + TOP5 2위
        ev(page, "window.__bombTimerDebug.start({mode:'classic', targetMs:20000})")
        for _ in range(3):
            page.evaluate("window.__bombTimerDebug.advance(400); window.__bombTimerDebug.pass()")
        res2 = ev(page, "window.__bombTimerDebug.advance(20000)")
        dom2 = page.evaluate("({delta: document.getElementById('resDelta').textContent, best: document.getElementById('resBest').textContent, note: document.getElementById('recordNote').textContent, ribbon: document.getElementById('bestRibbon').hidden ? '' : document.getElementById('bestRibbon').textContent})")
        facts["second_round"] = {"result": res2["result"], "dom": dom2}
        check("second_round_delta_negative_rank3",
              res2["result"]["newBest"] is False and res2["result"]["delta"] == -4 and res2["result"]["rank"] == 3 and
              dom2["delta"] == "-4" and dom2["note"].startswith("TOP5 3위") and dom2["ribbon"] == "", facts["second_round"])
        check("records_sorted_desc_top5",
              [r["passes"] for r in res2["records"]["classic"]] == [7, 5, 3], res2["records"]["classic"])

        # 첫 기록(빈 저장소) → delta '첫 기록' + new_record GA
        ev(page, "localStorage.removeItem('pg_records_v1'); window.__bombTimerDebug.resetRecords()")
        ev(page, "window.__bombTimerDebug.start({mode:'free', targetMs:20000})")
        page.evaluate("window.__bombTimerDebug.advance(400); window.__bombTimerDebug.pass(); window.__bombTimerDebug.advance(400); window.__bombTimerDebug.pass()")
        res3 = ev(page, "window.__bombTimerDebug.advance(20000)")
        dom3 = page.evaluate("({delta: document.getElementById('resDelta').textContent, best: document.getElementById('resBest').textContent})")
        facts["first_record"] = {"result": res3["result"], "dom": dom3}
        check("first_record_delta_and_newbest", res3["result"]["prevBest"] is None and res3["result"]["delta"] is None and
              res3["result"]["newBest"] is True and dom3["delta"] == "첫 기록" and dom3["best"] == "2회", facts["first_record"])

        # TOP5 상한 5개
        for k in range(1, 9):
            ev(page, f"window.__bombTimerDebug.start({{mode:'speed', targetMs:60000}})")
            for _ in range(k):
                page.evaluate("window.__bombTimerDebug.advance(500); window.__bombTimerDebug.pass()")
            page.evaluate("window.__bombTimerDebug.advance(60000)")
        recs = ev(page, "window.__bombTimerDebug.getRecords()")
        facts["top5_cap_speed"] = recs["speed"]
        check("records_top5_cap_sorted", [r["passes"] for r in recs["speed"]] == [8, 7, 6, 5, 4], recs["speed"])

        # 기록 모달 + 초기화 2단계 + 다른 게임 보존
        ev(page, "localStorage.setItem('pg_records_v1', JSON.stringify({version:1,games:Object.assign(JSON.parse(localStorage.getItem('pg_records_v1')).games, {classic_snake:{comfort:[{score:99,length:10,foods:10,level:2,date:'2026-12-23T00:00:00.000Z'}]}})}))")
        page.locator("#openRecordsBtn").scroll_into_view_if_needed()
        page.click("#openRecordsBtn")
        page.wait_for_timeout(150)
        check("records_modal_opens", page.locator("#recordsModal").is_visible())
        page.click('.rec-tab[data-mode="speed"]')
        page.wait_for_timeout(80)
        rows = page.evaluate("Array.from(document.querySelectorAll('#recordList .rec-item')).map(li => li.textContent)")
        facts["records_modal_rows"] = rows[:3]
        check("records_modal_local_list", len(rows) == 5 and "8회" in rows[0], rows[:2])
        page.click('.rec-src-btn[data-src="global"]')
        page.wait_for_timeout(500)
        global_txt = page.inner_text("#globalList")
        facts["community_tab_text"] = global_txt[:120]
        check("community_tab_no_crash", len(global_txt) > 0, global_txt[:80])
        page.click('.rec-src-btn[data-src="local"]')
        page.wait_for_timeout(60)
        page.click("#resetRecordsBtn")
        page.wait_for_timeout(60)
        armed_txt = page.inner_text("#resetRecordsBtn")
        still_there = len(ev(page, "window.__bombTimerDebug.getRecords().speed")) > 0
        page.click("#resetRecordsBtn")
        page.wait_for_timeout(80)
        after_reset = ev(page, "window.__bombTimerDebug.getRecords()")
        all_after = ev(page, "JSON.parse(localStorage.getItem('pg_records_v1')).games.classic_snake")
        facts["reset_2step"] = {"armed_text": armed_txt, "still_before_second": still_there, "after_reset": after_reset, "other_game_kept": all_after}
        check("records_reset_two_step", "한 번 더" in armed_txt and still_there and after_reset["classic"] == [] and after_reset["free"] == [] and after_reset["speed"] == [] and all_after and len(all_after["comfort"]) == 1,
              facts["reset_2step"])
        page.keyboard.press("Escape")
        page.wait_for_timeout(80)
        check("records_modal_esc_closes", page.locator("#recordsModal").is_hidden())

        # ═══════════ 12) 스피드 릴레이 링 타이머 실측 ═══════════
        ev(page, "window.__bombTimerDebug.setManual(true); localStorage.removeItem('pg_records_v1')")
        s = ev(page, "window.__bombTimerDebug.start({mode:'speed', targetMs:60000}); window.__bombTimerDebug.advance(4500)")
        facts["speed_initial_ring_explode"] = {"phase": s["phase"], "reason": s["result"]["reason"] if s["result"] else None, "passes": s["passes"]}
        check("speed_initial_ring_4500_explodes", s["phase"] == "stopped" and s["result"] and s["result"]["reason"] == "ring" and s["passes"] == 0, facts["speed_initial_ring_explode"])

        ev(page, "window.__bombTimerDebug.start({mode:'speed', targetMs:500000})")
        limits = facts["ring_limits"]
        acc_pass = []
        for k in range(1, 22):
            if k <= 3:
                lim = 4500
            elif k <= 7:
                lim = 4500 - 250 * (k - 3)
            else:
                lim = max(2200, 3500 - 200 * (k - 7))
            a = page.evaluate(f"window.__bombTimerDebug.advance({lim - 1})")
            p_ = page.evaluate("window.__bombTimerDebug.pass()")
            acc_pass.append({"k": k, "limit": lim, "before": a["passes"], "after": p_["passes"]})
        late = ev(page, "window.__bombTimerDebug.advance(2200)")
        facts["speed_ring_sequence"] = {"accepted": acc_pass, "final": {"phase": late["phase"], "passes": late["passes"], "reason": late["result"]["reason"] if late["result"] else None}}
        check("speed_ring_sequence_21_passes", all(x["after"] == x["k"] for x in acc_pass), acc_pass[:4] + acc_pass[-3:])
        check("speed_ring_floor_2200_explodes", late["phase"] == "stopped" and late["result"] and late["result"]["reason"] == "ring" and late["passes"] == 21, facts["speed_ring_sequence"]["final"])

        # ═══════════ 13) 커스텀 벌칙: 로컬 표시만, 전송 0 ═══════════
        ev(page, "window.__bombTimerDebug.toReady()")
        page.locator(".penalty-btn[data-penalty='custom']").scroll_into_view_if_needed()
        page.click(".penalty-btn[data-penalty='custom']")
        page.wait_for_timeout(80)
        check("custom_penalty_input_visible", page.locator("#customPenaltyInput").is_visible())
        secret = "비밀벌칙토큰42"
        page.fill("#customPenaltyInput", secret)
        page.wait_for_timeout(60)
        # 대기 상태에서 입력창에 포커스한 채 Space를 눌러도 게임은 시작되지 않음(입력만 됨)
        page.focus("#customPenaltyInput")
        page.keyboard.press("Space")
        page.wait_for_timeout(60)
        check("space_in_input_not_start_or_pass", snap(page)["phase"] == "ready" and snap(page)["passes"] == 0, snap(page)["phase"])
        page.evaluate("document.activeElement && document.activeElement.blur()")
        ev(page, "window.__bombTimerDebug.start({mode:'classic', targetMs:30000})")
        page.wait_for_timeout(50)
        page.evaluate("document.activeElement && document.activeElement.blur()")
        ev(page, "window.__bombTimerDebug.advance(500)")
        page.keyboard.press("Space")
        page.wait_for_timeout(60)
        check("space_key_passes_after_blur", snap(page)["passes"] == 1, snap(page)["passes"])
        s_cp = ev(page, "window.__bombTimerDebug.advance(30000)")
        dom_pen = page.inner_text("#penaltyResult")
        sent_hits = [r for r in bag.requests if secret in r["url"] or secret in r["post"]]
        ls_all = page.evaluate("JSON.stringify(Object.assign({}, localStorage))")
        dl_all = page.evaluate("JSON.stringify((window.dataLayer||[]).map(a=>Array.from(a).map(x=>typeof x==='object'?JSON.stringify(x):String(x))))")
        facts["custom_penalty"] = {"result_penalty": s_cp["result"]["penaltyText"] if s_cp["result"] else None, "dom": dom_pen,
                                   "in_localstorage": secret in ls_all, "in_datalayer": secret in dl_all, "sent_hits": len(sent_hits)}
        check("custom_penalty_result_shows_local", s_cp["result"] and secret in s_cp["result"]["penaltyText"] and secret in dom_pen, facts["custom_penalty"])
        check("custom_penalty_not_stored_or_sent", (secret not in ls_all) and (secret not in dl_all) and len(sent_hits) == 0, facts["custom_penalty"])
        # 원복
        ev(page, "window.__bombTimerDebug.setPenalty('coffee')")
        page.click(".penalty-btn[data-penalty='coffee']") if not page.locator(".penalty-btn[data-penalty='coffee']").is_disabled() else None

        # ═══════════ 14) GA4 4종만 (새 페이지에서 깨끗하게) ═══════════
        ctx_ga = browser.new_context(viewport={"width": 375, "height": 812})
        pga = ctx_ga.new_page()
        bag2 = Bag(); bag2.attach(pga)
        pga.goto(BOMB_URL, wait_until="load")
        pga.wait_for_timeout(500)
        pga.evaluate("window.__bombTimerDebug.setManual(true); window.__bombTimerDebug.start({mode:'classic', targetMs:20000})")
        for _ in range(3):
            pga.evaluate("window.__bombTimerDebug.advance(500); window.__bombTimerDebug.pass()")
        pga.evaluate("window.__bombTimerDebug.advance(20000)")
        pga.wait_for_timeout(200)
        pga.locator("#resultPanel").scroll_into_view_if_needed()
        pga.wait_for_timeout(150)
        try:
            with pga.expect_download(timeout=5000) as dl2:
                pga.click("#saveCardBtn")
            dl2.value.save_as(os.path.join(SHOT_DIR, "ga_card_download.png"))
        except Exception:
            pass
        pga.wait_for_timeout(500)
        dl_events = pga.evaluate("(window.dataLayer||[]).filter(a=>a&&a[0]==='event').map(a=>({name:a[1], params:a[2]||{}}))")
        net_events = [b["en"] for b in bag2.batches]
        game_dl = [e for e in dl_events if e["name"] != "page_view"]   # gtag 'config'가 만드는 page_view 제외
        names = sorted(set([e["name"] for e in game_dl] + [n for n in net_events if n and n != "page_view"]))
        facts["ga_events"] = {"datalayer": dl_events, "net": net_events, "names": names}
        allowed = {"game_start", "game_finish", "new_record", "card_download"}
        check("ga_only_4_events", set(names) == allowed, names)
        gs = [e for e in dl_events if e["name"] == "game_start"]
        gf = [e for e in dl_events if e["name"] == "game_finish"]
        nr = [e for e in dl_events if e["name"] == "new_record"]
        cd = [e for e in dl_events if e["name"] == "card_download"]
        check("ga_game_start_params", gs and gs[0]["params"].get("game_key") == "bomb_timer" and gs[0]["params"].get("mode") == "classic" and gs[0]["params"].get("duration_preset") in ("short", "normal", "long"), gs[:1])
        check("ga_game_finish_params", gf and gf[0]["params"].get("game_key") == "bomb_timer" and gf[0]["params"].get("total_passes") == 3 and "duration_sec" in gf[0]["params"], gf[:1])
        check("ga_new_record_once", len(nr) == 1 and nr[0]["params"].get("game_key") == "bomb_timer", nr)
        check("ga_card_download_params", cd and cd[0]["params"].get("game_key") == "bomb_timer", cd[:1])
        check("ga_net_collect_allowed", all(n in allowed or n == "page_view" or n is None for n in net_events) and len(bag2.batches) > 0, {"net_events": net_events, "count": len(bag2.batches)})
        check("ga_no_collect_errors", len(bag2.console_errors) == 0, bag2.console_errors[:3])
        ctx_ga.close()

        # ═══════════ 15) AudioContext·vibrate throw 가드 ═══════════
        ctx_t = browser.new_context(viewport={"width": 375, "height": 812})
        p_t = ctx_t.new_page()
        bag_t = Bag(); bag_t.attach(p_t)
        p_t.add_init_script("""
            try { Object.defineProperty(window, 'AudioContext', {configurable:true, get(){ throw new Error('AudioContext blocked'); }}); } catch(e) {}
            try { Object.defineProperty(window, 'webkitAudioContext', {configurable:true, get(){ throw new Error('webkitAudioContext blocked'); }}); } catch(e) {}
            try { navigator.vibrate = function(){ throw new Error('vibrate blocked'); }; } catch(e) {}
        """)
        p_t.goto(BOMB_URL, wait_until="load")
        p_t.wait_for_timeout(400)
        check("guard_init_throwers_active", p_t.evaluate("(() => { try { navigator.vibrate(10); return false; } catch(e){ return true; } })()") is True)
        p_t.evaluate("window.__bombTimerDebug.setManual(false); window.__bombTimerDebug.start({mode:'classic', targetMs:1200})")
        p_t.wait_for_timeout(350)
        p_t.evaluate("window.__bombTimerDebug.pass()")
        p_t.wait_for_timeout(1100)
        st_t = snap(p_t)
        facts["throw_guard"] = {"phase": st_t["phase"], "isExploded": st_t["isExploded"], "page_errors": bag_t.page_errors[:3], "console_errors": bag_t.console_errors[:3]}
        check("guard_audio_vibrate_throw_no_errors", st_t["phase"] == "stopped" and len(bag_t.page_errors) == 0 and len(bag_t.console_errors) == 0, facts["throw_guard"])
        ctx_t.close()

        # ═══════════ 16) Auth 보드 등록·병합 방향(max) ═══════════
        auth_info = ev(page, """(() => { const A = window.PlaygroundAuth;
            return { version: A.VERSION, boards: ['bomb_timer_classic','bomb_timer_free','bomb_timer_speed'].map(id => A.BOARDS[id] || null),
                     betterScore: A.isBetter('score', 7, 5), betterAbsDiff: A.isBetter('absDiff', 5, 7) }; })()""")
        facts["auth"] = auth_info
        check("auth_boards_registered", all(b is not None and b["game"] == "bomb_timer" and b["kind"] == "score" for b in auth_info["boards"]), auth_info["boards"])
        check("auth_merge_direction_max_vs_min", auth_info["betterScore"] is True and auth_info["betterAbsDiff"] is True, auth_info)
        check("auth_version_1_1_0_kept", auth_info["version"] == "1.1.0", auth_info["version"])
        rules_text = open(rules_path, encoding="utf-8").read()
        check("firestore_rules_bomb_board_added", "bomb_timer_(classic|free|speed)" in rules_text)

        # ═══════════ 17) 허브 ═══════════
        page.goto(HUB_URL, wait_until="load")
        page.wait_for_timeout(700)
        hub = page.evaluate("""(() => {
            const cards = Array.from(document.querySelectorAll('.mcard'));
            const live = cards.filter(c => c.getAttribute('data-status') === 'live');
            const soon = cards.filter(c => c.getAttribute('data-status') === 'soon');
            const bomb = document.querySelector('[data-card-id="bomb-timer"]');
            const hero = document.getElementById('hero-bomb-timer');
            const betBlock = document.getElementById('cat-bet');
            const img = bomb ? bomb.querySelector('.m-media img') : null;
            return {
              summary: document.getElementById('homeSummary').textContent,
              total: cards.length, live: live.length, soon: soon.length,
              liveIds: live.map(c => c.getAttribute('data-card-id')),
              liveHrefs: live.map(c => c.getAttribute('href')),
              bomb: bomb ? { tag: bomb.tagName, status: bomb.getAttribute('data-status'), href: bomb.getAttribute('href'),
                             badge: bomb.querySelector('.badge') ? bomb.querySelector('.badge').textContent : '',
                             cta: bomb.querySelector('.m-cta') ? bomb.querySelector('.m-cta').textContent : '',
                             title: bomb.querySelector('h3') ? bomb.querySelector('h3').textContent : '',
                             img: img ? img.getAttribute('src') : '', imgLoaded: img ? (img.complete && img.naturalWidth) : 0,
                             imgW: img ? img.naturalWidth : 0, imgH: img ? img.naturalHeight : 0 } : null,
              hero: hero ? { href: hero.getAttribute('href'), text: hero.textContent } : null,
              betCounts: betBlock ? betBlock.querySelector('.cat-counts').textContent : '',
              bodyHasLive5: document.body.innerText.includes('LIVE 5'),
              staticHtmlLive7: true
            };
        })()""")
        facts["hub"] = hub
        check("hub_summary_live7", "LIVE 7" in hub["summary"] and "준비중 20" in hub["summary"], hub["summary"])
        check("hub_counts_27_7_20", hub["total"] == 27 and hub["live"] == 7 and hub["soon"] == 20, {"total": hub["total"], "live": hub["live"], "soon": hub["soon"]})
        check("hub_bomb_card_live", hub["bomb"] and hub["bomb"]["status"] == "live" and hub["bomb"]["href"] == "bomb-timer.html" and
              hub["bomb"]["tag"] == "A" and hub["bomb"]["badge"] == "LIVE" and "폭탄 돌리기" in hub["bomb"]["title"] and
              "폭탄 돌리기" in hub["bomb"]["cta"], hub["bomb"])
        check("hub_bomb_thumb_640x480", hub["bomb"] and hub["bomb"]["imgW"] == 640 and hub["bomb"]["imgH"] == 480 and hub["bomb"]["imgLoaded"] > 0, hub["bomb"])
        check("hub_bomb_hero_btn", hub["hero"] and hub["hero"]["href"] == "bomb-timer.html", hub["hero"])
        check("hub_old_live5_copy_gone", (not hub["bodyHasLive5"]) and ("LIVE 5 · 준비중 21" not in hub_body.decode("utf-8", "ignore")) and ("LIVE 5종" not in hub_body.decode("utf-8", "ignore")),
              {"bodyHasLive5": hub["bodyHasLive5"]})
        check("hub_existing_live_cards_intact",
              set(["brain-snap", "neon-ladder", "tail-snake", "classic-snake", "newyear-card", "stopwatch-5s"]).issubset(set(hub["liveIds"])), hub["liveIds"])
        check("hub_bet_category_counts", "LIVE 2" in hub["betCounts"] and "준비중 2" in hub["betCounts"], hub["betCounts"])
        check("hub_375_no_hscroll", page.evaluate("document.documentElement.scrollWidth") <= 375, page.evaluate("document.documentElement.scrollWidth"))
        page.screenshot(path=os.path.join(SHOT_DIR, "hub_375.png"))
        page.screenshot(path=os.path.join(SHOT_DIR, "hub_375_full.png"), full_page=True)
        # 허브 카드 클릭 → bomb-timer 이동
        page.locator('[data-card-id="bomb-timer"]').click()
        page.wait_for_load_state("load")
        page.wait_for_timeout(400)
        check("hub_click_bomb_navigates", page.url.endswith("/playground/bomb-timer.html"), page.url)
        ctx.close()

        # ═══════════ 18) 데스크톱 1280 ═══════════
        ctx_d = browser.new_context(viewport={"width": 1280, "height": 900})
        pd = ctx_d.new_page()
        bag_d = Bag(); bag_d.attach(pd)
        pd.goto(BOMB_URL, wait_until="load")
        pd.wait_for_timeout(500)
        check("desktop_1280_no_hscroll", pd.evaluate("document.documentElement.scrollWidth") <= 1280, pd.evaluate("document.documentElement.scrollWidth"))
        check("desktop_no_errors", len(bag_d.page_errors) == 0 and len(bag_d.console_errors) == 0, bag_d.page_errors[:2] + bag_d.console_errors[:2])
        pd.screenshot(path=os.path.join(SHOT_DIR, "bomb_desktop_1280.png"))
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
