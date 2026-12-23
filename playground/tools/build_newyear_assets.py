#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""「보기왕 새해 덕담 카드 메이커」 표정 자산 6종 빌드 (2026-12-23)

· 원본: 기존 보기왕 OGQ v2 24종 자산(work_bogeyking/ogq_v2/NN.png, 740×640 RGBA) — 새 작화 0장.
  하단 캡션 밴드(문구)만 잘라내고 캐릭터 원화만 640×640 투명 WebP로 정규화한다.
· 매핑(기존 24종 → 명세 v1.1 6표정 ID):
    confident_thumb ← 01 (굿샷! · 엄지척)
    happy_bogey     ← 03 (나이스파 · 해맑은 웃음)
    cheeky_grin     ← 07 (ㅋㅋㅋ · 장난기 웃음)
    warm_heart      ← 08 (감사합니다! · 하트)
    sparkle_fight   ← 13 (버디! · 눈 반짝)
    polite_bow      ← 23 (수고하셨습니다! · 두 손 모아 인사)
· 출력: playground/assets/newyear/expr-<id>.webp (640×640 RGBA, 투명)
실행:
  python3 playground/tools/build_newyear_assets.py
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
WORKSPACE = os.path.normpath(os.path.join(REPO_ROOT, "..", ".."))
SRC_DIR = os.path.join(WORKSPACE, "work_bogeyking", "ogq_v2")
OUT_DIR = os.path.join(REPO_ROOT, "playground", "assets", "newyear")

MAP = [
    ("confident_thumb", 1, "굿샷! 엄지척"),
    ("happy_bogey", 3, "나이스파 해맑은 웃음"),
    ("cheeky_grin", 7, "ㅋㅋㅋ 장난기 웃음"),
    ("warm_heart", 8, "감사합니다! 하트"),
    ("sparkle_fight", 13, "버디! 눈 반짝"),
    ("polite_bow", 23, "수고하셨습니다! 정중한 인사"),
]

# 23번은 손과 캡션 밴드가 붙어 있어(알파 공백 없음) 캡션 시작 행을 직접 자른다.
HARD_CUT = {23: 519}


def art_crop(img):
    """하단 캡션 밴드를 제외한 캐릭터 영역만 tight crop."""
    a = np.array(img)[:, :, 3]
    H = a.shape[0]
    rows = (a > 20).sum(axis=1)
    nz = np.where(rows > 0)[0]
    # 400~560 사이에서 가장 큰 알파 공백 구간을 찾아 그 중앙에서 자른다.
    cut = None
    prev = nz[0]
    best_gap = None
    for y in nz[1:]:
        if y - prev > 6 and 390 <= prev <= 560:
            gap = y - prev
            if best_gap is None or gap > best_gap[0]:
                best_gap = (gap, prev, y)
        prev = y
    if best_gap is not None:
        cut = (best_gap[1] + best_gap[2]) // 2
    return cut


def build():
    os.makedirs(OUT_DIR, exist_ok=True)
    report = []
    for expr_id, num, caption in MAP:
        src = os.path.join(SRC_DIR, f"{num:02d}.png")
        img = Image.open(src).convert("RGBA")
        a = np.array(img)[:, :, 3]
        cut = HARD_CUT.get(num) or art_crop(img) or (img.height - 110)
        art = img.crop((0, 0, img.width, cut))
        aa = np.array(art)[:, :, 3]
        ys, xs = np.where(aa > 20)
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        tight = art.crop((x0, y0, x1, y1))
        w, h = tight.size
        # 640×640 투명 캔버스에 600px 한도로 비율 유지 정규화 (수평 중앙)
        scale = min(600.0 / w, 600.0 / h)
        nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
        resized = tight.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new("RGBA", (640, 640), (0, 0, 0, 0))
        ox = (640 - nw) // 2
        oy = (640 - nh) // 2
        canvas.alpha_composite(resized, (ox, oy))
        out = os.path.join(OUT_DIR, f"expr-{expr_id}.webp")
        canvas.save(out, "WEBP", quality=94, method=6)
        report.append((expr_id, num, caption, cut, (w, h), (nw, nh), os.path.getsize(out)))
    for r in report:
        print(f"{r[0]:15s} ← {r[1]:02d}.png ({r[2]}) cut={r[3]} tight={r[4]} → {r[5]} size={r[6]}B")
    return report


if __name__ == "__main__":
    build()
