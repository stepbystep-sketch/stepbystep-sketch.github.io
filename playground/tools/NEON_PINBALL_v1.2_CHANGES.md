# 놀이터 코너2 「네온 핀볼 드롭」 v1.2 — 쫄깃한 페이싱 + 초극적 막판 피날레 + 무제한 플레이 (2026-12-23)

## 0. 한 줄 요약
Chae 피드백(`"핀볼은 너무 빠르게 끝나. 끝에서는 극적인 연출을 가미해줘"`)과 추가 확정 지시(`"횟수제한은 필요 없지 않을까? 많이 하는게 이득이잖아"`)에 따라 `playground/neon-ladder.html`(URL 유지)을 **v1.2 — 쫄깃한 페이싱 & 초극적 막판 피날레 & 무제한 플레이**로 업그레이드했다. 관문 페이싱을 2.3~2.6배 늘리고 진입 예고·충돌 텐션 정지와 범퍼 추가 바운스로 리듬을 살렸으며, 마지막 결정 페그에서 **어둠+스포트라이트(후보 2칸+구슬 추적 빔) · 2.02× 초근접 클로즈업 · 0.32× 초슬로모션 · 아슬아슬 리액션(잘못된 쪽으로 살짝 기웠다 꽂힘, 시각화 전용) · 심박/드럼롤 빌드업 · 도착 히트스톱 0.12초+화이트 플래시 · 줌아웃과 함께 4단계 대폭발 불꽃놀이/컨페티+강화 팡파르**가 터진다. 동시에 플레이·한 판 더의 **횟수 제한과 티켓 소모 차단을 제거**(무료·무제한, 완주할 때마다 티켓 +1 무제한 적립 — 티켓은 스킨 해금에만 사용)했다. 시드 기반 1/N 균등·`decideWinner`(v1.0과 완전 동일)·2~10명·미션 4종·스킨 3종·결과 카드 1080×1350·시드 링크·미니맵·전체보기/추적 토글·GA4 13종(이름 미전송)·AdSense head·`/privacy.html`·`adMode='own'`은 그대로 유지했다.
- **배포: 코드 커밋 `baa1851` (2026-12-23 08:42 KST) → push → 라이브 반영 08:42:37 KST** (Last-Modified `Tue, 22 Dec 2026 23:42:37 GMT`, 라이브 HTML sha256 앞16 `306d6a3c70b66f45` = 로컬과 동일) — `https://stepbystep-sketch.github.io/playground/neon-ladder.html`
- **검증: 로컬 330/330 PASS (08:38:44~08:41:08) · 라이브 330/330 PASS (08:43:01~08:45:27)** — 기존 268체크 유지(타이밍 기대값만 v1.2 계약으로 갱신) + 신규 62체크
- **7일 측정 기준선**: 핀볼 v1.1 구간(12-23 06:58~08:42, 약 1시간 44분) 종료·분리 보관 → **v1.2 구간 2026-12-23 08:42:37 ~ 12-30 08:42:37 KST**

## 1. 변경 파일
| 파일 | 변경 |
|---|---|
| `playground/neon-ladder.html` | v1.1 → **v1.2** (diff +416/−96, 2,883→3,152줄): 페이싱 상수·홀드 아크·구간별 시간 스케일(0.78/0.58/1.30/0.72/0.32) · 막판 어둠 `drawFinaleDim` · 초근접 카메라(2.02×) · 시각 전용 `teaseOffsetAt` · 히트스톱+화이트 플래시 · 4단계 피날레 · 심박/드럼롤/팡파르 · **무제한 플레이 정책(티켓 소모·일일 상한 제거)** |
| `playground/tools/verify_neon_pinball.py` | 268 → **330체크** (v12 신규 62: 정적 7·페이싱/결정론/홀드 15·런타임 연출 25·무제한 9·모바일 4·reduced 4 등) + 타임아웃 상향(러닝타임 2배+) + 허브 카드 수 동적 기대값(병렬 classic-snake 추가로 LIVE 4·25장) |
| `playground/index.html` | 지갑 규칙 문구 1줄만 갱신: `코너2 핀볼 드롭 완주 +1(횟수 제한 없음) · 한 판 더 무료·무제한 · 스킨 해금 −1` (병렬 classic-snake·스네이크 줄 무변경) |
| `playground/tools/NEON_PINBALL_v1.2_CHANGES.md` | 이 보고서 |
| 무변경(동결/병렬) | `playground/tail-cut-snake.html`·`playground/classic-snake.html`·`brain-snap.html`·`brain-levels.js`·`assets/playground-shared.js/css`·`assets/playground-home-data.js`·`ads.txt`·`privacy.html`·`sitemap.xml` — 미수정 |

