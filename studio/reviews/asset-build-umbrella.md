# 소품 제작 보고: `umbrella` (같이 쓰는 큰 우산) · 3회차 (검수 되돌이 뒤, 총괄팀장 결정 "가") · 소품제작팀

**결론 한 줄:** 지붕 폭 약 6의 큰 우산으로 바꿨다. 든 친구 머리를 다 덮고, 그 아래에 친구 셋의 얼굴이 들어가며, sori 귀도 지붕 아래에 들어간다. asset_check 0건.

## 바꾼 것
| 검수 지적 | 한 일 |
|---|---|
| 꼭 1: 같이 쓰는 우산 | 지붕 반지름 1.34 → **2.9** (구슬 포함 폭 6.1). 우산대를 길게 해 지붕 테두리가 땅에서 약 5.9 높이. `hold_rot` 가운데 값 5로 머리 쪽으로 살짝 기울임 |
| 꼭 2: sori 귀가 지붕을 뚫음 | 지붕이 높고 커져 귀가 지붕 안으로 들어감 (사진으로 확인) |
| 권장 1: 뚜껑처럼 납작함 | 지붕 높이/반지름 0.52 → **0.66** (높이 1.9) |
| 권장 3: 기획서가 정한 친구로 | 작은 pipo, 큰 tali, 귀 긴 sori로 찍음 |

- **작은 우산은 큰 우산으로 바꿨고 따로 남기지 않았다.** 이름은 그대로 `umbrella`. 작은 것은 머리도 못 덮어 쓸 곳이 없다고 판단했다. catalog에 적음.
- `propinfo`: 크기 `(6.1, 6.1, 5.25)`, `hand=True`, **`big_hand=True`**.
- `tools/asset_check.py`: `big_hand=True`인 소품만 손 소품 한도 3 검사를 건너뛰고, 결과 파일에 "큰 손 소품 예외" 한 줄을 남긴다. 표시가 없는 손 소품은 전과 같이 3을 넘으면 문제로 잡는다. `--under` 옵션도 더했다(아래).
- `umbrella_down`(내려놓은 모습)도 큰 우산으로 바뀜. 크기 `(6.1, 5.2, 5.4)`. 기획서 밖 추가라 팀장 확인이 필요하다.

## 사진 (`asset_check.py prop umbrella --render --holder tali,pipo,sori --under sori,nubi`, 0건, 그림 8장 측정 기록됨)
| 사진 | 본 것 |
|---|---|
| `img/asset-umbrella-hold-tali-front.jpg`, `-side.jpg` | 지붕이 머리와 뿔을 다 덮는다. 우산대·주먹·손잡이가 보인다 |
| `-hold-pipo-front.jpg`, `-side.jpg` | 작은 pipo도 같은 높이로 든다. 머리 위로 넉넉하다 |
| `-hold-sori-front.jpg`, `-side.jpg` | 두 귀가 지붕 안쪽에 있다. 뚫고 나오지 않는다 |
| `-share-tali-sori-nubi-front.jpg`, `-high.jpg` | tali가 들고 sori·nubi가 아래에 섬. **얼굴 셋이 한 우산 아래**에 보인다 |
| `img/asset-umbrella-model-on-grass.jpg` | 내려놓은 큰 우산 |

## 남은 문제
1. 셋이 서는 자리는 정해져 있다: 든 친구의 오른쪽 옆 하나, 왼쪽 앞 하나. 우산이 오른손 위에 있어서 왼쪽 옆으로 나란히 서면 지붕 밖이다. 같이 쓰는 사진에서 sori의 한쪽 귀가 지붕 가장자리에 닿는다.
2. 친구 하나가 폭 6짜리 우산을 한 손으로 든다. 만화라서 어색하지는 않았지만, 지붕이 화면을 많이 차지해 가까운 장면에서는 잘린다.
3. plan의 `hold`로 직접 돌려 보지 않았다 (테스트 장면에서 같은 `hold_pose`를 씀). 걷거나 뛰면서 드는 모습, 기울이기·돌리기 동작도 확인 못 함.
4. 노란 몸 친구(pipo, tali)가 들면 우산과 색이 가깝다. 사진에서는 지붕이 머리 위에 떨어져 있어 구별됐지만 기획서 주의는 그대로다.
5. 버그 의심(kids3d 친구를 숨겨도 눈·주둥이가 남음)은 영상개발팀 답을 아직 못 받았다.
6. 저작권팀 권고(정류장 우산 구도, 위에서 본 우산 행렬 금지)는 영상제작팀·대본팀에 전달 기록이 없다. 총괄팀장 전달 필요.

