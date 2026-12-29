# Film 4 "The Walking Rock": handover to the motion maker

Made by Opus, 2026-12-26 (branch `rock`). The test folder's code is now part of the pipeline. `python3 make_video.py check walking_rock` and `grey walking_rock` run on `bounce/clips/walking_rock`. **`plan.json` there is a draft**: it uses every call once in the right line with simple cameras, so it still has staging problems in `check`. Staging, acting and cameras are yours. The VP's list per line: `studio/reviews/vp/2026-12-26-walking-rock-ride.md`.

| New file | What |
|---|---|
| `bounce/moves/rockplay.py` | the plan keys `rocks` and `rock` |
| `bounce/moves/rock_duru.py` | Duru, clumps, plug, drum: every number of his motion |
| `bounce/moves/rock_ride.py` | the riders: seats, legs, arms, hits |
| `bounce/render/rockfx.py` | draws cover, drum, dust, swinging grass |
| `bounce/render/setlib/kids_hill_rock.py` | the set of this film |
| `assets/avatars_film4/` | the model `duru_rock` (found through the plan key `"avatars"`) |

Films 1-3 only meet opt-in lines (`plan_story.py`, `blender_render.py`, `picture_check.py`) and new face names.

**Measured (every frame of all 20 beats of the draft):** Duru's planted feet slide 0.000, no part of him goes through shell, cover or drum; riders on cover and shell do not cut each other, Duru or the drum, except for the touch in line 6 named under 4.
`grey.mp4` beside the plan was drawn just before the last arm fix (lines 6 and 19): draw it again before you judge hands.
**Still open in the draft's `check`** (staging): friends overlap where they run, jump or stand close together (lines 3, 14, 15, 17, 20), Pado's head out of the picture (9), backs to the lens (1, 3, 5, 9, 10, 11, 14, 15), Pado's steps too quick in line 14.

## 1. An act (top of plan.json, `"rocks"`)

One act is one stretch of story time. It runs on through the cuts, so lines 1-13 share the act `sleep`.
Times are seconds in the video or words: `"L14w0"` = start of the first word of line 14 (**lines from 1, words from 0**), `"L16w1e"` = that word's end, both with `+0.1` / `-0.1`.

```json
"ridge": {"kind": "rock", "line": "ridge", "u": 0.30,
          "walk": {"beats": ["L14w0", "L14w1", "L14w2"], "first": 4, "cycles": 2}, "snores": [["L14w6-0.15", 0.85, 0.07]]}
```

| Key | Meaning |
|---|---|
| `kind` | `rock` (under the cover, asleep), `wake` (line 15 to 18: pops out, yawns, speaks, shakes the cover off), `awake` (bare shell, drum on it) |
| `at` [x, y, yaw] or `line` + `u` or `after` | where: on flat ground, along a hill line (u 0-1), or where another act ended |
| `wiggles` [[time, 4 / 7 / 11]] | the wiggle of that line (it grows) |
| `snores` [[time, seconds, size]] | the rock swells and sinks; size .05 to .07 |
| `up` | he stands up (.65 s) |
| `walk` | `start` or `beats` (landings on these times), `first` = which landing falls on the first beat, `cycles` (4 landings each), also `step`, `stride`, `swing`, `lift` |
| `drum` | `ground` [x, y, yaw]: on the grass until `set_down` [cut, lift starts, on the rock, height] |
| `pop`, `talk` [[from, to]], `shake` | `wake` only. Default shake = .10 s after his last word. Every step of it can be moved (names in `rock_duru.WAKE`, times in the video) |
| `talk` | also for `awake` |

**The three stomps: the walk follows all three.** At 0.40 s apart the step takes the voice's pace (swing shortened with it), nothing slides. Landings on drawn frames: 26.81, 27.21, 27.60, **28.00, 28.38, 28.79**, 29.19, 29.58 (voice 27.99, 28.39, 28.79).
Line 15 to 17 now: pop 30.54, head out 30.99, stands 31.59, yawn 31.79 to 32.81, speech 32.83 and 34.38, shake 35.31, drum hops 35.61, clumps leave 35.71 and 36.04 (ends of swing 1 and 2), drum lands 36.36.

## 2. A beat (`"rock"`)

```json
{"text": "...", "set": "kids_hill_rock", "life": [0, 0], "ground": "hill",
 "rock": {"act": "band", "riders": {"sori": {"arms": "drum"}, "pado": {"arms": "drum"}}},
 "do": [{"who": "sori", "do": "face", "face": "joy_open"}],
 "shots": [{"at": 0, "on": ["duru", "sori", "pado"], "size": 0.62, "az": -78, "el": 13, "world_az": true, "cam": "hold", "follow": true}]}
```

