# Sound effect sources

- `step_*`, `hit_*`, `punch*`, `metal*`, `wood_knock`, `plate`, `cloth`, `door_*`, `ui_*`: Kenney "Impact Sounds", "RPG Audio", "Interface Sounds" (kenney.nl), CC0 1.0 public domain.
- `bodyfall_*`, `whoosh_*`, `bird_*`, `fire_alarm`, `bus_pass`, `amb_*`: BigSoundBank.com (Joseph Sardin), royalty-free, free for commercial use. Do not resell the raw sounds.

Rebuild with `python bounce/tools/build_sfx_lib.py <kenney_extract_dir> <bigsoundbank_mp3_dir>`.

- `splash_0.wav`, `splash_1.wav`: water splash, cut from "Splash, small #1" (https://bigsoundbank.com/splash-small-1-s1529.html) and "Splash, small #4" (https://bigsoundbank.com/splash-small-4-s1532.html) by Joseph Sardin, BigSoundBank. CC0 1.0 (https://bigsoundbank.com/licenses.html), no credit needed. Cleared 2026-12-25. They replace our own noise-made splashes, which read as a snare drum.

- `f5_*` (film 5, 2026-12-29): made by us in `bounce/clips/little_cloud/sound.py`. Cloud voice, breaths, whooshes, bumps, sniffles, rain, drop and breeze are
  worked out from numbers, no outside sound goes in. `f5_giggle_pipo` and `f5_hm_bomi` (switched off) are the friends' own voices
  (Qwen3-TTS, Apache 2.0; takes in `bounce/clips/little_cloud/takes/snd`; rights check still to do). Film 5 also uses `bird_0..3` (CC0, page read 2026-12-29, listed on branch rock).
