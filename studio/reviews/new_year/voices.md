# 새해 특집 "새해를 안아 줘!" 목소리

듣는 파일: `studio/reviews/new_year/voices.mp3` (목소리만 있습니다. 빈 곳은 그림, 째깍 소리, 폭죽이 들어갈 자리입니다.)

**영상 길이: 51.68초.** "Happy New Year!"가 시작되고 6.5초, 말이 끝나고 5.0초 동안 마지막 인사 그림이 남습니다. 낱말은 대표님이 승인하신 그대로입니다.

## 시간표

| 시간 | 누가 | 한국어 | 영어 | 느낌 |
|---|---|---|---|---|
| 0:00.1 | 15명 모두 | 셋! | Three! | 신나게 세기 |
| 0:01.1 | 15명 모두 | 둘! | Two! | 꼭 1초 뒤, 더 신나게 |
| 0:02.0 | 15명 모두 | 어어어~? | Whoaaa? | 놀라서 하나씩 흩어짐 |
| 0:03.8 | 파도 | 뭐야? 시계가 멈췄어! | Huh? The clock stopped! | 깜짝 놀라고 신기해서 |
| 0:06.2 | 미소 | 그럼 새해가 못 오는 거야? | Will New Year still come? | 작고 부드럽게 궁금해서 |
| 0:08.1 | 워비 | 걱정 마, 내가 당겨 볼게! … 으차! 꼼짝도 안 하네! | Don't worry! I'll pull it! ... Oof! It's stuck! | 바로 대답, 1초 당기기 (0:10.8부터 "Oof!"), 장난스럽게 |
| 0:12.8 | 보미 | 우리 같이 해 보자! 준비됐지? 밀어! | Let's try together! Ready? Push! | 수줍게 시작해 씩씩하게 |
| 0:17.0 | 모코 | 음… 혹시 춤추고 싶은가? | Hmm... maybe it wants to dance! | 생각하다가 들떠서 |
| 0:22.8 | 소미 | 잠깐, 이것 봐! 바늘이 꽁꽁 얼었어! | Wait... look! It's frozen! | 살짝 멈춰 세우고, 놀라서 |
| 0:26.4 | 타비 | 시계야, 많이 추웠구나! … 어? 녹는다! | Poor clock, you're cold! ... Hey! It's melting! | 작고 다정하게, 1.5초 안아 주기 (0:29.6부터 "Hey!"), 기뻐서 |
| 0:31.3 | 소미 | 안아 주니까 좋은가 봐! 다 같이 안아 주자! 새해는 우리가 함께 만드는 거야! | It likes hugs! Let's all hug it! We can make New Year come! | 바로 받아서, 점점 커짐 |
| 0:37.5 | 탈리 | 꼭대기는 내가 할게! | I'll get the top! | 기운차고 뿌듯하게 |
| 0:40.7 | 멜로우 | 응? 시계가 움직인다! | Hm? It's moving! | 조용한 순간 뒤, 덤덤하지만 정말 놀라서 |
| 0:43.6 | 15명 모두 | 하나! | One! | 1.1초 쉬고 다 같이 |
| 0:45.2 | 15명 모두 | 해피 뉴 이어! | Happy New Year! | 가장 크고 따뜻하게 |

## 대표님이 들어 주실 곳

저희는 소리를 직접 듣지 못하고 숫자와 받아쓰기로만 골랐습니다.

1. **0:45.2 "Happy New Year!"** 친구들이 모여서 외치는 소리로 들리는지. 가장 따뜻한지.
2. **0:02.0 "Whoaaa?"** 웃기게 흩어지는지, 무섭지 않은지.
3. **0:17.0 모코**와 **0:10.8 워비 "Oof! It's stuck!"** 그 친구 목소리로 들리는지. 숫자로는 확정 목소리와 가장 많이 다른 두 곳입니다.
4. **0:10.8 워비** 장난스러운지. 짜증으로 들리면 안 됩니다.
5. **0:06.2 미소** 미소 목소리로 들리는지(숫자로는 소리에 조금 더 가까움), 작은 목소리가 휴대폰에서도 들리는지, "still" 앞의 짧은 쉼이 자연스러운지.
6. **0:37.5 탈리** 조금 빠른 말이라 아이가 알아듣는지.

