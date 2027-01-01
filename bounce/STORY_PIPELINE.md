# Story pipeline: script to finished "In this world" Short (bounce engine)

This is the template every new video follows. The smallest complete example is `examples/demo/` (script.txt +
plan.json); `python make_video.py demo` renders it. The steps are:

1. Script.
2. Voice + timings.
3. `story.py` (segments).
4. Preview.
5. Fix.
6. Final.
7. Post.

## 0. What every video needs (fixed decisions)

| area | rule |
|---|---|
| animation | Potemer-style spring animation (STYLE.md, ENGINE.md, BOUNCE_ANIMATION_GUIDE.md). Never compromise it. |
| cuts | A cut or camera change at least every 3 s. Hard cuts. A whoosh only when the place changes. |
| scenes | **Every line happens in the place the script names.** School → hallway with lockers and kids. Walking to school → sidewalk with the school behind and a bus passing. Cafeteria → counter, trays, lunch lady. "In the mirror" → bedroom with a real mirror. |
| fullness | Backgrounds are never empty. Extras walk the lanes and stand in groups (moves/crowd.py), set dressing fills every angle. Skip extras only where it makes no sense (alone in a bedroom, at night). |
| captions | ONE word at a time, lowercase. Fredoka Bold, white, thick black outline, soft shadow, pop-in. Cap height 34/540 of the width, baseline 61 % down. No speech bubbles. |
| colour | Vivid but not crunchy: `tools/grade.py` preset `vivid` (v2: slightly brighter, less contrast/saturation than v1). Applied to every frame in post. |
| music | Instrumental only: no sung words. Check a downloaded track with faster-whisper and cut around any vocals. Bed 21 dB under the voice, ducked under speech. |
| sound | Foley on everything visible: footsteps per surface, body falls, cloth, landings. Story accents (sparkle, ding, boing) on the beats. Quality samples only (assets/sfx). **No ambience beds** (street/hallway/park noise reads as hiss): `story_render.py` leaves them out unless `--ambience` is passed. |
| voice | `python make_video.py voice <name>` makes it from script.txt with the voice in settings.json (free Microsoft voice by default; Kokoro offline; ElevenLabs with a key). A recording at `audio/vo_raw.mp3` always wins. |

## 0b. The hook: motion from frame 1 (rule 2026-11-18)

The first 1-2 s must show the rule happening AND be full of motion: the first frames are what stops the swipe.
- The line's action is visible in the first frames, not after a setup (no standing, no slow push-in on a still person).
- Something big and fast happens immediately, and it is **this story's own action** (rule 2026-11-19):
  - Design the hook from the premise. Ask: what is the most eye-catching moment of THIS rule firing? Show that.
    "Every photo makes you fall 10 feet" -> a flash goes off and the kid drops out of frame mid-pose.
    "Followers follow you" -> a flood of kids pours around a corner behind one boy.
  - It does NOT have to be someone running at or past the camera. That is one option among many and must not
    become the default. Don't repeat the previous video's hook action.
  - Other kinds of action: a fall or launch, a transformation at its peak, a crowd surging, an object crashing in,
    a reaction chain (one thing knocks over the next), a sudden reveal, a slam, a collision, a counter exploding.
    Start mid-action at its peak.
  - The test: with the sound off, does the first second make someone stop scrolling, AND hint at the rule?
- Use the strongest camera energy here: a low wide with the action crossing frame, a `kick`/`punch` on the impact,
  a whip or fast follow. One cut inside the first 1.5 s is fine; three static shots are not.
- Sound lands with it from frame 1 (whoosh, impact, sparkle on the rule), on top of the first spoken words.
- Check: export frames 1-12 of the hook segment as a strip. If any of the first 6 frames looks like a still photo,
  restage the hook.

## 0c. Viral hooks: how to design the first 2 seconds

The hook is the most important part of the video. It must stop the swipe in the first frames.

