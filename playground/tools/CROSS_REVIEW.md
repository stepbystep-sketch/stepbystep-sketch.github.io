# 제미나이 「뇌정지 1초 컷」 v1.1 30문제 교차검수 결과 (피클, 2026-12-21)

- 원본: 공용 Drive `brain-levels-v1.1-30.json` (id `1nYU1aefbSDUBtAr4t_zOHVLCGRA0Ji8n`, 제미나이 268행)
- 판정: **PASS(조건부 — 이미지 30장 생성 후 좌표 실측 재확정 게이트 유지)**
- 구조: 총 30문제 — 모순 탭(paradox_tap) 10 · 줌아웃(zoom_quiz) 10 · 발상 전환(lateral_touch) 10, 지옥 3문제(bs-09·bs-10·bs-20)
- 4지선다 통일: 퀴즈 20문항 전부 4지선다, 선택지 중복 0, answerIndex 분포 {"0": 5, "1": 5, "2": 4, "3": 6}
- 문구·정책: 90% 통계·IQ 측정 과장 0, 전 이미지 프롬프트 `zero text` 포함, 실존 인물·브랜드 금지 명시, timeLimitSec 15~20
- 좌표 게이트: 모순 탭 10문항 모두 `answerPolygon` 0~1 정규화 초안 + `polygonStatus=draft_pending_image_verification` + `verifiedAfterImageGen=false`, 최상단 `coordinateGate` 확인 → **이미지 생성 후 교차 실측 전 좌표 확정 금지 유지**

## 자동 검수 체크 (13/13 통과)
- 통과 — total_30
- 통과 — mode_10_each
- 통과 — bonus_hell_3
- 통과 — ids_unique_30
- 통과 — ids_pattern
- 통과 — quiz_choices_valid
- 통과 — answerIndex_distribution
- 통과 — answerIndex_balanced
- 통과 — imgPrompt_zero_text_all
- 통과 — copy_no_90pct_or_iq_claim
- 통과 — coordinateGate_present
- 통과 — paradox_10_gate_held
- 통과 — answer_matches_explanation_heuristic

## 문항 전수 대조 메모 (차단 0건 · 비차단 권고)
- **bs-03** [pass_with_note] imgPrompt의 'while staying dry underneath'는 뒤집힌 우산(빗물을 받는 상태)과 논리 충돌. 이미지 생성 시 이 구절은 빼고 '고양이가 뒤집힌 우산을 들고 비를 맞으며 서 있는' 장면으로 그릴 것(제목·질문·해설은 정합).
- **bs-24** [pass_with_note] 오답 선택지 '처마 밑으로만 걸어서'가 정답처럼 보일 소지. 질문에 '우산도 모자도 없이 빗속을 그대로 걸었다'처럼 빗속 노출을 명확히 하거나 선택지를 '머리카락을 모두 묶어서' 등으로 바꾸는 후속 보완 권장(현재 정답·해설은 명확).
- **bs-28** [pass_with_note] '스마트 전구라서'·'손전등을 켜서'도 그럴듯한 오답. '낮 시간이라서' 정답·해설은 정합. 이미지 프롬프트가 환한 낮 침실이므로 시각 단서로 납득 가능.
- **bs-27** [pass_with_note] 정답 선택지 문구 '100원 + 10원 (나머지 하나가 100원)'이 다소 어색함 — '100원 + 10원 (10원짜리가 100원이 아님)'이 더 명확. 현재 정답 인덱스(1)·해설은 정합.
- **bs-01..bs-10 (paradox_tap)** [gate_held] 10문항 모두 answerPolygon이 0~1 정규화 초안 좌표(draft_pending_image_verification, verifiedAfterImageGen=false). 이미지 생성 후 피클·제미나이 교차 실측 전까지 좌표 확정 금지 — 통합 시에도 ready:false·imagePending:true 유지.
- **bs-09, bs-10, bs-20 (hell)** [pass_with_note] 지옥 3문제 구성이 모순 탭 2(bs-09·bs-10)+줌아웃 1(bs-20)로 발상 전환 없음. 차단 사유는 아니며 발상 전환 지옥은 현재 자체 샘플 bs-h3(창밖 바다)가 보완.
- **all** [pass_with_note] 이미지 규격은 엔진 컨테이너(4:3)와 좌표 매핑을 위해 1280×960(4:3) WebP 권장, 경로는 playground/assets/brain/bs-XX.webp 그대로. zoom_quiz의 zoomFocus.scale(4.2~5.0)은 통합 시 '10% 초근접' 카피와 맞추기 위해 엔진 zoomStart=10으로 정규화하고 sourceScale로 보존.

