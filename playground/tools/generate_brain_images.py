#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""놀이터 · 모듈1 「뇌정지 1초 컷」 자체 제작 일러스트 생성 스크립트 (2026-12-21, 피클)

외부 이미지·실존 인물·로고·브랜드 0%. 모든 장면은 이 스크립트의 SVG 도형으로 직접 그린
오리지널 일러스트이며, Playwright(Chromium)로 1280×960 PNG 렌더 후 PIL로 WebP(품질 82) 변환한다.
정답 좌표(brain-levels.js의 answer/focus)는 이 스크립트의 도형 좌표와 1:1로 맞춰져 있다.

실행: LD_LIBRARY_PATH=/workspace/tmp/apt/root/usr/lib/x86_64-linux-gnu python3 generate_brain_images.py
"""
import io
import os
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.normpath(os.path.join(HERE, "..", "assets", "brain-snap"))
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 1280, 960

DEFS_COMMON = """
<defs>
  <filter id="soft" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="14"/>
  </filter>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="9" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
"""


def svg_wrap(body, defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}">{DEFS_COMMON}{defs}{body}</svg>'
    )


# ---------------------------------------------------------------- D1: 모순 - 수상한 그림자
def scene_d1():
    rays = "".join(
        f'<line x1="{170 + 95*__import__("math").cos(__import__("math").radians(a)):.1f}" '
        f'y1="{140 + 95*__import__("math").sin(__import__("math").radians(a)):.1f}" '
        f'x2="{170 + 128*__import__("math").cos(__import__("math").radians(a)):.1f}" '
        f'y2="{140 + 128*__import__("math").sin(__import__("math").radians(a)):.1f}" '
        f'stroke="#ffd43b" stroke-width="12" stroke-linecap="round"/>'
        for a in range(0, 360, 45)
    )
    return svg_wrap(
        f"""
<defs>
  <linearGradient id="sky1" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#8fd8ff"/><stop offset="1" stop-color="#e8f8ff"/>
  </linearGradient>
  <linearGradient id="grass1" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#8fdc6a"/><stop offset="1" stop-color="#5fbf4f"/>
  </linearGradient>
</defs>
<rect width="1280" height="640" fill="url(#sky1)"/>
{rays}
<circle cx="170" cy="140" r="72" fill="#ffe066"/>
<ellipse cx="880" cy="150" rx="95" ry="34" fill="#ffffff" opacity=".92"/>
<ellipse cx="960" cy="130" rx="70" ry="28" fill="#ffffff" opacity=".92"/>
<ellipse cx="1130" cy="210" rx="65" ry="24" fill="#ffffff" opacity=".85"/>
<path d="M0 600 Q 220 500 460 590 Q 720 500 980 590 Q 1140 540 1280 590 L1280 660 L0 660 Z" fill="#a6e08a"/>
<rect x="0" y="600" width="1280" height="360" fill="url(#grass1)"/>
<g stroke="#4caf50" stroke-width="5" stroke-linecap="round" opacity=".7">
  <path d="M90 860 l12 -26 l12 26"/><path d="M210 900 l12 -26 l12 26"/>
  <path d="M700 900 l12 -26 l12 26"/><path d="M1180 860 l12 -26 l12 26"/>
  <path d="M150 720 l10 -22 l10 22"/><path d="M1230 760 l10 -22 l10 22"/>
</g>
<!-- 오리 -->
<ellipse cx="430" cy="592" rx="112" ry="80" fill="#ffd43b"/>
<ellipse cx="420" cy="600" rx="62" ry="42" fill="#ffc107"/>
<path d="M350 598 q 60 -28 120 10 q -60 26 -120 -10z" fill="#f7b500"/>
<path d="M404 660 l0 46" stroke="#ff9800" stroke-width="12" stroke-linecap="round"/>
<path d="M470 660 l0 46" stroke="#ff9800" stroke-width="12" stroke-linecap="round"/>
<path d="M388 706 l34 0 M454 706 l34 0" stroke="#ff9800" stroke-width="12" stroke-linecap="round"/>
<circle cx="548" cy="500" r="64" fill="#ffd43b"/>
<path d="M602 492 L672 512 L602 530 Z" fill="#ff8a00"/>
<circle cx="566" cy="484" r="10" fill="#1f2937"/>
<circle cx="569" cy="481" r="3.5" fill="#ffffff"/>
<path d="M520 452 q 28 -22 58 -4" stroke="#f0a500" stroke-width="8" fill="none" stroke-linecap="round"/>
<!-- 오리의 그림자 (공룡 실루엣) -->
<g fill="#14532d" opacity="0.42">
  <ellipse cx="860" cy="700" rx="135" ry="64"/>
  <path d="M780 690 Q 720 610 700 520 Q 690 480 720 470 Q 750 470 760 520 Q 785 600 850 660 Z"/>
  <ellipse cx="706" cy="492" rx="58" ry="40"/>
  <path d="M960 690 Q 1060 660 1135 630 Q 1158 646 1120 676 Q 1050 720 962 742 Z"/>
  <rect x="760" y="728" width="30" height="72" rx="14"/>
  <rect x="820" y="740" width="30" height="66" rx="14"/>
  <rect x="900" y="736" width="30" height="70" rx="14"/>
  <rect x="950" y="720" width="30" height="64" rx="14" transform="rotate(12 965 750)"/>
  <path d="M792 626 q 26 -16 44 6" stroke="#14532d" stroke-width="18" fill="none" stroke-linecap="round"/>
</g>
"""
    )


# ---------------------------------------------------------------- D2: 모순 - 거꾸로 물줄기
def scene_d2():
    tiles = "".join(
        f'<line x1="0" y1="{y}" x2="1280" y2="{y}" stroke="#dbe6f1" stroke-width="4"/>'
        for y in range(80, 760, 120)
    ) + "".join(
        f'<line x1="{x}" y1="0" x2="{x}" y2="760" stroke="#dbe6f1" stroke-width="4"/>'
        for x in range(80, 1280, 160)
    )
    return svg_wrap(
        f"""
<defs>
  <linearGradient id="wall2" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f7fbff"/><stop offset="1" stop-color="#e4eef8"/>
  </linearGradient>
  <linearGradient id="counter2" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#d79b6f"/><stop offset="1" stop-color="#b97850"/>
  </linearGradient>
  <linearGradient id="chrome" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#8b98a6"/><stop offset=".45" stop-color="#e6eef5"/><stop offset="1" stop-color="#7f8c9a"/>
  </linearGradient>
  <linearGradient id="water2" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#63b3ff"/><stop offset="1" stop-color="#2f86e8"/>
  </linearGradient>
