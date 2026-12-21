/*!
 * 놀이터 · 코너1 「뇌정지 1초 컷」 문제 데이터 (brain-levels.js)
 * ------------------------------------------------------------------
 * · 2026-12-21 1차 배포: 제미나이 기획 패키지 도착 전이어서 피클이 자체 제작한 오리지널 샘플 8문제
 *   (데일리 5 + 지옥 3)으로 구성. 외부 이미지·실존 인물·브랜드/로고·저작권 소재 0%.
 *   이미지는 playground/tools/generate_brain_images.py 의 SVG 도형으로 직접 그려 WebP로 변환했다.
 * · 2026-12-21 23:50 제미나이 v1.3 30문제(brain-levels-v1.3-30-verified.json, 공용 Drive 1ikOo0kNv1-_NyHBWWXlmf11jwlOO2nu7 + 실물 WebP 30장 ZIP 1issnu1SiaBg1bO-JYnmhmAonSifZZYot)
 *   피클 교차 실측(30장 육안·해상도·용량 확인, 오버레이 2장↔JSON 전수 대조, 모순 탭 10문항 폴리곤 실물 대조·3문항 보정,
 *   bs-01·bs-07 힌트 정정 확인, bs-15 레터박스 줌 확인) 후 tools/integrate_gemini_v13.py → 아래 GEMINI_V11 블록.
 *   30문제 전부 ready:true·verifiedAfterImageGen:true.
 *   이미지: playground/assets/brain/bs-01.webp~bs-30.webp (4:3 1280×960 WebP, 총 2.4MB, 텍스트·브랜드·실존인물 0).
 *
 * ■ 스키마 (1문제 = 객체 1개)
 *   id          : 고유 문자열 (예: "bs-d1")
 *   set         : "daily" | "hell"  (데일리 5문제 로테이션 / 보너스 지옥 3문제)
 *   mode        : "contradiction" | "zoomout" | "twist"
 *                 ⓐ contradiction = 모순 1곳 탭 (터치 좌표 반경/폴리곤 판정)
 *                 ⓑ zoomout       = 10% 확대 조각 → 줌아웃 4지선다
 *                 ⓒ twist         = 발상 전환 (터치 퍼즐 또는 4지선다: answer.type="choice")
 *   title       : 문제 제목 (짧게)
 *   prompt      : 화면 상단 안내 문구
 *   img         : 이미지 경로 (같은 출처, 4:3 권장)
 *   imgAlt      : 대체 텍스트(접근성)
 *   imgW, imgH  : 원본 이미지 픽셀 크기 — 아래 좌표는 모두 이 원본 픽셀 좌표계다.
 *   timeLimit   : 제한 시간(초). 15~20 권장
 *   answer      : 모드별 정답
 *                 - contradiction / twist(터치) → { type:"circle", cx, cy, r }  또는
 *                                                 { type:"polygon", points:[[x,y], ...] }
 *                                                 제미나이 정규화 좌표는 { type:"polygon", coord:"normalized", points:[[0..1,0..1], ...] }
 *                 - zoomout → { type:"choice", focus:[x,y], zoomStart:10, choices:[4개], correctIndex:0~3 }
 *                             (정규화 초점은 focusNorm:[0..1,0..1] — 엔진이 imgW·imgH로 환산)
 *                 - twist(4지선다) → { type:"choice", choices:[4개], correctIndex:0~3 }
 *   hint        : 스포트라이트 힌트 문구(원문)
 *   shortHint   : 이미지 상단 토스트 힌트 (15자 이내, v1.4 이미지 직접 탭 UX)
 *   keyLine     : 정답/오답 직후 1줄 핵심 (25자 이내, v1.4)
 *   chips       : 줌아웃·개념형 발상 전환 이미지 하단 오버레이 칩 라벨 4개 (v1.4)
 *   hotspots    : 사물형 발상 전환 이미지 핫스팟(실측 정규화 좌표) 배열 (v1.4)
 *   padExclude  : "bottom"이면 모순 판정 관대 패딩(+0.025)에서 아래쪽 제외 (bs-02)
 *   explanation : 정답 해설 (결과 리뷰·자세히 토글)
 *   credit      : 일러스트 출처 표기
 *   ready       : false면 게임 선택 풀에서 제외(이미지 대기 등). 생략=true
 * ------------------------------------------------------------------
 */
