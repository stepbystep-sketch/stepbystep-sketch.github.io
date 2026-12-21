/*!
 * 놀이터 · 코너1 「뇌정지 1초 컷」 문제 데이터 (brain-levels.js)
 * ------------------------------------------------------------------
 * · 2026-12-21 1차 배포: 제미나이 기획 패키지 도착 전이어서 피클이 자체 제작한 오리지널 샘플 8문제
 *   (데일리 5 + 지옥 3)으로 구성. 외부 이미지·실존 인물·브랜드/로고·저작권 소재 0%.
 *   이미지는 playground/tools/generate_brain_images.py 의 SVG 도형으로 직접 그려 WebP로 변환했다.
 * · 제미나이 패키지(문제/카피/이미지)가 오면 levels 배열에 같은 스키마로 추가·교체하면 된다.
 *
 * ■ 스키마 (1문제 = 객체 1개)
 *   id          : 고유 문자열 (예: "bs-d1")
 *   set         : "daily" | "hell"  (데일리 5문제 로테이션 / 보너스 지옥 3문제)
 *   mode        : "contradiction" | "zoomout" | "twist"
 *                 ⓐ contradiction = 모순 1곳 탭 (터치 좌표 반경/폴리곤 판정)
 *                 ⓑ zoomout       = 10% 확대 조각 → 줌아웃 4지선다
 *                 ⓒ twist         = 발상 전환 터치 퍼즐
 *   title       : 문제 제목 (짧게)
 *   prompt      : 화면 상단 안내 문구
 *   img         : 이미지 경로 (같은 출처, 4:3 권장)
 *   imgAlt      : 대체 텍스트(접근성)
 *   imgW, imgH  : 원본 이미지 픽셀 크기 — 아래 좌표는 모두 이 원본 픽셀 좌표계다.
 *   timeLimit   : 제한 시간(초). 15~20 권장
 *   answer      : 모드별 정답
 *                 - contradiction / twist → { type:"circle", cx, cy, r }  또는
 *                                           { type:"polygon", points:[[x,y], ...] }
 *                 - zoomout → { focus:[x,y], zoomStart:10, choices:[4개], correctIndex:0~3 }
 *   hint        : 스포트라이트 힌트 문구
 *   explanation : 정답 해설 (해설 모달)
 *   credit      : 일러스트 출처 표기
 * ------------------------------------------------------------------
 */