</defs>
<rect width="1280" height="760" fill="url(#wall2)"/>
{tiles}
<!-- 창문 -->
<rect x="120" y="120" width="250" height="300" rx="14" fill="#bfe6ff" stroke="#ffffff" stroke-width="16"/>
<rect x="120" y="120" width="250" height="300" rx="14" fill="none" stroke="#9ab5cc" stroke-width="4"/>
<line x1="245" y1="128" x2="245" y2="412" stroke="#ffffff" stroke-width="12"/>
<line x1="132" y1="270" x2="358" y2="270" stroke="#ffffff" stroke-width="12"/>
<circle cx="190" cy="190" r="28" fill="#ffe066"/>
<!-- 행주 -->
<rect x="1080" y="120" width="120" height="190" rx="16" fill="#ff9fb2"/>
<rect x="1080" y="250" width="120" height="26" fill="#ffd0da"/>
<rect x="1080" y="120" width="120" height="190" rx="16" fill="none" stroke="#f27c96" stroke-width="6"/>
<!-- 카운터 -->
<rect x="0" y="740" width="1280" height="80" fill="url(#counter2)"/>
<rect x="0" y="820" width="1280" height="140" fill="#8b5e3c"/>
<rect x="80" y="840" width="520" height="100" rx="12" fill="#9c6b47" stroke="#7a4f31" stroke-width="6"/>
<rect x="660" y="840" width="540" height="100" rx="12" fill="#9c6b47" stroke="#7a4f31" stroke-width="6"/>
<circle cx="640" cy="872" r="9" fill="#e6d3c2"/><circle cx="640" cy="912" r="9" fill="#e6d3c2"/>
<!-- 싱크대 -->
<rect x="470" y="720" width="640" height="90" rx="34" fill="#c3cfdb"/>
<rect x="500" y="742" width="580" height="56" rx="24" fill="#9fb0c2"/>
<circle cx="790" cy="772" r="18" fill="#6f8296"/>
<!-- 수도꼭지 -->
<path d="M980 740 L980 330 Q 980 270 910 270 L640 270 Q 600 270 600 320 L600 398"
      fill="none" stroke="url(#chrome)" stroke-width="42" stroke-linecap="round"/>
<rect x="930" y="690" width="100" height="54" rx="16" fill="url(#chrome)"/>
<rect x="576" y="392" width="48" height="26" rx="10" fill="#7f8c9a"/>
<circle cx="762" cy="300" r="20" fill="#e6eef5" stroke="#8b98a6" stroke-width="6"/>
<!-- 컵 -->
<path d="M530 610 L660 610 L640 720 Q 595 736 550 720 Z" fill="#d9f1ff" opacity=".92"/>
<path d="M536 652 L654 652 L640 720 Q 595 736 550 720 Z" fill="#7cc4ff"/>
<ellipse cx="595" cy="610" rx="65" ry="15" fill="#eaf7ff" stroke="#a9d4f2" stroke-width="5"/>
<!-- 거꾸로 올라가는 물줄기 (모순) -->
<path d="M595 606 C 570 552, 624 500, 598 448 C 588 424, 598 410, 600 400 L 626 404 C 626 436, 640 470, 628 516 C 616 562, 626 590, 620 606 Z"
      fill="url(#water2)"/>
<g fill="#63b3ff">
  <circle cx="556" cy="560" r="11"/><circle cx="648" cy="520" r="9"/>
  <circle cx="566" cy="470" r="8"/><circle cx="652" cy="440" r="7"/>
  <circle cx="560" cy="414" r="6"/>
</g>
<path d="M560 612 q 35 20 78 0" stroke="#2f86e8" stroke-width="8" fill="none" stroke-linecap="round" opacity=".7"/>
<!-- 세제병 -->
<rect x="1150" y="640" width="80" height="100" rx="18" fill="#8be0a8"/>
<rect x="1170" y="606" width="40" height="42" rx="10" fill="#57b97a"/>
<rect x="1160" y="676" width="60" height="30" rx="8" fill="#ffffff" opacity=".8"/>
"""
    )


# ---------------------------------------------------------------- D3: 줌아웃 - 캠핑 랜턴
def scene_d3():
    return svg_wrap(
        """
<defs>
  <linearGradient id="dusk3" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#182358"/><stop offset=".55" stop-color="#5a3f86"/><stop offset=".82" stop-color="#f8875a"/><stop offset="1" stop-color="#ffc46b"/>
  </linearGradient>
  <linearGradient id="ground3" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#22432f"/><stop offset="1" stop-color="#12261b"/>
  </linearGradient>
  <radialGradient id="lanGlow" cx=".5" cy=".5" r=".5">
    <stop offset="0" stop-color="#ffe08a" stop-opacity=".95"/><stop offset=".5" stop-color="#ffb347" stop-opacity=".45"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="fireGlow" cx=".5" cy=".5" r=".5">
    <stop offset="0" stop-color="#ffd166" stop-opacity=".85"/><stop offset="1" stop-color="#ff7b3a" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect width="1280" height="660" fill="url(#dusk3)"/>
<g fill="#ffffff" opacity=".85">
  <circle cx="120" cy="80" r="4"/><circle cx="300" cy="140" r="3"/><circle cx="480" cy="70" r="4"/>
  <circle cx="760" cy="110" r="3"/><circle cx="980" cy="66" r="4"/><circle cx="1180" cy="130" r="3"/>
  <circle cx="620" cy="190" r="2.5"/><circle cx="1090" cy="230" r="2.5"/>
</g>
<path d="M0 600 L 210 430 L 360 560 L 520 470 L 700 600 Z" fill="#2b2f5e"/>
<path d="M640 600 L 860 420 L 1010 560 L 1160 470 L 1280 600 Z" fill="#242852"/>
<rect x="0" y="620" width="1280" height="340" fill="url(#ground3)"/>
<!-- 소나무 -->
<g fill="#0f2e22">
  <path d="M60 660 L110 480 L160 660 Z"/><path d="M70 590 L110 450 L150 590 Z"/>
  <path d="M1130 660 L1185 470 L1240 660 Z"/><path d="M1145 580 L1185 440 L1225 580 Z"/>
  <rect x="100" y="650" width="18" height="40" fill="#3b2a1e"/>
  <rect x="1175" y="650" width="18" height="40" fill="#3b2a1e"/>
</g>
<!-- 텐트 -->
<path d="M150 740 L 320 470 L 500 740 Z" fill="#ff7a45"/>
<path d="M320 470 L 500 740 L 500 740 Q 390 780 320 740 Z" fill="#e8632f"/>
<path d="M268 740 Q 320 600 390 740 Z" fill="#3a2140"/>
<path d="M320 470 L 150 740" stroke="#ffd166" stroke-width="8"/>
<line x1="320" y1="470" x2="320" y2="430" stroke="#d8c3a5" stroke-width="6"/>
<path d="M320 430 l 40 12 l -40 14z" fill="#ffd166"/>
<!-- 기타 -->
<g transform="rotate(-18 480 660)">
  <ellipse cx="480" cy="690" rx="46" ry="56" fill="#b5651d"/>
  <ellipse cx="480" cy="640" rx="30" ry="30" fill="#b5651d"/>
  <circle cx="480" cy="678" r="16" fill="#4a2c0f"/>
  <rect x="474" y="520" width="12" height="110" fill="#6b3f1a"/>
  <rect x="466" y="500" width="28" height="30" rx="6" fill="#4a2c0f"/>
