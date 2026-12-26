#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 LIVE 카드 썸네일 — 「붕어빵 뒤집기 타이밍」 640×480 WebP (2026-12-26)

· Day4 박자·반응 2번째 LIVE 카드 대표 이미지
· 자체 제작 HTML/CSS + Noto Color Emoji → Chromium 스크린샷 → WebP (외부 이미지 0)
· 출력: playground/assets/home/thumb-bungeoppang-flip.webp

실행:
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 build_bungeoppang_flip_thumb.py
"""
import io
import os

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO_ROOT, "playground", "assets", "home", "thumb-bungeoppang-flip.webp")

FISH = """<svg viewBox="-110 -70 220 140" class="{cls}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="g{uid}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{c1}"/><stop offset=".55" stop-color="{c2}"/><stop offset="1" stop-color="{c3}"/>
    </linearGradient>
  </defs>
  <path d="M-98,-34 Q-84,-20 -66,-26 C-42,-50 -10,-56 22,-50 C55,-46 86,-34 96,-6 C102,6 99,18 90,24 C62,42 30,52 -2,52 C-30,52 -54,36 -66,26 Q-84,20 -98,34 Q-86,12 -84,0 Q-86,-12 -98,-34 Z" fill="url(#g{uid})" stroke="#5a2f10" stroke-width="3"/>
  <path d="M-6,-50 Q4,-74 22,-70 Q30,-66 34,-49 Z" fill="{c2}" stroke="#5a2f10" stroke-width="2.5"/>
  <path d="M6,50 Q2,68 20,66 Q28,60 30,46 Z" fill="{c2}" stroke="#5a2f10" stroke-width="2.5"/>
  {detail}
