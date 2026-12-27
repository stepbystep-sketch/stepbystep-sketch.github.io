#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 LIVE 카드 썸네일 — 「보기왕 스윙 순서 기억」 640×480 WebP (2026-12-27)

· Day5 두뇌·이미지 2번째 LIVE 카드 대표 이미지
· 게임 페이지(swing-memory.html)의 자체 Canvas 보기왕 스윙 4포즈(tilePreviewDataURL)를 그대로 사용 →
  HTML/CSS 합성 → Chromium 스크린샷 → WebP (외부 이미지 0)
· 출력: playground/assets/home/thumb-swing-memory.webp

실행:
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 build_swing_memory_thumb.py
"""
import functools
import http.server
import io
import os
import socketserver
import threading

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO_ROOT, "playground", "assets", "home", "thumb-swing-memory.webp")
PORT = 8821

HTML = """<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;background:#120c30}
.t{position:relative;width:640px;height:480px;overflow:hidden;
  background:
    radial-gradient(280px 220px at 90% 16%,rgba(59,130,246,.34),transparent 70%),
    radial-gradient(260px 200px at 96% 86%,rgba(16,185,129,.24),transparent 70%),
    radial-gradient(260px 220px at 8% 92%,rgba(239,68,68,.24),transparent 70%),
    radial-gradient(240px 200px at 6% 8%,rgba(245,158,11,.18),transparent 70%),
    linear-gradient(180deg,#0b1038 0%,#1d1240 52%,#100a2c 100%);
  font-family:"Noto Sans CJK KR","Noto Sans KR","Noto Color Emoji",sans-serif;color:#fff}
.title{position:absolute;left:20px;top:16px;width:236px}
.title .k{display:inline-block;padding:4px 11px;border-radius:999px;background:rgba(12,8,36,.8);border:1px solid rgba(96,165,250,.6);font-size:14px;font-weight:900;color:#bfdbfe}
.title h1{margin:8px 0 0;font-size:39px;line-height:1.06;font-weight:900;letter-spacing:-.035em;
  background:linear-gradient(120deg,#60a5fa,#fbbf24 42%,#f87171 68%,#34d399);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 3px 0 rgba(0,0,0,.4))}
.title p{margin:6px 0 0;font-size:15.5px;font-weight:900;color:#dbeafe;line-height:1.35}
.title .rev{display:inline-block;margin-top:9px;padding:4px 10px;border-radius:10px;font-size:13px;font-weight:900;
  background:linear-gradient(90deg,rgba(168,85,247,.42),rgba(239,68,68,.42));border:1px solid #f472b6;color:#fff}
.title .steps{margin-top:9px;font-size:12.5px;font-weight:800;color:#bdb6dc;line-height:1.5}
.grid{position:absolute;left:270px;top:26px;width:352px;height:352px;display:grid;grid-template-columns:repeat(2,1fr);grid-template-rows:repeat(2,1fr);gap:8px}
.tile{position:relative;border-radius:18px;overflow:hidden;border:2px solid rgba(255,255,255,.16);background:#140e34;
  box-shadow:0 8px 18px rgba(0,0,0,.45)}
.tile img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.tile .b{position:absolute;left:50%;bottom:7px;transform:translateX(-50%);padding:2px 9px;border-radius:999px;
  background:rgba(8,6,24,.8);border:1px solid var(--tc);font-size:12.5px;font-weight:900;white-space:nowrap}
.tile.lit{border-color:var(--tc);box-shadow:0 0 0 4px var(--tc),0 0 26px var(--tc)}
.tile.lit img{filter:brightness(1.25) saturate(1.15)}
.tile.lit .b{background:var(--tc);border-color:#fff;color:#0b0824}
.t0{--tc:#3B82F6}.t1{--tc:#F59E0B}.t2{--tc:#EF4444}.t3{--tc:#10B981}
.chips{position:absolute;left:20px;bottom:18px;width:236px;display:flex;flex-wrap:wrap;gap:6px}
.chip{display:inline-flex;padding:4px 10px;border-radius:999px;font-size:12.5px;font-weight:900;background:rgba(12,8,36,.82);border:1px solid rgba(253,224,71,.55);color:#fef08a}
.chip.cy{border-color:rgba(103,232,249,.6);color:#a5f3fc}
.chip.gn{border-color:rgba(52,211,153,.7);color:#bbf7d0}
.label{position:absolute;right:16px;bottom:18px;padding:6px 13px;border-radius:999px;background:rgba(10,6,30,.84);border:1px solid rgba(255,255,255,.3);font-size:14px;font-weight:900}
</style></head><body>
<div class="t">
  <div class="title">
    <span class="k">🧠 두뇌·이미지 · LIVE</span>
    <h1>보기왕<br>스윙 순서<br>기억</h1>
    <p>보여준 스윙 순서를 그대로 눌러라!</p>
    <div class="rev">🔄 5R부터 역순 라운드</div>
    <div class="steps">1R 3스텝 · 650ms → 매 라운드 +1스텝 · −45ms</div>
  </div>
  <div class="grid">
    <div class="tile t0 lit"><img src="{IMG0}"><span class="b">백스윙</span></div>
    <div class="tile t1"><img src="{IMG1}"><span class="b">다운스윙</span></div>
    <div class="tile t2"><img src="{IMG2}"><span class="b">임팩트</span></div>
    <div class="tile t3"><img src="{IMG3}"><span class="b">피니시</span></div>
  </div>
  <div class="chips">
    <span class="chip cy">2×2 이미지 직접 탭</span>
    <span class="chip">동일 타일 3연속 금지</span>
    <span class="chip gn">등급 5단계 · 결과 카드 PNG</span>
  </div>
  <div class="label">⛳ 보기왕 스윙 순서 기억</div>
</div>
</body></html>"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    socketserver.TCPServer.allow_reuse_address = True
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), functools.partial(Quiet, directory=REPO_ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            gp = browser.new_page(viewport={"width": 375, "height": 812})
            gp.goto(f"http://127.0.0.1:{PORT}/playground/swing-memory.html", wait_until="load")
            gp.wait_for_timeout(500)
            imgs = [gp.evaluate(f"window.__swingMemoryDebug.tilePreviewDataURL({i}, 360, 360)") for i in range(4)]
            gp.close()

            page = browser.new_page(viewport={"width": 640, "height": 480}, device_scale_factor=1)
            html = HTML.replace("{IMG0}", imgs[0]).replace("{IMG1}", imgs[1]).replace("{IMG2}", imgs[2]).replace("{IMG3}", imgs[3])
            page.set_content(html, wait_until="load")
            page.wait_for_timeout(250)
            png = page.screenshot(type="png", clip={"x": 0, "y": 0, "width": 640, "height": 480})
            browser.close()
    finally:
        srv.shutdown()
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im.save(OUT, "WEBP", quality=84, method=6)
    print(f"thumb-swing-memory.webp: {im.size[0]}x{im.size[1]} {os.path.getsize(OUT)}B")


if __name__ == "__main__":
    main()