</g>
<!-- 모닥불 -->
<ellipse cx="600" cy="740" rx="170" ry="70" fill="url(#fireGlow)"/>
<rect x="520" y="720" width="160" height="26" rx="13" fill="#6b3f1a" transform="rotate(18 600 733)"/>
<rect x="520" y="720" width="160" height="26" rx="13" fill="#7a4a22" transform="rotate(-16 600 733)"/>
<path d="M600 560 Q 660 650 630 730 Q 600 750 570 730 Q 540 650 600 560 Z" fill="#ff9a3c"/>
<path d="M600 630 Q 630 680 618 730 Q 600 742 582 730 Q 570 680 600 630 Z" fill="#ffe066"/>
<g fill="#ffb347"><circle cx="570" cy="560" r="6"/><circle cx="628" cy="590" r="5"/><circle cx="600" cy="520" r="4"/></g>
<!-- 쿨러 -->
<rect x="70" y="745" width="150" height="95" rx="16" fill="#2fb7a5"/>
<rect x="70" y="745" width="150" height="30" rx="14" fill="#48d3c1"/>
<rect x="125" y="715" width="40" height="18" rx="8" fill="#1d8a7c"/>
<!-- 그루터기 + 랜턴 (줌아웃 초점: 880, 590) -->
<ellipse cx="880" cy="750" rx="98" ry="26" fill="#3b2a1e"/>
<rect x="800" y="688" width="160" height="70" rx="14" fill="#6b4a2f"/>
<ellipse cx="880" cy="688" rx="80" ry="22" fill="#8a6342"/>
<ellipse cx="880" cy="688" rx="56" ry="14" fill="#6f4d31"/>
<circle cx="880" cy="590" r="150" fill="url(#lanGlow)"/>
<!-- 랜턴 -->
<path d="M836 548 Q 880 490 924 548" fill="none" stroke="#c9c9c9" stroke-width="9" stroke-linecap="round"/>
<rect x="846" y="540" width="68" height="18" rx="7" fill="#3b3b3b"/>
<rect x="838" y="558" width="84" height="14" rx="6" fill="#4d4d4d"/>
<rect x="846" y="572" width="68" height="84" rx="16" fill="#ffd166"/>
<rect x="858" y="584" width="44" height="60" rx="10" fill="#fff3b0"/>
<rect x="880" y="574" width="5" height="80" fill="#4d4d4d" opacity=".55"/>
<rect x="846" y="656" width="68" height="18" rx="7" fill="#3b3b3b"/>
<rect x="854" y="674" width="52" height="12" rx="5" fill="#2f2f2f"/>
<path d="M880 616 q 14 16 0 28 q -14 -12 0 -28z" fill="#ff9a3c"/>
"""
    )


# ---------------------------------------------------------------- D4: 줌아웃 - 빗속의 우산
def scene_d4():
    rain = "".join(
        f'<line x1="{x}" y1="{y}" x2="{x-16}" y2="{y+46}" stroke="#d7e6ff" stroke-width="4" stroke-linecap="round" opacity=".55"/>'
        for x in range(40, 1280, 86)
        for y in range(20, 900, 150)
    )
    windows = "".join(
        f'<rect x="{x}" y="{y}" width="20" height="26" fill="#ffd166" opacity=".85"/>'
        for bx, by in [(60, 200), (240, 320), (960, 220), (1120, 360), (1040, 140)]
        for x in range(bx, bx + 90, 34)
        for y in range(by, by + 120, 52)
        if (x + y) % 3 != 0
    )
    return svg_wrap(
        f"""
<defs>
  <linearGradient id="rainSky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#3e4f73"/><stop offset="1" stop-color="#8598b8"/>
  </linearGradient>
  <linearGradient id="road4" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#3a4659"/><stop offset="1" stop-color="#222b3a"/>
  </linearGradient>
</defs>
<rect width="1280" height="960" fill="url(#rainSky)"/>
<!-- 건물 -->
<rect x="20" y="120" width="300" height="560" fill="#2d3b57"/>
<rect x="60" y="60" width="220" height="80" fill="#27344d"/>
{''.join(f'<rect x="{x}" y="{y}" width="20" height="26" fill="#ffd166" opacity=".85"/>' for bx, by in [(50, 190), (80, 250), (120, 330), (60, 420), (140, 480)] for x in [bx] for y in [by])}
<rect x="940" y="180" width="320" height="500" fill="#2a3852"/>
{''.join(f'<rect x="{x}" y="{y}" width="20" height="26" fill="#ffd166" opacity=".85"/>' for bx, by in [(980, 230), (1040, 230), (1100, 300), (1000, 360), (1140, 420), (960, 460)] for x in [bx] for y in [by])}
<!-- 가로등 -->
<rect x="150" y="300" width="14" height="460" fill="#1f2937"/>
<path d="M150 310 Q 190 280 230 300" fill="none" stroke="#1f2937" stroke-width="14" stroke-linecap="round"/>
<circle cx="235" cy="316" r="26" fill="#ffe08a" opacity=".9"/>
<circle cx="235" cy="316" r="70" fill="#ffe08a" opacity=".18"/>
<!-- 도로 -->
<rect x="0" y="660" width="1280" height="300" fill="url(#road4)"/>
<g fill="#cfdff5" opacity=".35">
  <ellipse cx="300" cy="840" rx="140" ry="24"/><ellipse cx="980" cy="860" rx="160" ry="26"/>
  <ellipse cx="680" cy="900" rx="120" ry="20"/>
</g>
{rain}
<!-- 사람(노란 우비) + 빨간 우산 (초점 560, 400 무렵) -->
<path d="M600 600 Q 560 720 574 800 L 646 800 Q 660 720 620 600 Z" fill="#ffd43b"/>
<rect x="582" y="790" width="28" height="70" rx="10" fill="#e8a400"/>
<rect x="614" y="790" width="28" height="70" rx="10" fill="#e8a400"/>
<circle cx="608" cy="570" r="34" fill="#ffd8b8"/>
<path d="M570 566 Q 608 520 646 566 Q 608 550 570 566Z" fill="#e8a400"/>
<line x1="616" y1="600" x2="640" y2="480" stroke="#4a2c0f" stroke-width="10" stroke-linecap="round"/>
<path d="M640 480 Q 640 510 626 520" fill="none" stroke="#4a2c0f" stroke-width="10" stroke-linecap="round"/>
<!-- 우산 캐노피 -->
<path d="M430 480 Q 442 300 632 296 Q 822 300 836 480 Q 788 452 744 480 Q 700 452 656 480 Q 612 452 568 480 Q 524 452 430 480 Z"
      fill="#ef3b4f"/>
