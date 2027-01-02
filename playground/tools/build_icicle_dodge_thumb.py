#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 LIVE 카드 썸네일 — 「보기왕 고드름 피하기」 640×480 WebP (2027-01-02)

· Day11 아케이드 5번째 LIVE 카드 대표 이미지
· HTML/CSS 합성 → Chromium 스크린샷 → WebP (외부 이미지 0 · 자체 CSS 그래픽)
· 출력: playground/assets/home/thumb-icicle-dodge.webp

실행:
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 build_icicle_dodge_thumb.py
"""
import io
import os

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO_ROOT, "playground", "assets", "home", "thumb-icicle-dodge.webp")

HTML = """<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;background:#061a33}
.t{position:relative;width:640px;height:480px;overflow:hidden;
  background:
    radial-gradient(300px 240px at 92% 10%,rgba(125,211,252,.4),transparent 70%),
    radial-gradient(300px 240px at 6% 94%,rgba(253,224,71,.18),transparent 70%),
    linear-gradient(180deg,#08203f 0%,#124a80 55%,#0a1c33 100%);
  font-family:"Noto Sans CJK KR","Noto Sans KR","Noto Color Emoji",sans-serif;color:#fff}
.title{position:absolute;left:20px;top:18px;width:300px}
.title .k{display:inline-block;padding:4px 11px;border-radius:999px;background:rgba(8,30,58,.85);border:1px solid rgba(125,211,252,.65);font-size:13.5px;font-weight:900;color:#bae6fd}
.title h1{margin:8px 0 0;font-size:40px;line-height:1.04;font-weight:900;letter-spacing:-.035em;
  background:linear-gradient(120deg,#7dd3fc,#e0f2fe 40%,#fde047 70%,#93c5fd);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 3px 0 rgba(0,0,0,.4))}
.title p{margin:7px 0 0;font-size:15.5px;font-weight:900;color:#e0f2fe;line-height:1.35}
.title .bar{display:inline-block;margin-top:9px;padding:4px 10px;border-radius:10px;font-size:12.5px;font-weight:900;
  background:linear-gradient(90deg,rgba(125,211,252,.28),rgba(253,224,71,.2));border:1px solid #7dd3fc;color:#fff}
.chips{position:absolute;left:20px;bottom:18px;width:300px;display:flex;flex-wrap:wrap;gap:6px}
.chip{display:inline-flex;padding:4px 10px;border-radius:999px;font-size:12.5px;font-weight:900;background:rgba(6,26,51,.85);border:1px solid rgba(125,211,252,.55);color:#bae6fd}
.chip.yl{border-color:rgba(253,224,71,.7);color:#fde68a}
.chip.gn{border-color:rgba(52,211,153,.7);color:#bbf7d0}
.stage{position:absolute;right:18px;top:20px;width:292px;height:440px;border-radius:22px;overflow:hidden;border:2px solid rgba(125,211,252,.55);
  background:linear-gradient(#bfe6ff,#eef9ff 70%,#fff);
  box-shadow:0 14px 34px rgba(0,0,0,.5)}
.stage:before{content:"";position:absolute;left:0;right:0;top:0;height:34px;background:linear-gradient(#7fc4ee,#dff3ff);border-bottom:4px solid #fff}
.hud{position:absolute;left:8px;right:8px;top:46px;display:flex;gap:5px;z-index:4}
.hud span{padding:3px 8px;border-radius:999px;background:rgba(8,30,58,.88);border:1px solid rgba(125,211,252,.55);font-size:10.5px;font-weight:900;color:#fff;white-space:nowrap}
.hud .tm{color:#bae6fd}.hud .sc{color:#fde047}.hud .hr{color:#ff8fa3}
.ground{position:absolute;left:0;right:0;bottom:0;height:54px;background:#fff;border-top:3px solid #cfeaff}
.player{position:absolute;bottom:42px;left:146px;width:64px;height:64px;margin-left:-32px;font-size:52px;line-height:64px;text-align:center;filter:drop-shadow(0 4px 4px rgba(0,0,0,.28));z-index:3}
.ic{position:absolute;width:0;height:0;border-left:13px solid transparent;border-right:13px solid transparent;border-top:58px solid #8fd3f7;filter:drop-shadow(0 2px 2px rgba(105,183,221,.9));transform:translateX(-50%);z-index:2}
.ic.far{top:92px}.ic.mid{top:176px}.ic.near{top:300px}
.fl{position:absolute;font-size:34px;line-height:1;transform:translateX(-50%);z-index:2}
.gd{position:absolute;font-size:38px;line-height:1;transform:translateX(-50%);z-index:2;filter:drop-shadow(0 0 8px gold)}
.pop{position:absolute;left:150px;top:286px;font-size:15px;font-weight:900;color:#b45309;text-shadow:0 1px #fff;z-index:4}
.pop2{position:absolute;left:70px;top:236px;font-size:15px;font-weight:900;color:#0873b8;text-shadow:0 1px #fff;z-index:4}
</style></head><body>
<div class="t">
  <div class="title">
    <span class="k">🧊 아케이드 · LIVE</span>
    <h1>보기왕<br>고드름 피하기</h1>
    <p>30초 동안 드래그로<br>고드름을 피하고 눈송이를 모아!</p>
    <div class="bar">🧊 통과 +15 · 아슬 +25 · ❤️ 3개</div>
  </div>
  <div class="chips">
    <span class="chip">드래그로 피하기</span>
    <span class="chip yl">황금 눈송이 ✨ +40</span>
    <span class="chip gn">3단계 가속 · 결과 카드 PNG</span>
  </div>
  <div class="stage">
    <div class="hud"><span class="tm">⏱ 18.4초</span><span class="sc">점수 415</span><span class="hr">❤️❤️🖤</span></div>
    <div class="ic far" style="left:60px"></div>
    <div class="ic mid" style="left:232px"></div>
    <div class="ic near" style="left:92px"></div>
    <div class="ic near" style="left:206px"></div>
    <div class="fl" style="left:150px;top:120px">❄️</div>
    <div class="gd" style="left:250px;top:236px">✨</div>
    <div class="fl" style="left:230px;top:64px">❄️</div>
    <div class="pop">아슬! +25</div>
    <div class="pop2">+15</div>
    <div class="ground"></div>
    <div class="player">⛄</div>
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
    print(f"thumb-icicle-dodge.webp: {im.size[0]}x{im.size[1]} {os.path.getsize(OUT)}B")


if __name__ == "__main__":
    main()
