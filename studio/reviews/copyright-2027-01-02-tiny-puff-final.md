# 5편 "Pipo's Tiny Puff! ☁️" 최종 저작권 확인 (저작권·법무팀, 2027-01-02)

**결론: 고친 뒤 통과 (CLEAR WITH CHANGES).** 고칠 것은 태그 한 낱말이었고 이미 고쳤음. 영상, 제목, 설명은 그대로. 대표님이 올리셔도 됨.
실무 확인이며 법률 자문이 아님. 완성본(48.5초)은 2초마다 한 장, 28~41초는 더 촘촘히 뽑아 봄. 이어서 재생하거나 소리를 듣지는 못함.

## 1. 소리: 통과
| 무엇 | 결과 | 확인한 방법 |
|---|---|---|
| 효과음 `f5_*` (열려 있던 `f5_home_settle`, 2027-01-01의 새 16개 포함) | 통과 | `sound.py`를 읽음. 2f8e25c에서 48개를 모두 다시 만들어 파일이 똑같음. 바깥 녹음 없음 |
| 음악 `music.flac` | 통과 | 다시 만들어 똑같음. 12월 29일에 통과한 악보에서 음이 바뀌지 않음 |
| `step_grass`, `cloth`, `hit_soft_light`, `bird` | 통과 | 이미 통과한 CC0 파일과 같음 |
| 친구 대사 | 통과 | 대사표의 파일이 모두 통과한 `mix`, `warm` 묶음 안에 있음 |
| 바뀐 해설 두 줄 "Up it goes..." | 통과, 기록 보탤 것 있음 | "home"은 통과한 옛 녹음과 똑같음. "Up it goes"는 만든 글과 빠르기가 어디에도 없음. 여러 글과 빠르기로 만들어 봤지만 같은 파일이 나오지 않음. 우리 해설 목소리(Kokoro af_heart)라는 것은 제작 기록으로만 확인함 |

- 걱정했던 `bodyfall`, `punch_light`와 배경음은 완성본에 없음. 완성본의 소리는 미리보기 소리와 같음.
- 기록은 little_cloud_layout 가지의 `assets/sfx/LICENSES.md`에 넣음. **남은 일 (소리팀, 올리기를 막지 않음):** "Up it goes"를 만든 글과 빠르기를 거기에 적기.
- `studio/assets/licenses.md`에는 이번에 손대지 않음 (이번에 올릴 파일이 아님). 5편 줄이 옛 판(6b83dcd, 30개)까지만 적혀 있으니 총괄이 이 줄을 붙이면 됨:

  `| assets/sfx/f5_*.wav 48개, music.flac, takes/nar/07_up_it_goes.wav, 21_up_it_goes_home.wav (little_cloud_layout 가지, 2f8e25c, 5편 완성본) | 우리가 만듦: bounce/clips/little_cloud/sound.py, 해설은 Kokoro af_heart | 우리 것, 해설 도구는 Apache 2.0 | 2027-01-01 | 소리팀 | 통과 2027-01-02: 효과음과 음악은 다시 만들어 똑같음. "Up it goes"를 만든 글과 빠르기는 적어야 함 |`

## 2. 제목, 설명, 태그
- **제목 통과.** 같은 제목의 만화, 그림책, 노래를 찾지 못함. 가까운 것은 전자책 "Puff: The Little Cloud Who Couldn't Rain"인데 헷갈릴 만큼 비슷하지 않음.
- **이름 Pipo:** 호기심 많은 병아리 Pipo가 나오는 7쪽짜리 개인 전자책 "Pipo's Magical Adventure"가 있음 (앞선 이름 확인에 없던 것). 이름은 흔하고 제목과 이야기가 달라 바꿀 까닭 없음. 상표는 확인하지 못함.
- **설명 통과.** 거짓 주장과 상표 없음. 영상에 나오는 일만 적음.
- **태그 한 곳 바꿈:** `baby cloud`를 빼고 `chick`을 넣음. 주인공이 병아리인데 빠져 있었고, "아기 구름"은 Oggy Oggy의 구름과 가까워 피하는 편이 안전함. `little cloud`는 내용을 설명하는 말이라 태그로는 괜찮음 (제목에는 쓰지 않음). 모두 315자, 띄어쓰기가 있는 태그의 따옴표까지 세도 325자로 500자 안.

## 3. 닮은 것: 통과
- **구름 모양:** 뾰족하고 높은 종 모양 머리, 고르지 않은 덩이, 남색의 긴 눈, 아주 작은 입, 눈을 감은 가족. 알려진 구름 캐릭터로 알아본 것 없음. 웃는 하얀 구름은 누구나 쓰는 생각.
  - Ploof (그림책): 서평에 "작고 하얀 솜뭉치 같은 구름, 크고 긴 타원 눈"이라고 적힘. 눈 모양은 조금 가깝지만 머리 모양이 다르고, 읽는 아이가 놀아 주는 책이라 이야기도 다름.
  - Oggy Oggy: 대표님이 보시고 닮지 않았다고 하심. 끝난 물음.
  - Cloudbabies: 길 잃은 구름을 구하는 편과, 작은 아이가 꽃가루 구름을 불어 내기엔 너무 작은 편이 있음. 소개 글로는 구조와 결말이 다름.
- **"Nuage" (Diána Nagy, MeMo, 2016):** 작은 구름이 숲에 내려오고 동물들이 불어도 힘이 모자라는 **이야기의 뼈대가 가까움.** 생각은 누구나 쓸 수 있고 보여 주는 방법이 다름: 우리는 언덕, 모자와 수염과 비 장난, 마지막에 가장 작은 피포의 입김, 무지개. 지난번 소개 글 확인으로는 그 책은 바람이 데려다줌. 구름 그림을 설명한 글은 찾지 못함.
- **앞서 정한 규칙이 완성본에서 지켜짐:** 구름은 불지 않음. 21번 장면의 입김은 화면 아래에서 올라와 닿고 바로 옆으로 흩어짐. 바람의 도움, 풍선, 비행기, 낙하산 없음.

## 올릴 때
1. **올리기 전에 사람이 1분 보기 (권함, 지난번에 부탁드린 것):** "Nuage" 출판 쪽의 공개 그림 석 장 https://hanneleandassociates.fr/books/cloud/ . 구름의 얼굴과 머리 모양이 우리 것과 눈에 띄게 같으면 올리지 말고 저작권팀에 알리기. 이미 보셨으면 넘어가도 됨.
2. 비공개로 먼저 올려 YouTube 저작권 검사 결과를 보고 공개하기.
3. "처음 나온 이야기" 같은 말은 어디에도 쓰지 않기.

썸네일은 아직 없어 확인하지 않음.

확인 못 함: 실제로 들리는 소리, 소리로 하는 음악 검색, "Nuage"와 Ploof와 Pocoyo의 구름 그림(글로만 견줌), YouTube 안 검색, 상표, 한국·일본 작품.

참고 (✓ 페이지를 열어 읽음, 나머지는 검색 요약): ✓ https://hanneleandassociates.fr/books/cloud/ , ✓ https://www.babelio.com/livres/Nagy-Nuage/858662 , ✓ https://ricochet-jeunes.org/node/334089 , ✓ https://thetvdb.com/series/cloudbabies/episodes/4328598 , https://www.kirkusreviews.com/book-reviews/ben-clanton/ploof/ , https://payhip.com/b/2oYi4 , https://jaunis.gumroad.com/l/pipo-magical-journey , https://www.thetvdb.com/series/cloudbabies/episodes/4382977
