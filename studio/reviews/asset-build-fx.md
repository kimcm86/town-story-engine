# 효과 제작 보고서: fx_snow (눈 내리기), fx_rain (비 내리기)

- 날짜: 2026-12-21 · 작성: 효과제작팀장 · 대표님 지시: "눈내리는 효과 비내리는 효과등 효과도 같이 봐줘"

## 결론 한 줄

눈(`snow`)과 비(`rain`) 화면 효과를 만들었고, plan.json에 한 줄만 넣으면 쓸 수 있다. 검수 도구는 둘 다 **0건**, 렌더는 거의 느려지지 않는다 (한 장에 약 +0.1초, 0~3%).

## 쓰는 법

```json
{"text": "It is snowing!", "set": "kids_meadow", "fx": [{"type": "snow", "amount": "light"}]}
{"text": "Oh no, rain!",   "set": "kids_meadow", "fx": [{"type": "rain", "amount": "medium"}]}
```

- 양: `light`(기본) | `medium`. 영상 전체에 쓰려면 plan 맨 위에 `"fx"`를 한 번 (실내 장면은 그 beat에 `"fx": []`).
- 장면 중간에 시작·끝: `"at": "w3"`, `"until": "w9"` (0.6초 동안 커졌다 작아짐, 갑자기 나타나지 않음).
- 비: `"ripples": false`(동그라미 끄기), `"ground": 높이`. 자세한 것은 `bounce/STORY_PIPELINE.md` "Screen effects".

## 근거

**어떻게 만들었나 (전문가 방식)**
- 물리 시뮬레이션·굽기 없음. 씨앗값으로 정해진 점 묶음이 **영상 전체 시계**(beat가 시작하는 시각 + 장면 안 시각)에 따라 움직인다. 그래서 beat를 따로 그려도 이어지고, 다시 그려도 똑같다. 확인: 같은 장면을 두 번 그려 12장 모두 픽셀 차이 0.
- 카메라에 보이는 공간 안에만 있다 (밖의 조각은 크기 0). 앞(6~11)·중간(11~21)·뒤(21~42 스터드) 3층, 층마다 크기·개수·속도가 다르다. 넓은 렌즈 장면에서는 개수를 줄이고 크기를 키워 화면에서 보이는 양이 같게 했다.
- 얼굴 비우기: 카메라와 친구 머리 사이에 있는 조각은 머리 가까이 갈수록 부드럽게 작아져 사라진다 (머리 둘레 2스터드). 머리 위치는 굽기 때 프레임마다 적는다.
- 키즈 규칙: 눈송이는 크고 둥글고 가장자리만 연한 하늘색(흰 눈밭에서도 보이게), 비는 짧고 옅은 하늘색 줄 + 땅에 작은 동그라미. 번개·깜빡임 없음, 화면을 어둡게 하지 않음 (밝기 차이 +0.001).
- 가볍게: 층마다 메시 하나, 숫자 계산은 numpy 한 번. 반투명 방식은 느려서(아래) 점묘 방식으로 바꿨다.

**검수 도구 결과** (`python tools/asset_check.py fx snow|rain --render`, 친구 moko·nubi, 카메라 6방향 × 2장)

| 효과 | 세트 | 양 | 결과 | 화면 덮은 넓이 | 얼굴 둘레 바뀐 부분 (4% 이하) | 보고서 |
|---|---|---|---|---|---|---|
| snow | kids_meadow | light | 0건 | 최대 1.6% | 최대 1.2% | asset-fx_snow-check.md |
| snow | kids_meadow | medium | 0건 | 최대 3.6% | 최대 2.1% | asset-fx_snow_medium-check.md |
| snow | kids_snow_hill | light | 0건 | 최대 1.6% | 최대 1.2% | asset-fx_snow_kids_snow_hill-check.md |
| rain | kids_meadow | light | 0건 | 최대 0.7% | 최대 0.6% | asset-fx_rain-check.md |
| rain | kids_meadow | medium | 0건 | 최대 1.2% | 최대 1.4% | asset-fx_rain_medium-check.md |

(2026-12-22 검수 권장을 고친 뒤 다시 그린 값. 고치기 전 그림의 얼굴 둘레 최대는 눈 light 3.2%, 눈 medium 3.5%, 비 medium 1.9%였다. 처음 관문 note에 적은 "1.3% 이하"는 틀린 값이라 바로잡았다.)