</svg>"""

DETAIL_GOLD = """<circle cx="62" cy="-13" r="6.5" fill="#3b1d0a"/><circle cx="64" cy="-15" r="2.2" fill="#fff7dc"/>
  <path d="M42,-2 a28,28 0 0 1 0,0 M42,-30 A28,28 0 0 1 62,26" fill="none" stroke="#7a4416" stroke-width="2.6" stroke-linecap="round"/>
  <path d="M20,-16 a10,10 0 0 1 16,-2 M36,-2 a10,10 0 0 1 4,14 M0,-18 a10,10 0 0 1 12,8 M22,16 a10,10 0 0 1 10,-8" fill="none" stroke="#8a4a18" stroke-width="2" stroke-linecap="round" opacity=".8"/>"""

DETAIL_RAW = """<circle cx="62" cy="-13" r="5" fill="#c9b58a"/><circle cx="64" cy="-15" r="1.6" fill="#fff"/>
  <path d="M42,-28 A28,28 0 0 1 62,26" fill="none" stroke="#d8c390" stroke-width="2.4" stroke-linecap="round" opacity=".7"/>"""

HTML = """<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;background:#120a1e}
.t{position:relative;width:640px;height:480px;overflow:hidden;
  background:
    radial-gradient(300px 220px at 82% 78%,rgba(251,146,60,.30),transparent 70%),
    radial-gradient(300px 220px at 8% 14%,rgba(253,224,71,.18),transparent 70%),
    radial-gradient(260px 200px at 50% 10%,rgba(103,232,249,.16),transparent 70%),
    linear-gradient(180deg,#0b1038 0%,#241338 52%,#3a1c1c 100%);
  font-family:"Noto Sans CJK KR","Noto Sans KR","Noto Color Emoji",sans-serif;color:#fff}
.snow i{position:absolute;width:5px;height:5px;border-radius:50%;background:rgba(255,255,255,.75)}
.title{position:absolute;left:22px;top:14px;width:330px}
.title .k{display:inline-block;padding:4px 12px;border-radius:999px;background:rgba(12,8,36,.78);border:1px solid rgba(34,211,238,.55);font-size:15px;font-weight:900;color:#a5f3fc}
.title h1{margin:7px 0 0;font-size:40px;line-height:1.05;font-weight:900;letter-spacing:-.03em;
  background:linear-gradient(120deg,#fde047,#fb923c 48%,#f472b6 82%,#c084fc);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 3px 0 rgba(0,0,0,.4))}
.title p{margin:5px 0 0;font-size:16.5px;font-weight:900;color:#fef08a}
.chips{position:absolute;right:16px;top:18px;width:250px;text-align:right}
.chip{display:inline-flex;margin:0 0 6px 5px;padding:5px 11px;border-radius:999px;font-size:13.5px;font-weight:900;
  background:rgba(12,8,36,.8);border:1px solid rgba(253,224,71,.55);color:#fef08a}
.chip.cyan{border-color:rgba(103,232,249,.6);color:#a5f3fc}
.chip.hot{border-color:rgba(251,146,60,.95);color:#fed7aa;background:rgba(124,45,18,.8)}
/* 무쇠틀 3구 */
.mold{position:absolute;border-radius:18px;border:1px solid #44454f;
  background:radial-gradient(120% 120% at 20% 12%,#464752 0%,#262730 46%,#13141b 100%);
  box-shadow:inset 0 2px 0 rgba(255,255,255,.12),inset 0 -8px 14px rgba(0,0,0,.68),0 8px 18px rgba(0,0,0,.5)}
.mold svg{position:absolute;left:8px;right:8px;top:4px;width:calc(100% - 16px);height:calc(100% - 34px)}
.gauge{position:absolute;left:10px;right:10px;bottom:9px;height:9px;border-radius:6px;background:#0b0b12;border:1px solid rgba(255,255,255,.18)}
.g-good{position:absolute;top:0;bottom:0;left:58%;width:26%;background:linear-gradient(90deg,#a4621f,#e3a23c);border-radius:3px}
.g-perf{position:absolute;top:0;bottom:0;left:66%;width:10%;background:linear-gradient(90deg,#fde047,#fbbf24);border-radius:3px;box-shadow:0 0 8px rgba(253,224,71,.9)}
.g-star{position:absolute;left:71%;top:-13px;transform:translateX(-50%);font-size:12px;line-height:1;color:#fde047;text-shadow:0 0 6px rgba(253,224,71,.95)}
.g-needle{position:absolute;top:-4px;bottom:-4px;left:70%;width:2.5px;background:#fff;border-radius:2px;box-shadow:0 0 6px #fff}
.m1{left:24px;top:176px;width:190px;height:150px}
.m2{left:226px;top:176px;width:190px;height:150px}
.m3{left:428px;top:176px;width:190px;height:150px}
.m3{box-shadow:inset 0 2px 0 rgba(255,255,255,.12),inset 0 -8px 14px rgba(0,0,0,.58),0 0 0 3px rgba(251,146,60,.95),0 0 26px rgba(251,100,40,.85)}
.tag{position:absolute;left:8px;top:6px;font-size:12px;font-weight:900;padding:1px 5px;border-radius:8px;background:rgba(8,6,20,.72);border:1px solid rgba(255,255,255,.25)}
.state{position:absolute;left:0;right:0;bottom:22px;text-align:center;font-size:11.5px;font-weight:900;color:#fde68a}
.aura{position:absolute;right:14px;top:130px;padding:5px 12px;border-radius:999px;background:rgba(124,45,18,.9);border:1px solid rgba(251,146,60,.95);color:#fed7aa;font-size:14px;font-weight:900;box-shadow:0 0 16px rgba(251,100,40,.7)}
/* 주문 카드 */
.orders{position:absolute;left:24px;bottom:16px;display:flex;gap:8px}
.oc{padding:6px 12px;border-radius:12px;background:rgba(12,8,36,.82);border:1px solid rgba(255,255,255,.22);font-size:15px;font-weight:900;white-space:nowrap}
.oc.front{border-color:rgba(253,224,71,.85);background:rgba(253,224,71,.16);color:#fef9c3}
.oc small{display:block;font-size:10px;font-weight:800;color:#bdb6dc}
.oc.front small{color:#fde68a}
.label{position:absolute;right:20px;bottom:18px;padding:8px 15px;border-radius:999px;background:rgba(10,6,30,.82);border:1px solid rgba(255,255,255,.32);font-size:18px;font-weight:900}
.score{position:absolute;right:16px;top:94px;padding:4px 12px;border-radius:999px;background:rgba(12,8,36,.8);border:1px solid rgba(253,224,71,.6);color:#fde047;font-size:17px;font-weight:900}
</style></head><body>
<div class="t">
  <div class="snow">
    <i style="left:40px;top:78px"></i><i style="left:150px;top:40px"></i><i style="left:250px;top:110px"></i>
    <i style="left:430px;top:120px"></i><i style="left:560px;top:150px"></i><i style="left:608px;top:64px"></i>
    <i style="left:360px;top:36px"></i><i style="left:90px;top:170px"></i><i style="left:520px;top:40px"></i>
    <i style="left:300px;top:164px"></i>
  </div>
  <div class="title">
    <span class="k">🥁 박자·반응 · LIVE</span>
    <h1>붕어빵 뒤집기<br>타이밍</h1>
    <p>황금 구간 ★에서 탭해 뒤집기·완성!</p>
  </div>
  <div class="chips">
    <span class="chip cyan">🔴 팥 · 🟡 슈크림 주문</span><br>
    <span class="chip">60초 3페이즈</span>
    <span class="chip hot">🔥 5콤보 장인 불꽃</span>
  </div>
  <div class="score">🏆 2,140점 · 최고 5콤보</div>
  <div class="aura">🔥 장인 불꽃 오라</div>
  <div class="mold m1">
    <span class="tag">🔴</span>
    <svg viewBox="-110 -70 220 140" xmlns="http://www.w3.org/2000/svg" style="position:absolute;left:8px;top:6px;width:174px;height:112px">
      <defs><linearGradient id="ga" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbf0cf"/><stop offset=".55" stop-color="#f6e2a8"/><stop offset="1" stop-color="#e6c77c"/></linearGradient></defs>
      <path d="M-98,-34 Q-84,-20 -66,-26 C-42,-50 -10,-56 22,-50 C55,-46 86,-34 96,-6 C102,6 99,18 90,24 C62,42 30,52 -2,52 C-30,52 -54,36 -66,26 Q-84,20 -98,34 Q-86,12 -84,0 Q-86,-12 -98,-34 Z" fill="url(#ga)" stroke="#b79a58" stroke-width="2.6"/>
      <path d="M-6,-50 Q4,-74 22,-70 Q30,-66 34,-49 Z" fill="#f6e2a8" stroke="#b79a58" stroke-width="2.2"/>
      <path d="M6,50 Q2,68 20,66 Q28,60 30,46 Z" fill="#f6e2a8" stroke="#b79a58" stroke-width="2.2"/>
      <circle cx="62" cy="-13" r="5" fill="#c9b58a"/>
    </svg>
    <span class="state">앞면 · 탭 = 뒤집기</span>
    <div class="gauge"><i class="g-good"></i><i class="g-perf"></i><b class="g-star">★</b><i class="g-needle"></i></div>
  </div>
  <div class="mold m2">
    <span class="tag">🟡</span>
    <svg viewBox="-110 -70 220 140" xmlns="http://www.w3.org/2000/svg" style="position:absolute;left:8px;top:6px;width:174px;height:112px">
      <defs><linearGradient id="gb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbf0cf"/><stop offset=".55" stop-color="#f6e2a8"/><stop offset="1" stop-color="#e6c77c"/></linearGradient></defs>
      <path d="M-98,-34 Q-84,-20 -66,-26 C-42,-50 -10,-56 22,-50 C55,-46 86,-34 96,-6 C102,6 99,18 90,24 C62,42 30,52 -2,52 C-30,52 -54,36 -66,26 Q-84,20 -98,34 Q-86,12 -84,0 Q-86,-12 -98,-34 Z" fill="url(#gb)" stroke="#b79a58" stroke-width="2.6"/>
      <path d="M-6,-50 Q4,-74 22,-70 Q30,-66 34,-49 Z" fill="#f6e2a8" stroke="#b79a58" stroke-width="2.2"/>
      <path d="M6,50 Q2,68 20,66 Q28,60 30,46 Z" fill="#f6e2a8" stroke="#b79a58" stroke-width="2.2"/>
      <circle cx="62" cy="-13" r="5" fill="#c9b58a"/>
    </svg>
    <span class="state">탭 → 반죽 붓기</span>
    <div class="gauge"><i class="g-good"></i><i class="g-perf"></i><b class="g-star">★</b><i class="g-needle"></i></div>
  </div>
  <div class="mold m3">
    <span class="tag">🔴</span>
    <svg viewBox="-110 -70 220 140" xmlns="http://www.w3.org/2000/svg" style="position:absolute;left:8px;top:6px;width:174px;height:112px">
      <defs><radialGradient id="gg" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#ffe58a"/><stop offset=".55" stop-color="#e9ad4a"/><stop offset="1" stop-color="#a4601f"/></radialGradient></defs>
      <path d="M-98,-34 Q-84,-20 -66,-26 C-42,-50 -10,-56 22,-50 C55,-46 86,-34 96,-6 C102,6 99,18 90,24 C62,42 30,52 -2,52 C-30,52 -54,36 -66,26 Q-84,20 -98,34 Q-86,12 -84,0 Q-86,-12 -98,-34 Z" fill="url(#gg)" stroke="#5a2f10" stroke-width="3"/>
      <path d="M-6,-50 Q4,-74 22,-70 Q30,-66 34,-49 Z" fill="#e9ad4a" stroke="#5a2f10" stroke-width="2.5"/>
      <path d="M6,50 Q2,68 20,66 Q28,60 30,46 Z" fill="#e9ad4a" stroke="#5a2f10" stroke-width="2.5"/>
      <circle cx="62" cy="-13" r="6.5" fill="#3b1d0a"/><circle cx="64" cy="-15" r="2.2" fill="#fff7dc"/>
      <path d="M42,-28 A28,28 0 0 1 62,26" fill="none" stroke="#7a4416" stroke-width="2.6" stroke-linecap="round"/>
      <path d="M20,-16 a10,10 0 0 1 16,-2 M36,-2 a10,10 0 0 1 4,14 M0,-18 a10,10 0 0 1 12,8" fill="none" stroke="#8a4a18" stroke-width="2" stroke-linecap="round" opacity=".8"/>
      <text x="-60" y="-24" font-size="24" fill="#fff6c9">✦</text>
      <text x="54" y="30" font-size="20" fill="#fff6c9">✦</text>
      <text x="-96" y="26" font-size="16" fill="#fff6c9">✦</text>
    </svg>
    <span class="state">★ PERFECT! 황금 구간</span>
    <div class="gauge"><i class="g-good"></i><i class="g-perf"></i><b class="g-star">★</b><i class="g-needle"></i></div>
  </div>
  <div class="orders">
    <div class="oc front">🔴 팥 0/2 <small>👉 1번 주문 · +150</small></div>
    <div class="oc">🟡 슈크림 1/1 <small>2번 주문</small></div>
    <div class="oc">🌟 황금 1.5× <small>3번 주문 · 🔴2 🟡1</small></div>
  </div>
  <div class="label">🐟 붕어빵 뒤집기 타이밍</div>
</div>
</body></html>"""


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 640, "height": 480}, device_scale_factor=1)
        page.set_content(HTML, wait_until="load")
        page.wait_for_timeout(220)
        png = page.screenshot(type="png", clip={"x": 0, "y": 0, "width": 640, "height": 480})
        browser.close()
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im.save(OUT, "WEBP", quality=84, method=6)
    print(f"thumb-bungeoppang-flip.webp: {im.size[0]}x{im.size[1]} {os.path.getsize(OUT)}B")


if __name__ == "__main__":
    main()
