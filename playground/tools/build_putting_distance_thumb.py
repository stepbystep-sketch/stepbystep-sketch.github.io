#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 LIVE 카드 썸네일 — 「보기왕 퍼팅 거리감 챌린지」 640×480 WebP (2026-12-28)

· Day6 박자·반응 3번째 LIVE 카드 대표 이미지
· HTML/CSS 합성 → Chromium 스크린샷 → WebP (외부 이미지 0 · 자체 CSS 그래픽)
· 출력: playground/assets/home/thumb-putting-distance.webp

실행:
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 build_putting_distance_thumb.py
"""
import io
import os

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO_ROOT, "playground", "assets", "home", "thumb-putting-distance.webp")

HTML = """<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;background:#120c30}
.t{position:relative;width:640px;height:480px;overflow:hidden;
  background:
    radial-gradient(300px 240px at 92% 12%,rgba(110,231,183,.34),transparent 70%),
    radial-gradient(300px 240px at 6% 94%,rgba(253,224,71,.2),transparent 70%),
    linear-gradient(180deg,#0a2330 0%,#0d1f3a 50%,#120b2c 100%);
  font-family:"Noto Sans CJK KR","Noto Sans KR","Noto Color Emoji",sans-serif;color:#fff}
.title{position:absolute;left:20px;top:18px;width:300px}
.title .k{display:inline-block;padding:4px 11px;border-radius:999px;background:rgba(8,32,28,.82);border:1px solid rgba(110,231,183,.6);font-size:13.5px;font-weight:900;color:#bbf7d0}
.title h1{margin:8px 0 0;font-size:37px;line-height:1.06;font-weight:900;letter-spacing:-.035em;
  background:linear-gradient(120deg,#6ee7b7,#fde047 44%,#fbbf24 66%,#34d399);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 3px 0 rgba(0,0,0,.4))}
.title p{margin:7px 0 0;font-size:15.5px;font-weight:900;color:#d1fae5;line-height:1.35}
.title .bar{display:inline-block;margin-top:9px;padding:4px 10px;border-radius:10px;font-size:12.5px;font-weight:900;
  background:linear-gradient(90deg,rgba(253,224,71,.28),rgba(52,211,153,.28));border:1px solid #fde047;color:#fff}
.chips{position:absolute;left:20px;bottom:18px;width:300px;display:flex;flex-wrap:wrap;gap:6px}
.chip{display:inline-flex;padding:4px 10px;border-radius:999px;font-size:12.5px;font-weight:900;background:rgba(8,26,24,.82);border:1px solid rgba(253,224,71,.55);color:#fef08a}
.chip.gn{border-color:rgba(52,211,153,.7);color:#bbf7d0}
.chip.cy{border-color:rgba(103,232,249,.6);color:#a5f3fc}
.stage{position:absolute;right:18px;top:20px;width:292px;height:410px;border-radius:22px;overflow:hidden;border:2px solid rgba(110,231,183,.5);
  background:repeating-linear-gradient(90deg,rgba(255,255,255,.05) 0 2px,transparent 2px 36px),radial-gradient(120% 95% at 50% 100%,#35b06a 0%,#22864c 46%,#135d34 100%);
  box-shadow:0 14px 34px rgba(0,0,0,.5),inset 0 10px 30px rgba(0,0,0,.35)}
.stage .r{position:absolute;left:8px;font-size:9px;font-weight:800;color:rgba(255,255,255,.6)}
.stage .tick{position:absolute;left:0;width:14px;height:1px;background:rgba(255,255,255,.4)}
.hole{position:absolute;left:50%;top:112px;width:42px;height:42px;border-radius:50%;transform:translate(-50%,-50%);background:radial-gradient(circle at 50% 45%,#050505 0 52%,#1b1f1b 60%,#0a0a0a 100%);border:4px solid #fff;box-shadow:0 0 0 6px rgba(0,0,0,.22),0 4px 12px rgba(0,0,0,.55)}
.flag{position:absolute;left:50%;top:66px;transform:translateX(2px);font-size:36px;filter:drop-shadow(0 3px 3px rgba(0,0,0,.45))}
.ball{position:absolute;left:50%;top:286px;width:30px;height:30px;border-radius:50%;transform:translateX(-50%);background:radial-gradient(circle at 35% 30%,#fff 0 46%,#e2e8f0 74%,#b6c2d1 100%);box-shadow:0 4px 8px rgba(0,0,0,.45)}
.ring{position:absolute;left:50%;top:112px;width:86px;height:86px;border-radius:50%;transform:translate(-50%,-50%);border:4px solid rgba(253,224,71,.85);box-shadow:0 0 24px rgba(253,224,71,.55)}
.pw{position:absolute;left:16px;right:16px;bottom:70px;height:20px;border-radius:10px;background:rgba(255,255,255,.16);overflow:hidden}
.pw i{display:block;height:100%;width:64%;border-radius:10px;background:linear-gradient(90deg,#6ee7b7,#fde047 55%,#fb923c 80%,#ef4444)}
.msg{position:absolute;left:12px;right:12px;bottom:32px;text-align:center;font-size:19px;font-weight:900;color:#fde047;text-shadow:0 0 14px rgba(253,224,71,.6)}
.hud{position:absolute;left:12px;right:12px;top:10px;display:flex;justify-content:space-between;font-size:11px;font-weight:900;color:#d1fae5}
.label{position:absolute;right:14px;bottom:16px;padding:5px 12px;border-radius:999px;background:rgba(8,6,24,.84);border:1px solid rgba(255,255,255,.3);font-size:13px;font-weight:900}
</style></head><body>
<div class="t">
  <div class="title">
    <span class="k">🥁 박자·반응 · LIVE</span>
    <h1>보기왕<br>퍼팅 거리감<br>챌린지</h1>
    <p>꾹 눌렀다 떼면 파워만큼 굴러간다!</p>
    <div class="bar">⛳ 5홀 · 홀인 100점 · 바람 거리감</div>
  </div>
  <div class="chips">
    <span class="chip cy">꾹 눌러 파워 퍼팅</span>
    <span class="chip">난이도 곡선 1~5홀</span>
    <span class="chip gn">등급 5단계 · 결과 카드 PNG</span>
  </div>
  <div class="stage">
    <div class="hud"><span>2홀 · 3.2m</span><span>바람 ⬆️ 도움 0.6</span></div>
    <div class="tick" style="top:62px"></div><div class="r" style="top:56px">8m</div>
    <div class="tick" style="top:146px"></div><div class="r" style="top:140px">6m</div>
    <div class="tick" style="top:230px"></div><div class="r" style="top:224px">4m</div>
    <div class="tick" style="top:314px"></div><div class="r" style="top:308px">2m</div>
    <div class="tick" style="top:382px"></div><div class="r" style="top:376px">0m</div>
    <div class="ring"></div>
    <div class="flag">🚩</div>
    <div class="hole"></div>
    <div class="ball"></div>
    <div class="pw"><i></i></div>
    <div class="msg">🎉 보기왕: 홀인! 100점</div>
  </div>
  <div class="label">⛳ 보기왕 퍼팅 거리감 챌린지</div>
</div>
</body></html>"""


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 640, "height": 480}, device_scale_factor=1)
        page.set_content(HTML, wait_until="load")
        page.wait_for_timeout(250)
        png = page.screenshot(type="png", clip={"x": 0, "y": 0, "width": 640, "height": 480})
        browser.close()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im.save(OUT, "WEBP", quality=84, method=6)
    print(f"thumb-putting-distance.webp: {im.size[0]}x{im.size[1]} {os.path.getsize(OUT)}B")


if __name__ == "__main__":
    main()
