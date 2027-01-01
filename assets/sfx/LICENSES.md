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
    `bounce/clips/little_cloud/takes/snd`; rights check still to do).
  - Film 5 also uses `bird_0..3` (CC0, page read 2026-12-29, listed on branch rock). The tune is our own (`tune()` in the same file).
- `f5_*`, second set (film 5, 2027-01-01): made by us in `phone_sounds()` of `bounce/clips/little_cloud/sound.py`, sine tones and noise from numbers only. No
  recording, no outside sound, nothing downloaded.
  - The cloud lands: `f5_plop` (on Pipo), `f5_plop_hat` (on Bomi), `f5_plop_small`. It climbs or falls: `f5_climb_a`, `f5_climb_home`, `f5_down`, `f5_down_quick`, `f5_sink`.
  - A hop or a bounce: `f5_spring`, `f5_spring_small`, `f5_spring_big`. Air: `f5_bomi_long`, `f5_petal`, `f5_wings`. The rainbow: `f5_glitter`. The cloud squeaks as it jumps: `f5_eep_high`.
  - No longer used in the film: `f5_bump`, `f5_fall`, `f5_eep`, `f5_blow_bomi_a/b/c`.
- `f6_*` (film 6, 2027-01-01), **rights CLEAR 2027-01-01** (copyright team, `studio/reviews/copyright-2027-01-01-sparkly-blocks.md` part 4 on the main line), not heard by the CEO yet: made in `bounce/clips/sparkly_footprints/sound.py`. Nothing was downloaded.
  - Worked out from numbers, all ours: every bell (`f6_bell_*`), `f6_ting_*`, `f6_star_*`, glitter (`f6_glitter_*`, `f6_trickle_*`, `f6_bag_shakes`), `f6_shimmer`, `f6_leaves_*`,
    `f6_glide`, `f6_away`, the powder in `f6_snow_*`. The tune `audio/music.flac` ("First Snow", a slow waltz in G) is ours too: `tune()` in the same file.
  - Snow steps, stomp, landing (`f6_snow_*`) and wing beats (`f6_flap_*`, `f6_wings_open`) contain sounds made by earshot 1.0.0 (MIT, Leon Lin, https://github.com/Leonxlnx/earshot,
    installed with the CEO's yes of 2026-12-25). `step/snow` is pure synthesis. `whoosh/cloth` is **learned from a recording**: "Flag #4", BigSoundBank (Joseph Sardin),
    https://bigsoundbank.com/flag-4-s1790.html, CC0 1.0 as listed in earshot's CREDITS.md (corrected by the copyright team 2027-01-01, still free to use). earshot's README: what it
    renders belongs to whoever rendered it, commercial use too, no credit needed. Its code is not in our repository, so no copy of its MIT notice is needed here. Raw files:
    `bounce/clips/sparkly_footprints/sfx_src/`. Made with `earshot make --sound step/snow --mono --n 4` and `--size 0.5 --seed 11` (big), `--size -0.5 --seed 21` (small), `--seed 6` (mid);
    `earshot make --sound whoosh/cloth --n 2 --seed 3 --mono`. Its `step/powder`, `step/leaves` and `wings/flap` are NOT used: they are modelled on BigSoundBank recordings.
  - Under the snow steps `step_carpet_*`, in the wing beats `cloth_1`, `cloth_2` of this library (Kenney, CC0). Also heard in film 6: `f5_pop_eyes` (ours, film 5).
  - `f6_vo_*`: the friends' own wordless voices, cut from `bounce/clips/sparkly_footprints/audio/vo_sounds.wav` (rights as for that film's voices).
