# 놀이터 아케이드 「꼬리 절단 스네이크」 v2.1.0 변경·검증 보고서 — 사냥꾼 봇 꼬리 추격 AI · 꼬리 끝(tip) 위험 · 역습 보너스 · 무제한 플레이 (2026-12-23)

## 0. 한 줄 요약
Chae 피드백(`"꼬리자르기는 적들도 나를 자르려고 달려들게 해주고 꼬리 끝을 건드려도 안되게 해줘. 먹으면 길어지면서 점수가 높아지는거두고. 꼬리 잘라도 점수 높아지고."`)과 추가 확정(`"횟수제한은 필요 없지 않을까? 많이 하는게 이득이잖아"`)에 따라
`playground/tail-cut-snake.html`(귀여운 3D 아기 뱀 v2.0.0)을 **v2.1.0**으로 업그레이드했다.
봇 절반(거대 봇0 포함)이 **사냥꾼**이 되어 **12칸 안**의 플레이어 **몸통·꼬리 끝(tip)을 BFS 최단 경로로 추격·가로채고**, 머리·눈에 **주황-빨강 경고 글로우** + **미니맵 위협 링**으로 미리 알린다. 물리면 몸통은 **꼬리 절단 피해(길이 감소·별가루 유실·봇 점수)**, **꼬리 끝(tip)·머리 정면·머리 바로 뒤는 치명상**이다. 모든 뱀의 **아주 끝 꼬리 1칸(tip)** 은 **붉은 가시 4개 + 붉은 링** 표식이 붙고, **적 꼬리 끝에 내 머리로 부딪히면 절단 대신 위험(게임오버/부활)** 이다. 달려드는 봇을 **역으로 절단하면 역습 보너스 +60**. 먹이 = **길이 +1·점수 +10**(황금 +2·+30), 절단 = **칸당 +8점**(KO +40·1등 역전 +150) 유지.
추가로 **무제한 플레이 정책**: **부활은 무료·무제한**(티켓 0장·횟수 제한 없음), **일일 적립 상한 폐지**(완주할 때마다 +1·역전 성공마다 +1), **티켓은 스킨 꾸미기 해금에만** 사용(플레이·재도전을 막는 제한 없음).
3D WebGL(Three.js r158)+2D 폴백, 48×48 아레나, 10칸 시야 안개, 미니맵, 연속 상대 터치 드래그·멀티터치 ✂️·키보드, 스킨 3종, 1080×1350 결과 카드, AdSense head, `/privacy.html`, `adMode='own'`, GA4 모두 유지.

- **v2.1.0 배포**: 코드 커밋 `0b21938` (08:57 KST push) → 라이브 반영 확인 **2026-12-23 08:58:12 KST** (`last-modified` Tue, 22 Dec 2026 23:58:12 GMT · content-length 223532) · 라이브=로컬 sha256 앞12 **`48e7f844ff3d`** 일치
- **v2.1.0 로컬 검증: 418 / 418 PASS** (2026-12-23 08:53:40 ~ 08:56:55 KST) · **라이브 검증: 418 / 418 PASS** (08:58:25 ~ 09:01:41 KST) — 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 전부 204 · 필수 이벤트 16종(신규 `snake_bot_attack`·`snake_bitten` 포함) 전부 발행
- **7일 측정 기준선(스네이크만): 2026-12-23 08:58 KST ~ 2026-12-30 08:58 KST** (v2.0.0 구간은 분리 보관)
- 필수 증빙 스크린샷(라이브 캡처, 실제 픽셀 확인): `/workspace/downloads/snake-v2.1-3d-375px.png`(375px 모바일 3D 캔버스 686×688 — 공격 봇 주황 경고 글로우·붉은 눈, 꼬리 끝 붉은 링·가시, 미니맵 위협 링) · `/workspace/downloads/snake-v2.1-3d-375px-full.png`(750×1624 풀 뷰포트)
- 검증 산출물: `playground/tools/verify-snake-local.json` · `verify-snake-live.json` · 스크린샷 `screenshots/playground-snake-local|live/`(신규 `pg3_desktop_13_attack_ai.png`·`pg3_mobile_07_attack_375.png`)