<path d="M632 296 Q 560 360 540 468 M632 296 Q 590 380 590 466 M632 296 L632 470 M632 296 Q 674 380 674 466 M632 296 Q 716 360 720 468"
      stroke="#b81d31" stroke-width="7" fill="none" opacity=".8"/>
<circle cx="632" cy="292" r="16" fill="#ffd166"/>
<!-- 빨간 우산 물웅덩이 반영 -->
<ellipse cx="640" cy="872" rx="170" ry="26" fill="#ef3b4f" opacity=".28"/>
"""
    )


# ---------------------------------------------------------------- D5: 발상 전환 - 쥐를 잡아라 (컴퓨터 마우스)
def scene_d5():
    keys = "".join(
        f'<rect x="{430 + c*40}" y="{636 + r*26}" width="32" height="19" rx="5" fill="#94a3b8"/>'
        for r in range(3) for c in range(9)
    )
    return svg_wrap(
        f"""
<defs>
  <linearGradient id="wall5" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffe9c7"/><stop offset="1" stop-color="#f7d7a8"/>
  </linearGradient>
  <linearGradient id="desk5" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#c88a5e"/><stop offset="1" stop-color="#9c6540"/>
  </linearGradient>
</defs>
<rect width="1280" height="590" fill="url(#wall5)"/>
<rect x="0" y="560" width="1280" height="400" fill="url(#desk5)"/>
<rect x="0" y="560" width="1280" height="20" fill="#e0a878"/>
<line x1="0" y1="730" x2="1280" y2="730" stroke="#8a5735" stroke-width="4" opacity=".5"/>
<!-- 벽 선반 -->
<rect x="880" y="200" width="330" height="20" rx="8" fill="#b97850"/>
<rect x="910" y="120" width="52" height="80" rx="8" fill="#6d5dfc"/>
<rect x="970" y="140" width="52" height="60" rx="8" fill="#2fb7a5"/>
<circle cx="1100" cy="158" r="40" fill="#ff9fb2"/>
<path d="M1070 168 q 30 30 60 0" stroke="#e8638f" stroke-width="8" fill="none"/>
<!-- 모니터 -->
<rect x="430" y="150" width="420" height="300" rx="22" fill="#1f2937"/>
<rect x="452" y="172" width="376" height="240" rx="12" fill="#0f172a"/>
<rect x="486" y="316" width="40" height="66" rx="6" fill="#38bdf8"/>
<rect x="546" y="280" width="40" height="102" rx="6" fill="#f472b6"/>
<rect x="606" y="248" width="40" height="134" rx="6" fill="#facc15"/>
<rect x="666" y="300" width="40" height="82" rx="6" fill="#34d399"/>
<rect x="726" y="262" width="40" height="120" rx="6" fill="#fb923c"/>
<circle cx="640" cy="440" r="10" fill="#94a3b8"/>
<rect x="580" y="470" width="120" height="20" rx="8" fill="#475569"/>
<rect x="540" y="490" width="200" height="18" rx="9" fill="#334155"/>
<!-- 키보드 -->
<rect x="400" y="620" width="410" height="120" rx="18" fill="#e2e8f0"/>
<rect x="400" y="620" width="410" height="120" rx="18" fill="none" stroke="#cbd5e1" stroke-width="6"/>
{keys}
<rect x="540" y="714" width="130" height="18" rx="6" fill="#cbd5e1"/>
<!-- 마우스 패드 + 컴퓨터 마우스 (정답: 978, 730) -->
<rect x="860" y="640" width="240" height="170" rx="26" fill="#6d5dfc"/>
<rect x="860" y="640" width="240" height="170" rx="26" fill="none" stroke="#a99bff" stroke-width="6"/>
<path d="M978 664 Q 930 560 850 420 Q 820 370 780 360" fill="none" stroke="#334155" stroke-width="8" stroke-linecap="round"/>
<ellipse cx="978" cy="732" rx="56" ry="76" fill="#f8fafc"/>
<ellipse cx="978" cy="732" rx="56" ry="76" fill="none" stroke="#cbd5e1" stroke-width="6"/>
<line x1="978" y1="658" x2="978" y2="706" stroke="#cbd5e1" stroke-width="6"/>
<rect x="968" y="672" width="20" height="30" rx="9" fill="#94a3b8"/>
<path d="M936 700 Q 978 690 1020 700" stroke="#e2e8f0" stroke-width="4" fill="none"/>
<!-- 접시 위 치즈 -->
<ellipse cx="220" cy="812" rx="120" ry="34" fill="#f8fafc"/>
<ellipse cx="220" cy="806" rx="98" ry="24" fill="#e2e8f0"/>
<path d="M140 790 L 300 790 L 292 704 L 212 722 Z" fill="#ffd43b"/>
<path d="M140 790 L 300 790 L 292 704 L 212 722 Z" fill="none" stroke="#f0b400" stroke-width="5"/>
<circle cx="212" cy="762" r="11" fill="#f0b400"/><circle cx="262" cy="772" r="8" fill="#f0b400"/>
<circle cx="248" cy="736" r="6" fill="#f0b400"/>
<!-- 커피 머그 -->
<rect x="110" y="600" width="90" height="86" rx="16" fill="#ffffff"/>
<path d="M200 620 q 40 8 0 46" fill="none" stroke="#cbd5e1" stroke-width="12"/>
<ellipse cx="155" cy="606" rx="40" ry="10" fill="#8b5e3c"/>
<path d="M132 560 q -10 -20 6 -38 M172 560 q 12 -22 -4 -40" stroke="#d1d5db" stroke-width="6" fill="none" stroke-linecap="round"/>
"""
    )


# ---------------------------------------------------------------- H1: 모순 - 뙤약볕 해변의 눈사람
def scene_h1():
    import math
    rays = "".join(
        f'<line x1="{1090 + 110*math.cos(math.radians(a)):.1f}" y1="{150 + 110*math.sin(math.radians(a)):.1f}" '
        f'x2="{1090 + 152*math.cos(math.radians(a)):.1f}" y2="{150 + 152*math.sin(math.radians(a)):.1f}" '
        f'stroke="#ffb703" stroke-width="13" stroke-linecap="round"/>'
        for a in range(0, 360, 40)
    )
    stripes = "".join(
        f'<path d="M270 430 L {270 + 210*math.cos(math.radians(a)):.1f} {430 + 120*math.sin(math.radians(a)):.1f} L {270 + 210*math.cos(math.radians(a+30)):.1f} {430 + 120*math.sin(math.radians(a+30)):.1f} Z" fill="{"#ef3b4f" if (a//30)%2==0 else "#ffffff"}"/>'
        for a in range(180, 360, 30)
    )
    return svg_wrap(
        f"""
