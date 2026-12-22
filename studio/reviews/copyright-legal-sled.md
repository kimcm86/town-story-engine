# 저작권 검토 + 법률 검증: sled + sled_pull (소품, 완성본), 2026-12-22

담당: 1부 저작권팀장, 2부 법률검증팀장 (두 검토를 따로 판정하고 한 파일에 적음).
**내부 점검이며 법률 자문이 아닙니다.** 중요한 결정은 전문가 확인을 권합니다. 관문 기록은 하지 않았습니다.

**결론 한 줄:** **둘 다 저작권 통과, 법률 통과.** 앞이 말린 흔한 나무 터보건이고 글자·상표·그림이 없습니다. 소품에서 꼭 고칠 것은 없습니다.

# 1부. 저작권 검토

본 것: `proplib`의 `_sled_body`, `sled`, `sled_pull`, 기획서("결정으로 바뀐 것" 포함), 제작 보고서, 사전 검토, 사진 `asset-sled-phone`, `asset-sled_pull-phone`, `asset-sled-use-*` 14장.

## 1. 바깥 자료
| 확인 | 결과 |
|---|---|
| 코드 `bounce/render/proplib.py` | `_sled_body`, `_sweep`, `_rope`, `Kit`. 두 소품은 몸통이 같고 끈만 다름. 색 hex와 숫자로 만든 메시(구·원통·고리·휜 띠)뿐. proplib의 import는 `math`, `random`, `bmesh`, `bpy`, 우리 `sets`이고 이미지·모델·글꼴·소리 파일을 읽는 줄이 없음 |
| 재질 `sets.mat` | 단색 재질. `sets.py`에 사진 텍스처를 읽는 함수가 따로 있지만 이 소품은 부르지 않음 |
| `studio/assets/licenses.md` | 기록 0건, `assets/cc0/` 폴더 없음 |
| 판정 | 이 소품의 바깥 자료 사용 **없음** (사진 속 배경·친구는 이번 판정 대상 아님) |

## 2. 닮음
사전 검토 때는 산호색 짧은 썰매였고, 지금은 나무색 긴 썰매(10.2)라 다시 비교했습니다.

| 비교 | 그쪽 특징 | 우리 것 | 결과 |
|---|---|---|---|
| 전통 터보건 | 나란한 나무 널, 앞이 J자로 말림. 1800년대부터 여러 곳에서 만든 모양 | 같은 종류의 물건 | 오래된 일반 모양이라 괜찮음 |
| Flexible Flyer, Northland, Mountain Boy 등 상표 썰매 | 상표 글자·로고, 제품마다의 장식 | 글자·로고·독수리·빨간 쇠 날 없음. 크림 테두리, 둥근 턱 6개, 통통한 나무 날은 우리 것 | 다름 |
| 시민 케인 "Rosebud" | 글자와 꽃 그림 | 없음 | 다름 |
| 산타 썰매 | 금 장식, 방울, 높은 옆판, 순록 | 없음 | 다름 |

동물 셋이 한 줄로 앉는 그림은 흔한 겨울 놀이 장면입니다. 사진에서 특정 작품의 구도는 보이지 않았습니다.

**판정: 저작권 통과 (sled, sled_pull).** 조건: 이름·숫자·꽃·로고를 그리지 않습니다. 넣으면 다시 검토합니다.

# 2부. 법률 검증

| 기준 | 원문 (공식 페이지, 2026-12-22에 엶) | 우리 판단 | 일치 |
|---|---|---|---|
| YouTube 아동용 기준 (support.google.com/youtube/answer/9528076) | "Children are the primary audience based on the factors described below." | 유아용 만화 영상에 쓰는 소품. 영상은 올릴 때 "아동용"으로 설정 | 일치 (영상 단계에서 할 일) |
| YouTube 아동 안전 (answer/2801999) | "Never put minors in harmful situations that may lead to injury, including dangerous stunts, challenges, dares, or pranks." | 만화 동물이 앉아서 타는 평범한 놀이. 묘기·도전 아님. 쇠 날·뾰족한 끝 없음 | 일치 |
| YouTube 유료 프로모션 (answer/154235) | "you have to let YouTube know by selecting the paid promotion button in your video details" (후원·보증 등 상업 관계가 있을 때) | 소품에 상표·제품명·협찬 없음 → 이 소품 때문에 할 광고 표시는 없음 | 해당 없음 |
| YouTube 변경·합성 콘텐츠 (answer/14328491) | "Creators don't need to disclose non-realistic content that's made with AI." | 비현실적인 만화 소품. 이 소품 때문에 할 표시는 없음. 목소리·음악은 영상 단계에서 따로 판단 | 해당 없음 |
| 저작권법 | **원문 미확인** (law.go.kr에서 조문 본문을 가져오지 못함) | 결론의 근거로 쓰지 않음 | - |

원문은 웹 도구가 뽑아 준 문장이라, 페이지 전체를 눈으로 한 줄씩 대조한 것은 아닙니다.

## 아이 안전: 장면을 만들 때 지킬 것 (따라 할 수 있는 행동이라 권고)
1. 앉아서 발을 앞으로 하고 탑니다. 서서·엎드려 머리부터 타거나, 차가 끄는 장면은 넣지 않습니다.
2. 내려오는 길을 비웁니다. 사진에서 길 옆 깃발 기둥이 가까우니(`ride1_34`, `ride3_side`) 썰매나 친구가 기둥·눈사람에 부딪히지 않게 합니다. 빈 썰매가 눈사람 쪽으로 갈 때 그 앞에 친구를 세우지 않습니다.
3. `sled_pull` 끈은 손으로만 잡습니다. 목·몸에 감지 않습니다.

**판정: 법률 통과 (sled, sled_pull).**

# 남은 문제 · 확인 못 함
- 저작권법 원문, 디자인권·상표 등록 데이터베이스(현재 팔리는 썰매 모양 하나하나).
- 이어진 움직임 영상(부딪히거나 떨어지는 모습이 있는지)은 완성 영상에서 다시 봅니다.
- 대본 메모의 "빨간 썰매"를 "나무 썰매"로 바꾸는 일은 제작 보고서에 이미 있음.
- 협의: 새로 한 것 없음. 위 장면 조건은 영상제작팀에 전달이 필요합니다.

참고: https://northerntoboggan.com/pages/1800s-history , https://www.wikipedia.org/wiki/Toboggan