window.BRAIN_LEVELS = {
  version: 1,
  updatedAt: "2026-12-21",
  packageStatus: "sample-own (제미나이 패키지 대기 — 동일 스키마로 추가 가능)",
  notice: "눈썰미·두뇌 회전 오락 챌린지 · 실제 IQ 측정 아님 · 자체 제작 AI/코드 생성 일러스트",
  levels: [
    /* ─────────────── 데일리 5문제 ─────────────── */
    {
      id: "bs-d1",
      set: "daily",
      mode: "contradiction",
      title: "수상한 그림자",
      prompt: "그림 속 모순 1곳을 찾아 터치!",
      img: "assets/brain-snap/bs-d1.webp",
      imgAlt: "햇살 좋은 연못가 풀밭에 서 있는 노란 오리와 그 옆의 짙은 그림자",
      imgW: 1280,
      imgH: 960,
      timeLimit: 18,
      answer: {
        type: "polygon",
        points: [
          [690, 470], [780, 450], [820, 560], [880, 600], [980, 570],
          [1150, 590], [1170, 700], [1040, 830], [770, 830], [710, 720], [680, 600]
        ]
      },
      hint: "오리 발밑에 드리운 그림자의 '모양'을 살펴보세요.",
      explanation: "그림자는 사물과 같은 모양이어야 하는데, 오리의 그림자가 긴 목과 꼬리를 가진 공룡 모양이에요!",
      credit: "자체 제작 오리지널 일러스트 (외부 이미지 0%)"
    },
    {
      id: "bs-d2",
      set: "daily",
      mode: "contradiction",
      title: "거꾸로 물줄기",
      prompt: "그림 속 모순 1곳을 찾아 터치!",
      img: "assets/brain-snap/bs-d2.webp",
      imgAlt: "주방 싱크대 수도꼭지와 컵, 물이 컵에서 수도꼭지로 거꾸로 올라가는 그림",
      imgW: 1280,
      imgH: 960,
      timeLimit: 18,
      answer: { type: "circle", cx: 600, cy: 500, r: 125 },
      hint: "컵과 수도꼭지 사이의 파란 물줄기가 어느 방향으로 움직이나요?",
      explanation: "물은 위에서 아래로 흘러야 하는데, 컵에서 수도꼭지로 거꾸로 올라가고 있어요!",
      credit: "자체 제작 오리지널 일러스트 (외부 이미지 0%)"
    },
    {
      id: "bs-d3",
      set: "daily",
      mode: "zoomout",
      title: "10% 초근접 · 캠핑",
      prompt: "10%로 확대한 조각이에요. 줌아웃되는 그림을 보고 무엇인지 고르세요!",
      img: "assets/brain-snap/bs-d3.webp",
      imgAlt: "해 질 녘 캠핑장의 텐트, 모닥불, 기타, 그루터기 위 랜턴",
      imgW: 1920,
      imgH: 1440,
      timeLimit: 18,
      answer: {
        type: "choice",
        focus: [1320, 885],
        zoomStart: 10,
        choices: ["랜턴", "주전자", "텐트", "기타"],
        correctIndex: 0
      },
      hint: "주황빛으로 반짝이는 유리 몸통과 손잡이가 보여요.",
      explanation: "캠핑장 그루터기 위에 놓인 랜턴이었어요!",
      credit: "자체 제작 오리지널 일러스트 (외부 이미지 0%)"
    },
    {
      id: "bs-d4",
      set: "daily",
      mode: "zoomout",
      title: "10% 초근접 · 빗속",
      prompt: "10%로 확대한 조각이에요. 줌아웃되는 그림을 보고 무엇인지 고르세요!",
      img: "assets/brain-snap/bs-d4.webp",
      imgAlt: "비 오는 거리, 노란 우비를 입은 사람이 빨간 우산을 쓰고 서 있는 그림",
      imgW: 1920,
      imgH: 1440,
      timeLimit: 18,
      answer: {
        type: "choice",
        focus: [840, 615],
        zoomStart: 10,
        choices: ["우산", "버섯", "텐트", "풍선"],
        correctIndex: 0
      },
      hint: "아래쪽으로 길게 내려온 손잡이를 찾아보세요.",
      explanation: "빗속에서 노란 우비를 입은 사람이 펼친 빨간 우산이었어요!",
      credit: "자체 제작 오리지널 일러스트 (외부 이미지 0%)"
    },
    {
      id: "bs-d5",
      set: "daily",
      mode: "twist",
      title: "쥐를 잡아라!",
      prompt: "방 안에서 '쥐'를 잡아 터치하세요!",
      img: "assets/brain-snap/bs-d5.webp",
      imgAlt: "책상 위 모니터, 키보드, 마우스패드 위 컴퓨터 마우스, 접시 위 치즈 조각",
      imgW: 1280,
      imgH: 960,
      timeLimit: 20,
      answer: { type: "circle", cx: 978, cy: 732, r: 100 },
      hint: "동물 쥐를 찾지 말고, 책상 위를 한번 더 살펴보세요.",
      explanation: "동물 쥐가 아니라 컴퓨터 '마우스'였어요! 말의 뜻을 바꿔 보는 발상 전환!",
      credit: "자체 제작 오리지널 일러스트 (외부 이미지 0%)"
    },

    /* ─────────────── 지옥 3문제 (티켓 2장으로 해금) ─────────────── */
    {
      id: "bs-h1",
      set: "hell",
      mode: "contradiction",
      title: "뙤약볕 해변의 눈사람",
      prompt: "그림 속 모순 1곳을 찾아 터치!",
      img: "assets/brain-snap/bs-h1.webp",
      imgAlt: "뙤약볕이 내리쬐는 해변에 파라솔, 모래성과 함께 녹지 않고 서 있는 눈사람",
      imgW: 1280,
      imgH: 960,
      timeLimit: 18,
      answer: { type: "circle", cx: 900, cy: 560, r: 235 },
      hint: "해와 모래사장 사이, 가장 시원해야 할 것을 찾아보세요.",
      explanation: "뙤약볕이 내리쬐는 해변 한복판에 눈사람이 녹지 않고 멀쩡히 서 있어요!",
      credit: "자체 제작 오리지널 일러스트 (외부 이미지 0%)"
    },
    {
      id: "bs-h2",
      set: "hell",
      mode: "zoomout",
      title: "10% 초근접 · 정원",
      prompt: "10%로 확대한 조각이에요. 줌아웃되는 그림을 보고 무엇인지 고르세요!",
      img: "assets/brain-snap/bs-h2.webp",
      imgAlt: "하얀 울타리 앞 초록 정원에 핀 세 송이 해바라기",
      imgW: 1920,
      imgH: 1440,
      timeLimit: 16,
      answer: {
        type: "choice",
        focus: [960, 540],
        zoomStart: 10,
        choices: ["해바라기", "계란후라이", "도넛", "태양"],
        correctIndex: 0
      },
      hint: "갈색 씨앗 둘레로 노란 꽃잎이 둘러져 있어요.",
      explanation: "정원 한가운데 큼직하게 핀 해바라기였어요!",
      credit: "자체 제작 오리지널 일러스트 (외부 이미지 0%)"
    },
    {
      id: "bs-h3",
      set: "hell",
      mode: "twist",
      title: "가장 많이 담을 수 있는 것",
      prompt: "물을 가장 많이 담을 수 있는 것을 터치하세요!",
      img: "assets/brain-snap/bs-h3.webp",
      imgAlt: "방 안 양동이와 컵, 오른쪽 창문 밖으로 넓은 바다가 보이는 그림",
      imgW: 1280,
      imgH: 960,
      timeLimit: 20,
      answer: {
        type: "polygon",
        points: [[780, 490], [1190, 490], [1190, 640], [780, 640]]
      },
      hint: "방 안이 아니라 창밖을 한번 바라보세요.",
      explanation: "양동이·컵이 아니라 창밖의 바다! 크기의 고정관념을 깨는 발상 전환!",
      credit: "자체 제작 오리지널 일러스트 (외부 이미지 0%)"
    }
  ]
};