## 검수 도구 장면 변경 (알림)
- `proptest.py`: `hold_pose`가 있는 손 소품 하나만 찍을 때 `--under sori,nubi`를 주면 첫 번째 holder가 든 채로 그 친구들이 아래에 선 사진 2장을 더 찍는다.

## 협의
- 총괄팀장 결정 "가"(큰 우산)대로 제작. 검수 담당 보고서의 꼭 고칠 것 1·2, 권장 1·3 반영. 저작권팀 사전 검토 "진행"(동물 머리 손잡이 없음).

## 다음 할 일
- 배경·소품 검수 담당의 재검수.

---

## 4회차 (검수 되돌이 2번째 뒤) · 2026-12-22 · 소품 담당

**결론 한 줄:** 꼭 고칠 것 3가지를 모두 고쳤다. asset_check `--render --holder tali --under sori,nubi` 0건(그림 4장). 바로 위 사진에서 세 친구 머리가 모두 지붕 테두리 안이다.

| 지적 | 한 일 |
|---|---|
| 꼭 1: 자리를 데이터로, 앞자리를 안으로 | `propinfo` `under_spots=((2.4, 0.7), (0.6, 2.35))` (든 친구 기준, +x 오른쪽, +y 앞). `proptest`가 이 값을 읽는다. 우산을 앞으로 6도 더 기울임(`hold_rot` 220 → 214): 지붕 가운데가 든 친구 앞 약 1.2. STORY_PIPELINE `hold` 아래에 "같이 쓰기 = 이 두 자리" 추가 |
| 꼭 2: `big_hand` 빈틈 | `asset_check.py`: 상한 `BIG_HAND_MAX = 6.5` + 승인 목록 `BIG_HAND_OK`(umbrella 하나). 시험(파일을 만들지 않고 메모리에서): 폭 30 우산 → 문제 1건, 폭 6.6 → 1건, 목록에 없는 `big_hand` 폭 30·폭 5 → 각 1건, 표시 없는 폭 5 손 소품 → 1건, 지금 우산 → 0건 |
| 꼭 3: `umbrella_down` | 처음 크기(2.9)로 되돌림(모양은 git 기록의 작은 우산 그대로). catalog에 "미검수·사용 금지" |

- 지붕 반지름은 2.9 → 3.08(구슬 포함 폭 6.46, 상한 6.5 안), 높이 2.0. 앞 회차 작업자가 넓혀 둔 것을 그대로 썼다. 세 머리를 덮으려면 필요하다.
- 잰 값(Blender, tali가 들고 sori·nubi가 섬): 지붕 테두리 구슬 앞 y+4.19, 뒤 -1.85, 오른쪽 x+4.02, 왼쪽 -2.11. 앞자리 nubi 머리 앞 끝은 테두리보다 안쪽. 테두리 높이 앞 5.0 ~ 뒤 6.2 (nubi 머리 꼭대기 4.9, sori 귀 끝 6.4는 지붕 둥근 속).

## 사진
- `img/asset-umbrella-share-tali-sori-nubi-front.jpg`, `-high.jpg`, **`-top.jpg`**(바로 위, 긴 렌즈: 머리가 하나도 밖으로 안 나옴)
- `img/asset-umbrella-hold-{tali,pipo,sori}-{front,side}.jpg` (새 기울기로 다시 찍음), `img/asset-umbrella-phone.jpg`
- 바로 위 사진 다시 찍기: `TOP=1 ONLY=umbrella SET=kids_meadow HOLDER=tali UNDER=sori,nubi python bounce/run.py bounce/scenes/proptest.py --sheet-only ...` (검수 도구는 이 사진을 찍지 않는다: 풀밭과 지붕뿐이라 "한 가지 색" 문제로 잡힘)