## For the team

Files (this computer, worktree `rpv_wt`): `bounce/clips/new_year/` with `voice_lines.json`, `timings.json`, `lips.json`, `script.txt`, `audio/vo.wav`, `audio/lines/`, `takes/`. The sound files wait for the rights check, as for film 7.

- **Ticks:** 0.25 and 1.25 s (the vowels of "Three!" and "Two!"); none at 2.25. At the end 42.69 (after "moving!") and 43.69 ("One!"). "Happy" opens at 45.3.
- **Silent for the picture:** 12.0-12.8 Wobi slides down, 15.1-17.0 key, 20.0-22.8 dance, 25.5-26.4, 28.1-29.6 Tavi's hug, 35.4-37.5 run and hug, 38.3-40.7 glow and quiet moment, 46.7-51.7 greeting.
- **Crowd:** every call is 15 single recordings in the friends' own voices. First vowels lie up to about 0.1 s apart, one friend stands 5 to 8 dB in front (Pado, Pado, Moko, Pipo, Pipo). Lengths were drawn together without touching the pitch: 0.85 to 1.2 for the numbers, up to 1.35 for "Whoaaa?" and the greeting. Changes: `studio/audio/tools/ny_crowd.json`, then `ny_crowd.py cut`, `ny_lines.py`, `audio_tools/dialogue.py`.
- `lips.json` has one entry per friend: 75 for the crowd, 10 for the single lines. Each crowd mouth comes from the friend's own clean recording.
- **Word check:** all single lines and the whole film are written down as in the script. Of the 75 crowd recordings alone, four "Two" were written "to", Miso's "Whoa" "woo", Pipo's "wow"; in the crowd all are heard right.
- **Level:** loudest 0.4 s is -12 dB for the greeting, -13 to -14 for the countdown, -17 to -23 for single lines. Highest peak -0.9 dB, no clipping; only crowd peaks are bent, by less than 4 dB.

own / other: distance to the friend's own chosen voice and to the nearest of the other 14. Own should be smaller; one and the same voice is about 1.1.

| # | Who | Take | Spare | Words/s | Pitch (Hz) | Movement | own | other |
|---|---|---|---|---|---|---|---|---|
| 2 | pado | 11 | 32 | 2.2 | 327 | 10.4 | 1.06 | 1.36 Sori |
| 3 | miso | 53 | 32 | 2.5 | 321 | 7.2 | 1.24 | 0.88 Sori |
| 4 first | wobi | 31 | 32 | 3.2 | 263 | 5.3 | 1.09 | 1.38 Somi |
| 4 second | wobi | 32 | 83 | 2.1 | 294 | 7.5 | 1.62 | 1.61 Somi |
| 5 | bomi | 12 | 32 | 2.2 | 221 | 18.6 | 0.53 | 0.97 Tori |
| 6 | moko | 21 | 11 | 1.9 | 400 | 15.8 | 1.62 | 1.04 Nubi |
| 7 | somi | 32 | 11 | 1.5 | 394 | 17.6 | 0.66 | 1.02 Sori |
| 8 first | tavi | 22 | 11 | 2.5 | 365 | 7.7 | 0.82 | 1.14 Sori |
| 8 second | tavi | 12 | 31 | 1.9 | 369 | 13.1 | 0.81 | 1.15 Tali |
| 9 | somi | 21 | 12 | 2.9 | 369 | 15.0 | 0.63 | 0.83 Miso |
| 10 | tali | 11 | 31 | 5.2 | 434 | 7.1 | 0.95 | 1.17 Tavi |
| 11a | mellow | 11 | 13 | 1.5 | 248 | 16.8 | 0.73 | 1.32 Tori |
