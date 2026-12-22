# 배경·소품 자료 목록 (catalog)

만들기 전에 먼저 찾아 보고 다시 쓴다. 상태: 기획 / 제작 / 검수 / 승인. 키즈 = 키즈 영상에 써 본 적 있음.

## 키즈 배경

| 이름 | 쓰임 | 상태 | 쓰인 편 |
|---|---|---|---|
| kids_meadow | 초원, 버섯집, 가지 있는 나무, 놀이터, 움직이는 풀·구름·나비 (2026-12-22 새로 만듦) | 승인 (새 모습 2026-12-22 승인) | one_cookie, nubi_ball, mellow_race |
| kids_snow_hill | 눈 언덕, 둥근 눈 집, 썰매 비탈, 눈 모자 나무 (기획서: briefs/kids_snow_hill.md) | 승인 (2026-12-21) | - |
| kids_track | 운동장 4줄 타원 트랙 (출발선 y 0, 결승선 y 64), 풍선 아치, 벤치, 깃발 줄, 움직이는 풀·나무·구름 (briefs/kids_track.md) | 제작 (검수 전, 2026-12-22) | - |
| kids_beach | 얕은 바닷가, 모래, 파라솔, 둥근 오두막 (briefs/kids_beach.md) | 기획 | - |
| kids_bedroom | 실내 잠자리 방, 침대, 달 창, 등, 깔개 (briefs/kids_bedroom.md) | 기획 | - |

## 다른 배경 (로블록스 스타일, 키즈에는 쓰지 않음)

dining_room, doctor_office, map_room, maze_aerial, maze_deadend, maze_exit, maze_gate, maze_hall, north_pole, playground

## 화면 효과 (효과제작팀)

plan.json의 beat에 `"fx": [{"type": "snow", "amount": "light"}]` 한 줄. 쓰는 법: `bounce/STORY_PIPELINE.md` "Screen effects". 검수: `python tools/asset_check.py fx <이름> --render`.

| 이름 | 무엇 | 양 | 상태 | 쓰인 편 |
|---|---|---|---|---|
| fx_snow (`snow`) | 크고 둥근 눈송이가 천천히 흔들리며 내림. 앞·중간·뒤 3층, 얼굴 앞은 비움 | light, medium | 승인 (2026-12-21) (보고서 reviews/asset-build-fx.md, 사진 reviews/img/asset-fx_snow*-sheet.jpg·-phone.jpg; kids_meadow·kids_snow_hill에서 확인) | - |
| fx_rain (`rain`) | 짧고 부드러운 하늘색 빗줄기 + 땅에 작은 동그라미. 번개·어두워짐 없음 | light, medium | 승인 (2026-12-21) (보고서 reviews/asset-build-fx.md, 사진 reviews/img/asset-fx_rain*-sheet.jpg·-phone.jpg; kids_meadow에서 확인) | - |

나중에 할 것 (검수 권장, 2026-12-22): ① 비 동그라미가 물웅덩이(`puddle`)·디딤돌 위에서도 보이게 높이 맞추기 (지금은 평평한 한 높이라 웅덩이 밑에 숨음, E6 전에). ② 우산 아래 비 막기 (E7 "One Umbrella" 전에). ③ 언덕 세트에서는 동그라미가 떠 보일 수 있어 `"ripples": false`. ④ 흐린 하늘·빗소리는 다른 팀과 함께.

## 소품

