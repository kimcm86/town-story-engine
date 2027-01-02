# 7편 "배 타고 온 소풍!" 목소리

듣는 파일: `studio/reviews/rainy_picnic/voices.mp3` (말과 말 사이의 빈 곳은 그림이 이야기하는 시간이라 그대로 두었습니다. 음악과 효과음은 아직 없습니다.)

**영상 길이: 50.97초** (계획 50.7초, 한도 55초). 말 자체는 약 35초. 자르거나 뺄 대사는 없습니다.

## 시간표

| 시간 | 누가 | 한국어 | 영어 | 느낌 |
|---|---|---|---|---|
| 0:00.8 | 토리 | 소풍이다! | Picnic time! | 밝고 뿌듯하게 |
| 0:02.4 | 멜로우 | 어, 코에 물 떨어졌다. | My nose is wet. | 느긋하게, 아무렇지 않게 |
| 0:04.3 | 토리 | 비 온다! 지붕 밑으로 가자! | Rain! Under the roof! | 놀라서, 놀이처럼 |
| 0:06.3 | 파도 | 야호! 비다! | Hooray! Rain! | 신나서 외침 |
| 0:09.3 | 토리 | 어? 바구니는? | Where's the basket? | 궁금해서, 탓하지 않게 |
| 0:11.0 | 누비 | 음... 난 돗자리 챙겼어! | Um... I saved the blanket! | 머뭇거리다가 아주 자랑스럽게 |
| 0:15.4 | 토리 | 오늘 소풍은 못 하겠다... | No picnic today... | 작고 천천히, 조금 슬프게 |
| 0:17.9 | 멜로우 | 토리야, 딸기가 배 타고 왔어. | Tori. That strawberry has a boat. | 차분하게, 당연하다는 듯 |
| 0:21.0 | 토리 | 누가 보냈지? | Who sent it? | 놀라서, 거의 속삭임 |
| 0:22.3 | 파도 | 나야! 바구니가 무거워서 빗물이 도와주고 있어! | Me! The basket's too heavy. The rain helps! | 멀리서 웃으며 부름 |
| 0:25.8 | 토리 | 파도야, 나도 하나 보내도 돼? | Pado, can I send one? | 설레며, 점점 밝아짐 |
| 0:29.9 | 토리 | 멜로우야, 너도 올래? | Coming, Mellow? | 다정하게 부름 |
| 0:31.4 | 멜로우 | 난 여기서 기다릴게. | I'll wait here. | 편안하게, 천천히 |
| 0:33.7 | 해설 | 꼬마 배들아, 집으로 출발! | Sail home, little boats! | 배를 배웅하듯 즐겁게 (말로만) |
| 0:36.1 | 누비 | 잠깐... 그거 다 누구한테 갔지? | Wait... who has the food? | 천천히 생각하다가 궁금해서 |
| 0:38.7 | 토리, 누비, 파도 | 멜로우! | Mellow! | 셋이 함께, 반가워서 |
| 0:40.9 | 멜로우 | 소풍 준비 다 됐어. | The picnic is ready. | 차분하고 다정하게 |
| 0:42.6 | 토리 | 우리 것도 다 챙겨 놨네! | You saved some for us! | 마음 깊이 고마워서 |
| 0:44.5 | 멜로우 | 딱 하나만 먹었어. | I only ate one. | 솔직하고 조금 부끄럽게 |
| 0:46.7 | 토리 | 다음 소풍 때도 비 오면 좋겠다! | I hope it rains next time! | 행복이 넘쳐서 |

## 대표님이 들어 주실 곳

저희는 소리를 직접 듣지 못하고 숫자와 받아쓰기로만 골랐습니다.

1. **0:38.7 "Mellow!"** 셋이 함께 부르는 소리가 반갑게 들리는지, 뭉개지지 않는지.
2. **0:11.0 누비 "Um... I saved the blanket!"** 누비 목소리가 맞는지, 머뭇거리다가 자랑스러워지는지.
3. **0:33.7 해설 "Sail home, little boats!"** 즐겁게 들리는지. 노래처럼 들리면 안 됩니다.
4. **0:25.8 토리 "Pado, can I send one?"** 이름이 "파도"로 들리는지.
5. **0:15.4와 0:21.0** 토리의 작은 목소리가 휴대폰에서도 잘 들리는지.
6. 전체: 토리 아홉 줄이 모두 같은 친구로 들리는지. 짜증난 말투가 한 곳도 없는지.

## Chosen takes (for the team)

Files: `bounce/clips/rainy_picnic/takes/`, table `voice_lines.json`, finished voice `audio/vo.wav`, lip times `lips.json`, word times `timings.json`. Any line can be changed alone: change its take, run `python3 audio_tools/dialogue.py bounce/clips/rainy_picnic`.

- own / other: distance in sound to the friend's own chosen voice and to the nearest of the other three. Own must be smaller; recordings of one and the same voice are about 1.1 apart.
- Movement: semitones between the low and the high tenth of the pitch. Silence before: to the line before.
- Every single line was written down by the listening program as in the script (the three voices of 16 each alone). No cut start or end, no click found in the numbers.