| Key | Meaning |
|---|---|
| `act` | which act (needed) |
| `riders` {who: {...}} | `arms`: `rest`, `drum`, `hold` (both hands on the drum while it is set down, line 6), `free` (arms from your own verbs: wave, pose). `right` / `left`: `"steps"`, `"half"` or a list of beat times. `drum` alone = the band: Sori's stick on every footfall, Pado's hands in turn. `seat`: overrides of `rock_ride.SEAT` |
| `near` {who: [x, y, yaw]} | stands beside him, counted from the middle of his shell: **x to his right, y ahead of him**, yaw 0 = looks where he looks |
| `on` {who: [x, y, yaw]} | stands on top of him |
| `jumps` [{who, at, to, height}] | `to`: `{"rock": [x, y]}` (onto it), `{"near": [x, y]}` or world [x, y] (down). Landing on a drawn frame, grass shake, dust and a soft sound come with it; the rock does not squash |
| `touch` [who] | leans against him on purpose (no overlap warning) |
| `drum` false, `faces` false | without the drum / his faces only from `do` |

`{"near": [x, y]}` also works as `to` of a run or walk and as `on` of a shot. Shots and looks can use `"prop:rock"` and `"prop:drum"`. Head, face, look and torso acting work on riders and on Duru as usual.

**Built in (VP values):** stick up .75, Pado's hands .36 / .38, clumps leave at the ends of the swings with 40 % of the way in the first .15 s and never towards the friends, drum .75 s in the air, bodies and ears bounce on each footfall, the upper body goes down with the hit.

**New engine faces:** `yawn_small`, `yawn_half`, `yawn` (steps of .13 s), `sleepy_talk`, `kind_talk`. `wake` plays them by itself; a `face` of yours for duru in that beat switches the automatic ones off.

## 3. Places (`"set": "kids_hill_rock"` in every beat)

Same hill, heights and path as `kids_hill`. The mushroom house moved to (64.5, -36), big flower clumps stand at (107, 5.8), (128.5, 2.6), (119, -13), (131, -15.2), (104.5, -10.5). Only existing assets. The house also shows small in the distance behind lines 1, 3 and 10 to 11 (world azimuth 20 to 50).

| Lines | Act | Place |
|---|---|---|
| 1-13 | `sleep` | (2, 3), looks to +y, foot of the hill; walks to (2, 6.4) |
| 14 | `ridge` | flower path, `line` ridge u .30, walks to +x, ends at (119.1, -4.4, z 23.1), yaw -101 |
| 15-18 | `wake` | the same spot |
| 19-20 | `band`, `end` | ridge u .45 to (128.2, -6.0, z 22.9), yaw -100 |

- **World azimuth** of a camera on the ridge (`world_az`): -100 = straight in front of him, **-78 = front, Sori's side**, 0 = his left side (sky behind), 180 = his right side.
- Line 19: with az -78, el 13, size .62 the house stands left of Pado, the path runs away on the right. The house was placed for exactly this camera: look again whenever you change `az`.
- Line 14 wide: az 0 low has only sky behind. At `height: ground` the grass edge hides the feet; go a little higher (not tried yet).
- In front of him the ridge rises: a low front camera in line 20 needs `el` 8 or more, or it ends in the hill.
- The rock is twice as wide as high: `size` over .35 on `prop:rock` cuts its sides off.
- `follow` needs a friend in `on` (use `duru`), not a prop.

## 4. Limits

- **Duru's head**: turn 20, down 14, up 7 (only 2.5 up when fully turned), tilt 8 degrees. The code stops there: for a bigger look turn the eyes. Way out it touches the shell's edge.
- **Riders' heads** (on top of the seat's own turn): 20 / 12 / 8, **Pado while drumming 10 / 1 / 4** because he plays under his chin. Torso pitch -6 to 10, roll 6, roll 3 when two ride.
- **Arms reach** the near half of the drum only. If a hand cannot get there, the bake prints `beat N rock: ... hand does not get there`; turn the head less or change the goal in `rock_ride.py`.
- **Meant contact**: seats press in up to .15, legs .14, feet .09 into the shell or earth; standing on the rock .02; the drum sits .015 deep in the earth of the cover; hands .01 into the skin on a hit; line 6 (setting the drum down): Sori's left forearm touches the hoop (.03, 4 frames) and Pado's right palm presses in up to .09.
- Good flat spots on the rock for standing: [-1.2, 0], [-0.8, 1.0], [0.2, 1.2], [1.0, 0.8]. In the middle is the drum.
- Beside the rock: x ±4.2 is free of cutting; nearer than 3.9 the frog's body goes into the earth.
- No side view while both ride. No clip name `duru` for the model: the cast must stay `"duru": "duru_rock"`.
- The arms of a new drum beat take 30 to 60 s to work out (kept on disk afterwards); `check` does not do it, `grey` does.

## 5. How to measure cutting and contact

```
BLENDER_LOCK=<lock file> bash studio/reviews/walking_rock/measure4.sh <beat, from 0> walking_rock <folder>
```

Measures every frame of the beat straight from the plan (1 to 3 minutes, draws nothing) and writes `bNN.m.json`: `slide_max`, `standing_gap` and `deepest` per foot, seat / legs / feet / stick / hand heights per rider, and under `cuts` every pair of bodies that go through each other, with frame and number of faces. `drum / cover` with about 364 faces is the drum standing in its place. A friend standing on the rock shows as `... / earth` (the .02 above).