| 이름 | 크기 (스터드) | 손 소품 | 키즈 | 상태 |
|---|---|---|---|---|
| controller | (1.4, 0.8, 0.45) | O |  | 승인(기존) |
| mug | (0.9, 0.7, 0.9) | O |  | 승인(기존) |
| knife | (0.25, 2.0, 0.12) | O |  | 승인(기존) |
| soda | (0.55, 0.55, 1.0) | O |  | 승인(기존) |
| toothbrush | (0.18, 1.5, 0.2) | O |  | 승인(기존) |
| ticket | (1.0, 0.04, 0.55) | O |  | 승인(기존) |
| remote | (0.4, 1.3, 0.18) | O |  | 승인(기존) |
| remote_floor | (0.4, 1.3, 0.18) |  |  | 승인(기존) |
| cookie | (0.6, 0.6, 0.15) | O | O | 승인(기존) |
| big_cookie | (1.25, 1.25, 0.2) | O | O | 승인(기존) |
| cookie_piece | (0.6, 0.85, 0.2) | O | O | 승인(기존) |
| cookie_pieces | (1.6, 1.6, 0.2) | O | O | 승인(기존) |
| pizza_slice | (1.0, 1.4, 0.15) | O |  | 승인(기존) |
| homework | (1.3, 1.7, 0.12) | O |  | 승인(기존) |
| homework_desk | (2.2, 1.6, 0.2) |  |  | 승인(기존) |
| lamp | (1.4, 1.4, 3.2) |  |  | 승인(기존) |
| lamp_broken | (3.0, 2.4, 0.6) |  |  | 승인(기존) |
| mud | (4.5, 3.5, 0.06) |  |  | 승인(기존) |
| cookie_jar | (1.3, 1.3, 1.7) |  |  | 승인(기존) |
| plates_broken | (3.2, 2.6, 0.2) |  |  | 승인(기존) |
| plate_stack | (1.6, 1.6, 0.7) |  |  | 승인(기존) |
| tray | (1.8, 1.3, 0.55) | O |  | 승인(기존) |
| pizza_box | (2.4, 2.4, 0.5) | O |  | 승인(기존) |
| nest | (1.8, 1.8, 0.7) |  | O | 승인(기존) |
| night_light | (0.5, 0.25, 0.7) |  |  | 승인(기존) |
| console | (3.0, 1.6, 2.6) |  |  | 승인(기존) |
| skateboard | (0.9, 2.8, 0.45) |  |  | 승인(기존) |
| bike | (0.7, 4.6, 3.0) |  |  | 승인(기존) |
| swing_set | (10.0, 4.0, 7.0) |  | O | 승인(기존) |
| bleachers | (12.0, 6.0, 4.5) |  |  | 승인(기존) |
| stairs | (5.0, 6.0, 3.0) |  |  | 승인(기존) |
| marker | (0.5, 0.5, 2.7) | O |  | 승인(기존) |
| pool_noodle | (0.64, 5.0, 0.64) | O | O | 승인(기존) |
| oven_mitt | (0.9, 0.7, 1.0) | O |  | 승인(기존) |
| mailbag | (1.5, 0.6, 1.4) | O |  | 승인(기존) |
| microphone | (1.2, 1.2, 4.9) |  |  | 승인(기존) |
| soccer_ball | (1.3, 1.3, 1.3) |  | O | 승인(기존) |
| ball | (0.84, 0.84, 0.84) | O | O | 승인(기존) |
| big_tree | (4.8, 4.8, 8.0) |  | O | 승인(기존) |
| cereal_bowl | (1.6, 1.6, 0.7) |  |  | 승인(기존) |
| wedding_arch | (8.0, 1.0, 7.8) |  |  | 승인(기존) |
| rocking_chair | (2.2, 2.8, 4.0) |  |  | 승인(기존) |
| shelf_photo | (3.0, 0.9, 1.4) |  |  | 승인(기존) |
| sandbox | (9.0, 8.4, 0.9) |  | O | 승인(기존) |
| slide | (3.0, 11.0, 6.4) |  | O | 승인(기존) |
| jungle_gym | (6.4, 3.4, 5.0) |  | O | 승인(기존) |
| exam_bed | (2.7, 6.1, 3.2) |  |  | 승인(기존) |
| medical_cabinet | (4.1, 1.7, 5.2) |  |  | 승인(기존) |
| maze_door | (7.4, 2.0, 36.0) |  |  | 승인(기존) |
| maze_slab | (16.0, 3.0, 36.0) |  |  | 승인(기존) |
| door_leaf | (3.6, 0.4, 5.6) |  |  | 승인(기존) |
| statue_broken | (4.4, 4.4, 8.4) |  |  | 승인(기존) |
| puddle | (4.4, 4.4, 0.1) |  | O | 승인(기존) |
| fallen_slab | (9.0, 7.0, 7.5) |  |  | 승인(기존) |
| map_paper | (1.5, 0.05, 1.15) | O |  | 승인(기존) |
| map_stack | (2.6, 2.0, 9.8) |  |  | 승인(기존) |
| map_pile | (3.0, 2.0, 0.4) |  |  | 승인(기존) |
| pizza_box_open | (2.4, 2.4, 2.6) | O |  | 승인(기존) |
| finish_ribbon | (8.4, 0.6, 4.8) |  | O | 승인(기존) |
| sled | (2.8, 10.2, 1.4) |  | 예정 | 제작 (2026-12-22) (briefs/sled.md "결정으로 바뀐 것"; **친구 셋이 한 줄로 앉는 긴 나무 썰매**, 몸통 나무색 `#C6A07C` + 크림 테두리·끈. 자리 3개 = `propinfo` `seats` (앞→뒤 y 2.6, -0.1, -3.4, 앉는 면 0.45). plan: `{"do":"sit","on":"sled1"}` (1=앞), 썰매에 `path`가 있으면 앉은 친구가 같이 간다; `"seated": true` = 이미 앉아 있음. 주둥이가 긴 tavi는 3번(맨 뒤)이나 1번. 셋이 앉으면 `contacts` 필요. 카메라는 비스듬히(az 25~45)나 위에서. 쓰는 법: STORY_PIPELINE 8 "Sled"; 보고서 reviews/asset-build-sled.md) |
| sled_pull | (2.8, 15.8, 1.4) |  | 예정 | 제작 (2026-12-22) (sled와 같은 썰매, **끈을 앞으로 뽑은 모습** (끌 때 `show`/`hide`로 바꿔 놓기, 원점 같음). 서는 자리 = `pull_spots` 3곳(첫 매듭 양옆 둘, 둘째 매듭 하나), 잡는 팔 22도 = `pull_pose`. plan: `{"prop":"sled_pull","tow":"tavi"}` = 그 친구를 따라옴, 언덕은 `climb`. sled와 한 묶음으로 검수) |
| snowman | (2.9, 2.9, 4.53) |  | 예정 | **합격·대표님 승인 2026-12-22 (91점)** (검수 1회차 수정: 모자가 정수리를 다 덮음, 눈·입이 다 보임, 목도리 끝이 몸을 따라 내려옴) (briefs/snowman.md; 두 덩어리, 산호색 털모자 + 크림 방울, 연보라 목도리, 짧고 끝 둥근 당근 코, 산호 장갑, 단추 없음. 작은 눈사람은 `"scale": 0.8`. 흰 친구는 2 스터드 이상 띄우기. 손잡고 나는 장면 금지(저작권 사전 검토). 보고서 reviews/asset-build-snowman.md) |
| stepping_stones | (10.5, 2.5, 0.17) |  | 예정 | 승인 (2026-12-21) (briefs/stepping_stones.md; 돌 5개, 점프 자리 `spots`, 물은 puddle 3개 겹쳐 놓기 `test_with`; 보고서 reviews/asset-build-stepping_stones.md) |
| umbrella | (6.5, 6.5, 5.35) | O (큰 손 소품, `big_hand`, 승인 목록 `asset_check.py BIG_HAND_OK`, 한도 6.5) | 예정 | **합격·대표님 승인 2026-12-22 (95점)** (briefs/umbrella.md; **같이 쓰는 큰 우산**, 지붕 폭 약 6.5. 팔을 올려 머리 위로 듦 = `hold_pose`. **같이 쓰는 자리 = `propinfo`의 `under_spots`**: 든 친구 기준 오른쪽 옆 (2.4, 0.7), 앞 (0.6, 2.35). **모양(대표님 결정 2026-12-22): 살 8개가 보이는 우산** = 살 사이 천 8쪽이 팽팽하게 펴지고, 살마다 솔기, 물결 테두리와 단, 꼭지 캡, 아래에 살·짧은 받침살·우산대 고리. 노랑 한 색, 무늬 없음. **머리가 모두 지붕 안(바로 위 사진)인 것은 찍어 본 조합뿐**: tali가 들고 sori(옆)+nubi(앞) / duru가 들고 miso(옆)+somi(앞, "One Umbrella" 출연진). somi는 옆자리 금지(귀·양털이 밖으로 나옴), 귀 긴 친구(sori)는 옆자리. 다른 조합은 먼저 바로 위 사진(proptest `TOP=1`)을 찍는다. **한 화면에 온전한 얼굴은 둘까지**(대표님이 얼굴이 조금 가려져도 된다고 하심, 셋은 컷을 나눠 보여 줌). **sori는 우산을 들지 않음**(우산대가 볼에 닿음, 아래에 서는 것은 됨). 작은 우산(폭 2.9)은 이것으로 **바꿈**. 보고서 reviews/asset-build-umbrella.md) |
| umbrella_down | (2.9, 2.9, 2.9) |  |  | **미검수·사용 금지** (살 없는 옛 매끈한 지붕 그대로, 새 우산 모양은 들어가지 않음. 기획서에 없던 추가. 2026-12-22 검수에서 통과시키지 않음. 처음의 작은 크기로 되돌려 둠. 쓰려면 팀장 승인 → 기획서 한 줄 → 따로 검수) |
| sand_bucket | (1.0, 1.0, 1.2) | O | 예정 | 기획 (briefs/sand_bucket.md) |
| sandcastle | (3.6, 3.2, 3.2) |  | 예정 | 기획 (briefs/sandcastle.md; 2단계: sandcastle_washed) |
| star_plush | (1.2, 0.5, 1.2) | O | 예정 | 기획 (briefs/star_plush.md) |
| birthday_cake | (2.2, 2.2, 3.1) |  | 예정 | 기획 (briefs/birthday_cake.md; 탁자 포함) |
| balloon | (1.1, 1.1, 3.0) | O | 예정 | 기획 (briefs/balloon.md; 움직임: 흔들림) |
| gift_box | (1.1, 1.1, 1.3) | O | 예정 | 기획 (briefs/gift_box.md) |
| party_popper | (1.5, 1.5, 2.95) | O | O | 제작 2차 (재검수 전, 2026-12-22). 하늘·라일락 종이 고깔 꽃가루 통, 든 팔은 위·바깥. `popper`가 연기까지. 효과 `confetti`: plan `{"do": "popper"}` (briefs/party_popper.md) |

2026-12-21 추가: 위 10개와 키즈 배경 3개는 첫 제작 계획(`plan-2026-12-21.md`)의 기획 단계. 크기는 계획 값이며 제작 뒤 `propinfo.py` 값으로 고친다.