1. **Show the rule's payoff, not its setup.** Start at the most visual moment of the premise, the one that makes
   a viewer think "wait, what?". For example, if the rule were "you earn a coin per step": a kid sprints with
   coins spraying out behind him. (Example only; don't reuse.) **Every video gets its own hook action, invented
   from its premise. Never default to "character runs into or past the camera"; vary it from video to video.**
2. **Motion fills the frame within 6 frames.** Whatever action fits this premise: a fall, a launch, a crowd
   surge, a transformation in progress, a crash, a chain reaction, a reveal. Plus a camera hit on the peak (kick
   or punch).
3. **Close and tight.** Medium or close framing, a low or wide angle with depth, the subject big in frame. No
   establishing wides.
4. **Sound on frame 1.** A whoosh, impact or sparkle under the first spoken words.
5. **It connects instantly.** The action IS the rule from the first sentence, so the narration and the picture
   say the same thing within 1 s.
6. **Fast.** At least two cuts or one continuous fast move in the first 2.5 s. Nothing holds still.

In plan.json, the first beat starts its main action at "w0", in frame and close to the camera. `make_video.py check`
passes the hook if, in the first second, a person moves 2.5+ studs from where they started (run, fall, launch,
crowd surge), a moving prop with a `path` travels 2.5+ studs (crash, thrown object, vehicle), or a body changes
size (girth 0.3+). Otherwise it fails the hook and prints what it measured.

## 0d. Making and keeping new sets

When no set in `core/setinfo.py` or `render/setlib/*.json` fits the line's place, build one:

1. Create `render/setlib/<name>.py` with `build(rng, lk)`. Use the helpers from `sets.py` and `sets_school.py`:
   - `Batch` boxes;
   - `grass_mat` / `concrete_mat` / `asphalt_mat` and `checker_mat`;
   - `text`, `place(model_id, ..., occ=True)` for free-standing props;
   - `cutaway(...)` for indoor walls;
   - `school_bus`.
   Model `render/setlib/north_pole.py` on these. Actors stand around the origin and the camera comes from +y: keep
   that side clear.
2. Write `render/setlib/<name>.json` with use, look, surface, stage, lanes and spots (copy `north_pole.json`).
3. Check every catalogue model with `tools/model_preview.py` before using it, since many are broken.
4. Run `SET=<name> python bounce/run.py bounce/scenes/settest.py --sheet-only --out <tmp>` and look at the 6
   stills: full background, no camera inside props, no empty sky or void.
5. Keep it. It is now in the catalogue for every future video.

Saved sets: `north_pole` (Santa's Workshop, snow, tree, sleigh, reindeer).

## 0e. Characters

`python make_video.py cast` lists every character (picture: `assets/cast_lineup.jpg`). 33 come bundled, in real
catalogue clothing:
- **Kids:** red (Leo), mia, jax, nora, theo, zoe, ben, kai, lily, remy, tess, skye, rosa, milo, ivy, dex.
- **Adults:** mom, dad, dad_rain, teacher, principal, lunchlady, mayor, grandma, doctor, doctor_suit, fogg, gary,
  pizza_guy.
- **Christmas:** santa, mrsclaus, and the elves pip and holly.

To add a character: `python new_character.py` (see CHARACTERS.md).

## 1. Script

Use the `roblox-story-scripts` skill. In the script's beat table, name the **place** of every beat. The place
decides the set (section 3).

## 2. Voice and timings

```
python make_video.py voice <name> --target <seconds>
```

This makes `audio/vo_raw.*` (if there is none yet), tightens pauses, speeds the voice to the target length and force-aligns every word into `timings.json`.

## 3. Staging: `plan.json` (automatic) or a hand-written `story.py`

The normal path is `plan.json`: per beat, give the line, the set, the marks and the actions. `bounce/tools/plan_story.py` turns it into segments, with automatic shots, extras, a bus and sound. Its docstring is the format reference. Hand-write `story.py` only for something the verbs can't do.

### Segments on sets

`SEGMENTS = [(name, t0, t1, set_name, builder), ...]`. Each segment is one place and one beat group (0.9-8 s),
built fresh: actors, moves, shots and extras. Times in builders are absolute video seconds; `L(t)` makes them local.

### Sets (render/sets.py + render/sets_school.py; metadata in core/setinfo.py)

| set | use it for | surface | ambience |
|---|---|---|---|
| `school_hall` | inside school, lockers, between classes, running, fire drill | tile | hallway murmur |
| `school_hall_night` | same hallway after hours (lights off, moonlight, exit signs) | tile | hallway murmur |
| `cafeteria` | lunch, lunch lady, food | tile | hallway murmur |
| `school_front` | walking to school, sidewalk, bus, outside the school, street | concrete | street |
| `driveway` | home: house, front yard, driveway, mornings, family | concrete/grass | suburb |
| `bedroom` | at home inside, mirror, getting ready, alone | wood/carpet | house |
| `park` | park, playground, weekend | grass/path | park |
| `baseplate` / `baseplate_night` | abstract Roblox world, rule explainers | grass | park / night |

- Coordinates are in studs. Actors stay near the origin, inside `setinfo.get(set)["stage"]`. The default camera sits
  on the +y side.
- In `school_front` the road and the school are behind the actors (−y). In `school_hall` the hallway runs along x,
  with lockers at y = ±7.7.
- Indoor sets cut away any wall the camera is behind, so every shot angle works inside.

### Background life (moves/crowd.py)

```python
life(S, walkers=4, groups=2, seed=11, keep_out=(x0, y0, x1, y1))   # helper in story.py
crowd.walkers(S, 0, S.duration, n=8, gait="scurry", speed=7.0)     # fire drill
```

- Walkers use the set's lanes. Front-lane walkers start away from the action and walk away from it, so they never
  block the hero.
- Groups idle at the set's spots: they breathe, look around and gesture.
- Use a different seed per segment.

### Prop library (real props, 2026-11-19)

Never use a coloured box for an object the line names. Real props live in `render/proplib.py` (geometry: chunky,
bevelled, Roblox-style) and `core/propinfo.py` (sizes, which can be held, furniture surfaces per set).

- Place: `"props": [{"prop": "cookie_jar", "on": "dining_table", "x": 2}]` (sits on the table top) or
  `{"prop": "lamp_broken", "name": "lamp", "pos": [x, y, z], "yaw": 25}`. `name` is the word the line uses.
- Hold: `{"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}` puts it in the right hand
  with the classic Roblox tool hold (arm out front). `"arm": "down"` keeps the arm at the side.
- Frame it: a shot `"on": ["leo", "prop:controller"]` or `"on": "prop:night-lights"`. `check` fails a prop the line
  names that is never clearly in frame (PROP).
- Have: controller, mug, knife, soda, toothbrush, ticket, remote, cookie, pizza_slice, homework, tray (hand);
  lamp, lamp_broken, mud, cookie_jar, plates_broken, plate_stack, pizza_box, nest, night_light, homework_desk,
  console (TV + game), skateboard, bike, swing_set, bleachers, stairs (placed).
- Add one: a builder in proplib.py + a size line in propinfo.py, then check it with
  `HANDS=1 python bounce/run.py bounce/scenes/proptest.py --fps 24 --sheet-only` (hand items) or without HANDS (all).
- Keep props off walls by ~0.8 studs (the wall is thick) and above rugs (z 0.1).

### Using the set: actions (2026-11-19)

Characters use the furniture and do the thing the line says, instead of standing in a line-up:

| verb | plan.json | notes |
|---|---|---|
| sit | `{"do": "sit", "on": "chair3"}` | seats in `core/propinfo.py` SEATS: dining_room chair1-5 (behind the table), park bench1-4, school_front bench, bedroom bed (edge); `"floor"`; `"swing1"`/`"swing2"` on a swing_set prop in the beat (hands go up on the chains) |
| stand | `{"do": "stand"}` | gets up from sitting |
| lie / sleep | `{"do": "sleep", "on": "bed"}` or `{"do": "lie", "x", "y", "z", "yaw"}` | on the back; sleep adds the closed-eye `sleep` face and breathing |
| eat | `{"do": "eat", "item": "cookie", "until": "w9"}` | hand to mouth, repeated |
| ride | `{"do": "ride", "to": [x, y], "until": "w9"}` | pedals a library bike that follows him |
| give | `{"do": "give", "to": "mia", "item": "pizza_slice"}` | they turn to each other, the item changes hands |
| hold | `{"do": "hold", "item": "controller"}` | classic Roblox tool hold (see Prop library) |

- **Party popper (kids, 2026-12-22):** `{"who": "tali", "do": "hold", "item": "party_popper", "at": 0}` raises the
  right arm up and out to the holder's side (the prop's `hold_pose`), then `{"who": "tali", "do": "popper", "at": "w0"}`
  pops it: 220 small paper slips and 6 curled streamers come out of the cone in one stream (the cone's own loose paper
  leaves with them: it is almost empty afterwards) and flutter down for 6 s
  (`render/popfx.py`, effect kind `confetti`; seeded, a formula of time, no flash, no smoke) with a soft `ui_pop`
  sound. The friend acts it: a small gather 0.3 s before, arm up, recoil, the open-eyed laugh `pop_joy` (no blink
  while it shows; `"act": false` = effect only). The mouth and the aim are read from the held prop at the pop frame,
  so any friend at any height works. Options: `seed`, `n`, `streamers`, `speed`, `size`, `dur`, `joy` (seconds of
  `pop_joy`, 1.0); `"age": 1.2` in the next beat (same place, same seed, `"at": 0`) carries the falling paper over a
  cut. Frame it with room above and on the holder's right (the burst is about 10 studs high and wide).
  The paper flies up and to the holder's right: stand the holder so that side is free (kids_track `starter`). The word "pop" counts.
- **Sharing the big `umbrella` (kids, 2026-12-22):** `hold` with `"item": "umbrella"` raises the right arm (the
  prop's `hold_pose`). Friends who share it stand on its two `under_spots` in `core/propinfo.py`, (dx, dy) from the
  holder in the holder's own frame (+x = the holder's right, +y = in front): `(2.4, 0.7)` beside and
  `(0.6, 2.35)` in front; they are tight, so not closer and not further. All heads are inside the rim from
  straight above only for the tested combinations: tali holds + sori beside + nubi in front; duru holds + miso
  beside + somi in front ("One Umbrella" cast). somi never stands beside (ears and wool pass the rim); long ears
  (sori) stand beside. For any other combination shoot the straight-down test first (proptest `TOP=1`).
  **At most two whole faces per shot** (the third, usually the holder, is partly hidden; the CEO accepted that
  faces may be partly hidden): show all three with separate cuts. **sori never holds it** (the shaft touches the
  cheek); sori under it is fine. The engine does not place anyone: put them there in the plan. Shoot medium or
  wider. `umbrella_down` is not reviewed: do not use.

Also automatic now: everyone in a beat gets a small always-on drift (no statues between actions), and a held
reaction `pose` relaxes back to rest after ~1.6 s unless the next action comes first (`"keep": true` holds it,
`"hold": s` changes the time). New face: `sleep`. Test them with
`SET=dining_room|bedroom|park python bounce/run.py bounce/scenes/actiontest.py --fps 24 --sheet-only`.

### Moving props

`bus_pass(S, t_mid)` drives a school bus along the road behind the action, with its sound. Any converted Roblox
model can be a prop: `S.props.append(dict(kind="model", id=..., pos=..., yaw=..., path=[(t, x, y, yaw), ...]))`.
Preview models with `python bounce/tools/model_preview.py out.png <id> ...`; the catalogue is in
`assets/models/*/model.json`.

### Screen effects: snow and rain (효과제작팀, 2026-12-21)

Weather that fills the camera's view. One line in `plan.json`, per beat:

```json
{"text": "It is snowing!", "set": "kids_meadow", "fx": [{"type": "snow", "amount": "light"}]}
{"text": "Oh no, rain!",   "set": "kids_meadow", "fx": [{"type": "rain", "amount": "medium"}]}
```

- `type`: `snow` (big round soft flakes, slow sway) | `rain` (short soft pastel streaks + small ripple rings on
  the ground). `amount`: `light` (default) | `medium`. Kids rule: no lightning, no flashing, the picture is not
  darkened.
- Put the same `fx` on every beat of the rainy / snowy scene: the effect is a function of the video's own clock, so
  it carries on across beats and cuts without a jump. To set it for the whole video, put `"fx": [...]` once at the
  top of the plan (next to `"cast"`); a beat with `"fx": []` then has none (e.g. indoors).
- Start or stop inside a beat: `"at": "w3"`, `"until": "w9"` (word or seconds, like actions). It grows in and
  shrinks out over 0.6 s, never pops. To start in the middle of one beat and carry on into the next: `"at"` on the
  starting beat only, the same `fx` **without** `"at"` on the following beats. An `"at"` / `"until"` in the plan's
  top-level default applies to every beat separately (rarely what you want).
- Which amount: rain `light` is very faint at phone size: when the rain matters to the story use `medium`. On a
  white snow set the flakes are faint in front of the snow (they read against the sky): prefer `medium` there.
- `python make_video.py check <name>` lists wrong `fx` entries (`FX: ...`): not a list, unknown type / amount / key,
  `until` before `at`, the same effect twice. A wrong entry is left out of the picture until it is fixed.
- Not there yet (planned): rain does not stop under an umbrella; the ground rings lie flat at one height, so they
  hide under a `puddle` prop and do not follow hills (use `"ripples": false` on hilly sets).
- Other keys: `"ripples": false` (rain without rings, e.g. on snow), `"ground": 0.0` (height of the ground the
  rings lie on), `"seed": 7` (another pattern).
- Faces stay clear automatically: anything between the camera and a friend's head shrinks away near the head.
  Things only exist inside the picture, in 3 depth layers (near, middle, far).
- Cost on this CPU-only computer (540x960 preview, measured 2026-12-21): about +0.1 s per picture, 0-3 % (a picture
  takes 10-16 s). Numbers: `studio/reviews/asset-fx_snow-check.md` / `asset-fx_rain-check.md`.
- Sound is separate: add rain / wind sounds with `"sfx"` if the sound team has them. Wet ground or a grey sky is not
  part of the effect.
- Code: `core/fx.py` (plan side), `render/fxlib.py` (pictures), test scene `scenes/fxtest.py`.
  Check: `python tools/asset_check.py fx snow --render` (draws 12 pictures with and without, compares them: visible,
  not covering, faces clear, same brightness, render time).
- In a scene script: `import fx; fx.add(S, {"type": "snow"}, abs0=<start time in the video>)`.

### Sound in the story

Only the accents go in the story: `sfx(S, t, "sparkle" | "ding" | "boing" | "rise" | "thud" | "fire_alarm", gain, dur=None)`.

Footsteps, falls, landings, cloth, whooshes at place changes and ambience are automatic (`tools/foley.py`). They
come from the baked events (`step`, `impact`, `land`, `takeoff`, `flop`, `up`, `sit`), the surface under each
actor and the distance to the camera.

### Automatic protections (built in, nothing to write)

- **Cutaways:** inside rooms, any wall (with everything mounted on it) and the ceiling are hidden on frames where
  the camera is behind them. Floors and ceilings run past the walls, so wide shots never see the void.
- **Occluders:** free-standing props (tables, benches, lamps, bins, vending machines; `place(..., occ=True)`) are
  hidden on frames where they stand between the camera and the shot's subject.
- **Extras:** an extra within 5.5 studs of the lens, or inside the view, nearer than the subject and within
  10 studs, is hidden for those frames (`anim._hide_blocking_extras`). Foley skips hidden extras.
- **First frame:** a segment's first shot is clamped to t = 0, so frame 1 never shows the default camera.

### Staging lessons (from the "fall for you" video)

- Mirrors: EEVEE planar reflections did not work here. Do the film trick instead: a side shot as he walks up to
  the mirror, then the reverse shot from inside the mirror (camera behind the cut-away wall, he points at us).
- Counters and tables hide people behind them. Put the lunch lady in front of the serving line.
- A slide or a run toward a low camera fills the lens. Shoot slides from the side (az ~100).
- Moving vehicles: time a pass for shots whose camera is on the +y side; never during a high wide shot that
  hangs over the road.
- Pick props with `tools/model_preview.py`. Many catalogue "rooms" are closed boxes, so build interiors.

### v3 rules (review 2026-11-18): apply to every video

- **Roblox clothing:** actors render from `assets/avatars_classic/<name>` (real catalogue shirts/pants, built by
  `tools/classic_cast.py`) when it exists; painted outfits only as a fallback (`PAINTED=1` forces them).
  New cast members get classic clothing too.
- **Textured ground:** lawns, sidewalks and roads use `sets.grass_mat / concrete_mat / asphalt_mat` (CC0 ambientCG
  textures in `assets/textures`, tinted to Roblox greens and greys). Never flat noise for ground.
- **Collisions:** run `S.collisions()` on every segment before rendering and fix every pair it reports. Falls need
  their body length (~5 studs) clear in the fall direction. Side-by-side falls need about 5 studs between them.
  Someone helping a fallen person stands ~6 studs from the faller's start mark.
- **Vehicles:** use the procedural `school_bus()` (sets_school), not catalogue vehicle models (they render broken).
  Before using any other catalogue model, check it with `tools/model_preview.py`.
- **Signs:** keep window sills, trims and other boxes out of the area in front of text.
- **Dark scenes:** night looks must keep faces readable (hall_night: ambient 0.9, lights 0.4).
- **Kids films, from film 5 (CEO, 2027-01-01): real effects, clearly heard on a phone.** Nobody says a sound word (plop, boing, stomp,
  ting) in place of the sound. No word or phrase said three times in a row either ("Up, up, up"). Measured above 400 Hz against the voice: story-carrying effects about -3 to +2 dB, supporting ones
  -10 to -5. The old levels below left film 4's effects 7 to 23 dB under the voice, which nobody notices.
- **Sound balance:** effects calibrated to peak about 5 dB over the voice RMS. Footsteps are light (walk 0.14), the
  music bed is 21 dB under the voice, ambience 26-34 dB under. Effects support the voice and never compete with it.

### Plan features added for cold_turkey (2026-11-18)

- **Turkeys / creatures:** `"turkeys": [{"id", "at": [x, y, yaw] | actor, "walk": [["w4", x, y]], "speed",
  "pecks": ["w9"], "z", "trail": actor}]`. Verbs `turkey` (the person poofs into it) and `unturkey` (they pop back).
  `trail` glues the creature to an actor's path, which is how the hook's poof-mid-sprint works.
- **Spot shots:** `"on": {"x", "y", "yaw"}` frames a place or creature (an invisible stand-in). Spot shots are never
  "close".
- **Box props:** `"props": [{"pos", "size", "color"}]` (pizza box, mug, homework).
- **`loop` verb:** a repeated arm motion (sharpening, stirring).
- **Moving props hide per frame** whenever they would block the lens or the subject (`sets.MOVERS`), like extras.
- **Extras never wear a cast member's avatar.**
- **Saved sets now:** north_pole, dining_room (Thanksgiving table with the ham). The bedroom has a beanbag.

### Follower crowds (followers video, 2026-11-18)

`"followers": [{"leader": "jax", "n": 28, "cols": 4, "gap": 2.2, "back": 2.6, "row": 2.3, "gait": "walk"|"run",
"appear": "w13", "appear_step": 0.03, "leave": "w14", "leave_step": 0.07, "loop": "scrub", "loop_at": "w5"}]`.

- A block of extras stands behind the leader. They walk where he walks, pop in on a cue (`appear`), copy an action
  (`loop`), or turn around one by one and leave (`leave`).
- Keep n at 40 or fewer per beat (render time). A high wide shot sells "hundreds".
- Pigeons: a turkey with `"style": "pigeon", "scale": 0.35`.

### Translated versions (dubs)

1. Make `bounce/clips/<name>_<lang>/beats_<lang>.json`: a list with the translation of every plan.json beat, in the
   same order. Translate per beat. Keep it tight, because Spanish runs about 25 % longer when spoken.
2. Record the translated narration (same narrator) to `audio/vo_raw.mp3`, or let `make_video.py dub` make it.
3. Run `python bounce/tools/dub.py bounce/clips/<name> bounce/clips/<name>_<lang> --lang es --retime --target <s>`.
   This tightens pauses, applies a mild speed-up, times every word with faster-whisper, and re-stages the plan on
   the new words (every "wN" maps to the matching translated word).
4. Run `python make_video.py check` and then `final` on the new clip. Captions come out in the new language
   (Fredoka covers accents, and ¿ ¡ are stripped).

Without `--retime`, dub.py keeps the original frames and squeezes the dub into the original cuts. Only use that when
the translation runs within about 15 % of the original length.

### selfie_pound additions (2026-11-18)

- **No phasing (rule):** nothing may pop in or out mid-shot. Extras, occluding props and moving creatures that
  would block a shot are hidden for that WHOLE shot, so changes only happen on cuts (`fr["cut"]` in the bake,
  `sets.precompute_shot_hides`). Story-driven pop-ins (poofs, appear) still use a sparkle so they read as magic.
- **Line of sight:** every plan shot checks whether another cast member stands between the lens and the subject
  and rotates the angle (+-45, +-90, +-135 degrees) until it's clear. Facing pairs never show the back of a head.
- **Verbs:**
  - `sink` (`to` depth in studs, or `by`): heavy characters sink into the floor. A 4th value in `place` starts them
    already sunk.
  - `selfie` (arm up, flash, shutter; `sink` per snap).
  - `photo` (camera to the eye, flash; the `target` rises by `lift`).
- **Characters:** 26 in catalogue clothing. New this video: remy, tess, skye, rosa, milo, ivy, dex. Milo, ivy and dex
  also join the crowd pool. Reuse a few familiar faces per video, but give every new story its own leads.

### Hand props and belly (2026-11-18)

- `selfie` puts a phone in the right hand around the snap. `photo` does the same with a camera. Use
  `{"do": "hold", "item": "phone"|"camera", "at", "until"}` to keep one in hand for a whole beat.
  These come from the bake's `held` field and are built in blender_render.
- Belly: `sink` also sets a girth (sink depth / 2.6, so full at 2.6 studs), and the renderer widens a copy of the
  torso (same shirt texture) to match. It slims back down as the character rises. Limbs and head are untouched.

- **Holes (rule):** nobody may go into the floor invisibly. Anyone below floor level stands in a visible pit
  (a dark hole and cracked chunks around the rim). It follows them and grows with depth.

### Cooties kit: bugs, flying, new verbs, sets (2026-11-19)

Built for the "cooties" video; reusable for any creature or transformation premise.

- **Bug stages on a person** (rendered on their own body): `{"who": "lily", "do": "bug", "to": 1|2|3, "dur"}`.
  0-1: green spots climb from the left arm over the torso and legs to the head (over `dur`, default 0.9 s);
  2: antennae pop out; 3: buzzing wings. `{"do": "cure"}` clears everything at once (sparkle) and lands a flyer.
  Start a beat already infected with `"bugs": {"lily": 2}`.
- **Flying:** `{"do": "fly", "h": 5}` hovers at that height with a buzz bob; `{"do": "land"}`. Start a beat in
  the air with `"flying": {"fogg": 5}`. Pair with bug stage 3 for wings.
- **Bug creatures** (`render/creatures.py`), through the turkey system (`"turkeys": [...]` + `turkey`/`unturkey`
  verbs to poof a person into one and back): styles `beetle` (`"beetle:#ef4444"` = wearing a cap in that colour),
  `ladybug` (`"ladybug:sash"` = the mayor), `firefly` (glowing tail, flapping wings; use `"z"` or `"hover"`),
  `cootie` (small bug; scale 0.3-0.5 for swarms), `queen` (the Cootie Queen, scale 3.5-4.5). Extra keys:
  `"z_keys": [["w3", -14], ["w5", 0]]` (rise out of the ground / dive), `"scale_keys": [["w9", 1], ["w11", 0.2]]`
  (shrink / grow), `"hover": 0.3` (bob). Wings flap automatically.
- **New verbs:** `hug` (`"to"`), `high_five` (`"to"`, slap + sparkle), `draw` (`"on"` a person, marker in hand,
  small circles; pair with `cure` on the target), `scoop` (`"target"`: lifts a person into his arms).
- **New props:** marker, pool_noodle, oven_mitt, mailbag (hand); microphone, soccer_ball, cereal_bowl, wedding_arch,
  rocking_chair, shelf_photo, sandbox, slide, jungle_gym, exam_bed, medical_cabinet (placed).
- **New sets:** `playground` (night by default; sandbox at (0, -10) right behind the stage, slide, jungle gym,
  swings, fence, lamps; `"look": "day"` for daytime) and `doctor_office` (exam bed, cabinet, eye and height charts).
- **New cast:** grandma, doctor, fogg (Mr. Fogg the mailman).
- **Checks:** `picture_words.json` knows spots, antennae, wings, beetle, ladybug, firefly, bug/cooties, queen,
  marker, draw, high-five, fly, sandbox, doctor, wedding, noodles, mitts, tv, announcements, soccer, breakfast.
- **Tests:** `python bounce/run.py bounce/scenes/bugtest.py --fps 24 --sheet-only` (stages + every bug);
  `ONLY=marker,sandbox python bounce/run.py bounce/scenes/proptest.py --fps 24 --sheet-only` (any props).

### Maze kit: maze sets, the Gatekeeper, moving walls (2026-11-20)

Built for "the maze". Shared pieces live in `render/maze_kit.py` (36-stud block-stone
walls with ivy, a real random grid maze, lanterns, moon fills, houses, the tiny door wall).
- **Sets** (all saved in `render/setlib/`):
  - `maze_gate`: the town plaza at the great gate. Start line at y -6. Looks day, `dusk`, night.
  - `maze_hall`: a long hall along y, 20 wide, with corners at left y -36..-24 and right y 20..32. Night by default.
    The side walls are cutaways.
  - `maze_deadend`: the hall stops at the outer wall, which holds the tiny door and a NO RUNNING plaque.
  - `maze_exit`: outside the wall at sunrise (dusk look), with a pizza shop. Its open window at x 11..17 shows a
    person standing at (14, -3.6).
  - `maze_aerial`: the town ringed by the maze.
  - `map_room`: desk (`"on": "desk"`), seat `chair`, map stacks.
- **New look** `dusk`: an orange-pink sky and a low warm sun (LOOKS in sets.py). Any look can now set `sky` and
  `clouds` colour stops.
- **The Gatekeeper**: creature style `gatekeeper[:reach|:wide][:red]` in a beat's `turkeys`.
  - Use scale 3.2, which makes it about 23 studs tall and fits a 20-wide hall. At scale 4 its arms vanish into the
    walls.
  - To change pose or eye colour, swap variants with show/hide.
  - `walk` moves it; `pecks` makes it lean down (the sniff).
  - Frame it with spot shots (`"on": {"x", "y"}`) or on the kid with the giant behind. Never use `wide` on the
    giant box from the side: the camera ends up inside a wall.
- **Props**:
  - `maze_door`: a gate leaf. It slides from x ±10.6 to ±3.7 at y -15.5.
  - `maze_slab`: a moving wall segment.
  - `door_leaf`: hinged at its x 0 edge. Swing it with a path yaw of -100.
  - The rest: `statue_broken`, `puddle`, `fallen_slab`, `map_paper` (hand), `map_stack`, `map_pile`,
    `pizza_box_open` (hand), `finish_ribbon`.
  - Every prop takes a `path` of `[t, x, y, yaw, z, pitch]`. Use it for throws, slides and swings.
  - Balls (`soccer_ball`): `pos` z and path z are the height of the BOTTOM of the ball (0 = touching the ground;
    in the air z is the gap under it). Add `"roll": true` to the prop and it turns by the distance its path
    travels, about its centre (one turn per 2 pi r, r = propinfo `roll_r`); yaw and pitch in the keys are then
    not used. Do not add the radius to z and do not write the pitch by hand.
- **Verb** `rock_race`: `{"to": [x, y], "dur": 3}`. The person sits in a rocking chair that rocks itself along.
- **Aerial**: add a beat `"frames": [{"name": "maze_ring", "pos": [0, 0, 0], "size": [470, 470, 36]}]`. It is an
  invisible framing box. Shoot it with `{"on": "prop:maze_ring", "size": "wide", "height": "top"}`.
- **Cast**: `gary` (long grey beard) and `pizza_guy` (red cap, beard).
- **Test**: `python bounce/run.py bounce/scenes/gktest.py ...` renders the Gatekeeper.

## 4. Render

```
python bounce/tools/story_render.py bounce/clips/<name> --res 540x960 --samples 8 --jobs 4         # preview
python bounce/tools/story_render.py bounce/clips/<name> --res 1080x1920 --samples 32 --quality final --jobs 3
python bounce/tools/story_render.py bounce/clips/<name> --only-post        # re-grade / re-caption / re-mix only
```

Steps, in order:

1. Render the segments in parallel.
2. Join them.
3. Apply the vivid grade.
4. Generate foley and ambience.
5. Add one-word captions.
6. Mix: voice, music (`MUSIC_DB`), effects, ambience; -14 LUFS.
7. Write `out.mp4` and contact sheets.

The raw segment frames stay in `segs/` without grading or captions, so the look and the captions can change without
re-rendering.

## 5. Check before delivering

**The picture shows what the line says (rule 2026-11-19).** Every object, place and action a line names is on
screen in that line's shots, used the way the line says: the controller is in his hand, he is on the swing, the bike
goes down the stairs. A stand-in (a coloured box, the wrong place, a generic fall, someone standing with arms out)
does not count. Crowd sizes are the exception: "three thousand" only needs to look like a lot. Background:
the review of earlier videos.

`python make_video.py check <name>` now enforces it, together with the camera and collision problems from that review:

| tag | what it means | fix |
|---|---|---|
| PICTURE | the line names a word from `core/picture_words.json` and the beat stages none of its evidence | stage it (set, named prop, `hold` item, verb, face, creature); if it can't be built, rewrite the line BEFORE voicing. A beat may waive a word with `"not_shown": {"word": "why"}` (e.g. "the remote went missing"); every waiver is printed for the user |
| BACK | the subject's face is turned more than 80 deg from the lens | turn the subject toward the camera or move the camera (`waz` in front of the face) |
| BLOCK | a cast member or a box prop is between the lens and a subject | move the camera or the blocker |
| INSIDE | the camera is inside a body or prop | move the camera |
| EDGE / TINY | head out of frame or at the edge / subject under 12 % of the frame height | tighter size, recentre |
| CLIP | extras, crowd members or creatures pass through someone | spread the crowd (`gap`, `row`), move the creature |

Name props in `plan.json` (`"name": "lamp"`) so the check can see them; a named plain box is reported as a
placeholder. `preview` also runs `tools/frame_qc.py`, which flags frames that are almost one flat colour (the camera
inside a wall or counter). Then:

- Look at the contact sheets (`sheet_*.jpg`). Check that every shot shows the place the line names, that extras
  never block the hero, that no camera sits inside a wall or prop, and that the bus and other moving props read.
- Check `sfx.json` and `amb.json` exist. Run `ffprobe` on `out.mp4` and confirm 1080x1920, 24 fps, the right
  duration and an audio stream.
- You cannot hear the audio: say so, and list what was placed.

## 6. Assets added for this pipeline

| path | what |
|---|---|
| `assets/sfx/` | 141 sounds: CC0 Kenney packs and BigSoundBank. See `LICENSES.md`; rebuild with `tools/build_sfx_lib.py`. |
| `assets/fonts/Fredoka-var.ttf` | Caption font (OFL, Google Fonts). |
| `bounce/clips/<name>/audio/music.(wav|mp3)` | Optional. Your own instrumental. Without one, a soft synth bed is made automatically. |

## 7. Translated versions (dubs)

A dub reuses the finished clip's staging and its music (never regenerate the music). Make `bounce/clips/<name>_es/`
with `beats_es.json`: `{"source": "<name>", "lang": "es", "signs": {"3 DAYS": "3 DÍAS"}, "beats": [one translated line
per source beat]}`. Put the same narrator's translated voice at `audio/vo_raw.mp3` (or pick a voice that speaks that language in
settings.json, e.g. edge `es-MX-JorgeNeural`; dubs also need `pip install faster-whisper`), then:

    python make_video.py dub <name>_es      # tidy voice, align words (faster-whisper), stretch the staging per beat
    python make_video.py check <name>_es    # stretched beats can break the 3 s shot limit or end a hug early: fix in
    python make_video.py final <name>_es    # <name>_es/plan.json (a copy; the source stays as it was)