| # | Who | Take | Spare | Starts (s) | Length (s) | Planned | Silence before | dB | Words/s | Pitch (Hz) | Movement | own | other |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | tori | 32 | 43 | 0.80 | 1.02 | 0.9 | 0.80 | -19 | 2.1 | 265 | 19.6 | 0.69 | 1.27 Mellow |
| 02 | mellow | 41 | 21 | 2.39 | 1.62 | 1.6 | 0.57 | -22 | 2.9 | 217 | 7.8 | 0.69 | 1.28 Tori |
| 03 | tori | 21 | 13 | 4.28 | 1.83 | 1.6 | 0.27 | -18 | 2.3 | 257 | 12.7 | 0.58 | 1.28 Mellow |
| 04 | pado | 42 | 32 | 6.33 | 1.43 | 0.9 | 0.22 | -17 | 1.5 | 334 | 13.2 | 0.80 | 1.79 Tori |
| 05 | tori | 21 | 12 | 9.33 | 1.29 | 1.2 | 1.57 | -20 | 2.4 | 246 | 8.5 | 0.79 | 1.25 Mellow |
| 06 | nubi | 274 | 223 | 10.99 | 2.13 | 2.2 | 0.37 | -19 | 2.4 | 444 | 10.3 | 1.03 | 1.76 Pado |
| 07 | tori | 72 | 11 | 15.39 | 1.41 | 1.5 | 2.27 | -24 | 2.2 | 277 | 12.7 | 0.79 | 1.61 Pado |
| 08 | mellow | 21 | 11 | 17.87 | 2.83 | 2.7 | 1.07 | -21.5 | 2.2 | 232 | 7.1 | 0.72 | 1.02 Tori |
| 09 | tori | 62 | 11 | 21.02 | 1.04 | 1.2 | 0.32 | -23 | 3.1 | 312 | 11.7 | 0.86 | 1.50 Nubi |
| 10 | pado | 41 | 42 | 22.28 | 3.24 | 3.5 | 0.22 | -18 | 2.5 | 328 | 14.9 | 1.00 | 1.50 Tori |
| 11 | tori | 33 | 31 | 25.84 | 2.18 | 2.2 | 0.32 | -20 | 2.3 | 212 | 15.9 | 0.65 | 1.20 Mellow |
| 12 | tori | 12 | 22 | 29.89 | 1.30 | 0.9 | 1.87 | -19 | 1.6 | 320 | 13.7 | 0.90 | 1.40 Mellow |
| 13 | mellow | 41 | 43 | 31.41 | 1.81 | 1.4 | 0.22 | -22 | 1.7 | 209 | 15.2 | 0.83 | 1.22 Tori |
| 14 | narrator | 59 | 20 | 33.69 | 1.58 | 1.9 | 0.47 | -20 | 2.6 | 206 | 8.7 | - | - |
| 15 | nubi | 32 | 21 | 36.14 | 2.27 | 2.3 | 0.87 | -21 | 2.3 | 417 | 10.5 | 0.94 | 1.89 Pado |
| 16t | tori | 11 | 21 | 38.73 | 0.79 | 0.6 | 0.32 | -19 | 1.4 | 256 | 14.9 | 0.76 | 1.43 Mellow |
| 16n | nubi | 22 | 13 | 38.79 | 0.90 | 0.6 | together | -25 | 1.2 | 329 | 17.1 | 0.96 | 1.32 Pado |
| 16p | pado | 32 | 11 | 38.83 | 0.67 | 0.6 | together | -25 | 1.6 | 357 | 18.1 | 0.89 | 1.45 Nubi |
| 17 | mellow | 11 | 21 | 40.86 | 1.40 | 1.8 | 1.17 | -21 | 3.0 | 237 | 7.0 | 0.76 | 1.18 Tori |
| 18 | tori | 13 | 22 | 42.58 | 1.56 | 2.3 | 0.32 | -22 | 3.3 | 266 | 14.8 | 0.62 | 1.32 Pado |
| 19 | mellow | 21 | 13 | 44.46 | 1.60 | 1.8 | 0.32 | -23 | 2.6 | 207 | 11.7 | 0.65 | 1.47 Tori |
| 20 | tori | 72 | 51 | 46.73 | 2.44 | 2.7 | 0.67 | -18 | 2.5 | 271 | 14.6 | 0.68 | 1.35 Pado |

**Weakest:** 16 (in the mix of three voices the listening program hears one "Mellow"; each alone is clear, so the other two lie 6 dB under Tori), 6 (most of 36 readings were too deep for Nubi; this one fits, its swoop up on "blanket" is small), 14 (Kokoro cannot be directed: clear and spoken, but it moves less than the friends).

**For the plan:** the silence before 7 is about 0.4 s longer than planned, for shot 8 (Pado and the heavy basket). Cuts inside lines: after "Tori." (8), "heavy." (10), "Wait..." (15), "rains" (20); the silences there are in `timings.json`. If 16 is not liked, lower `db` of 16n and 16p or mark them `off`.
