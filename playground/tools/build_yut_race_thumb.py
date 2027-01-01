#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 LIVE 카드 썸네일 — 「보기왕 윷 대결」 640×480 WebP (2027-01-01)

· Day10 내기·뽑기 3번째 LIVE 카드 대표 이미지
· HTML/CSS 합성 → Chromium 스크린샷 → WebP (외부 이미지 0 · 자체 CSS 그래픽)
· 출력: playground/assets/home/thumb-yut-race.webp

실행:
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 build_yut_race_thumb.py
"""
import io
import os

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO_ROOT, "playground", "assets", "home", "thumb-yut-race.webp")

HTML = """<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
html,body{margin:0;padding:0;background:#120b2c}
.t{position:relative;width:640px;height:480px;overflow:hidden;
  background:
    radial-gradient(300px 240px at 92% 10%,rgba(255,213,79,.34),transparent 70%),
    radial-gradient(300px 240px at 6% 94%,rgba(134,239,172,.18),transparent 70%),
    linear-gradient(180deg,#1b1440 0%,#2b1a5e 50%,#0d0a2a 100%);
  font-family:"Noto Sans CJK KR","Noto Sans KR","Noto Color Emoji",sans-serif;color:#fff}
.title{position:absolute;left:20px;top:18px;width:300px}
.title .k{display:inline-block;padding:4px 11px;border-radius:999px;background:rgba(27,20,64,.85);border:1px solid rgba(255,213,79,.6);font-size:13.5px;font-weight:900;color:#ffe082}
.title h1{margin:8px 0 0;font-size:40px;line-height:1.04;font-weight:900;letter-spacing:-.035em;
  background:linear-gradient(120deg,#fff3c4,#ffe082 40%,#ffb300 66%,#f9a8d4);-webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 3px 0 rgba(0,0,0,.4))}
.title p{margin:7px 0 0;font-size:15.5px;font-weight:900;color:#fff3c4;line-height:1.35}
.title .bar{display:inline-block;margin-top:9px;padding:4px 10px;border-radius:10px;font-size:12.5px;font-weight:900;
  background:linear-gradient(90deg,rgba(255,213,79,.28),rgba(134,239,172,.22));border:1px solid #ffd54f;color:#fff}
.chips{position:absolute;left:20px;bottom:18px;width:300px;display:flex;flex-wrap:wrap;gap:6px}
.chip{display:inline-flex;padding:4px 10px;border-radius:999px;font-size:12.5px;font-weight:900;background:rgba(20,12,46,.85);border:1px solid rgba(255,213,79,.55);color:#ffe082}
.chip.bl{border-color:rgba(125,211,252,.7);color:#bae6fd}
.chip.gn{border-color:rgba(52,211,153,.7);color:#bbf7d0}
.stage{position:absolute;right:18px;top:20px;width:292px;height:440px;border-radius:22px;overflow:hidden;border:2px solid rgba(255,213,79,.55);
  background:
    radial-gradient(circle at 14% 14%,rgba(255,255,255,.85) 0 2px,transparent 3px),
    radial-gradient(circle at 34% 26%,rgba(255,255,255,.55) 0 1.5px,transparent 2.5px),
    radial-gradient(circle at 56% 10%,rgba(255,255,255,.7) 0 2px,transparent 3px),
    radial-gradient(circle at 76% 22%,rgba(255,255,255,.55) 0 1.5px,transparent 2.5px),
    radial-gradient(circle at 90% 16%,rgba(255,255,255,.75) 0 2px,transparent 3px),
    linear-gradient(180deg,#1b1440 0%,#2b1a5e 52%,#141033 100%);
  box-shadow:0 14px 34px rgba(0,0,0,.5),inset 0 10px 30px rgba(0,0,0,.3);padding:48px 12px 12px}
.hud{position:absolute;left:10px;right:10px;top:10px;display:flex;gap:5px;z-index:3}
.hud span{padding:3px 8px;border-radius:999px;background:rgba(14,10,40,.85);border:1px solid rgba(255,213,79,.5);font-size:10.5px;font-weight:900;white-space:nowrap}
.hud .me{color:#86efac}.hud .tu{color:#bae6fd}.hud .ai{color:#fca5a5}
.board{display:grid;grid-template-columns:repeat(5,1fr);gap:5px}
.cell{height:50px;border-radius:11px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:0}
.cell .cn{font-size:9px;font-weight:800;color:#cfc7e8;line-height:1.05}
.cell .p{font-size:23px;line-height:1.05}
.cell.me{border-color:rgba(134,239,172,.9);box-shadow:0 0 0 1px rgba(134,239,172,.5) inset}
.cell.ai{border-color:rgba(252,165,165,.9);box-shadow:0 0 0 1px rgba(252,165,165,.5) inset}
.cell.goal{background:linear-gradient(135deg,#fff3c4,#ffd54f 55%,#ffb300);border-color:#fff}
.cell.goal .cn{color:#5b3b05}
.sticks{margin-top:12px;text-align:center;font-size:42px;letter-spacing:7px;line-height:1}
.legend{margin-top:6px;text-align:center;font-size:11.5px;font-weight:900;color:#cfc7e8}
.msg{margin-top:10px;text-align:center;font-size:17px;font-weight:900;color:#fde047;text-shadow:0 0 14px rgba(253,224,71,.55);line-height:1.35}
.btn{margin:12px 10px 0;height:46px;border-radius:14px;background:linear-gradient(135deg,#ffe082,#ffd54f 58%,#ffb300);color:#2a1a06;font-size:17px;font-weight:900;display:flex;align-items:center;justify-content:center}
.label{position:absolute;right:14px;bottom:14px;padding:5px 12px;border-radius:999px;background:rgba(10,6,26,.86);border:1px solid rgba(255,255,255,.3);font-size:13px;font-weight:900;z-index:5;display:none}
</style></head><body>
<div class="t">
  <div class="title">
    <span class="k">🎲 내기·뽑기 · LIVE</span>
    <h1>보기왕<br>윷 대결</h1>
    <p>윷을 던져 AI보다<br>먼저 20칸 완주!</p>
    <div class="bar">🎲 윷·모만 한 번 더 · 잡으면 출발점으로 💥</div>
  </div>
  <div class="chips">
    <span class="chip">AI 대전 20칸 완주</span>
    <span class="chip bl">도1·개2·걸3·윷4·모5</span>
    <span class="chip gn">최단 승리 기록 · 결과 카드 PNG</span>
  </div>
  <div class="stage">
    <div class="hud"><span class="me">🧑 나 12/20칸</span><span class="tu">총 던지기 15회</span><span class="ai">🤖 AI 9/20칸</span></div>
    <div class="board">
      <div class="cell"><span class="cn">1칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">2칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">3칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">4칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">5칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">6칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">7칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">8칸</span><span class="p"></span></div>
      <div class="cell ai"><span class="cn">9칸</span><span class="p">🤖</span></div>
      <div class="cell"><span class="cn">10칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">11칸</span><span class="p"></span></div>
      <div class="cell me"><span class="cn">12칸</span><span class="p">🧑</span></div>
      <div class="cell"><span class="cn">13칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">14칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">15칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">16칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">17칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">18칸</span><span class="p"></span></div>
      <div class="cell"><span class="cn">19칸</span><span class="p"></span></div>
      <div class="cell goal"><span class="cn">🏁 완주</span><span class="p"></span></div>
    </div>
    <div class="sticks">🟫🟫🪵🪵</div>
    <div class="legend">🟫 배(앞) · 🪵 등(뒤)</div>
    <div class="msg">🧑 나 — 개! 2칸 전진</div>
    <div class="btn">🎲 윷 던지기</div>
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
    print(f"thumb-yut-race.webp: {im.size[0]}x{im.size[1]} {os.path.getsize(OUT)}B")


if __name__ == "__main__":
    main()