## 남은 문제
1. 자리가 빡빡하다. 세 머리가 서로 붙고, 앞자리 친구 뒤통수와 든 친구(tali) 코가 약 0.4 겹친다(어느 사진에서도 안 보임). 옆에서 가까이 찍으면 보일 수 있다.
2. 같이 쓰는 앞 사진에서 든 친구 tali는 눈 하나만 보인다(검수 권장 1 그대로). 영상에서는 비스듬히 찍어야 한다.
3. `propinfo`의 크기 6.5는 실제 6.46을 올림한 값으로 상한과 같다. 더 키울 수 없다.
4. 확인 못 함: plan `hold`로 서기·걷기, 비 효과와 함께, 다른 세트, sori·nubi 말고 다른 친구가 아래에 선 모습, `model-on-grass` 사진(다시 안 찍음, 옛 그림).
5. `asset_check.py`의 승인 글 날짜는 "2026-12-22"로 적혀 있다(앞 회차 작업자가 적음, 결정 날짜 확인 못 함).

## 협의
- 검수 담당(Opus) 재검수 보고서의 꼭 고칠 것 1~3 반영. 검수 도구 변경(`big_hand` 상한·목록)은 팀장·총괄팀장 확인 필요. 다른 팀과 새로 협의한 것은 없음.

---

## 5회차 (대표님 결정 "살이 보이게" + 재검수 2의 남은 것) · 2026-12-22 · 소품 담당

**결론 한 줄:** `umbrella`를 살 8개가 보이는 우산으로 바꿨다(크기·색·구슬·손잡이·드는 자세는 그대로). 출연진 자리(duru가 들고 miso 옆·somi 앞)는 바로 위 사진에서 머리가 모두 지붕 안이다. asset_check `--render --holder duru --under miso,somi` 0건(그림 4장).

대표님 결정: "얼굴은 조금 가려도 괜찮다. 우산은 지금처럼 두되, 우산살이 있다는 것이 보였으면 좋겠다. 지금은 위가 둥글기만 하다. 우산의 디테일을 더 살려라."

### 바꾼 것 (`proplib.py`)
| 무엇 | 어떻게 |
|---|---|
| 지붕 | 매끈한 반구 → **천 8쪽**. 살 자리는 전과 같은 둥근 선이고, 살 사이 천은 곧게 펴져 안으로 조금 들어간다(쪽 가운데가 반지름의 7.6% 안쪽, 전에는 5%). 쪽마다 따로 만들어 살을 따라 빛이 꺾인다 |
| 살 솔기 | 살마다 꼭지 캡에서 구슬까지 둥근 솔기(굵기 0.1, 진한 해바라기 노랑 `#F2AE2E`) |
| 테두리 | 살 사이가 0.30 올라가는 물결 모양(전 0.14) + 같은 색 단 |
| 꼭지 | 납작한 산호색 캡 + 전과 같은 구슬 |
| 아래 | 산호색 살 8개, 우산대 고리에서 살로 가는 짧은 받침살 8개(굵기 0.1) |
| 그대로 | 반지름 3.08(구슬 포함 폭 6.46), 높이 2.0, 구슬, 우산대, 손잡이·갈고리, `propinfo`의 크기·`grip`·`hold_rot`·`hold_pose`·`under_spots` |

- 시안 3개를 작은 그림으로 찍어 골랐다 (`img/asset-umbrella-ribs-variants-phone.jpg`, 왼쪽부터 2장씩): ① 꺾임만(솔기 없음): 휴대폰 크기에서 살이 거의 안 보임 ② **진한 노랑 솔기(고름)**: 살이 또렷하고 차분함 ③ 산호색 솔기: 가장 또렷하지만 줄무늬처럼 튐.
- 한 가지 노랑, 무늬·글자·로고 없음. 쪽마다 색을 달리하지 않았다.
- **`umbrella_down`은 바뀌지 않았다.** 새 모양은 `umbrella()` 안에만 있고, `umbrella_down`은 옛 매끈한 지붕 함수(`_umbrella_parts`)를 그대로 쓴다. 손잡이만 같은 함수(`_umbrella_handle`)로 나눴고 모양은 같다. 미검수·사용 금지 표시 그대로. 이번에 `umbrella_down`은 렌더하지 않았다(확인 못 함: 코드로만 같음을 봄).

