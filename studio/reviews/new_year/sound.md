# 새해 특집 "새해를 안아 줘!" 소리

듣는 파일: `studio/reviews/new_year/full_mix.mp3` (목소리 + 효과음 + 음악, 51.7초). 아직 사람이 듣지 않았습니다. 저희는 숫자와 받아쓰기로만 확인했습니다.

**음악:** 6편의 우리 곡 "First Snow"입니다. 마디 순서와 빠르기를 새해에 맞게 바꿨습니다. 시계가 멈추면 음악도 뚝 멈추고, 열두 시에 밝게 돌아와 마지막 화음이 끝까지 남습니다.

## 이야기를 따라가는 소리

| 시간 | 소리 |
|---|---|
| 0:00.3, 0:01.3 | 따뜻한 나무 시계 째깍. 음악도 같은 박자 |
| 0:02.2 | 다음 째깍이 오지 않음. 음악이 멈추고 바늘이 덜덜덜 떨다 멈춤 |
| 0:07.5 ~ 0:12.5 | 워비의 날갯짓, 나무 삐걱, 주르륵, 눈에 폭, 머리에 톡 |
| 0:14.8 ~ 0:16.9 | 태엽 드르륵 네 번, 덜컥, 눈이 머리 셋에 톡톡톡 |
| 0:19.1 ~ 0:22.0 | 똑딱 춤. 발소리와 음악이 같은 박자, 그리고 뚝 |
| 0:23.6, 0:24.9 | 얼음 반짝, 얼음 바스락 |
| 0:27.3 ~ 0:30.6 | 토닥토닥, 포옹, 따뜻한 빛, 물방울 하나, 조금 높은 물방울 |
| 0:33.7 ~ 0:37.5 | 눈 위를 달리기, 모두의 포옹, 시계의 기분 좋은 한숨 |
| 0:38.4 ~ 0:40.7 | 탈리 목이 쭈욱, 별에서 낮은 종, 물방울 셋, 얼음이 미끄러짐 |
| 0:42.7, 0:43.7 | 째깍이 돌아옴. 두 번째는 별에 닿는 큰 째깍과 종 세 번 |
| 0:44.4 ~ 끝 | 로켓, 부드러운 폭죽 (끝까지), 윙크, 뽀뽀, 박수 세 번, 착지, 하트, 뿌우, 날갯짓 |

## 대표님이 들어 주실 곳

1. **0:00.3과 0:01.3 째깍** "Three!", "Two!"와 같은 순간이라 말보다 작게 했습니다. 시계로 들리는지.
2. **0:03 ~ 0:08** 음악이 없는 곳. "멈췄다"로 느껴지는지, 너무 비어 있지 않은지.
3. **0:10.7과 0:36.0 나무 소리** 시계가 살짝 움직이는 소리로 들리는지. 이상한 소리면 안 됩니다.
4. **0:43.7 열두 시** 째깍과 종이 이 영상에서 가장 반가운지. "One!" 아래라 째깍은 말보다 작습니다.
5. **0:44.7부터 폭죽** 부드럽고 화려한지. 아이가 놀라지 않는지.
6. **0:47.6 뽀뽀, 0:49.2 보미의 뿌우** 귀여운지. 둘 다 사람 목소리가 아니라 계산해서 만든 소리입니다.

## For the team

- **Build:** `python3 bounce/clips/new_year/sound.py` writes `assets/sfx/ny_*.wav`, `sfx_extra.json` (118 events; every step is in it, `sound_options.json` says foley off), `amb.json` (a very soft night air) and `audio/music.flac`.
- **Mix:** `SFX_PHONE=1 MUSIC_DB=14.0`. 14.0, not 12: mix.py measures the whole music file with its silences, and 14.0 is what puts the sounding parts 12 dB under. `mix.py` and `sfx_phone.py` are film 6's.
- **Times** hang on `picture_events.tsv`, a copy from branch `new_year` at c24046c. If the picture changes: copy it again, run sound.py, mix, `sfx_phone.py`, `sound_check.py`.
- **Ticks** lie at 0.25, 1.25, 42.69, 43.69 as in voices.md. The picture's hand moves at 0.27 and **1.20**: the second tick comes about one and a half frames (0.05 s) after it.

Measured on the finished mix:

| Check | Result |
|---|---|
| Effects a phone cannot play audibly (`sfx_phone.py`) | none of 118 |
| All effects together against the spoken word | never nearer than 6.0 dB (1,783 points) |
| Music against the mean voice | 11.5 dB under in the gaps, 16.7 dB under while somebody speaks (mix.py ducks it) |
| Music in the pauses 2.5-7.9, 16.6-18.9, 22.3-26.3 s | silent |
| Fireworks | rise in 20 to 100 ms, no hard edge; highest sample of the film -1.0 dB |
| Word check over the full mix (`check_words.py`) | every word as in the script |

- The mastering evens the voices out: the loudest 0.4 s are now "Hey!" (29.8) and "make New Year" (34.6), about 1 dB over the greeting (45.9). In the voice track alone the greeting is loudest.
- The plan asks for wordless laughs at 16.6 and giggles at 33.7. There are no recordings of them, so they are not in.
- Rights: all rows in `studio/assets/licenses.md` stand as 확인 대기. Nothing was downloaded.