## 1. 변경 파일
| 파일 | 변경 |
|---|---|
| `playground/tail-cut-snake.html` | v2.1.0 — 사냥꾼 봇 AI(`hunter`·`attacking`·BFS 추격/가로채기 `botAttackMove`·`pickAttackTarget`·`botBitePlayer`)·꼬리 끝 위험(`playerTick` tip 충돌·`botBitePlayer` 치명상)·역습 보너스(+60, 충돌·폭탄)·3D 경고 글로우/붉은 가시·링(인스턴스 `rage`·`rageEye`·`tipSpike`·`tipRing`)·2D 폴백 동일 연출·미니맵 위협 링/꼬리 끝 점·HUD `⚠ 추격 봇 N`·무제한 플레이 정책(부활 무료·무제한 `REVIVE_COST=0`, 일일 상한 폐지, 티켓=스킨 전용)·문구/메타 `v2.1.0` (503+/105−) |
| `playground/tools/verify_tail_cut_snake.py` | v2.1.0 신규 체크(사냥꾼 배정·12칸 공격 전환/18칸 해제·공격 간격×0.82·꼬리 끝 추격·가로채기·꼬리 물림 피해·치명상 3종·적 꼬리 끝 위험/끝 바로 앞 절단·중간 몸통 절단 점수·내 꼬리 끝·역습 보너스(충돌·폭탄)·먹이 +1/+10·+2/+30·3D/2D 픽셀 텔레그래프·미니맵/HUD·무제한 플레이 정책 6종) + 무제한 플레이 반영한 기존 체크 갱신 + 허브 병렬 변경(클래식 스네이크 LIVE 합류) 기준 갱신 → 총 418체크 (v2.0.0 340 → 418, +78) |
| `playground/tools/TAIL_CUT_SNAKE_v2.1.0_CHANGES.md` | 이 문서 |
| 무변경(동결, HEAD와 바이트 동일 6/6 PASS) | `playground/brain-snap.html`·`playground/brain-levels.js`·`playground/assets/playground-shared.js`·`playground/assets/playground-shared.css`·`ads.txt`·`privacy.html` |
| 무변경(병렬 작업 보호) | `playground/neon-ladder.html`(핀볼 v1.2)·`playground/classic-snake.html`(신규 클래식 뱀)·허브 `index.html`·`playground-home-data.js` — 건드리지 않음 |

## 2. v2.0.0 → v2.1.0 기능 변경
### 2-1. 사냥꾼 봇 AI — "적들도 나를 자르려고 달려들게"
- **사냥꾼 배정**: `newRun`에서 봇별 `hunter = (i===0) ? true : rng() < HUNTER_RATIO(0.5)` — 시드 RNG로 결정적, 15마리 중 약 절반(실측 5~8마리). 거대 봇0은 항상 사냥꾼. 비사냥꾼은 기존 먹이 탐색 AI 그대로.
- **공격 모드 전환(공정한 텔레그래프)**: `botTick`에서 사냥꾼 봇의 머리가 플레이어 몸통과 **체비쇼프 12칸 이내**(`ATTACK_RANGE=12`, 시야 10칸보다 살짝 넓음)면 `attacking=true`(+ 1회성 GA4 `snake_bot_attack`), **18칸 초과**(`ATTACK_LEASH=18`)면 해제(히스테리시스). 시작 3초 무적·부활 2.2초 무적 동안은 공격 모드 자체가 꺼져 안전.
- **추격·가로채기**: `pickAttackTarget` = ① 플레이어 **몸통(index≥1)·꼬리 끝(tip)** 중 가까운 곳(꼬리 끝에 -1.6 가점) ② 플레이어 머리 **진행 방향 앞 2~5칸**(가로채기) 중 더 가까운 목표를 잡고, `botAttackMove`가 **BFS 최단 경로**(봇 몸통·폭탄 반경은 회피, 플레이어 셀은 통과 가능)로 한 칸씩 달려든다. 바로 옆에 플레이어 셀이 있으면 **즉시 물기**(꼬리 끝 우선, 머리는 후순위).
- **공격 속도**: 공격 모드 봇의 이동 간격 = `tickMs × ATTACK_SPEED_MULT(0.82)` — 일반 190~250ms → 공격 중 156~205ms(실측 229 → 188ms).
- **텔레그래프**: 3D — 공격 봇 **머리 주변 주황빛 경고 오라**(`rage`, 맥동)·**눈동자 붉은-주황 발광**(`rageEye` 2점)·머리색 주황 틴트 / 2D 폴백 — 머리 뒤 주황 글로우 + 눈동자 주황-빨강 발광 / **미니맵** — 위협 링(주황 점선 맥동)+주황 삼각 경고 / **HUD** — `⚠ 추격 봇 N마리 달려드는 중!`.

