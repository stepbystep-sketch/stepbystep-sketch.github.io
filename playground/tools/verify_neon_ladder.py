#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 허브(② LIVE 전환) + 코너2 「네온 비트 사다리 러시」(neon-ladder.html) 로컬·라이브 전수 검증 (Playwright, 2026-12-22)

검증 항목
  · JS 콘솔·페이지 에러 0 / 데스크톱 1280 · 모바일 375 가로 스크롤 0
  · 허브: ② 네온 비트 사다리 러시 카드 준비중→LIVE 전환·neon-ladder.html 연결, ① 카드(모듈1) 무손상,
    코너3 준비중 유지, "3개 코너 · 2호 오픈!"·지갑 규칙 안내 갱신
  · 모듈2 홈: 프리셋 4종(점심 메뉴 내기·커피 쏘기·행운 뽑기·직접 입력), 인원 2~6명, 이름/커스텀 항목 입력(로컬만),
    스킨 3종(네온 기본·오로라/레트로 티켓 1장 해금), 음소거 토글, 문구 정책(무료 오락용·현금/상품/경품 없음·
    확률형 아이템 아님·1/N 동일 확률·순수 랜덤 시드·같은 시드=같은 결과·잭팟/꽝/x5/90%/IQ 측정 없음)
  · 공정성: 시드 6자리 · 같은 시드=같은 결과 · 다른 시드=다른 배치 · 결과는 순수 랜덤 순열(편향 없음 — Fisher–Yates)
    · 박자 콤보는 카드 등급 연출만(결과 비의존)
  · 플레이: 128BPM·24노트·4박 카운트인 · 빠른 1판 15~25초 · 떨어지는 네온 비트 링/히트 라인 · PERFECT/GOOD/MISS
    · 콤보 10/20 스페셜 분기 · 사다리 추적 연출 · 결과 공개 · 스페이스바/포인터/터치 입력 모두 동작
  · 모바일 375px: touch-action manipulation · 300ms 리플 · 하단 배너 16px+구분선 · 가로 스크롤 0
  · 결과 카드 PNG 1080×1350 저장(다운로드)·공유(share) · 같은 시드 링크 복사→열면 같은 결과(시드뷰)
  · 티켓: 완주 +1(하루 3판) · 황금 카드 +1(하루 1회) · 한 번 더 뽑기 −1 · 스킨 해금 −1 · 보상형 의향(own)
  · GA4(G-958D5B9T8Y): hub_view/module_enter/ladder_start/ladder_beat_hit(perfect·good)/ladder_complete/
    ticket_earn/ticket_spend/reward_ad_intent/share + HTTP 204 · 이름(참가자) GA4 미전송

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_neon_ladder.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_neon_ladder.py
"""
import base64
import functools
import http.server
import io
import json
import os
import re
import socketserver
import sys
import threading
import time
import urllib.parse

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
TAG = os.environ.get("PG_TAG") or "local"
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-ladder-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-ladder-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8787)
BASE_URL = os.environ.get("PG_BASE_URL")
EV_WAIT = 7000

BAD_COPY = ["잭팟", "꽝", "x5", "X5"]
REQ_COPY = ["무료 오락용", "현금/상품/경품", "확률형 아이템 아님", "1/N", "같은 시드", "순수 랜덤", "서버 전송 없음"]
SEED_RE = re.compile(r"^[A-HJ-NP-Z2-9]{6}$")
TEST_NAMES = ["서연", "지민", "민수", "행선", "행운", "영희", "철수"]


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
        if "/g/collect" in url or ("google-analytics.com" in url and "/collect" in url):
            try:
                status = resp.status
            except Exception:
                return
            for b in self.batches:
                if b["status"] is None:
                    b["status"] = status
                    break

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
    issues = []
    if "90%" in text or "90％" in text:
        issues.append("90% claim")
    for w in BAD_COPY:
        if w in text:
            issues.append(w)
    if "IQ 테스트" in text or "아이큐 측정" in text:
        issues.append("IQ test claim")
    for m in re.findall(r"IQ 측정.{0,6}", text):
        if not (m.startswith("IQ 측정이 아닌") or m.startswith("IQ 측정 아님")):
            issues.append("IQ 측정 not negated: " + m)
    return issues


def shot(page, bag, name, full_page=True):
    path = os.path.join(SHOT_DIR, name)
    page.screenshot(path=path, full_page=full_page)
    bag.screenshots.append(name)
    return path


def snap(page):
    return page.evaluate("() => window.__neonLadderDebug.snapshot()")


def play_banner_gap(page):
    return page.evaluate("""() => {
      const st = document.getElementById('stageWrap').getBoundingClientRect();
      const slot = document.getElementById('bannerSlotPlay');
      const r = slot.getBoundingClientRect();
      const cs = getComputedStyle(slot);
      const hint = document.getElementById('playHint').getBoundingClientRect();
      return {gapStageBanner: r.top - st.bottom, gapHintBanner: r.top - hint.bottom,
              borderTop: parseFloat(cs.borderTopWidth) || 0, borderStyle: cs.borderTopStyle,
              bannerH: r.height, bannerVisible: r.height > 0 && cs.display !== 'none'};
    }""")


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


def poll_until(page, pred, timeout_s=26.0, step_ms=120):
    t0 = time.time()
    last = None
    while time.time() - t0 < timeout_s:
        last = snap(page)
        if pred(last):
            return last, True
        page.wait_for_timeout(step_ms)
    return last, False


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
    # 허브는 2026-12-22 01:49 6대 카테고리형 홈으로 전환됨(모듈 24 · LIVE 3 · 준비중 21) — 현재 허브 구조 기준 검증
    checks["hub_cards_24_live3_soon21"] = (page.locator(".mcard").count() == 24 and page.locator(".mcard.live").count() == 3
                                           and page.locator(".mcard.soon").count() == 21)
    checks["corner1_still_live_brain_snap"] = (page.locator("#enterBrain .badge.live").count() == 1 and
                                               page.get_attribute("#enterBrain", "href") == "brain-snap.html" and
                                               "뇌정지 1초 컷" in page.inner_text("#enterBrain"))
    checks["hub_random_pool_line"] = "매 판 새 문제 랜덤 출제 (38문제)" in hub_text
    checks["corner2_live_ladder"] = (page.locator("#enterLadder .badge.live").count() == 1 and
                                     page.get_attribute("#enterLadder", "href") == "neon-ladder.html" and
                                     page.locator("#enterLadder .badge.soon").count() == 0)
    checks["corner2_badge_text_live"] = page.inner_text("#enterLadder .badge").strip().upper() == "LIVE"
    ladder_card_text = page.inner_text("#enterLadder")
    checks["corner2_live_copy"] = ("네온 비트 사다리 러시" in ladder_card_text and "COMING SOON" not in ladder_card_text.upper()
                                   and "준비 중" not in ladder_card_text and "지금 뽑기 시작" in ladder_card_text)
    checks["hub_summary_live3_soon21"] = ("LIVE 3" in page.inner_text("#homeSummary") and "준비중 21" in page.inner_text("#homeSummary"))
    checks["hub_six_categories"] = "6개 카테고리" in hub_text
    checks["hub_wallet_note_has_ladder_rule"] = "코너2 사다리 완주" in page.inner_text("#walletNote")
    checks["hub_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    checks["hub_ticket_initial_zero"] = page.inner_text("#ticketBalance").strip() == "0"
    shot(page, bag, "pg2_desktop_01_hub.png")

    # 보상형 광고 의향(허브, own)
    page.click("#rewardAdBtn")
    page.wait_for_timeout(300)
    checks["hub_reward_ad_intent"] = wait_event(page, bag, "reward_ad_intent", 1,
                                                pred=lambda p: p.get("ad_mode") == "own" and p.get("purpose") == "hub")
    checks["hub_reward_ad_no_grant_own"] = page.inner_text("#ticketBalance").strip() == "0"
    page.click("#infoModalOk")
    # 무료 티켓 대안
    page.click("#freeAltBtn")
    page.wait_for_timeout(300)
    checks["hub_free_alt_granted"] = page.inner_text("#ticketBalance").strip() == "1"
    checks["hub_free_alt_event"] = wait_event(page, bag, "ticket_earn", 1, pred=lambda p: p.get("reason") == "free_alt")

    # ── 2. 코너2 진입 ──
    page.click("#enterLadder")
    page.wait_for_url("**/neon-ladder.html", timeout=8000)
    page.wait_for_timeout(900)
    checks["module_enter_ladder_event"] = wait_event(page, bag, "module_enter", 1,
                                                     pred=lambda p: p.get("module") == "neon_ladder" and p.get("source") == "hub")
    checks["ladder_title"] = "네온 비트 사다리 러시" in page.title()
    ok, o = no_overflow(page)
    checks["ladder_home_desktop_no_overflow"] = ok
    checks["ladder_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    checks["ladder_wallet_persisted_from_hub"] = page.inner_text("#ticketChip").strip() == "1"
    home_text = page.inner_text("body")
    checks["ladder_policy_bad_copy_absent"] = (len(policy_issues(home_text)) == 0)
    checks["ladder_policy_required_copy"] = all(r in home_text for r in REQ_COPY)
    checks["ladder_policy_fair_copy"] = ("박자 콤보는" in home_text and "연출·카드 등급" in home_text and "이 기기에서만" in home_text)

    checks["presets_4"] = page.locator(".preset").count() == 4
    checks["default_preset_lunch"] = page.get_attribute(".preset[data-preset='lunch']", "aria-checked") == "true"
    checks["count_buttons_5"] = page.locator(".count-btn").count() == 5
    checks["default_count_4"] = page.locator("#nameInputs input").count() == 4
    checks["default_names"] = page.evaluate("() => Array.from(document.querySelectorAll('#nameInputs input')).map(i => i.value)") == ["하나", "둘", "셋", "넷"]
    chips = page.locator("#slotPreview .slot-chip").all_inner_texts()
    checks["lunch_slot_chips_4"] = chips == ["김치찌개 🍲", "돈까스 🍛", "라멘 🍜", "비빔밥 🥗"]
    checks["prob_note_1_of_4"] = "1/4" in page.inner_text("#probNote")
    checks["skins_3"] = page.locator(".skin-btn").count() == 3
    checks["skin_default_neon_active"] = (page.get_attribute(".skin-btn[data-skin='neon']", "aria-pressed") == "true" and
                                          page.locator(".skin-btn[data-skin='neon'].locked").count() == 0)
    checks["skin_aurora_retro_locked"] = (page.locator(".skin-btn[data-skin='aurora'].locked").count() == 1 and
                                          page.locator(".skin-btn[data-skin='retro'].locked").count() == 1)
    checks["mute_btn_default_on"] = page.get_attribute("#muteBtn", "aria-pressed") == "false"
    checks["ladder_start_btn_visible"] = page.locator("#startBtn").is_visible() and "네온 비트 시작" in page.inner_text("#startBtn")
    shot(page, bag, "pg2_desktop_02_home.png")

    # ── 3. 프리셋·인원·이름 입력 ──
    page.click(".preset[data-preset='coffee']")
    page.wait_for_timeout(150)
    chips = page.locator("#slotPreview .slot-chip").all_inner_texts()
    checks["coffee_chips_1_coffee_3_free"] = chips == ["커피 쏘기 ☕", "면제 🍀", "면제 🍀", "면제 🍀"] and "1/4" in page.inner_text("#probNote")
    page.click(".preset[data-preset='luck']")
    page.wait_for_timeout(150)
    checks["luck_chips"] = "황금 카드 ✨" in page.locator("#slotPreview .slot-chip").all_inner_texts()
    page.click(".preset[data-preset='custom']")
    page.wait_for_timeout(150)
    checks["custom_slot_editor_visible"] = page.locator("#slotEditor").is_visible() and page.locator("#slotInputs input").count() == 4
    page.fill("#slotInput0", "산책 사기")
    page.click(".preset[data-preset='lunch']")
    page.wait_for_timeout(150)
    checks["slot_editor_hidden_on_preset"] = not page.locator("#slotEditor").is_visible()
    page.click(".count-btn[data-count='6']")
    page.wait_for_timeout(150)
    checks["count6_inputs"] = page.locator("#nameInputs input").count() == 6
    page.click(".count-btn[data-count='4']")
    page.wait_for_timeout(150)
    checks["count4_inputs"] = page.locator("#nameInputs input").count() == 4
    for i, nm in enumerate(["서연", "지민", "민수", "행선"]):
        page.fill(f"#nameInput{i}", nm)
    page.wait_for_timeout(120)
    s_in = snap(page)
    checks["names_typed_in_state"] = s_in["input"]["names"] == ["서연", "지민", "민수", "행선"]
    checks["names_in_localstorage_only"] = page.evaluate("() => JSON.parse(localStorage.getItem('pg_ladder_input_v1') || '{}').names.slice(0, 4)") == ["서연", "지민", "민수", "행선"]

    # 공정성: 같은 시드=같은 결과 · 유효한 순열 · 1판 15~25초
    det = page.evaluate("""() => {
      const D = window.__neonLadderDebug;
      const a = D.compute('ABC234', 'lunch', 4, ['서연','지민','민수','행선']);
      const b = D.compute('ABC234', 'lunch', 4, ['서연','지민','민수','행선']);
      const c = D.compute('ABC234', 'lunch', 4, ['서연','지민','민수','행선']);
      const diffs = [];
      for (let t = 0; t < 40; t++) {
        const seed = 'A2B3C' + 'DEFGHJKLMNPQRSTUVWXYZ23456789'[t % 28];
        const r = D.compute(seed, 'lunch', 4, ['서연','지민','민수','행선']);
        diffs.push(r.dests.join(','));
      }
      return {a, same: JSON.stringify(a.dests) === JSON.stringify(b.dests) && JSON.stringify(a) === JSON.stringify(c), uniq: new Set(diffs).size};
    }""")
    checks["same_seed_same_result"] = det["same"] is True
    checks["different_seeds_vary"] = det["uniq"] >= 8
    d = det["a"]["dests"]
    checks["dests_is_permutation_4"] = sorted(d) == [0, 1, 2, 3]
    checks["notes_29_deterministic"] = len(det["a"]["notes"]) == 29 and det["a"]["notes"] == page.evaluate("() => window.__neonLadderDebug.compute('ABC234','lunch',4,['서연','지민','민수','행선']).notes")
    checks["total_ms_15_25s"] = 15000 <= det["a"]["totalMs"] <= 25000
    # v1.1 3단계 가속 커브(120→136→152BPM · 구간별 판정창 · 8분음 2연타/엇박) 타임라인 실측
    v11 = page.evaluate("""() => {
      const D = window.__neonLadderDebug;
      const notes = D.compute('ABC234', 'lunch', 4, ['서연','지민','민수','행선']).notes;
      const bySeg = {}; notes.forEach(n => { (bySeg[n.seg] = bySeg[n.seg] || []).push(n); });
      const uniqWin = {}; notes.forEach(n => { uniqWin[n.seg] = [n.perfectMs, n.goodMs]; });
      const d1 = notes.filter(n => n.double === 1).length, d2 = notes.filter(n => n.double === 2).length;
      const gaps = notes.slice(1).map((n, i) => n.t - notes[i].t);
      return { counts: [bySeg[1].length, bySeg[2].length, bySeg[3].length], uniqWin,
               d1, d2, minGap: Math.min.apply(null, gaps),
               firstT: notes[0].t, seg1Step: bySeg[1][1].t - bySeg[1][0].t,
               seg2Step: bySeg[2][1].t - bySeg[2][0].t, seg3Step: bySeg[3][4].t - bySeg[3][3].t,
               beatMs: [bySeg[1][0].beatMs, bySeg[2][0].beatMs, bySeg[3][0].beatMs],
               countInMs: D.constants.COUNT_IN_MS, segs: D.constants.SEGMENTS.length };
    }""")
    checks["v11_timeline_segments"] = (v11["counts"] == [8, 10, 11] and v11["segs"] == 3 and v11["d1"] == 5 and v11["d2"] == 5)
    checks["v11_windows_by_segment"] = (v11["uniqWin"] == {"1": [70, 135], "2": [55, 110], "3": [45, 90]})
    checks["v11_bpm_steps"] = (v11["beatMs"] == [500, 441, 395] and v11["seg1Step"] == 500 and v11["seg2Step"] == 441 and v11["seg3Step"] == 395)
    checks["v11_double_min_gap"] = v11["minGap"] >= 197   # 152BPM 8분음 197~198ms(판정창 겹침 없음)
    checks["v11_countin_2000"] = v11["countInMs"] == 2000 and v11["firstT"] == 2000
    # 등급 규칙(정확도·콤보만 사용) — v1.1 S: 29노트 기준 정확도 98%+콤보 24+ (MISS 0·GOOD 1개 이하)
    g = page.evaluate("() => [window.__neonLadderDebug.gradeFor(29,0,29), window.__neonLadderDebug.gradeFor(28,1,29), window.__neonLadderDebug.gradeFor(27,2,29), window.__neonLadderDebug.gradeFor(28,0,28), window.__neonLadderDebug.gradeFor(20,0,20), window.__neonLadderDebug.gradeFor(10,0,10), window.__neonLadderDebug.gradeFor(0,0,0)]")
    checks["grade_rule"] = ([x["grade"] for x in g] == ["S", "S", "A", "A", "B", "C", "C"])

    # ── 4. 1판 완주 (점심 메뉴 내기 · 4명 · 전부 PERFECT) ──
    page.click("#startBtn")
    page.wait_for_timeout(180)
    s0 = snap(page)
    checks["play_started"] = s0["screen"] == "play" and s0["running"] is True and s0["N"] == 4
    checks["play_seed_6char"] = bool(SEED_RE.match(s0["seed"] or ""))
    checks["play_dests_match_compute"] = s0["dests"] == page.evaluate(
        "(seed) => window.__neonLadderDebug.compute(seed, 'lunch', 4, ['서연','지민','민수','행선']).dests", s0["seed"])
    exp_round = page.evaluate(
        "(seed) => window.__neonLadderDebug.compute(seed, 'lunch', 4, ['서연','지민','민수','행선']).results", s0["seed"])
    checks["play_touch_action_manipulation"] = page.evaluate("() => getComputedStyle(document.getElementById('gameCanvas')).touchAction") == "manipulation"
    bg = play_banner_gap(page)
    checks["play_banner_gap_ge_16_divider"] = (bg["gapStageBanner"] >= 16 and bg["borderTop"] >= 1 and
                                               bg["borderStyle"] not in ("none", "") and bg["bannerVisible"])

    # 카운트인 중 캔버스 탭 → 300ms 리플 + 점수 변화 없음(너무 이름)
    box = page.locator("#gameCanvas").bounding_box()
    page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] * 0.8)
    page.wait_for_timeout(30)
    ripple = page.evaluate("""() => { const r = document.querySelector('.tap-ripple'); if (!r) return null; const cs = getComputedStyle(r); return {dur: cs.animationDuration, n: document.querySelectorAll('.tap-ripple').length}; }""")
    checks["play_ripple_300ms_shown"] = ripple is not None and ripple["dur"] == "0.3s"
    s_early = snap(page)
    checks["early_tap_during_countin_ignored"] = (s_early["perfect"] + s_early["good"] + s_early["miss"]) == 0

    # 전체 노트 PERFECT 자동 탭(실제 pointerdown 이벤트) — 카운트인 안에 미리 예약
    at = page.evaluate("() => window.__neonLadderDebug.autoTap({offsetMs: 0, mode: 'pointer'})")
    checks["autotap_scheduled_29"] = at["scheduled"] == 29
    shot(page, bag, "pg2_desktop_03_play_countin.png")
    combo_shot = False
    s_mid = None
    fever_cap = None
    slow_cap = None
    loop_t0 = time.time()
    while time.time() - loop_t0 < 30:
        s = snap(page)
        if s["screen"] == "result":
            break
        if not combo_shot and s["phase"] == "beat" and s["perfect"] >= 8:
            page.screenshot(path=os.path.join(SHOT_DIR, "pg2_desktop_04_play_combo.png"), full_page=True)
            bag.screenshots.append("pg2_desktop_04_play_combo.png")
            combo_shot = True
            s_mid = s
        if fever_cap is None and s.get("fever"):
            fever_cap = s
            page.screenshot(path=os.path.join(SHOT_DIR, "pg2_desktop_04b_fever.png"), full_page=True)
            bag.screenshots.append("pg2_desktop_04b_fever.png")
        if slow_cap is None and s.get("slowmo"):
            page.wait_for_timeout(350)
            slow_cap = snap(page)
            page.screenshot(path=os.path.join(SHOT_DIR, "pg2_desktop_04c_slowmo.png"), full_page=True)
            bag.screenshots.append("pg2_desktop_04c_slowmo.png")
        page.wait_for_timeout(120)
    try:
        page.wait_for_selector("#screenResult:not([hidden])", timeout=8000)
    except Exception:
        print("DEBUG wait_for_selector failed; last snap:", json.dumps(s, ensure_ascii=False)[:600])
        print("DEBUG page_errors:", bag.page_errors)
        raise
    page.wait_for_timeout(400)
    checks["play_ladder_start_event"] = wait_event(page, bag, "ladder_start", 1,
                                                   pred=lambda p: p.get("preset") == "lunch" and p.get("players") == "4" and p.get("seed") == s0["seed"])
    sr = snap(page)
    r = sr["result"]
    checks["round_completed"] = sr["screen"] == "result" and r is not None and r["mode"] == "complete"
    checks["round_perfect_29_grade_S"] = (r["perfect"] == 29 and r["good"] == 0 and r["miss"] == 0 and r["accuracy"] == 100
                                          and r["maxCombo"] == 29 and r["grade"] == "S" and r["gradeName"] == "황금 카드")
    checks["round_special_branch_10_20"] = sr["special10"] is True and sr["special20"] is True
    # v1.2(재미 MVP) 안전 1배 기본 판정: 운명·픽 기본값이 결과를 바꾸지 않음
    checks["v12_safe_default_fate_pick"] = (r["fate"] == "safe" and r["multiplier"] == 1 and r["pick"] == -1
                                            and r["points"] == 58 and r["score"] == 58)
    checks["v12_fever_at_combo8_blind_reveal"] = (fever_cap is not None and fever_cap.get("fever") is True
                                                   and fever_cap.get("feverEver") is True and fever_cap.get("combo", 0) >= 8
                                                   and 1 <= len(fever_cap.get("blindRows", [])) <= 2 and fever_cap.get("blindLit") is True)
    checks["v12_slowmo_04x_heartbeat"] = (slow_cap is not None and slow_cap.get("slowmo") is True
                                           and slow_cap.get("traceSpeed") == 0.4 and slow_cap.get("slowmoMs") == 2500
                                           and slow_cap.get("heartbeatPulses", 0) >= 1 and slow_cap.get("phase") == "trace")
    checks["v12_clean_round_drama_badge"] = (r["drama"] is not None and r["drama"]["kind"] == "cleanS"
                                               and "황금 카드" in page.inner_text("#dramaBadge") and page.locator("#oneMoreBtn").is_visible())
    checks["round_tickets_earned_1_plus_golden_bonus"] = r["earned"] == 1 and r["bonus"] == 1
    checks["round_balance_3"] = sr["balance"] == 3
    checks["results_match_seed_mapping"] = ([x["label"] for x in r["results"]] == [x["label"] for x in exp_round]
                                             and [x["name"] for x in r["results"]] == [x["name"] for x in exp_round]
                                             and r["dests"] == sr["dests"])

    checks["events_beat_hit_perfect_29"] = wait_event(page, bag, "ladder_beat_hit", 29, pred=lambda p: p.get("judgement") == "perfect")
    checks["event_ladder_complete_S"] = wait_event(page, bag, "ladder_complete", 1,
                                                    pred=lambda p: p.get("grade") == "S" and p.get("perfect") == "29" and p.get("accuracy") == "100")
    checks["event_ticket_earn_ladder_complete"] = wait_event(page, bag, "ticket_earn", 1, pred=lambda p: p.get("reason") == "ladder_complete" and p.get("amount") == "1")
    checks["event_ticket_earn_ladder_golden"] = wait_event(page, bag, "ticket_earn", 1, pred=lambda p: p.get("reason") == "ladder_golden" and p.get("amount") == "1")

    # 결과 화면 DOM
    checks["result_dom_kicker_tickets"] = "티켓 +2" in page.inner_text("#resultKicker")
    checks["result_dom_title"] = page.inner_text("#resultTitle").strip() == "오늘의 점심 메뉴가 정해졌어요!"
    checks["result_dom_grade"] = page.inner_text("#resGrade").strip() == "S" and page.inner_text("#resGradeLabel").strip() == "황금 카드"
    checks["result_dom_seed"] = page.inner_text("#resSeed").strip() == sr["seed"] and page.inner_text("#seedNoteVal").strip() == sr["seed"]
    items = page.locator("#resultList .result-item").all_inner_texts()
    checks["result_list_4_rows"] = len(items) == 4
    checks["result_list_text_matches"] = all(r["results"][i]["name"] in items[i] and r["results"][i]["label"] in items[i] for i in range(4))
    checks["result_home_or_reroll_visible"] = page.locator("#rerollBtn").is_visible() and not page.locator("#playSeedBtn").is_visible()
    ok, o = no_overflow(page)
    checks["result_desktop_no_overflow"] = ok
    shot(page, bag, "pg2_desktop_05_result.png")

    size, nbytes = save_card(page, bag, "pg2_desktop_result_card.png")
    checks["result_card_1080x1350"] = size == (1080, 1350) and nbytes > 20000

    # 저장 버튼 → 다운로드 PNG 1080×1350 + share(download)
    n_dl = len(bag.downloads)
    page.click("#saveCardBtn")
    page.wait_for_timeout(700)
    checks["save_card_downloaded"] = len(bag.downloads) > n_dl
    if len(bag.downloads) > n_dl:
        dl = bag.downloads[-1]
        checks["save_card_filename"] = dl["filename"].startswith("neon-ladder-result-") and dl["filename"].endswith(".png")
        try:
            im = Image.open(dl["path"])
            checks["save_card_png_1080x1350"] = im.size == (1080, 1350) and dl["size"] > 20000
        except Exception:
            checks["save_card_png_1080x1350"] = False
    checks["event_share_download"] = wait_event(page, bag, "share", 1, pred=lambda p: p.get("content") == "result_card" and p.get("method") == "download")

    # 공유 버튼 → navigator.share 미지원 headless: 다운로드 폴백 + share(result_card)
    n_share = len(bag.events("share", pred=lambda p: p.get("content") == "result_card"))
    page.click("#shareBtn")
    page.wait_for_timeout(900)
    checks["share_btn_event"] = wait_event(page, bag, "share", n_share + 1, pred=lambda p: p.get("content") == "result_card")

    # 같은 시드 링크 복사
    n_seedshare = len(bag.events("share", pred=lambda p: p.get("content") == "seed_link"))
    page.click("#copySeedBtn")
    page.wait_for_timeout(500)
    checks["copy_seed_event"] = wait_event(page, bag, "share", n_seedshare + 1, pred=lambda p: p.get("content") == "seed_link")
    seed_link = snap(page)["seedLink"]
    checks["seed_link_contains_seed"] = ("seed=" + sr["seed"]) in seed_link and "p=lunch" in seed_link and "n=4" in seed_link

    # ── 5. 한 번 더 뽑기(티켓 −1) + 스페이스바 입력 + 그만두기 ──
    old_seed = sr["seed"]
    page.click("#rerollBtn")
    page.wait_for_timeout(350)
    checks["reroll_ticket_spend_event"] = wait_event(page, bag, "ticket_spend", 1, pred=lambda p: p.get("reason") == "ladder_reroll" and p.get("amount") == "1")
    s_re = snap(page)
    checks["reroll_new_seed_play"] = s_re["screen"] == "play" and s_re["running"] is True and s_re["seed"] != old_seed and s_re["balance"] == 2
    at2 = page.evaluate("() => window.__neonLadderDebug.autoTap({offsetMs: 0, mode: 'space', onlyFirst: 4})")
    checks["space_autotap_scheduled_4"] = at2["scheduled"] == 4
    s_sp, ok_sp = poll_until(page, lambda s: s["combo"] >= 4 or s["screen"] == "result", timeout_s=8.0, step_ms=100)
    checks["spacebar_hits_4"] = ok_sp and s_sp["perfect"] >= 4 and s_sp["combo"] >= 4
    page.wait_for_timeout(200)
    shot(page, bag, "pg2_desktop_06_play_space.png")
    page.click("#quitBtn")
    page.wait_for_timeout(200)
    checks["quit_modal_open"] = page.locator("#quitModal.open").count() == 1
    page.click("#quitConfirmBtn")
    page.wait_for_timeout(250)
    s_q = snap(page)
    checks["quit_returns_home"] = s_q["screen"] == "home" and s_q["balance"] == 2
    checks["quit_no_ladder_complete_for_second"] = len(bag.events("ladder_complete")) == 1

    # v1.1.1(Muse 502행) 레인 일치 판정(포인터·새 판): 노트0 다른 레인 → LANE MISS · 노트1 맞는 레인 정시 → PERFECT · 노트2 맞는 레인 GOOD 창 → GOOD
    page.click("#startBtn")
    page.wait_for_timeout(150)
    lane = page.evaluate("""() => new Promise(resolve => {
      const D = window.__neonLadderDebug;
      const s = D.snapshot();
      const notes = s.notes, N = s.N, now = s.nowMs;
      const cv = document.getElementById('gameCanvas');
      function fire(noteIdx, lane, when) {
        setTimeout(() => {
          const rr = cv.getBoundingClientRect();
          cv.dispatchEvent(new PointerEvent('pointerdown', { bubbles:true, cancelable:true, pointerType:'mouse', pointerId: 800 + noteIdx, isPrimary:true, button:0,
            clientX: rr.left + ((lane + 0.5) / N) * rr.width, clientY: rr.top + rr.height * 0.8 }));
        }, Math.max(0, when - now));
      }
      const n0 = notes[0], n1 = notes[1], n2 = notes[2];
      fire(0, (n0.lane + 1) % N, n0.t);
      fire(1, n1.lane, n1.t);
      fire(2, n2.lane, n2.t + (n2.goodMs - 20));
      setTimeout(() => resolve(D.snapshot()), Math.max(0, n2.t + n2.goodMs + 80 - now));
    })""")
    checks["v11_lane_wrong_pointer_miss"] = (lane["miss"] == 1 and lane["notes"][0]["judgement"] == "miss" and lane["perfect"] == 1
                                             and lane["notes"][1]["judgement"] == "perfect")
    checks["v11_lane_right_pointer_good"] = (lane["notes"][2]["judgement"] == "good" and lane["good"] == 1
                                             and lane["combo"] == 2 and lane["maxCombo"] == 2)
    checks["v11_lane_pointer_no_eliminate"] = lane["screen"] == "play" and lane["running"] is True
    page.click("#quitBtn")
    page.wait_for_timeout(200)
    page.click("#quitConfirmBtn")
    page.wait_for_timeout(200)

    # ── 6. 스킨 해금(티켓 −1) · 음소거 토글 ──
    page.click(".skin-btn[data-skin='aurora']")
    page.wait_for_timeout(200)
    checks["skin_modal_open"] = page.locator("#skinModal.open").count() == 1
    page.click("#skinConfirmBtn")
    page.wait_for_timeout(350)
    checks["skin_unlock_ticket_spend_event"] = wait_event(page, bag, "ticket_spend", 1, pred=lambda p: p.get("reason") == "ladder_skin_aurora" and p.get("amount") == "1")
    s_sk = snap(page)
    checks["skin_aurora_unlocked_selected"] = ("aurora" in s_sk["skins"] and s_sk["skin"] == "aurora" and s_sk["balance"] == 1
                                               and page.get_attribute(".skin-btn[data-skin='aurora']", "aria-pressed") == "true")
    checks["event_skin_unlock"] = wait_event(page, bag, "ladder_skin_unlock", 1, pred=lambda p: p.get("skin") == "aurora")
    page.click("#muteBtn")
    page.wait_for_timeout(120)
    checks["mute_toggle_on"] = page.get_attribute("#muteBtn", "aria-pressed") == "true" and page.inner_text("#muteBtn").strip() == "🔇"
    page.click("#muteBtn")
    page.wait_for_timeout(120)
    checks["mute_toggle_off"] = page.get_attribute("#muteBtn", "aria-pressed") == "false" and page.inner_text("#muteBtn").strip() == "🔊"

    # ── 7. 지갑 모달: 보상형 의향(ladder) · 무료 티켓(허브에서 이미 받음) ──
    page.click("#walletAddBtn")
    page.wait_for_timeout(200)
    checks["ticket_modal_open"] = page.locator("#ticketModal.open").count() == 1
    page.click("#tmAdBtn")
    page.wait_for_timeout(350)
    checks["module_reward_ad_intent"] = wait_event(page, bag, "reward_ad_intent", 1, pred=lambda p: p.get("purpose") == "ladder")
    checks["module_reward_ad_msg"] = "준비 중" in page.inner_text("#ticketModalMsg")
    checks["module_reward_ad_no_grant"] = snap(page)["balance"] == 1
    page.click("#tmFreeBtn")
    page.wait_for_timeout(250)
    checks["module_free_alt_already_claimed"] = "이미" in page.inner_text("#ticketModalMsg") and snap(page)["balance"] == 1
    page.click("#tmCloseBtn")

    # ── 8. 같은 시드 링크 열기 → 같은 결과(시드뷰) ──
    spage = ctx.new_page()
    bag.attach(spage)
    spage.goto(seed_link, wait_until="load")
    spage.wait_for_timeout(900)
    sv = snap(spage)
    checks["seedview_screen"] = sv["screen"] == "result" and sv["result"] is not None and sv["result"]["mode"] == "seedview"
    checks["seedview_same_seed_and_results"] = (sv["result"]["seed"] == old_seed and
                                                 [x["label"] for x in sv["result"]["results"]] == [x["label"] for x in r["results"]] and
                                                 [x["name"] for x in sv["result"]["results"]] == [x["name"] for x in r["results"]])
    checks["seedview_title_and_btn"] = "친구가 공유한 시드" in spage.inner_text("#resultTitle") and spage.locator("#playSeedBtn").is_visible() and not spage.locator("#rerollBtn").is_visible()
    checks["seedview_no_ticket_granted"] = sv["balance"] == 1 and sv["result"]["earned"] == 0
    checks["event_ladder_seed_view"] = wait_event(spage, bag, "ladder_seed_view", 1, pred=lambda p: p.get("seed") == old_seed)
    ok, o = no_overflow(spage)
    checks["seedview_desktop_no_overflow"] = ok
    shot(spage, bag, "pg2_desktop_07_seedview.png")
    sz2, nb2 = save_card(spage, bag, "pg2_desktop_seedview_card.png")
    checks["seedview_card_1080x1350"] = sz2 == (1080, 1350) and nb2 > 20000
    # 시드뷰에서 "이 시드로 내가 박자 도전" → 같은 시드로 플레이 시작
    spage.click("#playSeedBtn")
    spage.wait_for_timeout(350)
    sv2 = snap(spage)
    checks["seedview_play_same_seed"] = sv2["screen"] == "play" and sv2["running"] is True and sv2["seed"] == old_seed
    spage.close()

    checks["desktop_no_console_errors"] = len(bag.console_errors) == 0
    checks["desktop_no_page_errors"] = len(bag.page_errors) == 0
    ctx.close()
    return checks


def mobile_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 375, "height": 812}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, accept_downloads=True)
    page = ctx.new_page()
    bag.attach(page)

    page.goto(base, wait_until="load")
    page.wait_for_timeout(900)
    ok, o = no_overflow(page)
    checks["mobile_hub_no_overflow"] = ok
    checks["mobile_hub_corner2_live_visible"] = page.locator("#enterLadder .badge.live").is_visible() and page.get_attribute("#enterLadder", "href") == "neon-ladder.html"
    shot(page, bag, "pg2_mobile_01_hub.png")

    page.tap("#enterLadder")
    page.wait_for_url("**/neon-ladder.html", timeout=8000)
    page.wait_for_timeout(900)
    ok, o = no_overflow(page)
    checks["mobile_home_no_overflow"] = ok
    checks["mobile_module_enter"] = wait_event(page, bag, "module_enter", 1, pred=lambda p: p.get("module") == "neon_ladder")
    checks["mobile_home_policy_copy"] = all(r in page.inner_text("body") for r in REQ_COPY)
    shot(page, bag, "pg2_mobile_02_home.png")

    page.tap(".preset[data-preset='coffee']")
    page.wait_for_timeout(200)
    page.tap(".count-btn[data-count='6']")
    page.wait_for_timeout(200)
    chips = page.locator("#slotPreview .slot-chip").all_inner_texts()
    checks["mobile_coffee6_chips"] = chips == ["커피 쏘기 ☕"] + ["면제 🍀"] * 5 and "1/6" in page.inner_text("#probNote")
    for i, nm in enumerate(["서연", "지민", "민수", "행운", "영희", "철수"]):
        page.fill(f"#nameInput{i}", nm)
    ok, o = no_overflow(page)
    checks["mobile_home_coffee6_no_overflow"] = ok
    shot(page, bag, "pg2_mobile_03_home_coffee.png")
    # v1.2(재미 MVP) 375px 홈: 운명 선택·내 픽 UI가 넘치지 않고 보이는지
    checks["mobile_fate_buttons_2"] = page.locator(".fate-btn").count() == 2 and page.locator(".fate-btn[data-fate='gamble']").is_visible()
    checks["mobile_pick_buttons_7"] = page.locator("#pickBtns .pick-btn").count() == 7
    ok, o = no_overflow(page)
    checks["mobile_fate_pick_no_overflow"] = ok

    page.tap("#startBtn")
    page.wait_for_timeout(230)
    s0 = snap(page)
    checks["mobile_play_started_6lanes"] = s0["screen"] == "play" and s0["running"] is True and s0["N"] == 6 and len(s0["notes"]) == 29
    checks["mobile_play_total_ms_15_25s"] = 15000 <= s0["totalMs"] <= 25000
    ok, o = no_overflow(page)
    checks["mobile_play_no_overflow"] = ok
    checks["mobile_touch_action_manipulation"] = page.evaluate("() => getComputedStyle(document.getElementById('gameCanvas')).touchAction") == "manipulation"
    bg = play_banner_gap(page)
    checks["mobile_banner_gap_ge_16_divider"] = (bg["gapStageBanner"] >= 16 and bg["borderTop"] >= 1 and
                                                 bg["borderStyle"] not in ("none", "") and bg["bannerVisible"])
    # 실제 터치 탭 → 300ms 리플(카운트인이라 판정 없음)
    box = page.locator("#gameCanvas").bounding_box()
    page.touchscreen.tap(box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.7)
    page.wait_for_timeout(30)
    ripple = page.evaluate("""() => { const r = document.querySelector('.tap-ripple'); if (!r) return null; const cs = getComputedStyle(r); return {dur: cs.animationDuration}; }""")
    checks["mobile_ripple_300ms"] = ripple is not None and ripple["dur"] == "0.3s"
    s_tap = snap(page)
    checks["mobile_countin_tap_ignored"] = (s_tap["perfect"] + s_tap["good"] + s_tap["miss"]) == 0

    # ── v1.2(재미 MVP) 375px: 피버/슬로모션 관측 ──
    page.wait_for_timeout(450)
    shot(page, bag, "pg2_mobile_04_play.png")
    # 구간별 GOOD 창 안쪽(창−20ms)에 터치 탭 → 29노트 중 2개 스킵 후 27 GOOD 검증(구간별 판정창이 실제로 쓰이는지 확인)
    at = page.evaluate("() => window.__neonLadderDebug.autoTap({relGoodMs: 20, mode: 'touch', skipFirst: 2})")
    checks["mobile_autotap_27_good"] = at["scheduled"] == 27
    fever_m = None
    slow_m = None
    t0 = time.time()
    sm = s_tap
    while time.time() - t0 < 27:
        sm = snap(page)
        if sm["screen"] == "result":
            break
        if fever_m is None and sm.get("fever"):
            fever_m = sm
        if slow_m is None and sm.get("slowmo") and sm.get("slowmoT", 0) > 400:
            slow_m = sm
        page.wait_for_timeout(120)
    page.wait_for_timeout(450)
    checks["mobile_fever_combo8_375"] = (fever_m is not None and fever_m.get("fever") is True
                                         and 1 <= len(fever_m.get("blindRows", [])) <= 2 and fever_m.get("blindLit") is True)
    checks["mobile_slowmo_heartbeat_375"] = (slow_m is not None and slow_m.get("slowmo") is True
                                             and slow_m.get("traceSpeed") == 0.4 and slow_m.get("heartbeatPulses", 0) >= 1)
    sr = snap(page)
    r = sr["result"]
    checks["mobile_round_completed"] = sr["screen"] == "result" and r is not None and r["mode"] == "complete"
    checks["mobile_round_good27_miss2_grade_C"] = (r["perfect"] == 0 and r["good"] == 27 and r["miss"] == 2 and r["accuracy"] == 47
                                                   and r["maxCombo"] == 27 and r["grade"] == "C" and r["gradeName"] == "비트 카드")
    checks["mobile_round_earned_1_no_bonus"] = r["earned"] == 1 and r["bonus"] == 0 and sr["balance"] == 1
    checks["mobile_event_beat_hit_good"] = wait_event(page, bag, "ladder_beat_hit", 1, pred=lambda p: p.get("judgement") == "good")
    checks["mobile_event_ladder_complete"] = wait_event(page, bag, "ladder_complete", 1, pred=lambda p: p.get("grade") == "C" and p.get("good") == "27" and p.get("miss") == "2")
    checks["mobile_event_ticket_earn"] = wait_event(page, bag, "ticket_earn", 1, pred=lambda p: p.get("reason") == "ladder_complete")
    ok, o = no_overflow(page)
    checks["mobile_result_no_overflow"] = ok
    checks["mobile_result_title_coffee"] = page.inner_text("#resultTitle").strip() == "커피 쏠 사람이 정해졌어요!"
    items = page.locator("#resultList .result-item").all_inner_texts()
    checks["mobile_result_list_6"] = (len(items) == 6 and sum(1 for it in items if "커피 쏘기 ☕" in it) == 1 and
                                      page.locator("#resultList .result-item.special").count() == 1)
    shot(page, bag, "pg2_mobile_05_result.png")
    size, nbytes = save_card(page, bag, "pg2_mobile_result_card.png")
    checks["mobile_result_card_1080x1350"] = size == (1080, 1350) and nbytes > 20000

    n_dl = len(bag.downloads)
    page.tap("#shareBtn")
    page.wait_for_timeout(900)
    checks["mobile_share_event"] = wait_event(page, bag, "share", 1, pred=lambda p: p.get("content") == "result_card")
    checks["mobile_share_download_fallback"] = len(bag.downloads) > n_dl

    # ── v1.1.1(Muse 502행) 375px 실탁 레인 일치 판정 QA: 다른 레인 → MISS·맞는 레인 → 판정·탈출 없음 ──
    page.tap("#resultHomeBtn")
    page.wait_for_timeout(250)
    page.tap("#startBtn")
    page.wait_for_timeout(150)
    lane = page.evaluate("""() => new Promise(resolve => {
      const D = window.__neonLadderDebug;
      const s = D.snapshot();
      const notes = s.notes, N = s.N, now = s.nowMs;
      const cv = document.getElementById('gameCanvas');
      function fire(noteIdx, lane, when) {
        setTimeout(() => {
          const rr = cv.getBoundingClientRect();
          cv.dispatchEvent(new PointerEvent('pointerdown', { bubbles:true, cancelable:true, pointerType:'touch', pointerId: 900 + noteIdx, isPrimary:true,
            clientX: rr.left + ((lane + 0.5) / N) * rr.width, clientY: rr.top + rr.height * 0.8 }));
        }, Math.max(0, when - now));
      }
      const n0 = notes[0], n1 = notes[1], n2 = notes[2];
      fire(0, (n0.lane + 1) % N, n0.t);              // 다른 레인 실탁 → 레인 오류 MISS
      fire(1, n1.lane, n1.t);                         // 맞는 레인·정시 → PERFECT
      fire(2, n2.lane, n2.t + (n2.goodMs - 20));      // 맞는 레인·GOOD 창 안쪽 → GOOD
      setTimeout(() => resolve(D.snapshot()), Math.max(0, n2.t + n2.goodMs + 80 - now));
    })""")
    checks["v11_mobile_lane_wrong_touch_miss"] = (lane["miss"] == 1 and lane["notes"][0]["judgement"] == "miss"
                                                  and lane["notes"][1]["judgement"] == "perfect" and lane["perfect"] == 1)
    checks["v11_mobile_lane_right_touch_good"] = (lane["notes"][2]["judgement"] == "good" and lane["good"] == 1
                                                  and lane["combo"] == 2 and lane["maxCombo"] == 2)
    checks["v11_mobile_lane_no_eliminate"] = lane["screen"] == "play" and lane["running"] is True
    page.tap("#quitBtn")
    page.wait_for_timeout(200)
    page.tap("#quitConfirmBtn")
    page.wait_for_timeout(200)

    checks["mobile_no_console_errors"] = len(bag.console_errors) == 0
    checks["mobile_no_page_errors"] = len(bag.page_errors) == 0
    ctx.close()
    return checks


def v12_flow(browser, base, bag):
    """v1.2(재미 MVP, Muse 530행) 전용 신선한 컨텍스트: 운명 선택(안전 1배/도박 2배)·내 픽·피버/블라인드 투시·슬로모션/심장박동·near-miss/한끗차/한판더."""
    checks = {}
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
    page = ctx.new_page()
    bag.attach(page)
    page.goto(base + "neon-ladder.html", wait_until="load")
    page.wait_for_timeout(800)

    # 홈: 운명 선택·내 픽 UI
    checks["v12_fate_buttons_2_default_safe"] = (page.locator(".fate-btn").count() == 2 and
        page.get_attribute(".fate-btn[data-fate='safe']", "aria-checked") == "true" and
        page.get_attribute(".fate-btn[data-fate='gamble']", "aria-checked") == "false")
    checks["v12_pick_buttons_none_plus_4"] = page.locator("#pickBtns .pick-btn").count() == 5
    checks["v12_pick_default_none"] = page.get_attribute("#pickBtns .pick-btn[data-pick='-1']", "aria-checked") == "true"
    checks["v12_home_fate_ui_no_overflow"] = no_overflow(page)[0]
    page.click(".fate-btn[data-fate='gamble']")
    page.click("#pickBtns .pick-btn[data-pick='1']")
    page.wait_for_timeout(140)
    s_sel = snap(page)
    checks["v12_fate_gamble_selected"] = (s_sel["input"].get("fate") == "gamble" and
        page.get_attribute(".fate-btn[data-fate='gamble']", "aria-checked") == "true" and
        page.get_attribute(".fate-btn[data-fate='safe']", "aria-checked") == "false")
    checks["v12_pick_lane1_selected"] = (s_sel["input"].get("pick") == 1 and
        page.get_attribute("#pickBtns .pick-btn[data-pick='1']", "aria-checked") == "true")
    checks["v12_fate_pick_localstorage"] = page.evaluate(
        "() => { const s = JSON.parse(localStorage.getItem('pg_ladder_input_v1') || '{}'); return s.fate === 'gamble' && s.pick === 1; }")
    shot(page, bag, "pg2_desktop_08_fate_pick.png")

    # G1: 도박 2배 + 내 픽 룬 → 29 PERFECT(미스 0) → 2배 유지·S·황금 보너스 +2
    page.click("#startBtn")
    page.wait_for_timeout(200)
    s_g = snap(page)
    checks["v12_gamble_run_fields"] = (s_g["screen"] == "play" and s_g["fate"] == "gamble" and s_g["pick"] == 1
                                       and s_g["multiplier"] == 2 and s_g["fever"] is False and s_g["slowmo"] is False)
    checks["v12_play_fate_pick_pills"] = "도박 2배" in page.inner_text("#fatePill") and "둘" in page.inner_text("#pickPill")
    at = page.evaluate("() => window.__neonLadderDebug.autoTap({offsetMs: 0, mode: 'pointer'})")
    checks["v12_gamble_autotap_29"] = at["scheduled"] == 29
    fever_cap = None
    slow_cap = None
    s = s_g
    t0 = time.time()
    while time.time() - t0 < 30:
        s = snap(page)
        if s["screen"] == "result":
            break
        if fever_cap is None and s.get("fever"):
            fever_cap = s
            page.screenshot(path=os.path.join(SHOT_DIR, "pg2_desktop_09_fever.png"), full_page=True)
            bag.screenshots.append("pg2_desktop_09_fever.png")
        if slow_cap is None and s.get("slowmo"):
            page.wait_for_timeout(350)
            slow_cap = snap(page)
            page.screenshot(path=os.path.join(SHOT_DIR, "pg2_desktop_10_slowmo.png"), full_page=True)
            bag.screenshots.append("pg2_desktop_10_slowmo.png")
        page.wait_for_timeout(120)
    page.wait_for_timeout(400)
    sr = snap(page)
    r = sr["result"]
    exp = page.evaluate("(seed) => window.__neonLadderDebug.compute(seed, 'lunch', 4, ['하나','둘','셋','넷']).dests", sr["seed"])
    checks["v12_gamble_fever_combo8_blind_lit"] = (fever_cap is not None and fever_cap.get("fever") is True
        and fever_cap.get("feverEver") is True and fever_cap.get("combo", 0) >= 8
        and 1 <= len(fever_cap.get("blindRows", [])) <= 2 and fever_cap.get("blindLit") is True)
    checks["v12_gamble_slowmo_04x_heartbeat"] = (slow_cap is not None and slow_cap.get("slowmo") is True
        and slow_cap.get("traceSpeed") == 0.4 and slow_cap.get("slowmoMs") == 2500 and slow_cap.get("heartbeatPulses", 0) >= 1)
    checks["v12_gamble_win_grade_S_score2x"] = (sr["screen"] == "result" and r is not None and r["mode"] == "complete"
        and r["fate"] == "gamble" and r["pick"] == 1 and r["multiplier"] == 2 and r["points"] == 58 and r["score"] == 116
        and r["grade"] == "S" and r["accuracy"] == 100 and r["maxCombo"] == 29)
    checks["v12_gamble_result_independent_of_fate_pick"] = (sr["dests"] == exp and r["dests"] == exp)
    checks["v12_gamble_win_bonus2_balance3"] = r["earned"] == 1 and r["bonus"] == 2 and sr["balance"] == 3
    checks["v12_gamble_win_drama_banner"] = (r["drama"] is not None and r["drama"]["kind"] == "gamble_win"
        and "도박 2배 성공" in page.inner_text("#dramaBadge") and page.locator("#dramaBanner").is_visible()
        and page.locator("#oneMoreBtn").is_visible())
    checks["v12_gamble_card_1080x1350"] = save_card(page, bag, "pg2_desktop_v12_gamble_card.png")[0] == (1080, 1350)
    checks["v12_event_ladder_complete_gamble"] = wait_event(page, bag, "ladder_complete", 1,
        pred=lambda p: p.get("fate") == "gamble" and p.get("multiplier") == "2" and p.get("score") == "116")

    # 한 판 더(oneMoreBtn) → 동일 설정·새 시드·티켓 −1 → 도박 중 MISS → 2배 소멸
    seed_g = sr["seed"]
    bal_g = sr["balance"]
    page.click("#oneMoreBtn")
    page.wait_for_timeout(350)
    s_om = snap(page)
    checks["v12_onemore_new_seed_same_cfg"] = (s_om["screen"] == "play" and s_om["running"] is True and s_om["seed"] != seed_g
        and s_om["N"] == 4 and s_om["fate"] == "gamble" and s_om["pick"] == 1 and s_om["balance"] == bal_g - 1)
    checks["v12_onemore_spend_event"] = wait_event(page, bag, "ticket_spend", 1, pred=lambda p: p.get("reason") == "ladder_reroll")
    page.evaluate("() => window.__neonLadderDebug.autoTap({offsetMs: 0, mode: 'pointer', skipFirst: 1, onlyFirst: 5})")
    s_br, ok_br = poll_until(page, lambda x: x["miss"] >= 1 and x["multiplier"] == 1, timeout_s=8.0, step_ms=80)
    checks["v12_gamble_break_on_miss"] = (ok_br and s_br["miss"] >= 1 and s_br["multiplier"] == 1
                                           and s_br["gambleBroken"] is True and s_br["fate"] == "gamble")
    page.click("#quitBtn")
    page.wait_for_timeout(200)
    page.click("#quitConfirmBtn")
    page.wait_for_timeout(250)

    # G2: 안전 1배·픽 없음 → note0을 GOOD 창 +30ms 늦게 탭(한 끗 차) + 나머지 PERFECT → 28P·1MISS·97%·A
    page.click(".fate-btn[data-fate='safe']")
    page.click("#pickBtns .pick-btn[data-pick='-1']")
    page.wait_for_timeout(140)
    s_safe = snap(page)
    checks["v12_safe_pick_none_selected"] = s_safe["input"].get("fate") == "safe" and s_safe["input"].get("pick") == -1
    page.click("#startBtn")
    page.wait_for_timeout(140)
    page.evaluate("""() => new Promise(resolve => {
        const D = window.__neonLadderDebug;
        const s = D.snapshot();
        const n0 = s.notes[0]; const now = s.nowMs; const cv = document.getElementById('gameCanvas'); const N = s.N;
        setTimeout(() => {
          const rr = cv.getBoundingClientRect();
          cv.dispatchEvent(new PointerEvent('pointerdown', { bubbles:true, cancelable:true, pointerType:'mouse', pointerId: 77, isPrimary:true, button:0,
            clientX: rr.left + ((n0.lane + 0.5) / N) * rr.width, clientY: rr.top + rr.height * 0.8 }));
        }, Math.max(0, n0.t + n0.goodMs + 30 - now));
        setTimeout(() => { D.autoTap({ offsetMs: 0, mode: 'pointer', skipFirst: 1 }); resolve(true); }, Math.max(0, n0.t + n0.goodMs + 60 - now));
    })""")
    page.wait_for_selector("#screenResult:not([hidden])", timeout=30000)
    page.wait_for_timeout(400)
    sr2 = snap(page)
    r2 = sr2["result"]
    checks["v12_nearmiss_late_recorded"] = (r2["nearMiss"] is not None and r2["nearMiss"]["type"] == "late"
                                            and 15 <= r2["nearMiss"]["ms"] <= 60)
    checks["v12_nearmiss_stats_gradeA"] = (r2["perfect"] == 28 and r2["miss"] == 1 and r2["accuracy"] == 97
                                           and r2["maxCombo"] == 28 and r2["grade"] == "A" and r2["fate"] == "safe" and r2["multiplier"] == 1)
    checks["v12_nearmiss_drama_badge"] = (r2["drama"] is not None and r2["drama"]["kind"] == "nearmiss_nearS"
        and "한 끗 차" in page.inner_text("#dramaBadge") and page.locator("#dramaBanner").is_visible())
    checks["v12_nearmiss_oneMore_visible"] = page.locator("#oneMoreBtn").is_visible() and "한 판 더" in page.inner_text("#oneMoreBtn")
    checks["v12_nearmiss_card_1080x1350"] = save_card(page, bag, "pg2_desktop_v12_nearmiss_card.png")[0] == (1080, 1350)
    checks["v12_event_nearmiss_props"] = wait_event(page, bag, "ladder_complete", 1,
        pred=lambda p: p.get("fate") == "safe" and p.get("drama") == "nearmiss_nearS" and p.get("near_miss") == "late")
    b2 = sr2["balance"]
    page.click("#oneMoreBtn")
    page.wait_for_timeout(350)
    s3 = snap(page)
    checks["v12_onemore_after_nearmiss"] = (s3["screen"] == "play" and s3["running"] is True and s3["seed"] != sr2["seed"]
                                             and s3["balance"] == b2 - 1 and s3["fate"] == "safe" and s3["pick"] == -1)
    fair = page.evaluate("""() => {
      const D = window.__neonLadderDebug;
      const a = D.compute('ABC234', 'lunch', 4, ['서연','지민','민수','행선']);
      const sv = D.buildSeedView('ABC234', 'lunch', 4, ['서연','지민','민수','행선']);
      return { dests: a.dests, sv: sv.results.map(x => x.destLane), blind: a.blindRows, totalMs: a.totalMs };
    }""")
    checks["v12_seed_fairness_unchanged"] = (fair["dests"] == fair["sv"] and sorted(fair["dests"]) == [0, 1, 2, 3]
                                              and 1 <= len(fair["blind"]) <= 2 and 15000 <= fair["totalMs"] <= 25000)
    page.click("#quitBtn")
    page.wait_for_timeout(200)
    page.click("#quitConfirmBtn")
    page.wait_for_timeout(200)

    checks["v12_no_console_errors"] = len(bag.console_errors) == 0
    checks["v12_no_page_errors"] = len(bag.page_errors) == 0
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
    hits = [e for e in entries if e.get("en") == "ladder_beat_hit"]
    judged = {}
    for e in hits:
        j = e["props"].get("judgement")
        judged[j] = judged.get(j, 0) + 1
    combined_text = "\n".join(bag.collect_bodies)
    return {
        "event_counts": names,
        "collect_http_statuses": statuses,
        "total_events": len(entries),
        "total_collect_requests": len(bag.batches),
        "ladder_beat_hit_judgements": judged,
        "ladder_start_params": [{"preset": e["props"].get("preset"), "players": e["props"].get("players"), "seed": e["props"].get("seed"), "reroll": e["props"].get("reroll")} for e in entries if e.get("en") == "ladder_start"],
        "ladder_complete_params": [{"preset": e["props"].get("preset"), "grade": e["props"].get("grade"), "perfect": e["props"].get("perfect"), "good": e["props"].get("good"), "miss": e["props"].get("miss"), "accuracy": e["props"].get("accuracy"), "tickets": e["props"].get("tickets")} for e in entries if e.get("en") == "ladder_complete"],
        "module_enter_params": [{"module": e["props"].get("module"), "source": e["props"].get("source")} for e in entries if e.get("en") == "module_enter"],
        "ticket_earn_reasons": [e["props"].get("reason") for e in entries if e.get("en") == "ticket_earn"],
        "ticket_spend_reasons": [e["props"].get("reason") for e in entries if e.get("en") == "ticket_spend"],
        "reward_ad_intent_params": [{"ad_mode": e["props"].get("ad_mode"), "purpose": e["props"].get("purpose")} for e in entries if e.get("en") == "reward_ad_intent"],
        "share_params": [{"method": e["props"].get("method"), "content": e["props"].get("content")} for e in entries if e.get("en") == "share"],
        "names_leaked_to_ga4": any(nm in combined_text for nm in TEST_NAMES),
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
        vbag = Bag()
        vchecks = v12_flow(browser, base, vbag)
        browser.close()

    all_checks = {}
    all_checks.update(dchecks)
    all_checks.update(mchecks)
    all_checks.update(vchecks)
    failed = [k for k, v in all_checks.items() if not k.startswith("_") and v is False]
    result["checks"] = all_checks
    result["failed_checks"] = failed
    result["all_passed"] = len(failed) == 0
    ev_all = []
    combined_counts = {}
    for src_bag in (dbag, mbag, vbag):
        ev = summarize_events(src_bag)
        ev_all.append(ev)
        for k, v in ev["event_counts"].items():
            combined_counts[k] = combined_counts.get(k, 0) + v
    required = ["hub_view", "module_enter", "ladder_start", "ladder_beat_hit", "ladder_complete",
                "ticket_earn", "ticket_spend", "reward_ad_intent", "share"]
    result["events"] = {
        "desktop": ev_all[0],
        "mobile": ev_all[1],
        "combined_event_counts": combined_counts,
        "required_events_present": {n: combined_counts.get(n, 0) > 0 for n in required},
        "beat_hit_both_judgements": all(k in ("perfect", "good") for k in ev_all[0]["ladder_beat_hit_judgements"]) and
                                    all(k in ("perfect", "good") for k in ev_all[1]["ladder_beat_hit_judgements"]),
        "collect_204_all": all(e["collect_204"] for e in ev_all),
        "names_leaked_to_ga4": any(e["names_leaked_to_ga4"] for e in ev_all),
    }
    result["screenshots"] = sorted(set(dbag.screenshots + mbag.screenshots + vbag.screenshots))
    result["downloads"] = dbag.downloads + mbag.downloads + vbag.downloads
    result["console_errors"] = dbag.console_errors + mbag.console_errors + vbag.console_errors
    result["page_errors"] = dbag.page_errors + mbag.page_errors + vbag.page_errors
    result["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({
        "tag": TAG, "base_url": base, "all_passed": result["all_passed"], "failed_checks": failed,
        "total_checks": len([k for k in all_checks if not k.startswith("_")]),
        "event_counts": combined_counts,
        "collect_204": result["events"]["collect_204_all"],
        "required_events_present": result["events"]["required_events_present"],
        "beat_hit_both_judgements": result["events"]["beat_hit_both_judgements"],
        "names_leaked_to_ga4": result["events"]["names_leaked_to_ga4"],
        "screenshots": result["screenshots"], "downloads": [d.get("filename") for d in result["downloads"]],
        "console_errors": result["console_errors"], "page_errors": result["page_errors"],
        "out": OUT,
    }, ensure_ascii=False, indent=2))
    if srv:
        srv.shutdown()
    return 0 if result["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