## 2. 구현 내용

### 2-1. 쫄깃한 페이싱 — 관문·홀드·완급 (Chae ①)
- **관문 길이 2.3~2.6배**: `DROP_DELAY_MS 650→1100`·`REVEAL_MS 1750→2500`·`OVERVIEW_MS 200→260`·`stageDurFor(h)=clamp(1.05·√(h/430), 0.62, 1.25)`(was `0.42·√(h/430)`, 0.24~0.46)·소인원 압축 `paceFor(N)`(2명 0.65·3명 0.85·9~10명 1.08·그 외 1).
- **텐션 정지(홀드 아크 `pushHold`)** — 시뮬 시간이 실제로 흐르는 제자리 정지 구간(결정론·궤적에 포함):
  - 분기 게이트: 진입 예고 **0.26초** + 디플렉터 충돌 텐션 **0.28초** (+ 옆으로 튕긴 뒤 작은 홉 **추가 바운스** 0.10D)
  - 범퍼 존: 진입 예고 **0.22초** + 범퍼 **4연타**(상단 → 반대편 → 선택 쪽 → 같은 범퍼에 한 번 더 위로 튀는 **추가 바운스**, `bumperEvents 3→4`, `+COMBO ×4`)
  - 페그 피라미드: 결정 페그 체류 **0.20초(벽시계 0.625초)** + 슬롯 중심 페그 체류 **0.10초**
  - 5명 기준 홀드 5개: [0.26 · 0.28 · 0.22 · 0.20 · 0.10]초 (`compute().holdArcs`)
- **완급 조절(구간별 시간 스케일 `scaleSegments`, v1.1 단일 0.5× → 5모드)**: 분기 게이트 충돌~출구 **0.78×** · 범퍼 존 **0.58×** · 부스터 레일 **1.30× 가속** · 결정 페그 접근 **0.72×** · 결정 페그 충돌~안착 **0.32× 초슬로모션**. 벽시계 `landWallT`는 구간별 스케일 적분(`wallDuration`).
- **1판 길이(결정론, `compute('ABC234','coffee',N)` totalMs = landMs+히트스톱 120+REVEAL 2500)**:

| 인원 | 관문(타입) | 홀드 | landT(시뮬) | landMs | **totalMs** | 목표 |
|---|---|---|---|---|---|---|
| 2 | 1 (pyramid) | 2 | 1.296s | 4,303 | **6,923 (6.9초)** | ~6초 ✓ |
| 3 | 2 (gate>pyramid) | 4 | 3.059s | 6,732 | **9,352** | — |
| 4 | 3 (gate>bumper>pyramid) | 5 | 4.626s | 9,198 | **11,818** | — |
| **5** | **4 (gate>bumper>rail>pyramid)** | 5 | 5.33s | 9,581 | **12,201 (12.2초)** | 10~14초 ✓ |
| 6 | 5 | 7 | 6.454s | 10,900 | **13,520** | — |
| 7 | 6 | 8 | 7.07s | 11,764 | **14,384** | — |
| 8 | 7 | 8 | 7.477s | 11,835 | **14,455** | — |
| 9 | 8 | 10 | 8.863s | 13,517 | **16,137** | — |
| **10** | **9** | 11 | 9.428s | 14,340 | **16,960 (17.0초)** | 16~20초 ✓ |

  (v1.1: 2명 3.38초 · 5명 5.29초 · 10명 6.67초 → **약 2.05~2.56배**; 실측 벽시계 = 5명 12.08~12.22초 · 10명 16.9~17.0초 · 2명 6.97초)

