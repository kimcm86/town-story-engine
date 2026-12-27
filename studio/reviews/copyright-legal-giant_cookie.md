# 저작권 검토 + 법률 검증: 3편 giant_cookie 완성본, 2026-12-26

담당: 저작권팀장, 법률검증팀장. **내부 닮음 점검이며 법률 자문이 아닙니다.** 관문 기록은 하지 않았습니다.

**결론 한 줄:** **통과.** 영상, 대본, 제목에서 꼭 바꿀 것은 없습니다. 쓴 소리는 모두 `studio/assets/licenses.md`에 통과로 적혀 있습니다 (브랜치 `claude/edge-tts-proxy`). 이 `cookie` 브랜치의 파일만 옛것이라 합칠 때 새 줄을 지키면 됩니다.

본 것: 브랜치 `cookie` 595ba71의 `out.mp4`(1초 간격 전체, 23~41초는 0.25~0.33초 간격), 대본, 소리 목록, 소품·세트 코드, 기획서.

## 1. 앞서 건 조건
| 조건 | 결과 |
|---|---|
| 쿠키에 얼굴·팔다리 없음 | 지킴. 큰 쿠키의 초코칩은 얼굴로 읽히지 않음 |
| 손에 든 조각 | 지킴, 작은 참고. 약 40초 토리 클로즈업에서 칩 두 개가 나란하고 하나가 아래에 있어 작은 얼굴처럼 볼 여지가 조금 있음. **선택:** 다시 렌더할 일이 있으면 위 칩 하나를 빼거나 옮기기 |
| "Run, run, as fast as you can"류 문장 없음 | 지킴 (아래 2번) |
| "Om nom nom"과 부스러기 폭풍 없음 | 지킴. 말은 "CHOMP!", "Munch, munch, munch!"이고 부스러기 몇 알만 떨어져 땅에 놓임. 구를 때 튀는 것은 풀잎 |
| 버섯 집은 한 채만 (kids_meadow 조건) | 지킴. 세트 코드에 한 채, 본 화면에서도 한 채씩 |

## 2. "Run, run, run!" 판단: 통과
- 진저브레드 맨의 알려진 말은 도망치는 쿠키가 "할 수 있는 만큼 빨리 뛰어 봐, 나를 못 잡아"라고 놀리는 두 줄짜리 운입니다. 우리 말은 해설자가 쫓는 친구들을 두고 하는 "run" 세 번뿐이고, 빠르기 비교, 놀림, 자기 이름, 운이 없습니다.
- 겹치는 것은 흔한 낱말 "run"의 되풀이뿐입니다. 이야기 자체도 1875년에 인쇄된 옛이야기입니다. "Run, run" 운은 1875년 글에는 없고 나중에 붙었다고 하며, 언제 붙었는지는 확인하지 못했습니다.
- 조건: 제목, 설명, 자막, 다음 편에서 "as fast as you can", "can't catch me"를 덧붙이지 않습니다.

## 3. 닮음
| 항목 | 판정 | 가장 가까운 작품과 차이 |
|---|---|---|
| 쿠키 모양 | 통과 | 흔한 둥근 초코칩 쿠키. 상표, 글자, 상품 무늬 없음 |
| 이야기 | 통과 | "The Runaway Pancake"·"The Gingerbread Man"(옛이야기): 말하는 음식이 도망치다 속아서 먹힘. 우리 쿠키는 물건이고 속임수가 없으며 나눠 먹음 |
| | | "The Runaway Pumpkin"(Kevin Lewis, 2003): 큰 호박이 언덕을 굴러 내려가고 가족이 호박 음식을 떠올림. 끝에 아빠가 밭을 갈아 받아 냄. 우리는 친구가 한 명씩 늘고 멜로우가 한입 물어 멈춤 |
| | | Sesame Street "Jurassic Cookie": 거대한 공룡 쿠키가 주인공들을 쫓음. 우리는 반대로 친구들이 쿠키를 쫓음 |
| | | "The Runaway Tomato"(Reeder), Go! Go! Cory Carson "Cookies": 큰 토마토를 탈것들이 막음 / 자동차 캐릭터의 쿠키 쫓기. 소개 글로는 겹치는 장면을 찾지 못함 |
| 장면 | 통과 | 굴러오는 큰 것, 크게 벌린 입, 둘러앉아 먹기는 흔한 장면. 특정 작품의 같은 화면은 찾지 못함 |
| tori, somi, nubi, mellow | 통과 | 이전 검토 그대로. tori는 앞치마만 있고 흰 두건·빨래 없음(Mrs. Tiggy-Winkle과 다름), somi는 발레 치마 없음 |

## 4. 제목
| 제목 | 판정 | 검색 결과 |
|---|---|---|
| "The Giant Cookie Chase! 🍪" | 통과 | 같은 제목 못 찾음. 가까운 것: Cory Carson "Cookies" 책의 소개 문구 "Chrissy goes on an epic cookie chase!" |
| "Stop, Cookie, Stop!" (계획 파일의 제목) | 통과 | 같은 제목 못 찾음 |

