#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 6대 카테고리형 홈 — COMING SOON 모듈 썸네일 24장 생성 (2026-12-22)

· 640×480(4:3) WebP — 기존 thumb-corner1~3.webp와 같은 규격
· 자체 제작 벡터 일러스트(HTML/CSS + Noto Color Emoji) → Chromium 스크린샷 → WebP 변환
· 외부 이미지·실존 인물·브랜드·저작권 소재 0 (이모지·도형만 사용)
· 출력: playground/assets/home/thumb-<module-id>.webp

실행:
  LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 generate_home_thumbs.py
"""
import io
import os
import html

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
PLAYGROUND = os.path.join(REPO_ROOT, "playground")
OUT_DIR = os.path.join(PLAYGROUND, "assets", "home")
os.makedirs(OUT_DIR, exist_ok=True)

PALETTES = {
    "brain": ("#0b1e4d", "#1d4ed8", "#22d3ee"),
    "bet": ("#2a1046", "#7e22ce", "#f59e0b"),
    "arcade": ("#2b0736", "#9d174d", "#fb7185"),
    "duel": ("#042f2e", "#0e7490", "#34d399"),
    "character": ("#2e1065", "#7c3aed", "#f0abfc"),
    "beat": ("#0c1a4d", "#1d4ed8", "#38bdf8"),
}

# (id, category, emojis, label)
THUMBS = [
    ("pixel-pic", "brain", "🧩", "1픽셀 그림"),
    ("illusion-test", "brain", "👀", "착시 감각"),
    ("common-word", "brain", "💡", "공통 단어"),
    ("bomb-timer", "bet", "💣", "폭탄 타이머"),
    ("cup-shuffle", "bet", "🥤", "컵 셔플"),
    ("lucky-mission", "bet", "🎁", "행운 미션"),
    ("tail-snake", "arcade", "🐍", "꼬리 절단"),
    ("shadow-worm", "arcade", "🐛", "그림자 지렁이"),
    ("gravity-runner", "arcade", "🏃", "중력 반전"),
    ("brick-breaker", "arcade", "🧱", "벽돌 콤보"),
    ("sweetpotato-volley", "duel", "🍠🥔", "고구마 vs 감자"),
    ("reflex-button", "duel", "🟢", "0.01초 눈치"),
    ("air-hockey", "duel", "🏒", "에어하키"),
    ("tug-of-war", "duel", "🪢", "줄다리기"),
    ("past-life", "character", "🦊", "전생 변환"),
    ("match-character", "character", "💞", "찰떡 궁합"),
    ("mood-monster", "character", "👾", "기분 몬스터"),
    ("beat-timing", "beat", "🎯", "타이밍 컷"),
    ("stroop-15", "beat", "🌈", "스트룹 15초"),
    ("ten-seconds", "beat", "⏱️", "10.00초"),
    ("reverse-arrow", "beat", "⬅️➡️", "반대 화살표"),
]

# 카테고리 순서대로 variant(장식 배치)를 돌린다
CAT_VARIANT = {}


def variant_for(cat):
    idx = CAT_VARIANT.get(cat, 0)
    CAT_VARIANT[cat] = idx + 1
    return idx % 4


def make_html(cat, emojis, label, variant):
    c1, c2, c3 = PALETTES[cat]
    two = len(emojis) > 2
    emoji_size = 150 if two else 190
    deco = [
        # variant 0: rings
        f'<div class="ring r1"></div><div class="ring r2"></div>',
        # variant 1: tilted cards
        f'<div class="tile t1"></div><div class="tile t2"></div>',
        # variant 2: rays + dots
        f'<div class="ray ray1"></div><div class="ray ray2"></div><div class="dots"></div>',
        # variant 3: blobs + sparkle
        f'<div class="blob b1"></div><div class="blob b2"></div><div class="spark">✦</div><div class="spark s2">✦</div>',
    ][variant]
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0;background:#0d0724}}
.t{{position:relative;width:640px;height:480px;overflow:hidden;
  background:linear-gradient(135deg,{c1} 0%,{c2} 58%,{c3} 135%);
  font-family:"Noto Sans CJK KR","Noto Color Emoji",sans-serif;}}
.glow{{position:absolute;border-radius:50%;filter:blur(2px)}}
.g1{{width:420px;height:420px;left:-120px;top:-140px;background:radial-gradient(circle,rgba(255,255,255,.30),transparent 68%)}}
.g2{{width:380px;height:380px;right:-110px;bottom:-150px;background:radial-gradient(circle,rgba(0,0,0,.42),transparent 68%)}}
.grid{{position:absolute;inset:0;opacity:.20;
  background-image:radial-gradient(rgba(255,255,255,.9) 2px,transparent 2.4px);
  background-size:30px 30px;mask-image:linear-gradient(180deg,#000,transparent 72%);
  -webkit-mask-image:linear-gradient(180deg,#000,transparent 72%)}}
.ring{{position:absolute;border-radius:50%;border:12px solid rgba(255,255,255,.14)}}
.r1{{width:360px;height:360px;left:-90px;top:70px}}
.r2{{width:250px;height:250px;right:-60px;top:-70px;border-style:dashed;border-width:6px;border-color:rgba(255,255,255,.22)}}
.tile{{position:absolute;width:240px;height:300px;border-radius:34px;background:rgba(255,255,255,.10);
  border:1px solid rgba(255,255,255,.26);box-shadow:0 18px 40px rgba(0,0,0,.28)}}
.t1{{left:70px;top:90px;transform:rotate(-14deg)}}
.t2{{right:70px;top:70px;transform:rotate(11deg);background:rgba(0,0,0,.18)}}
.ray{{position:absolute;width:130%;height:120px;left:-15%;background:rgba(255,255,255,.10);transform:rotate(-24deg);filter:blur(1px)}}
.ray1{{top:40px}}
.ray2{{top:330px;opacity:.6}}
.dots{{position:absolute;left:44px;bottom:96px;width:170px;height:88px;opacity:.5;
  background-image:radial-gradient(circle,rgba(255,255,255,.95) 4px,transparent 4.6px);background-size:26px 26px}}
.blob{{position:absolute;border-radius:46% 54% 60% 40% / 48% 42% 58% 52%;filter:blur(1px)}}
.b1{{width:240px;height:240px;left:36px;top:52px;background:rgba(255,255,255,.13)}}
.b2{{width:190px;height:190px;right:40px;bottom:70px;background:rgba(0,0,0,.20)}}
.spark{{position:absolute;right:96px;top:54px;font-size:44px;color:rgba(255,255,255,.82)}}
.spark.s2{{right:auto;left:80px;top:auto;bottom:120px;font-size:28px;opacity:.7}}
.hero{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
  font-size:{emoji_size}px;line-height:1;filter:drop-shadow(0 18px 26px rgba(0,0,0,.42));
  padding-bottom:18px;letter-spacing:{-0.04 if two else 0}em}}
.label{{position:absolute;left:26px;bottom:24px;display:inline-flex;align-items:center;
  padding:10px 20px;border-radius:999px;background:rgba(10,6,30,.62);border:1px solid rgba(255,255,255,.30);
  color:#fff;font-size:27px;font-weight:800;letter-spacing:-.01em}}
.sparkle{{position:absolute;right:28px;bottom:28px;font-size:30px;opacity:.85}}
</style></head><body>
<div class="t">
  <div class="glow g1"></div><div class="glow g2"></div>
  <div class="grid"></div>
  {deco}
  <div class="hero">{html.escape(emojis)}</div>
  <div class="label">{html.escape(label)}</div>
  <div class="sparkle">✨</div>
</div>
</body></html>"""


def main():
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 640, "height": 480}, device_scale_factor=1)
        for mid, cat, emojis, label in THUMBS:
            variant = variant_for(cat)
            page.set_content(make_html(cat, emojis, label, variant), wait_until="load")
            page.wait_for_timeout(120)
            png = page.screenshot(type="png", clip={"x": 0, "y": 0, "width": 640, "height": 480})
            im = Image.open(io.BytesIO(png)).convert("RGB")
            out = os.path.join(OUT_DIR, f"thumb-{mid}.webp")
            im.save(out, "WEBP", quality=80, method=6)
            results.append((mid, os.path.getsize(out), im.size))
        browser.close()
    for mid, size, dim in results:
        print(f"{mid}: {dim[0]}x{dim[1]} {size}B")
    print(f"TOTAL {len(results)} thumbs, {sum(r[1] for r in results)} bytes")


if __name__ == "__main__":
    main()
