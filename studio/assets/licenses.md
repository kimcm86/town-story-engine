# 바깥 자료 라이선스 기록 (CC0만)

대표님 승인 2026-12-21: "CC0 무료 자료 써도 돼, 저작권팀 확인하고 써".
CC0가 아닌 것(CC-BY, 비상업, 출처 불명)은 쓰지 않는다. 저작권팀 확인 칸이 "통과"인 것만 영상에 쓴다.

| 파일 (assets/cc0/...) | 출처 URL | 라이선스 | 받은 날 | 받은 팀 | 저작권팀 확인 |
|---|---|---|---|---|---|
| assets/sfx/splash_1.wav | https://bigsoundbank.com/splash-small-4-s1532.html ("Splash, small #4", Joseph Sardin, BigSoundBank) | CC0 1.0 (소리 페이지 "CC0 (public domain): Free and royalty-free", https://bigsoundbank.com/licenses.html). 출처 표시 의무 없음 | 2026-12-25 | 총괄팀장 | 통과 2026-12-25: 상업 이용·편집·재배포 가능, 제작자가 Content ID 미등록이라고 밝힘 |
| assets/sfx/splash_0.wav | https://bigsoundbank.com/splash-small-1-s1529.html ("Splash, Small #1", Joseph Sardin, BigSoundBank) | CC0 1.0 (위와 같음) | 2026-12-25 | 총괄팀장 | 통과 2026-12-25: 위와 같음 |
| assets/sfx/step_grass_*.wav, hit_soft_light_*.wav | https://kenney.nl/assets/impact-sounds (Kenney) | CC0 1.0 | 2026-12-21 (파일 날짜) | 기록 없음 | 통과 2026-12-26: 원래 페이지에서 CC0 확인 |
| assets/sfx/cloth_*.wav | https://kenney.nl/assets/rpg-audio (Kenney) | CC0 1.0 | 2026-12-21 (파일 날짜) | 기록 없음 | 통과 2026-12-26: 위와 같음 |
| assets/sfx/whoosh_0~2.wav | https://bigsoundbank.com/whoosh-3-s1795.html , whoosh-4-s1796.html , whoosh-5-s1797.html (Joseph Sardin) | CC0 1.0 | 2026-12-21 (파일 날짜) | 기록 없음 | 통과 2026-12-26: 세 페이지에서 CC0 확인 |
| assets/sfx/bird_0~3.wav (4편에서 처음 씀) | https://bigsoundbank.com/s1667.html , s1668.html , s1669.html , s1670.html ("Robin #1"~"#4", Joseph Sardin, BigSoundBank) | CC0 1.0 (네 페이지에 "CC0 (public domain): Free and royalty-free", 2026-12-29 소리팀이 읽음) | 2026-12-20 (저장소에 넣은 날) | 기록 없음 | 통과 2026-12-29: 네 페이지에서 CC0 확인. 소리 파일을 이 사이트에서 AI가 새로 받지 않기 (필요하면 사람이 받기) |
| assets/sfx/f4_wiggle_*, rise, crumble, shake, lump*, stomp, pebbles_*, drum_*, pop, snore_*, breeze.wav (rock 가지) | 우리가 만듦: `bounce/clips/walking_rock/sound.py` (숫자로 계산, 바깥 소리 없음) | 우리 것 | 2026-12-29 | 소리팀 | 통과 2026-12-29: 만드는 글을 읽어 바깥 소리가 없음을 확인 |
| assets/sfx/f4_gasp_*, laugh_*, giggle_*, yawn_duru.wav (rock 가지) | 우리가 만듦: Qwen3-TTS + 확정 목소리 sori13, pado10, duru. 말 없는 웃음과 놀람 | Apache 2.0 도구 (아래 목소리 표), 소리는 우리 것 | 2026-12-29 | 소리팀 | 통과 2026-12-29: 대사와 같은 방법, 같은 목소리. 실제 사람과 닮았는지는 확인 못 함. yawn_duru는 대표님 승인으로 켜짐 (rock 가지 cc75f4a, 같은 녹음 takes/mix/14y_duru_3.wav를 짧게 자름), 권리 통과 2026-12-29 |
| bounce/clips/walking_rock/audio/music.flac (rock 가지) | 우리가 만듦: 같은 `sound.py`의 새 곡(사장조, 100 bpm), 악기는 `kids_tune.py` | 우리 것. 바깥 음원 없음 | 2026-12-29 | 소리팀 | 통과 2026-12-29: 악보를 알려진 곡 51개와 비교, 겹치는 긴 가락 없음. 소리로 하는 검색은 안 함 |
| bounce/clips/little_cloud/takes/mix/*.wav (little_cloud 가지, 8946e33, 5편 친구 대사 21줄) | 우리가 만듦: `studio/audio/tools/lc_act.py`. Qwen3-TTS + 확정 목소리 pipo, bomi, tali, miso | Apache 2.0 도구 (아래 목소리 표), 바깥 녹음 없음 | 2026-12-29 | 소리팀 | 통과 2026-12-29: 4편 대사와 같은 방법. 실제 사람과 닮았는지는 확인 못 함 |
| bounce/clips/little_cloud/takes/nar/*.wav (little_cloud 가지, 8946e33, 5편 내레이터 3줄) | 우리가 만듦: `studio/audio/tools/lc_narrator.py`. Kokoro af_heart를 잘라 이음 | Apache 2.0 도구 (아래), 바깥 녹음 없음 | 2026-12-29 | 소리팀 | 통과 2026-12-29: 이미 승인된 내레이터 목소리 |
| assets/sfx/f5_*.wav, 단 f5_giggle_pipo와 f5_hm_bomi는 아래 줄 (little_cloud 가지, 6b83dcd, 5편. 새로 넣은 f5_blow_* 17개 포함, 모두 30개) | 우리가 만듦: `bounce/clips/little_cloud/sound.py` (숫자로 계산, 바깥 소리 없음) | 우리 것 | 2026-12-29 | 소리팀 | 통과 2026-12-29: 만드는 글을 읽고, 다시 만들어 파일이 똑같음을 확인 (11612f9, 6b83dcd 두 번). 5편은 위의 bird_0~3도 네 번 씀 |
| assets/sfx/f5_giggle_pipo.wav, f5_hm_bomi.wav 와 원본 bounce/clips/little_cloud/takes/snd/*.wav (little_cloud 가지, 6b83dcd에서도 같은 파일, 지금은 꺼짐) | 우리가 만듦: `studio/audio/tools/lc_warm.py`. Qwen3-TTS + 확정 목소리 pipo, bomi. 말 없는 웃음 | Apache 2.0 도구 (아래 목소리 표), 바깥 녹음 없음 | 2026-12-29 | 소리팀 | 통과 2026-12-29: 켜도 됨. 실제 사람과 닮았는지는 확인 못 함 |
| bounce/clips/little_cloud/audio/music.flac (little_cloud 가지, 11612f9, 6b83dcd에서 소리 크기만 바뀜) | 우리가 만듦: 같은 `sound.py`의 새 곡(라장조, 100 bpm), 악기는 `kids_tune.py` | 우리 것. 바깥 음원 없음 | 2026-12-29 | 소리팀 | 통과 2026-12-29: 악보를 알려진 곡 51개와 비교, 겹치는 긴 가락 없음. 소리로 하는 검색은 안 함 |
| bounce/clips/little_cloud/takes/warm/*.wav (little_cloud 가지, 9db7e91, 5편 따뜻한 대사 8줄) | 우리가 만듦: `studio/audio/tools/lc_warm.py`. Qwen3-TTS + 확정 목소리 pipo, tali, miso | Apache 2.0 도구 (아래 목소리 표), 바깥 녹음 없음 | 2026-12-29 | 소리팀 | 통과 2026-12-29: 위 5편 대사와 같은 방법. 실제 사람과 닮았는지는 확인 못 함 |
| assets/sfx/f5_*.wav 48개, music.flac, takes/nar/07_up_it_goes.wav, 21_up_it_goes_home.wav (little_cloud_layout 가지, 2f8e25c, 5편 완성본) | 우리가 만듦: bounce/clips/little_cloud/sound.py, 해설은 Kokoro af_heart | 우리 것, 해설 도구는 Apache 2.0 | 2027-01-01 | 소리팀 | 통과 2027-01-02: 효과음과 음악은 다시 만들어 똑같음. "Up it goes"를 만든 글과 빠르기는 적어야 함 |
| bounce/clips/walking_rock/takes/warm/*.wav (little_cloud 가지, fcc3c42, 4편 따뜻한 대사 5줄) | 우리가 만듦: 같은 `lc_warm.py`. Qwen3-TTS + 확정 목소리 sori13, pado10 | Apache 2.0 도구 (아래 목소리 표), 바깥 녹음 없음 | 2026-12-29 | 소리팀 | 통과 2026-12-29: 위와 같음 |
| bounce/clips/walking_rock/takes/f4, mix, mixp/*.wav (rock 가지, e13725c, 4편 친구 대사) | 우리가 만듦: studio/audio/tools/act.py, act_d.py, mix.py, mix_p.py. Qwen3-TTS + 확정 목소리 sori13, pado10, duru | Apache 2.0 도구 (아래 목소리 표), 바깥 녹음 없음 | 2026-12-28 | 소리팀 | 통과 2026-12-31: 5편 대사와 같은 방법. 실제 사람과 닮았는지는 확인 못 함 |
| bounce/clips/rainy_picnic/takes/mix/*.wav (rainy_picnic_voices 가지, 7편 친구 대사 21개와 예비 21개) | 우리가 만듦: `studio/audio/tools/rp_act.py`, `rp_nubi.py`. Qwen3-TTS + 확정 목소리 tori, pado10, nubi, mellow | Apache 2.0 도구 (아래 목소리 표), 바깥 녹음 없음 | 2027-01-02 | 소리팀 | 통과 2027-01-02: 만드는 글을 읽음. 목소리 파일은 통과한 것과 똑같음. 실제 사람과 닮았는지는 확인 못 함 |
| bounce/clips/rainy_picnic/takes/nar/*.wav (rainy_picnic_voices 가지, 7편 내레이터 1줄과 예비 1개) | 우리가 만듦: `studio/audio/tools/rp_narrator.py`. Kokoro af_heart | Apache 2.0 도구 (아래), 바깥 녹음 없음 | 2027-01-02 | 소리팀 | 통과 2027-01-02: 다시 만들어 똑같음. 쓴 것은 "Sail home! Little boats!", 빠르기 0.9 |
| bounce/clips/new_year/takes/mix/*.wav (new_year_voices 가지, 새해 특집 친구 대사 10줄과 예비) | 우리가 만듦: `studio/audio/tools/ny_act.py`, `ny_lines.py`. Qwen3-TTS + 확정 목소리 pado10, miso, wobi, bomi, moko, somi, tavi, tali, mellow | Apache 2.0 도구 (아래 목소리 표), 바깥 녹음 없음 | 2027-01-02 | 소리팀 | 통과 2027-01-02: 7편 대사와 같은 방법. 실제 사람과 닮았는지는 확인 못 함 |
| bounce/clips/new_year/takes/crowd/*.wav (new_year_voices 가지, 새해 특집 15명이 함께 외치는 말 75개) | 우리가 만듦: `ny_act.py`, `ny_crowd.py`. Qwen3-TTS + 확정 목소리 15개, 길이만 ffmpeg rubberband로 맞춤 | Apache 2.0 도구 (아래 목소리 표), 바깥 녹음 없음 | 2027-01-02 | 소리팀 | 통과 2027-01-02: 위와 같음 |
| assets/sfx/ny_*.wav (new_year_voices 가지, 새해 특집 효과음) | 우리가 만듦: `bounce/clips/new_year/sound.py` (숫자로 계산). 눈 밟는 소리와 날갯짓에는 6편에서 이미 통과한 재료가 들어감: `sfx_src/` (earshot 1.0.0, MIT. 날갯짓은 BigSoundBank "Flag #4" CC0 녹음에서 배운 것), step_carpet_*, cloth_1, cloth_2 (Kenney, CC0) | 우리 것 + CC0. 새로 내려받은 것 없음 | 2027-01-02 | 소리팀 | 통과 2027-01-02: 67개를 다시 만들어 똑같음. sfx_src는 6편 것과 똑같음. Flag #4 페이지에서 CC0 확인 (https://bigsoundbank.com/flag-4-s1790.html) |
| bounce/clips/new_year/audio/music.flac (new_year_voices 가지, 새해 특집 음악) | 우리가 만듦: 6편의 곡 "First Snow" (통과 2027-01-01)를 같은 `sound.py`에서 새로 편곡. 마디 순서와 빠르기를 바꿨고, 열두 시의 한 마디와 별의 긴 음 하나만 새로 씀 | 우리 것. 바깥 음원 없음 | 2027-01-02 | 소리팀 | 통과 2027-01-02: 다시 만들어 똑같음. 새로 쓴 음에 알려진 가락 없음. 소리로 하는 검색은 안 함 |

목소리 (CC0 아님, 따로 승인): Kokoro-82M, https://huggingface.co/hexgrad/Kokoro-82M , Apache 2.0, 목소리 af_heart, 대표님 결정 2026-12-24.

목소리 (CC0 아님, 2026-12-28 저작권팀 확인. 자세히: `studio/reviews/copyright-legal-voices.md`):

| 도구 | 출처 | 라이선스 | 쓰는 곳 | 저작권팀 확인 |
|---|---|---|---|---|
| Qwen3-TTS 1.7B VoiceDesign (5ecdb673) | https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign | Apache 2.0 | 글 설명으로 새 목소리 만들기, 연기 | 통과 2026-12-28: 상업 이용 가능, 영상에 출처 표시 의무 없음. 실제 사람 목소리와 닮았는지는 확인 못 함 |
| Qwen3-TTS 1.7B Base (fd4b2543) | https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base | Apache 2.0 | 우리가 만든 목소리로 새 대사 말하기 | 통과 2026-12-28: 위와 같음. 실제 사람 녹음을 넣으면 이 통과는 무효 |
| wav2vec2-base-960h, ONNX 사본 (Xenova, a19f851b) | https://huggingface.co/Xenova/wav2vec2-base-960h (원본 https://huggingface.co/facebook/wav2vec2-base-960h) | 원본 Apache 2.0, 사본은 라이선스 표시 없음 | 입 모양 시간 재기만. 영상에 소리가 들어가지 않음 | 안에서 쓰는 것만 통과 2026-12-28: 사본 파일을 저장소에 올리거나 나눠 주지 않기 |

통과한 목소리 파일 (`studio/audio/voices/`): sori13, pado10, duru, lolo, tali, somi, miso, pipo, tori, nubi, moko, tavi, wobi, bomi, mellow.

글꼴 (CC0 아님, 처음부터 쓰던 것):

| 파일 | 출처 | 라이선스 | 쓰는 곳 | 저작권팀 확인 |
|---|---|---|---|---|
| assets/fonts/Fredoka-var.ttf | https://github.com/google/fonts/tree/main/ofl/fredoka (The Fredoka Project Authors) | SIL Open Font License 1.1 | 자막, 새해 특집의 큰 글자와 시계 숫자 | 통과 2027-01-02: Google Fonts 파일과 똑같음. 상업 영상 가능, 출처 표시 의무 없음. 글꼴 파일만 따로 팔지 않기 |