### 2-2. 꼬리 끝(tip) 위험 규칙 — "꼬리 끝을 건드려도 안되게"
- **적 봇이 내 몸통을 물면 피해**(`botBitePlayer`): 물린 지점부터 꼬리가 잘려 **길이 감소** + 잘린 마디가 **별가루 오브로 흩어져 유실**(최대 48개, 플레이어·봇 모두 먹을 수 있음) + 봇 점수 `+severed×8`, 플레이어는 shake·🦷 꼬리 물림 연출, GA4 `snake_bitten`.
- **치명상(부활/게임오버)**:
  - 적이 내 **꼬리 끝(tip, index len-1)** 을 물면 `crash('tip')` → 부활 모달(무료 부활) 또는 포기→게임오버 결과("적 꼬리 끝 — 건드리면 위험!").
  - 적이 내 **머리 바로 뒤(index 1 < BITE_FATAL_KEEP=2)** 를 물면 `crash('bitten')`.
  - 적이 내 **머리(index 0)** 로 들어오면 `crash('bot')` — 머리 정면 충돌.
- **내 머리가 적의 꼬리 끝(tip)에 부딪히면** 절단이 아니라 `crash('tip')` — 위험! (기존 `머리(index 0) 제외 몸통 절단`은 **index 1 ~ len-2** 로 유지 — 끝 바로 앞칸까지 절단 가능, 끝 1칸만 위험.)
- **내 꼬리 끝**도 그대로 위험(내 몸 충돌 `crash('self')` — 꼬리가 안 비켜줄 때 끝칸에 부딪히면 충돌).
- **표식**: 모든 뱀의 아주 끝 1칸에 **붉은 위험 표식** — 3D: 끝 마디 붉은 틴트 + **붉은 위험 링**(`tipRing`) + **가시 4개**(`tipSpike`, 천천히 회전) / 2D 폴백: 붉은 점선 링 + 삼각 가시 4개 + 붉은 틴트 / 미니맵: 꼬리 끝 붉은 점. 타깃 하이라이트(✂️)는 끝 1칸을 제외한 절단 가능 몸통에만 표시.

### 2-3. 먹이 = 길이·점수 상승 · 절단 = 점수 상승 · 역습 보너스
- 먹이: 사과·딸기·나뭇잎 **길이 +1·점수 +10**, 황금 사과 **길이 +2·점수 +30** (기존 유지, 이번 검증에서 재확인).
- 절단: 봇 몸통 절단 **칸당 +8점**(KO +40·1등 거대 뱀 역전 +150·연속 명중 ×2→×3 유지), 잘린 몸통 → 별가루 오브(+15). 미니맵·3D 타깃 링 유지.
- **역습 보너스**: **공격 모드(달려드는) 봇**을 역으로 절단하면 **+60점** 추가(충돌 절단·꼬리 폭탄 모두, 배율 적용) + "역습! +N" 연출·sfx.reversal + GA4 `snake_cut_hit`에 `attack_bot`·`revenge` 파라미터 추가.

