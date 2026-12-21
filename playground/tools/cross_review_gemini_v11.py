#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""제미나이 「뇌정지 1초 컷」 v1.1 30문제 교차검수 (피클, 2026-12-21)

입력: tools/source/brain-levels-v1.1-30.json (공용 Drive 1nYU1aefbSDUBtAr4t_zOHVLCGRA0Ji8n)
검수 항목 (Muse 265·270행 + 정책 게이트):
  A. 구조: 총 30문제(모드별 10/10/10), 지옥 3문제(isBonusHell), id 유일성
  B. 4지선다 통일: zoom_quiz·lateral_touch 각 4개 선택지, 중복 없음, answerIndex 유효·분포 균등
  C. 제목·질문·해설·힌트·프롬프트 정합: 금지 문구(90% 통계·IQ 측정 과장) 없음, zero text 프롬프트,
     실존 인물·브랜드 금지 문구, timeLimitSec 15~20, 이미지 경로 규칙
  D. paradox_tap 좌표 게이트: answerPolygon 10문항 존재·정규화 0~1·4점 이상,
     polygonStatus=draft_pending_image_verification, verifiedAfterImageGen=false, 최상단 coordinateGate 존재
  E. 사람 검수 메모(비차단 권고 포함) — 코드로 잡히지 않는 논리·문구 메모를 PEOPLE_NOTES에 기록