<defs>
  <linearGradient id="beachSky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#5fc4ff"/><stop offset="1" stop-color="#d9f4ff"/>
  </linearGradient>
  <linearGradient id="seaH1" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#2196e0"/><stop offset="1" stop-color="#5bc8f5"/>
  </linearGradient>
  <linearGradient id="sandH1" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffe393"/><stop offset="1" stop-color="#f5cd6b"/>
  </linearGradient>
  <linearGradient id="snowH1" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#dbeafe"/>
  </linearGradient>
</defs>
<rect width="1280" height="390" fill="url(#beachSky)"/>
{rays}
<circle cx="1090" cy="150" r="92" fill="#ffe066"/>
<path d="M320 150 q 22 -20 44 0 q 22 -20 44 0" stroke="#475569" stroke-width="6" fill="none" stroke-linecap="round"/>
<path d="M520 210 q 18 -16 36 0 q 18 -16 36 0" stroke="#475569" stroke-width="5" fill="none" stroke-linecap="round"/>
<rect x="0" y="380" width="1280" height="170" fill="url(#seaH1)"/>
<g stroke="#bff0ff" stroke-width="7" fill="none" stroke-linecap="round" opacity=".8">
  <path d="M120 440 q 30 -16 60 0 q 30 16 60 0"/>
  <path d="M720 470 q 30 -16 60 0 q 30 16 60 0"/>
  <path d="M1050 430 q 26 -14 52 0 q 26 14 52 0"/>
</g>
<rect x="0" y="540" width="1280" height="420" fill="url(#sandH1)"/>
<path d="M0 540 Q 320 520 640 540 Q 960 560 1280 540 L1280 560 L0 560 Z" fill="#fff3c4" opacity=".8"/>
<g fill="#e8b84f" opacity=".7">
  <circle cx="120" cy="880" r="5"/><circle cx="500" cy="900" r="5"/><circle cx="640" cy="800" r="4"/>
  <circle cx="1120" cy="880" r="5"/><circle cx="760" cy="910" r="4"/><circle cx="360" cy="820" r="4"/>
</g>
<!-- 파라솔 -->
<rect x="264" y="420" width="14" height="320" rx="6" fill="#b97850"/>
{stripes}
<path d="M60 430 Q 270 300 480 430 Z" fill="none" stroke="#cbd5e1" stroke-width="4" opacity=".4"/>
<!-- 모래성 -->
<rect x="360" y="680" width="190" height="90" rx="6" fill="#e0b45f"/>
<rect x="380" y="620" width="54" height="120" rx="4" fill="#d6a64e"/>
<rect x="476" y="640" width="54" height="100" rx="4" fill="#d6a64e"/>
<path d="M360 680 L 380 640 L 407 680 Z M476 640 L 503 600 L 530 640 Z" fill="#d6a64e"/>
<circle cx="455" cy="760" r="22" fill="#b8863c"/>
<path d="M380 620 l 27 -30 l 27 30z" fill="#ef3b4f"/>
<!-- 공 -->
<circle cx="170" cy="760" r="52" fill="#ffffff"/>
<path d="M170 708 A 52 52 0 0 1 170 812 Z" fill="#38bdf8"/>
<path d="M170 760 L 215 730 A 52 52 0 0 1 206 806 Z" fill="#ef3b4f"/>
<path d="M170 760 L 125 790 A 52 52 0 0 0 170 812 Z" fill="#facc15"/>
<!-- 눈사람 (모순: 뙤약볕 해변에 녹지 않고 있음) -->
<ellipse cx="900" cy="800" rx="140" ry="30" fill="#d9a94e" opacity=".55"/>
<circle cx="900" cy="728" r="112" fill="url(#snowH1)"/>
<circle cx="900" cy="562" r="86" fill="url(#snowH1)"/>
<circle cx="900" cy="430" r="66" fill="url(#snowH1)"/>
<!-- 팔 -->
<path d="M818 548 L 728 500 M728 500 l -26 -18 M728 500 l -22 8" stroke="#7c4a1e" stroke-width="10" stroke-linecap="round" fill="none"/>
<path d="M982 548 L 1062 500 M1062 500 l 24 -20 M1062 500 l 24 10" stroke="#7c4a1e" stroke-width="10" stroke-linecap="round" fill="none"/>
<!-- 모자 -->
<rect x="842" y="328" width="116" height="74" rx="8" fill="#1f2937"/>
<rect x="812" y="392" width="176" height="20" rx="10" fill="#111827"/>
<!-- 얼굴 -->
<circle cx="874" cy="420" r="8" fill="#1f2937"/><circle cx="926" cy="420" r="8" fill="#1f2937"/>
<path d="M900 432 L 966 448 L 900 462 Z" fill="#ff8a00"/>
<g fill="#1f2937">
  <circle cx="878" cy="472" r="5"/><circle cx="890" cy="482" r="5"/><circle cx="904" cy="486" r="5"/>
  <circle cx="918" cy="482" r="5"/><circle cx="930" cy="472" r="5"/>
</g>
<!-- 스카프 -->
<path d="M838 494 Q 900 524 962 494 L 962 524 Q 900 554 838 524 Z" fill="#ef3b4f"/>
<path d="M942 520 L 972 600 L 944 606 L 924 530 Z" fill="#d92b40"/>
<!-- 단추 -->
<circle cx="900" cy="550" r="9" fill="#1f2937"/><circle cx="900" cy="592" r="9" fill="#1f2937"/>
<circle cx="900" cy="700" r="10" fill="#1f2937"/><circle cx="900" cy="744" r="10" fill="#1f2937"/>
<!-- 선글라스 (장난) -->
<path d="M858 412 h 34 v 18 h -34 z M908 412 h 34 v 18 h -34 z" fill="#111827" opacity=".0"/>
<path d="M846 436 Q 856 424 900 430" stroke="#ffffff" stroke-width="0" fill="none"/>
<circle cx="836" cy="700" r="16" fill="#ffffff" opacity=".65"/>
<circle cx="960" cy="660" r="10" fill="#ffffff" opacity=".55"/>
"""
    )


# ---------------------------------------------------------------- H2: 줌아웃 - 해바라기
def scene_h2():
    import math

    def sunflower(cx, cy, r, petals=16, rot=0):
        out = []
        for i in range(petals):
            a = rot + i * 360 / petals
            out.append(
                f'<ellipse cx="{cx + (r*0.78)*math.cos(math.radians(a)):.1f}" '
                f'cy="{cy + (r*0.78)*math.sin(math.radians(a)):.1f}" rx="{r*0.52:.1f}" ry="{r*0.22:.1f}" '
                f'fill="#ffd43b" transform="rotate({a:.1f} {cx + (r*0.78)*math.cos(math.radians(a)):.1f} {cy + (r*0.78)*math.sin(math.radians(a)):.1f})"/>'
            )
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.46:.1f}" fill="#8b5a2b"/>')
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r*0.38:.1f}" fill="#6b3f1a"/>')
        seeds = []
        for i in range(26):
            sa = i * 137.5
            sr = r * 0.36 * math.sqrt(i / 26)
            seeds.append(
                f'<circle cx="{cx + sr*math.cos(math.radians(sa)):.1f}" cy="{cy + sr*math.sin(math.radians(sa)):.1f}" r="{max(2.5, r*0.035):.1f}" fill="#c98a3c"/>'
            )
        return "".join(out) + "".join(seeds)

    return svg_wrap(
        f"""
