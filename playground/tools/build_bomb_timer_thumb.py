#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 LIVE 카드 썸네일 — 「폭탄 돌리기 타이머」 640×480 WebP (2026-12-24)

· 기존 generate_home_thumbs.py의 COMING SOON 썸네일을 LIVE 카드용 대표 이미지로 교체
· 자체 제작 HTML/CSS + Noto Color Emoji → Chromium 스크린샷 → WebP (외부 이미지 0)
· 출력: playground/assets/home/thumb-bomb-timer.webp

실행:
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 build_bomb_timer_thumb.py
"""
import io
import os

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO_ROOT, "playground", "assets", "home", "thumb-bomb-timer.webp")

HTML = """<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;background:#0d0724}
.t{position:relative;width:640px;height:480px;overflow:hidden;
  background:radial-gradient(420px 320px at 18% 30%,rgba(239,68,68,.34),transparent 70%),
             radial-gradient(420px 320px at 88% 82%,rgba(253,224,71,.18),transparent 70%),
             linear-gradient(135deg,#150a36 0%,#2a1038 52%,#3a0d1e 100%);
  font-family:"Noto Sans CJK KR","Noto Sans KR","Noto Color Emoji",sans-serif;color:#fff}
.grid{position:absolute;inset:0;opacity:.16;
  background-image:radial-gradient(rgba(255,255,255,.9) 2px,transparent 2.4px);background-size:28px 28px;
  mask-image:linear-gradient(180deg,#000,transparent 78%);-webkit-mask-image:linear-gradient(180deg,#000,transparent 78%)}
.dial{position:absolute;left:26px;top:66px;width:310px;height:310px;border-radius:50%;
  background:radial-gradient(circle at 50% 42%,#2b1a6e 0%,#150c40 58%,#080520 100%);
  border:9px solid #EF4444;box-shadow:0 0 42px rgba(239,68,68,.75),inset 0 0 40px rgba(0,0,0,.5)}
.dial::before{content:"";position:absolute;inset:20px;border-radius:50%;border:10px solid rgba(255,255,255,.08)}
.dial::after{content:"";position:absolute;inset:-26px;border-radius:50%;border:3px dashed rgba(255,255,255,.22)}
.badge{position:absolute;left:96px;top:34px;padding:6px 16px;border-radius:999px;background:rgba(12,8,36,.85);
  border:1px solid rgba(103,232,249,.6);color:#a5f3fc;font-size:22px;font-weight:900;letter-spacing:.04em}
.badge b{color:#fff;letter-spacing:.1em}
.pass{position:absolute;left:26px;width:310px;top:146px;text-align:center}
.pass .lab{display:block;font-size:17px;font-weight:900;letter-spacing:.3em;color:#a5f3fc;opacity:.9}
.pass .num{display:block;font-size:92px;font-weight:900;line-height:1.02;color:#fff;
  text-shadow:0 0 22px rgba(239,68,68,.95),0 0 48px rgba(244,63,94,.6);font-family:"DejaVu Sans Mono",monospace}
.stage{position:absolute;left:181px;top:264px;transform:translateX(-50%);padding:4px 16px;border-radius:999px;
  border:2px solid #ef4444;color:#fca5a5;font-size:20px;font-weight:900;letter-spacing:.1em;background:rgba(10,4,20,.7)}
.bomb{position:absolute;left:266px;top:58px;font-size:46px;filter:drop-shadow(0 0 14px rgba(253,224,71,.8));transform:rotate(12deg)}
.title{position:absolute;left:358px;top:60px;width:268px}
.title .t1{display:block;font-size:45px;font-weight:900;line-height:1.08;letter-spacing:-.03em;
  background:linear-gradient(120deg,#fde047,#fb923c 46%,#f472b6);-webkit-background-clip:text;background-clip:text;color:transparent}
.title .t2{display:block;margin-top:8px;font-size:19px;font-weight:900;color:#f9a8d4;line-height:1.35}
.chip{display:inline-flex;margin:5px 5px 0 0;padding:5px 10px;border-radius:999px;font-size:14.5px;font-weight:800;
  background:rgba(12,8,36,.72);border:1px solid rgba(253,224,71,.45);color:#fef08a}
.chip.cyan{border-color:rgba(103,232,249,.55);color:#a5f3fc}
.label{position:absolute;left:24px;bottom:20px;display:inline-flex;align-items:center;gap:6px;padding:9px 18px;border-radius:999px;
  background:rgba(10,6,30,.72);border:1px solid rgba(255,255,255,.3);font-size:25px;font-weight:900}
.sparkle{position:absolute;right:26px;bottom:22px;font-size:28px;opacity:.85}
</style></head><body>
<div class="t">
  <div class="grid"></div>
  <div class="dial"></div>
  <div class="badge">남은 시간 <b>??</b></div>
  <div class="bomb">💣</div>
  <div class="pass"><span class="lab">PASS</span><span class="num">07</span></div>
  <div class="stage">DANGER</div>
  <div class="title">
    <span class="t1">폭탄 돌리기<br>타이머</span>    <span class="t2">언제 터질지 모르는<br>숨김 폭탄 패스!</span>
    <div>
      <span class="chip cyan">4단계 심박 가속</span>
      <span class="chip">파티 주제 50선</span>
      <span class="chip">결과 카드 PNG</span>
    </div>
  </div>
  <div class="label">💣 폭탄 돌리기 타이머</div>
  <div class="sparkle">✨</div>
</div>
</body></html>"""


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 640, "height": 480}, device_scale_factor=1)
        page.set_content(HTML, wait_until="load")
        page.wait_for_timeout(150)
        png = page.screenshot(type="png", clip={"x": 0, "y": 0, "width": 640, "height": 480})
        browser.close()
    im = Image.open(io.BytesIO(png)).convert("RGB")
    im.save(OUT, "WEBP", quality=84, method=6)
    print(f"thumb-bomb-timer.webp: {im.size[0]}x{im.size[1]} {os.path.getsize(OUT)}B")


if __name__ == "__main__":
    main()
