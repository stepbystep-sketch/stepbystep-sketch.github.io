#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 LIVE 카드 썸네일 — 「군고구마 vs 찐감자 1:1 배구」 640×480 WebP (2026-12-25)

· 기존 COMING SOON 썸네일을 LIVE 카드용 대표 이미지로 교체
· 자체 제작 HTML/CSS + Noto Color Emoji → Chromium 스크린샷 → WebP (외부 이미지 0)
· 출력: playground/assets/home/thumb-sweetpotato-volley.webp

실행:
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 build_sweetpotato_volley_thumb.py
"""
import io
import os

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO_ROOT, "playground", "assets", "home", "thumb-sweetpotato-volley.webp")

HTML = """<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;background:#0b1038}
.t{position:relative;width:640px;height:480px;overflow:hidden;
  background:radial-gradient(360px 260px at 14% 22%,rgba(253,224,71,.20),transparent 70%),
             radial-gradient(360px 260px at 88% 16%,rgba(103,232,249,.20),transparent 70%),
             linear-gradient(180deg,#0a1236 0%,#1a1650 55%,#2c1a54 100%);
  font-family:"Noto Sans CJK KR","Noto Sans KR","Noto Color Emoji",sans-serif;color:#fff}
.floor{position:absolute;left:0;right:0;bottom:0;height:96px;background:linear-gradient(180deg,#4a2f26,#1e1220);border-top:3px solid rgba(103,232,249,.6)}
.floor:after{content:"";position:absolute;left:0;right:0;top:13px;height:2px;background:rgba(244,114,182,.5)}
.snow{position:absolute;inset:0;opacity:.75}
.snow i{position:absolute;width:5px;height:5px;border-radius:50%;background:rgba(255,255,255,.8)}
.net{position:absolute;left:316px;top:156px;width:8px;height:228px;
  background:repeating-linear-gradient(0deg,rgba(226,232,240,.7) 0 1px,transparent 1px 11px),repeating-linear-gradient(90deg,rgba(226,232,240,.7) 0 1px,transparent 1px 4px);
  border-left:3px solid #a78bfa;border-right:3px solid #a78bfa}
.net:before{content:"";position:absolute;left:-7px;top:-9px;width:22px;height:10px;border-radius:6px;background:#67e8f9;box-shadow:0 0 16px rgba(103,232,249,.9)}
/* 군고구마 P1 */
.p1{position:absolute;left:74px;bottom:84px;width:110px;height:104px}
.p1 .body{position:absolute;left:4px;top:8px;width:102px;height:94px;border-radius:52% 48% 50% 50%;
  background:linear-gradient(135deg,#a56fd6 0%,#6d3f8e 55%,#472761 100%);box-shadow:0 10px 22px rgba(0,0,0,.45)}
.p1 .flesh{position:absolute;left:18px;top:54px;width:74px;height:22px;border-radius:50%;background:#ffd24d;transform:rotate(-5deg)}
.p1 .flesh:after{content:"";position:absolute;left:12px;top:5px;width:50px;height:11px;border-radius:50%;background:rgba(255,170,60,.6)}
.p1 .eyes{position:absolute;left:26px;top:30px;width:58px;display:flex;justify-content:space-between}
.p1 .eyes b{width:16px;height:18px;border-radius:50%;background:#fff;display:block;position:relative}
.p1 .eyes b:after{content:"";position:absolute;left:5px;top:5px;width:7px;height:7px;border-radius:50%;background:#1f1233}
.p1 .cheek{position:absolute;left:14px;top:52px;width:14px;height:7px;border-radius:50%;background:rgba(244,114,182,.65)}
.p1 .cheek.r{left:82px}
.p1 .steam{position:absolute;font-size:18px;top:-22px;left:34px;opacity:.85;letter-spacing:2px}
/* 찐감자 P2 */
.p2{position:absolute;left:444px;bottom:84px;width:110px;height:104px}
.p2 .body{position:absolute;left:4px;top:10px;width:100px;height:90px;border-radius:50% 50% 46% 46%;
  background:linear-gradient(135deg,#f0c987 0%,#d6a05a 55%,#9b6a33 100%);box-shadow:0 10px 22px rgba(0,0,0,.45)}
.p2 .butter{position:absolute;left:36px;top:-4px;width:46px;height:28px;border-radius:7px;background:#ffe066;transform:rotate(-10deg);box-shadow:inset 0 -5px 0 rgba(0,0,0,.12)}
.p2 .butter:after{content:"";position:absolute;left:6px;top:5px;width:16px;height:6px;border-radius:4px;background:rgba(255,255,255,.6)}
.p2 .eyes{position:absolute;left:24px;top:34px;width:58px;display:flex;justify-content:space-between}
.p2 .eyes b{width:16px;height:18px;border-radius:50%;background:#fff;display:block;position:relative}
.p2 .eyes b:after{content:"";position:absolute;left:5px;top:5px;width:7px;height:7px;border-radius:50%;background:#1f1233}
.p2 .eyes b:before{content:"";position:absolute;left:8px;top:8px;width:4px;height:4px;border-radius:50%;background:#fde047}
.p2 .cheek{position:absolute;left:14px;top:56px;width:14px;height:7px;border-radius:50%;background:rgba(244,114,182,.6)}
.p2 .cheek.r{left:82px}
.p2 .spots{position:absolute;left:70px;top:64px;width:8px;height:8px;border-radius:50%;background:rgba(120,70,20,.55)}
/* 뜨거운 군밤 공 */
.ball{position:absolute;left:332px;top:104px;width:52px;height:52px;border-radius:50%;
  background:radial-gradient(circle at 34% 30%,#ffe08a,#f97316 55%,#7c2d12 100%);
  box-shadow:0 0 26px rgba(251,146,60,.95),0 0 60px rgba(251,100,40,.55)}
.ball:after{content:"";position:absolute;left:12px;top:24px;width:28px;height:4px;border-radius:2px;background:rgba(255,230,120,.95);transform:rotate(-14deg);box-shadow:8px 8px 0 -1px rgba(255,230,120,.8)}
.trail{position:absolute;left:270px;top:124px;width:66px;height:22px;border-radius:50%;background:linear-gradient(90deg,rgba(251,146,60,0),rgba(251,146,60,.55));filter:blur(3px)}
.title{position:absolute;left:24px;top:16px;width:400px}
.title .k{display:inline-block;padding:4px 12px;border-radius:999px;background:rgba(12,8,36,.78);border:1px solid rgba(34,211,238,.55);font-size:16px;font-weight:900;color:#a5f3fc}
.title h1{margin:8px 0 0;font-size:44px;line-height:1.06;font-weight:900;letter-spacing:-.03em;
  background:linear-gradient(120deg,#fde047,#fb923c 45%,#f472b6 75%,#c084fc);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 3px 0 rgba(0,0,0,.35))}
.title p{margin:6px 0 0;font-size:19px;font-weight:900;color:#f9a8d4}
.chips{position:absolute;right:18px;top:22px;width:196px;text-align:right}
.chip{display:inline-flex;margin:0 0 6px 5px;padding:5px 10px;border-radius:999px;font-size:14px;font-weight:900;
  background:rgba(12,8,36,.78);border:1px solid rgba(253,224,71,.5);color:#fef08a}
.chip.cyan{border-color:rgba(103,232,249,.6);color:#a5f3fc}
.chip.hot{border-color:rgba(251,146,60,.9);color:#fed7aa;background:rgba(124,45,18,.7)}
.label{position:absolute;left:20px;bottom:16px;display:inline-flex;align-items:center;gap:6px;padding:8px 16px;border-radius:999px;
  background:rgba(10,6,30,.78);border:1px solid rgba(255,255,255,.32);font-size:22px;font-weight:900}
.rally{position:absolute;right:20px;bottom:18px;padding:7px 14px;border-radius:999px;background:rgba(124,45,18,.85);border:1px solid rgba(251,146,60,.9);color:#fed7aa;font-size:19px;font-weight:900}
</style></head><body>
<div class="t">
  <div class="floor"></div>
  <div class="snow">
    <i style="left:40px;top:70px"></i><i style="left:150px;top:30px"></i><i style="left:250px;top:80px"></i>
    <i style="left:430px;top:120px"></i><i style="left:560px;top:150px"></i><i style="left:600px;top:60px"></i>
    <i style="left:360px;top:40px"></i><i style="left:90px;top:190px"></i><i style="left:520px;top:30px"></i>
  </div>
  <div class="net"></div>
  <div class="trail"></div>
  <div class="ball"></div>
  <div class="p1">
    <div class="steam">♨</div>
    <div class="body"></div><div class="flesh"></div>
    <div class="eyes"><b></b><b></b></div><div class="cheek"></div><div class="cheek r"></div>
  </div>
  <div class="p2">
    <div class="body"></div><div class="butter"></div>
    <div class="eyes"><b></b><b></b></div><div class="cheek"></div><div class="cheek r"></div><div class="spots"></div>
  </div>
  <div class="title">
    <span class="k">⚔️ 2인 대결 · LIVE</span>
    <h1>군고구마 vs<br>찐감자 1:1 배구</h1>
    <p>폰 1대로 마주 보고 붙는 2인 배구</p>
  </div>
  <div class="chips">
    <span class="chip cyan">같은 기기 2P</span><br>
    <span class="chip">AI 3단계</span>
    <span class="chip hot">🔥 5랠리 군밤 공</span><br>
    <span class="chip cyan">매치포인트 슬로모션</span>
  </div>
  <div class="label">🍠🥔 군고구마 vs 찐감자 1:1 배구</div>
  <div class="rally">🔥 1.15× 랠리 5</div>
</div>
</body></html>"""


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 640, "height": 480}, device_scale_factor=1)
        page.set_content(HTML, wait_until="load")
        page.wait_for_timeout(180)
        png = page.screenshot(type="png", clip={"x": 0, "y": 0, "width": 640, "height": 480})
        browser.close()
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im.save(OUT, "WEBP", quality=84, method=6)
    print(f"thumb-sweetpotato-volley.webp: {im.size[0]}x{im.size[1]} {os.path.getsize(OUT)}B")


if __name__ == "__main__":
    main()