<defs>
  <linearGradient id="skyH2" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#aee3ff"/><stop offset="1" stop-color="#eefaff"/>
  </linearGradient>
  <linearGradient id="grassH2" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#8ed36f"/><stop offset="1" stop-color="#4fa84a"/>
  </linearGradient>
</defs>
<rect width="1280" height="600" fill="url(#skyH2)"/>
<circle cx="150" cy="130" r="70" fill="#ffe066" opacity=".9"/>
<ellipse cx="980" cy="150" rx="100" ry="32" fill="#ffffff" opacity=".9"/>
<ellipse cx="1080" cy="170" rx="70" ry="26" fill="#ffffff" opacity=".9"/>
<!-- 울타리 -->
<g fill="#ffffff" stroke="#cfe0ea" stroke-width="4">
  {''.join(f'<rect x="{x}" y="500" width="44" height="110" rx="8"/>' for x in range(0, 1280, 86))}
  <rect x="0" y="540" width="1280" height="16"/>
  <rect x="0" y="580" width="1280" height="16"/>
</g>
<rect x="0" y="600" width="1280" height="360" fill="url(#grassH2)"/>
<g stroke="#3f8f3c" stroke-width="5" stroke-linecap="round" opacity=".7">
  <path d="M100 880 l 12 -28 l 12 28"/><path d="M420 910 l 12 -28 l 12 28"/>
  <path d="M900 900 l 12 -28 l 12 28"/><path d="M1160 850 l 12 -28 l 12 28"/>
</g>
<!-- 작은 해바라기들 -->
<line x1="280" y1="500" x2="280" y2="880" stroke="#3f8f3c" stroke-width="16"/>
<path d="M280 720 q -70 -20 -96 -70 q 70 0 96 44z" fill="#4fa84a"/>
{sunflower(280, 480, 96, 14, 8)}
<line x1="1020" y1="520" x2="1020" y2="880" stroke="#3f8f3c" stroke-width="16"/>
<path d="M1020 740 q 74 -18 100 -68 q -74 0 -100 42z" fill="#4fa84a"/>
{sunflower(1020, 500, 90, 14, 4)}
<!-- 큰 해바라기 (초점: 640, 360) -->
<line x1="640" y1="420" x2="640" y2="900" stroke="#3f8f3c" stroke-width="24"/>
<path d="M640 700 q -120 -30 -168 -116 q 120 0 168 78z" fill="#4fa84a"/>
<path d="M640 760 q 120 -24 168 -110 q -120 0 -168 76z" fill="#4fa84a"/>
{sunflower(640, 360, 176, 18, 0)}
<!-- 나비 -->
<g transform="rotate(-20 880 260)">
  <ellipse cx="860" cy="255" rx="24" ry="18" fill="#ff9fb2"/>
  <ellipse cx="900" cy="255" rx="24" ry="18" fill="#ff9fb2"/>
  <rect x="877" y="244" width="6" height="34" rx="3" fill="#4a2c0f"/>
</g>
"""
    )


# ---------------------------------------------------------------- H3: 발상 전환 - 바다 (창밖)
def scene_h3():
    return svg_wrap(
        """
<defs>
  <linearGradient id="wallH3" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fbeed8"/><stop offset="1" stop-color="#f0d9b5"/>
  </linearGradient>
  <linearGradient id="floorH3" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#c88a5e"/><stop offset="1" stop-color="#9c6540"/>
  </linearGradient>
  <linearGradient id="seaH3" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1f8fe0"/><stop offset="1" stop-color="#66d0ff"/>
  </linearGradient>
</defs>
<rect width="1280" height="780" fill="url(#wallH3)"/>
<rect x="0" y="780" width="1280" height="180" fill="url(#floorH3)"/>
<rect x="0" y="700" width="1280" height="24" fill="#d9a878"/>
<!-- 액자(빈 풍경 원) -->
<rect x="60" y="120" width="120" height="150" rx="10" fill="#e6d3b3" stroke="#b97850" stroke-width="10"/>
<!-- 창문 밖: 바다 (정답 구역) -->
<rect x="760" y="140" width="450" height="520" rx="16" fill="#aee3ff"/>
<circle cx="1080" cy="220" r="54" fill="#ffe066"/>
<ellipse cx="890" cy="230" rx="64" ry="20" fill="#ffffff" opacity=".9"/>
<rect x="760" y="470" width="450" height="190" fill="url(#seaH3)"/>
<g stroke="#c7f0ff" stroke-width="6" fill="none" stroke-linecap="round" opacity=".8">
  <path d="M800 520 q 24 -14 48 0 q 24 14 48 0"/>
  <path d="M960 560 q 24 -14 48 0 q 24 14 48 0"/>
  <path d="M1080 510 q 24 -14 48 0 q 24 14 48 0"/>
  <path d="M860 600 q 24 -14 48 0 q 24 14 48 0"/>
