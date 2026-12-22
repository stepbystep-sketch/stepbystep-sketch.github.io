#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 코너2 「네온 핀볼 드롭」(neon-ladder.html) 로컬·라이브 전수 검증 (Playwright, 2026-12-23)

검증 항목
  · JS 콘솔·페이지 에러 0 / 같은 출처 4xx 0 / 데스크톱 1280 · 모바일 375 가로 스크롤 0
  · 허브(playground/index.html + playground-home-data.js): 카드 제목·훅·CTA·썸네일이 '네온 핀볼 드롭'으로 갱신,
    LIVE 3 유지(#enterLadder → neon-ladder.html), module_enter(module=neon_ladder, source=hub), 지갑 규칙 문구 갱신
  · 홈: 프리셋 4종(커피 쏘기·1등 뽑기·벌칙 뽑기·직접 입력), 참가자 2~10명(인원 버튼 9개·＋추가/−삭제·최소/최대 가드),
    이름 직접 입력(로컬만), 직접 입력 미션, 하단 칸 미리보기·1/N 표시, 스킨 3종(네온 기본·오로라/레트로 티켓 1장),
    음소거 토글, 문구 정책(무료 오락용·현금/상품/경품 없음·확률형 아이템 아님·1/N·순수 랜덤·같은 시드·서버 전송 없음)
  · 공정성: 시드 6자리 · 같은 시드=같은 당첨자/같은 경로(반환)·다른 시드=다른 결과 · 참가자마다 1/N 균등(카이제곱)
    · 핀 통과 방향 rights == 당첨자 인덱스 · 이름과 무관 · 1판 길이(landMs·totalMs) 범위
  · 플레이: 공 낙하(ball.y 증가) · 핀 충돌(hits 증가·pinball_peg_hit) · 하단 도착(landedSlot == compute winner)
    · 도착 연출 후 결과 화면 자동 전환 · 핀 배치(삼각 N-1줄)
  · 결과: 당첨자 헤드라인·결과 목록(당첨 칸 강조/나머지 면제)·요약 4칸 · 결과 카드 1080×1350 PNG 저장(card_download)
    · 같은 시드 링크 복사→새 컨텍스트에서 같은 결과(시드뷰)·시드뷰에서 같은 시드로 다시 드롭(같은 당첨자)
  · 티켓: 완주 +1(하루 3판)·스킨 해금 −1·한 판 더 −1·무료 티켓 +1·보상형 의향(own)은 지급 없음
  · GA4(G-958D5B9T8Y): hub_view/module_enter/game_start/pinball_peg_hit/game_finish/card_download/share/
    ticket_earn/ticket_spend/reward_ad_intent/pinball_reroll/pinball_skin_unlock/pinball_seed_view + HTTP 204
    · 참가자 이름은 GA4로 전송되지 않음
  · 고정 검사: <head> AdSense 스니펫(ca-pub-3391503365418430) 1개 · 푸터 /privacy.html 링크 · adMode='own'
    · 동결 파일(tail-cut-snake·brain-snap·brain-levels·playground-shared.js/css·ads.txt·privacy.html) git HEAD와 동일

실행 예
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 verify_neon_pinball.py
  PG_BASE_URL=https://stepbystep-sketch.github.io/playground/ PG_TAG=live python3 verify_neon_pinball.py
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
SHOT_DIR = os.environ.get("PG_SHOT_DIR") or os.path.join(REPO_ROOT, "screenshots", f"playground-pinball-{TAG}")
OUT = os.environ.get("PG_VERIFY_OUT") or os.path.join(HERE, f"verify-pinball-{TAG}.json")
os.makedirs(SHOT_DIR, exist_ok=True)
PORT = int(os.environ.get("PG_PORT") or 8787)
BASE_URL = os.environ.get("PG_BASE_URL")
EV_WAIT = 7000

BAD_COPY = ["잭팟", "꽝", "x5", "X5", "마블 룰렛", "Marble Roulette", "lazygyu"]
REQ_COPY = ["무료 오락용", "현금/상품/경품", "확률형 아이템 아님", "1/N", "같은 시드", "순수 랜덤", "서버 전송 없음", "이 기기에서만"]
SEED_RE = re.compile(r"^[A-HJ-NP-Z2-9]{6}$")
TEST_NAMES = ["서연", "지민", "민수", "행선", "영희"]
FROZEN_FILES = [
    "playground/brain-snap.html", "playground/brain-levels.js",
    "playground/assets/playground-shared.js", "playground/assets/playground-shared.css",
    "ads.txt", "privacy.html",
]
# 참고: playground/tail-cut-snake.html·verify_tail_cut_snake.py는 병렬 작업(지렁이 리스킨)이 수정 중이라 동결 비교에서 제외한다.


PIXEL_JS = """(opts) => {
  const c = document.getElementById('gameCanvas');
  const g = c.getContext('2d');
  const k = c.width / 360;
  function region(x0, y0, x1, y1) {
    const sx = Math.max(0, Math.round(x0 * k)), sy = Math.max(0, Math.round(y0 * k));
    const sw = Math.max(1, Math.min(c.width - sx, Math.round((x1 - x0) * k)));
    const sh = Math.max(1, Math.min(c.height - sy, Math.round((y1 - y0) * k)));
    const d = g.getImageData(sx, sy, sw, sh).data;
    let bright = 0, saturated = 0, sumR = 0, sumG = 0, sumB = 0, sig = 0;
    const hues = new Set();
    for (let i = 0; i < d.length; i += 4) {
      const r = d[i], gg = d[i + 1], b = d[i + 2];
      const mx = Math.max(r, gg, b), mn = Math.min(r, gg, b);
      const lum = 0.299 * r + 0.587 * gg + 0.114 * b;
      sumR += r; sumG += gg; sumB += b;
      if (lum > 110) bright++;
      if (mx - mn > 70 && mx > 140) {
        saturated++;
        let h;
        if (mx === r) h = ((gg - b) / (mx - mn)) % 6;
        else if (mx === gg) h = (b - r) / (mx - mn) + 2;
        else h = (r - gg) / (mx - mn) + 4;
        hues.add(Math.round((((h * 60) + 360) % 360) / 30) % 12);
      }
      if (i % 64 === 0) sig = (sig * 31 + r * 3 + gg * 5 + b * 7) % 1000000007;
    }
    const n = d.length / 4;
    return { n, bright, saturated, hueBins: hues.size, sig,
             avg: [Math.round(sumR / n), Math.round(sumG / n), Math.round(sumB / n)] };
  }
  const out = {};
  for (const key of Object.keys(opts)) out[key] = region.apply(null, opts[key]);
  return out;
}"""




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
    def __init__(self, origin_host=None):
        self.console_errors = []
        self.page_errors = []
        self.batches = []
        self.collect_bodies = []
        self.downloads = []
        self.screenshots = []
        self.bad_responses = []
        self.origin_host = origin_host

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
                self.batches.append({"entries": entries, "status": None, "req": req})

    def _on_response(self, resp):
        url = resp.url
        try:
            status = resp.status
        except Exception:
            return
        if "/g/collect" in url or ("google-analytics.com" in url and "/collect" in url):
            req = resp.request
            for b in self.batches:
                if b["status"] is None and b.get("req") is req:
                    b["status"] = status
                    return
            for b in self.batches:
                if b["status"] is None:
                    b["status"] = status
                    break
            return
        host = urllib.parse.urlparse(url).hostname or ""
        if self.origin_host and host == self.origin_host and status >= 400:
            self.bad_responses.append({"status": status, "url": url})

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
    return issues


def shot(page, bag, name, full_page=True):
    path = os.path.join(SHOT_DIR, name)
    page.screenshot(path=path, full_page=full_page)
    bag.screenshots.append(name)
    return path


def snap(page):
    return page.evaluate("() => window.__neonPinballDebug.snapshot()")


def poll_until(page, pred, timeout_s=20.0, step_ms=100):
    t0 = time.time()
    last = None
    while time.time() - t0 < timeout_s:
        last = snap(page)
        if pred(last):
            return last, True
        page.wait_for_timeout(step_ms)
    return last, False


def wait_result(page, timeout_s=20.0):
    return poll_until(page, lambda s: s["screen"] == "result", timeout_s, 100)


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


def play_banner_gap(page):
    return page.evaluate("""() => {
      const st = document.getElementById('stageWrap').getBoundingClientRect();
      const slot = document.getElementById('bannerSlotPlay');
      const r = slot.getBoundingClientRect();
      const cs = getComputedStyle(slot);
      const hint = document.getElementById('playState').getBoundingClientRect();
      return {gapStageBanner: r.top - st.bottom, gapHintBanner: r.top - hint.bottom,
              borderTop: parseFloat(cs.borderTopWidth) || 0, borderStyle: cs.borderTopStyle,
              bannerH: r.height, bannerVisible: r.height > 0 && cs.display !== 'none'};
    }""")


def file_text(rel):
    with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as f:
        return f.read()


def git_quiet(args):
    p = subprocess.run(["git", "-C", REPO_ROOT] + args, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


# ─────────────────────────────── 데스크톱 검증 ───────────────────────────────
def desktop_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True,
                              permissions=["clipboard-read", "clipboard-write"])
    page = ctx.new_page()
    bag.attach(page)

    # ── 1. 허브 ──
    page.goto(base, wait_until="load")
    page.wait_for_timeout(900)
    checks["hub_title"] = "놀이터" in page.title()
    checks["hub_title_meta_pinball"] = ("네온 핀볼 드롭" in page.title() and
                                        "네온 핀볼 드롭" in page.get_attribute("meta[name='description']", "content"))
    ok, o = no_overflow(page)
    checks["hub_desktop_no_overflow"] = ok
    hub_text = page.inner_text("body")
    checks["hub_policy_text_clean"] = (len(policy_issues(hub_text)) == 0)
    checks["hub_no_ladder_copy"] = ("네온 비트 사다리" not in hub_text and "사다리 러시" not in hub_text)
    checks["hub_view_event"] = wait_event(page, bag, "hub_view", 1)
    checks["hub_cards_24_live3_soon21"] = (page.locator(".mcard").count() == 24 and page.locator(".mcard.live").count() == 3
                                           and page.locator(".mcard.soon").count() == 21)
    checks["corner1_still_live_brain_snap"] = (page.locator("#enterBrain .badge.live").count() == 1 and
                                               page.get_attribute("#enterBrain", "href") == "brain-snap.html" and
                                               "뇌정지 1초 컷" in page.inner_text("#enterBrain"))
    checks["hub_corner2_live_pinball"] = (page.locator("#enterLadder .badge.live").count() == 1 and
                                          page.get_attribute("#enterLadder", "href") == "neon-ladder.html" and
                                          page.locator("#enterLadder .badge.soon").count() == 0)
    checks["corner2_badge_text_live"] = page.inner_text("#enterLadder .badge").strip().upper() == "LIVE"
    card_text = page.inner_text("#enterLadder")
    checks["hub_corner2_live_copy"] = ("네온 핀볼 드롭" in card_text and "COMING SOON" not in card_text.upper()
                                       and "준비 중" not in card_text and "지금 공 떨어뜨리기" in card_text)
    checks["hub_corner2_hook_copy"] = ("핀볼 공" in card_text and "2~10명" in card_text and "하단 이름 칸" in card_text)
    thumb = page.evaluate("""() => { const img = document.querySelector('#enterLadder img');
        return img ? {src: img.getAttribute('src'), nw: img.naturalWidth, nh: img.naturalHeight} : null; }""")
    checks["hub_corner2_thumb_pinball_loaded"] = (thumb is not None and "thumb-corner2-pinball.webp" in thumb["src"]
                                                 and thumb["nw"] > 0 and thumb["nh"] > 0)
    checks["hub_summary_live3_soon21"] = ("LIVE 3" in page.inner_text("#homeSummary") and "준비중 21" in page.inner_text("#homeSummary"))
    checks["hub_six_categories"] = "6개 카테고리" in hub_text
    checks["hub_wallet_note_has_pinball_rule"] = "코너2 핀볼 드롭 완주" in page.inner_text("#walletNote")
    checks["hub_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    checks["hub_ticket_initial_zero"] = page.inner_text("#ticketBalance").strip() == "0"
    shot(page, bag, "pin_01_desktop_hub.png")

    # 보상형 광고 의향(허브, own) → 지급 없음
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

    # ── 2. 코너2 진입 ──
    page.click("#enterLadder")
    page.wait_for_url("**/neon-ladder.html", timeout=8000)
    page.wait_for_timeout(900)
    checks["module_enter_ladder_event"] = wait_event(page, bag, "module_enter", 1,
                                                     pred=lambda p: p.get("module") == "neon_ladder" and p.get("source") == "hub")
    checks["pinball_title"] = "네온 핀볼 드롭" in page.title() and "사다리" not in page.title()
    checks["pinball_home_h1"] = "네온" in page.inner_text("#npTitle") and "핀볼 드롭" in page.inner_text("#npTitle")
    ok, o = no_overflow(page)
    checks["pinball_home_desktop_no_overflow"] = ok
    checks["pinball_ad_mode_own"] = page.evaluate("() => window.Playground.config.adMode") == "own"
    checks["pinball_wallet_persisted_from_hub"] = page.inner_text("#ticketChip").strip() == "1"
    home_text = page.inner_text("body")
    checks["pinball_policy_bad_copy_absent"] = (len(policy_issues(home_text)) == 0)
    checks["pinball_policy_required_copy"] = all(r in home_text for r in REQ_COPY)
    checks["pinball_policy_fair_copy"] = ("같은 시드 = 같은 결과" in home_text and "1/N" in home_text
                                          and "이 기기에서만" in home_text and "서버 전송 없음" in home_text)
    checks["pinball_footer_privacy_link"] = (page.locator("footer a[href='../privacy.html']").count() == 1)
    checks["pinball_head_adsense_snippet"] = page.evaluate("""() => {
        const h = document.head.innerHTML;
        return (h.match(/pagead2\\.googlesyndication\\.com\\/pagead\\/js\\/adsbygoogle\\.js\\?client=ca-pub-3391503365418430/g) || []).length;
    }""") == 1
    checks["pinball_body_no_adsense_script_tag"] = page.evaluate("""() => document.body.querySelectorAll('script[src*=\"adsbygoogle\"]').length === 0""")

    # 프리셋·인원·이름
    checks["presets_4"] = page.locator(".preset").count() == 4
    checks["default_preset_coffee"] = page.get_attribute(".preset[data-preset='coffee']", "aria-checked") == "true"
    preset_texts = " ".join(page.locator(".preset").all_inner_texts())
    checks["preset_labels"] = all(x in preset_texts for x in ["커피 쏘기", "1등 뽑기", "벌칙 뽑기", "직접 입력"])
    checks["count_buttons_9"] = page.locator(".count-btn").count() == 9
    checks["count_btns_2_to_10"] = page.evaluate("() => Array.from(document.querySelectorAll('.count-btn')).map(b => Number(b.dataset.count))") == [2, 3, 4, 5, 6, 7, 8, 9, 10]
    checks["default_count_5"] = page.locator("#nameInputs input").count() == 5 and page.get_attribute(".count-btn[data-count='5']", "aria-pressed") == "true"
    checks["default_names_5"] = page.evaluate("() => Array.from(document.querySelectorAll('#nameInputs input')).map(i => i.value)") == ["민지", "지훈", "수아", "태현", "도윤"]
    chips = page.locator("#slotPreview .slot-chip").all_inner_texts()
    checks["slot_chips_5"] = chips == ["1. 민지", "2. 지훈", "3. 수아", "4. 태현", "5. 도윤"]
    checks["prob_note_1_of_5"] = ("1/5" in page.inner_text("#probNote") and "커피 담당" in page.inner_text("#probNote"))
    checks["skin_3"] = page.locator(".skin-btn").count() == 3
    checks["skin_default_neon_active"] = (page.get_attribute(".skin-btn[data-skin='neon']", "aria-pressed") == "true" and
                                          page.locator(".skin-btn[data-skin='neon'].locked").count() == 0)
    checks["skin_aurora_retro_locked"] = (page.locator(".skin-btn[data-skin='aurora'].locked").count() == 1 and
                                          page.locator(".skin-btn[data-skin='retro'].locked").count() == 1)
    checks["mute_btn_default_on"] = page.get_attribute("#muteBtn", "aria-pressed") == "false"
    page.click("#muteBtn"); page.wait_for_timeout(120)
    checks["mute_toggle_off"] = page.get_attribute("#muteBtn", "aria-pressed") == "true" and page.inner_text("#muteBtn").strip() == "🔇"
    page.click("#muteBtn"); page.wait_for_timeout(120)
    checks["mute_toggle_on"] = page.get_attribute("#muteBtn", "aria-pressed") == "false" and page.inner_text("#muteBtn").strip() == "🔊"
    checks["start_btn_text"] = page.locator("#startBtn").is_visible() and "핀볼 공 떨어뜨리기" in page.inner_text("#startBtn")

    # 참가자 추가/삭제
    page.click("#addPlayerBtn"); page.wait_for_timeout(140)
    checks["add_player_to_6"] = page.locator("#nameInputs input").count() == 6 and page.locator("#slotPreview .slot-chip").count() == 6
    checks["add_player_chip_6th"] = page.locator("#slotPreview .slot-chip").all_inner_texts()[-1] == "6. 하은"
    checks["add_player_prob_1_of_6"] = "1/6" in page.inner_text("#probNote")
    checks["add_player_snapshot_count6"] = snap(page)["input"]["count"] == 6
    page.click("#removePlayerBtn"); page.wait_for_timeout(140)
    checks["remove_player_to_5"] = page.locator("#nameInputs input").count() == 5 and snap(page)["input"]["count"] == 5
    page.click(".count-btn[data-count='2']"); page.wait_for_timeout(140)
    checks["count2_inputs_2"] = page.locator("#nameInputs input").count() == 2 and page.is_disabled("#removePlayerBtn") and not page.is_disabled("#addPlayerBtn")
    page.click("#removePlayerBtn", force=True); page.wait_for_timeout(120)
    checks["min_2_guard"] = page.locator("#nameInputs input").count() == 2
    page.click(".count-btn[data-count='10']"); page.wait_for_timeout(140)
    checks["count10_inputs_10"] = page.locator("#nameInputs input").count() == 10 and page.is_disabled("#addPlayerBtn") and not page.is_disabled("#removePlayerBtn")
    page.click("#addPlayerBtn", force=True); page.wait_for_timeout(120)
    checks["max_10_guard"] = page.locator("#nameInputs input").count() == 10
    page.click(".count-btn[data-count='5']"); page.wait_for_timeout(140)
    checks["back_to_5"] = page.locator("#nameInputs input").count() == 5
    for i, nm in enumerate(TEST_NAMES):
        page.fill(f"#nameInput{i}", nm)
    page.wait_for_timeout(140)
    s_in = snap(page)
    checks["names_typed_in_state"] = s_in["input"]["names"] == TEST_NAMES
    checks["names_in_localstorage_only"] = page.evaluate("() => JSON.parse(localStorage.getItem('pg_pinball_input_v1') || '{}').names.slice(0, 5)") == TEST_NAMES
    checks["chips_updated_with_names"] = page.locator("#slotPreview .slot-chip").all_inner_texts() == [f"{i+1}. {n}" for i, n in enumerate(TEST_NAMES)]

    # 직접 입력 미션·프리셋 전환
    page.click(".preset[data-preset='custom']"); page.wait_for_timeout(140)
    checks["custom_mission_visible"] = page.locator("#customMissionWrap").is_visible() and page.locator("#missionInput").is_visible()
    page.fill("#missionInput", "설거지 담당"); page.wait_for_timeout(140)
    s_c = snap(page)
    checks["custom_mission_state"] = s_c["input"]["mission"] == "설거지 담당" and s_c["input"]["missionResolved"] == "설거지 담당"
    checks["custom_mission_probn_note"] = "설거지 담당" in page.inner_text("#probNote")
    page.click(".preset[data-preset='prize']"); page.wait_for_timeout(140)
    checks["prize_hides_mission_input"] = not page.locator("#customMissionWrap").is_visible()
    checks["prize_chips_special"] = page.locator("#slotPreview .slot-chip.special").count() == 5 and "1등 당첨" in page.inner_text("#probNote")
    page.click(".preset[data-preset='penalty']"); page.wait_for_timeout(140)
    checks["penalty_prob_note"] = "벌칙 담당" in page.inner_text("#probNote")
    page.click(".preset[data-preset='coffee']"); page.wait_for_timeout(140)
    checks["coffee_prob_note"] = "커피 담당" in page.inner_text("#probNote") and snap(page)["input"]["preset"] == "coffee"
    shot(page, bag, "pin_02_desktop_home.png")

    # 스킨 해금(티켓 1장 → 0장) — 홈에서 수행
    page.click(".skin-btn[data-skin='aurora']")
    page.wait_for_timeout(150)
    checks["skin_modal_open"] = page.locator("#skinModal.open").count() == 1 and "오로라" in page.inner_text("#skinModalTitle")
    page.click("#skinConfirmBtn")
    page.wait_for_timeout(250)
    sa = snap(page)
    checks["skin_unlock_aurora"] = (sa["skin"] == "aurora" and "aurora" in sa["skins"] and sa["balance"] == 0
                                    and page.get_attribute("body", "data-skin") == "aurora")
    checks["skin_unlock_event"] = wait_event(page, bag, "ticket_spend", 1, pred=lambda p: p.get("reason") == "pinball_skin_aurora")
    checks["skin_unlock_ga4"] = wait_event(page, bag, "pinball_skin_unlock", 1, pred=lambda p: p.get("skin") == "aurora")
    page.click(".skin-btn[data-skin='neon']")
    page.wait_for_timeout(150)
    checks["skin_switch_back_neon"] = snap(page)["skin"] == "neon" and page.locator(".skin-btn[data-skin='neon'].active").count() == 1

    # 티켓 모달: 보상형 의향(own, 지급 없음) + 무료 티켓 1장
    page.click("#walletAddBtn")
    page.wait_for_timeout(150)
    checks["ticket_modal_open"] = page.locator("#ticketModal.open").count() == 1
    page.click("#tmAdBtn")
    page.wait_for_timeout(350)
    checks["reward_ad_intent_pinball"] = wait_event(page, bag, "reward_ad_intent", 1,
                                                    pred=lambda p: p.get("ad_mode") == "own" and p.get("purpose") == "pinball")
    checks["reward_ad_no_ticket_own"] = snap(page)["balance"] == 0 and "의향만 기록" in page.inner_text("#ticketModalMsg")
    page.click("#tmFreeBtn")
    page.wait_for_timeout(300)
    checks["free_ticket_already_claimed_today"] = (snap(page)["balance"] == 0 and "이미 받았어요" in page.inner_text("#ticketModalMsg"))
    page.click("#tmCloseBtn")
    page.wait_for_timeout(150)

    # 공정성·결정론(읽기 전용 compute)
    det = page.evaluate("""() => {
      const D = window.__neonPinballDebug;
      const a = D.compute('ABC234', 'coffee', 5, ['서연','지민','민수','행선','영희']);
      const b = D.compute('ABC234', 'coffee', 5, ['서연','지민','민수','행선','영희']);
      const c = D.compute('ABC234', 'coffee', 5, ['다른1','다른2','다른3','다른4','다른5']);
      const wins = new Set(); const A = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
      let okDirs = true; const samples = [];
      const seedList = ['ABC234','DEF567','GHJ234','KLM567','NPQ234','RST567','UVW234','XYZ567','234567','ABCDEF','B2C3D4','E5F6G7'];
      for (const N of [2, 3, 4, 5, 6, 7, 8, 9, 10]) {
        for (const sd of seedList) {
          for (let si = 0; si < 6; si++) {
            const seed = si === 0 ? sd : (sd.slice(0, 5) + A[(si * 7 + N) % A.length]);
            const r = D.compute(seed, 'coffee', N, []);
            if (r.dirs.length !== N - 1) okDirs = false;
            if (r.rights !== r.winner) okDirs = false;
            if (!(r.winner >= 0 && r.winner < N)) okDirs = false;
            wins.add(seed + ':' + N + ':' + r.winner);
            if (N === 5 && si === 0) samples.push(r);
          }
        }
      }
      // 40개 시드 서로 다른 결과
      const w4 = new Set(); const uniq = new Set();
      for (let i = 0; i < 60; i++) {
        let s = ''; for (let j = 0; j < 6; j++) s += A[(i * 13 + j * 7 + i * j) % A.length];
        const r = D.compute(s, 'coffee', 4, JSON.parse(JSON.stringify(['서연','지민','민수','행선'])));
        w4.add(r.winner); uniq.add(s + ':' + r.winner);
      }
      // 1/N 균등 (카이제곱)
      const uni = {};
      let st = 987654321;
      const rnd = () => { st |= 0; st = (st + 0x6D2B79F5) | 0; let t = Math.imul(st ^ (st >>> 15), 1 | st); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
      for (const N of [4, 5, 10]) {
        const cnt = new Array(N).fill(0); const S = 2000;
        for (let i = 0; i < S; i++) { let s = ''; for (let j = 0; j < 6; j++) s += A[Math.floor(rnd() * A.length)]; cnt[D.compute(s, 'coffee', N, []).winner]++; }
        const exp = S / N; let chi = 0; cnt.forEach(x => chi += (x - exp) * (x - exp) / exp);
        uni[N] = {cnt, chi: Math.round(chi * 10) / 10};
      }
      // 보드 구조
      const boards = {}; for (const N of [2, 5, 10]) { const b = D.board(N); boards[N] = {R: b.R, lens: b.rows.map(r => r.pegs.length), pegs: b.rows.reduce((s, r) => s + r.pegs.length, 0), pegR: Math.round(b.pegR * 100) / 100}; }
      return {a, b, c, okDirs, w4: Array.from(w4), uniq: uniq.size, uni, boards, presets: D.presets(), constants: D.constants};
    }""")
    a = det["a"]
    checks["same_seed_same_result"] = json.dumps(a, sort_keys=True) == json.dumps(det["b"], sort_keys=True)
    checks["same_seed_same_winner_any_names"] = (a["winner"] == det["c"]["winner"] and a["dirs"] == det["c"]["dirs"])
    checks["compute_dirs_len_and_rights"] = det["okDirs"] is True
    checks["different_seeds_vary"] = len(det["w4"]) == 4 and det["uniq"] >= 20
    checks["uniform_4_chi2_ok"] = det["uni"]["4"]["chi"] < 16.3 and min(det["uni"]["4"]["cnt"]) > 0
    checks["uniform_5_chi2_ok"] = det["uni"]["5"]["chi"] < 18.5 and min(det["uni"]["5"]["cnt"]) > 0
    checks["uniform_10_chi2_ok"] = det["uni"]["10"]["chi"] < 27.9 and min(det["uni"]["10"]["cnt"]) > 0
    checks["board_triangle_structure"] = (det["boards"]["5"]["R"] == 4 and det["boards"]["5"]["lens"] == [1, 2, 3, 4] and det["boards"]["5"]["pegs"] == 10
                                          and det["boards"]["10"]["R"] == 9 and det["boards"]["10"]["pegs"] == 45 and det["boards"]["2"]["R"] == 1)
    checks["presets_keys"] = det["presets"] == ["coffee", "prize", "penalty", "custom"]
    checks["compute_rights_equals_winner"] = a["rights"] == a["winner"] and a["hits"] == 4
    checks["compute_headline"] = (a["winnerName"] in a["headline"] and "커피" in a["headline"] and a["mission"] == "커피 담당 ☕")
    checks["compute_results_flags"] = (len(a["results"]) == 5 and sum(1 for r in a["results"] if r["winner"]) == 1
                                       and a["results"][a["winner"]]["label"] == "커피 담당 ☕"
                                       and all(r["label"] == "면제" for i, r in enumerate(a["results"]) if i != a["winner"]))
    checks["compute_total_ms_range"] = 2500 <= a["totalMs"] <= 7000 and a["landMs"] > 800

    # ── 3. 1판: 드롭 → 핀 충돌 → 하단 도착 → 결과 ──
    page.click("#startBtn")
    page.wait_for_timeout(160)
    s0 = snap(page)
    checks["play_started"] = s0["screen"] == "play" and s0["running"] is True and s0["N"] == 5
    checks["play_seed_6char"] = bool(SEED_RE.match(s0["seed"] or ""))
    seed1 = s0["seed"]
    exp1 = page.evaluate("(sd) => window.__neonPinballDebug.compute(sd, 'coffee', 5, ['서연','지민','민수','행선','영희'])", seed1)
    checks["play_winner_matches_compute"] = s0["winner"] == exp1["winner"] and s0["dirs"] == exp1["dirs"]
    checks["play_landms_totalms_match_compute"] = s0["landMs"] == exp1["landMs"] and s0["totalMs"] == exp1["totalMs"]
    checks["play_hits_total_n_minus_1"] = s0["hitsTotal"] == 4
    checks["play_pills"] = ("커피 쏘기" in page.inner_text("#presetPill") and seed1 in page.inner_text("#seedPill")
                            and "5명" in page.inner_text("#playersPill") and "0/4" in page.inner_text("#hitsPill"))
    canvas_box = page.evaluate("""() => { const c = document.getElementById('gameCanvas'); const r = c.getBoundingClientRect();
        return {w: r.width, h: r.height, tw: c.width, th: c.height, ta: getComputedStyle(c).touchAction}; }""")
    checks["play_canvas_aspect_360x540"] = (canvas_box["w"] <= 440 and abs(canvas_box["h"] - canvas_box["w"] * 1.5) <= 1.5)
    checks["play_touch_action_manipulation"] = canvas_box["ta"] == "manipulation"
    ok, o = no_overflow(page)
    checks["play_desktop_no_overflow"] = ok
    bg = play_banner_gap(page)
    checks["play_banner_gap_ge_16_divider"] = (bg["gapStageBanner"] >= 16 and bg["borderTop"] >= 1 and
                                               bg["borderStyle"] not in ("none", "") and bg["bannerVisible"])
    checks["play_hint_copy"] = "하단 이름 칸" in page.inner_text("#playHint")

    # 구슬 낙하(ball.y 증가)
    s_drop, ok_drop = poll_until(page, lambda x: x["phase"] == "drop" and x["ball"] is not None and x["ball"]["y"] > 40, timeout_s=2.5, step_ms=50)
    checks["ball_drop_phase_started"] = ok_drop
    if ok_drop:
        y1 = s_drop["ball"]["y"]
        page.wait_for_timeout(260)
        s_d2 = snap(page)
        checks["ball_y_increases"] = s_d2["ball"]["y"] > y1 + 5
    else:
        checks["ball_y_increases"] = False

    # 핀 충돌
    s_hit, ok_hit = poll_until(page, lambda x: x["hits"] >= 1, timeout_s=6.0, step_ms=50)
    checks["peg_hit_registered"] = ok_hit and s_hit["hits"] >= 1

    # 하단 도착
    s_land, ok_land = poll_until(page, lambda x: x["landed"] is True, timeout_s=8.0, step_ms=50)
    checks["ball_landed"] = ok_land
    checks["landed_slot_equals_winner"] = (s_land["landedSlot"] == exp1["winner"] and s_land["winner"] == exp1["winner"])
    checks["landed_hits_all_pegs"] = s_land["hits"] == 4
    checks["landed_hud"] = (str(exp1["winnerName"]) in page.inner_text("#psLand") and page.inner_text("#psHits").strip() == "4"
                            and page.inner_text("#psPins").strip() == "4" and "4/4" in page.inner_text("#hitsPill"))
    checks["landed_phase"] = s_land["phase"] == "landed" and s_land["running"] is True
    shot(page, bag, "pin_03_desktop_play_landed.png")
    checks["peg_hit_ga4_event"] = wait_event(page, bag, "pinball_peg_hit", 1,
                                             pred=lambda p: p.get("preset") == "coffee" and p.get("players") == "5")

    sr, ok_res = wait_result(page, 10.0)
    checks["result_screen_shown"] = ok_res
    r1 = sr["result"]
    checks["result_mode_complete"] = r1 is not None and r1["mode"] == "complete"
    checks["result_winner_fields"] = (r1["winner"] == exp1["winner"] and r1["winnerName"] == exp1["winnerName"]
                                      and r1["seed"] == seed1 and r1["N"] == 5 and r1["hits"] == 4 and r1["earned"] == 1)
    checks["result_headline_title"] = (exp1["winnerName"] in page.inner_text("#resultTitle")
                                       and "커피를 쏩니다" in page.inner_text("#resultTitle"))
    sub = page.inner_text("#resultSubtitle")
    checks["result_subtitle"] = (seed1 in sub and "커피 쏘기" in sub and "5명" in sub and "완주 티켓 +1" in sub)
    checks["result_kicker"] = "티켓 +1" in page.inner_text("#resultKicker")
    checks["result_summary_cells"] = (page.inner_text("#resWinner").strip() == exp1["winnerName"]
                                      and page.inner_text("#resMission").strip() == "커피 담당 ☕"
                                      and page.inner_text("#resHits").strip() == "4개" and page.inner_text("#resSeed").strip() == seed1)
    items = page.locator("#resultList .result-item")
    checks["result_list_5_items"] = items.count() == 5
    win_li = page.locator("#resultList .result-item[data-winner='1']")
    checks["result_list_winner_row"] = (win_li.count() == 1 and exp1["winnerName"] in win_li.inner_text()
                                        and "커피 담당 ☕" in win_li.inner_text() and "special" in (win_li.get_attribute("class") or ""))
    checks["result_list_others_면제"] = (page.locator("#resultList .result-item[data-winner='0'] .ri-res").all_inner_texts() == ["면제"] * 4)
    checks["result_winner_banner"] = (page.locator("#winnerBanner").is_visible() and exp1["winnerName"] in page.inner_text("#winnerBadge")
                                      and "커피 담당" in page.inner_text("#winnerBadge") and page.locator("#oneMoreBtn").is_visible())
    checks["result_canvas_1080x1350"] = page.evaluate("() => { const c = document.getElementById('resultCanvas'); return c.width === 1080 && c.height === 1350; }")
    cardsize = save_card(page, bag, "pin_04_desktop_result_card.png")
    checks["result_card_png_1080x1350"] = cardsize[0] == (1080, 1350) and cardsize[1] > 40000
    ok, o = no_overflow(page)
    checks["result_desktop_no_overflow"] = ok
    checks["ticket_balance_1_after_complete"] = sr["balance"] == 1
    today = page.evaluate("() => window.Playground.todayKey()")
    checks["state_completed_today_1"] = (sr["state"]["completedToday"].get(today) == 1 and sr["state"]["lastWinner"] == exp1["winnerName"]
                                          and sr["state"]["played"] == 1)
    checks["event_game_start"] = wait_event(page, bag, "game_start", 1,
                                            pred=lambda p: p.get("preset") == "coffee" and p.get("players") == "5" and p.get("seed") == seed1 and p.get("reroll") == "0")
    checks["event_game_finish"] = wait_event(page, bag, "game_finish", 1,
                                             pred=lambda p: (p.get("preset") == "coffee" and p.get("players") == "5" and p.get("seed") == seed1
                                                             and p.get("winner_slot") == str(exp1["winner"] + 1) and p.get("hits") == "4"
                                                             and p.get("tickets") == "1" and p.get("duration_ms") == str(exp1["landMs"])))
    checks["event_ticket_earn_pinball"] = wait_event(page, bag, "ticket_earn", 1, pred=lambda p: p.get("reason") == "pinball_complete")
    shot(page, bag, "pin_05_desktop_result.png")

    # ── 4. 결과 화면 동작: 카드 저장·시드 링크 복사·한 판 더 ──
    n_dl = len(bag.downloads)
    page.click("#saveCardBtn")
    t0 = time.time()
    while time.time() - t0 < 5 and len(bag.downloads) <= n_dl:
        page.wait_for_timeout(150)
    checks["save_card_download"] = len(bag.downloads) == n_dl + 1
    if len(bag.downloads) > n_dl:
        dl = bag.downloads[-1]
        ok_png = False
        try:
            im = Image.open(dl["path"])
            ok_png = im.size == (1080, 1350)
        except Exception:
            ok_png = False
        checks["save_card_png_file_1080x1350"] = ok_png and dl.get("size", 0) > 40000 and dl["filename"].endswith(".png")
    else:
        checks["save_card_png_file_1080x1350"] = False
    checks["event_card_download"] = wait_event(page, bag, "card_download", 1,
                                               pred=lambda p: p.get("preset") == "coffee" and p.get("players") == "5" and p.get("content") == "result_card")

    page.click("#copySeedBtn")
    page.wait_for_timeout(400)
    try:
        clip = page.evaluate("() => navigator.clipboard.readText()")
    except Exception:
        clip = ""
    checks["copy_seed_link_clipboard"] = ("seed=" + seed1) in clip and "names=" in clip and "p=coffee" in clip and "n=5" in clip
    checks["copy_seed_link_btn_feedback"] = "복사됨" in page.inner_text("#copySeedBtn")
    checks["copy_seed_link_event"] = wait_event(page, bag, "share", 1,
                                                pred=lambda p: p.get("method") == "copy" and p.get("content") == "seed_link" and p.get("copied_text") == "1")

    # 한 판 더(티켓 1장 차감: 1→0) → 새 시드·동일 설정
    page.click("#rerollBtn")
    page.wait_for_timeout(300)
    s2 = snap(page)
    checks["reroll_started_new_seed"] = (s2["screen"] == "play" and s2["running"] is True and s2["seed"] != seed1
                                         and s2["N"] == 5 and s2["balance"] == 0 and s2["input"]["preset"] == "coffee")
    seed2 = s2["seed"]
    exp2 = page.evaluate("(sd) => window.__neonPinballDebug.compute(sd, 'coffee', 5, ['서연','지민','민수','행선','영희'])", seed2)
    checks["reroll_winner_matches_compute"] = s2["winner"] == exp2["winner"]
    checks["reroll_spend_event"] = wait_event(page, bag, "ticket_spend", 1, pred=lambda p: p.get("reason") == "pinball_reroll")
    checks["reroll_ga4_event"] = wait_event(page, bag, "pinball_reroll", 1, pred=lambda p: p.get("seed") == seed2)
    checks["reroll_game_start_flag"] = wait_event(page, bag, "game_start", 1, pred=lambda p: p.get("seed") == seed2 and p.get("reroll") == "1")
    sr2, ok2 = wait_result(page, 15.0)
    checks["second_round_result"] = ok2 and sr2["result"]["seed"] == seed2 and sr2["result"]["winner"] == exp2["winner"]
    checks["second_round_earned_balance"] = sr2["result"]["earned"] == 1 and sr2["balance"] == 1
    checks["second_round_completed_today_2"] = sr2["state"]["completedToday"].get(today) == 2

    # 배너의 '한 판 더'(oneMoreBtn): 티켓 1장 차감 → 3판 시작 → 그만두기
    page.click("#oneMoreBtn")
    page.wait_for_timeout(300)
    s3 = snap(page)
    checks["onemore_started"] = (s3["screen"] == "play" and s3["running"] is True and s3["seed"] != seed2 and s3["balance"] == 0)
    page.click("#quitBtn"); page.wait_for_timeout(200)
    checks["quit_modal_open"] = page.locator("#quitModal.open").count() == 1
    page.click("#quitConfirmBtn"); page.wait_for_timeout(300)
    s_home = snap(page)
    checks["quit_returns_home"] = s_home["screen"] == "home"
    checks["home_stats_after_2_rounds"] = (page.inner_text("#homeToday").strip() == "2 / 3판" and page.inner_text("#homePlays").strip() == "2"
                                           and page.inner_text("#homeLastWinner").strip() == exp2["winnerName"])
    checks["desktop_no_console_errors"] = len(bag.console_errors) == 0
    checks["desktop_no_page_errors"] = len(bag.page_errors) == 0
    checks["desktop_no_4xx_same_origin"] = len(bag.bad_responses) == 0
    ctx.close()
    return checks


# ─────────────────────────────── 시드 링크 검증 ───────────────────────────────
def seedlink_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=False)
    page = ctx.new_page()
    bag.attach(page)
    names = ["민지", "지훈", "수아", "태현"]
    q = urllib.parse.urlencode({"seed": "ABC234", "p": "prize", "n": "4", "names": "|".join(names)})
    page.goto(base + "neon-ladder.html?" + q, wait_until="load")
    page.wait_for_timeout(900)
    exp = page.evaluate("(nm) => window.__neonPinballDebug.compute('ABC234', 'prize', 4, nm)", names)
    sv = snap(page)
    checks["seedview_opens_result_screen"] = sv["screen"] == "result" and sv["result"] is not None and sv["result"]["mode"] == "seedview"
    checks["seedview_same_winner_as_compute"] = (sv["result"]["winner"] == exp["winner"] and sv["result"]["winnerName"] == exp["winnerName"])
    checks["seedview_title_copy"] = ("친구가 공유한 시드 결과" in page.inner_text("#resultTitle") and "같은 시드 결과" in page.inner_text("#resultKicker"))
    checks["seedview_banner_prize_mission"] = ("1등 당첨" in page.inner_text("#winnerBadge") and exp["winnerName"] in page.inner_text("#winnerBadge"))
    checks["seedview_buttons"] = (page.locator("#playSeedBtn").is_visible() and not page.locator("#rerollBtn").is_visible()
                                  and not page.locator("#oneMoreBtn").is_visible())
    checks["seedview_list_has_prize_row"] = ("1등 당첨 🏆" in page.locator("#resultList .result-item[data-winner='1']").inner_text())
    checks["seedview_card_1080x1350"] = save_card(page, bag, "pin_06_desktop_seedview_card.png")[0] == (1080, 1350)
    checks["seedview_balance_zero"] = sv["balance"] == 0
    checks["seedview_ga4_event"] = wait_event(page, bag, "pinball_seed_view", 1,
                                              pred=lambda p: p.get("seed") == "ABC234" and p.get("preset") == "prize" and p.get("players") == "4")
    shot(page, bag, "pin_07_desktop_seedview.png")

    # 시드뷰에서 '이 시드로 내가 드롭!' → 같은 시드·같은 당첨자
    page.click("#playSeedBtn")
    page.wait_for_timeout(250)
    s_play = snap(page)
    checks["seedview_play_same_seed"] = (s_play["screen"] == "play" and s_play["running"] is True and s_play["seed"] == "ABC234"
                                         and s_play["N"] == 4 and s_play["winner"] == exp["winner"])
    sr, ok = wait_result(page, 15.0)
    checks["seedview_play_same_winner"] = ok and sr["result"]["mode"] == "complete" and sr["result"]["winner"] == exp["winner"]
    checks["seedview_play_earns_ticket"] = sr["result"]["earned"] == 1 and sr["balance"] == 1
    checks["seedview_play_game_finish"] = wait_event(page, bag, "game_finish", 1,
                                                     pred=lambda p: p.get("seed") == "ABC234" and p.get("winner_slot") == str(exp["winner"] + 1))

    # 직접 입력 미션 + 커스텀 이름
    q2 = urllib.parse.urlencode({"seed": "XYZ789", "p": "custom", "n": "3", "names": "가람|나래|다온", "mission": "설거지 담당"})
    page.goto(base + "neon-ladder.html?" + q2, wait_until="load")
    page.wait_for_timeout(800)
    sv2 = snap(page)
    checks["custom_seedview_mission"] = (sv2["result"] is not None and sv2["result"]["mission"] == "설거지 담당"
                                         and "설거지 담당" in page.inner_text("#winnerBadge")
                                         and "설거지 담당" in page.inner_text("#resMission"))
    checks["custom_seedview_winner_matches"] = (
        sv2["result"]["winner"] == page.evaluate("() => window.__neonPinballDebug.compute('XYZ789','custom',3,['가람','나래','다온'],'설거지 담당').winner"))
    shot(page, bag, "pin_08_desktop_seedview_custom.png")
    checks["seedlink_no_console_errors"] = len(bag.console_errors) == 0
    checks["seedlink_no_page_errors"] = len(bag.page_errors) == 0
    ctx.close()
    return checks


# ─────────────────────────────── 모바일 375px 검증 ───────────────────────────────
def mobile_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 375, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    bag.attach(page)
    page.goto(base + "neon-ladder.html", wait_until="load")
    page.wait_for_timeout(800)
    checks["mobile_title"] = "네온 핀볼 드롭" in page.title()
    ok, o = no_overflow(page)
    checks["mobile_home_no_overflow"] = ok
    checks["mobile_preset_grid_visible"] = page.locator(".preset:visible").count() == 4
    checks["mobile_count_buttons_9"] = page.locator(".count-btn").count() == 9
    checks["mobile_default_inputs_5"] = page.locator("#nameInputs input").count() == 5
    page.tap("#addPlayerBtn"); page.wait_for_timeout(140)
    checks["mobile_add_player_6"] = page.locator("#nameInputs input").count() == 6
    page.tap("#removePlayerBtn"); page.wait_for_timeout(140)
    checks["mobile_remove_player_5"] = page.locator("#nameInputs input").count() == 5
    page.tap(".preset[data-preset='custom']"); page.wait_for_timeout(140)
    checks["mobile_custom_mission_visible"] = page.locator("#missionInput").is_visible()
    page.tap(".preset[data-preset='coffee']"); page.wait_for_timeout(140)
    checks["mobile_home_after_toggles_no_overflow"] = no_overflow(page)[0]
    shot(page, bag, "pin_09_mobile_home.png")

    page.tap("#startBtn")
    page.wait_for_timeout(220)
    s0 = snap(page)
    wide = {"zoomout": False, "zoomin": False, "landed": False}
    if (s0.get("camera") or {}).get("phase") == "preview":
        shot(page, bag, "pin_wide_zoomout.png", full_page=False)
        wide["zoomout"] = True
    checks["mobile_play_started"] = s0["screen"] == "play" and s0["running"] is True and s0["N"] == 5
    ok, o = no_overflow(page)
    checks["mobile_play_no_overflow"] = ok
    cbox = page.evaluate("""() => { const c = document.getElementById('gameCanvas'); const r = c.getBoundingClientRect();
        return {w: r.width, h: r.height, left: r.left, right: r.right, ta: getComputedStyle(c).touchAction,
                vw: window.innerWidth, top: r.top}; }""")
    checks["mobile_canvas_fits_375"] = (cbox["w"] >= 300 and cbox["w"] <= 375 and abs(cbox["h"] - cbox["w"] * 1.5) <= 1.5
                                        and cbox["left"] >= 0 and cbox["right"] <= cbox["vw"] + 1)
    checks["mobile_canvas_touch_action"] = cbox["ta"] == "manipulation"
    bg = play_banner_gap(page)
    checks["mobile_play_banner_gap_ge_16_divider"] = (bg["gapStageBanner"] >= 16 and bg["borderTop"] >= 1 and
                                                      bg["borderStyle"] not in ("none", "") and bg["bannerVisible"])
    checks["mobile_play_pills_visible"] = page.locator("#seedPill").is_visible() and page.locator("#playersPill").is_visible()
    exp = page.evaluate("(sd) => window.__neonPinballDebug.compute(sd, 'coffee', 5, ['민지','지훈','수아','태현','도윤'])", s0["seed"])
    checks["mobile_cam_toggle_visible"] = page.locator("#camToggleBtn").is_visible()
    pin10_done = False
    zmin, zmax = 9.0, 0.0
    s_land, ok_land = None, False
    t_loop = time.time()
    while time.time() - t_loop < 10.0:
        s = snap(page)
        el = time.time() - t_loop
        cam = s.get("camera") or {}
        fx = s.get("fx") or {}
        z = cam.get("zoom") or 0
        if s["screen"] == "play" and z > 0:
            zmin = min(zmin, z)
            zmax = max(zmax, z)
        if s["screen"] == "play" and not wide["zoomout"] and cam.get("phase") == "preview":
            shot(page, bag, "pin_wide_zoomout.png", full_page=False)
            wide["zoomout"] = True
        if s["screen"] == "play" and not pin10_done and el >= 0.8:
            shot(page, bag, "pin_10_mobile_play.png", full_page=False)
            pin10_done = True
        if s["screen"] == "play" and not wide["zoomin"] and cam.get("phase") == "follow" and z >= 1.35:
            shot(page, bag, "pin_wide_branch_zoomin.png", full_page=False)
            wide["zoomin"] = True
        if s["screen"] == "play" and s["landed"] and (fx.get("finaleStage") or 0) >= 2 and not wide["landed"]:
            shot(page, bag, "pin_wide_landed.png", full_page=False)
            wide["landed"] = True
        if s["landed"] and s_land is None:
            s_land = s
            ok_land = (s["landedSlot"] == exp["winner"] and s["hits"] == 4)
        if s["landed"] and wide["landed"]:
            break
        page.wait_for_timeout(40)
    checks["mobile_wide_shot_zoomout"] = wide["zoomout"]
    checks["mobile_wide_shot_branch_zoomin"] = wide["zoomin"]
    checks["mobile_wide_shot_landed"] = wide["landed"]
    checks["mobile_camera_zoom_range"] = (zmin <= 0.30 and zmax >= 1.35)
    checks["_mobile_camera_metrics"] = {"zoom_min": round(zmin, 3), "zoom_max": round(zmax, 3)}
    checks["mobile_landed_ok"] = (s_land is not None and ok_land)
    shot(page, bag, "pin_11_mobile_landed.png", full_page=False)
    sr, ok_res = wait_result(page, 10.0)
    checks["mobile_result_shown"] = ok_res and sr["result"] is not None and sr["result"]["winner"] == exp["winner"]
    ok, o = no_overflow(page)
    checks["mobile_result_no_overflow"] = ok
    checks["mobile_result_title"] = ("커피를 쏩니다" in page.inner_text("#resultTitle") or "커피" in page.inner_text("#resultTitle"))
    checks["mobile_result_list_5"] = page.locator("#resultList .result-item").count() == 5
    rc = page.evaluate("() => { const c = document.getElementById('resultCanvas'); const r = c.getBoundingClientRect(); return {w: r.width, cw: c.width, ch: c.height}; }")
    checks["mobile_result_canvas_fits"] = rc["w"] <= 375 and rc["cw"] == 1080 and rc["ch"] == 1350
    checks["mobile_result_ticket_earned"] = sr["result"]["earned"] == 1 and sr["balance"] == 1
    shot(page, bag, "pin_12_mobile_result.png")

    # 티켓 1장 보유 → 한 판 더 탭 → 실제 새 라운드 시작(티켓 0)
    page.tap("#oneMoreBtn"); page.wait_for_timeout(300)
    s_more = snap(page)
    checks["mobile_onemore_starts_round"] = (s_more["screen"] == "play" and s_more["running"] is True and s_more["balance"] == 0
                                             and s_more["seed"] != s0["seed"])
    page.tap("#quitBtn"); page.wait_for_timeout(200)
    page.tap("#quitConfirmBtn"); page.wait_for_timeout(300)
    checks["mobile_quit_home"] = snap(page)["screen"] == "home"
    checks["mobile_home_today_1"] = page.inner_text("#homeToday").strip() == "1 / 3판"
    checks["mobile_no_console_errors"] = len(bag.console_errors) == 0
    checks["mobile_no_page_errors"] = len(bag.page_errors) == 0
    checks["mobile_no_4xx_same_origin"] = len(bag.bad_responses) == 0
    ctx.close()
    return checks


# ─────────────────── 화려한 연출 v1.1 + 넓은 코스·카메라·갈래길 검증 ───────────────────
def flashy_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    bag.attach(page)
    names = ["서연", "지민", "민수", "행선", "영희"]
    q = urllib.parse.urlencode({"seed": "ABC234", "p": "coffee", "n": "5", "names": "|".join(names)})
    page.goto(base + "neon-ladder.html?" + q, wait_until="load")
    page.wait_for_timeout(700)
    exp = page.evaluate("(nm) => window.__neonPinballDebug.compute('ABC234', 'coffee', 5, nm)", names)
    course = page.evaluate("() => window.__neonPinballDebug.course(5)")
    defs = page.evaluate("() => window.__neonPinballDebug.stageDefs()")
    consts = page.evaluate("() => window.__neonPinballDebug.constants")
    types = [s["type"] for s in course["stages"]]
    checks["fx_world_wide_consts"] = (720 <= consts["WORLD_W"] <= 900 and 2200 <= consts["WORLD_H"] <= 2600)
    checks["fx_stage_types_4kinds"] = (types == ["gate", "bumper", "rail", "pyramid"] and sorted(defs) == ["bumper", "gate", "pyramid", "rail"])
    checks["fx_compute_stage_types"] = exp["stageTypes"] == types
    checks["fx_compute_bumper_events"] = exp["bumperEvents"] >= 3
    checks["fx_compute_slow_extra"] = exp["slowExtraMs"] >= 300
    checks["fx_compute_slow_scale_constant"] = 0.45 <= consts["SLOW_SCALE"] <= 0.55
    checks["fx_compute_total_ms_range"] = 2500 <= exp["totalMs"] <= 7000

    page.click("#playSeedBtn")
    t0 = time.time()
    samples = []
    marks = {}
    shots = {"preview": False, "zoomin": False, "finale": False, "pinned": False}
    led_sig_a = None
    led_sig_b = None
    trail_pix = None
    toggle1_done = False
    toggle1_at = None
    toggle2_done = False
    toggle2_at = None
    result_snap = None

    while time.time() - t0 < 18.0:
        s = snap(page)
        el = time.time() - t0
        cam = s.get("camera") or {}
        fx = s.get("fx") or {}
        samples.append({"el": el, "screen": s["screen"], "phase": s["phase"], "zoom": cam.get("zoom"), "camPhase": cam.get("phase"),
                        "mode": cam.get("mode"), "pinned": cam.get("pinned"), "stage": fx.get("stageIdx"), "hits": s["hits"],
                        "timeScale": fx.get("timeScale"), "climax": fx.get("climax"), "shake": fx.get("shake"), "landed": s["landed"],
                        "finale": fx.get("finaleStage"), "trail": fx.get("trailPoints"), "ledMode": fx.get("ledMode"),
                        "bump": fx.get("bumperHits"), "particles": fx.get("particles"), "popups": list(fx.get("popupLog") or []),
                        "stageLog": list(fx.get("stageLog") or []), "minimap": s.get("minimap"), "landedSlot": s.get("landedSlot")})
        if s["screen"] == "play":
            if not shots["preview"] and cam.get("phase") == "preview":
                shot(page, bag, "flashy_01_preview_zoomout.png", full_page=False)
                shots["preview"] = True
                pxs = page.evaluate(PIXEL_JS, {"led": [20, 0.5, 340, 11]})
                marks["led_pixels"] = pxs["led"]
                led_sig_a = pxs["led"]["sig"]
                mm0 = s.get("minimap") or {}
                if mm0.get("w"):
                    marks["minimap_pixels"] = page.evaluate(PIXEL_JS, {"mm": [mm0["x"], mm0["y"], mm0["x"] + mm0["w"], mm0["y"] + mm0["h"]]})["mm"]
            if led_sig_a is not None and led_sig_b is None and el > 0.5 and cam.get("phase") == "preview":
                led_sig_b = page.evaluate(PIXEL_JS, {"led": [20, 0.5, 340, 11]})["led"]["sig"]
            if (not toggle1_done) and cam.get("phase") == "follow" and el > 0.9:
                page.click("#camToggleBtn")
                toggle1_done = True
                toggle1_at = time.time()
                marks["toggle1_text"] = page.inner_text("#camToggleBtn").strip()
                marks["toggle1_aria"] = page.get_attribute("#camToggleBtn", "aria-pressed")
            elif toggle1_done and not toggle2_done and (time.time() - toggle1_at) >= 0.45:
                sp = snap(page)
                cp = sp.get("camera") or {}
                marks["pinned"] = {"mode": cp.get("mode"), "phase": cp.get("phase"), "zoom": cp.get("zoom"), "pinned": cp.get("pinned")}
                if not shots["pinned"] and sp.get("screen") == "play":
                    shot(page, bag, "flashy_04_pinned_overview.png", full_page=False)
                    shots["pinned"] = True
                page.click("#camToggleBtn")
                toggle2_done = True
                toggle2_at = time.time()
                marks["toggle2_text"] = page.inner_text("#camToggleBtn").strip()
                marks["toggle2_aria"] = page.get_attribute("#camToggleBtn", "aria-pressed")
            elif toggle2_done and "resumed" not in marks and (time.time() - toggle2_at) >= 0.5:
                sr = snap(page)
                cr = sr.get("camera") or {}
                marks["resumed"] = {"mode": cr.get("mode"), "phase": cr.get("phase"), "zoom": cr.get("zoom"), "pinned": cr.get("pinned")}
            if (not shots["zoomin"]) and cam.get("phase") == "follow" and (cam.get("zoom") or 0) >= 1.35 and not cam.get("pinned"):
                if s.get("ball") and not trail_pix:
                    bx = (s["ball"]["x"] - cam["x"]) * cam["zoom"] + 180
                    by = (s["ball"]["y"] - cam["y"]) * cam["zoom"] + 270
                    trail_pix = page.evaluate(PIXEL_JS, {"trail": [bx - 90, by - 90, bx + 90, by + 90]})["trail"]
                shot(page, bag, "flashy_02_zoomin.png", full_page=False)
                shots["zoomin"] = True
            if (not shots["finale"]) and s["landed"] and (fx.get("finaleStage") or 0) >= 2:
                shot(page, bag, "flashy_03_finale.png", full_page=False)
                shots["finale"] = True
                marks["led_win_pixels"] = page.evaluate(PIXEL_JS, {"led": [20, 0.5, 340, 11]})["led"]
        if s["screen"] == "result":
            result_snap = s
            break
        page.wait_for_timeout(40)

    play_samples = [x for x in samples if x["screen"] == "play"]
    preview_zs = [x["zoom"] for x in play_samples if x["camPhase"] == "preview" and x["zoom"] is not None]
    follow_zs = [x["zoom"] for x in play_samples if x["camPhase"] == "follow" and x["zoom"] is not None and not x.get("pinned")]
    finale_zs = [x["zoom"] for x in play_samples if x["camPhase"] == "finale" and x["zoom"] is not None and not x.get("pinned")]
    checks["fx_camera_preview_zoomout"] = bool(preview_zs) and min(preview_zs) <= 0.30
    checks["fx_camera_zoomin_max"] = bool(follow_zs) and max(follow_zs) >= 1.35
    checks["fx_camera_finale_zoomout"] = bool(finale_zs) and min(finale_zs) <= 0.70
    checks["fx_camera_zoom_range"] = (max(follow_zs) - min(preview_zs) >= 1.0) if (follow_zs and preview_zs) else False
    zoom_out_ok = False
    peak = 0.0
    for x in play_samples:
        z = x["zoom"]
        if z is None or x.get("pinned"):
            continue
        if z >= 1.4:
            peak = max(peak, z)
        elif peak >= 1.4 and z <= 1.3:
            zoom_out_ok = True
    checks["fx_camera_zoom_out_after_zoomin"] = zoom_out_ok
    p = marks.get("pinned") or {}
    r = marks.get("resumed") or {}
    checks["fx_cam_toggle_to_overview"] = (p.get("mode") == "overview" and p.get("pinned") is True and p.get("phase") == "overview-pinned"
                                           and p.get("zoom") is not None and p.get("zoom") < 0.5)
    checks["fx_cam_toggle_aria_and_text"] = (marks.get("toggle1_aria") == "true" and "추적" in (marks.get("toggle1_text") or ""))
    checks["fx_cam_toggle_back_to_follow"] = (r.get("mode") == "follow" and r.get("pinned") is False and r.get("zoom") is not None and r.get("zoom") > 0.9)
    checks["fx_cam_toggle_back_aria_text"] = (marks.get("toggle2_aria") == "false" and "전체보기" in (marks.get("toggle2_text") or ""))

    mm = next((x["minimap"] for x in samples if x.get("minimap")), None)
    dots = [x["minimap"].get("dot") for x in samples if x.get("minimap") and x["minimap"].get("dot")]
    checks["fx_minimap_shown"] = mm is not None and mm.get("shown") is True and mm.get("w", 0) >= 8 and mm.get("h", 0) >= 150
    checks["fx_minimap_dot_tracks_ball"] = (len(dots) >= 5 and any(d["y"] > dots[0]["y"] + 20 for d in dots)
                                            and all(mm["x"] <= d["x"] <= mm["x"] + mm["w"] + 1 and mm["y"] <= d["y"] <= mm["y"] + mm["h"] + 1 for d in dots))

    all_popups = []
    for x in samples:
        for t in (x["popups"] or []):
            if t not in all_popups:
                all_popups.append(t)
    checks["fx_popup_hit"] = "HIT!" in all_popups
    checks["fx_popup_combo"] = any(t.startswith("+COMBO") for t in all_popups)
    checks["fx_popup_boost"] = "BOOST!" in all_popups
    checks["fx_popup_final"] = "FINAL!" in all_popups
    checks["fx_popup_arrival"] = any("도착" in t for t in all_popups)
    checks["fx_bumper_hits"] = max((x["bump"] or 0) for x in play_samples) >= 3
    checks["fx_climax_and_slowmo"] = (max((x["climax"] or 0) for x in play_samples) >= 0.8
                                      and any((x["timeScale"] or 1) <= 0.60 for x in play_samples if x["phase"] == "drop"))
    checks["fx_shake_observed"] = max((x["shake"] or 0) for x in play_samples) >= 2
    checks["fx_finale_stages_3"] = max((x["finale"] or 0) for x in samples) >= 3
    checks["fx_particles_burst"] = max((x["particles"] or 0) for x in samples) >= 60
    checks["fx_led_win_mode"] = any(x["ledMode"] == "win" for x in samples if x["landed"])
    checks["fx_trail_points"] = max((x["trail"] or 0) for x in play_samples) >= 8
    hues = set()
    for x in play_samples:
        if x.get("trail") and x["trail"] > 2 and x.get("stage") is not None:
            pass
    stage_log = next((x["stageLog"] for x in samples if len(x.get("stageLog") or []) == 4), [])
    side_expect = ["R" if d else "L" for d in exp["dirs"]]
    checks["fx_stage_log_all_segments"] = ([g["type"] for g in stage_log] == ["gate", "bumper", "rail", "pyramid"]
                                           and [g["side"] for g in stage_log] == side_expect)
    checks["fx_landed_equals_compute_winner"] = (result_snap is not None and result_snap["result"]["winner"] == exp["winner"]
                                                 and any(x["landedSlot"] == exp["winner"] for x in samples if x["landed"]))
    checks["fx_landed_hits_4"] = any(x["hits"] == 4 and x["landed"] for x in samples)

    lp = marks.get("led_pixels") or {}
    checks["fx_led_pixels_colorful"] = lp.get("saturated", 0) >= 20 and lp.get("hueBins", 0) >= 4
    checks["fx_led_chase_animates"] = led_sig_a is not None and led_sig_b is not None and led_sig_a != led_sig_b
    lw = marks.get("led_win_pixels") or {}
    checks["fx_led_win_flash_pixels"] = lw.get("saturated", 0) >= 20 and lw.get("bright", 0) >= 30
    tp = trail_pix or {}
    checks["fx_trail_pixels_rainbow"] = tp.get("saturated", 0) >= 40 and tp.get("hueBins", 0) >= 4
    mmp = marks.get("minimap_pixels") or {}
    checks["fx_minimap_pixels"] = mmp.get("bright", 0) >= 6
    ts_min = None
    for x in play_samples:
        if x["phase"] == "drop" and x["timeScale"] is not None:
            ts_min = x["timeScale"] if ts_min is None else min(ts_min, x["timeScale"])
    zoom_tl = []
    last_t = -1.0
    for x in play_samples:
        if x["zoom"] is not None and x["el"] - last_t >= 0.15:
            last_t = x["el"]
            zoom_tl.append([round(x["el"], 2), x["zoom"], x["camPhase"]])
    checks["_fx_metrics"] = {
        "samples": len(samples),
        "preview_zoom_min": min(preview_zs) if preview_zs else None,
        "follow_zoom_max": max(follow_zs) if follow_zs else None,
        "finale_zoom_min": min(finale_zs) if finale_zs else None,
        "zoom_out_after_zoomin": zoom_out_ok,
        "zoom_timeline": zoom_tl,
        "led_pixels": lp, "led_win_pixels": lw, "trail_pixels": tp, "minimap_pixels": mmp,
        "popups": all_popups, "stage_log": stage_log,
        "pinned_mark": p, "resumed_mark": r,
        "max_particles": max((x["particles"] or 0) for x in samples),
        "max_trail_points": max((x["trail"] or 0) for x in play_samples),
        "climax_max": max((x["climax"] or 0) for x in play_samples),
        "timeScale_min": ts_min,
        "shake_max": max((x["shake"] or 0) for x in play_samples),
        "bumper_hits_max": max((x["bump"] or 0) for x in play_samples)
    }
    checks["fx_shots_saved"] = all(shots.values())
    checks["fx_round_completed"] = result_snap is not None
    checks["flashy_no_console_errors"] = len(bag.console_errors) == 0
    checks["flashy_no_page_errors"] = len(bag.page_errors) == 0
    checks["flashy_no_4xx_same_origin"] = len(bag.bad_responses) == 0
    checks["_flashy_samples"] = len(samples)
    ctx.close()
    return checks


def reduced_flow(browser, base, bag):
    checks = {}
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
    page = ctx.new_page()
    bag.attach(page)
    names = ["서연", "지민", "민수", "행선"]
    q = urllib.parse.urlencode({"seed": "ABC234", "p": "coffee", "n": "4", "names": "|".join(names)})
    page.goto(base + "neon-ladder.html?" + q, wait_until="load")
    page.wait_for_timeout(600)
    exp = page.evaluate("(nm) => window.__neonPinballDebug.compute('ABC234', 'coffee', 4, nm)", names)
    page.click("#playSeedBtn")
    t0 = time.time()
    max_particles = 0
    max_shake = 0.0
    reduced_flags = []
    landed_slot = -1
    res = None
    max_zoom = 0.0
    min_zoom = 9.0
    while time.time() - t0 < 16.0:
        s = snap(page)
        fx = s.get("fx") or {}
        if s["screen"] == "play" and fx:
            reduced_flags.append(bool(fx.get("reducedMotion")))
            max_particles = max(max_particles, fx.get("particles") or 0)
            max_shake = max(max_shake, fx.get("shake") or 0.0)
            z = (s.get("camera") or {}).get("zoom") or 0
            if z > 0:
                max_zoom = max(max_zoom, z)
                min_zoom = min(min_zoom, z)
            if s["landed"] and landed_slot < 0:
                landed_slot = s["landedSlot"]
        if s["screen"] == "result":
            res = s
            break
        page.wait_for_timeout(45)
    checks["reduced_flag_on"] = bool(reduced_flags) and all(reduced_flags)
    checks["reduced_no_shake"] = max_shake <= 0.01
    checks["reduced_particles_capped"] = max_particles <= 150
    checks["reduced_landed_winner_ok"] = (res is not None and landed_slot == exp["winner"])
    checks["reduced_result_shown"] = res is not None and res["result"]["mode"] == "complete"
    checks["reduced_zoom_still_works"] = max_zoom >= 1.2 and min_zoom <= 0.3
    checks["reduced_no_console_errors"] = len(bag.console_errors) == 0
    checks["reduced_no_page_errors"] = len(bag.page_errors) == 0
    checks["_reduced_metrics"] = {"samples": len(reduced_flags), "max_particles": max_particles, "max_shake": max_shake,
                                  "zoom_min": min_zoom, "zoom_max": max_zoom, "landed_slot": landed_slot, "winner": exp["winner"]}
    ctx.close()
    return checks


def static_checks():
    checks = {}
    html = file_text("playground/neon-ladder.html")
    m = re.search(r"<head>(.*?)</head>", html, re.S)
    head = m.group(1) if m else ""
    checks["static_head_adsense_once"] = head.count("pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3391503365418430") == 1
    checks["static_html_has_pinball_copy"] = ("네온 핀볼 드롭" in html and "네온 비트 사다리" not in html and "사다리 러시" not in html)
    checks["static_html_no_brand_copy"] = all(w not in html for w in ["마블 룰렛", "Marble Roulette", "lazygyu"])
    checks["static_privacy_footer_link"] = "href=\"../privacy.html\"" in html
    checks["static_ga4_shared_loader"] = "assets/playground-shared.js" in html
    hub = file_text("playground/index.html")
    checks["static_hub_meta_pinball"] = hub.count("네온 핀볼 드롭") >= 3 and "네온 비트 사다리" not in hub
    data = file_text("playground/assets/playground-home-data.js")
    checks["static_home_data_pinball"] = ("title: '네온 핀볼 드롭'" in data and "thumb-corner2-pinball.webp" in data
                                          and "moduleKey: 'neon_ladder'" in data and "href: 'neon-ladder.html'" in data)
    checks["static_pinball_thumb_exists"] = os.path.exists(os.path.join(REPO_ROOT, "playground/assets/brain-snap/thumb-corner2-pinball.webp"))
    checks["static_html_wide_world"] = ("WORLD_W = 800" in html and "WORLD_H = 2400" in html
                                         and "STAGE_TOP_Y" in html and "SLOT_TOP_Y = 2040" in html)
    checks["static_html_stage_copy_4kinds"] = all(x in html for x in ["분기 게이트", "범퍼 콤보 존", "부스터 레일", "페그 피라미드"])
    checks["static_html_cam_toggle_and_minimap"] = ('id="camToggleBtn"' in html and "MINIMAP" in html and "LED_BULBS" in html)
    checks["static_html_camera_copy"] = all(x in html for x in ["전체보기", "branchZoomFor", "overviewZoom", "cameraTargets"])
    checks["static_html_reduced_motion_guard"] = html.count("reducedMotion()") >= 6
    # 동결 파일: git HEAD와 바이트 동일 (로컬 작업트리 기준)
    rc, out = git_quiet(["diff", "--quiet", "HEAD", "--"] + FROZEN_FILES)
    st_rc, st_out = git_quiet(["status", "--porcelain", "--"] + FROZEN_FILES)
    checks["static_frozen_files_unchanged_vs_HEAD"] = (rc == 0 and st_out == "")
    checks["static_frozen_files_detail"] = FROZEN_FILES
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
    combined_text = "\n".join(bag.collect_bodies)
    return {
        "event_counts": names,
        "collect_http_statuses": statuses,
        "total_events": len(entries),
        "total_collect_requests": len(bag.batches),
        "game_start_params": [{"preset": e["props"].get("preset"), "players": e["props"].get("players"),
                               "seed": e["props"].get("seed"), "reroll": e["props"].get("reroll")} for e in entries if e.get("en") == "game_start"],
        "game_finish_params": [{"preset": e["props"].get("preset"), "players": e["props"].get("players"),
                                "winner_slot": e["props"].get("winner_slot"), "hits": e["props"].get("hits"),
                                "tickets": e["props"].get("tickets"), "duration_ms": e["props"].get("duration_ms")} for e in entries if e.get("en") == "game_finish"],
        "module_enter_params": [{"module": e["props"].get("module"), "source": e["props"].get("source")} for e in entries if e.get("en") == "module_enter"],
        "ticket_earn_reasons": [e["props"].get("reason") for e in entries if e.get("en") == "ticket_earn"],
        "ticket_spend_reasons": [e["props"].get("reason") for e in entries if e.get("en") == "ticket_spend"],
        "reward_ad_intent_params": [{"ad_mode": e["props"].get("ad_mode"), "purpose": e["props"].get("purpose")} for e in entries if e.get("en") == "reward_ad_intent"],
        "share_params": [{"method": e["props"].get("method"), "content": e["props"].get("content")} for e in entries if e.get("en") == "share"],
        "card_download_count": len([e for e in entries if e.get("en") == "card_download"]),
        "names_leaked_to_ga4": any(nm in combined_text for nm in TEST_NAMES),
        "collect_204": (statuses.get("204", 0) > 0 and all(k in ("200", "204", "none") for k in statuses.keys())
                        and statuses.get("none", 0) <= 1),
        "bad_responses": bag.bad_responses[:5],
    }


def main():
    srv = None
    base = BASE_URL or f"http://127.0.0.1:{PORT}/playground/"
    origin_host = urllib.parse.urlparse(base).hostname
    if not BASE_URL:
        srv = serve()
    result = {"tag": TAG, "base_url": base, "started_at": time.strftime("%Y-%m-%d %H:%M:%S"),
              "checks": {}, "events": {}, "screenshots": [], "downloads": [], "console_errors": [], "page_errors": []}

    schecks = static_checks()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        dbag = Bag(origin_host)
        dchecks = desktop_flow(browser, base, dbag)
        sb = Bag(origin_host)
        schecks2 = seedlink_flow(browser, base, sb)
        mbag = Bag(origin_host)
        mchecks = mobile_flow(browser, base, mbag)
        fbag = Bag(origin_host)
        fchecks = flashy_flow(browser, base, fbag)
        rbag = Bag(origin_host)
        rchecks = reduced_flow(browser, base, rbag)
        browser.close()

    all_checks = {}
    all_checks.update(schecks)
    all_checks.update(dchecks)
    all_checks.update(schecks2)
    all_checks.update(mchecks)
    all_checks.update(fchecks)
    all_checks.update(rchecks)
    failed = [k for k, v in all_checks.items() if not k.startswith("_") and v is False]
    result["checks"] = all_checks
    result["failed_checks"] = failed
    result["all_passed"] = len(failed) == 0
    ev_all = []
    combined_counts = {}
    for src_bag in (dbag, sb, mbag, fbag, rbag):
        ev = summarize_events(src_bag)
        ev_all.append(ev)
        for k, v in ev["event_counts"].items():
            combined_counts[k] = combined_counts.get(k, 0) + v
    required = ["hub_view", "module_enter", "game_start", "pinball_peg_hit", "game_finish", "card_download",
                "share", "ticket_earn", "ticket_spend", "reward_ad_intent", "pinball_reroll", "pinball_skin_unlock", "pinball_seed_view"]
    result["events"] = {
        "desktop": ev_all[0],
        "seedlink": ev_all[1],
        "mobile": ev_all[2],
        "flashy": ev_all[3],
        "reduced": ev_all[4],
        "combined_event_counts": combined_counts,
        "required_events_present": {n: combined_counts.get(n, 0) > 0 for n in required},
        "collect_204_all": all(e["collect_204"] for e in ev_all),
        "names_leaked_to_ga4": any(e["names_leaked_to_ga4"] for e in ev_all),
    }
    result["screenshots"] = sorted(set(dbag.screenshots + sb.screenshots + mbag.screenshots + fbag.screenshots + rbag.screenshots))
    result["downloads"] = dbag.downloads + sb.downloads + mbag.downloads + fbag.downloads + rbag.downloads
    result["console_errors"] = dbag.console_errors + sb.console_errors + mbag.console_errors + fbag.console_errors + rbag.console_errors
    result["page_errors"] = dbag.page_errors + sb.page_errors + mbag.page_errors + fbag.page_errors + rbag.page_errors
    result["bad_responses"] = dbag.bad_responses + sb.bad_responses + mbag.bad_responses + fbag.bad_responses + rbag.bad_responses
    result["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({
        "tag": TAG, "base_url": base, "all_passed": result["all_passed"], "failed_checks": failed,
        "total_checks": len([k for k in all_checks if not k.startswith("_")]),
        "event_counts": combined_counts,
        "collect_204": result["events"]["collect_204_all"],
        "required_events_present": result["events"]["required_events_present"],
        "names_leaked_to_ga4": result["events"]["names_leaked_to_ga4"],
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