Captions come from `captions.json` (the spoken language); `timings.json` keeps the source words so every `wN` still
lands in its beat. Spanish runs ~15 % longer than English: expect the 1.25x speed cap.

## 8. Kids-animation style (2026-12-18)

A second style for original preschool (3-6) animal-friend stories. Same pipeline (voice, plan.json, checks, render).

- **Cast** (`python tools/kids_cast.py` rebuilds them): `bibi` pink bunny, `toto` bear cub, `sunny` chick (beak on the
  face), `moss` turtle with a shell. Round bodies, big heads, their own drawn faces in `<avatar>/faces/` for every
  expression (the renderer prefers an avatar's own faces). Never mix them with Roblox characters in one video.
- **Set** `kids_meadow` (look `kids`: pastel sky, warm soft light, low contrast): cream clearing at the origin, a
  winding path to a red-capped mushroom house (-9, -26), lollipop trees, bushes, hills, flowers. No extras: use
  `"life": [0, 0]` (the crowd pool is Roblox kids).
- **Meadow upgrade (2026-12-22):** same spots (clearing, path, house (-9, -26), the 13 trees). Added: grass tufts,
  flower groups, pebbles, clustered tree crowns with apples / blossoms, a garden fence, door steps, a chimney,
  three layers of hills on every side and modelled clouds. Nothing stands in the play zone (the clearing and the
  strip |x| < 9.5, y -14.5 to 26); around it only low plants (0.6 studs). The house is 0.9 of its old size, but a
  camera az of -5 to -35 on a friend at the origin still puts its cap behind the head: keep avoiding it.
- **Set motion:** the meadow moves by itself (grass, flowers and trees sway, clouds drift, two butterflies, chimney
  smoke), as a pure function of the video's clock (`abs0` in the bake = the beat's start), so cuts and separately
  rendered beats match. Off: `"set_motion": false` in plan.json (whole plan or one beat), or `SET_MOTION=0` in the
  environment. Other sets are not affected (a set opts in by appending to `sets.SET_UPDATERS`).