</g>
<path d="M1010 500 l 40 -54 l 40 54 z" fill="#ffffff"/>
<rect x="1046" y="500" width="6" height="34" fill="#b97850"/>
<path d="M900 630 q 30 -14 60 0 q -30 14 -60 0z" fill="#ffffff" opacity=".5"/>
<!-- 창문 프레임 -->
<rect x="760" y="140" width="450" height="520" rx="16" fill="none" stroke="#ffffff" stroke-width="22"/>
<rect x="760" y="140" width="450" height="520" rx="16" fill="none" stroke="#b8c7d6" stroke-width="5"/>
<line x1="985" y1="150" x2="985" y2="650" stroke="#ffffff" stroke-width="14"/>
<line x1="770" y1="395" x2="1200" y2="395" stroke="#ffffff" stroke-width="14"/>
<rect x="730" y="655" width="510" height="30" rx="12" fill="#ffffff"/>
<!-- 양동이 -->
<path d="M200 600 L 420 600 L 392 780 Q 310 802 228 780 Z" fill="#b97850"/>
<path d="M200 600 L 420 600 L 412 660 L 208 660 Z" fill="#c98a5e"/>
<rect x="210" y="640" width="200" height="16" fill="#94a3b8"/>
<rect x="220" y="740" width="180" height="16" fill="#94a3b8"/>
<path d="M200 604 Q 310 460 420 604" fill="none" stroke="#7a4f31" stroke-width="14" stroke-linecap="round"/>
<ellipse cx="310" cy="600" rx="108" ry="20" fill="#8b5e3c"/>
<ellipse cx="310" cy="600" rx="82" ry="12" fill="#6b4426"/>
<!-- 작은 탁자 + 컵 -->
<rect x="490" y="700" width="210" height="20" rx="8" fill="#b97850"/>
<rect x="510" y="720" width="16" height="90" fill="#9c6540"/>
<rect x="664" y="720" width="16" height="90" fill="#9c6540"/>
<path d="M552 640 L 636 640 L 624 704 Q 594 714 564 704 Z" fill="#d9f1ff" opacity=".95"/>
<path d="M558 672 L 630 672 L 624 704 Q 594 714 564 704 Z" fill="#7cc4ff"/>
<ellipse cx="594" cy="640" rx="42" ry="9" fill="#eaf7ff" stroke="#a9d4f2" stroke-width="4"/>
<!-- 커튼 -->
<path d="M730 130 Q 780 320 730 660 L 700 660 Q 730 380 700 130 Z" fill="#ff9fb2"/>
<rect x="690" y="116" width="520" height="16" rx="8" fill="#b97850"/>
<!-- 화분 -->
<rect x="140" y="420" width="90" height="90" rx="14" fill="#e07a5f"/>
<path d="M185 420 q -70 -50 -40 -120 q 50 40 40 120z" fill="#4fa84a"/>
<path d="M185 420 q 70 -40 50 -110 q -60 30 -50 110z" fill="#6bc25e"/>
"""
    )


# ---------------------------------------------------------------- 허브 코너 썸네일 3종 (640×480)
def thumb_wrap(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="480" viewBox="0 0 640 480">{DEFS_COMMON}{body}</svg>'


def thumb_c1():
    return thumb_wrap(
        """
<defs>
  <linearGradient id="t1bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#2a125e"/><stop offset=".55" stop-color="#5b21b6"/><stop offset="1" stop-color="#0e7490"/>
  </linearGradient>
  <radialGradient id="t1glow" cx=".5" cy=".5" r=".5">
    <stop offset="0" stop-color="#67e8f9" stop-opacity=".55"/><stop offset="1" stop-color="#67e8f9" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect width="640" height="480" fill="url(#t1bg)"/>
<circle cx="320" cy="240" r="230" fill="url(#t1glow)"/>
<g opacity=".8" fill="#ffffff">
  <circle cx="70" cy="70" r="4"/><circle cx="560" cy="90" r="5"/><circle cx="520" cy="400" r="4"/>
  <circle cx="110" cy="390" r="3"/><circle cx="480" cy="54" r="3"/>
</g>
<!-- 미니 장면 (오리 + 공룡 그림자) -->
<rect x="120" y="120" width="400" height="240" rx="36" fill="#bde9ff"/>
<rect x="120" y="290" width="400" height="70" rx="0" fill="#6bc25e"/>
<clipPath id="t1clip"><rect x="120" y="120" width="400" height="240" rx="36"/></clipPath>
<g clip-path="url(#t1clip)">
  <circle cx="170" cy="170" r="26" fill="#ffe066"/>
  <ellipse cx="232" cy="300" rx="42" ry="30" fill="#ffd43b"/>
  <circle cx="268" cy="266" r="24" fill="#ffd43b"/>
  <path d="M288 262 L 314 270 L 288 278 Z" fill="#ff8a00"/>
  <circle cx="272" cy="260" r="4" fill="#1f2937"/>
  <g fill="#14532d" opacity=".45">
    <ellipse cx="390" cy="332" rx="54" ry="25"/>
    <path d="M360 326 Q 334 290 326 254 Q 322 236 335 234 Q 348 236 352 258 Q 364 292 392 314 Z"/>
    <ellipse cx="330" cy="244" rx="22" ry="15"/>
    <path d="M436 326 Q 478 314 500 302 Q 510 310 494 324 Q 464 340 438 346 Z"/>
    <rect x="358" y="344" width="12" height="26" rx="5"/>
    <rect x="392" y="344" width="12" height="26" rx="5"/>
  </g>
</g>
<!-- 돋보기 -->
<circle cx="400" cy="250" r="82" fill="none" stroke="#67e8f9" stroke-width="16"/>
<circle cx="400" cy="250" r="82" fill="#67e8f9" opacity=".12"/>
<line x1="458" y1="310" x2="540" y2="398" stroke="#22d3ee" stroke-width="24" stroke-linecap="round"/>
<circle cx="400" cy="250" r="96" fill="none" stroke="#a5f3fc" stroke-width="3" opacity=".7"/>
<text x="320" y="446" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="34" fill="#fef08a">1 SEC SNAP!</text>
"""
    )


def thumb_c2():
    rungs = "".join(
        f'<rect x="212" y="{150 + i*56}" width="216" height="18" rx="9" fill="url(#t2rung{i%3})"/>'
        for i in range(6)
    )
    return thumb_wrap(
        f"""
<defs>
  <linearGradient id="t2bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#0b0724"/><stop offset=".5" stop-color="#3b0a5c"/><stop offset="1" stop-color="#0b2a5c"/>
  </linearGradient>
  <linearGradient id="rail" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#f472b6"/>
  </linearGradient>
  <linearGradient id="t2rung0" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fde047"/><stop offset="1" stop-color="#fb923c"/></linearGradient>
  <linearGradient id="t2rung1" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#f472b6"/><stop offset="1" stop-color="#a855f7"/></linearGradient>
  <linearGradient id="t2rung2" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#4ade80"/></linearGradient>
  <filter id="nGlow" x="-40%" y="-40%" width="180%" height="180%">
    <feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
<rect width="640" height="480" fill="url(#t2bg)"/>
<circle cx="320" cy="240" r="210" fill="#a855f7" opacity=".18"/>
<g fill="#ffffff" opacity=".8">
  <circle cx="80" cy="90" r="4"/><circle cx="560" cy="120" r="4"/><circle cx="110" cy="380" r="3"/>
  <circle cx="530" cy="420" r="3"/><circle cx="440" cy="70" r="3"/>
</g>
<g filter="url(#nGlow)">
  <rect x="196" y="74" width="30" height="340" rx="15" fill="url(#rail)"/>
  <rect x="414" y="74" width="30" height="340" rx="15" fill="url(#rail)"/>
  {rungs}
