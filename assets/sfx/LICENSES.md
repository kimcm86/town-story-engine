# Sound effect sources

- `step_*`, `hit_*`, `punch*`, `metal*`, `wood_knock`, `plate`, `cloth`, `door_*`, `ui_*`: Kenney "Impact Sounds", "RPG Audio", "Interface Sounds" (kenney.nl), CC0 1.0 public domain.
- `bodyfall_*`, `whoosh_*`, `bird_*`, `fire_alarm`, `bus_pass`, `amb_*`: BigSoundBank.com (Joseph Sardin), royalty-free, free for commercial use. Do not resell the raw sounds.

Rebuild with `python bounce/tools/build_sfx_lib.py <kenney_extract_dir> <bigsoundbank_mp3_dir>`.

- `splash_0.wav`, `splash_1.wav`: water splash, cut from "Splash, small #1" (https://bigsoundbank.com/splash-small-1-s1529.html) and "Splash, small #4" (https://bigsoundbank.com/splash-small-4-s1532.html) by Joseph Sardin, BigSoundBank. CC0 1.0 (https://bigsoundbank.com/licenses.html), no credit needed. Cleared 2026-12-25. They replace our own noise-made splashes, which read as a snare drum.

- `f4_*` (film 4, 2026-12-29): made by us in `bounce/clips/walking_rock/sound.py`. Stone, earth, stones, drum, pop, snore and breeze are
  worked out from numbers, no outside sound goes in. `f4_gasp_*`, `f4_laugh_*`, `f4_giggle_*`, `f4_yawn_duru` are the friends' own voices
  (Qwen3-TTS, Apache 2.0; takes in `bounce/clips/walking_rock/takes/snd`).
- `bird_0..3`: "Robin #1" to "Robin #4", https://bigsoundbank.com/s1667.html to s1670.html, Joseph Sardin, BigSoundBank. Each page says CC0 (read 2026-12-29).
- `f5_*` (film 5, 2026-12-29): made by us in `bounce/clips/little_cloud/sound.py`, worked out from numbers (noise and sine tones). No recording and no outside
  sound goes in. The files:
  - Blows and breaths: `f5_blow_bomi_a/b/c` (three toots), `f5_blow_tali_in`, `f5_blow_tali_big`, `f5_blow_miso`, `f5_blow_pipo_b/c`, `f5_blow_all_bomi/miso/tali`,
    `f5_blow_tali_hh_a/b`, `f5_blow_pipo_in`, `f5_blow_pipo_puff`, `f5_blow_touch`, `f5_breath_trunk`. "Home": `f5_home_settle` (bells and a soft cushion).
  - The cloud: `f5_eep`, `f5_mm_ask`, `f5_mmm_home`, `f5_sniff_a/b`, `f5_pop_eyes`, `f5_rain`, `f5_drop`, `f5_fall`, `f5_bump`, `f5_bump_small`. Wind: `f5_breeze`.
  - Exception: `f5_giggle_pipo` and `f5_hm_bomi` (switched off, not heard) are the friends' own voices (Qwen3-TTS, Apache 2.0; takes in
    `bounce/clips/little_cloud/takes/snd`). Rights cleared 2026-12-29; still switched off in the final film.
  - Film 5 also uses `bird_0..3` (CC0, page read 2026-12-29, listed on branch rock). The tune is our own (`tune()` in the same file).
- `f5_*`, second set (film 5, 2027-01-01): made by us in `phone_sounds()` of `bounce/clips/little_cloud/sound.py`, sine tones and noise from numbers only. No
  recording, no outside sound, nothing downloaded.
  - The cloud lands: `f5_plop` (on Pipo), `f5_plop_hat` (on Bomi), `f5_plop_small`. It climbs or falls: `f5_climb_a`, `f5_climb_home`, `f5_down`, `f5_down_quick`, `f5_sink`.
  - A hop or a bounce: `f5_spring`, `f5_spring_small`, `f5_spring_big`. Air: `f5_bomi_long`, `f5_petal`, `f5_wings`. The rainbow: `f5_glitter`. The cloud squeaks as it jumps: `f5_eep_high`.
  - No longer used in the film: `f5_bump`, `f5_fall`, `f5_eep`, `f5_blow_bomi_a/b/c`.
  - Rights of both `f5_*` sets, `f5_home_settle` included: CLEARED 2027-01-02 (copyright team). `sound.py` read; all 48 files and `music.flac` rebuilt from it at
    2f8e25c, byte for byte the same. The tune's notes are unchanged since its clearance of 2026-12-29.
- Film 5's final also uses `step_grass`, `cloth`, `hit_soft_light` (Kenney, CC0, cleared 2026-12-26) and `bird_0..3` (CC0, cleared 2026-12-29). Nothing else from outside.
- Film 5, narrator, `bounce/clips/little_cloud/takes/nar/07_up_it_goes.wav` and `21_up_it_goes_home.wav` (2212129): recorded as our narrator (Kokoro af_heart, Apache 2.0),
  no outside recording known. Cleared 2027-01-02. "home" is the cleared old recording, sample for sample. The text and speed used for "Up it goes" are not
  written down anywhere, and the copyright team could not make the same file again: the sound team should add them here.
