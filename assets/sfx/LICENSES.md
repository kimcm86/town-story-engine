# Sound effect sources

- `step_*`, `hit_*`, `punch*`, `metal*`, `wood_knock`, `plate`, `cloth`, `door_*`, `ui_*`: Kenney "Impact Sounds", "RPG Audio", "Interface Sounds" (kenney.nl), CC0 1.0 public domain.
- `bodyfall_*`, `whoosh_*`, `bird_*`, `fire_alarm`, `bus_pass`, `amb_*`: BigSoundBank.com (Joseph Sardin), royalty-free, free for commercial use. Do not resell the raw sounds.

Rebuild with `python bounce/tools/build_sfx_lib.py <kenney_extract_dir> <bigsoundbank_mp3_dir>`.

- `splash_0.wav`, `splash_1.wav`: water splash, cut from "Splash, small #1" (https://bigsoundbank.com/splash-small-1-s1529.html) and "Splash, small #4" (https://bigsoundbank.com/splash-small-4-s1532.html) by Joseph Sardin, BigSoundBank. CC0 1.0 (https://bigsoundbank.com/licenses.html), no credit needed. Cleared 2026-12-25. They replace our own noise-made splashes, which read as a snare drum.

- `f4_*` (film 4, 2026-12-29): made by us in `bounce/clips/walking_rock/sound.py`. Stone, earth, stones, drum, pop, snore and breeze are
  worked out from numbers, no outside sound goes in. `f4_gasp_*`, `f4_laugh_*`, `f4_giggle_*`, `f4_yawn_duru` are the friends' own voices
  (Qwen3-TTS, Apache 2.0; takes in `bounce/clips/walking_rock/takes/snd`, the yawn in `takes/mix/14y_duru_3.wav`; on since the CEO approved it, 2026-12-29).
- `bird_0..3`: "Robin #1" to "Robin #4", https://bigsoundbank.com/s1667.html to s1670.html, Joseph Sardin, BigSoundBank. Each page says CC0 (read 2026-12-29).