### 2-2. 막판 초극적 피날레 (결정 페그 → 안착 → 도착)
1. **어둠 + 스포트라이트**: 결정 페그 충돌(`decisionT`)과 동시에 `dim`이 0~1로 켜져 도착까지 벽시계 약 2.7~3.6초 유지(5명 `dimLeadWallMs` 3,594). 화면 좌표 `drawFinaleDim`이 ① 구슬 중심 방사형 비네트(가장자리 `rgba(1,0,8,.76·k)`)로 보드 주변을 누르고 ② **최종 후보 2칸**(결정 페그 좌·우 후보 `candidatesAt(hits=R−1)`; 직전 관문은 3칸) 위로 떨어지는 **노란 스포트라이트 콘 빔+바닥 웅덩이**(`lighter`) ③ **구슬을 따라다니는 흰 스포트라이트 빔+헤일로**(화면 밖으로 나가도 구슬 추적 `spotBall`)를 그린 뒤, 그 위에 구슬을 다시 그려 구슬은 밝게 유지한다.
2. **초근접 줌인 + 초슬로모션**: 페그 피라미드 접근 1.02~1.42× → 결정 페그 충돌~슬롯 중심 페그 구간 **`CLIMAX_ZOOM = 2.02×`**(1.8~2.1×, 부드러운 kz 9/s 추적, y 오프셋 26) → 안착 전 1.62×로 살짝 물러남 → 도착 후 피날레 **0.62× 줌아웃**. 시간 스케일 **`SLOW_SCALE = 0.32×`**(0.28~0.35×).
3. **아슬아슬 리액션(시각화 전용)**: 결정 페그 체류 0.625초 동안 `teaseOffsetAt`이 **잘못된(반대) 후보 칸 쪽으로 최대 9~22 world px(관문 폭 비례, 5명 19.2) 기웠다가**(전반 0.16 멈칫 → 0.72까지 기움 → 스냅 복귀, 미세 흔들림 ±20%) **당첨 칸 쪽으로 꽂힌다.** 오프셋은 `drawBallAndTrail` 렌더 순간의 x에만 더한다 — `posAt`·궤적·`decideWinner`·당첨 칸은 불변(`v12_winner_dirs_match_v10_algorithm`: 전 인원·다수 시드에서 v1.0 알고리즘과 winner/dirs 완전 일치). 체류 시작에 `FINAL!`(기존) + `아슬아슬…!` 플로터.
4. **심장박동/드럼롤 빌드업 + 프리즈 플래시**: 결정 페그~도착 진행률 `pSlow`에 따라 심박 간격 520→230ms(**10회**, 레벨 0→0.97 점증) · 40% 진행 후 드럼롤 간격 110→42ms(**27틱**, 레벨 0→1) → **도착 순간 `HITSTOP_MS = 120` 프리즈**(loop가 시뮬·이펙트·카메라를 멈추고 화이트 플래시 `run.white` α 최대 0.96 유지, 7프레임 실측) → 프리즈가 끝나면 `landedAt` 기준 **4단계 피날레 타임라인**(0ms 슬롯 폭발 → 300ms 좌우 폭죽 → 640ms 대형 피날레 3발+컨페티 70 → 1040ms **메가 발리** 불꽃 3발+골드 컨페티 86+링, 최대 파티클 519~529) + 줌아웃 0.62 + **강화 팡파르**(브라스 화음·아르페지오·스네어/팀파니 롤·하이 스파클, 메가 preset 보너스) + `boomSound(1/2/3)`.
5. **존중**: `prefers-reduced-motion` — 셰이크 0·파티클 상한(최대 117 ≤ 150)·LED/배경 정지·화이트 플래시 α 0.42로 축소, 줌·초슬로모션·어둠·스포트라이트·결과는 정상. **음소거** — 모든 소리 큐(`heartbeat/drum/fanfare/boom/…`)는 기록만 하고 실제 재생(`playedCount`) 0 (`reduced_v12_muted_no_audio_played`·`snd_total 49`).