### 2-4. 무제한 플레이 정책 (Chae 추가 확정: "횟수제한은 필요 없지 않을까? 많이 하는게 이득이잖아")
- **부활 무료·무제한**: `REVIVE_COST=0` · 티켓 소모 없음 · `revivesLeft=-1`(무제한) · 몇 번이든 부활 모달에서 "🛟 무료로 부활하기 (티켓 0장 · 무제한)" → `reviveCount` 증가. 포기 버튼을 눌러야 게임오버 결과로 종료.
- **일일 횟수 상한 폐지**: 완주(timeup)할 때마다 **+1티켓**, 역전 성공(1위 또는 역전 보너스)마다 **+1티켓** — 하루 3판/하루 1회 상한 제거(5연속 완주 시 +10 확인). 홈 통계 "오늘 완주"는 `N판`(상한 표기 제거).
- **티켓은 스킨 꾸미기 전용**: 스킨 해금 −1만 유지. 플레이·재도전·부활을 막는 제한 없음(티켓 0장에서도 시작·재도전·부활 가능). 티켓 모달 문구도 "티켓은 스킨 해금(꾸미기)에만, 플레이·재도전·부활은 티켓 없이 무제한"으로 갱신. 보너스 무료 티켓·광고 티켓(공용 지갑)은 보상으로 유지.
- 검증 반영: 부활 2회 연속 무료(티켓 소모 0·balance 불변·`snake_revive` tickets=0/free=1), 5연속 완주 +10티켓, 결과→다시 도전 무제한, 홈 `N판` 라벨, 티켓 모달 문구 체크.

### 2-5. 문구·메타·버전
- `<meta name="version" v2.1.0>`·푸터 `v2.1.0`·`APP_VERSION='v2.1.0'`·디버그 `RENDER='baby-snake-v2.1.0'`·meta 설명/og·히어로에 사냥꾼 봇 추격·꼬리 끝 위험·역습 추가.
- 규칙(`.rules`) 갱신: ① 먹이 = 길이 +1·점수 +10 / 황금 +2·+30 ② 머리만 빼고 어디든 절단(칸당 +8점·KO +40·역전 +150, 절단=점수 상승) ③ **꼬리 끝(붉은 가시 1칸)은 위험** ④ **사냥꾼 봇의 추격**(12칸·주황빛 경고·미니맵 위협 링·몸통 물림/꼬리 끝·머리 정면 치명상) ⑤ **역습 보너스 +60** ⑥ 충돌·부활 무료·무제한(플레이·재도전 횟수 제한 없음) ⑦ 티켓(스킨 꾸미기 전용): 완주마다 +1·역전마다 +1 — 횟수 제한 없이 많이 할수록 이득.
- 유지: 무료 오락용·유료 결제 없음·현금/상품/경품 없음·개인정보 직접 수집 없음·`../privacy.html`·AdSense `ca-pub-3391503365418430` head 1개·`adMode='own'`·사행성 문구 0.

## 3. 검증 결과 (Playwright, 2026-12-23)
| 구분 | 결과 | 시각 (KST) | 비고 |
|---|---|---|---|
| 로컬 (`127.0.0.1`) | **418 / 418 PASS** · 실패 0 | 08:53:40 ~ 08:56:55 | 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 전부 204 · 필수 16종 이벤트 전부 발행 |
| 라이브 (`https://stepbystep-sketch.github.io/playground/`) | **418 / 418 PASS** · 실패 0 | 08:58:25 ~ 09:01:41 | 커밋 `0b21938` · 콘솔 0 · 페이지 에러 0 · 4xx 0 · GA4 collect 전부 204 · 모바일 렌더 트레일 3D 유지 |