**렌더 시간 (540x960, 그림 12장, Blender 시작 포함, 효과 없이 → 효과 넣고를 바로 이어서 잼)**

| 효과 | 효과 없이 | 효과 넣고 | 한 장에 |
|---|---|---|---|
| snow light (kids_meadow) | 98.6초 | 99.8초 | +0.11초 (+1%) |
| rain light (kids_meadow) | 98.5초 | 99.9초 | +0.12초 (+1%) |
| snow light (kids_snow_hill) | 103.5초 | 104.2초 | +0.06초 (+1%) |

(2026-12-22, 다른 작업이 없을 때 다시 잰 값. 조각 수가 늘어난 뒤(아래 "검수 뒤 고친 것")에도 같다. medium은 바로 이어서 재지 못해 참고 값만 있고, 고치기 전에는 +0.25~0.36초(2~3%)였다.)

- 처음 만든 반투명(BLENDED) 방식은 124.3초 → 167.8초, 한 장에 +3.6초(+35%)라서 도구가 1건으로 잡았다. 점묘(DITHERED) 방식으로 바꿔 해결.
- 이 컴퓨터는 다른 작업이 같이 돌면 같은 그림도 124~199초로 달라진다. 그래서 숫자는 "거의 0, 많아야 3%"로 읽는 것이 맞다.

**눈으로 본 것** (사진을 모두 직접 봄, 휴대폰 크기 사진 포함)
- 눈: 둥글고 흰 송이가 하늘·풀밭·눈밭 모두에서 보인다. 얼굴 위에는 없다. 클로즈업에서도 얼굴이 깨끗하다.
- 비: 옅은 하늘색 짧은 줄이 살짝 비스듬히 내린다. 처음에는 땅 동그라미가 너무 가늘어 안 보여서 굵기·크기·개수를 키웠다. 높은 카메라·넓은 장면에서 동그라미가 보인다.
- 휴대폰 크기에서: 눈은 잘 보인다. 비 light는 은은하다 (비가 중요한 장면은 medium 권장).
- 사진 (`studio/reviews/img/`, 큰 것 `-sheet.jpg`와 휴대폰 크기 `-phone.jpg`): `asset-fx_snow-`, `asset-fx_snow_medium-`, `asset-fx_snow_kids_snow_hill-`, `asset-fx_rain-`, `asset-fx_rain_medium-`.

**기존 영상에 영향 없음**
- `python make_video.py check nubi_ball` 0건, `check mellow_race` 0건.
- nubi_ball(19 beat)·mellow_race(21 beat)의 굽기 결과를 고치기 전 코드와 고친 코드로 각각 만들어 md5가 같음을 확인. fx가 없는 영상은 `fxlib`를 아예 읽지 않는다.
- mellow_race 미리보기가 렌더 중이어서 파일은 한 번에 바꿔치기(임시 파일 → 교체)로 고쳤다.

## 바꾼 코드 파일 (전부)

| 파일 | 무엇 |
|---|---|
| `bounce/render/fxlib.py` (새 파일) | 눈·비 그림: 메시·재질 만들기, 프레임마다 위치 계산 |
| `bounce/core/fx.py` (새 파일) | plan의 fx 한 줄 확인(종류·양) 후 장면에 넣기 |
| `bounce/scenes/fxtest.py` (새 파일) | 검수용 테스트 장면 (친구 둘, 카메라 6방향 × 2장) |
| `bounce/render/sets.py` | `build_effects` 끝에서 fx가 있으면 fxlib 연결, `update_effects`가 fxlib 호출 (전에는 빈 함수), 맨 위 설명 한 줄 |
| `bounce/core/anim.py` | `Scene.bake`: fx가 있는 장면만 프레임마다 친구 머리 위치 `heads` 추가 |
| `bounce/tools/plan_story.py` | beat(또는 plan 맨 위)의 `"fx"` 읽기 + 설명 한 줄 |
| `tools/asset_check.py` | `fx` 종류 추가 (`--amount`, `--reuse-base`), 효과 있는/없는 그림 비교, 렌더 시간 재기, 큰 사진(`-sheet.jpg`) 저장. set·prop 동작은 그대로 |
| `make_video.py` | `check`가 잘못 쓴 fx를 문제 목록에 `FX: ...`로 넣음 (한 줄 추가) |
| `bounce/STORY_PIPELINE.md` | "Screen effects: snow and rain" 절 |
| 기록 | `studio/assets/catalog.md`(화면 효과 표), `studio/archive/lessons.md` 23번, `studio/comms.md`(문의 2건) |