window.BRAIN_LEVELS = {
  "version": 3,
  "updatedAt": "2026-12-22",
  "packageStatus": "sample-own 8문제 + gemini-v1.3 30문제 실물 이미지·실측 좌표 반영(전 38문제 ready:true) + 이미지 직접 탭 UX v1.4(shortHint·keyLine·chips·hotspots)",
  "coordinateGate": "피클 교차 실측 완료(2026-12-21) — 모순 탭 10문항 answerPolygon 실물 대조·보정(bs-02·bs-03·bs-06), verifiedAfterImageGen=true",
  "notice": "눈썰미·두뇌 회전 오락 챌린지 · 실제 IQ 측정 아님 · AI 생성 일러스트 포함 · 매 판 새 문제 랜덤 출제 (38문제)",
  "levels": [
    {
      "id": "bs-d1",
      "set": "daily",
      "mode": "contradiction",
      "title": "수상한 그림자",
      "prompt": "그림 속 모순 1곳을 찾아 터치!",
      "img": "assets/brain-snap/bs-d1.webp",
      "imgAlt": "햇살 좋은 연못가 풀밭에 서 있는 노란 오리와 그 옆의 짙은 그림자",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 18,
      "answer": {
        "type": "polygon",
        "points": [
          [
            690,
            470
          ],
          [
            780,
            450
          ],
          [
            820,
            560
          ],
          [
            880,
            600
          ],
          [
            980,
            570
          ],
          [
            1150,
            590
          ],
          [
            1170,
            700
          ],
          [
            1040,
            830
          ],
          [
            770,
            830
          ],
          [
            710,
            720
          ],
          [
            680,
            600
          ]
        ]
      },
      "hint": "오리 발밑에 드리운 그림자의 '모양'을 살펴보세요.",
      "explanation": "그림자는 사물과 같은 모양이어야 하는데, 오리의 그림자가 긴 목과 꼬리를 가진 공룡 모양이에요!",
      "credit": "자체 제작 오리지널 일러스트 (외부 이미지 0%)",
      "shortHint": "오리 그림자 모양",
      "keyLine": "오리 그림자가 공룡 모양!"
    },
    {
      "id": "bs-d2",
      "set": "daily",
      "mode": "contradiction",
      "title": "거꾸로 물줄기",
      "prompt": "그림 속 모순 1곳을 찾아 터치!",
      "img": "assets/brain-snap/bs-d2.webp",
      "imgAlt": "주방 싱크대 수도꼭지와 컵, 물이 컵에서 수도꼭지로 거꾸로 올라가는 그림",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 18,
      "answer": {
        "type": "circle",
        "cx": 600,
        "cy": 500,
        "r": 125
      },
      "hint": "컵과 수도꼭지 사이의 파란 물줄기가 어느 방향으로 움직이나요?",
      "explanation": "물은 위에서 아래로 흘러야 하는데, 컵에서 수도꼭지로 거꾸로 올라가고 있어요!",
      "credit": "자체 제작 오리지널 일러스트 (외부 이미지 0%)",
      "shortHint": "물줄기 방향",
      "keyLine": "물이 컵에서 수도꼭지로 거꾸로!"
    },
    {
      "id": "bs-d3",
      "set": "daily",
      "mode": "zoomout",
      "title": "10% 초근접 · 캠핑",
      "prompt": "10%로 확대한 조각이에요. 줌아웃되는 그림을 보고 무엇인지 고르세요!",
      "img": "assets/brain-snap/bs-d3.webp",
      "imgAlt": "해 질 녘 캠핑장의 텐트, 모닥불, 기타, 그루터기 위 랜턴",
      "imgW": 1920,
      "imgH": 1440,
      "timeLimit": 18,
      "answer": {
        "type": "choice",
        "focus": [
          1320,
          885
        ],
        "zoomStart": 10,
        "choices": [
          "랜턴",
          "주전자",
          "텐트",
          "기타"
        ],
        "correctIndex": 0
      },
      "hint": "주황빛으로 반짝이는 유리 몸통과 손잡이가 보여요.",
      "explanation": "캠핑장 그루터기 위에 놓인 랜턴이었어요!",
      "credit": "자체 제작 오리지널 일러스트 (외부 이미지 0%)",
      "shortHint": "주황빛 유리 몸통과 손잡이",
      "keyLine": "캠핑장 그루터기 위 랜턴!",
      "chips": [
        "랜턴",
        "주전자",
        "텐트",
        "기타"
      ]
    },
    {
      "id": "bs-d4",
      "set": "daily",
      "mode": "zoomout",
      "title": "10% 초근접 · 빗속",
      "prompt": "10%로 확대한 조각이에요. 줌아웃되는 그림을 보고 무엇인지 고르세요!",
      "img": "assets/brain-snap/bs-d4.webp",
      "imgAlt": "비 오는 거리, 노란 우비를 입은 사람이 빨간 우산을 쓰고 서 있는 그림",
      "imgW": 1920,
      "imgH": 1440,
      "timeLimit": 18,
      "answer": {
        "type": "choice",
        "focus": [
          840,
          615
        ],
        "zoomStart": 10,
        "choices": [
          "우산",
          "버섯",
          "텐트",
          "풍선"
        ],
        "correctIndex": 0
      },
      "hint": "아래쪽으로 길게 내려온 손잡이를 찾아보세요.",
      "explanation": "빗속에서 노란 우비를 입은 사람이 펼친 빨간 우산이었어요!",
      "credit": "자체 제작 오리지널 일러스트 (외부 이미지 0%)",
      "shortHint": "아래로 길게 내려온 손잡이",
      "keyLine": "빗속 노란 우비 위 빨간 우산!",
      "chips": [
        "우산",
        "버섯",
        "텐트",
        "풍선"
      ]
    },
    {
      "id": "bs-d5",
      "set": "daily",
      "mode": "twist",
      "title": "쥐를 잡아라!",
      "prompt": "방 안에서 '쥐'를 잡아 터치하세요!",
      "img": "assets/brain-snap/bs-d5.webp",
      "imgAlt": "책상 위 모니터, 키보드, 마우스패드 위 컴퓨터 마우스, 접시 위 치즈 조각",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 20,
      "answer": {
        "type": "circle",
        "cx": 978,
        "cy": 732,
        "r": 100
      },
      "hint": "동물 쥐를 찾지 말고, 책상 위를 한번 더 살펴보세요.",
      "explanation": "동물 쥐가 아니라 컴퓨터 '마우스'였어요! 말의 뜻을 바꿔 보는 발상 전환!",
      "credit": "자체 제작 오리지널 일러스트 (외부 이미지 0%)",
      "shortHint": "책상 위를 다시 보세요",
      "keyLine": "동물 쥐가 아니라 컴퓨터 마우스!"
    },
    {
      "id": "bs-h1",
      "set": "hell",
      "mode": "contradiction",
      "title": "뙤약볕 해변의 눈사람",
      "prompt": "그림 속 모순 1곳을 찾아 터치!",
      "img": "assets/brain-snap/bs-h1.webp",
      "imgAlt": "뙤약볕이 내리쬐는 해변에 파라솔, 모래성과 함께 녹지 않고 서 있는 눈사람",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 18,
      "answer": {
        "type": "circle",
        "cx": 900,
        "cy": 560,
        "r": 235
      },
      "hint": "해와 모래사장 사이, 가장 시원해야 할 것을 찾아보세요.",
      "explanation": "뙤약볕이 내리쬐는 해변 한복판에 눈사람이 녹지 않고 멀쩡히 서 있어요!",
      "credit": "자체 제작 오리지널 일러스트 (외부 이미지 0%)",
      "shortHint": "해변의 눈사람",
      "keyLine": "뙤약볕 해변에 녹지 않는 눈사람"
    },
    {
      "id": "bs-h2",
      "set": "hell",
      "mode": "zoomout",
      "title": "10% 초근접 · 정원",
      "prompt": "10%로 확대한 조각이에요. 줌아웃되는 그림을 보고 무엇인지 고르세요!",
      "img": "assets/brain-snap/bs-h2.webp",
      "imgAlt": "하얀 울타리 앞 초록 정원에 핀 세 송이 해바라기",
      "imgW": 1920,
      "imgH": 1440,
      "timeLimit": 16,
      "answer": {
        "type": "choice",
        "focus": [
          960,
          540
        ],
        "zoomStart": 10,
        "choices": [
          "해바라기",
          "계란후라이",
          "도넛",
          "태양"
        ],
        "correctIndex": 0
      },
      "hint": "갈색 씨앗 둘레로 노란 꽃잎이 둘러져 있어요.",
      "explanation": "정원 한가운데 큼직하게 핀 해바라기였어요!",
      "credit": "자체 제작 오리지널 일러스트 (외부 이미지 0%)",
      "shortHint": "갈색 씨앗 둘레 노란 꽃잎",
      "keyLine": "정원 한가운데 해바라기!",
      "chips": [
        "해바라기",
        "계란후라이",
        "도넛",
        "태양"
      ]
    },
    {
      "id": "bs-h3",
      "set": "hell",
      "mode": "twist",
      "title": "가장 많이 담을 수 있는 것",
      "prompt": "물을 가장 많이 담을 수 있는 것을 터치하세요!",
      "img": "assets/brain-snap/bs-h3.webp",
      "imgAlt": "방 안 양동이와 컵, 오른쪽 창문 밖으로 넓은 바다가 보이는 그림",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 20,
      "answer": {
        "type": "polygon",
        "points": [
          [
            780,
            490
          ],
          [
            1190,
            490
          ],
          [
            1190,
            640
          ],
          [
            780,
            640
          ]
        ]
      },
      "hint": "방 안이 아니라 창밖을 한번 바라보세요.",
      "explanation": "양동이·컵이 아니라 창밖의 바다! 크기의 고정관념을 깨는 발상 전환!",
      "credit": "자체 제작 오리지널 일러스트 (외부 이미지 0%)",
      "shortHint": "방이 아니라 창밖을 보세요",
      "keyLine": "창밖의 바다가 물을 가장 많이 담아요"
    },
    {
      "id": "bs-01",
      "set": "daily",
      "mode": "contradiction",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "한겨울 눈밭의 선풍기",
      "prompt": "이 겨울 공원 그림에서 이상한 곳 1곳을 탭하세요!",
      "img": "assets/brain/bs-01.webp",
      "imgAlt": "한겨울 눈밭의 선풍기 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 18,
      "answer": {
        "type": "polygon",
        "coord": "normalized",
        "points": [
          [
            0.23,
            0.55
          ],
          [
            0.41,
            0.55
          ],
          [
            0.41,
            0.89
          ],
          [
            0.23,
            0.89
          ]
        ]
      },
      "polygonStatus": "pickle_cross_verified",
      "verifiedAfterImageGen": true,
      "hint": "벤치 왼쪽에 추운 겨울과 어울리지 않는 가전제품이 있어요.",
      "explanation": "눈이 펑펑 오는 한겨울 벤치 위에 선풍기가 돌아가고 있어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector editorial illustration, cozy snowy park bench scene, snowman and pine trees, subtle visual absurdity: a plugged-in electric desk fan blowing on a bench in the snow, zero text, no brands, no real people, bright high-contrast mobile-friendly composition",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "벤치 왼쪽 가전제품",
      "keyLine": "한겨울 벤치 위 선풍기가 돌아가요"
    },
    {
      "id": "bs-02",
      "set": "daily",
      "mode": "contradiction",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "반대로 진 그림자",
      "prompt": "햇빛 방향과 맞지 않는 모순 1곳을 찾으세요!",
      "img": "assets/brain/bs-02.webp",
      "imgAlt": "반대로 진 그림자 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 18,
      "answer": {
        "type": "polygon",
        "coord": "normalized",
        "points": [
          [
            0.245,
            0.688
          ],
          [
            0.51,
            0.688
          ],
          [
            0.51,
            0.752
          ],
          [
            0.245,
            0.752
          ]
        ]
      },
      "polygonStatus": "pickle_cross_verified",
      "verifiedAfterImageGen": true,
      "hint": "가운데 빨간 파라솔의 그림자 방향을 잘 보세요.",
      "explanation": "해가 왼쪽 위에 있는데 가운데 파라솔만 해 쪽으로 그림자가 져 있어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration, sunny beach with bright sun on top left, three beach umbrellas casting shadows to the right, except the middle red umbrella casts its shadow toward the left toward the sun, zero text, no logos, clear shapes",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "빨간 파라솔 그림자 방향",
      "keyLine": "파라솔 그림자가 해 쪽으로!",
      "padExclude": "bottom"
    },
    {
      "id": "bs-03",
      "set": "daily",
      "mode": "contradiction",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "빗속의 거꾸로 우산",
      "prompt": "비 오는 거리에서 물리적으로 이상한 곳을 탭하세요!",
      "img": "assets/brain/bs-03.webp",
      "imgAlt": "빗속의 거꾸로 우산 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "polygon",
        "coord": "normalized",
        "points": [
          [
            0.26,
            0.16
          ],
          [
            0.75,
            0.16
          ],
          [
            0.75,
            0.5
          ],
          [
            0.26,
            0.5
          ]
        ]
      },
      "polygonStatus": "pickle_cross_verified",
      "verifiedAfterImageGen": true,
      "hint": "우산의 모양이 원래와 반대로 뒤집혀 있어요.",
      "explanation": "우산을 거꾸로 들고 있어서 비를 막는 게 아니라 받고 있어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration, rainy street with cartoon cat holding an upside-down umbrella that is collecting rain like a bowl, raindrops falling, zero text, no brands",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "거꾸로 든 우산",
      "keyLine": "우산이 거꾸로 뒤집혀 비를 받아요"
    },
    {
      "id": "bs-04",
      "set": "daily",
      "mode": "contradiction",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "시침이 이상한 벽시계",
      "prompt": "거실 벽시계에서 이상한 부분 1곳을 탭하세요!",
      "img": "assets/brain/bs-04.webp",
      "imgAlt": "시침이 이상한 벽시계 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 18,
      "answer": {
        "type": "polygon",
        "coord": "normalized",
        "points": [
          [
            0.36,
            0.3
          ],
          [
            0.64,
            0.3
          ],
          [
            0.64,
            0.63
          ],
          [
            0.36,
            0.63
          ]
        ]
      },
      "polygonStatus": "pickle_cross_verified",
      "verifiedAfterImageGen": true,
      "hint": "벽시계 가운데 짧은 바늘(시침) 개수를 세어보세요.",
      "explanation": "짧은 시침이 3개나 달려서 몇 시인지 알 수 없는 시계예요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration, cozy living room wall with a large round analog clock using simple geometric dots and clean tick marks without any numbers, having three identical short hour hands pointing in three different directions, zero text, minimal clean shapes",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "벽시계 시침 세어보기",
      "keyLine": "시침이 3개나 달린 벽시계"
    },
    {
      "id": "bs-05",
      "set": "daily",
      "mode": "contradiction",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "어항 바닥의 모닥불",
      "prompt": "거실 어항 그림에서 말도 안 되는 1곳을 찾으세요!",
      "img": "assets/brain/bs-05.webp",
      "imgAlt": "어항 바닥의 모닥불 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "polygon",
        "coord": "normalized",
        "points": [
          [
            0.41,
            0.49
          ],
          [
            0.59,
            0.49
          ],
          [
            0.59,
            0.74
          ],
          [
            0.41,
            0.74
          ]
        ]
      },
      "polygonStatus": "pickle_cross_verified",
      "verifiedAfterImageGen": true,
      "hint": "어항 바닥 자갈 위를 유심히 보세요.",
      "explanation": "물속 어항 바닥에서 모닥불이 활활 타오르고 있어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration, bright living room aquarium filled with water, goldfish and aquatic plants, and a tiny lit campfire burning brightly underwater on the gravel floor, zero text, no logos",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "어항 바닥 자갈 위",
      "keyLine": "어항 물속 바닥에 모닥불이 타오르죠"
    },
    {
      "id": "bs-06",
      "set": "daily",
      "mode": "contradiction",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "거꾸로 솟는 찻물",
      "prompt": "티타임 그림에서 물리 법칙이 깨진 1곳을 탭하세요!",
      "img": "assets/brain/bs-06.webp",
      "imgAlt": "거꾸로 솟는 찻물 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "polygon",
        "coord": "normalized",
        "points": [
          [
            0.52,
            0.0
          ],
          [
            0.72,
            0.0
          ],
          [
            0.72,
            0.34
          ],
          [
            0.7,
            0.5
          ],
          [
            0.66,
            0.66
          ],
          [
            0.64,
            0.68
          ],
          [
            0.42,
            0.68
          ],
          [
            0.42,
            0.48
          ],
          [
            0.54,
            0.44
          ],
          [
            0.52,
            0.3
          ]
        ]
      },
      "polygonStatus": "pickle_cross_verified",
      "verifiedAfterImageGen": true,
      "hint": "주전자 주둥이에서 나오는 차의 흐름을 따라가 보세요.",
      "explanation": "중력을 무시하고 찻물이 천장 쪽으로 거꾸로 솟구치고 있어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration, table tea set, ceramic teapot tilted pouring tea, but the liquid stream curves upward toward the ceiling instead of falling into the teacup, zero text, no logos",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "주전자 주둥이의 찻물",
      "keyLine": "찻물이 천장으로 거꾸로 솟아요"
    },
    {
      "id": "bs-07",
      "set": "daily",
      "mode": "contradiction",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "사막 오아시스의 빙산",
      "prompt": "뜨거운 사막 풍경 속 모순 1곳을 탭하세요!",
      "img": "assets/brain/bs-07.webp",
      "imgAlt": "사막 오아시스의 빙산 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 18,
      "answer": {
        "type": "polygon",
        "coord": "normalized",
        "points": [
          [
            0.33,
            0.53
          ],
          [
            0.57,
            0.53
          ],
          [
            0.57,
            0.83
          ],
          [
            0.33,
            0.83
          ]
        ]
      },
      "polygonStatus": "pickle_cross_verified",
      "verifiedAfterImageGen": true,
      "hint": "가운데 오아시스 물 위에 엉뚱한 동물이 있어요.",
      "explanation": "한낮의 사막 오아시스에 빙산과 펭귄이 올라와 있어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration, sunny golden desert dunes with cactus and camel, and a small penguin standing on a floating iceberg in a tiny oasis puddle, zero text, no logos",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "가운데 오아시스 물 위",
      "keyLine": "사막 오아시스에 빙산과 펭귄이!"
    },
    {
      "id": "bs-08",
      "set": "daily",
      "mode": "contradiction",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "거울 속 다른 포즈",
      "prompt": "방 안 거울 그림에서 수상한 모순 1곳을 찾으세요!",
      "img": "assets/brain/bs-08.webp",
      "imgAlt": "거울 속 다른 포즈 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 18,
      "answer": {
        "type": "polygon",
        "coord": "normalized",
        "points": [
          [
            0.48,
            0.13
          ],
          [
            0.77,
            0.13
          ],
          [
            0.77,
            0.8
          ],
          [
            0.48,
            0.8
          ]
        ]
      },
      "polygonStatus": "pickle_cross_verified",
      "verifiedAfterImageGen": true,
      "hint": "거울 밖 토끼와 거울 안 토끼의 얼굴·손을 비교해 보세요.",
      "explanation": "거울 속 토끼는 손을 내리고 선글라스까지 쓰고 있어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration, cute cartoon rabbit standing in front of a full-length mirror raising its left paw to wave, while the reflection in the mirror has both paws down and is wearing sunglasses, zero text, no logos",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "거울 속 토끼 얼굴·손",
      "keyLine": "거울 속 토끼만 선글라스를 썼어요"
    },
    {
      "id": "bs-09",
      "set": "hell",
      "mode": "contradiction",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "hard",
      "title": "[지옥 1] 덜컹덜컹 네모 바퀴 기차",
      "prompt": "철교 위 기차 그림에서 놓치기 쉬운 모순 1곳을 탭하세요!",
      "img": "assets/brain/bs-09.webp",
      "imgAlt": "[지옥 1] 덜컹덜컹 네모 바퀴 기차 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "polygon",
        "coord": "normalized",
        "points": [
          [
            0.12,
            0.52
          ],
          [
            0.97,
            0.52
          ],
          [
            0.97,
            0.61
          ],
          [
            0.12,
            0.61
          ]
        ]
      },
      "polygonStatus": "pickle_cross_verified",
      "verifiedAfterImageGen": true,
      "hint": "기차가 굴러가는 아랫부분을 유심히 보세요.",
      "explanation": "기차 바퀴가 전부 동그라미가 아니라 네모난 사각형이에요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration, colorful train crossing a steel bridge, smoke puffing from chimney, but all the train wheels are square blocks instead of circles, zero text, no logos",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "기차 바퀴 아랫부분",
      "keyLine": "기차 바퀴가 전부 네모네요!"
    },
    {
      "id": "bs-10",
      "set": "hell",
      "mode": "contradiction",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "hard",
      "title": "[지옥 2] 한여름 방 안의 눈 쌓인 화분",
      "prompt": "창가 방 풍경에서 결정적인 모순 1곳을 찾으세요!",
      "img": "assets/brain/bs-10.webp",
      "imgAlt": "[지옥 2] 한여름 방 안의 눈 쌓인 화분 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "polygon",
        "coord": "normalized",
        "points": [
          [
            0.21,
            0.14
          ],
          [
            0.5,
            0.14
          ],
          [
            0.5,
            0.61
          ],
          [
            0.21,
            0.61
          ]
        ]
      },
      "polygonStatus": "pickle_cross_verified",
      "verifiedAfterImageGen": true,
      "hint": "창밖 정원이 아니라 실내 책상 왼쪽을 확인하세요.",
      "explanation": "창밖은 화창한 여름인데 실내 책상 위 화분에만 눈이 소복이 쌓여 있어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration, cozy desk by a window looking out at a sunny summer flower garden, indoor potted plant sitting on the desk has white snow piling up on its leaves inside the warm room, zero text, no logos",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "실내 책상 왼쪽 화분",
      "keyLine": "여름인데 실내 화분에만 눈이 쌓였어요"
    },
    {
      "id": "bs-11",
      "set": "daily",
      "mode": "zoomout",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "주황색 엠보싱의 정체",
      "prompt": "이 초근접 10% 조각은 무엇일까요?",
      "img": "assets/brain/bs-11.webp",
      "imgAlt": "주황색 엠보싱의 정체 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "focusNorm": [
          0.5,
          0.5
        ],
        "zoomStart": 10,
        "sourceScale": 4.2,
        "choices": [
          "농구공",
          "귤 껍질",
          "당근 단면",
          "주황색 스펀지"
        ],
        "correctIndex": 0
      },
      "hint": "검은색 선이 살짝 가로지르는 스포츠 용품이에요.",
      "explanation": "오돌토돌한 주황색 표면과 검은 줄 — 바로 농구공이었어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Macro-style clean illustrated closeup of an orange basketball texture zooming out to a full basketball on a gym floor, zero text, no brand logos",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "검은 선이 있는 스포츠 용품",
      "keyLine": "오돌토돌 주황 표면, 농구공!",
      "chips": [
        "농구공",
        "귤껍질",
        "당근",
        "스펀지"
      ]
    },
    {
      "id": "bs-12",
      "set": "daily",
      "mode": "zoomout",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "보랏빛 동심원의 정체",
      "prompt": "확대된 이 무늬는 어떤 사물일까요?",
      "img": "assets/brain/bs-12.webp",
      "imgAlt": "보랏빛 동심원의 정체 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "focusNorm": [
          0.42,
          0.48
        ],
        "zoomStart": 10,
        "sourceScale": 4.5,
        "choices": [
          "나이테",
          "과녁판",
          "적양파 단면",
          "롤케이크"
        ],
        "correctIndex": 2
      },
      "hint": "도마 위에서 썰면 눈이 매워지는 채소예요.",
      "explanation": "보랏빛과 흰색이 겹겹이 쌓인 적양파 단면이었어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean stylized illustration of a sliced red onion showing concentric white and purple rings, full view centered on a wooden cutting board, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "썰면 눈이 매운 채소",
      "keyLine": "보랏빛 동심원은 적양파 단면!",
      "chips": [
        "나이테",
        "과녁판",
        "적양파",
        "롤케이크"
      ]
    },
    {
      "id": "bs-13",
      "set": "daily",
      "mode": "zoomout",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "갈색 점박이 노란 표면",
      "prompt": "이 10% 확대 조각의 주인공은?",
      "img": "assets/brain/bs-13.webp",
      "imgAlt": "갈색 점박이 노란 표면 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "focusNorm": [
          0.49,
          0.78
        ],
        "zoomStart": 10,
        "sourceScale": 4.5,
        "choices": [
          "바나나 껍질",
          "치즈 조각",
          "표범 무늬 쿠션",
          "기린의 목"
        ],
        "correctIndex": 3
      },
      "hint": "동물원에서 목이 가장 긴 친구예요.",
      "explanation": "노란 바탕에 갈색 다각형 무늬 — 기린의 목이었어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean stylized illustration of a cute yellow giraffe neck and head against a clear sky, distinct brown polygonal spots, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "목이 가장 긴 동물",
      "keyLine": "노란 바탕 갈색 무늬, 기린의 목!",
      "chips": [
        "바나나",
        "치즈",
        "표범무늬",
        "기린"
      ]
    },
    {
      "id": "bs-14",
      "set": "daily",
      "mode": "zoomout",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "초록색 육각형 패턴",
      "prompt": "이 규칙적인 패턴의 정체는 무엇일까요?",
      "img": "assets/brain/bs-14.webp",
      "imgAlt": "초록색 육각형 패턴 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "focusNorm": [
          0.5,
          0.5
        ],
        "zoomStart": 10,
        "sourceScale": 4.0,
        "choices": [
          "축구공",
          "거북이 등껍질",
          "파인애플",
          "벌집"
        ],
        "correctIndex": 1
      },
      "hint": "토끼와 경주하던 느긋한 동물의 등이에요.",
      "explanation": "육각형 무늬가 이어진 거북이 등껍질이었어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean stylized illustration of a friendly cartoon green turtle shell from top-down view, distinct hexagonal scutes, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "토끼와 경주한 느긋한 동물",
      "keyLine": "육각형 무늬는 거북이 등껍질!",
      "chips": [
        "축구공",
        "거북등",
        "파인애플",
        "벌집"
      ]
    },
    {
      "id": "bs-15",
      "set": "daily",
      "mode": "zoomout",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "검정과 흰색의 줄무늬",
      "prompt": "이 흑백 패턴은 어디에 붙어 있을까요?",
      "img": "assets/brain/bs-15.webp",
      "imgAlt": "검정과 흰색의 줄무늬 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "focusNorm": [
          0.5,
          0.61
        ],
        "zoomStart": 10,
        "sourceScale": 4.2,
        "choices": [
          "얼룩말",
          "횡단보도",
          "피아노 건반",
          "바코드"
        ],
        "correctIndex": 2
      },
      "hint": "손가락으로 누르면 아름다운 소리가 나요.",
      "explanation": "2개-3개씩 묶인 검은 건반! 피아노 건반이었어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean stylized illustration of a grand piano keyboard seen from above, alternating white and black keys, zero text, no brand",
      "note": "상하 흰 여백(레터박스) 존재하나 zoomStart=10 초기 줌(중심 x=0.50, y=0.61)은 건반만 클로즈업되어 플레이 문제 없음",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "손가락으로 누르면 소리 나요",
      "keyLine": "2·3개씩 묶인 피아노 건반!",
      "chips": [
        "얼룩말",
        "횡단보도",
        "피아노",
        "바코드"
      ]
    },
    {
      "id": "bs-16",
      "set": "daily",
      "mode": "zoomout",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "빨간 바탕에 콕콕 박힌 씨",
      "prompt": "이 확대 조각은 어떤 음식일까요?",
      "img": "assets/brain/bs-16.webp",
      "imgAlt": "빨간 바탕에 콕콕 박힌 씨 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "focusNorm": [
          0.48,
          0.54
        ],
        "zoomStart": 10,
        "sourceScale": 4.6,
        "choices": [
          "수박 속살",
          "무당벌레 등",
          "용과",
          "딸기 겉면"
        ],
        "correctIndex": 3
      },
      "hint": "겨울~봄에 가장 달콤한 빨간 과일이에요.",
      "explanation": "노란 씨가 겉면에 콕콕 박힌 딸기였어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean stylized illustration of a juicy red strawberry with tiny golden seeds and green leafy cap on a clean pastel background, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "겨울~봄에 달콤한 빨간 과일",
      "keyLine": "노란 씨 박힌 딸기 겉면!",
      "chips": [
        "수박",
        "무당벌레",
        "용과",
        "딸기"
      ]
    },
    {
      "id": "bs-17",
      "set": "daily",
      "mode": "zoomout",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "은빛 금속 톱니",
      "prompt": "일상에서 매일 쓰는 이 물건은?",
      "img": "assets/brain/bs-17.webp",
      "imgAlt": "은빛 금속 톱니 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "focusNorm": [
          0.5,
          0.65
        ],
        "zoomStart": 10,
        "sourceScale": 4.8,
        "choices": [
          "옷 지퍼",
          "기차 선로",
          "머리빗",
          "톱날"
        ],
        "correctIndex": 0
      },
      "hint": "외투나 가방을 여닫을 때 '지익' 소리가 나요.",
      "explanation": "양쪽 금속 이빨이 맞물리는 옷 지퍼였어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean stylized illustration of a metal zipper on a navy jacket, interlocking silver teeth, zero text, no brand",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "외투·가방 여닫을 때 지익",
      "keyLine": "금속 이빨이 맞물리는 옷 지퍼!",
      "chips": [
        "지퍼",
        "기차선로",
        "머리빗",
        "톱날"
      ]
    },
    {
      "id": "bs-18",
      "set": "daily",
      "mode": "zoomout",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "초록 물결 줄무늬",
      "prompt": "이 짙은 초록 물결 무늬의 정체는?",
      "img": "assets/brain/bs-18.webp",
      "imgAlt": "초록 물결 줄무늬 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "focusNorm": [
          0.5,
          0.5
        ],
        "zoomStart": 10,
        "sourceScale": 4.5,
        "choices": [
          "호박",
          "수박",
          "선인장",
          "멜론"
        ],
        "correctIndex": 1
      },
      "hint": "여름에 톡톡 두드려 보고 고르는 큰 과일이에요.",
      "explanation": "짙은 초록 물결 줄무늬 — 시원한 수박이었어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean stylized illustration of a whole round watermelon with dark green wavy stripes on a summer picnic mat, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "여름에 두드려 고르는 과일",
      "keyLine": "짙은 초록 물결 줄무늬 수박!",
      "chips": [
        "호박",
        "수박",
        "선인장",
        "멜론"
      ]
    },
    {
      "id": "bs-19",
      "set": "daily",
      "mode": "zoomout",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "동그란 구멍 송송",
      "prompt": "이 구멍 뚫린 금속 판의 정체는?",
      "img": "assets/brain/bs-19.webp",
      "imgAlt": "동그란 구멍 송송 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "focusNorm": [
          0.5,
          0.4
        ],
        "zoomStart": 10,
        "sourceScale": 4.5,
        "choices": [
          "스피커 그릴",
          "샤워기 헤드",
          "연탄",
          "주방 채반(볼)"
        ],
        "correctIndex": 3
      },
      "hint": "국수나 채소의 물기를 뺄 때 써요.",
      "explanation": "물기를 쏙 빼주는 스테인리스 주방 채반이었어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean stylized illustration of a stainless steel kitchen colander / strainer bowl on a kitchen counter, regular round holes, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "국수·채소 물기 뺄 때 써요",
      "keyLine": "구멍 송송 스테인리스 채반!",
      "chips": [
        "스피커",
        "샤워기",
        "연탄",
        "채반"
      ]
    },
    {
      "id": "bs-20",
      "set": "hell",
      "mode": "zoomout",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "hard",
      "title": "[지옥 3] 알록달록 부채꼴 격자",
      "prompt": "고난도! 이 초근접 기하학 조각의 정체는?",
      "img": "assets/brain/bs-20.webp",
      "imgAlt": "[지옥 3] 알록달록 부채꼴 격자 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "focusNorm": [
          0.5,
          0.36
        ],
        "zoomStart": 10,
        "sourceScale": 5.0,
        "choices": [
          "열기구 풍선",
          "비치볼",
          "무지개 우산",
          "서커스 천막"
        ],
        "correctIndex": 0
      },
      "hint": "바구니를 매달고 하늘 높이 떠오르는 탈것이에요.",
      "explanation": "알록달록한 천 조각을 이어 붙인 열기구였어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean stylized illustration of a colorful hot air balloon floating in blue sky with vertical stitched fabric panels, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "바구니 달린 하늘 탈것",
      "keyLine": "알록달록 천 조각 열기구!",
      "chips": [
        "열기구",
        "비치볼",
        "무지개우산",
        "서커스"
      ]
    },
    {
      "id": "bs-21",
      "set": "daily",
      "mode": "twist",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "실제로 가장 큰 과일",
      "prompt": "화면에서 '실제로' 가장 큰 과일을 고르세요!",
      "img": "assets/brain/bs-21.webp",
      "imgAlt": "실제로 가장 큰 과일 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "choices": [
          "거대한 딸기 그림",
          "보통 사과 그림",
          "아주 작은 수박 그림",
          "커다란 복숭아 그림"
        ],
        "correctIndex": 2
      },
      "hint": "그림 크기에 속지 말고 현실 크기를 떠올려 보세요!",
      "explanation": "그림은 작게 그려졌지만 실제로 가장 큰 과일은 수박이에요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration showing a huge strawberry drawn very big, a medium apple, a medium peach, and a tiny watermelon drawn very small in the corner, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "그림 크기 말고 실제 크기!",
      "keyLine": "그림은 작아도 실제는 수박이 가장 커요",
      "interaction": "hotspot",
      "hotspots": [
        {
          "label": "수박",
          "choiceIndex": 2,
          "anchor": [
            0.875,
            0.775
          ],
          "shape": {
            "type": "rect",
            "x1": 0.825,
            "y1": 0.8,
            "x2": 0.95,
            "y2": 0.94
          }
        },
        {
          "label": "사과",
          "choiceIndex": 1,
          "anchor": [
            0.225,
            0.6
          ],
          "shape": {
            "type": "rect",
            "x1": 0.12,
            "y1": 0.62,
            "x2": 0.335,
            "y2": 0.93
          }
        },
        {
          "label": "복숭아",
          "choiceIndex": 3,
          "anchor": [
            0.74,
            0.64
          ],
          "shape": {
            "type": "rect",
            "x1": 0.64,
            "y1": 0.66,
            "x2": 0.83,
            "y2": 0.93
          }
        },
        {
          "label": "딸기",
          "choiceIndex": 0,
          "anchor": [
            0.5,
            0.42
          ],
          "shape": {
            "type": "polygon",
            "points": [
              [
                0.29,
                0.06
              ],
              [
                0.71,
                0.06
              ],
              [
                0.71,
                0.3
              ],
              [
                0.73,
                0.48
              ],
              [
                0.7,
                0.64
              ],
              [
                0.64,
                0.8
              ],
              [
                0.56,
                0.91
              ],
              [
                0.44,
                0.91
              ],
              [
                0.36,
                0.8
              ],
              [
                0.3,
                0.64
              ],
              [
                0.27,
                0.48
              ],
              [
                0.29,
                0.3
              ]
            ]
          }
        }
      ]
    },
    {
      "id": "bs-22",
      "set": "daily",
      "mode": "twist",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "2등을 제치면 몇 등?",
      "prompt": "달리기 경주에서 당신이 2등을 추월했습니다. 지금 몇 등일까요?",
      "img": "assets/brain/bs-22.webp",
      "imgAlt": "2등을 제치면 몇 등? — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "choices": [
          "1등",
          "2등",
          "3등",
          "공동 1등"
        ],
        "correctIndex": 1
      },
      "hint": "2등의 자리를 내가 차지한 거예요!",
      "explanation": "2등을 제쳤으니 1등이 아니라 바로 2등 자리에 들어선 거예요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration of cute cartoon animal runners on a track, vibrant colors, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "2등 자리를 차지했어요",
      "keyLine": "2등을 추월하면 내가 2등!",
      "chips": [
        "1등",
        "2등",
        "3등",
        "공동1등"
      ]
    },
    {
      "id": "bs-23",
      "set": "daily",
      "mode": "twist",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "어두운 방의 성냥 1개",
      "prompt": "성냥 1개로 촛불·난로·호롱불 중 무엇을 '제일 먼저' 켜야 할까요?",
      "img": "assets/brain/bs-23.webp",
      "imgAlt": "어두운 방의 성냥 1개 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "choices": [
          "촛불",
          "난로",
          "호롱불",
          "성냥"
        ],
        "correctIndex": 3
      },
      "hint": "불을 붙이려면 먼저 불씨가 필요하죠!",
      "explanation": "다른 것에 불을 붙이려면 제일 먼저 '성냥'을 켜야 해요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration of a cozy dark cabin table with a candle, oil lamp, wood stove, and a matchstick, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "불을 붙이려면 불씨부터",
      "keyLine": "제일 먼저 성냥을 켜야 해요!",
      "interaction": "hotspot",
      "hotspots": [
        {
          "label": "성냥",
          "choiceIndex": 3,
          "anchor": [
            0.65,
            0.84
          ],
          "shape": {
            "type": "polygon",
            "points": [
              [
                0.49,
                0.77
              ],
              [
                0.77,
                0.745
              ],
              [
                0.8,
                0.84
              ],
              [
                0.525,
                0.905
              ]
            ]
          }
        },
        {
          "label": "촛불",
          "choiceIndex": 0,
          "anchor": [
            0.487,
            0.39
          ],
          "shape": {
            "type": "rect",
            "x1": 0.435,
            "y1": 0.44,
            "x2": 0.545,
            "y2": 0.71
          }
        },
        {
          "label": "호롱불",
          "choiceIndex": 2,
          "anchor": [
            0.635,
            0.16
          ],
          "shape": {
            "type": "rect",
            "x1": 0.555,
            "y1": 0.2,
            "x2": 0.715,
            "y2": 0.725
          }
        },
        {
          "label": "난로",
          "choiceIndex": 1,
          "anchor": [
            0.245,
            0.35
          ],
          "shape": {
            "type": "rect",
            "x1": 0.14,
            "y1": 0.4,
            "x2": 0.35,
            "y2": 0.68
          }
        }
      ]
    },
    {
      "id": "bs-24",
      "set": "daily",
      "mode": "twist",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "비가 와도 안 젖는 머리카락",
      "prompt": "우산도 모자도 없이 빗속을 10분 걸었는데 머리카락이 하나도 안 젖은 이유는?",
      "img": "assets/brain/bs-24.webp",
      "imgAlt": "비가 와도 안 젖는 머리카락 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "choices": [
          "방수 스프레이를 뿌려서",
          "아주 빨리 뛰어서",
          "머리카락이 없어서",
          "비닐 우비를 입어서"
        ],
        "correctIndex": 2
      },
      "hint": "젖을 대상 자체가 없다면 어떻게 될까요?",
      "explanation": "머리카락이 아예 없는 민머리라서 젖을 머리카락이 없었어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration of a cheerful round-headed bald cartoon character walking calmly in rain without an umbrella, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "젖을 머리카락이 없어요",
      "keyLine": "민머리라 젖을 머리카락이 없어요",
      "chips": [
        "방수 스프레이",
        "빨리 뛰기",
        "머리카락 없음",
        "비닐 우비"
      ]
    },
    {
      "id": "bs-25",
      "set": "daily",
      "mode": "twist",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "5층에서 떨어진 달걀",
      "prompt": "5층에서 달걀을 떨어뜨렸는데 3m를 내려올 때까지 안 깨진 이유는?",
      "img": "assets/brain/bs-25.webp",
      "imgAlt": "5층에서 떨어진 달걀 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "choices": [
          "아직 바닥에 안 닿아서",
          "삶은 달걀이라서",
          "낙하산이 있어서",
          "타조알이라서"
        ],
        "correctIndex": 0
      },
      "hint": "5층 높이는 3m보다 훨씬 높아요!",
      "explanation": "3m 지점은 아직 공중이라 바닥에 닿지 않았으니 당연히 안 깨졌어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration of a cute egg falling mid-air beside a 5-story pastel building, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "5층은 3m보다 훨씬 높아요",
      "keyLine": "3m 지점은 아직 공중이라 안 깨져요",
      "chips": [
        "아직 공중",
        "삶은 달걀",
        "낙하산",
        "타조알"
      ]
    },
    {
      "id": "bs-26",
      "set": "daily",
      "mode": "twist",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "28일이 들어 있는 달",
      "prompt": "1년 12개월 중 '28일'이 들어 있는 달은 모두 몇 달일까요?",
      "img": "assets/brain/bs-26.webp",
      "imgAlt": "28일이 들어 있는 달 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "choices": [
          "1달 (2월만)",
          "4달",
          "7달",
          "12달 전부"
        ],
        "correctIndex": 3
      },
      "hint": "딱 28일까지만 있는 달이 아니라, 28일이 '들어 있는' 달을 물었어요!",
      "explanation": "1월부터 12월까지 모든 달에는 28일이 들어 있어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration of a colorful pastel desk calendar with blank grid squares and a cute pencil beside it, zero text, no numbers",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "28일이 '들어 있는' 달",
      "keyLine": "1월부터 12월까지 전부 28일이 있어요",
      "chips": [
        "2월만",
        "4달",
        "7달",
        "12달 전부"
      ]
    },
    {
      "id": "bs-27",
      "set": "daily",
      "mode": "twist",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "동전 2개로 110원",
      "prompt": "동전 2개로 110원을 만들었는데, 그중 하나는 100원짜리가 아닙니다. 어떤 동전일까요?",
      "img": "assets/brain/bs-27.webp",
      "imgAlt": "동전 2개로 110원 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 18,
      "answer": {
        "type": "choice",
        "choices": [
          "50원 + 60원",
          "100원 + 10원 (10원짜리가 100원이 아님)",
          "55원 + 55원",
          "불가능하다"
        ],
        "correctIndex": 1
      },
      "hint": "'그중 하나'만 100원이 아니라고 했지, 둘 다 아니라고는 안 했어요!",
      "explanation": "하나가 10원짜리이고, 다른 하나가 100원짜리예요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration of two shiny golden and silver cartoon coins next to a piggy bank, zero text, no numbers",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "하나만 100원이 아니래요",
      "keyLine": "100원+10원, 10원이 100원이 아니죠",
      "chips": [
        "50+60원",
        "100+10원",
        "55+55원",
        "불가능하다"
      ]
    },
    {
      "id": "bs-28",
      "set": "daily",
      "mode": "twist",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "어둡지 않은 침실",
      "prompt": "방 불을 끄고 침대까지 3m를 걸어갔는데 어둡기 전에 침대에 누웠습니다. 어떻게?",
      "img": "assets/brain/bs-28.webp",
      "imgAlt": "어둡지 않은 침실 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "choices": [
          "빛보다 빠르게 뛰어서",
          "야광 시계를 봐서",
          "커튼을 열어서",
          "낮 시간이라서"
        ],
        "correctIndex": 3
      },
      "hint": "창밖 시간을 아무도 '밤'이라고 하지 않았어요!",
      "explanation": "환한 대낮이었기 때문에 불을 꺼도 어둡지 않았어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration of a sunny bright bedroom with a light switch near the door and a cozy bed, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "밤이라고 말하지 않았어요",
      "keyLine": "환한 대낮이라 불을 꺼도 밝아요",
      "chips": [
        "빛보다 빨리",
        "야광 시계",
        "커튼 열기",
        "대낮이라서"
      ]
    },
    {
      "id": "bs-29",
      "set": "daily",
      "mode": "twist",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "사과 3개 중 2개를 가져가면",
      "prompt": "바구니에 사과 3개가 있었는데 당신이 2개를 가져갔습니다. 지금 당신 손에는 몇 개?",
      "img": "assets/brain/bs-29.webp",
      "imgAlt": "사과 3개 중 2개를 가져가면 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 15,
      "answer": {
        "type": "choice",
        "choices": [
          "1개",
          "2개",
          "3개",
          "0개"
        ],
        "correctIndex": 1
      },
      "hint": "바구니에 남은 개수가 아니라 '당신 손에 있는' 개수를 물었어요!",
      "explanation": "당신이 2개를 가져갔으니 당신 손에는 당연히 2개가 있어요!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration of a woven basket with three shiny red apples on a wooden table, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "손에 있는 개수를 물었어요",
      "keyLine": "가져간 2개가 그대로 손에 있어요",
      "chips": [
        "1개",
        "2개",
        "3개",
        "0개"
      ]
    },
    {
      "id": "bs-30",
      "set": "daily",
      "mode": "twist",
      "source": "gemini-v1.3",
      "ready": true,
      "difficulty": "normal",
      "title": "물컵 1개만 움직이기",
      "prompt": "물컵 6개가 [물, 물, 물, 빈, 빈, 빈] 순서로 놓여 있습니다. 컵 '딱 1개'만 움직여 번갈아 놓으려면?",
      "img": "assets/brain/bs-30.webp",
      "imgAlt": "물컵 1개만 움직이기 — AI 생성 일러스트(제미나이 v1.3)",
      "imgW": 1280,
      "imgH": 960,
      "timeLimit": 20,
      "answer": {
        "type": "choice",
        "choices": [
          "2번 컵의 물을 5번 컵에 붓고 제자리에 둔다",
          "1번과 6번을 바꾼다",
          "3번과 4번을 바꾼다",
          "불가능하다"
        ],
        "correctIndex": 0
      },
      "hint": "컵을 옮겨 놓는 대신 '물'만 옮길 수도 있어요!",
      "explanation": "2번 컵을 들어 5번 빈 컵에 물을 붓고 2번 자리에 다시 두면 [물, 빈, 물, 빈, 물, 빈] 완성!",
      "credit": "AI 생성 일러스트 (제미나이 v1.3 기획 — 피클 교차 실측 완료)",
      "imgPrompt": "Clean flat vector illustration of six clear glass cups in a row: first three filled with blue water, last three empty, zero text",
      "reviewStatus": "pickle-cross-reviewed-verified-v1.3",
      "shortHint": "컵 대신 물만 옮겨 보세요",
      "keyLine": "2번 컵 물을 5번에 부으면 끝!",
      "interaction": "hotspot",
      "hotspots": [
        {
          "label": "1번",
          "choiceIndex": null,
          "anchor": [
            0.13,
            0.335
          ],
          "shape": {
            "type": "rect",
            "x1": 0.06,
            "y1": 0.38,
            "x2": 0.2,
            "y2": 0.73
          }
        },
        {
          "label": "2번",
          "choiceIndex": 0,
          "anchor": [
            0.278,
            0.335
          ],
          "shape": {
            "type": "rect",
            "x1": 0.21,
            "y1": 0.38,
            "x2": 0.35,
            "y2": 0.73
          }
        },
        {
          "label": "3번",
          "choiceIndex": null,
          "anchor": [
            0.43,
            0.335
          ],
          "shape": {
            "type": "rect",
            "x1": 0.36,
            "y1": 0.38,
            "x2": 0.5,
            "y2": 0.73
          }
        },
        {
          "label": "4번",
          "choiceIndex": null,
          "anchor": [
            0.575,
            0.335
          ],
          "shape": {
            "type": "rect",
            "x1": 0.505,
            "y1": 0.38,
            "x2": 0.645,
            "y2": 0.73
          }
        },
        {
          "label": "5번",
          "choiceIndex": null,
          "anchor": [
            0.722,
            0.335
          ],
          "shape": {
            "type": "rect",
            "x1": 0.65,
            "y1": 0.38,
            "x2": 0.79,
            "y2": 0.73
          }
        },
        {
          "label": "6번",
          "choiceIndex": null,
          "anchor": [
            0.872,
            0.335
          ],
          "shape": {
            "type": "rect",
            "x1": 0.8,
            "y1": 0.38,
            "x2": 0.94,
            "y2": 0.73
          }
        }
      ]
    }
  ],
  "uxVersion": "v1.4-image-tap-random"
};