### 재검수 2의 남은 것
| 지적 | 한 일 |
|---|---|
| 꼭 1: somi 자리, "머리 전체" 문구 | `propinfo.py`, `STORY_PIPELINE.md`, `catalog.md`: "찍어 본 조합만"으로 고치고 조합을 적음: tali+sori(옆)+nubi(앞), duru+miso(옆 2.4, 0.7)+somi(앞 0.6, 2.35). somi 옆자리 금지. 다른 조합은 먼저 바로 위 사진 |
| 꼭 2: 세 얼굴 | 대표님이 얼굴이 조금 가려져도 된다고 하심 → 세 곳에 "**한 화면에 온전한 얼굴은 둘까지**, 셋은 컷을 나눠"를 적음. 새 조합은 찾지 않았다 |
| 꼭 3: sori | 세 곳에 "sori는 우산을 들지 않음(우산대가 볼에 닿음), 아래에 서는 것은 됨" |
| 권장 1: 옛 `model-on-grass` 사진 | 지움 |

### 사진 (모두 `studio/reviews/img/`)
| 사진 | 본 것 |
|---|---|
| `asset-umbrella-ribs-before-after.jpg` | 위 줄 = 전(매끈한 지붕), 아래 줄 = 지금. duru 혼자, 셋이 앞, 옆 위, 바로 위, 아래에서. 같은 친구·자리·카메라 |
| `asset-umbrella-share-duru-miso-somi-front.jpg`, `-high.jpg` | 살 솔기와 물결 테두리가 보인다. miso·somi 얼굴은 온전, duru는 뒤에 가려짐(기록대로) |
| `asset-umbrella-share-duru-miso-somi-top.jpg` | 바로 위: 여덟 쪽과 살 8개. 머리·귀·양털이 테두리 밖으로 나온 것이 없다 |
| `asset-umbrella-share-duru-miso-somi-below.jpg` | 아래에서: 살, 받침살, 고리, 우산대가 보인다 |
| `asset-umbrella-hold-duru-front.jpg`, `-side.jpg` | duru 혼자. 옆에서 안쪽 살이 보인다 |
| `asset-umbrella-phone.jpg` | 검수 도구의 휴대폰 크기 4장. 살이 읽힌다 |

옛 모양 사진(다시 안 찍음): `asset-umbrella-hold-{tali,pipo,sori}-*.jpg`, `asset-umbrella-share-tali-sori-nubi-{front,high}.jpg`, `asset-umbrella-review3-*.jpg`.

### 검수 도구
`python tools/asset_check.py prop umbrella --render --holder duru --under miso,somi` → **0건**. 그림 4장: 밝기 0.84/0.85/0.79/0.81, 대비 0.14/0.13/0.12/0.13, 어두움 0.0%, 형광 0.0%. 큰 손 소품 예외 줄 그대로(크기 (6.5, 6.5, 5.35)).

### 검수 도구 장면 변경 (알림)
- `proptest.py`: `LOW=1`이면 같이 쓰는 사진에 아래에서 본 한 장을 더 찍는다(`TOP=1`처럼 손으로 돌릴 때만).
- 다시 찍기: `TOP=1 LOW=1 ONLY=umbrella SET=kids_meadow HOLDER=duru UNDER=miso,somi python bounce/run.py bounce/scenes/proptest.py --fps 24 --res 540x960 --samples 8 --quality preview --out <폴더>`

### 남은 문제 · 확인 못 함
1. 쪽 가운데가 전보다 약 0.08 안쪽이라 지붕이 덮는 넓이가 조금 줄었다. duru+miso+somi는 새 모양으로 바로 위 사진을 찍었다. tali+sori+nubi도 새 모양으로 다시 찍었고(`asset-umbrella-share-tali-sori-nubi-ribs.jpg`, 앞·옆 위·바로 위) 머리가 밖으로 나오지 않는다. 자리는 전과 같이 빡빡하다.
2. 든 친구 얼굴은 정면에서 여전히 가려진다(대표님 수용). 컷 나누기는 영상제작팀에 전달 필요.
3. 확인 못 함: plan `hold`로 서기·걷기, 비 효과와 함께, 다른 세트, 받침살이 귀 긴 친구(sori) 귀에 닿는지(받침살은 지붕 속 높은 곳, 반지름 1.5 안), `umbrella_down` 렌더.
4. 다른 팀과 새로 협의한 것은 없다. 검수 담당 재검수 2 보고서와 대표님 결정을 반영했다.

### 다음 할 일
- 배경·소품 검수 담당의 재검수.