### 2-3. 무제한 플레이 정책 (Chae 추가 확정 — `"횟수제한은 필요 없지 않을까? 많이 하는게 이득이잖아"`)
- **한 판 더(`rerollBtn`·`oneMoreBtn`) 완전 무료·무제한**: `doReroll`에서 `PG.spendTickets` 제거 — 티켓 0장이어도 차단 토스트/티켓 모달 없이 새 시드로 바로 시작(`pinball_reroll` GA4는 유지, `ticket_spend(pinball_reroll)` 없음). 버튼 문구 `🎯 한 판 더 (무료)`.
- **일일 상한 폐지**: `DAILY_TICKET_CAP = 0`, `finishRun`은 완주할 때마다(횟수 제한 없이) `PG.addTickets(1,'pinball_complete')`·`completedToday[today] += 1`. 오늘 기록은 `N판`(예: `2판`)으로 표시. 결과 화면 `완주 티켓 +1`.
- **티켓 사용처 = 스킨 해금(1장)만**(꾸미기 요소, 기존 `spendTickets(SKIN_UNLOCK_COST)` 유지). 무료 티켓(하루 1장)·보상형 광고 의향(own, 지급 없음)·티켓 모달은 스킨 해금 보조용으로 유지하고 문구를 `한 판 더는 무료·무제한! 티켓은 스킨 해금(1장)에만`으로 갱신.
- 문구: 홈 미니노트 `플레이·한 판 더는 무료·무제한! 완주할 때마다 티켓 +1(횟수 제한 없음) · 스킨 해금 −1` · 규칙 ④ `완주하면 티켓 +1(횟수 제한 없이 매 판!) … 한 판 더는 무료·무제한` · 허브 지갑 규칙 1줄(`playground/index.html`) 갱신. `하루 3판`·`티켓 1장)`·`0 / 3판` 잔존 0건.
- **검증 실측**: ① 오늘 이미 5판 완주·티켓 0장 상태(시드뷰 부팅)에서 6판째 플레이 → 차단 모달 0·완주 +1·`completedToday 6` ② 결과 화면에서 티켓 0장으로 강제 후 `한 판 더` → 모달 0·새 시드 라운드 시작·잔액 0 유지 ③ 데스크톱 1·2판 완주 후 리롤 잔액 1→1(차감 없음)·2판 째 잔액 2·`ticket_spend`는 스킨 해금 1건뿐.

### 2-4. 유지·호환 (공정성·기능)
- **`decideWinner`(균등 1/N·브리지) 로직 v1.0과 동일** — 궤적 지터(RNG `neon-pinball-path-v1`), 홀드 아크는 시각·타이밍에만 영향. 같은 시드 = 같은 당첨자·같은 관문 방향·같은 길이(벽시계 포함 결정론).
- 참가자 2~10명(＋추가/−삭제·이름 12자 로컬 저장), 미션 4종, 스킨 3종, 음소거, 결과 카드 1080×1350(미니보드 800×2400+관문 밴드+실제 시드 궤적), 시드 링크 `?seed=&p=&n=&names=&mission=`·시드뷰, 미니맵, `전체보기/추적하기` 토글(`#camToggleBtn`), GA4 13종(이름 미전송·새 이벤트 없음), `<head>` AdSense 스니펫 1개, `/privacy.html` 푸터, `adMode='own'` — 모두 유지.
- 금지 문구(`잭팟`·`꽝`·`x5`·`90%`) 0건, 벤치마크 문자열 0건.

## 3. 검증 결과 (Playwright, 2026-12-23)
| 구분 | 결과 | 시각 (KST) | 비고 |
|---|---|---|---|
| 로컬 (`127.0.0.1:8787/playground/`) | **330 / 330 PASS** · 실패 0 | 08:38:44 ~ 08:41:08 | 콘솔 0 · 페이지 에러 0 · 같은 출처 4xx 0 · GA4 collect 전부 204 · 이름 유출 0 |
| 라이브 (`https://stepbystep-sketch.github.io/playground/`) | **330 / 330 PASS** · 실패 0 | 08:43:01 ~ 08:45:27 | 커밋 `baa1851` · 동일 검사 세트 · 5명 실측 12.10초 · `dim_lead 3.481초` · 콘솔/페이지 에러 0 · 4xx 0 · GA4 204 |

