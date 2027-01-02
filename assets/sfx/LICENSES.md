# Sound effect sources

- `step_*`, `hit_*`, `punch*`, `metal*`, `wood_knock`, `plate`, `cloth`, `door_*`, `ui_*`: Kenney "Impact Sounds", "RPG Audio", "Interface Sounds" (kenney.nl), CC0 1.0 public domain.
- `bodyfall_*`, `whoosh_*`, `bird_*`, `fire_alarm`, `bus_pass`, `amb_*`: BigSoundBank.com (Joseph Sardin), royalty-free, free for commercial use. Do not resell the raw sounds.

Rebuild with `python bounce/tools/build_sfx_lib.py <kenney_extract_dir> <bigsoundbank_mp3_dir>`.

- `splash_0.wav`, `splash_1.wav`: water splash, cut from "Splash, small #1" (https://bigsoundbank.com/splash-small-1-s1529.html) and "Splash, small #4" (https://bigsoundbank.com/splash-small-4-s1532.html) by Joseph Sardin, BigSoundBank. CC0 1.0 (https://bigsoundbank.com/licenses.html), no credit needed. Cleared 2026-12-25. They replace our own noise-made splashes, which read as a snare drum.
- `ny_*` (New Year special, 2027-01-02), **rights check waiting**: made in `bounce/clips/new_year/sound.py` from numbers. Snow sounds and wing beats contain film 6's cleared raw sounds (`sfx_src/`, earshot), `step_carpet_*`, `cloth_1`, `cloth_2` (Kenney, CC0). Nothing was downloaded.
