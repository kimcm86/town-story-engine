# 저작권 검토 + 법률 검증: 2편 "One Sled, Three Friends!" 완성본, 2026-12-26

담당: 저작권팀장, 법률검증팀장. **내부 닮음 점검이며 법률 자문이 아닙니다.** 관문 기록과 커밋은 하지 않았습니다.

**결론 한 줄:** **통과.** 영상에서 바꿀 것은 없습니다. 다만 `studio/assets/licenses.md` 기록이 빠져 있어 채워야 하고, 공개 전에 tavi를 디즈니 "Ozzy Fox"와 눈으로 한 번 비교하는 것을 권합니다.

본 것: `out.mp4` 화면(14~22초, 35~44초는 0.5초 간격, 나머지는 열두 장 모음), 썸네일, 대본, 올리기 글, 소리 목록, 이전 검토(cast4, sled, snowman, kids_snow_hill).

| 항목 | 판정 | 가장 가까운 기존 작품과 차이 | 고칠 것 |
|---|---|---|---|
| 제목 1 "One Sled, Three Friends!" (추천) | 통과 | 읽기 교재 "One Red Sled"(Reading A-Z). 같은 제목 못 찾음 | 없음 |
| 제목 2 "Whose Turn Is It?" | 통과 | 흔한 말. 같은 제목의 유명 작품은 검색에 안 나옴 | 없음 |
| 제목 3 "Room for Three!" | 통과 | 위와 같음 | 없음 |
| 이야기 | 통과 | "One Red Sled": 아이 둘, 썰매 하나, 기다리다 함께 탐. "Bears in the Snow"(Parenteau, 2016): 썰매가 작아 큰 곰이 썰매가 되어 줌. 우리는 다투다 썰매가 혼자 눈사람에게 미끄러지고, 사과하고, 함께 끌어 올린 뒤 피포가 자리를 발견함. 함께 타는 결말은 흔한 주제 | 없음 |
| 여우 + 병아리 + 썰매 | 통과 | 그림책 "Fox & Chick" 한 편에서 둘이 눈을 기다려 썰매를 탐. 우리는 고양이까지 셋이고 줄거리가 다름 | 없음 |
| tavi, pipo, miso | 통과 (tavi는 비교 권장) | 이전 검토 그대로. "Ozzy Fox"(디즈니 주니어, 2026-12-05 디즈니+ 시작)는 3D 유아 여우. 이름과 친구들(여동생 Bitty, 다람쥐 Suki)은 다르지만 옷·모양은 글로 확인 못 함 | 공개 전 공식 그림과 눈으로 비교 |
| 눈사람 | 통과 | 화면에서는 빨간 털모자 + 크림 테·방울, 보라 목도리, 짧은 당근 코, 단추 없음. 브리그스(초록 모자·목도리), 프로스티(검은 실크해트), 올라프와 다름 | 없음. 이름·말 넣지 않기 |
| 썰매, 눈 집 | 통과 | 상표 없는 나무 터보건, 무늬 없는 둥근 집 | 없음 |
| 하늘, 눈밭 | 통과 | 코드로 만든 무늬. 바깥 사진 없음 | 없음 |
| 설명 글, 썸네일 | 통과 | 남의 작품 이름·로고 없음 | 없음 |

## 소리 라이선스
| 소리 | 출처 | 확인 (2026-12-26, 원래 페이지) | `studio/assets/licenses.md` |
|---|---|---|---|
| `step_grass`, `hit_soft_light` | Kenney Impact Sounds (kenney.nl/assets/impact-sounds) | CC0 | **없음** |
| `cloth` | Kenney RPG Audio (kenney.nl/assets/rpg-audio) | CC0 | **없음** |
| `whoosh_0~2` | BigSoundBank 1795, 1796, 1797 (Whoosh #3, #4, #5) | 세 페이지 모두 "CC0 (public domain): Free and royalty-free" | **없음** |
| 목소리 | Kokoro (설정 `af_heart`) | 모델 Apache 2.0 (2026-12-24 확인) | **없음** |
| 음악 | 우리 코드 `kids_tune.py` | 바깥 음원 없음 | 필요 없음 |

권리는 괜찮고 **기록만 빠졌습니다.** 효과음은 `assets/sfx/LICENSES.md`에만 있습니다. licenses.md는 "통과" 줄이 있는 것만 쓴다고 정했으므로 아래를 더합니다. 목소리는 CC0가 아니라 표에 맞지 않으니, 대표님 결정(`studio/ceo-taste.md`, 2026-12-24)을 표 아래에 한 줄로 적습니다.

```
| assets/sfx/step_grass_*.wav, hit_soft_light_*.wav | https://kenney.nl/assets/impact-sounds (Kenney) | CC0 1.0 | 2026-12-21 (파일 날짜) | (받은 팀) | 통과 2026-12-26: 원래 페이지에서 CC0 확인 |
| assets/sfx/cloth_*.wav | https://kenney.nl/assets/rpg-audio (Kenney) | CC0 1.0 | 2026-12-21 (파일 날짜) | (받은 팀) | 통과 2026-12-26: 위와 같음 |
| assets/sfx/whoosh_0~2.wav | https://bigsoundbank.com/whoosh-3-s1795.html , whoosh-4-s1796.html , whoosh-5-s1797.html (Joseph Sardin) | CC0 1.0 | 2026-12-21 (파일 날짜) | (받은 팀) | 통과 2026-12-26: 세 페이지에서 CC0 확인 |

목소리 (CC0 아님, 따로 승인): Kokoro-82M, https://huggingface.co/hexgrad/Kokoro-82M , Apache 2.0, 목소리 af_heart, 대표님 결정 2026-12-24.
```

## 확인 못 함
- 소리를 들을 수 없음. 목소리와 음악은 설정·코드 기록으로만 확인.
- Ozzy Fox의 실제 모습. 비교한 책은 소개 글만 읽음.
- 상표 등록 검색, YouTube 안의 같은 제목 검색. 영어 검색 위주라 한국·일본 작품은 빠졌을 수 있음.
- 음악 멜로디 검색.
- 공개용 최종 파일이 `out.mp4`와 달라지면 다시 보아야 함.

참고: https://www.readinga-z.com/book.php?id=1795 , https://www.penguinrandomhouse.com/books/545749/bears-in-the-snow-by-shirley-parenteau/ , https://prod.slj.com/review/up-and-down-and-other-stories , https://whatsondisneyplus.com/ozzy-fox-coming-soon-to-disney/

## 더함 (총괄팀장, 2026-12-26): Ozzy Fox와 눈으로 비교
공식 그림 두 장(laughingplace.com 2026-11, cartoonbrew.com 2026-07)과 tavi를 나란히 봤다. 주황 여우라는 점만 같다.
- Ozzy: 옆으로 벌어진 큰 귀에 민트색 속, 머리 위 뾰족 털, 검은 눈동자, 크림색 둥근 주둥이와 작은 갈색 코, 크림색 손, 초록 여우 무늬 웃옷, 수염 없음.
- tavi: 곧게 선 귀에 짙은 갈색 끝과 크림 속, 주황 눈동자, 길고 뾰족한 주둥이와 검은 코, 수염, 갈색 손발, 남색 후드티, 흰 꼬리 끝.
닮아 보이지 않는다. 바꿀 것 없음. 앞으로 tavi에게 초록 웃옷이나 민트색 귀 속은 쓰지 않는다. (내부 점검, 법률 자문 아님. 참고 그림은 저장소에 넣지 않음)
