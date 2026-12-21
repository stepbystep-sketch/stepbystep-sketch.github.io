#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""제미나이 v1.3 30문제(실물 이미지 30장 + 실측 좌표 + 힌트 정정)를 brain-levels.js에 통합 (피클, 2026-12-21)

입력: tools/source/brain-levels-v1.3-30-verified.json (공용 Drive 1ikOo0kNv1-_NyHBWWXlmf11jwlOO2nu7)
      playground/assets/brain/bs-01.webp ~ bs-30.webp (1280x960 WebP, 실물 확인)
      brain-levels.js (GEMINI_V11_START / GEMINI_V11_END 마커)
출력: brain-levels.js 마커 블록 갱신 + tools/gemini-v13-normalized.json

v1.3 반영(제미나이 296행 정정): bs-01 힌트 '벤치 왼쪽에 ~', bs-07 힌트 '가운데 오아시스 물 위에 ~', bs-15 레터박스 메모(note)

피클 교차 실측 보정(2026-12-21, 실물 이미지 대조)
  · 모순 탭 10문항 answerPolygon을 실물 이미지 위에 다시 그려 대조 → 3문항 보정(v1.3 원좌표는 오버레이 PNG와는 일치)
      bs-02: 정상 파라솔(파란 우산) 그림자까지 포함하던 박스를 모순 부위(빨간 우산 그림자)만으로 축소
      bs-03: 거꾸로 우산 오른쪽 끝·아래 꼭짓점이 박스 밖으로 나와 있어 확장
      bs-06: 위로 솟는 찻물을 감싸던 사각형에서 빈 벽면을 걷어내고 찻물 흐름을 따라가는 다각형으로 조정
  · 30문제 전부 ready:true · verifiedAfterImageGen:true · polygonStatus:"pickle_cross_verified"
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "source", "brain-levels-v1.3-30-verified.json")
TARGET = os.path.normpath(os.path.join(HERE, "..", "brain-levels.js"))
NORM_OUT = os.path.join(HERE, "gemini-v13-normalized.json")

MODE_MAP = {"paradox_tap": "contradiction", "zoom_quiz": "zoomout", "lateral_touch": "twist"}

# 피클 교차 실측 보정(실물 이미지 대조, 2026-12-21) — v1.3에 반영되지 않은 좌표 보정
CORRECTIONS = {
    "bs-02": {"answerPolygon": [[0.245, 0.688], [0.51, 0.688], [0.51, 0.752], [0.245, 0.752]]},
    "bs-03": {"answerPolygon": [[0.26, 0.16], [0.75, 0.16], [0.75, 0.5], [0.26, 0.5]]},
    "bs-06": {"answerPolygon": [[0.52, 0.0], [0.72, 0.0], [0.72, 0.34], [0.7, 0.5], [0.66, 0.66],
                                [0.64, 0.68], [0.42, 0.68], [0.42, 0.48], [0.54, 0.44], [0.52, 0.3]]},
}


def normalize(raw):
    raw = dict(raw)
    cid = raw["id"]
    if cid in CORRECTIONS:
        raw.update(CORRECTIONS[cid])
    mode = MODE_MAP[raw["mode"]]
    out = {
        "id": cid,
        "set": "hell" if raw.get("isBonusHell") else "daily",
        "mode": mode,
        "source": "gemini-v1.3",
        "ready": True,
        "difficulty": raw.get("difficulty", "normal"),
        "title": raw["title"],
        "prompt": raw["question"],
        "img": raw["img"],
        "imgAlt": raw["title"] + " — AI 생성 일러스트(제미나이 v1.3)",
        "imgW": 1280,
        "imgH": 960,
        "timeLimit": raw.get("timeLimitSec", 18),
    }
    if raw["mode"] == "paradox_tap":
        out["answer"] = {"type": "polygon", "coord": "normalized", "points": raw["answerPolygon"]}
        out["polygonStatus"] = "pickle_cross_verified"
        out["verifiedAfterImageGen"] = True
    elif raw["mode"] == "zoom_quiz":
        zf = raw.get("zoomFocus", {"x": 0.5, "y": 0.5, "scale": 5, "zoomStart": 10})
        out["answer"] = {
            "type": "choice",
            "focusNorm": [zf["x"], zf["y"]],
            "zoomStart": zf.get("zoomStart", 10),
            "sourceScale": zf.get("scale"),
            "choices": raw["choices"],
            "correctIndex": raw["answerIndex"],
        }
    else:  # lateral_touch → twist(4지선다)
        out["answer"] = {"type": "choice", "choices": raw["choices"], "correctIndex": raw["answerIndex"]}
    out["hint"] = raw["hint"]
    out["explanation"] = raw["explanation"]
    out["credit"] = "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)"
    out["imgPrompt"] = raw.get("imgPrompt", "")
    if raw.get("note"):
        out["note"] = raw["note"]
    out["reviewStatus"] = "pickle-cross-reviewed-verified-v1.3"
    return out


def main():
    src = json.load(open(SRC, encoding="utf-8"))
    normalized = [normalize(x) for x in src["levels"]]
    json.dump(normalized, open(NORM_OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    block_lines = ["    /* GEMINI_V11_START (integrate_gemini_v13.py가 갱신 — 제미나이 brain-levels-v1.3-30-verified.json 실측 반영) */"]
    for i, item in enumerate(normalized):
        rendered = json.dumps(item, ensure_ascii=False, indent=2)
        indented = "\n".join("    " + ln for ln in rendered.splitlines())
        comma = "," if i < len(normalized) - 1 else ""
        block_lines.append(indented + comma)
    block_lines.append("    /* GEMINI_V11_END */")
    block = "\n".join(block_lines)

    js = open(TARGET, encoding="utf-8").read()
    start_marker = "    /* GEMINI_V11_START"
    end_marker = "    /* GEMINI_V11_END */"
    s = js.find(start_marker)
    e = js.find(end_marker)
    if s < 0 or e < 0 or e < s:
        raise SystemExit("GEMINI_V11 markers not found in brain-levels.js")
    new_js = js[:s] + block + js[e + len(end_marker):]
    # 샘플 마지막 객체 뒤와 첫 Gemini 객체 사이에 쉼표가 필요하다(주석 사이의 선행 쉼표).
    new_js = new_js.replace("    }\n    /* GEMINI_V11_START", "    },\n    /* GEMINI_V11_START", 1)
    open(TARGET, "w", encoding="utf-8").write(new_js)
    print(json.dumps({"integrated": len(normalized), "ready_true": sum(1 for x in normalized if x["ready"]),
                      "modes": {m: sum(1 for x in normalized if x["mode"] == m) for m in ("contradiction", "zoomout", "twist")},
                      "corrections": sorted(CORRECTIONS), "target": TARGET}, ensure_ascii=False))


if __name__ == "__main__":
    main()
