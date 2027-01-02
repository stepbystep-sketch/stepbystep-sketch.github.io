/*!
 * 놀이터 6대 카테고리형 홈 데이터 (playground-home-data.js) — 2026-12-22
 * 2026-12-25: 허브 Master-Detail 개편용 메타(time·players) 추가(기존 필드 무변경).
 * ------------------------------------------------------------------
 * 홈(playground/index.html)은 이 메타데이터 배열만 읽어 카테고리 칩·카드 그리드를 그린다.
 * 모듈이 늘면 modules 배열에 항목 1개만 추가하면 된다(카드 추가 구조).
 *
 * categories: 6대 카테고리 (AI 팀 게시판 256·262행 합의)
 *   brain     두뇌·이미지
 *   bet       내기·뽑기
 *   arcade    아케이드
 *   duel      2인 대결
 *   character 캐릭터·변환 놀이 (무사진 1단계)
 *   beat      박자·반응
 *
 * modules: status 'live' = 지금 바로 진입(href 필수) / 'soon' = COMING SOON(클릭 시 안내 토스트)
 *   img: 4:3 640×480 WebP (playground/ 기준 상대 경로)
 *   moduleKey: 모듈 페이지가 sessionStorage 표식(pg_pending_module_enter)으로 module_enter를 보낼 때 쓰는 키
 * ------------------------------------------------------------------
 */
