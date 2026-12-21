#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""제미나이 v1.1 30문제를 brain-levels.js 스키마로 정규화해 통합 (피클, 2026-12-21)

입력: tools/source/brain-levels-v1.1-30.json (교차검수 통과본)
      brain-levels.js (GEMINI_V11_START / GEMINI_V11_END 마커)
출력: brain-levels.js 의 마커 블록 갱신 + tools/gemini-v11-normalized.json

정규화 매핑
  paradox_tap    → mode "contradiction", answer {type:"polygon", coord:"normalized", points: answerPolygon}
                   polygonStatus·verifiedAfterImageGen(False) 그대로 유지 → ready:false(이미지 생성·실측 전 선택 제외)
  zoom_quiz      → mode "zoomout", answer {type:"choice", focusNorm:[x,y], zoomStart:10, sourceScale, choices, correctIndex:answerIndex}
                   ('10% 초근접' 카피와 일치하도록 zoomStart=10, 제미나이 scale은 sourceScale로 보존)
  lateral_touch  → mode "twist", answer {type:"choice", choices, correctIndex:answerIndex} (4지선다, 줌 없음)
  공통: prompt←question, timeLimit←timeLimitSec, set←isBonusHell?"hell":"daily",
        img 그대로(assets/brain/bs-XX.webp), imgW/imgH=1280×960(잠정, 이미지 실측 시 갱신), ready:false·imagePending:true
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "source", "brain-levels-v1.1-30.json")
TARGET = os.path.normpath(os.path.join(HERE, "..", "brain-levels.js"))
NORM_OUT = os.path.join(HERE, "gemini-v11-normalized.json")

MODE_MAP = {"paradox_tap": "contradiction", "zoom_quiz": "zoomout", "lateral_touch": "twist"}


def normalize(raw):
    mode = MODE_MAP[raw["mode"]]
    out = {
        "id": raw["id"],
        "set": "hell" if raw.get("isBonusHell") else "daily",
        "mode": mode,
        "source": "gemini-v1.1",
        "ready": False,
        "imagePending": True,
        "difficulty": raw.get("difficulty", "normal"),
        "title": raw["title"],
        "prompt": raw["question"],
        "img": raw["img"],
        "imgAlt": raw["title"] + " — AI 생성 일러스트(제미나이 v1.1)",
        "imgW": 1280,
        "imgH": 960,
        "timeLimit": raw.get("timeLimitSec", 18),
    }
    if raw["mode"] == "paradox_tap":
        out["answer"] = {"type": "polygon", "coord": "normalized", "points": raw["answerPolygon"]}
        out["polygonStatus"] = raw.get("polygonStatus")
        out["verifiedAfterImageGen"] = raw.get("verifiedAfterImageGen")
    elif raw["mode"] == "zoom_quiz":
        zf = raw.get("zoomFocus", {"x": 0.5, "y": 0.5, "scale": 5})
        out["answer"] = {
            "type": "choice",
            "focusNorm": [zf["x"], zf["y"]],
            "zoomStart": 10,
            "sourceScale": zf.get("scale"),
            "choices": raw["choices"],
            "correctIndex": raw["answerIndex"],
        }
    else:  # lateral_touch → twist(4지선다)
        out["answer"] = {"type": "choice", "choices": raw["choices"], "correctIndex": raw["answerIndex"]}
    out["hint"] = raw["hint"]
    out["explanation"] = raw["explanation"]
    out["credit"] = "AI 생성 일러스트 (제미나이 v1.1 기획 — 이미지 생성·실좌표 실측 대기)"
    out["imgPrompt"] = raw.get("imgPrompt", "")
    out["reviewStatus"] = "pickle-cross-reviewed-pass-conditional"
    return out


def main():
    src = json.load(open(SRC, encoding="utf-8"))
    normalized = [normalize(x) for x in src["levels"]]
    json.dump(normalized, open(NORM_OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    block_lines = ["    /* GEMINI_V11_START (integrate_gemini_levels.py가 갱신 — 제미나이 brain-levels-v1.1-30.json 정규화) */"]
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
    print(json.dumps({"integrated": len(normalized), "ready_false": sum(1 for x in normalized if not x["ready"]),
                      "modes": {m: sum(1 for x in normalized if x["mode"] == m) for m in ("contradiction", "zoomout", "twist")},
                      "target": TARGET}, ensure_ascii=False))


if __name__ == "__main__":
    main()
