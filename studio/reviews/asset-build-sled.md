# 소품 제작 보고: `sled` + `sled_pull` (셋이 타는 긴 나무 썰매) · 소품 담당 · 2026-12-22

**결론 한 줄:** 친구 셋이 한 줄로 꽉 끼어 앉는 길이 10짜리 나무 썰매를 만들었고, 앉은 채 비탈을 같이 내려오기·빈 썰매 미끄러지기·끈으로 끌기(평지, 언덕)가 plan.json에서 된다. 엔진에는 켜야만 쓰이는 작은 기능 3개를 더했다 (`mellow_race` check 0건 그대로).

## 만든 것
| | 값 |
|---|---|
| `sled` 크기 | `(2.8, 10.2, 1.4)`, 앉는 면 높이 0.45 (y -5.0 ~ 4.2), 앞이 둥글게 말림(꼭대기 1.4) |
| 자리 (`propinfo` `seats`, 앞→뒤) | y 2.6 / -0.1 / -3.4. 간격 2.7, 3.3 = 머리(앞뒤 약 3)가 겹치지 않는 가장 좁은 값 (pipo·miso·tavi의 머리 상자로 계산: 틈 0.03, 0.01) |
| 색 | 몸통 나무색 `#C6A07C`, 날·널 줄 `#A47F5F`, 테두리·끈·옆 턱 크림 `#FFF3DF` |
| `sled_pull` | 같은 썰매 + 앞으로 뽑은 끈(높이 1.19, 매듭 2개, 끝 방울). 크기 `(2.8, 15.8, 1.4)`. 서는 자리 `pull_spots` 3곳, 잡는 팔 `pull_pose` 22도 |

- **왜 나무색인가:** pipo 옷이 산호색, tavi가 주황, miso 옷과 pipo 몸이 노랑이라 기획서의 산호 빨강은 못 쓴다. 기획서 팔레트의 나무색은 채도가 낮아 세 친구와 모두 떨어지고, 푸른 흰 눈 위에서 따뜻하게 보인다. 처음 `#C8946A`는 화면에서 tavi 주황에 가까워 보여 조금 덜 진하게 바꿨다.
- **왜 이렇게 긴가:** 기획서 크기(길이 3.4)에는 머리 하나도 다 못 들어간다. 셋이 앉으려면 10이 필요하다.
- 말린 앞은 꼭대기 1.4, 앞자리 친구 얼굴은 2.3 위라 가리지 않는다 (사진 ride1_front).

## 엔진: 먼저 코드를 읽고 확인한 것
| 필요한 동작 | 있었나 | 한 일 |
|---|---|---|
| (나) 빈 썰매가 혼자 미끄러짐 | 있음 (소품 `path`) | 그대로 씀 |
| (가) 썰매에 앉아 같이 내려옴 (1명, 3명) | 없음 (`sit`은 세트의 고정 의자만, `ride`는 자전거 전용, `slide`는 넘어진 뒤 밀림) | `sit`의 `"on": "sled1"` (소품 자리) 추가: 썰매 `path`를 그대로 따라감. `"seated": true` = 이미 앉은 채 시작 |
| (다) 끈으로 끌기, 평지 | 없음 (걷는 속도를 몰라 소품 `path`를 손으로 맞출 수 없음) | 소품에 `"tow": "<친구>"`: 그 친구를 따라옴 |
| (다) 언덕 위로 끌기 | 없음 (친구는 언제나 높이 0에서 걷는다) | 동작 `climb`: 걷는 동안 발밑 높이가 올라감 |

- 바꾼 파일: `bounce/tools/plan_story.py` (도움 함수 6개 + `sit`·`climb`·`tow` 가지), `bounce/tools/picture_check.py` (썰매에 앉으면 "ride", 썰매가 움직이면 "slide" 낱말의 증거로 침: 없으면 one_sled의 "slide"·"ride" 줄이 check에서 걸림), `bounce/scenes/proptest.py` (자리·끈 자리에 친구를 놓은 사진 2장), `bounce/STORY_PIPELINE.md` 8절 "Sled".
- 모두 plan이 그 키를 쓸 때만 돈다. `python make_video.py check mellow_race` = **0 problem(s)** (바꾸기 전, 바꾼 뒤 매번 확인).

## plan.json 쓰는 법 (테스트에 쓴 그대로)
```json
"props": [{"prop": "sled", "pos": [16.85, -25.12, 3.39], "yaw": 21.8,
           "path": [[0, 18.95, -30.38, 21.8, 5.26, -16.1], [1.0, 16.85, -25.12, 21.8, 3.39, -20.2], [3.0, 12.65, -14.62, 21.8, 0.23, -4.1]]}]
{"who": "pipo", "do": "sit", "on": "sled1", "seated": true, "at": 0}
{"who": "miso", "do": "sit", "on": "sled2", "seated": true, "at": 0}
{"who": "tavi", "do": "sit", "on": "sled3", "seated": true, "at": 0}
"contacts": [["pipo", "miso", 0, "end"], ["miso", "tavi", 0, "end"]]
{"who": "pipo", "do": "sit", "on": "sled1", "at": "w1"}                       (앉는 동작까지)
{"prop": "sled_pull", "pos": [-9.5, -1, 0], "yaw": -90, "tow": "tavi"}        (끌기: tavi를 따라옴)
{"who": "tavi", "do": "walk", "to": [6.35, 0.6], "at": 0.2}
{"who": "tavi", "do": "pose", "pose": {"rarm.raise": 22}, "at": 0.3, "keep": true}
{"who": "tavi", "do": "climb", "to": 3.96, "dur": 0, "at": 0}                 (언덕에서 시작)
{"who": "tavi", "do": "climb", "to": 4.83, "at": 0.2}                         (걷는 만큼 올라감)
{"prop": "sled_pull", "pos": [14.05, -18.12, 0.84], "yaw": 201.8, "pitch": 16.1, "tow": "tavi"}
```
빈 썰매는 `sit` 없이 `path`만. 비탈 좌표 표는 STORY_PIPELINE 8 "Sled".