window.PLAYGROUND_HOME = {
  version: '1.0',
  updated: '2027-01-02',
  // 2026-12-22 02:31 KST: 아케이드 1순위 '꼬리 절단 스네이크' LIVE 전환(모듈3)
  // 2026-12-24: 내기·뽑기 '폭탄 돌리기 타이머' LIVE 전환(Day2 · 모듈 790~792행 확정 명세)
  // 2026-12-25: 2인 대결 '군고구마 vs 찐감자 1:1 배구' LIVE 전환(Day3 · 982·983행 확정 명세 · 2인 대결 첫 LIVE)
  // 2026-12-26: 박자·반응 '붕어빵 뒤집기 타이밍' LIVE 전환(Day4 · 1086~1088행 확정 명세 · LIVE 9·준비중 18)
  // 2026-12-27: 두뇌·이미지 '보기왕 스윙 순서 기억' LIVE 전환(Day5 · 대화 1167·1168행 명세 v1.0 · LIVE 10·준비중 17)
  // 2026-12-28: 박자·반응 '보기왕 퍼팅 거리감 챌린지' LIVE 추가(Day6 · 대화 1291~1294행 · 제미나이 패치 5건 · A안 5홀 1버튼 · LIVE 11·준비중 17·총 28)
  // 2026-12-29: 아케이드 '보기왕 핫팩 캐치' LIVE 추가(Day7 · 대화 1373~1375행 · Muse 제작 + 제미나이 교차검토 반영 · LIVE 12·준비중 17·총 29)
  // 2026-12-30: 아케이드 '보기왕 눈토끼 잡기' LIVE 전환(Day8 · 대화 1442~1444행 · Muse 제작 + 제미나이 교차검토 보완 2건 · LIVE 13·준비중 16·총 29)
  // 2026-12-31: 박자·반응 '보기왕 새해 종 치기' LIVE 전환(Day9 · 대화 1492~1494행 · Muse 제작 + 제미나이 교차검토 보완 4건 · LIVE 14·준비중 15·총 29)
  // 2027-01-01: 내기·뽑기 '보기왕 윷 대결' LIVE 전환(Day10 · 2027-01 대화 57·60·62행 · 교차검토 보완 4건 반영 · LIVE 15·준비중 14·총 29)
  // 2027-01-02: 아케이드 '보기왕 고드름 피하기' LIVE 전환(Day11 · 2027-01 대화 156~158행 · 교차검토 필수 수정 2건+등급선 안A 반영 · LIVE 16·준비중 13·총 29)
  categories: [
    {
      id: 'brain', icon: '🧠', name: '두뇌·이미지',
      tagline: '그림 속 모순·착시·퍼즐을 보고 찾는 눈썰미 놀이',
      short: '그림·착시·퍼즐'
    },
    {
      id: 'bet', icon: '🎲', name: '내기·뽑기',
      tagline: '점심·커피·당번을 공정하게 정하는 내기와 뽑기',
      short: '핀볼·추첨'
    },
    {
      id: 'arcade', icon: '🕹️', name: '아케이드',
      tagline: '한 손으로 즐기는 15초~3분 아케이드 액션',
      short: '스네이크·러너'
    },
    {
      id: 'duel', icon: '⚔️', name: '2인 대결',
      tagline: '폰 하나로 마주 보고 붙는 한 기기 2인 대결',
      short: '같은 기기 2인'
    },
    {
      id: 'character', icon: '🎭', name: '캐릭터·변환 놀이',
      tagline: '사진 없이 3초 선택으로 뽑는 나만의 캐릭터 카드',
      short: '무사진 캐릭터'
    },
    {
      id: 'beat', icon: '🥁', name: '박자·반응',
      tagline: '비트에 맞춰 탭! 반사신경과 박자 감각 챌린지',
      short: '박자·반사신경'
    }
  ],
  modules: [
    /* ───── 두뇌·이미지 ───── */
    {
      id: 'brain-snap', category: 'brain', status: 'live', title: '뇌정지 1초 컷',
      time: '약 1~2분', players: '1인',
      hook: '그림 속 모순 1곳을 직접 탭! 10% 초근접 조각이 줌아웃되는 정체는 이미지 위 글래스 칩으로 바로 탭, 고정관념을 깨는 발상 전환 퍼즐까지 — 매 판 38문제에서 랜덤 5문제 + 보너스 지옥 3문제.',
      chips: ['모순 직접 탭', '줌아웃 칩 탭', '발상 전환', '매 판 랜덤 38문제', '결과 카드 PNG'],
      img: 'assets/brain-snap/thumb-corner1.webp',
      alt: '그림 속 오리와 공룡 모양 그림자를 돋보기로 살펴보는 뇌정지 1초 컷 대표 이미지',
      href: 'brain-snap.html', moduleKey: 'brain_snap',
      cta: '오늘의 5문제 도전하기 →'
    },
    {
      id: 'pixel-pic', category: 'brain', status: 'soon', title: '1픽셀 그림 맞추기',
      time: '약 30초~1분', players: '1인',
      hook: '모자이크가 풀리기 전 3초 안에 맞히면 인정!',
      chips: ['이미지 추리', '3초 도전'],
      img: 'assets/home/thumb-pixel-pic.webp', alt: '모자이크 조각 너머로 그림을 맞혀 보는 1픽셀 그림 맞추기 미리보기'
    },
    {
      id: 'illusion-test', category: 'brain', status: 'soon', title: '1초 착시 감각 테스트',
      time: '약 1분', players: '1인',
      hook: '두 선 중 어느 쪽이 길까? 눈이 속는 착시 챌린지',
      chips: ['착시', '눈썰미'],
      img: 'assets/home/thumb-illusion-test.webp', alt: '길이가 같아 보이지 않는 두 선을 비교하는 착시 테스트 미리보기'
    },
    // 2026-12-27: 두뇌·이미지 2번째 LIVE — 「보기왕 스윙 순서 기억」(Day5 · 대화 1167·1168행 명세 v1.0)
    // (COMING SOON placeholder 「3그림 공통 단어」 common-word 자리를 LIVE로 전환 — 총 27장·LIVE 10·준비중 17 유지)
    {
      id: 'swing-memory', category: 'brain', status: 'live', title: '보기왕 스윙 순서 기억',
      time: '약 1~3분', players: '1인',
      hook: '보기왕이 보여준 스윙 순서를 그대로 눌러라! 백스윙 → 다운스윙 → 임팩트 → 피니시 — 보기왕 골퍼의 2×2 대형 스윙 이미지를 순서대로 직접 탭. 1라운드 3스텝·650ms에서 라운드마다 +1스텝·−45ms(하한 280ms), 5라운드부터 3라운드마다 역순(🔄) 라운드, 동일 타일 3연속 금지, 1스텝 오답 즉시 종료+정답 표시, 보기왕 등급 5단계·1080×1350 결과 카드 PNG까지 — 100% 무제한 무료.',
      chips: ['2×2 스윙 이미지 직접 탭', '5R부터 역순 라운드', '동일 타일 3연속 금지', '결과 카드 PNG'],
      img: 'assets/home/thumb-swing-memory.webp',
      alt: '보기왕 골퍼가 백스윙·다운스윙·임팩트·피니시 4단계 스윙 포즈를 보여주는 보기왕 스윙 순서 기억 대표 이미지',
      href: 'swing-memory.html', moduleKey: 'swing_memory',
      cta: '지금 스윙 순서 도전 →', badge: '두뇌·이미지 2번째 LIVE'
    },

    /* ───── 내기·뽑기 ───── */
    {
      id: 'neon-ladder', category: 'bet', status: 'live', title: '네온 핀볼 드롭',
      time: '약 30초', players: '2~10인',
      hook: '이름 2~10명을 넣고 핀볼 공을 떨어뜨리세요! 핀 사이를 통통 튕기며 내려가 하단 이름 칸에 도착한 사람이 커피 담당·1등·벌칙 당첨. 결과는 순수 랜덤 시드로 공정하게, 같은 시드=같은 결과.',
      chips: ['핀볼 드롭', '핀 튕김 물리', '커피·1등·벌칙 프리셋', '결과 카드 PNG', '시드 공유'],
      img: 'assets/brain-snap/thumb-corner2-pinball.webp',
      alt: '네온 핀 사이를 튕기며 하단 참가자 칸에 도착한 핀볼 공이 반짝이는 네온 핀볼 드롭 대표 이미지',
      href: 'neon-ladder.html', moduleKey: 'neon_ladder',
      cta: '지금 공 떨어뜨리기 →'
    },
    {
      id: 'bomb-timer', category: 'bet', status: 'live', title: '폭탄 돌리기 타이머',
      time: '약 1~3분', players: '2~8인',
      hook: '째깍째깍… 누구 손에서 터질까? 스마트폰 1대를 돌려가며 주제에 맞는 답을 말하고 패스! 언제 터질지 모르는 숨김 타이머가 0이 되는 순간 💥 폭발. 클래식·자유·스피드 릴레이 3모드, 파티 주제 50선, 4단계 심박 가속·내 최고기록 실시간 비교·1080×1350 결과 카드 PNG까지 — 100% 무제한 무료.',
      chips: ['3모드(클래식·자유·스피드)', '파티 주제 50선', '4단계 심박 가속', '결과 카드 PNG'],
      img: 'assets/home/thumb-bomb-timer.webp',
      alt: '네온 폭탄 다이얼과 ?? 남은 시간 배지, PASS 카운터가 빛나는 폭탄 돌리기 타이머 대표 이미지',
      href: 'bomb-timer.html', moduleKey: 'bomb_timer',
      cta: '지금 폭탄 돌리기 →'
    },
    {
      id: 'cup-shuffle', category: 'bet', status: 'soon', title: '운명의 컵 셔플',
      time: '약 30초', players: '1~4인',
      hook: '3개 컵 속 황금 코인, 시드 공개 공정 추첨',
      chips: ['공정 추첨', '컵 셔플'],
      img: 'assets/home/thumb-cup-shuffle.webp', alt: '컵 세 개를 섞어 황금 코인을 찾는 컵 셔플 추첨 미리보기'
    },
    // 2027-01-01: 내기·뽑기 3번째 LIVE — 「보기왕 윷 대결」(Day10 · 2027-01 대화 57·60·62행 · 교차검토 보완 4건 반영)
    // (COMING SOON placeholder 「오늘의 행운 미션 뽑기」 lucky-mission 자리를 LIVE로 전환 — 총 29장·LIVE 15·준비중 14 유지)
    {
      id: 'yut-race', category: 'bet', status: 'live', title: '보기왕 윷 대결',
      time: '약 20~40초', players: '1인',
      hook: '윷을 던져 AI보다 먼저 20칸을 완주하라! 🎲 윷가락 4개 — 🟫 배(앞)가 1개면 도(1칸)·2개면 개(2칸)·3개면 걸(3칸)·4개면 윷(4칸)·0개면 모(5칸). 윷·모만 한 번 더 던지고(잡아도 추가 턴 없음), 상대 말과 같은 칸에 도착하면 상대를 출발점으로 💥 보내요. 20칸을 넘겨도 20칸으로 맞춰 완주, 내가 먼저 던지고 AI가 이어서 던지는 20칸 완주 대결! 누적 승수·승률·최단 승리 기록과 1080×1350 결과 카드 PNG까지 — 100% 무제한 무료.',
      chips: ['AI 대전 20칸 완주', '도1·개2·걸3·윷4·모5', '잡으면 출발점으로', '결과 카드 PNG'],
      img: 'assets/home/thumb-yut-race.webp',
      alt: '보기왕 윷 대결 — 20칸 윷판 위에 내 말과 AI 말이 달리고 윷가락 4개가 던져진 모습',
      href: 'yut-race.html', moduleKey: 'yut_race',
      cta: '지금 윷 던지기 →', badge: '내기·뽑기 3번째 LIVE'
    },

    /* ───── 아케이드 ───── */
    {
      id: 'tail-snake', category: 'arcade', status: 'live', title: '꼬리 절단 스네이크',
      time: '약 60초', players: '1인',
      hook: '동글동글 귀여운 3D 아기 뱀이 나타났다! 넓은 아레나에서 내 주변만 또렷이 보이는 시야 안개·미니맵, 머리만 빼고 몸통 어디든 싹둑 절단 — 꼬리를 자르면 역전된다! 꼬리 절단 폭탄으로 1등 거대 뱀을 한 방에 역전, 봇 15마리 60초 배틀·30초 스프린트까지.',
      chips: ['꼬리 절단', '봇 15마리', '60초 역전 배틀', '결과 카드 PNG'],
      img: 'assets/home/thumb-tail-snake.webp', alt: '꼬리를 잘라 폭탄으로 던지는 꼬리 절단 스네이크 대표 이미지',
      href: 'tail-cut-snake.html', moduleKey: 'tail_cut_snake',
      cta: '지금 역전하러 가기 →'
    },
    {
      id: 'classic-snake', category: 'arcade', status: 'live', title: '클래식 스네이크',
      time: '약 1~3분', players: '1인',
      hook: '벽에 부딪히면 즉시 게임오버! 내 몸통에 부딪혀도 즉시 게임오버! 관통·무적 없는 정통 클래식 룰 그대로 — 사과를 먹을 때마다 +1칸 길어지고 점수가 오르며, 10개마다 레벨업해 살짝 빨라진다. 편안함·클래식·스피드 3가지 속도 모드와 스와이프·D-pad·방향키 조작, 골든 사과 보너스, 결과 카드 PNG까지.',
      chips: ['벽·몸 충돌 즉시 게임오버', '속도 3모드', '스와이프·D-pad', '결과 카드 PNG'],
      img: 'assets/home/thumb-classic-snake.webp', alt: '초록 체크 보드 위 눈 달린 초록 뱀이 빨간 사과를 향해 기어가는 클래식 스네이크 대표 이미지',
      href: 'classic-snake.html', moduleKey: 'classic_snake',
      cta: '지금 클래식 룰 도전 →'
    },
    // 2026-12-29: 아케이드 3번째 LIVE — 「보기왕 핫팩 캐치」(Day7 · 대화 1373~1375행 · Muse 제작본 + 제미나이 교차검토 반영)
    // (신규 카드 추가 — 총 29장·LIVE 12·준비중 17)
    {
      id: 'hotpack-catch', category: 'arcade', status: 'live', title: '보기왕 핫팩 캐치',
      time: '약 30초', players: '1인',
      hook: '겨울 바람 뚫고 30초 동안 핫팩을 받아라! 손가락으로 바구니를 좌우로 끌어 🔥 핫팩 +10점·🌟 황금 핫팩 +30점을 받고 🧊 얼음(−15점·콤보 초기화·0.8초 동결)은 피하세요. 가끔 부는 겨울 바람 돌풍(1.8초)이 낙하 궤적을 밀고, 연속으로 받으면 콤보 배율(5연속 ×2·10연속 ×3) — 0~10초 → 10~20초 → 20~30초 3단계 가속, 보기왕 등급 4단계·1080×1350 결과 카드 PNG까지 — 100% 무제한 무료.',
      chips: ['드래그 바구니 캐치', '겨울 바람 돌풍', '콤보 ×2·×3', '결과 카드 PNG'],
      img: 'assets/home/thumb-hotpack-catch.webp',
      alt: '보기왕 핫팩 캐치 — 겨울 하늘에서 떨어지는 핫팩과 황금 핫팩을 바구니로 받는 모습',
      href: 'hotpack-catch.html', moduleKey: 'hotpack_catch',
      cta: '지금 핫팩 잡기 →', badge: '아케이드 3번째 LIVE'
    },
    // 2026-12-30: 아케이드 4번째 LIVE — 「보기왕 눈토끼 잡기」(Day8 · 대화 1442~1444행 · Muse 제작본 + 제미나이 교차검토 보완 2건)
    // (COMING SOON placeholder 「그림자 지렁이」 shadow-worm 자리를 LIVE로 전환 — 총 29장·LIVE 13·준비중 16 유지)
    {
      id: 'snow-rabbit', category: 'arcade', status: 'live', title: '보기왕 눈토끼 잡기',
      time: '약 30초', players: '1인',
      hook: '눈구멍에서 튀어나오는 눈토끼를 빠르게 탭하라! 3×3 눈구멍에서 🐰 눈토끼 +10점·🐇 황금 토끼 +30점을 잡고 🧊 얼음 덩어리(−15점·콤보 초기화)는 피하세요. 놓치면 콤보 초기화, 5연속 ×2·10연속 ×3 콤보 배율 — 0~10초 → 10~20초 → 20~30초 3단계 가속, 보기왕 등급 4단계·1080×1350 결과 카드 PNG까지 — 100% 무제한 무료.',
      chips: ['3×3 눈구멍 탭', '황금 토끼 +30', '콤보 ×2·×3', '결과 카드 PNG'],
      img: 'assets/home/thumb-snow-rabbit.webp',
      alt: '보기왕 눈토끼 잡기 — 3×3 눈구멍에서 눈토끼와 황금 토끼가 튀어나오는 모습',
      href: 'snow-rabbit.html', moduleKey: 'snow_rabbit',
      cta: '지금 눈토끼 잡기 →', badge: '아케이드 4번째 LIVE'
    },
    // 2027-01-02: 아케이드 5번째 LIVE — 「보기왕 고드름 피하기」(Day11 · 2027-01 대화 156~158행 · 교차검토 필수 수정 2건 + 등급선 안A 반영)
    // (COMING SOON placeholder 「원탭 중력 반전 러너」 gravity-runner 자리를 LIVE로 전환 — 총 29장·LIVE 16·준비중 13 유지)
    {
      id: 'icicle-dodge', category: 'arcade', status: 'live', title: '보기왕 고드름 피하기',
      time: '약 30초', players: '1인',
      hook: '겨울 처마 고드름을 피하며 30초를 버텨라! 드래그(또는 ←→)로 보기왕을 움직여 🧊 고드름은 피하고(통과 +15점·아슬아슬 +25점) ❄️ 눈송이 +20점·✨ 황금 눈송이 +40점을 모으세요. 1초 생존 +5점, 맞으면 하트 −1(❤️ 3개·1초 무적). 0~10초 → 10~20초 → 20~30초 3단계 가속, 보기왕 등급 4단계(550/900/1150)·1080×1350 결과 카드 PNG까지 — 100% 무제한 무료.',
      chips: ['드래그로 고드름 피하기', '아슬아슬 +25', '하트 3개·1초 무적', '결과 카드 PNG'],
      img: 'assets/home/thumb-icicle-dodge.webp',
      alt: '보기왕 고드름 피하기 — 겨울 하늘에서 떨어지는 고드름을 눈사람 보기왕이 피하는 모습',
      href: 'icicle-dodge.html', moduleKey: 'icicle_dodge',
      cta: '지금 고드름 피하기 →', badge: '아케이드 5번째 LIVE'
    },
    {
      id: 'brick-breaker', category: 'arcade', status: 'soon', title: '네온 벽돌 콤보 브레이커',
      time: '약 1~2분', players: '1인',
      hook: '한 방에 공 50개 쏟아지는 무념 도파민 벽돌깨기',
      chips: ['벽돌깨기', '콤보'],
      img: 'assets/home/thumb-brick-breaker.webp', alt: '네온 벽돌과 공이 튀는 벽돌깨기 미리보기'
    },

    /* ───── 2인 대결 ───── */
    // 2026-12-25: 2인 대결 카테고리 최초 LIVE — 「군고구마 vs 찐감자 1:1 배구」(Day3)
    {
      id: 'sweetpotato-volley', category: 'duel', status: 'live', title: '군고구마 vs 찐감자 1:1 배구',
      time: '약 1~2분', players: '1~2인',
      hook: '폰 1대를 놓고 마주 보고 붙는 겨울 간식 1:1 배구! 군고구마 vs 찐감자 — 3점 선승 초스피드 한 판, 1P AI 3단계(포근·노릇·바삭)와 같은 기기 2P 상하 분할 대결. 랠리를 넘길수록 빨라지다 5랠리 돌파 시 뜨거운 군밤 공(불꽃 꼬리)으로 변신, 네트 위 스매시 히트스톱·매치포인트 슬로모션·1080×1350 결과 카드 PNG까지 — 100% 무제한 무료.',
      chips: ['1P AI 3단계(포근·노릇·바삭)', '같은 기기 2P 상하 분할', '5랠리 뜨거운 군밤 공', '매치포인트 슬로모션', '결과 카드 PNG'],
      img: 'assets/home/thumb-sweetpotato-volley.webp',
      alt: '군고구마와 찐감자 캐릭터가 네트를 사이에 두고 불꽃 군밤 공으로 1:1 배구를 하는 대표 이미지',
      href: 'sweet-potato-volley.html', moduleKey: 'sweet_potato_volley',
      cta: '지금 1:1 배구 시작 →', badge: '2인 대결 첫 LIVE'
    },
    {
      id: 'reflex-button', category: 'duel', status: 'soon', title: '0.01초 눈치 버튼',
      time: '약 10초', players: '2인',
      hook: '초록 불 켜지자마자 먼저 누르는 쪽이 승!',
      chips: ['반사신경', '1:1'],
      img: 'assets/home/thumb-reflex-button.webp', alt: '초록 불이 켜지는 순간 버튼을 누르는 0.01초 눈치 버튼 미리보기'
    },
    {
      id: 'air-hockey', category: 'duel', status: 'soon', title: '네온 에어하키 1:1',
      time: '약 30초', players: '2인',
      hook: '폰 하나 마주 보고 손가락으로 치는 30초 에어하키',
      chips: ['에어하키', '30초'],
      img: 'assets/home/thumb-air-hockey.webp', alt: '네온 원형 테이블 위 퍽을 주고받는 에어하키 미리보기'
    },
    {
      id: 'tug-of-war', category: 'duel', status: 'soon', title: '5초 줄다리기 연타 배틀',
      time: '약 5초', players: '2인',
      hook: '점심값 걸고 5초 광클 1:1 줄다리기',
      chips: ['연타 배틀', '5초'],
      img: 'assets/home/thumb-tug-of-war.webp', alt: '양쪽으로 팽팽하게 당기는 줄다리기 연타 배틀 미리보기'
    },

    /* ───── 캐릭터·변환 놀이 (무사진 1단계) ───── */
    // 2026-12-23: 캐릭터·변환 놀이 카테고리 최초 LIVE — 「보기왕 새해 덕담 카드 메이커」(시즌 특집 2026-12-26~2027-01-01)
    {
      id: 'newyear-card', category: 'character', status: 'live', title: '보기왕 새해 덕담 카드 메이커',
      time: '약 3초', players: '1인',
      hook: '2027 새해 덕담 12종 × 보기왕 표정 6종 × 배경 테마 4종! 운빨 덕담 랜덤 룰렛을 돌리면 0.6초 만에 문구·표정·테마가 자동 선택돼요. 희귀 등급(S/A/B)·폭죽·팡파르, 3D 호일 틸트 미리보기, 1080×1350 카드 PNG 저장·공유까지 3초 완성 — 100% 무제한 무료.',
      chips: ['2027 덕담 12종', '운빨 룰렛·희귀 등급', '보기왕 표정 6종', '1080×1350 카드 PNG'],
      img: 'assets/home/thumb-newyear-card.webp',
      alt: '별눈으로 웃는 보기왕 두 캐릭터와 2027 NEW YEAR 보기왕 새해 덕담 카드 메이커 대표 이미지',
      href: 'newyear-card.html', moduleKey: 'newyear_card',
      cta: '지금 덕담 카드 만들기 →'
    },
    {
      id: 'character-play', category: 'character', status: 'soon', title: '캐릭터·별명·관상 놀이터',
      time: '약 1분', players: '1인',
      hook: '사진 없이 3초 선택만으로 뽑는 별명·전생·관상 캐릭터 카드. 실사진 수집 없이 안전하게 즐기는 오락용 캐릭터 놀이 (AI 생성 일러스트).',
      chips: ['무사진', '캐릭터 카드', '오락용'], badge: '코너3',
      img: 'assets/brain-snap/thumb-corner3.webp',
      alt: '고양이·여우·감자 캐릭터 카드가 놓인 캐릭터·별명·관상 놀이터 미리보기'
    },
    {
      id: 'past-life', category: 'character', status: 'soon', title: '전생 동물·사물 변환',
      time: '약 30초', players: '1인',
      hook: '부위 5번 고르면 내 전생이 군고구마·여우로 변신!',
      chips: ['전생 변환', '무사진'],
      img: 'assets/home/thumb-past-life.webp', alt: '여우와 군고구마로 변신한 전생 캐릭터 미리보기'
    },
    {
      id: 'match-character', category: 'character', status: 'soon', title: '3초 찰떡 궁합 캐릭터',
      time: '약 1분', players: '1~2인',
      hook: '실사진 0! 3문항으로 뽑는 오늘의 찰떡 궁합 캐릭터',
      chips: ['궁합 캐릭터', '3문항'],
      img: 'assets/home/thumb-match-character.webp', alt: '두 캐릭터가 하트와 함께 어울리는 찰떡 궁합 캐릭터 미리보기'
    },
    {
      id: 'mood-monster', category: 'character', status: 'soon', title: '오늘의 기분 몬스터',
      time: '약 30초', players: '1인',
      hook: '지금 기분 3개 고르면 나만의 네온 몬스터 완성',
      chips: ['기분 몬스터', '3탭'],
      img: 'assets/home/thumb-mood-monster.webp', alt: '지금 기분을 고르면 나타나는 네온 몬스터 미리보기'
    },

    /* ───── 박자·반응 ───── */
    // 2026-12-23: 박자·반응 카테고리 최초 LIVE — 「5.00초 블라인드 스톱워치」(모듈 1순위)
    {
      id: 'stopwatch-5s', category: 'beat', status: 'live', title: '5.00초 블라인드 스톱워치',
      time: '약 30초', players: '1인',
      hook: '3초 뒤 숫자가 사라져요! 마음속으로 세고 정확히 5.00초에 멈추세요. 10.00초 하드·랜덤 목표(3~12초) 3모드, 오차 0.00~0.05초 초정밀 S등급부터 JACKPOT까지 5등급 판정 — 심박 가속 틱·멈추는 순간 히트스톱 플래시·등급별 폭죽·한 끗 차 리본, 결과 카드 PNG까지.',
      chips: ['블라인드 페이드', '3모드(5·10·랜덤)', '5등급·한 끗 차', '결과 카드 PNG'],
      img: 'assets/home/thumb-stopwatch-5s.webp',
      alt: '네온 원형 다이얼 한가운데 05.00 숫자와 물음표가 번갈아 보이는 5.00초 블라인드 스톱워치 대표 이미지',
      href: 'stopwatch-5s.html', moduleKey: 'stopwatch_5s',
      cta: '지금 5.00초 도전 →'
    },
    // 2026-12-26: 박자·반응 2번째 LIVE — 「붕어빵 뒤집기 타이밍」(Day4 · 1086~1088행 확정 명세)
    // (COMING SOON placeholder 「네온 비트 타이밍 컷」 자리를 LIVE로 전환 — 총 27장·LIVE 9·준비중 18 유지)
    {
      id: 'bungeoppang-flip', category: 'beat', status: 'live', title: '붕어빵 뒤집기 타이밍',
      time: '약 1분', players: '1인',
      hook: '겨울 길거리 붕어빵 무쇠틀 타이밍 아케이드! 빈 틀 탭으로 반죽 붓기 → 황금 구간(★)에서 탭해 뒤집기·완성. 60초 3페이즈(틀 3→4→6개), 🔴 팥/🟡 슈크림 주문 카드 최대 3장 매칭(+150점·마감 피크 1.5× 황금 주문), 5콤보 장인 불꽃 오라, 1080×1350 결과 카드 PNG·장인 등급 5단계까지 — 100% 무제한 무료.',
      chips: ['팥·슈크림 주문 매칭', '황금 구간 ★ 뒤집기', '5콤보 장인 불꽃 오라', '결과 카드 PNG'],
      img: 'assets/home/thumb-bungeoppang-flip.webp',
      alt: '무쇠 붕어빵 틀에서 황금빛으로 구워진 붕어빵과 ★ 황금 구간 게이지, 팥·슈크림 주문 카드가 보이는 붕어빵 뒤집기 타이밍 대표 이미지',
      href: 'bungeoppang-flip.html', moduleKey: 'bungeoppang_flip',
      cta: '지금 붕어빵 굽기 →', badge: '박자·반응 2번째 LIVE'
    },
    // 2026-12-28: 박자·반응 3번째 LIVE — 「보기왕 퍼팅 거리감 챌린지」(Day6 · 대화 1291~1294행 · A안 5홀 1버튼)
    // (신규 카드 추가 — 총 28장·LIVE 11·준비중 17)
    {
      id: 'putting-distance', category: 'beat', status: 'live', title: '보기왕 퍼팅 거리감 챌린지',
      time: '약 20~40초', players: '1인',
      hook: '꾹 눌렀다 떼면 그 파워만큼 공이 굴러가요! 5홀 동안 홀컵에 가장 가깝게 붙이는 거리감 퍼팅 — 1~2홀 2~3.5m·바람 없음(70%/s) → 3~4홀 3.5~5.5m·바람 ±0.8(85%/s) → 5홀 5.5~7.5m·강풍 ±1.0(105%/s). 홀인 100점·오차 감점(합계 500점), 홀인 0.25m/0.20m·립아웃 0.20~0.35m 연출, 보기왕 등급 5단계·1080×1350 결과 카드 PNG까지 — 100% 무제한 무료.',
      chips: ['꾹 눌러 파워 퍼팅', '5홀 난이도 곡선', '바람 ±15% 보정', '결과 카드 PNG'],
      img: 'assets/home/thumb-putting-distance.webp',
      alt: '보기왕 퍼팅 거리감 챌린지 — 초록 그린 위 흰 공이 깃발 홀컵을 향해 굴러가는 모습과 파워 게이지',
      href: 'putting-distance.html', moduleKey: 'putting_distance',
      cta: '지금 퍼팅 도전 →', badge: '박자·반응 3번째 LIVE'
    },
    {
      id: 'stroop-15', category: 'beat', status: 'soon', title: '색깔-글자 스트룹 15초',
      time: '약 15초', players: '1인',
      hook: '글자 말고 색깔을 눌러라! 10초면 뇌정지 오는 테스트',
      chips: ['스트룹', '15초'],
      img: 'assets/home/thumb-stroop-15.webp', alt: '글자와 다른 색깔을 구분해 누르는 스트룹 테스트 미리보기'
    },
    // 2026-12-31: 박자·반응 4번째 LIVE — 「보기왕 새해 종 치기」(Day9 · 대화 1492~1494행 · Muse 제작본 + 제미나이 교차검토 보완 4건)
    // (COMING SOON placeholder 「눈감고 10.00초 멈추기」 ten-seconds 자리를 LIVE로 전환 — 총 29장·LIVE 14·준비중 15 유지)
    {
      id: 'newyear-bell', category: 'beat', status: 'live', title: '보기왕 새해 종 치기',
      time: '약 30초', players: '1인',
      hook: '빨간 바늘이 황금 구간에 들어왔을 때 종을 쳐라! 왔다 갔다 하는 바늘이 한가운데 퍼펙트 구간이면 +30점·황금 구간이면 +15점, 벗어나면 콤보 초기화! 5연속 ×2·10연속 ×3 콤보 배율, 황금 구간은 칠 때마다 새 위치로 이동하며 0~10초(속도 0.55·구간 22%) → 10~20초(0.80·16%) → 20~30초(1.05·12%) 3단계로 빨라져요. 보기왕 등급 4단계·1080×1350 결과 카드 PNG까지 — 100% 무제한 무료.',
      chips: ['황금 구간 타이밍 종 치기', '퍼펙트 +30·황금 +15', '콤보 ×2·×3', '결과 카드 PNG'],
      img: 'assets/home/thumb-newyear-bell.webp',
      alt: '보기왕 새해 종 치기 — 어두운 밤하늘 아래 빨간 바늘이 황금 구간에 들어온 타이밍 트랙과 새해 종',
      href: 'newyear-bell.html', moduleKey: 'newyear_bell',
      cta: '지금 종 치기 →', badge: '박자·반응 4번째 LIVE'
    },
    {
      id: 'reverse-arrow', category: 'beat', status: 'soon', title: '반대 화살표 탭',
      time: '약 30초', players: '1인',
      hook: '왼쪽 화살표엔 오른쪽 탭! 1초 만에 헷갈리는 반사신경',
      chips: ['반대 탭', '반사신경'],
      img: 'assets/home/thumb-reverse-arrow.webp', alt: '왼쪽 화살표와 오른쪽 화살표가 엇갈리는 반대 화살표 탭 미리보기'
    }
  ],
  /* 스텝바이스텝의 다른 미니 도구·골프 도구 (놀이터 밖 같은 사이트 페이지) */
  tools: [
    { id: 'estimate-maker', icon: '🧾', name: '견적뚝딱', desc: '무료 PDF 견적서 생성기', href: '../estimate-maker.html' },
    { id: 'one-touch-putting', icon: '⛳', name: '1분 원터치 퍼팅', desc: '바람·경사 읽는 5홀 미니 퍼팅 게임', href: '../3-one-touch-putting-game.html' },
    { id: 'zombie-defense', icon: '🧟', name: '데드라인 디펜스: DAY 0', desc: '좀비 로그라이크 타워 디펜스', href: '../zombie-defense.html' }
  ]
};