- **Look `kids_golden` (2026-12-22, opt-in):** late-afternoon light for outdoor kids sets. Turn it on with
  `"look": "kids_golden"` at the top of plan.json (whole video) or on one beat (a beat's own `"look"` wins).
  Without it nothing changes. It gives:
  - a low warm sun from behind-left with long soft shadows, sky-blue shade, a warmer sky on the sun's side;
  - a thin warm rim on heads, ears and shoulders and a soft fill from the camera side. Both follow the camera
    and light the friends only, so faces stay bright from every side and the ground keeps the sun's shadows;
  - distance air: warm haze from about 40 studs that turns pale blue far away;
  - a few slow drifting seeds and petals, the same air across cuts and beats (video clock); they stay off faces;
  - soft blurred grass and flowers at the bottom corners of medium and close shots (framed height under 16
    studs, not on wides or high shots); on a travelling shot more of them sweep past the lens.
  Values: `LOOKS["kids_golden"]` in `render/sets.py`; the extras are in `render/looklib.py` (any look may use the
  keys `cam_rim`, `cam_fill`, `air`, `fg_plants`, `sun_glow`, haze `far`, sun `filter`). `"set_motion": false`
  also freezes the air. Test: `LOOK=kids_golden python bounce/run.py bounce/scenes/looktest.py --sheet-only`
  (`CLIP=1` for a 3 s clip). Pictures, score and cost: `studio/reviews/look-kids_golden.md`.
- **Look `toon3d` = the studio's standard look (CEO chose "look B", 2026-12-23).** Cartoon-like 3D: clear strong
  colours, soft-toy surfaces (a broad dull highlight, a faint fur / knit grain, no clear coat), bigger heads (x1.07),
  dark irises with two crisp highlights, thicker brows, stronger face shapes, a calmer paler set so the friends stand
  out, a front key sun with soft contact shadows, no drifting air and no lens plants.
  - **One setting:** `NEW_PLAN_KIDS_LOOK = "toon3d"` in `tools/plan_story.py`. `make_video.py new` writes it into
    the new plan.json as `"kids_look"`; it applies to every beat on a `kids_*` set that names no `"look"`.
    A plan without `"kids_look"` (every plan made before) renders exactly as it did; `"look"` on the plan or on a
    beat still wins (`"look": "kids_golden"` = the old look A, `"look": "toon3d"` turns B on in an old plan).
  - Values: `LOOKS["toon3d"]` in `render/sets.py`; the work is done by `render/toonlib.py` after the scene is built
    (materials, eyes, brows, head size, face exaggeration, set colours), so the jointed run, squash, blinking and
    the ear / tail bones are untouched. Per-friend numbers: `assets/avatars_classic/<name>/toon.json`.
    `TOON_OPTS='{"friend_sat": 1.1}'` overrides numbers for a test.
  - Cost per frame on this 4-core CPU (EEVEE, 8 samples at 540x960, 16 samples + final quality at 720x1280):
    540x960: B 13.4 s, A (`kids_golden`) 18.1 s. 720x1280: B 30.4 s, A 34.0 s. (Three frames of
    `scenes/lookcompare.py`, four friends in the meadow, measured 2026-12-23 between saved frames.) B is not slower.
  - Test: `LOOK=toon3d python bounce/run.py bounce/scenes/lookcompare.py --sheet-only --frames 25-27`.
    Proof pictures and clip: `studio/reviews/looks/standard/`. `toon2d` (flat picture-book look C) stays in the
    code as an experiment only: not finished, do not use it for a video.
- **mellow (2026-12-23):** new capybara head (flat crown, deep square muzzle, wide-set nostrils on its top front
  edge, eyes at about 62 % of the head height and facing forward, small ears on the back top corners, flower beside
  the ear, closed sleeve side). Design: `tools/kids_3d_toon.py` (`mellow2`); rebuild with
  `KIDS3D_EXTRA=kids_3d_toon blender -b --python tools/kids_3d.py -- mellow`. The approved earlier one is kept in
  `studio/archive/backup/mellow_high_eyes/`. It is used in every look, old plans included.
- **Soft landings:** kids avatars never get a pit or hole (2026-12-20: a floor sit drops the root about a stud,
  which used to draw a green hole). Dust puffs stay (they are soft).
- **Already lying:** `{"do": "sleep", "x", "y", "z", "yaw", "dur": 0.01}` starts a beat lying down (no lie-down
  motion replayed when a sleeper continues into the next beat).
- **Pace:** slower than the Roblox shorts: about 2.5 words per second, shots up to 3 s, one simple idea (sharing,
  colours, counting, feelings) per story, a warm ending. Upload as "made for kids".

### Action: break (2026-12-18)

`{"who": "toto", "do": "break", "item": "big_cookie", "into": "cookie_pieces", "at": "w4"}`: both hands come
together in front 0.55 s before `at`, snap apart at `at` (pop sound + sparkle), and the held `item` becomes `into`.
Give the actor a `hold` of `item` earlier in the beat. Hand items made for it: `big_cookie` (held up, facing the
camera), `cookie_pieces` (four quarters), `cookie_piece` (one quarter: use it for `give` / `eat` afterwards).
The picture check counts `break` for the words broke/break/pieces. Short (kids) arms keep hand items at the fist.
For kids shots of hands, use `"height": "shoulder"`: at "chest" the camera sits below a kid's shoulder and looks up.

### Set kids_track (2026-12-22)

Pastel sports field with a four-lane oval track (`render/setlib/kids_track.py`, places in its json). The origin is
the middle of the start line and the friends run toward +y: lanes x = -8.25, -2.75, 2.75, 8.25 (5.5 wide), start
y 0 (stand at y -1.7), chequered finish y 64 (put `finish_gate_track` there, size 1, yaw 0: ONE gate for the whole track, posts on the grass at x = +-13.6 (inside edge 13.0), banner 8.9 .. 11.0 up, tape and ground line across all four lanes; or only `finish_ribbon_long`, a tape on short posts at x = +-12, when the balloon arch is the gate. NEVER `finish_ribbon_low` on the track: it is 8.4 wide and its posts stand in the lanes), balloon arch y 68. The starter stands
at `starter` (14.5, 1.5, yaw 0 .. 25: the popper arm points away from the lanes). Side props (`puddle_kids`, never the dark `puddle`; `swing_set_kids` with yaw 90; `sandbox`) go on `side_west_1..3` or
`side_in_1..3`. Cameras: anywhere in x -23.5 .. 31 (nothing taller than 0.5 except the slim marker flags at
x +-13.3, listed with everything else a tracking shot passes under `pass_by_things`; put `"pass_by": true` on such a shot); in front of the runners the
straight is clear from y -8 to 110. Whole oval: aim at (25, 32) from about 150 up. Grass, flags, balloons and
trees sway and clouds drift with the video's clock (`"set_motion": false` switches it off).

### Kids cast 2 (2026-12-20)
New original friends built by `python tools/kids_cast2.py`: **moko** (mint baby dinosaur), **lolo** (pink axolotl),
**mellow** (caramel capybara), **nubi** (cream puppy). Same skeleton and verbs as cast 1 (bibi, toto, sunny, moss),
which stays for the videos that already use it. Report and pictures: `studio/reviews/character-cast2.md`.

### Kids cast 3: approved (2026-12-20)

- The CEO approved cast 3: moko, lolo (variant B: small dark bead eyes), mellow and nubi. They are sculpted single-surface
  characters with a rig, 3D eyes, mouth shape keys and outfits (`style: kids3d`).
- Rebuild them with `/opt/blender/blender-gl -b --python tools/kids_3d.py -- [names]`, which takes about 20 s each.
- They are the default kids cast. Cast 1 (bibi, toto, sunny, moss) stays only for the One Cookie archive.
- Render cost is about 1.2x cast 1 per frame.
- Known limits: no fingers, fur is a shader, no cloth folds, and mellow's front view is weaker than his side views.

### Kids cast 4 + cast 5: approved (2026-12-21)

- The CEO approved 11 more friends (same `style: kids3d`, same rig, verbs and faces as cast 3). Built by the same
  command (`tools/kids_3d.py` loads `tools/kids_3d_cast4.py` and `tools/kids_3d_cast5.py`).
  tali (giraffe, teal polka-dot dress), miso (tuxedo cat, yellow jacket), pipo (chick, coral romper), tori (hedgehog,
  mint shirt + apron), bomi (blue elephant, striped tee), tavi (fox, navy hoodie), wobi (purple owl, apricot knit vest),
  pado (frog, sky-blue top), somi (sheep, lilac cape), duru (turtle, raspberry vest, honey shell), sori (white rabbit).
- Archived: hodu (koala; rebuild only with `KIDS3D_ARCHIVED=1`). Never put it in a video.
- Casting (STUDIO.md): not fixed at four; a lead, supporting friends and background friends; 2-3 big per scene.
- Keep apart in one shot when you can: duru / pado / moko (all green); duru / tori (both raspberry pink).
- Notes: wobi not in front of the purple trees; duru's arms may brush the shell rim when running (check by eye);
  never give duru a red cap/scarf or eye mask, or pado red-white stripes (copyright review).
- Reports: `studio/reviews/character-cast4.md`, `character-cast5.md`, `character-review-cast4-cast5.md`,
  `copyright-cast4-cast5.md`.

### The green hill: `kids_hill` and `kids_hill_sea` (2026-12-24)

One hill in the meadow's world, for stories that need a real slope. The ground is not flat: read every height from
`bounce/core/hillmap.py` (pure python, no Blender): `hillmap.ground_z(x, y)` is exactly the drawn grass.

- **Where things are** (studs; +x is screen left for the default camera): the flat foot round the origin with the
  big tree at (-9, -10); the long slope from (12, 0) up to (96, 0, z 22.1), 84 long, 15 degrees; the sandy ridge
  path from (96, 0) to (162, -12, z 27.2) with flowers on both sides; the round hilltop at (180, -14, z 31.3); the
  mushroom house at (56, -64). Named spots: `hillmap.places()` (also json `"places"`).
- **Walking lines:** `hillmap.line_xy("slope", t)` (top to foot), `"ridge"` (slope top to below the summit),
  `"spine"` (foot to summit), t from 0 to 1, each returns (x, y, z). `hillmap.slope_deg(x, y)` gives the steepness
  and the downhill direction (for tipping a rolling prop).
- **Standing and walking on it:** put a friend's floor at `ground_z` of where it stands (the `climb` verb, `"to": z`). A
  walk with `climb` goes to the end height in a straight line: fine on the slope's straight middle and on the
  ridge, wrong on the curved foot and near the top (the feet sink or float by up to about a stud). There, cut
  the walk into shorter `climb` steps. Or let the engine do it:
- **`"ground": "hill"`** (beat or whole plan, set `kids_hill`; moves/hillplay.py): every friend stands, walks and runs on
  the real grass each frame, both feet solved onto the slope, effects (`puff`, hop dust) start on the grass, and the z
  of a point target counts from the grass. The run itself is unchanged. Not used = nothing changes. Run down or up the
  slope; long walks straight across it still slide a little. Rolling props: key every frame from `hillmap.wheel_pos`,
  `"roll": "slope"`. Verbs `curve`, `puff`, `soft`, `flow_in`: moves/sledplay.py. `pose` takes `"dur"` (travel time).
  `{"do": "hop", "soft": true, "arms": 34, "height": 0.5}` = the small hop for this style, no arm turns more than 25
  degrees in a frame (`"arms": null` leaves the arms to a `pose`). `{"do": "set", "at": 0, "ch": {"rarm.swing": 70}}` = the
  pose is there on the first frame of the cut, without travel (list it after `sit`). A rolling prop takes `"roll0"`:
  degrees already rolled at its first key. Friends sitting on the hill get their seat on the grass and a shadow under it.
- **Kept free:** nothing stands within 7 studs of the spine or on the foot; only low grass and flowers out to 16.
- **Sea:** `"set": "kids_hill_sea"` is the same hill with a strip of sea on the -y side (seen from the ridge and
  the top). A film that shows the sea uses that set name in every beat: the far blue hills differ there.

### Sled: sitting on a moving prop, pulling it, walking up a hill (2026-12-22)

Three opt-in plan features, made for the `sled` prop on `kids_snow_hill`. A plan that does not use them builds
exactly as before.

- **Props.** `sled`: a wooden toboggan 10 studs long for three friends in a row, rope hanging at the front.
  `sled_pull`: the same sled with the rope pulled out ahead. Same origin, so swap them with `show` / `hide`.
  `snowman`: a two-ball snowman, 4.45 tall; `"scale": 0.8` makes a smaller second one.
- **Sit on a prop seat, and ride.** A prop whose `propinfo` entry has `seats` takes sitters:
  `{"who": "pipo", "do": "sit", "on": "sled1"}`. Seat 1 is the front, then 2, then 3. The name before the number is
  the prop's library name or its plan `name`. The sitter then follows the prop's `path` exactly (place, height,
  facing), so friends slide down with the sled. `"seated": true` starts already sitting, with no sit-down motion:
  use it when a beat opens mid-ride. Sitters stay upright while the sled tips with the hill.
  - Seat order by muzzle: gap 2.7 behind seat 1 and 3.3 behind seat 2. The friend with the longest muzzle (tavi)
    sits in seat 3 or seat 1, never seat 2. Three heads touch: add
    `"contacts": [["pipo", "miso", 0, "end"], ["miso", "tavi", 0, "end"]]` so `check` knows it is meant.
  - Cameras: straight from the front the first head hides the others. Use `az` 25 to 45, or `"height": "high"`.
- **Empty sled sliding.** Just the prop with a `path` and nobody sitting.
- **The sled run on `kids_snow_hill`.** Yaw 21.8 all the way (top to foot to `sled_end` is one straight line).
  Path keys `[t, x, y, yaw, z, pitch]` for a sled going down (nose down = negative pitch):

  | where | x | y | z | pitch |
  |---|---|---|---|---|
  | near the top | 18.95 | -30.38 | 5.26 | -16.1 |
  | | 17.9 | -27.75 | 4.38 | -19.0 |
  | middle | 16.85 | -25.12 | 3.39 | -20.2 |
  | | 15.8 | -22.5 | 2.37 | -20.0 |
  | | 14.75 | -19.88 | 1.41 | -18.2 |
  | | 13.7 | -17.25 | 0.64 | -13.5 |
  | foot | 12.65 | -14.62 | 0.23 | -4.1 |
  | flat | 11.6 | -12.0 | 0.05 | 0 |
  | `sled_end` | 8.0 | -3.0 | 0.05 | 0 |

  The sled is 10 long and the run about 19, and the hill top is a round dome: the sled does not lie flat on the
  very top (`sled_top`). Start it at "near the top".
- **Pull the sled.** `{"prop": "sled_pull", "pos": [...], "yaw": -90, "tow": "tavi"}`: the sled follows that
  walker, keeping the distance it has when the beat starts. Stand the pullers on `propinfo` `pull_spots` (x, y in
  the sled's own frame, hand): two share the first rope knot, one leads at the second. Give each a `walk` and,
  0.1 s after the walk starts, `{"do": "pose", "pose": {"rarm.raise": 22}, "keep": true}` (`larm` for a left-hand
  spot), which puts the fist on the knot. Add a `contacts` pair for the two who share a knot.
- **Walk up a hill.** `{"who": "tavi", "do": "climb", "to": 4.8}` before a `walk` in the same beat: the floor under
  that friend rises to 4.8 along the walk. `"dur": 0` sets the height at once (a beat that starts on the hill);
  `"dur": 2` changes it in 2 s. A towed prop rises with its walker; give it `"pitch": 18` to tip the nose up.
  Heights come from the table above (the snow is 7 % lower 1.6 studs to the side of the run's middle).
- **Stand on a stone.** `{"who": "pipo", "do": "climb", "on": "stones3", "dur": 0.25}` with the hop or walk onto
  stone 3 of the prop called `stones` (or `stepping_stones`): the height is read from `propinfo` `spots` (0.4 x the
  prop's scale), so the feet stand on the top. `{"do": "climb", "to": 0, "dur": 0.25}` when stepping off. The x, y
  of each stone are the same `spots` (prop frame).
- **Limits.** A sitter on a towed sled does not follow it (seats follow `path` only). `climb` does not know the
  ground: the plan gives the heights (or a prop spot, above).
- **Sled motion fixes (2026-12-22, after the review).**
  - Smooth start and stop on a `path`: `"smooth": true` on the prop. Every channel becomes a smooth curve through
    the keys (no overshoot), one key per frame; the sled starts from rest at the first key and eases to a stop on
    the last one. `"from": "moving"` / `"through": true` keep it moving at the first / last key (a beat that cuts in
    or out mid-slide). The sitters and the drawn sled read the same curve, so nobody leaves the seat. The keys still
    set the speed: space them evenly for a steady slide and give the last piece about twice the time for its
    distance, e.g. `[1.5, 11.6, -12.0, 21.8, 0.05, 0], [2.375, 10.25, -8.62, 21.8, 0.05, 0]` stops in 0.9 s.
    Use key times that are whole frames (multiples of 1/24 s). Without `"smooth"` a path is linear, as before.
  - Pulling speed: `"speed": 3.5` (studs/s) on a `walk` makes it a smooth walk at that speed (also in a plan
    without `"motion": "smooth"`); pulling is 3-4, a normal walk 4.5. `"lean": 9` leans the body into the pull.
    The old walk without `speed` is about 12 studs/s.
  - Fist on the rope: `{"who": "tavi", "do": "grab", "z": 1.19, "hand": "r", "at": 0.05}` instead of the `pose`
    line: the arm goes out until the fist is at the knot height (for any friend size) and the smooth walk no longer
    swings that arm (`"until"` lets go).
  - `tow` now follows its walker on every frame (24 a second; it was 12 and looked stepped).
  - Seat 3 is 0.15 further back (y -3.55), so the last friend's nose is clear of the head in front.
  - Not done here: the snow hill and the sled's path table (they follow with the new slope).

### Kids motion kit: smooth running, swinging, jumps, open-eyed joy, camera moves (2026-12-22)

All of this is opt-in. A plan that does not use these keys renders exactly as before.
Test clips: `studio/reviews/motion/`. Report: `studio/reviews/rnd-motion-kids.md`.

**Open-eyed faces** (kids3d friends): `joy_open` = big laugh with open eyes, `grin_open` = toothy grin with open eyes.
`joy`, `grin` and `blushing` shut the eyes: use them for a laugh of under a second, 2-3 times an episode. Blinks
still happen on the open faces.
`{"who": "nubi", "do": "face", "face": "joy_open", "at": 0}`

**Smooth walking and running** (`bounce/moves/flow.py`). Turn it on for the whole plan with `"motion": "smooth"` at
the top of plan.json (or in one beat, or `"smooth": true` on one verb). Then:

- All `walk` / `run` / `scurry` verbs of one friend in a beat become ONE trip: one speed curve, one stride, rounded
  corners, no stop between them. A later verb's `at` is met by going a little faster or slower (0.6-1.5 x). A real
  pause (the next verb starts more than 0.45 s after arrival) still stops and starts again.
- `"from": "moving"` on the first verb: the beat starts at full speed in mid-stride (use it after a cut).
- `"through": true` on the last verb: no slow-down; the friend runs on past `to` until the beat ends (use it
  before a cut). `to` only gives the direction then. The stride carries across the cut for the same friend.
- `"pace": 0.6` (x the normal speed) or `"speed": 12` (studs/s). Normal for the kids friends (elbows and knees,
  see "Joints and the planted-foot run" below): run 6.0, walk 1.9, scurry 4.2. Old rigid bodies: run 18, walk 4.5,
  scurry 11. Short legs cover little ground: show speed with a tracking camera and a moving background, not with
  more studs per second.
- Friends differ by themselves (stride phase, cadence, bounce, arm reach and height), so they never run in step.
- Arms, legs, lean, head and a small squash are continuous curves; a foot on the ground moves back exactly with
  the ground. An arm that waves, points or holds something keeps out of the arm swing.

```
{"who": "nubi", "do": "run", "to": [3, 44], "at": 0, "from": "moving", "through": true}
{"who": "mellow", "do": "walk", "to": [0, 6], "at": "w1", "pace": 0.6}
```

**Ready and burst start.** `ready` = crouch at the start line (leaning in, one arm forward, a small squash) until
the friend's next smooth run, which then starts with a burst (fast pick-up, deep lean, dust).
`{"who": "nubi", "do": "ready", "at": 0.05}` then `{"who": "nubi", "do": "run", "to": [4, 30], "at": "w2", "through": true}`

**Leap (sandbox jump, run -> jump -> run).** A `leap` is part of the trip: the friend keeps its speed, pushes off
(squash), flies on an arc with split legs and arms up, lands (squash + sand puff) and either runs on (next `run`
verb) or stops in two small steps. Give `to` = the landing point. With no run before it, it adds its own run-up.
Options: `"height": 2.3`, `"puff": "sand" | "dust" | "none"`.

**Dust follows the ground (kids sets, 2026-12-22).** Every `dust` effect (landings, bursts, running feet) is drawn
by what the ground is at that spot (`sets.ground_kind`: the set's own `ground_kind(x, y)`, a `sandbox` or puddle
prop first): grass = a few small blades that hop up, no cloud; sand = small pale see-through puffs; the rubber
track and puddles = nothing; snow = small snow puffs. Other sets are unchanged. The drifting seeds of the
`kids_golden` look are fewer, smaller and butter yellow, and none is drawn in front of the track.
`{"who": "nubi", "do": "run", "to": [-4.6, 0.5], "at": 0.25, "pace": 0.6}`, `{"who": "nubi", "do": "leap", "to": [0, 0.5], "at": 0.9}`

**Splash jump (puddle)** (`bounce/moves/kidjump.py`): crouch (0.3 s from `at`), high jump, landing squash with
water drops and two rings. Options: `"height": 2.2`, `"to": [x, y]`, `"drops": false`.
`{"who": "lolo", "do": "splash", "at": "w1", "height": 2.4}`

**Swinging** (`bounce/moves/swing.py`): the friend hops onto the seat with both hands on the ropes and really
swings; the seat and ropes move with it (the beat's `swing_set` prop is swapped for a still frame and moving
seats; ropes are set wider than a kids head). Legs out on the way forward, tucked on the way back, growing arc.
`"going": true` starts the beat already swinging (after a cut); `"amp": 26` (deg), `"period": 1.5` (s),
`"until": "w6"` lets it die down. Stand the friend about 1.5 studs in front of the seat, facing away from it.
`{"who": "moko", "do": "swing", "on": "swing1", "at": 0.1, "face": "joy_open"}`
(`{"do": "sit", "on": "swing1"}` still only sits.)

**Kids camera moves** (smooth ease in and out, no jump at either end). A shot uses them when it has `cam`,
`to_size`, `to_az`, `to_height`, `part` or `ots`; other shots are unchanged.

| want | shot line |
|---|---|
| zoom out / pull back, still following | `{"at": "w2", "on": "nubi", "cam": "zoom_out", "size": "close", "to_size": "wide", "follow": true}` |
| zoom in to a face or prop | `{"at": 0, "on": "nubi", "cam": "zoom_in", "size": "medium", "to_size": "close"}`, `"on": "prop:puddle"` |
| side tracking | `{"at": 0, "on": "moko", "cam": "track_side", "size": 0.3, "az": 60, "follow": true}` |
| front tracking (camera backs away) | `{"at": 0, "on": "nubi", "cam": "track_front", "size": "medium", "follow": true}` |
| slow orbit | `{"at": 0, "on": ["nubi", "moko"], "cam": "orbit", "orbit": 40}` (or `"az": 20, "to_az": 60`) |
| low angle looking up | `{"at": "w3", "on": "nubi", "cam": "low", "size": 0.5, "follow": true}` |
| high / top view | `{"at": 0, "on": ["nubi", "moko", "lolo"], "cam": "high"}`, `"cam": "top"` |
| over the shoulder | `{"at": 0, "on": "mellow", "ots": "nubi"}` (camera behind nubi, looking at mellow) |
| extreme close-up of feet / hand / face | `{"at": "w3", "on": "mellow", "part": "feet", "follow": true}`, `"part": "hand"`, `"part": "face"` |
| close-up of a prop | `{"at": 0, "on": "prop:finish ribbon", "cam": "zoom_in", "size": 0.5, "to_size": 0.9}` |

`"over": 1.2` = seconds the move takes (default: the whole shot), `"settle": 0.25` = seconds held at the end.
`"follow": true` here rides exactly along the friend's path (no lag), so a runner stays put in the frame.
One big move per shot. `check` warns (not a problem count) when a kids plan has three shots in a row with the same
size and direction and no camera move.

**`check` for smooth plans** (`bounce/tools/motion_check.py`, only with `"motion": "smooth"`):
`MOTION STILL` = the line says run / walk / race ... but a mover stands for more than 0.25 s right after the cut,
right before the cut or mid-beat; `MOTION JERK` = an instant start or stop (speed change over 10 studs/s in one
frame), a height pop, or a joint turning more than 120 deg in a frame. `"still_ok": true` on a beat waives STILL.

**More kids camera (2026-12-22, second batch).**

| want | shot line |
|---|---|
| friend comes from far and runs out past the lens (size changes a lot in one shot) | `{"at": 0, "on": "nubi", "cam": "toward"}` (still, low camera ahead on the path; aim follows until close; exits about 0.2 s before the cut: `"hold": 0.2`; the camera stands beside the path, head half-width + 1.6 studs away, so the runner passes next to the lens, never over it: `"side_off"`, `"cam_z": 2.4`) |
| friend runs away and gets small | `{"at": 0, "on": "nubi", "cam": "away"}` |
| tilted horizon for an exciting shot | `"roll": -8, "to_roll": -16` on any kids camera shot (10-25 deg, eased; leave it out for calm shots) |
| foreground things sweep past the lens | `"pass_by": true` on a kids camera shot: nothing between lens and friend is hidden in that shot and `check` does not flag BLOCK. Keep any cover of the face to a few frames: look at the frames. |

`toward` / `away` waive TINY and EDGE (and BACK for `away`) for that shot only. Running feet kick up small grass
bits on every step of a smooth run; `"bits": false` on the run verb turns them off.
For vertical video prefer depth (toward / away) and up-down motion over sideways motion.

**Joints and the planted-foot run (2026-12-22, third pass: "the feet must step on the ground").**
Every kids3d friend gets elbows, knees and ankles when it is loaded for a render (`blender/kids_joints.py`; the
character files are not changed, and the standing pose is the approved one). Joint places come from
`bounce/core/joints.py` for both the Python body maths and Blender.

- New pose channels (degrees, 0 = straight, as before): `larm.elbow`, `rarm.elbow` (forearm folds forward),
  `lleg.knee`, `rleg.knee` (heel folds back), `lleg.foot`, `rleg.foot` (toes down). `legs.knee`, `arms.elbow`
  shorthands work. A bake only carries `"bend"` for a friend when one of them is not 0, and the renderer only
  builds joints when a bake has `"bend"`: old plans bake and render exactly as before. `KIDS_JOINTS=1` / `0`
  forces joints on / off for a render, `KIDS_FLOP=0` turns the soft parts off, `KIDS_FOOT_SHADOW=0` the contact
  shadows, `KIDS_FG=0` the blurred foreground plants (use it when the feet must be seen).
- The ground rule, hand props and hand positions know the bent limbs (`anim.lowest_point(..., bend)`,
  `anim.limb_point`, `anim.foot_points`): a crouch with bent knees lowers the body by itself.
- With `"motion": "smooth"`, `walk` / `run` / `scurry` of a jointed friend are built from planted feet
  (`flow._jointed_layer`): each foot lands heel first, rolls flat, stays nailed to one WORLD spot, rolls onto the
  toes and pushes off; the hips ride on the path and sink when the knee gives; the legs are solved (two-bone IK)
  after every other layer, so leaning, looking and gestures do not move a planted foot. Hips and shoulders
  counter-rotate, the forearms lag behind the upper arms, the head stays level and steady.
  Step rate: run 3.2-3.8 steps a second (`cad` 3.45 x the friend's own factor, never over `cad_max` 4.0), walk
  about 2.1-2.7, scurry about 4. Faster `speed` / `pace` makes the steps longer first; `check` complains when
  the legs would have to flutter.
- A run that starts from standing dips into the first push; one that ends takes two braking steps, leans back and
  settles. Each real landing writes a `step` event, so step sounds and the contact shadows sit
  exactly on the contacts (no dust puffs on these steps). The bake carries `"feet": [[x, y, sole height, planted], ...]` per friend and frame.
- Personalities are in `flow.STYLES` (cad, sink, lift, elbow, asym, twist ...): nubi eager, moko heavy and
  bouncy, lolo light and quick, mellow slow and heavy, tali long legs, pipo quick little steps.
- Soft parts trail behind (ears, tail, gills; spring simulation in the renderer). A character mesh with vertex
  groups `Left Ear` / `Right Ear` / `Tail` uses those weights; without them a table of capsules per friend
  (`kids_joints.FLOPS`) is used.
- `ready`, `resolve`, the leap landing and the splash jump bend knees and elbows for jointed friends.
- Numbers for any bake: `python3 bounce/tools/gait_stats.py <bake.json> [who]` prints steps a second, the part of
  the time a foot is planted, frames per contact, sole height while planted, slide per contact, body and head
  bob, elbow and knee angles.
- `check` (smooth plans): `MOTION STEPS` = more than 4.3 steps a second, `MOTION AIR` = in the air more than half
  of a run (leaps and jumps do not count), `MOTION SLIDE` = a planted foot moves more than 2 % of the body height.

- Run v4 (2026-12-22, vice-president's seven points): the run is bouncy and leaning. `GAITS["run"]`: `front` /
  `back` reach 0.36 / 0.86, `lift` 0.40 and `kick` 0.22 (heel folds up behind), `bob` / `bob_up` (body travel about
  0.26 studs for nubi, 0.33 moko, 0.18 lolo), `squash` 0.05 right after each landing and a stretch in the air,
  `lean` 11, `twist` 8, `sway` (hips move over the planted foot). A free foot lets go of the hips, so there is a
  real flight of 2-3 frames; a foot is planted 60-68 % of the time.
- `head.lift` (studs x the friend's size): the head rides up and down on the neck. The run uses it so the head
  takes only about a third of the body's bob.
- Soft parts read `"flaps"` in the friend's avatar.json (`Left Ear`, `Right Ear`, `Tail`: parent, pivot, tip) and
  use the character's own bones of those names. They trail, swing outward when the body drops
  (`kids_joints.LIFT`) and settle after a stop. A wave tilts the arm 12 degrees further out for friends with ears.
- The contact shadow under each foot is darkest and slightly wider than the foot at contact; it fades and
  shrinks to nothing by 0.22 studs of sole height (`KIDS_FOOT_SHADOW=0` turns it off).
- **Approved run (CEO, 2026-12-23, run_v4, commit 5331b98).** `GAITS["run"]` is the standard: do not change its
  rhythm, bounce, lean, planting or ear lag. To prove it after a change, re-bake `run_v4` and compare seg 1 with
  the v4 bake: position, torso, arms, legs, feet and bends must differ by 0.
- Run v5 (2026-12-23), around the approved run:
  - Walk: the hips rise over the planted leg and fall between steps (`bob` -0.17: about 0.20 studs for mellow,
    3-4 % of height), more `sway` (0.16) and `roll` (4.2) over the planted foot; `head_ride` 0.15 lets the head
    follow the body (the run keeps 0.8).
  - Start: about 4 frames of crouch with the fists up, then the push-off. Stop: braking steps, lean back, one
    compression and rise; arms stay bent and settle after the feet, ears and scarf after that.
  - Each step differs a little (step length and head nod, under 8 %; nod up to 1.5 degrees).
  - nubi's scarf end is a soft part (`kids_joints.FLOPS`, limited to meshes named "scarf" with `ONLY`).
  - `KIDS_FG=0` renders without foreground plants (proof clips where the feet must be visible).
- Contact shadows everywhere (2026-12-23): a jointed friend without a planted-foot move (standing, idle, hop,
  jump, landing) gets `"feet"` from the posed soles (`anim.stand_feet`): the same soft shadow, gone in the air,
  darkest at contact. On a raised floor (`"climb"`, prop spots) each feet entry carries the floor height as a
  fifth value: the shadow lies on that surface, and the dust of a `jump` / `hop` starts at that height.
- **Raised arms stay clear of the head (CEO rule, 2026-12-23).** `anim.clear_arms` clamps the final pose of every
  kids3d friend: a shoulder swing above the friend's limit eases into the limit, and what is cut off opens the
  arm to the side with a bent elbow (a "W"). Limit per friend in avatar.json:
  `"arm_clear": {"up": 100, "out": 74, "elbow": 32}` (these are the defaults, `anim.ARM_CLEAR`). Nothing changes
  below `up` - 12 degrees (the approved run swings to 45). `KIDS_ARM_CLEAR=0` switches it off.
  `anim.arm_free(a, t0, t1, side)` exempts a hand that is meant to be at the head or above it. Exempt now:
  poses `facepalm`, `think`, `hands_on_head`, `hands_on_face`, `headscrub`, `cover`, `scrub`, the block `shock`
  (hands on the head), `eat`, `hold` (umbrella, popper), `selfie`, `high_five`, swing ropes, lying on the tummy.
  A "W" is wider than straight arms: keep cheering friends about 6 studs apart.
  Moves that ask for an arm above the shoulder (requested swing, degrees; all clamped unless exempt):
  `both_arms_up` / `tada` 168, `wave` 162, `flex_r` / `flex_l` 160, tantrum loop 170, `tantrum_hops` 170,
  jump air arms 180 (`jump._air_arms`), kids jump 150 (`kidjump`), stick landing 150 (`flow._stick0`),
  `wsplit` 122-128, `point` 96, `photo` 95, fall forward 150-170;
  exempt: `hands_on_head` 175, `headscrub` 162, `facepalm` 142, `hands_on_face` 140, `think` 118, `cover` 100,
  `eat` 142, `selfie` 150, `high_five` 150, `hold` umbrella 166 / popper 135, ropes 165, lying 150.
- Side hug: `{"who": "lolo", "do": "side_hug", "to": "mellow", "at": "w2"}` (both friends can do it): stand side
  by side 2.8-3.0 studs apart (the big heads just touch); the near arm goes behind the friend's back and wraps forward, the far arm comes
  across the chest, body and head lean in.
- Side hug with the new body types (a friend whose avatar.json has its own hip / shoulder pivots): the lean and both
  arms are solved from the two bodies. Place the pair `gesture.hug_distance(a, b)` apart (cheek + cheek + 0.2 studs,
  about 2.8 for the kids); short arms reach the friend's near side, not round the back.
- Piggyback (opt-in): `{"who": "mellow", "do": "piggyback", "carry": "nubi", "at": 0.3}`: nubi (placed about 2.6
  studs behind mellow, same facing) hops onto mellow's back and rides there to the end of the beat; mellow may
  `walk` or `run` after it. `"on": true` = already riding when the beat starts. No climbing down yet (moves/carry.py).
- Faces: `"happy"` is the resting face with a CLOSED smile; `"happy_open"` is the soft open smile it used to be.
- Test models: `KIDS_AVATARS=<folder>` takes `<folder>/<name>/avatar.json` and model before assets/avatars_classic.
- **The ritual: one, two, three: NOT USED (CEO, 2026-12-23: no opening like this; the move is kept in
  `moves/ritual.py`, do not put `count3` in a plan).** `{"who": "nubi", "do": "count3",
  "with": "mellow"}` for each friend, in the beat whose line has the words "one", "two", "three" (times come
  from the words; override with `"one": "w3"` etc.). Everybody is on the same frame; friends differ only in
  size (`ritual.OWN`: mellow hops 0.82, moko 1.1) and in how late the arms settle after the landing.
  One: the head nods 30 degrees and the body bows 9, down in 6 frames, held 2-3 frames on the word, up in 6.
  Two: the crouch, lowest on the word and held until 2 frames before "three": the head top comes down 20-22 %
  of the height (knees 80, a 26 degree bow, squash 0.15), arms back, chin up so the face shows.
  Three: take-off on the word, arms wide to the sides below the shoulder, both feet land, lowest 2 frames after
  the contact, up in 9. Faces grow with the count: closed smile, pleased (`proud`), big eyes with the mouth
  shut (`wide`), open laugh on "three" (`"faces": false` leaves the faces to the plan). `"with"`: the friend
  they look at before "one" and after the landing. Three rising notes (`count1/2/3`, C-E-G) play on the words.
  `"dy"` / `"to"`: the hop carries them there; `"height"`: studs. Stand 4.8 studs or more apart (3D distance).
  Timing: 0.85 s between the words reads and can be copied (crouch held 18 frames); 0.5 s still works but the
  crouch is held 11 frames. Leave 0.3 s before "one" in the same beat: the nod starts 6 frames before the word.
- **Jump for friends with knees (2026-12-23).** `jump` on a kids3d friend is the kids jump (`kidjump`): knees
  load, the face stays in view (head back 3 degrees, was 12), both feet land together under the body, lowest
  2 frames after the contact, up in 9 frames. Default height 0.9 studs, arms narrow (`"spread": 0.45`; 1.0 =
  the wide `splash` arms). `"kids": false` gives the old block jump.
- **Shock for friends with big heads (2026-12-23).** Straight-up arms go into the head sides and the ears, so on
  kids3d friends `shock` brings the hands up in front of the chest, under the cheeks, elbows bent 132
  (`act.KIDS_SHOCK`); no exemption from the arm clamp is needed. Named poses reset the elbows.
- **Start and stop (2026-12-23).** A start crouches 0.34 x hip height for 4 frames (head 8-9 % down) and
  springs; a stop compresses 0.26 x (head 8 % down, lowest 3-4 frames after the bracing step) and the body
  leans back 6 degrees more for 4 frames. Only at a start from standing and at a real stop: `from: "moving"` /
  `through` runs are untouched.
- Lesson work (2026-12-23, `studio/study/lessons/motion.md`): `surprise` has a 4-frame ready (was 2-3) and holds
  its pose 12 frames before `then` may start (`"big": true` = 24, `"hold": seconds`); a stop sinks once, lowest
  2-3 frames after the bracing foot lands, and is up 9 frames later; ears lie back 2 frames before arms that go
  above 50 degrees (`kids_joints.FOLD`).

The paragraph below describes the old rigid run (bodies without joints).

**Run styles (2026-12-22).** A smooth run pumps the arms wide (about 80 deg each way), lifts the free leg high
(`knee`), bounces 0.8 studs and squashes a little on each landing. The regular friends each have an own style in
`flow.STYLES`: nubi = sprinter (big arms, high knees), moko = bouncy stomper (elbows out, rocks side to side),
lolo = arms swept back, leaning, head tilted, mellow = small and soft. Add a line there for a new friend.
Wider arms need lanes about 4.8 studs apart, or `check` reports overlapping bodies.
Camera extras on kids camera shots: `"el": 10` (lens height angle, more ground and less sky), `"face_y"`.
Stagger starts (`"at": "w2"`, `"w2+0.12"`, `"w2+0.22"`) so friends do not move in unison.

### Friend heights (2026-12-22, CEO: "a moderate difference only")

Opt-in: `"heights": true` at the top of plan.json. Without it every friend keeps the one body size, exactly as before.
The one table is `bounce/core/heights.py` `SIZES` (x the body size, scaled about the feet; looks and proportions stay):
tali 1.12, bomi 1.08, mellow 1.05, moko 1.03, tavi 1.03, miso 1.0, somi 1.0, nubi 0.98, lolo 0.97, duru 0.97,
sori 0.95, wobi 0.95, pado 0.94, tori 0.92, pipo 0.90. `python3 bounce/core/heights.py` prints head tops, eye levels
and the values below for every friend.

What follows the size by itself: the drawn body, feet on the ground, leg length and stride of the smooth walk / run
(a foot on the ground stays locked to the ground), run bounce, jump / hop / splash / leap heights (x size), sitting on
chairs, the floor, sled seats and the swing (bottom on the seat, hands on the ropes, ropes clear of the head), the
boxes `check` and the cameras use (head and face height, `part` close-ups), snow / rain head positions. Held props keep
their own size and stay on the fist.

Two verbs that make differently sized friends agree (both also work without `heights`):

- `{"who": "tali", "do": "look", "to": "pipo", "at": "w3"}`: the head turns and nods to that friend's eye level, so a
  tall friend looks down and a small one looks up. `"turn"` / `"nod"` add to it (e.g. `"turn": -24` cheats the face
  back toward the lens). Turn the body most of the way first (`turn`), the head does the rest (up to 70 deg).
- `{"who": "tavi", "do": "grab", "z": 1.19, "hand": "r", "at": 0.1}`: that arm goes out until the fist is at height z
  (the sled rope knot is at 1.19): use it instead of the fixed `pose` `rarm.raise: 22` when pulling the sled.

By hand (the engine does not place friends): umbrella `under_spots` move out a little with a bigger holder:
`heights.under_spots("tali")`; the canopy hangs from the holder's fist, so a small holder with a tall friend under it
needs the straight-down test picture again. Restage old plans before turning `heights` on: bigger bodies can block a
lens or touch a neighbour (`check` reports it). The old snappy `walk` (no `"motion": "smooth"`) never fitted kids legs
(it steps with Roblox leg length): use smooth motion with heights.

### Kids motion polish (2026-12-22, second pass)

- **Splash.** Use the prop `puddle_kids` (friendly light blue, soft blob shape) in kids scenes; `puddle` is the dark
  maze puddle. The `splash` effect is now a little crown: translucent light-blue drops thrown up in a ring (every
  other one higher), a low water sheet that opens under them, tiny droplets, one wide ripple at once and a second
  small ripple 0.3 s later (`bounce/render/kidfx.py`). The landing squash is softer and reads for 4-5 frames.
  `{"prop": "puddle_kids", "name": "puddle", "pos": [0, 0, 0]}` + `{"who": "lolo", "do": "splash", "at": "w1"}`
- **Swing with the yoke seat.** `swing_set_kids_v` works with `swing` like `swing_set_kids` (same frame, seats
  `swing_seatv_*`). The hands hold the bows at chest height, at one fixed point, and the elbows bend as the body
  pumps (0-80 degrees); the hands do not slide.
- **Swing.** Use the prop `swing_set_kids` in kids scenes: a frame sized for the friends (bar 9.9 up, 15 wide, seats
  at x -3.1 / +3.1 of the prop, round honey-wood posts). `sit` / `swing` on `"swing1"` / `"swing2"` work as before;
  stand the friend 1.5 studs in front of the seat. On this swing both hands hold the ropes out to the sides, a
  little below the shoulders and outside the cheeks, so both show from the front and from 3/4; the ropes are set
  at that reach for each friend. The arc is wider and slower (27 deg on the longer ropes, period 2.0 s) and lingers
  a little at each end. `"amp"` / `"period"` still override. The old `swing_set` keeps its own size and motion.
- **Leap.** A `leap` that ends the trip now HOLDS the landing: a soft deep squash with the arms out for balance
  (0.5 s), then a happy bounce-up with both arms thrown up, and it settles. `"land": "steps"` on the leap gives the
  old two small steps instead. A leap followed by another `run` verb runs on as before.

### Eyes open (CEO, 2026-12-22)

`check` reports a problem when a friend keeps a shut-eye face (`joy`, `grin`, `blushing`) longer than 1 s
(`joy_open` / `grin_open` instead; sleeping is exempt). Plans without `"motion": "smooth"` and `"acting"` get a
warning only. Blinks: about 0.2 s, every 3-5 s, never all friends together, none on a surprise or a start signal.

### Acting kit: eyes, lids, staged emotions, listening friends (2026-12-22)

Opt-in. A plan without these keys bakes exactly as before. Code: `bounce/core/acting.py` (eyes, lids, staged
faces, listeners), `bounce/moves/gesture.py` (verbs). Proof: `studio/reviews/motion/acting_proof.mp4`.
The narrator reads the story, so friends do not lip-sync: eyes, lids, brows, head, body and mouth shape act.

**Turn it on:** `"acting": true` at the top of plan.json (or in one beat). Every kids3d friend in the beat then
- looks at whoever acts (any verb with `who`) or is named by the narrator, each friend 0.1-0.4 s later than the
  other; eyes go first, the head follows 0.1 s later, the body twists a little last;
- blinks in 0.16-0.2 s at its own irregular times, and often with a big change of gaze;
- tilts the head, leans in a little, nods once in a while; the friend who acts looks at the others in turn.
`"acting": {"listen": false}` keeps eyes and blinks but no automatic looking. Any acting verb also turns the kit on
for that one friend. `{"do": "focus", "on": "mellow", "at": "w4"}` (or `"on": "prop:ball"`) says by hand whom
everybody looks at.

**Staging so faces stay visible:** put the friend who shows or tells 2 studs nearer the camera, the others about
3 studs to each side with yaw 20-25 toward the middle. A friend straight to the side needs a 90 deg turn and ends
in profile. The head turns at most 36 deg, the eyes 24, the body 10.

**Which friends can move their pupils:** all kids3d friends have real eyeballs, so nothing in the character
files changed. It reads well on big eyes (nubi, moko...). mellow's eyes are small and on the sides of the head:
the turn shows only in a close-up, so he turns the head more. lolo has dark bead eyes with no white: she acts
with lids and head (`acting.BEAD`, `acting.SMALL`: add a new friend there if needed).

| verb | line | what happens |
|---|---|---|
| look | `{"who": "nubi", "do": "look_at", "target": "lolo", "at": "w2", "until": "w5"}` | target: a friend, `"prop:ball"`, `"hand:lolo"` (what lolo holds), `[x, y, z]`, `"camera"`, `{"right": 30, "up": -10}`, `"ahead"`. After `until`: back to whoever acts, or `"then": "mellow"`. `"only": "eyes"` = eyes only |
| look from one to the other | `{"who": "lolo", "do": "look_at", "targets": ["mellow", "nubi"], "every": 1.2, "at": 0}` | |
| blink / wink | `{"who": "nubi", "do": "blink", "at": "w3"}`, `{"who": "nubi", "do": "wink", "side": "r", "at": "w3"}` | wink 0.34 s, one eye |
| eyes stay open | `{"who": "nubi", "do": "eyes_open", "at": "w3", "until": "w5"}` | no automatic blink in that window (a look that must read, the last frames before a cut); without `until`: to the end of the beat |
| half lids | `{"who": "nubi", "do": "lids", "lids": 0.5, "at": "w1", "until": "w3"}` | 0 open ... 1 shut |
| surprise | `{"who": "nubi", "do": "surprise", "at": "w4", "then": "joy_open", "then_at": "w6"}` | 0.7 s: lids dip -> eyes wide, brows up -> body leans in -> mouth opens, hands up |
| resolve | `{"who": "nubi", "do": "resolve", "at": "w2", "until": "w4"}` | hands open wide -> fists in front -> crouch -> ready (put a run or jump right after) |
| worry | `{"who": "mellow", "do": "worry", "at": "w1"}` | inner brows up -> lids -> small frown -> head down, hands together |
| shy pride | `{"who": "lolo", "do": "shy", "side": "r", "at": "w5", "face": "proud"}` | eyes look away -> half lids and closed smile -> head turns and tilts, hands behind, slow sway (`"hands": false` when the friend holds something) |
| relief | `{"who": "mellow", "do": "relief", "at": "w3"}` | eyes shut for one breath, shoulders sink -> soft smile -> stands up again |
| hand to cheek | `{"who": "nubi", "do": "cheek", "side": "r", "at": "w2", "until": "w5"}` | |
| hands together | `{"who": "mellow", "do": "hands_together", "at": "w2"}` | |
| hug and turn away | `{"who": "nubi", "do": "hug_turn", "from": "mellow", "at": "w3"}` | hugs the held thing with both arms and turns the body away from that friend |
| reach out | `{"who": "lolo", "do": "reach", "to": "nubi", "at": "w2", "until": "w4"}` | `to`: friend or `[x, y]` |
| lean in | `{"who": "mellow", "do": "lean_in", "to": "lolo", "at": "w6", "face": "wide"}` | head first, then the body |
| arm around a friend | `{"who": "mellow", "do": "arm_around", "to": "lolo", "at": "w2"}` | stand side by side 2.4-2.8 studs apart; the touch is told to `check` |
| show a held thing | `{"who": "lolo", "do": "present", "at": 0.2}` | after a `hold` with `"arm": "down"` |

`"until"` on a gesture lets go at that time; `"face"` on a gesture brings that face in stages.
**New faces** (work in any kids3d plan): `halflid`, `wide`, `surprise` (gentle), `concern` (inner brows up),
`determined`, `shy`, `proud`, `relief`. With acting on, every `face` change is staged a little (lids, then
brows, then mouth) instead of switching in one step.

Limits: arms are short and rigid, so "hand to cheek" and "hands together" are the nearest reachable pose
(`gesture._aim` searches it). A listener's lean uses the same channels as walking: use the kit in talking beats,
not on friends who run in that beat. `resolve` has its own crouch; it does not hand over to `ready`.
