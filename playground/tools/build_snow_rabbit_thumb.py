#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 LIVE 카드 썸네일 — 「보기왕 눈토끼 잡기」 640×480 WebP (2026-12-30)

· Day8 아케이드 4번째 LIVE 카드 대표 이미지
· HTML/CSS 합성 → Chromium 스크린샷 → WebP (외부 이미지 0 · 자체 CSS 그래픽)
· 출력: playground/assets/home/thumb-snow-rabbit.webp

실행:
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 build_snow_rabbit_thumb.py
"""
import io
import os

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO_ROOT, "playground", "assets", "home", "thumb-snow-rabbit.webp")

HTML = """<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;background:#0a1c3a}
.t{position:relative;width:640px;height:480px;overflow:hidden;
  background:
    radial-gradient(300px 240px at 92% 10%,rgba(125,211,252,.34),transparent 70%),
    radial-gradient(300px 240px at 6% 94%,rgba(253,224,71,.16),transparent 70%),
    linear-gradient(180deg,#08213f 0%,#0e2d55 50%,#120b2c 100%);
  font-family:"Noto Sans CJK KR","Noto Sans KR","Noto Color Emoji",sans-serif;color:#fff}
.title{position:absolute;left:20px;top:18px;width:312px}
.title .k{display:inline-block;padding:4px 11px;border-radius:999px;background:rgba(8,32,58,.82);border:1px solid rgba(125,211,252,.6);font-size:13.5px;font-weight:900;color:#bae6fd}
.title h1{margin:8px 0 0;font-size:38px;line-height:1.04;font-weight:900;letter-spacing:-.035em;
  background:linear-gradient(120deg,#e0f2fe,#7dd3fc 40%,#fde047 66%,#93c5fd);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 3px 0 rgba(0,0,0,.4))}
.title p{margin:7px 0 0;font-size:15.5px;font-weight:900;color:#e0f2fe;line-height:1.35}
.title .bar{display:inline-block;margin-top:9px;padding:4px 10px;border-radius:10px;font-size:12.5px;font-weight:900;
  background:linear-gradient(90deg,rgba(125,211,252,.28),rgba(253,224,71,.24));border:1px solid #7dd3fc;color:#fff}
.chips{position:absolute;left:20px;bottom:18px;width:312px;display:flex;flex-wrap:wrap;gap:6px}
.chip{display:inline-flex;padding:4px 10px;border-radius:999px;font-size:12.5px;font-weight:900;background:rgba(8,26,48,.82);border:1px solid rgba(253,224,71,.55);color:#fef08a}
.chip.bl{border-color:rgba(125,211,252,.7);color:#bae6fd}
.chip.gn{border-color:rgba(52,211,153,.7);color:#bbf7d0}
.stage{position:absolute;right:18px;top:20px;width:292px;height:410px;border-radius:22px;overflow:hidden;border:2px solid rgba(125,211,252,.55);
  background:
    radial-gradient(circle at 14% 20%,rgba(255,255,255,.9) 0 2px,transparent 3px),
    radial-gradient(circle at 34% 46%,rgba(255,255,255,.6) 0 1.5px,transparent 2.5px),
    radial-gradient(circle at 56% 14%,rgba(255,255,255,.75) 0 2px,transparent 3px),
    radial-gradient(circle at 76% 36%,rgba(255,255,255,.6) 0 1.5px,transparent 2.5px),
    radial-gradient(circle at 90% 22%,rgba(255,255,255,.8) 0 2px,transparent 3px),
    linear-gradient(180deg,#0f3f73 0%,#2a7ab8 42%,#8fd0f0 72%,#eaf8ff 100%);
  box-shadow:0 14px 34px rgba(0,0,0,.5),inset 0 10px 30px rgba(0,0,0,.3);padding:46px 10px 10px}
.hud{position:absolute;left:10px;right:10px;top:10px;display:flex;gap:5px;z-index:3}
.hud span{padding:3px 8px;border-radius:999px;background:rgba(8,26,56,.82);border:1px solid rgba(125,211,252,.5);font-size:10.5px;font-weight:900;white-space:nowrap}
.hud .sc{color:#fde047}.hud .cb{color:#fdba74}.hud .tm{color:#bae6fd}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;height:100%}
.hole{position:relative;border-radius:16px;background:linear-gradient(#bfe3ff,#fff);overflow:hidden;box-shadow:inset 0 -6px 10px rgba(23,74,124,.18),0 3px 8px rgba(0,0,0,.2)}
.hole::after{content:'⛄';position:absolute;bottom:2px;left:50%;transform:translateX(-50%);font-size:20px;opacity:.5}
.hole .pop{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:42px;line-height:1;transform:translateY(70%);filter:drop-shadow(0 3px 4px rgba(0,0,0,.25))}
.hole.up .pop{transform:translateY(-8%)}
.hole.gold{background:linear-gradient(#ffe082,#fff8e1)}
.hole.gold.up{box-shadow:inset 0 0 0 3px rgba(251,191,36,.9),0 0 12px rgba(251,191,36,.6)}
.hole.hit{background:#c8f7c5}
.hole.bad{background:#ffc9c9}
.pop-txt{position:absolute;left:46%;top:32%;z-index:4;font-size:16px;font-weight:900;color:#fde047;text-shadow:0 1px 4px rgba(0,0,0,.5)}
.label{position:absolute;right:14px;bottom:14px;padding:5px 12px;border-radius:999px;background:rgba(8,6,24,.84);border:1px solid rgba(255,255,255,.3);font-size:13px;font-weight:900;z-index:5}
</style></head><body>
<div class="t">
  <div class="title">
    <span class="k">🕹️ 아케이드 · LIVE</span>
    <h1>보기왕<br>눈토끼 잡기</h1>
    <p>눈구멍에서 튀어나오는<br>눈토끼를 빠르게 탭!</p>
    <div class="bar">🐰 3×3 눈구멍 · 5연속 ×2 · 10연속 ×3</div>
  </div>
  <div class="chips">
    <span class="chip">🐰 +10 · 🐇 +30 · 🧊 −15</span>
    <span class="chip bl">30초 3단계 가속</span>
    <span class="chip gn">등급 4단계 · 결과 카드 PNG</span>
  </div>
  <div class="stage">
    <div class="hud"><span class="tm">⏱ 18.4초</span><span class="sc">점수 230</span><span class="cb">콤보 ×2 (6연속)</span></div>
    <div class="grid">
      <div class="hole"></div>
      <div class="hole gold up"><div class="pop">🐇</div></div>
      <div class="hole"></div>
      <div class="hole up"><div class="pop">🐰</div></div>
      <div class="hole bad up"><div class="pop">🧊</div></div>
      <div class="hole"></div>
      <div class="hole"></div>
      <div class="hole up"><div class="pop">🐰</div></div>
      <div class="hole hit up"><div class="pop">🐰</div></div>
    </div>
    <div class="pop-txt">+20</div>
    <div class="label">🐰 보기왕 눈토끼 잡기</div>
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
    print(f"thumb-snow-rabbit.webp: {im.size[0]}x{im.size[1]} {os.path.getsize(OUT)}B")


if __name__ == "__main__":
    main()