- 결과 파일: `playground/tools/verify-pinball-local.json` · `verify-pinball-live.json` (상세 지표 `_v12_compute_metrics`·`_v12_runtime_metrics`·`_mobile_camera_metrics`·`_reduced_metrics`).
- **구성: 기존 268체크 유지 + 신규 62 = 330.** 기존 이름·의도는 그대로 두고 v1.2 계약에 따라 기대값만 갱신한 항목: `compute_total_ms_range`·`fx_compute_total_ms_range`(→10~14초)·`fx_compute_slow_scale_constant`(→0.28~0.35)·`fx_camera_zoomin_max`(→1.8~2.12)·데스크톱/모바일/시드뷰/리롤 대기 타임아웃(8~15초→16~22초)·`reroll_started_new_seed`·`reroll_spend_event`(→리롤 ticket_spend 0건)·`second_round_earned_balance`·`onemore_started`·`home_stats_after_2_rounds`·`mobile_onemore_starts_round`·`mobile_home_today_1`(무제한 정책)·허브 카드 수 2건(병렬 classic-snake 추가로 LIVE 4·25장 → LIVE+준비중=카드 일관성). 병렬 작업으로 바뀐 허브의 실패 2건은 내 코드 문제가 아니라 classic-snake 커밋(`3b6b9c3`)으로 카드가 25장이 된 것 — 고정 숫자 대신 일관성 검사로 바꿔 통과시켰고 허브 파일은 지갑 규칙 1줄 외 미수정.
- **신규 62체크 요약**:
  - 정적 7: `v12_static_version`·`v12_static_constants`(0.32/120/2.02/3000/0.78/0.58/1.30/0.72/홀드 5종)·`v12_static_functions`·`v12_static_finale_stages_4`·`v12_static_copy_climax`·`v12_static_unlimited_copy`·`v12_static_unlimited_no_cap_code`
  - 페이싱/결정론 15: `v12_pacing_n2_6ish`(6,923ms)·`v12_pacing_n5_10_14`(12,201ms)·`v12_pacing_n10_16_20`(16,960ms)·`v12_pacing_monotonic`·`v12_winner_dirs_match_v10_algorithm`(전 인원×90시드 v1.0 알고리즘과 동일)·`v12_c5_holds_5`·`v12_c5_hold_durations`([100,200,220,260,280])·`v12_c5_extra_bumper_bounce`(4)·`v12_c5_tease_toward_wrong_side`·`v12_c5_tease_hold_wall_04_07`(625ms)·`v12_c5_dim_lead_2_4s`(3,594ms)·`v12_c5_scale_segments_5modes`([0.32,0.58,0.72,0.78,1.3])·`v12_c5_totalms_formula`·`v12_hitstop_constant_120`·`v12_climax_zoom_constant_18_21`·`v12_dim_window_constant`·`v12_scale_contrast_constants`·`v12_version_is_v12`
  - 런타임 연출 25(5명 시드 ABC234): `v12_runtime_real_n5_10_14s`(12.08초)·`v12_runtime_close_to_compute`·`v12_dim_on`(1.0)·`v12_dim_starts_late`·`v12_dim_stays_till_landing`·`v12_spot_candidates_2to3_include_winner`(2칸 [2,3]에 당첨 3 포함)·`v12_spot_halo_bright`·`v12_spot_halo_vs_edge_dark`·`v12_spot_beam_brighter_than_side`(구슬 위 빔 96 vs 옆 어둠 16)·`v12_spot_top_beam_vs_gap`(상단 빔 79 vs 빈틈 20)·`v12_zoom_climax_18_21`(2.02)·`v12_slowmo_observed_028_035`(0.32)·`v12_tease_observed_toward_wrong`(최대 18.1 world px·반대 방향·빠질 때만)·`v12_tease_wall_window`(0.35초 실측 / 625ms 체류)·`v12_tease_result_unchanged`·`v12_hitstop_observed`(프리즈 7프레임)·`v12_hitstop_white_flash`(0.96)·`v12_finale_stages_4`·`v12_finale_particles_burst`(525)·`v12_sound_heartbeat_build`(10회 0→0.97)·`v12_sound_drumroll_build`(27틱)·`v12_sound_fanfare_and_booms`(fanfare 1·boom 3)·`v12_sound_played_unmuted`(50)
  - 무제한 9: `v12_unlimited_reroll_no_ticket_spend`·`v12_unlimited_seedview_boot_zero_tickets`·`v12_unlimited_no_ticket_modal_on_play`·`v12_unlimited_play_at_zero_tickets`·`v12_unlimited_beyond_daily_cap_6th`·`v12_unlimited_reroll_at_zero_tickets` + 정적 2·문구 1
  - 모바일 4: `mobile_v12_climax_shot`·`mobile_v12_finale_shot`·`mobile_v12_dim_max`·`mobile_v12_zoom_climax_18_21`
  - reduced 4: `reduced_v12_muted_engaged`·`reduced_v12_muted_cues_logged`·`reduced_v12_muted_no_audio_played`·`reduced_v12_dim_still_shown`