피할 제목: "Catch That Cookie!"(Hallie Durand의 그림책), "The Runaway Cookie"("Sky Private Eye and the Case of the Runaway Cookie"와 가까움). 설명과 해시태그에 Cookie Monster, Sesame, Gingerbread Man을 쓰지 않습니다. 올리기 글은 아직 없어 보지 못했습니다.

## 5. 소리 라이선스
영상에 쓴 효과음은 네 종류이고 주변 소리는 없습니다(`amb.json` 비어 있음). 라이선스는 모두 원래 페이지에서 오늘 확인했습니다. **네 종류와 목소리 모두 브랜치 `claude/edge-tts-proxy`의 `licenses.md`에 통과로 적혀 있어 빠진 것은 없습니다.** 이 `cookie` 브랜치의 파일은 그 줄이 들어가기 전 것이므로, 합칠 때 새 줄이 지워지지 않게 합니다.

| 소리 | 출처 | 라이선스 |
|---|---|---|
| `step_grass`, `hit_soft_light` | Kenney Impact Sounds | CC0 |
| `cloth` | Kenney RPG Audio | CC0 |
| `whoosh` | BigSoundBank 1795, 1796, 1797 | CC0 |
| 음악 | `kids_tune.py`의 새 곡 "roll" | 우리 코드. 바깥 음원을 읽지 않음. 적힌 음표에서 아는 노래는 알아보지 못함 |
| 목소리 | Kokoro `af_heart` (설정 기록 기준) | 모델 Apache 2.0. CC0가 아니라 표 아래에 따로 적혀 있음 |

## 6. YouTube 아동용 규칙
| 기준 (공식 페이지, 2026-12-26에 엶) | 판단 |
|---|---|
| 아동용 설정 (answer/9528076) | 유아용 동물 만화라 "예, 아동용입니다"로 설정 |
| 아동 안전 (answer/2801999): "Never put minors in harmful situations that may lead to injury" | 문제없음. 만화 동물이고 멜로우는 다치지 않음 |
| 아동 콘텐츠 품질 (answer/10774223): 나쁜 예에 "unhealthy eating habits"와 음식·상표 위주 홍보가 있음 | 문제없어 보임. 상표가 없고 넷이 나눠 먹으며 끝남. 제목과 설명에서 많이 먹기나 한입에 먹기 도전을 부추기지 않기 |
| 변경·합성 콘텐츠 (answer/14328491, 2026-12-24에 엶): "Creators don't need to disclose non-realistic content that's made with AI" | 1편과 같음 |

인용문은 웹 도구가 뽑아 준 문장이라 페이지 전체를 한 줄씩 대조한 것은 아닙니다.

## 확인 못 함
- 소리를 들을 수 없음. 음악과 목소리는 코드와 기록으로만 확인했고 멜로디 검색은 하지 않음.
- 비교한 책과 영상은 소개 글만 읽음. 특히 Cory Carson "Cookies"의 자세한 줄거리는 찾지 못함.
- 상표 등록 검색, YouTube 안의 같은 제목 검색. 영어 검색 위주라 한국·일본 작품은 빠졌을 수 있음.
- 썸네일과 올리기 글.

참고: https://en.wikipedia.org/wiki/The_Gingerbread_Man , https://sites.pitt.edu/~dash/type2025.html , https://tedium.co/2020/12/25/xmas-gingerbread-history/ , https://kirkusreviews.com/book-reviews/kevin-lewis/the-runaway-pumpkin/print , https://penguinrandomhouse.com/books/309323/runaway-tomato-by-kim-cooley-reeder-illustrated-by-lincoln-agnew , https://www.pbs.org/video/sesame-street-cookie-crumby-pictures-jurassic-cookie , https://discover.salinapubliclibrary.org/Record/272145 , https://books.apple.com/ca/book/catch-that-cookie/id871580893 , https://rosenpublishing.com/node/93262

# 추가 확인: 썸네일과 올리기 글 (2026-12-27)

결론: **통과. 고칠 것 없음.** (실무 점검이며 법률 자문이 아님)

| 항목 | 결과 | 이유 |
|---|---|---|
| 썸네일 (03-thumbnail.jpg) | 통과 | 멜로우와 큰 쿠키만 보임. 글자·상표 없음. 쿠키에 얼굴·팔다리 없음. 눈에 띄게 닮은 작품을 알아보지 못함 (그림 검색은 안 함) |
| 제목 "The Giant Cookie Chase! 🍪" | 통과 | 검색에서 같은 제목을 찾지 못함. 가장 가까운 것은 Sesame Street "Jurassic Cookie"(소개 글에 "giant dino-cookie chase"). 제목도 이야기도 다름 |
| 설명 | 통과 | 다른 작품 이름, 상표, 피하기로 한 말 없음. 나눠 먹는 이야기로 소개함 |
| 태그 | 통과 | 일반 낱말과 우리 채널 이름뿐 |

확인 못 함: YouTube 안 검색, 상표 등록 검색, 한국어·일본어 제목 검색.
참고: https://www.pbs.org/video/sesame-street-cookie-crumby-pictures-jurassic-cookie