### 3-1. v2.1.0 신규 체크 요약 (로컬·라이브 공통 PASS)
| 분류 | 체크 (발췌) |
|---|---|
| 상수·API | `v210_constants_version`(v2.1.0·baby-snake-v2.1.0)·`v210_attack_constants`(RANGE 12·LEASH 18·SPEED 0.82·RATIO 0.5·REVENGE 60·FATAL_KEEP 2)·`v210_attack_info_api`·`v210_policy_constants`(REVIVE_COST 0·UNLIMITED_PLAY true·SKIN_UNLOCK 1) |
| 사냥꾼 배정·전환 | `v210_hunters_half_assigned`(5~8/15·거대 봇0 사냥꾼)·`v210_deployed_mix_hunters_and_calm`(웨이브6 중 사냥꾼·평온 혼재)·`v210_no_attackers_before_first_tick`·`v210_hunter_not_attacking_beyond_12`(13칸 밖 false)·`v210_non_hunter_never_attacks`(6칸 안이어도 false)·`v210_hunter_enters_attack_within_12`(8칸 뒤 → 즉시 공격·17,24로 추격) |
| 추격·속도·치명상 | `v210_attacker_moves_toward_tail`·`v210_attack_speed_gap_x082`(실측 229→188ms)·`v210_attacker_flags_all_while_chasing`·`v210_tail_tip_bite_crash`(꼬리 끝 물림 → crash tip·hits 0·score 0)·`v210_tail_tip_bite_revive_modal`·`v210_tip_bite_result_gameover`("적 꼬리 끝" 원인 표시)·`event_snake_bot_attack`·`event_snake_crash_tip` |
| 봇 물림 피해 | `v210_bot_bite_cuts_tail_len_half`(8→4칸·bites 1·tailLost 4)·`v210_bot_bite_player_keeps_head_side`·`v210_bot_bite_scatters_shards`((20,24)(18,24) 별가루 2)·`v210_bot_bite_bot_scores`(봇 +32·머리 (20,24))·`v210_bot_bite_near_head_fatal`(idx1 → crash bitten)·`v210_bot_bite_near_head_revive_modal`·`v210_bot_headon_crash`(crash bot)·`event_snake_bitten_cut`·`event_snake_crash_bitten` |
| 꼬리 끝 규칙 | `v210_player_hits_enemy_tip_crash`(적 tip 부딪힘 → crash tip·절단 0·봇 무손상)·`v210_enemy_tip_crash_revive_modal`·`event_snake_crash_player_tip`·`v210_enemy_second_last_cuttable`(끝 바로 앞 idx3 절단 → 봇 5→3·severed 2·+16)·`v210_second_last_cut_scatters_shards`·`v210_mid_body_cut_scores`(중간 idx5 절단 → severed 6·+48·별가루 3)·`v210_self_tip_crash`(내 꼬리 끝 → crash self) |
| 역습 보너스 | `v210_revenge_collision_bonus_60`(4칸 절단 32+60=92·reve 1)·`v210_revenge_bomb_bonus_60`(3칸 절단 24+60=84·봇 6→3)·`event_revenge_collision`·`event_revenge_bomb`(attack_bot 1·revenge 1) |
| 먹이·점수 | `v210_eat_orb_len_plus1_score_plus10`(len 4→5·+10)·`v210_eat_gold_len_plus2_score_plus30`(len 5→7·+30 → 40) |
| 텔레그래프 3D | `v210_3d_attack_glow_instances`(attackers 1·rage 1·rageEye 2)·`v210_3d_tip_markers_every_snake`(tipRing 3·tipSpike 12)·`v210_minimap_threat_and_tips`(threats 1·tips 3)·`v210_minimap_threat_orange_pixels`·`v210_hud_attacker_warning_line`("⚠ 추격 봇 1마리")·`v210_3d_capture_704`·픽셀 실측 `_v210_px3d_measure`: 공격 봇 머리 red 720·orange 582·dark 0 vs 평온 봇 red 18·orange 23·dark 44 → `v210_px3d_attacker_head_red_orange_glow`·`v210_px3d_attacker_eyes_glow_cover_pupil`(눈동자 붉은 발광이 동공 덮음)·플레이어 꼬리 끝 red 444 vs 몸통 75 → `v210_px3d_player_tip_red_marker`·`v210_px3d_bot_tip_red_marker`(red 349) |
| 텔레그래프 2D 폴백 | `fb_v210_force2d_mode`·`fb_v210_2d_attack_glow_orange`(공격 머리 orange 232 vs 평온 104)·`fb_v210_2d_attack_eye_red`(red 54·dark 0 vs 평온 dark 16)·`fb_v210_2d_tip_red_marker`(끝 red 238 vs 몸통 73)·`fb_v210_2d_bot_tip_red_marker`(197)·`fb_v210_2d_minimap_threat_hud`·`fb_v210_2d_no_errors` |
| 무제한 플레이 | `revive_btn_free_unlimited_label`·`revive_msg_unlimited_copy`·`revive_no_ticket_spend`·`revive_state`(balance 1 불변·revivesLeft -1·reviveFree·reviveCount 1)·`event_snake_revive_free_param`(tickets 0·free 1)·`second_crash_modal_again_unlimited`·`v210_revive_twice_free_unlimited`(2번째 부활도 무료)·`third_crash_modal_still_open`·`give_up_ends_round_crash`·`v210_daily_complete_ticket_no_cap_5x`(5연속 완주 모두 earned 1·bonus 1)·`v210_daily_ticket_balance_grows_10`(+2×5=+10)·`v210_daily_no_ticket_spend`·`v210_play_again_btn_enabled`·`v210_play_again_unlimited_start`(티켓 소모 0·모달 0)·`v210_stat_today_no_cap_label`("1판"·"오늘 완주"·상한 표기 없음)·`v210_ticket_modal_skin_only_unlimited_copy`·`v210_rules_unlimited_play_copy`(무료·무제한·횟수 제한 없이·많이 할수록 이득·하루 3판/하루 1회 문구 0) |
| 모바일 375px | `mobile_v210_attack_glow_and_tip_3d`(mode 3d·attackers 1·rage 1·rageEye 2·tipRing≥2·tipSpike≥8)·`mobile_v210_minimap_threat_hud` + 기존 터치 드래그 4방향·연속 90°·데드존·180° 차단·멀티터치 ✂️ pointerId 분리 전부 PASS 유지 |
| 문구 | `v210_rules_hunter_and_tip_copy`·`v210_rules_food_len_score_copy`·`v210_rules_cut_score_copy`·`v210_hero_copy_hunter_tip`·`v200_no_worm_wording`(지렁이 0건) |