`blender_render.py`와 `kids_snow_hill` 파일은 건드리지 않았다.

## 검수 뒤 고친 것 (2026-12-22, 검수 보고서 reviews/asset-review-fx.md 권장)

1. **넓은 렌즈에서 빗줄기가 생겼다 사라지던 것:** 반복 상자를 가장 넓은 렌즈(fov 80)에 맞춰 키웠다 (`fxlib.py` `FOV_MAX`). 상자 크기는 모든 beat가 같다 (beat마다 다르면 눈이 달라지므로). 높은 카메라에서 비가 층 끝에서 튀어나오듯 커지던 것도 부드러운 구간을 2배로 늘려 고쳤다. 검수팀의 시험 스크립트로 다시 돌려 fov 50/72/76/80, 낮은·높은 카메라, 옆 이동 모두 "갑자기 나타남/사라짐" 0 (고치기 전 2~32). 조각 수는 늘었지만 프레임 계산 2.4ms, 렌더 시간 차이 +1% 그대로.
2. **plan 입력 검사:** `"fx": "snow"`(목록 아님), `[["snow"]]`, type 없음, 모르는 type·양·키, 숫자가 아닌 seed·ground, 같은 효과 두 번, `until`이 `at`보다 앞 → 모두 분명한 영어 메시지. `make_video.py check`가 멈추지 않고 그 beat의 문제 목록에 `FX: ...`로 넣는다 (잘못 쓴 fx는 고칠 때까지 그림에서 빠짐). `"at": 0`처럼 beat 시작·끝에서 0.07초 안이면 시작·끝으로 봐서 컷에서 fade가 생기지 않는다.
3. **기록:** 관문 note의 얼굴 숫자 바로잡음, lessons.md 번호 23 → 24, STORY_PIPELINE에 양 고르기·beat 이어 쓰기·아직 없는 기능 추가.
4. **미룬 것 (catalog에 적음):** 물웅덩이·디딤돌 위 동그라미 높이, 우산 아래 비 막기, 언덕 세트의 동그라미.

고친 뒤 다시 확인: asset_check 5개 모두 0건, `check nubi_ball`·`check mellow_race` 0건, 두 편의 굽기 md5는 고치기 전 코드와 같음.

## 협의

- 영상개발팀: 렌더 코드 바꾼 곳을 comms에 남김 (fx_snow 문의).
- 배경제작팀: 비 동그라미는 평지(z=0) 기준, 눈 언덕에서는 `ripples: false`나 `ground` 쓰기 (fx_rain 문의). 눈 효과는 kids_snow_hill에서 같이 확인함.

## 남은 문제 / 확인 못 한 것

- **움직이는 영상으로는 확인 못 함.** 0.25초 간격 그림 두 장씩으로 움직임 거리만 봤다. 실제 속도감·점묘 가장자리의 잔떨림은 첫 미리보기 영상에서 봐야 한다.
- **beat 사이 이어짐은 계산 방식으로만 보장**(같은 시계를 씀). 두 beat를 실제로 이어 그려 보지는 않았다.
- **1080x1920 final 화질과 시간은 확인 못 함** (540x960, samples 8에서만 잼).
- 비 오는 날인데 하늘이 맑은 파랑 그대로다. 흐린 하늘·젖은 땅은 이번 범위 밖 (세트 look 문제 → 배경제작팀·영상개발팀과 정할 것).
- 소리(빗소리·바람)는 없다. 들을 수 없어서 확인도 못 함 → 사운드팀.
- 우산 아래는 비가 안 내려야 자연스러운데 아직 그런 기능은 없다 (얼굴 앞만 비움). E7 "One Umbrella" 전에 필요하면 추가.
- 눈동자의 흰 반짝임이 눈송이처럼 보일 수 있다 (효과가 아님, 효과 없는 그림에도 있음).

## 다음 할 일

1. 배경·소품검수팀(Opus) 검수: 사진과 `asset_check.py fx` 보고서.
2. E1/E2(눈 언덕)·E7(우산) 미리보기에서 움직임 확인, 필요하면 속도·양 조절.
3. 다음 효과 후보: 물웅덩이 튀기기(E6), 우산 아래 비 막기, 흐린 날 look, 반짝이·색종이.