## 쓰임 사진 (kids_snow_hill, 360x640, plan 엔진으로 직접 돌림)
휴대폰 크기 모음: `studio/reviews/img/asset-sled-use-phone.jpg`. 낱장은 `studio/reviews/img/asset-sled-use-<이름>.jpg`.

| 이름 | 본 것 |
|---|---|
| `ride1_front`, `ride1_34` | tavi 혼자 앞자리, 비탈 중간. 말린 앞이 얼굴 아래. 뒤에 빈자리가 길게 보임 |
| `ride3_34` | pipo·miso·tavi 셋이 꽉 끼어 앉아 내려옴. 얼굴 셋 다 보임 |
| `ride3_front_high` | 정면, 위에서: 얼굴 셋이 위아래로 쌓여 보임 (pipo는 화면 아래에 걸림) |
| `ride3_side` | 옆: 머리 셋이 닿을 듯 떨어져 있음 |
| `empty_slope`, `rest_wide` | 빈 썰매가 비탈에, 눈사람 앞에 멈춘 모습 |
| `room_pipo` | pipo가 앉는 동작으로 앞자리에 앉고 뒤를 봄. 뒤에 자리 둘이 비어 있음 |
| `pull_wide`, `pull_side`, `pull_34` | 평지에서 셋이 걷고 썰매가 따라옴. 주먹이 끈 매듭에 있음 |
| `pullup_far`, `pullup_behind` | 언덕을 오르며 끎. 친구들이 비탈 높이에 서 있고 썰매 앞이 들림 |

검수 도구 사진: `asset-sled-phone.jpg`, `asset-sled_pull-phone.jpg` (아래 "검수 도구").

## 남은 문제
1. **썰매가 언덕에 비해 길다.** 썰매 10, 비탈 약 19, 꼭대기는 둥근 봉우리라 `sled_top`에 썰매가 평평하게 놓이지 않는다. 14~16줄(꼭대기에서 한 명씩 앉기)은 꼭대기 조금 아래에서 하거나, 배경 담당이 꼭대기를 평평하게 넓혀야 한다.
2. 앉은 친구는 똑바로 앉고 썰매만 비탈에 맞춰 기운다. 앞자리 발이 판에서 조금 뜬다 (사진에서는 거슬리지 않음).
3. 정면에서는 앞 친구 머리가 뒤 친구를 가린다. 비스듬히(az 25~45)나 위에서 찍는다.
4. 끌 때 걷는 팔이 조금 흔들려 주먹이 매듭 위에서 미끄러진다. 걷는 속도(초당 약 6)가 끌기에는 빠르다. 끄는 친구가 앉은 친구를 태우고 끄는 것(`tow` + 앉기)은 안 된다.
5. `climb`은 땅 모양을 모른다. 높이를 plan에 적어야 한다 (표 있음).
6. 대본 메모의 "빨간 썰매"는 "나무 썰매"로 바꿔야 한다.

## 확인 못 함
- 24fps로 이어진 움직임(썰매와 친구가 프레임마다 붙어 있는지)은 영상으로 보지 않았다. 0.5초 간격 낱장 7장과 숫자(자리 좌표 = 친구 좌표)로만 확인.
- 6줄 "서로 반대로 당기기" 자세, 16줄 "한 명씩 앉기"(비탈 위에서 `climb` + 앉는 동작)는 찍지 않았다.
- 눈 효과(`fx` snow)와 같이 쓴 모습, 540x960 이상 크기.

## 협의
- 총괄팀장 지시(자리 3개, 몸통 색, 엔진 확인)를 받아 진행. 영상개발팀·배경 담당과는 아직 직접 협의 못 함: 위 1번(꼭대기)과 엔진 변경 4개 파일을 인계 메모로 남김.

## 검수 도구 (마지막에 `--render`로 돌림, 2026-12-22)
- `python tools/asset_check.py prop sled --render --holder pipo,miso,tavi --set kids_snow_hill` → **0건**, 그림 3장 (밝기 0.83~0.87, 어두움 0.0%, 형광 0.0%). `studio/reviews/asset-sled-check.md`
- `python tools/asset_check.py prop sled_pull --render --holder miso,pipo,tavi --set kids_snow_hill` → **0건**, 그림 3장 (밝기 0.83~0.87, 어두움 0.0%, 형광 0.0%). `studio/reviews/asset-sled_pull-check.md`
- `python make_video.py check mellow_race` → 0 problem(s). 테스트 plan(셋이 타기, 혼자 타기)도 `check` 0건이었다 (임시 clip으로 돌린 뒤 지움).