- **GA4(로컬 합계)**: `page_view 8 · hub_view 1 · reward_ad_intent 2 · ticket_earn 3(free_alt·pinball_complete×2) · module_enter 1 · ticket_spend 1(pinball_skin_aurora) · pinball_skin_unlock 1 · game_start 6 · pinball_peg_hit 22 · game_finish 2 · card_download 1 · share 1 · pinball_reroll 1 · pinball_seed_view 3` — collect 전부 204, 이름 유출 0, 필수 13종 모두 발행.
- **reduced-motion**: flag on · 셰이크 0.0 · 파티클 최대 117(≤150) · 줌 0.222~2.02 · `max_dim 1` · 당첨 일치 · 음소거 `played_max 0`·큐 49 · 오류 0.

## 4. 스크린샷 (375×812@2x, 라이브) — 직접 눈 확인
- `downloads/pin_v12_climax_spotlight.png`: **STAGE 4/4 · 막판 어둠+스포트라이트(초근접 2.02×)** — 보드 주변이 어두워지고 구슬 헤일로·구슬 추적 빔·후보 2칸 콘 빔이 켜지며 구슬이 결정 페그에서 옆 칸 쪽으로 아슬아슬 기운 순간(`FINAL!`·`아슬아슬…!`). (라이브 캡처, 시드 4WZ8L8, 750×1624 PNG)
- `downloads/pin_v12_finale.png`: **4단계 피날레 줌아웃(0.62×)** — 당첨 칸(도윤) 금색 강조+골드 라이트 빔·불꽃 폭발·컨페티·LED win 체이스·`🎉 도착!`. (라이브 캡처, 750×1624 PNG)
- 그 외 라이브 `screenshots/playground-pinball-live/`: `v12_tease_spotlight_desktop.png` · `pin_v12_*.png` · `flashy_01~04` · `pin_01~12`.

## 5. 배포·측정
- 코드 커밋 **`baa1851`** (2026-12-23 08:42 KST, `playground/neon-ladder.html`·`playground/tools/verify_neon_pinball.py`·`playground/index.html` 지갑 문구 1줄·`NEON_PINBALL_v1.2_CHANGES.md` 만 스테이징 — 병렬 작업의 `tail-cut-snake.html`·`verify_tail_cut_snake.py` 작업트리 변경은 건드리지 않음) → push(`aee5e34..baa1851`).
- 라이브 반영 **08:42:37 KST** (08:42:54 폴링에서 sha256 앞16 `306d6a3c70b66f45` 로컬=라이브 일치 확인).
- **측정 기준선**: 핀볼 v1.1 구간(12-23 06:58~08:42) 종료·분리 보관 → **v1.2 구간 2026-12-23 08:42:37 ~ 12-30 08:42:37 KST**. 스네이크·클래식 스네이크·모듈1·허브 측정은 각 담당 기록 유지.

## 6. 남는 것 / 다음
1. **허브 쪽 문구**: `playground/assets/playground-home-data.js`·카드 설명에는 티켓 한도 문구 없음(확인). 허브 25장(LIVE 4)은 classic-snake 병렬 커밋분 — 내 커밋은 허브 지갑 규칙 1줄만.
2. 실기기(사람 손) 체감 QA·Web Audio 실제 청음은 미실시(헤드리스 Chromium 1280·375 검증까지). `prefers-reduced-motion` 환경에서도 초슬로모션·어둠·스포트라이트·4단계 피날레는 유지되고 셰이크·파티클만 축소된다.
3. `2명 ~6.9초`는 목표 "약 6초"보다 +0.9초(단일 관문 나머지가 관문 전체 높이를 차지해 초슬로모션 구간이 2.66초 고정) — `paceFor(2)=0.65`로 맞췄고 5명 12.2초·10명 17.0초는 목표 범위 안.
4. `verify` 타임아웃·허브 카드 수 기대값은 v1.2 러닝타임·병렬 코너 추가에 맞춰 조정됨(§3).