### 3-2. 기존 체크 유지·갱신
- v1.1.x~v2.0.0 체크 유지(터치 드래그·스킨·결과 카드·GA4·3D 안개/카메라/미니맵·머리 제외 절단 등). AI 격리용으로 웨이브 타이밍·넓은 아레나 봇 탐험 시나리오에만 디버그 `setHunters(false)`를 사용하고, 사냥꾼 AI 자체는 전용 시나리오(16장)에서 검증.
- 무제한 플레이 반영으로 갱신: 부활 티켓 소모 체크 → `revive_no_ticket_spend`, 2번째 충돌은 게임오버 대신 **또 부활**(2회 무료) 후 3번째 충돌에서 '포기'→게임오버, 잔액 기대값 +1(허브 무료티켓 1 → 완주·역전 +2 = 3 → 스킨 −1 = 2), 홈 통계 `1/3`→`1판`.
- 허브 기준 갱신(병렬 작업으로 클래식 스네이크 LIVE 합류): 카드 24→25·LIVE 3→4·아케이드 LIVE 1→2·힌트 `지금 바로 2종` (08:34 KST 라이브 반영분). 꼬리 절단 스네이크 카드·첫 번째 아케이드 카드 위치는 그대로 PASS.

## 4. 알려진 한계 / 다음
1. **실기기(사람 손) 시각·조작감 QA 미실시** — 헤드리스 Chromium(데스크톱 1280·모바일 375 DPR 2, SwiftShader WebGL)과 캔버스 캡처·스크린샷 검증까지.
2. 난이도 밸런스(사냥꾼 비율 0.5·12칸·공격 간격 0.82×·꼬리 끝 치명상)는 시뮬레이션 실측 기반 — 실플레이 후 조정이 필요하면 상수(`ATTACK_RANGE`·`ATTACK_LEASH`·`ATTACK_SPEED_MULT`·`HUNTER_RATIO`·`ATTACK_REVENGE_BONUS`·`BITE_FATAL_KEEP`)만 바꾸면 된다.
3. 7일 컷오프 측정 기준선은 v2.1.0 배포 시각(12-23 08:58 KST)으로 리셋 필요.
4. GA4 이벤트가 추가됨(`snake_bot_attack`, `snake_bitten`, `snake_cut_hit.attack_bot/revenge`, `snake_revive.free/count`, `snake_complete.bites/tail_lost/revenge`) — 대시보드/보고서에서 활용 가능.