</g>
<g filter="url(#nGlow)">
  <circle cx="320" cy="108" r="26" fill="#fde047"/>
  <path d="M300 108 l 40 0 M320 88 l 0 40" stroke="#fb923c" stroke-width="8" stroke-linecap="round"/>
  <circle cx="250" cy="400" r="12" fill="#22d3ee"/>
  <circle cx="390" cy="400" r="12" fill="#f472b6"/>
</g>
<text x="320" y="452" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="28" fill="#67e8f9">♪ ♪ ♪</text>
"""
    )


def thumb_c3():
    return thumb_wrap(
        """
<defs>
  <linearGradient id="t3bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#1e1b4b"/><stop offset=".55" stop-color="#4c1d95"/><stop offset="1" stop-color="#831843"/>
  </linearGradient>
</defs>
<rect width="640" height="480" fill="url(#t3bg)"/>
<g fill="#ffffff" opacity=".8">
  <circle cx="70" cy="80" r="4"/><circle cx="560" cy="100" r="5"/><circle cx="90" cy="400" r="3"/><circle cx="550" cy="420" r="3"/>
</g>
<!-- 카드 3장: 고양이 · 여우 · 감자 -->
<g transform="rotate(-8 170 250)">
  <rect x="70" y="130" width="200" height="250" rx="26" fill="#fde68a"/>
  <rect x="70" y="130" width="200" height="60" rx="26" fill="#fbbf24"/>
  <path d="M110 220 L 100 168 L 148 196 Z M230 220 L 240 168 L 192 196 Z" fill="#fb923c"/>
  <circle cx="170" cy="246" r="66" fill="#fb923c"/>
  <circle cx="146" cy="238" r="8" fill="#1f2937"/><circle cx="194" cy="238" r="8" fill="#1f2937"/>
  <path d="M162 258 L 170 266 L 178 258 Z" fill="#1f2937"/>
  <path d="M140 272 q 30 22 60 0" stroke="#1f2937" stroke-width="6" fill="none" stroke-linecap="round"/>
  <circle cx="122" cy="262" r="10" fill="#f472b6" opacity=".7"/><circle cx="218" cy="262" r="10" fill="#f472b6" opacity=".7"/>
  <path d="M104 246 l -30 -8 M104 258 l -30 6 M236 246 l 30 -8 M236 258 l 30 6" stroke="#1f2937" stroke-width="5" stroke-linecap="round"/>
</g>
<g>
  <rect x="220" y="110" width="200" height="270" rx="26" fill="#bfdbfe"/>
  <rect x="220" y="110" width="200" height="60" rx="26" fill="#60a5fa"/>
  <path d="M250 214 L 244 156 L 296 186 Z M390 214 L 396 156 L 344 186 Z" fill="#ef4444"/>
  <circle cx="320" cy="240" r="70" fill="#f97316"/>
  <path d="M270 270 Q 320 316 370 270 Q 320 292 270 270Z" fill="#fff7ed"/>
  <circle cx="292" cy="230" r="9" fill="#1f2937"/><circle cx="348" cy="230" r="9" fill="#1f2937"/>
  <path d="M312 252 L 320 262 L 328 252 Z" fill="#1f2937"/>
  <circle cx="276" cy="262" r="9" fill="#fda4af" opacity=".7"/><circle cx="364" cy="262" r="9" fill="#fda4af" opacity=".7"/>
</g>
<g transform="rotate(8 470 250)">
  <rect x="370" y="130" width="200" height="250" rx="26" fill="#d9f99d"/>
  <rect x="370" y="130" width="200" height="60" rx="26" fill="#84cc16"/>
  <ellipse cx="470" cy="252" rx="72" ry="58" fill="#fcd34d"/>
  <ellipse cx="446" cy="240" rx="8" ry="10" fill="#1f2937"/><ellipse cx="494" cy="240" rx="8" ry="10" fill="#1f2937"/>
  <path d="M458 266 q 12 12 24 0" stroke="#1f2937" stroke-width="6" fill="none" stroke-linecap="round"/>
  <circle cx="426" cy="262" r="10" fill="#f472b6" opacity=".6"/><circle cx="514" cy="262" r="10" fill="#f472b6" opacity=".6"/>
  <circle cx="440" cy="220" r="5" fill="#b45309" opacity=".6"/><circle cx="502" cy="284" r="5" fill="#b45309" opacity=".6"/>
  <circle cx="496" cy="214" r="4" fill="#b45309" opacity=".6"/>
  <path d="M440 200 q 30 -18 60 -2" stroke="#16a34a" stroke-width="8" fill="none" stroke-linecap="round"/>
</g>
<text x="320" y="436" text-anchor="middle" font-family="Arial, sans-serif" font-weight="900" font-size="28" fill="#fbcfe8">WHO ARE YOU?</text>
"""
    )


SCENES = [
    ("bs-d1.webp", scene_d1, W, H),
    ("bs-d2.webp", scene_d2, W, H),
    ("bs-d3.webp", scene_d3, 1920, 1440),
    ("bs-d4.webp", scene_d4, 1920, 1440),
    ("bs-d5.webp", scene_d5, W, H),
    ("bs-h1.webp", scene_h1, W, H),
    ("bs-h2.webp", scene_h2, 1920, 1440),
    ("bs-h3.webp", scene_h3, W, H),
    ("thumb-corner1.webp", thumb_c1, 640, 480),
    ("thumb-corner2.webp", thumb_c2, 640, 480),
    ("thumb-corner3.webp", thumb_c3, 640, 480),
]


def main():
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for name, fn, w, h in SCENES:
            svg = fn()
            html = (
                "<!doctype html><html><head><style>html,body{margin:0;padding:0;background:#fff;}"
                "svg{display:block;width:100vw;height:100vh}</style></head><body>"
                + svg
                + "</body></html>"
            )
            page.set_viewport_size({"width": w, "height": h})
            page.set_content(html, wait_until="load")
            # 1920×1440(줌아웃 3종)은 원본 SVG 비율 유지를 위해 CSS 스케일로 채운다
            page.evaluate("(dims) => { const s = document.querySelector('svg'); s.style.width = dims[0] + 'px'; s.style.height = dims[1] + 'px'; s.setAttribute('width', dims[0]); s.setAttribute('height', dims[1]); }", [w, h])
            png = page.screenshot(type="png", clip={"x": 0, "y": 0, "width": w, "height": h})
            im = Image.open(io.BytesIO(png)).convert("RGB")
            out = os.path.join(OUT_DIR, name)
            im.save(out, "WEBP", quality=84, method=6)
            kb = os.path.getsize(out) / 1024
            results.append((name, w, h, round(kb, 1)))
        browser.close()
    for r in results:
        print(f"{r[0]:24s} {r[1]}x{r[2]}  {r[3]} KB")


if __name__ == "__main__":
    main()
