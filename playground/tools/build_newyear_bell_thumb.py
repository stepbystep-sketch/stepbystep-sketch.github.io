#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 LIVE 카드 썸네일 — 「보기왕 새해 종 치기」 640×480 WebP (2026-12-31)

· Day9 박자·반응 4번째 LIVE 카드 대표 이미지
· HTML/CSS 합성 → Chromium 스크린샷 → WebP (외부 이미지 0 · 자체 CSS 그래픽)
· 출력: playground/assets/home/thumb-newyear-bell.webp

실행:
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 build_newyear_bell_thumb.py
"""
import io
import os

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO_ROOT, "playground", "assets", "home", "thumb-newyear-bell.webp")

HTML = """<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;background:#120b2c}
.t{position:relative;width:640px;height:480px;overflow:hidden;
  background:
    radial-gradient(300px 240px at 92% 10%,rgba(255,213,79,.34),transparent 70%),
    radial-gradient(300px 240px at 6% 94%,rgba(249,168,212,.18),transparent 70%),
    linear-gradient(180deg,#1b1440 0%,#2b1a5e 50%,#0d0a2a 100%);
  font-family:"Noto Sans CJK KR","Noto Sans KR","Noto Color Emoji",sans-serif;color:#fff}
.title{position:absolute;left:20px;top:18px;width:312px}
.title .k{display:inline-block;padding:4px 11px;border-radius:999px;background:rgba(27,20,64,.85);border:1px solid rgba(255,213,79,.6);font-size:13.5px;font-weight:900;color:#ffe082}
.title h1{margin:8px 0 0;font-size:38px;line-height:1.04;font-weight:900;letter-spacing:-.035em;
  background:linear-gradient(120deg,#fff3c4,#ffe082 40%,#ffb300 66%,#f9a8d4);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 3px 0 rgba(0,0,0,.4))}
.title p{margin:7px 0 0;font-size:15.5px;font-weight:900;color:#fff3c4;line-height:1.35}
.title .bar{display:inline-block;margin-top:9px;padding:4px 10px;border-radius:10px;font-size:12.5px;font-weight:900;
  background:linear-gradient(90deg,rgba(255,213,79,.28),rgba(249,168,212,.24));border:1px solid #ffd54f;color:#fff}
.chips{position:absolute;left:20px;bottom:18px;width:312px;display:flex;flex-wrap:wrap;gap:6px}
.chip{display:inline-flex;padding:4px 10px;border-radius:999px;font-size:12.5px;font-weight:900;background:rgba(20,12,46,.85);border:1px solid rgba(255,213,79,.55);color:#ffe082}
.chip.bl{border-color:rgba(125,211,252,.7);color:#bae6fd}
.chip.gn{border-color:rgba(52,211,153,.7);color:#bbf7d0}
.stage{position:absolute;right:18px;top:20px;width:292px;height:410px;border-radius:22px;overflow:hidden;border:2px solid rgba(255,213,79,.55);
  background:
    radial-gradient(circle at 14% 14%,rgba(255,255,255,.85) 0 2px,transparent 3px),
    radial-gradient(circle at 34% 26%,rgba(255,255,255,.55) 0 1.5px,transparent 2.5px),
    radial-gradient(circle at 56% 10%,rgba(255,255,255,.7) 0 2px,transparent 3px),
    radial-gradient(circle at 76% 22%,rgba(255,255,255,.55) 0 1.5px,transparent 2.5px),
    radial-gradient(circle at 90% 16%,rgba(255,255,255,.75) 0 2px,transparent 3px),
    linear-gradient(180deg,#1b1440 0%,#2b1a5e 52%,#141033 100%);
  box-shadow:0 14px 34px rgba(0,0,0,.5),inset 0 10px 30px rgba(0,0,0,.3);padding:56px 12px 12px}
.hud{position:absolute;left:10px;right:10px;top:10px;display:flex;gap:5px;z-index:3}
.hud span{padding:3px 8px;border-radius:999px;background:rgba(14,10,40,.85);border:1px solid rgba(255,213,79,.5);font-size:10.5px;font-weight:900;white-space:nowrap}
.hud .sc{color:#fde047}.hud .cb{color:#fdba74}.hud .tm{color:#bae6fd}
.bell{font-size:98px;line-height:1;text-align:center;margin:4px 0 12px;filter:drop-shadow(0 8px 14px rgba(255,179,0,.4))}
.track{position:relative;height:76px;border-radius:16px;background:rgba(255,255,255,.14);border:1px solid rgba(255,213,79,.5);overflow:hidden}
.zone{position:absolute;top:0;bottom:0;left:61%;width:22%;background:linear-gradient(#ffe082,#ffb300);opacity:.92;border-radius:6px}
.perfect{position:absolute;top:0;bottom:0;left:64.7%;width:7.3%;background:#fff3c4;opacity:.95}
.marker{position:absolute;top:0;bottom:0;left:68.5%;width:10px;margin-left:-5px;background:#ff5252;border-radius:5px;box-shadow:0 0 12px #ff5252}
.key{display:flex;justify-content:space-between;margin-top:8px;font-size:10.5px;font-weight:800;color:#cfd4ea}
.msg{margin-top:14px;text-align:center;font-size:21px;font-weight:900;color:#fde047;text-shadow:0 0 16px rgba(253,224,71,.6)}
.pop{position:absolute;left:58%;top:202px;font-size:22px;font-weight:900;color:#fde047;text-shadow:0 2px 6px rgba(0,0,0,.5);z-index:5}
.label{position:absolute;right:14px;bottom:14px;padding:5px 12px;border-radius:999px;background:rgba(10,6,26,.86);border:1px solid rgba(255,255,255,.3);font-size:13px;font-weight:900;z-index:5}
</style></head><body>
<div class="t">
  <div class="title">
    <span class="k">🥁 박자·반응 · LIVE</span>
    <h1>보기왕<br>새해 종 치기</h1>
    <p>빨간 바늘이 황금 구간에<br>들어오면 종을 쳐라!</p>
    <div class="bar">🔔 퍼펙트 +30 · 황금 구간 +15 · 5연속 ×2</div>
  </div>
  <div class="chips">
    <span class="chip">30초 타이밍 대결</span>
    <span class="chip bl">3단계 가속 · 22%→16%→12%</span>
    <span class="chip gn">등급 4단계 · 결과 카드 PNG</span>
  </div>
  <div class="stage">
    <div class="hud"><span class="tm">⏱ 18.4초</span><span class="sc">점수 230</span><span class="cb">콤보 ×2 (6연속)</span></div>
    <div class="bell">🔔</div>
    <div class="track">
      <div class="zone"></div>
      <div class="perfect"></div>
      <div class="marker"></div>
    </div>
    <div class="key"><span>🎯 한가운데 퍼펙트 +30</span><span>🔔 황금 구간 +15</span></div>
    <div class="msg">🎯 퍼펙트! 댕~</div>
    <div class="pop">+60</div>
    <div class="label">🔔 보기왕 새해 종 치기</div>
  </div>
</div>
</body></html>"""


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 640, "height": 480}, device_scale_factor=1)
        page.set_content(HTML, wait_until="load")
        page.wait_for_timeout(300)
        png = page.screenshot(type="png", clip={"x": 0, "y": 0, "width": 640, "height": 480})
        browser.close()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im.save(OUT, "WEBP", quality=84, method=6)
    print(f"thumb-newyear-bell.webp: {im.size[0]}x{im.size[1]} {os.path.getsize(OUT)}B")


if __name__ == "__main__":
    main()