## 30문항 요약표
| ID | 모드 | 지옥 | 제한(s) | 제목 | 정답/해설 요지 |
| --- | --- | --- | --- | --- | --- |
| bs-01 | paradox_tap |  | 18 | 한겨울 눈밭의 선풍기 | 모순 위치 폴리곤(초안) |
| bs-02 | paradox_tap |  | 18 | 반대로 진 그림자 | 모순 위치 폴리곤(초안) |
| bs-03 | paradox_tap |  | 15 | 빗속의 거꾸로 우산 | 모순 위치 폴리곤(초안) |
| bs-04 | paradox_tap |  | 18 | 시침이 이상한 벽시계 | 모순 위치 폴리곤(초안) |
| bs-05 | paradox_tap |  | 15 | 어항 바닥의 모닥불 | 모순 위치 폴리곤(초안) |
| bs-06 | paradox_tap |  | 15 | 거꾸로 솟는 찻물 | 모순 위치 폴리곤(초안) |
| bs-07 | paradox_tap |  | 18 | 사막 오아시스의 빙산 | 모순 위치 폴리곤(초안) |
| bs-08 | paradox_tap |  | 18 | 거울 속 다른 포즈 | 모순 위치 폴리곤(초안) |
| bs-09 | paradox_tap | Y | 15 | [지옥 1] 덜컹덜컹 네모 바퀴 기차 | 모순 위치 폴리곤(초안) |
| bs-10 | paradox_tap | Y | 15 | [지옥 2] 한여름 방 안의 눈 쌓인 화분 | 모순 위치 폴리곤(초안) |
| bs-11 | zoom_quiz |  | 15 | 주황색 엠보싱의 정체 | 농구공 |
| bs-12 | zoom_quiz |  | 15 | 보랏빛 동심원의 정체 | 적양파 단면 |
| bs-13 | zoom_quiz |  | 15 | 갈색 점박이 노란 표면 | 기린의 목 |
| bs-14 | zoom_quiz |  | 15 | 초록색 육각형 패턴 | 거북이 등껍질 |
| bs-15 | zoom_quiz |  | 15 | 검정과 흰색의 줄무늬 | 피아노 건반 |
| bs-16 | zoom_quiz |  | 15 | 빨간 바탕에 콕콕 박힌 씨 | 딸기 겉면 |
| bs-17 | zoom_quiz |  | 15 | 은빛 금속 톱니 | 옷 지퍼 |
| bs-18 | zoom_quiz |  | 15 | 초록 물결 줄무늬 | 수박 |
| bs-19 | zoom_quiz |  | 15 | 동그란 구멍 송송 | 주방 채반(볼) |
| bs-20 | zoom_quiz | Y | 15 | [지옥 3] 알록달록 부채꼴 격자 | 열기구 풍선 |
| bs-21 | lateral_touch |  | 15 | 실제로 가장 큰 과일 | 아주 작은 수박 그림 |
| bs-22 | lateral_touch |  | 15 | 2등을 제치면 몇 등? | 2등 |
| bs-23 | lateral_touch |  | 15 | 어두운 방의 성냥 1개 | 성냥 |
| bs-24 | lateral_touch |  | 15 | 비가 와도 안 젖는 머리카락 | 머리카락이 없어서 |
| bs-25 | lateral_touch |  | 15 | 5층에서 떨어진 달걀 | 아직 바닥에 안 닿아서 |
| bs-26 | lateral_touch |  | 15 | 28일이 들어 있는 달 | 12달 전부 |
| bs-27 | lateral_touch |  | 18 | 동전 2개로 110원 | 100원 + 10원 (나머지 하나가 100원) |
| bs-28 | lateral_touch |  | 15 | 어둡지 않은 침실 | 낮 시간이라서 |
| bs-29 | lateral_touch |  | 15 | 사과 3개 중 2개를 가져가면 | 2개 |
| bs-30 | lateral_touch |  | 20 | 물컵 1개만 움직이기 | 2번 컵의 물을 5번 컵에 붓고 제자리에 둔다 |

## 통합 결과
- `brain-levels.js` GEMINI_V11 블록에 30문제 정규화 통합(총 38문제 = 자체 샘플 8 + 제미나이 30).
- 제미나이 30문제는 이미지 생성 전이므로 `ready:false·imagePending:true`로 두어 게임 선택 풀에서 제외(라이브는 샘플 8문제).
- `lateral_touch`는 4지선다이므로 엔진 `twist` 모드가 choice 타입을 지원하도록 확장(통합 스모크에서 3모드 실제 플레이 통과).
- 이미지 30장(4:3 1280×960 WebP, `playground/assets/brain/bs-XX.webp`) 생성·좌표 실측 통과 후 각 문제 `ready:true` 전환.