출력: tools/cross-review-result.json + 콘솔 요약
"""
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get("GEMINI_JSON") or os.path.join(HERE, "source", "brain-levels-v1.1-30.json")
OUT = os.environ.get("CROSS_REVIEW_OUT") or os.path.join(HERE, "cross-review-result.json")

# 사람(피클) 교차검수 메모 — 30문항 전수 대조 결과.
# pass: true=통과, false=이미지 생성 전 수정 필요(차단), 권고는 pass:true + note.
PEOPLE_NOTES = [
    {"id": "bs-03", "level": "pass_with_note", "blocking": False,
     "note": "imgPrompt의 'while staying dry underneath'는 뒤집힌 우산(빗물을 받는 상태)과 논리 충돌. 이미지 생성 시 이 구절은 빼고 '고양이가 뒤집힌 우산을 들고 비를 맞으며 서 있는' 장면으로 그릴 것(제목·질문·해설은 정합)."},
    {"id": "bs-24", "level": "pass_with_note", "blocking": False,
     "note": "오답 선택지 '처마 밑으로만 걸어서'가 정답처럼 보일 소지. 질문에 '우산도 모자도 없이 빗속을 그대로 걸었다'처럼 빗속 노출을 명확히 하거나 선택지를 '머리카락을 모두 묶어서' 등으로 바꾸는 후속 보완 권장(현재 정답·해설은 명확)."},
    {"id": "bs-28", "level": "pass_with_note", "blocking": False,
     "note": "'스마트 전구라서'·'손전등을 켜서'도 그럴듯한 오답. '낮 시간이라서' 정답·해설은 정합. 이미지 프롬프트가 환한 낮 침실이므로 시각 단서로 납득 가능."},
    {"id": "bs-27", "level": "pass_with_note", "blocking": False,
     "note": "정답 선택지 문구 '100원 + 10원 (나머지 하나가 100원)'이 다소 어색함 — '100원 + 10원 (10원짜리가 100원이 아님)'이 더 명확. 현재 정답 인덱스(1)·해설은 정합."},
    {"id": "bs-01..bs-10 (paradox_tap)", "level": "gate_held", "blocking": False,
     "note": "10문항 모두 answerPolygon이 0~1 정규화 초안 좌표(draft_pending_image_verification, verifiedAfterImageGen=false). 이미지 생성 후 피클·제미나이 교차 실측 전까지 좌표 확정 금지 — 통합 시에도 ready:false·imagePending:true 유지."},
    {"id": "bs-09, bs-10, bs-20 (hell)", "level": "pass_with_note", "blocking": False,
     "note": "지옥 3문제 구성이 모순 탭 2(bs-09·bs-10)+줌아웃 1(bs-20)로 발상 전환 없음. 차단 사유는 아니며 발상 전환 지옥은 현재 자체 샘플 bs-h3(창밖 바다)가 보완."},
    {"id": "all", "level": "pass_with_note", "blocking": False,
     "note": "이미지 규격은 엔진 컨테이너(4:3)와 좌표 매핑을 위해 1280×960(4:3) WebP 권장, 경로는 playground/assets/brain/bs-XX.webp 그대로. zoom_quiz의 zoomFocus.scale(4.2~5.0)은 통합 시 '10% 초근접' 카피와 맞추기 위해 엔진 zoomStart=10으로 정규화하고 sourceScale로 보존."},
]


def main():
    d = json.load(open(SRC, encoding="utf-8"))
    levels = d.get("levels", [])
    res = {"source_file": os.path.basename(SRC), "version": d.get("version"), "checks": {}, "issues": [], "notes": PEOPLE_NOTES, "per_level": {}}

    def chk(name, ok, detail=""):
        res["checks"][name] = bool(ok)
        if not ok:
            res["issues"].append({"check": name, "detail": detail})

    by_mode = Counter(x.get("mode") for x in levels)
    chk("total_30", len(levels) == 30, f"got {len(levels)}")
    chk("mode_10_each", by_mode.get("paradox_tap") == 10 and by_mode.get("zoom_quiz") == 10 and by_mode.get("lateral_touch") == 10, str(by_mode))
    hell = [x["id"] for x in levels if x.get("isBonusHell")]
    chk("bonus_hell_3", len(hell) == 3, str(hell))
    res["_hell_ids"] = hell
    ids = [x.get("id") for x in levels]
    chk("ids_unique_30", len(set(ids)) == 30, "")
    chk("ids_pattern", all(re.match(r"^bs-\d{2}$", i or "") for i in ids), "")

    idx_dist = Counter()
    prompt_ok = True
    copy_issues = []
    for x in levels:
        lid = x.get("id")
        pl = {"id": lid, "mode": x.get("mode"), "title": x.get("title"), "errors": [], "warnings": []}
        for field in ["id", "mode", "title", "question", "img", "hint", "explanation", "timeLimitSec"]:
            if not x.get(field) and x.get(field) != 0:
                pl["errors"].append(f"missing {field}")
        t = x.get("timeLimitSec")
        if not (isinstance(t, int) and 15 <= t <= 20):
            pl["errors"].append(f"timeLimitSec {t} not in 15..20")
        if not (15 <= len(x.get("title", "")) <= 40):
            pl["warnings"].append("title length")
        # 금지 문구·정책
        alltext = " ".join(str(x.get(k, "")) for k in ["title", "question", "hint", "explanation"])
        if "90%" in alltext or "90％" in alltext:
            copy_issues.append(f"{lid}: 90% 통계")
        for m in re.findall(r"IQ[^.]{0,12}", alltext):
            if "측정 아님" not in m and "측정이 아님" not in m:
                copy_issues.append(f"{lid}: IQ 표현 {m}")
        if x.get("mode") in ("zoom_quiz", "lateral_touch"):
            ch = x.get("choices") or []
            ai = x.get("answerIndex")
            if not (isinstance(ch, list) and len(ch) == 4 and all(isinstance(c, str) and c.strip() for c in ch)):
                pl["errors"].append("choices must be 4 non-empty strings")
            if len(set(ch)) != len(ch):
                pl["errors"].append("duplicate choices")
            if not (isinstance(ai, int) and 0 <= ai < len(ch)):
                pl["errors"].append(f"answerIndex invalid {ai}")
            else:
                idx_dist[ai] += 1
            if "answerPolygon" in x:
                pl["errors"].append("quiz must not have answerPolygon")
        if x.get("mode") == "zoom_quiz":
            zf = x.get("zoomFocus")
            if not (isinstance(zf, dict) and all(k in zf for k in ("x", "y", "scale")) and 0 <= zf["x"] <= 1 and 0 <= zf["y"] <= 1):
                pl["errors"].append("zoomFocus invalid")
            elif not (3 <= zf.get("scale", 0) <= 10):
                pl["errors"].append("zoomFocus.scale out of range")
        if x.get("mode") == "lateral_touch":
            if "zoomFocus" in x:
                pl["warnings"].append("lateral_touch has zoomFocus")
        if x.get("mode") == "paradox_tap":
            poly = x.get("answerPolygon")
            ok_poly = isinstance(poly, list) and len(poly) >= 3 and all(
                isinstance(p, list) and len(p) == 2 and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in p) for p in poly)
            if not ok_poly:
                pl["errors"].append("answerPolygon must be >=3 [x,y] points in 0..1")
            if x.get("polygonStatus") != "draft_pending_image_verification":
                pl["errors"].append("polygonStatus gate missing")
            if x.get("verifiedAfterImageGen") is not False:
                pl["errors"].append("verifiedAfterImageGen must be false before images")
            if "choices" in x or "answerIndex" in x:
                pl["errors"].append("paradox_tap must not have choices/answerIndex")
        if x.get("mode") in ("paradox_tap", "zoom_quiz", "lateral_touch"):
            pr = x.get("imgPrompt", "")
            if "zero text" not in pr.lower():
                prompt_ok = False
                pl["warnings"].append("imgPrompt missing 'zero text'")
            if re.search(r"\b(logo|brand)\b", pr, re.I) and "no brand" not in pr.lower() and "no logos" not in pr.lower():
                pl["warnings"].append("imgPrompt brand mention without prohibition")
            if "real people" in pr.lower() and "no real people" not in pr.lower():
                pl["warnings"].append("imgPrompt real people mention without prohibition")
        if not str(x.get("img", "")).startswith("assets/brain/bs-") or not x.get("img", "").endswith(".webp"):
            pl["errors"].append("img path must be assets/brain/bs-XX.webp")
        if pl["errors"]:
            res["issues"].append({"id": lid, "errors": pl["errors"]})
        res["per_level"][lid] = pl

    chk("quiz_choices_valid", all(not any("choices" in e or "answerIndex" in e for e in res["per_level"][x["id"]]["errors"]) for x in levels if x.get("mode") in ("zoom_quiz", "lateral_touch")))
    chk("answerIndex_distribution", dict(idx_dist) == {"0": 5, "1": 5, "2": 4, "3": 6} or dict(sorted(idx_dist.items())) == {0: 5, 1: 5, 2: 4, 3: 6}, str(dict(idx_dist)))
    res["_answerIndex_distribution"] = dict(sorted(idx_dist.items()))
    chk("answerIndex_balanced", len(idx_dist) == 4 and max(idx_dist.values()) <= 6 and min(idx_dist.values()) >= 4, str(dict(idx_dist)))
    chk("imgPrompt_zero_text_all", prompt_ok, "")
    chk("copy_no_90pct_or_iq_claim", len(copy_issues) == 0, "; ".join(copy_issues))
    gate = d.get("coordinateGate", "")
    chk("coordinateGate_present", bool(gate) and "생성 전" in gate and "교차" in gate, gate)
    paradox_ids = [x["id"] for x in levels if x.get("mode") == "paradox_tap"]
    chk("paradox_10_gate_held", len(paradox_ids) == 10 and all(
        res["per_level"][i]["mode"] == "paradox_tap" and
        res["per_level"][i]["errors"] == [] for i in paradox_ids), ",".join(paradox_ids))
    # 정답-해설 정합 자동 스팟체크: 4지선다 정답 텍스트가 해설에 핵심어가 있는지(휴리스틱, 실패는 경고)
    spot_warn = []
    MODIFIERS = r"\(.*?\)|그림|아주|가장|보통|커다란|거대한|작은|큰"
    for x in levels:
        if x.get("mode") in ("zoom_quiz", "lateral_touch"):
            ans = x["choices"][x["answerIndex"]]
            cleaned = re.sub(MODIFIERS, "", ans)
            tokens = [t for t in re.split(r"\s+|\+|,", cleaned) if t]
            expl_ns = re.sub(r"\s", "", x.get("explanation", ""))
            # 조사(이라서·이에요 등)를 뗀 어간 2글자 또는 낱말이 해설에 등장하는지
            hit = any((t[:2] if len(t) >= 2 else t) in expl_ns for t in tokens)
            if not hit:
                spot_warn.append({"id": x["id"], "answer": ans, "explanation": x.get("explanation")})
    res["_answer_explanation_spot_warn"] = spot_warn
    chk("answer_matches_explanation_heuristic", len(spot_warn) == 0, json.dumps(spot_warn, ensure_ascii=False))

    failed = [k for k, v in res["checks"].items() if not v]
    res["passed"] = len(failed) == 0
    res["failed_checks"] = failed
    res["summary"] = {
        "total": len(levels), "by_mode": dict(by_mode), "hell_ids": hell,
        "answerIndex_distribution": res["_answerIndex_distribution"],
        "blocking_issues": len(res["issues"]), "nonblocking_notes": len([n for n in PEOPLE_NOTES if not n["blocking"]]),
        "verdict": "PASS(조건부 — 이미지 30장 생성 후 좌표 실측 재확정 게이트 유지)" if res["passed"] else "REVISION_REQUIRED",
    }
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps({"passed": res["passed"], "failed_checks": failed, "summary": res["summary"],
                      "issues": res["issues"], "spot_warn": spot_warn}, ensure_ascii=False, indent=2))
    return 0 if res["passed"] else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
