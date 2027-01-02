# Film 6, "The Sparkly Footprints"

## Round ten (2027-01-02): the last repairs, and the final
Words, voices, cuts, captions, event times and sounds are the same (`captions.json`, `picture_events.tsv` unchanged). Changed beats: 4, 9, 13, 15, 22, 23. The big tree's snow changes 20 to 26, the shadows change everywhere.

| Shot | Now | How known |
|---|---|---|
| 23 | Moko 0.4 studs nearer, Lolo 0.75 farther away, nearly nothing sideways (Moko's snout is 7 pixels from the edge). Her gill passes behind his crest | counted in all 45 pictures: 0 pixels of pink before green (before: in 18 of 19 measured pictures) |
| 4 | Moko springs away in 7 pictures (3 before): his body leaves 0.18 s earlier. Lolo steps in sideways in 7 (3 before), foot lifted, down at 10.44 as before | seen picture by picture |
| 9, 15, 22 | the bare side between strap and arm is blue cloth (`moko_skin: armpit`) | seen |
| 23 | no crest inside the tail's opening, its two small spikes are gone too (`moko_skin: tail`) | seen |
| 13 | four small clumps of leaves close the gaps (`LEAF`) | seen in pictures 3, 10, 16, 18 |
| 20 to 26 | one cover of snow with a soft wavy edge (`_crown_mat`, `CROWN_SNOW`) | seen in 22, 23, 24, 26 |
| all | sun `filter` 2 instead of 4 (`SUN_FILTER`; the cause was found for the New Year special, ed03771). Its other light values were not taken: they would change the look. Shadow edges are a little firmer, a little grain is left on arms in shade | seen in 9, 14, 15, 22, 23, 24, 26 |

**Final:** `final.sh` (start, stop, pause: its head; how it works: `final.py`). Pictures in `bounce/clips/sparkly_footprints/final/720x1280/S<shot>/`, about 0.87 MB each, 1.0 GB together. `final.py --list` names the file of every film picture for the join (`--caption-y 0.77 --music-db 12`, `SFX_PHONE=1`). **While it runs, do not touch the code or `mkplan.py`'s output in this worktree: it stops.**

---

## Round nine (2027-01-02): the vice-president's five shots, and three free ones
Changed in `mkplan.py`: **2, 9, 11, 12, 16, 19, 22, 25** (the other 17 bakes, all cameras, times and words are the same). Sheet: `faces3/five-repairs-before-after.jpg`.
- 9: Moko's hands low, a smile between the words, then one hand toward the print; Lolo nods with a shut smile; the heads stand 5 % of the picture apart. 11: orange skin was left at elbow 45 too, so Tavi has the nearly straight `ask` pose (also in 25, the only other shot with his `shrug`). 16: no tilt and no nods, the eye stays as on "Ah.", the lower lid smiles. 19: open hands to the end, head up and 15 degrees to us. 22: both arms up 0.3 s before the word; raise 74, because at 84 the old skin tip showed and at 60 they were only out, not up.
- 2: one arm points at the prints, level happy brows. 12: the arms sink at the end of "up?" (the cut comes 0.24 s after the word). 25: wide arms and a tilted head to the end.
- A running `preview.py` keeps the plan it read at its start; `mkplan.py` now replaces `plan.json` in one go. When the preview has ended, the same command draws only the changed shots again. Never run two previews at once: the older one would draw its old shots over the new ones.
- Tests beside a running preview: `mkplan.py <folder>`, then `SPARKLY_CLIP=<folder> checks.py`. The folder needs the links to `audio` (made by itself), or the mouths open differently.

---

## Round eight (2027-01-02): a feeling in every line
The CEO: no line without expression. New talk faces (`studio/know-how/faces.md`), a face before, during and after each line, and a reaction for each visible listener. Words, voices, cuts, cameras and walking are unchanged; only small head tilts were added in 3, 9, 19 and 22. Sheets in `faces/` (old above, new below). `faces_look.py` makes them, `checks.py` lists lines without a feeling. **4, 7, 20 and 23 keep their bakes; all other shots must be drawn again** (`preview.py` notices it by itself).

**Second pass, much stronger (same day):** wider faces, and the whole body acts: one pose of head, body and hands per line (`ARMS`, `HANDS()` in `mkplan.py`) and a reaction of the listeners. Sheets in `faces2/`: original (7f483f5) above, new below; `6-phone-180x320.jpg`; `9-flow-lines-4-8-17.jpg` shows every third picture. Words, voices, times, cuts and cameras are the same. The bakes of 4, 7, 20 and 23 are the same as in 7f483f5. Weak: 15 ("That's why", one eye only) and 18 ("Can we help?", small figures).

---

## Round seven (2027-01-01): the vice-president's fourteen fixes before the preview
**State: every shot on the list has a new finished still. The preview has NOT been started; 13 first needs two new strangers.** Times of words, cuts and film, and `picture_events.tsv`, are unchanged. Where this differs from older rounds, this counts.

Sheets in `colour2/`, old beside new, with small moments before and after: `1-shot-13`, `2-shots-11-25`, `3-shots-3-9-15`, `4-shots-23-26`, `5-shots-5-12-14-18`, `6-shots-20-22-24`, `7-phone-size`. Made by `colour2_sheets.py <folder with the old stills>`.

| Shot | Now |
|---|---|
| 13 | Seen from below and behind him (camera az 145, no roll): legs come out of snowy leaves, toes down. Gold lies in pads inside heel and toes (`SOLE_PADS`). `leaves.light` = a light of its own from below, only while the leaves stand. Bag hidden until the face |
| 11 | Head up 12 to 22 degrees, face "puffed" (small round mouth), no `brows` key |
| 25 | Looks down 0.66 to 0.73 s, head up from 0.87 s, smiling to the end (1.25 s) |
| 3, 9 | Eyes less low, inner brow ends up, a smile also while Moko speaks (`speech.mouth`) |
| 15 | `soft` 1.9 for Wobi as in 17; lowest lamps on |
| 14 | Lowest lamps on; star on Lolo; picture 34 instead of 33 wide, Moko and Lolo farther apart |
| 20 | Wing out and back |
| 22 | Arms reach forward (`swing`), only 42 to 52 up: at the armpits a small smooth tip of skin is left |
| 23, 26, 25 | `brow_z` moves brows for a whole shot; Moko turned 18 degrees in 23 |
| 12, 14, 18 | Star smaller, pale, over one eye, with a soft glow |
| 5, 12, 18 | `clean_eyes` 0.014: the skin ring round the eyes lies a hair higher, so the face does not poke through it as pale arcs. The slim shadow switch did nothing here. Price: at 3 times size the edge of the freckle next to the eye is a little ragged |
| 22 to 26 | Six crossing prints left out (`LEAVE_OUT`), the others moved apart a little (`spread`): nearest two now 0.11 studs apart, rims need 0.10 |
| 24 | Petals move as a whole; before, four pairs of Lolo's prints were pushed into each other |

13 also shows the lowest lamps once the face is seen, so they do not appear from nowhere in 14. Two very small red specks are left in 13 where the legs meet the leaves. The log line "print edges cross" still comes for 9 and 20, where rims of the accepted rows touch; 24, 25 and 26 have none. Accepted shots 1, 2, 4, 6, 7, 8, 10, 16, 17 and 19 were not touched; 5 was drawn again. `render/blender_render.py` got one new switch (`rim_low`), which does nothing for a film that does not ask for it.

**Look at in motion:** the jump in 13 from soles to face; the short look down in 25; the two grains that stick together in 20; the star falling in 12.

---

## Round six (2027-01-01): last motion fixes and the finished look
**State: every shot has one finished still (720x1280, 16 samples, real light, kids grade). The full coloured preview has NOT been started.** The film is now **49.592 s** (shot 26 runs 0.8 s longer, `timings.json` "duration"); words, voices and cuts are unchanged. Where this differs from older rounds, this counts.

Sheets in `colour/`: `0-grey-26-20.jpg` (26 at 12 per second, then 20, last cells 24 and the lamps of 23), `1-` to `3-` all shots, `4-phone-size.jpg`.

| Shot | Now |
|---|---|
| 26 | Last print at **48.00** (was 48.30: the last bell moves with it, see `picture_events.tsv`). Tavi looks down at it, then head up, open mouth, open eyes ("beam") to the end. Afterwards only breathing, a little swaying, blinks |
| 20 | Picture height 4.5 instead of 6.6; every friend lands on the same line; Moko looks away so that no mouth or eye is in the picture |
| 13 | `sole_gold` = a thin gold skin over his real soles, toes too, soft edge, 8 tiny stars. No beads |
| 15, 19 | grains of mixed size, every fourth a pale star; grains on the snow keep a distance |
| 23 | lamps grow from a point over 0.36 s, each ring starts with its bell |
| 24 | petals moved by up to 0.65 % for this shot only (`P24`) |
| 16 | the cloth has folds and throws no shadow on the eye; no jagged line |
| 1, 3, 11, 14, 18 | eyes below the edge; no stern squat; Lolo's short steps; free edges |

**Colour:** day as tested. Evening: peach sky, snow between peach and pink, gold that stays gold (stronger light burns it to lemon yellow). Moko and Tavi use the slim shadow switch of film 5 (set in `sparklyplay.py`): no dotted lines under the eyes. Only files of film 6 were changed, so older films cannot change.

**Tools:** `look.py --final sheet.jpg 26:3.1` finished still (`13!:0.5` = small colour picture, no mark = grey). `colour_sheets.py` makes the sheets. `preview.py` draws the whole film in short turns of the lock and goes on where it stopped.

**Preview:** `python3 studio/reviews/sparkly/preview.py --res 540x960 --samples 8 --join` (merge `sparkly_sound` first). `preview.py` does not notice a change of drawing code: delete `bounce/clips/sparkly_footprints/segs/<place - 1>` then.

**Weak:** Moko's cheek is greyish in the blue shade (his model). Lolo is pink on pink in 24. 13: the leaves behind the soles are flat. 20 and 26 keep a free lower third for the caption. Walking feet drift 0.2 to 0.47 in 2, 3, 7, 10. In 14 the friends are small and Tavi's pointing hand lies over the trunk. Only single moments were seen in colour, no moving colour yet.

---

## Round five (2027-01-01): after the first stranger (whose prints were they?)
**State: new grey film; the second stranger and the vice-president have not seen it.** Where this differs from round four below, this counts.

| Shot | Now |
|---|---|
| 13 | Opens 0.75 s on his two soles sticking out of the leaves, toes down as in the prints, gold glitter on them; no belly, no seat. Then a **jump inside the shot** to his face: a move would have turned the picture upside down (camera has roll 180). The crown is hidden while the leaves (`leaves`) stand |
| 17 | sad-kind: `soft` 1.9 (inner brows up), head tilted 13, looks less far down |
| 12, 18 | the sparkle is a small four-point star on Lolo's forehead (`star`); the old bead key `nose` is gone |
| 1 | Tavi crouches, comes in over 0.8 s, upright, farther back; picture height 4.62 instead of 4.75, so the prints are a little larger than before |
| 16 | the eye drifts in over about 0.5 s with the lower lid raised (`lids_low` -40 degrees), blinks at 1.0 s |
| 20 | Moko is in the picture from the first frame; the camera follows the feet down; no eye in the picture |
| 8, 26 | the triangle was the base set's sled track: 22 stripes lying on the snow. Left out in film 6's set; the track sinks into the snow at the foot of the hill. Shots 2, 9, 10, 14, 19 see that hill and were drawn again: only the hill changed |

**Weak:** the lower half of 20 is empty (caption place). In 13 a piece of the yellow bag stands at the right edge. In 16 the raised lid has a thin jagged line in grey: look in colour. In 1 both eyes fit, the top of the head does not. Glitter stays on the soles in 13 only, not in the glide (14). `make_video.py check` lists 13.

`$SCRATCH/blind3/soles.png` and `print.png` are for the next stranger.

---

## Round four (2027-01-01): the vice-president's "must" list (BACK, 75) in grey
**State: new grey film done; not yet seen by a stranger or the vice-president. No colour started.** Accepted shots 5, 6, 7, 10, 12, 16, 22 (and 1): 0 pictures of their bakes changed, picture difference is compression only.

| Must | Result | How known |
|---|---|---|
| 13 feet | both whole, three toes, 0.75 s, bag nearly out, no tail | seen at 12/s |
| 13 "don't look" | hops and leans on the crown, wings wide, held about 0.65 s | seen |
| 14 | all three look and Tavi points at Wobi up right; faces 4 % apart; Moko's outline 1 % from the left edge | seen, `checks.py` (estimate) |
| 15 | stream without a gap for the whole shot, hole to foot, ends about 72 %; the print under the foot lights from about 1.4 s; loose glitter reaches 74.5 % | `pixels.py` colours, seen |
| 4 | foot rises 9.80 to 10.18, body leaves after; Lolo's foot stands about 0.65 s | seen |
| 19 | stream, then separate points, no patch | seen; nobody asked yet |
| 24 | crown 0.5 % off centre. **Gaps to the petals 0.2 to 1.4 %: spread 1.2, wanted 1** | `pixels.py` |
| 26 | nobody cut; last print 4.4 % wide, lowest at 70 %; Tavi's "oh" 48.32 to 48.79 | `pixels.py`, seen |
| 20 | clean snow before the first landing; each foot in view | `pixels.py`, seen |
| 17, 18, 11 | big tree on "tree"; no loose lights, Wobi lifts his head, Lolo's round mouth; six prints and more, Moko kind | seen |
| 3 | nose to face 14.4 % at the nearest | `pixels.py` |
| 8 | arm down at the print about 0.8 s | seen |

Numbers again: `python3 studio/reviews/sparkly/pixels.py` (reads the grey pictures), `checks.py` (no Blender). `grey/changed.jpg` = only the changed shots.

**New keys of `sparkly`** (head of `sparklyplay.py`): `soft` (brows up, inner ends highest), `flow` (dense stream), `glitter`, `branch_side`, `hole_r`, `hide_tail`, `tree_shift` (24 only). All only in film 6's own module and set.

**Know this**
- Wobi's branch grows to the other side in 2, 9, 13, 14 and 19 (`branch_side`), so it stays on screen right. The accepted shots keep the old side: look whether a stranger notices.
- 12 and 16 are frozen on purpose (`W11`, `AZ16`); changing 11 or 15 must not move them.
- 24: the whole tree is moved about a stud (`tree_shift`) because its crown is uneven; 26 uses the real place.
- 18: Lolo's mouth is round through the key `speech.mouth.swap`, for this shot only.
- Times in `picture_events.tsv` changed: sound must use the new file.

**Still weak**
- 11: Lolo's foot slides 0.77 studs at 0.33 s, and a gill is cut at the right edge. 2 and 3: 0.3 to 0.4 on walking feet.
- 19: heads only about 3 % apart. 15: Moko and Wobi stand shoulder to shoulder, his right ear touches the edge. 26: heads of Lolo and Tavi touch.
- 20: Wobi's and Tavi's faces come partly into the picture, cut by the top edge. 14: friends are small.
- 26 and 8: a small hatched triangle on the ground at the edge, cause not found; check it in colour. 26 has an empty lower third.
- `make_video.py check` lists 11, mostly light body overlaps of 0.5 to 1.65 studs (14, 15, 20, 23).
- In colour check: stream and glitter, the tucked tail (13), the sun angle of 26.

**Next:** show the silent film once to a stranger (whose prints, where from, what did they make?; puddle in 19?), then the vice-president.

---

## Round three (2027-01-01): the whole film in grey motion
**State: the grey film with voice is done and waits for the vice-president. No coloured preview has been started.** Prints, bag, tree, flower and evening are decided (stranger and copyright team, 2027-01-01): do not reopen.

### Where things are
| What | File |
|---|---|
| The film: staging, cameras, actions, faces, lights, sparkles | `studio/reviews/sparkly/mkplan.py`. **Change only this**, then run it: it writes `plan.json`, `captions.json`, `picture_events.tsv` |
| Motion of prints, lights, bag, sparkles | beat key `sparkly`, explained at the head of `bounce/moves/sparklyplay.py`; drawn by `_film()` in `bounce/render/setlib/sparkly_snow.py` |
| Numbers without Blender | `python3 studio/reviews/sparkly/checks.py [shots]` and `python3 make_video.py check sparkly_footprints` |
| A few grey pictures (or `--full` look) on one sheet | `python3 studio/reviews/sparkly/look.py sheet.jpg 4:0.1,0.7 20` |
| Contact sheets | `python3 studio/reviews/sparkly/sheet.py` -> `grey/vp_sheet_1.jpg`, `_2.jpg` |
| Grey film | `KIDS_AVATARS=$PWD/assets/avatars_film6 BLENDER_LOCK=<lock> python3 make_video.py grey sparkly_footprints`, draws only changed shots -> `bounce/clips/sparkly_footprints/grey.mp4` (not in git) |
| Times for the sound team | `bounce/clips/sparkly_footprints/picture_events.tsv`: every picture event and the sound it wants. The three bells are at 0.25, 0.917 and 1.583 s, the tree's at 41.75, 42.083, 42.417 and 42.75 |

`bounce/clips/sparkly_footprints/story.py` is not in git: copy it from any other clip of this kind.

### How it is built
- One beat = one shot, 25 shots, 48.79 s. Cuts and actions hang on spoken words (`w(line, word)`).
- Film 5's engine improvements were already in this branch. Only its last commit (music level) is not.
- A print is a real cut in the snow. `lit` runs from 0 to 1; **-1 = not pressed yet** (flat clean snow), for prints marked `new` (shot 20).
- The print Moko steps on is marked `dent`: `"" -> flat -> dent`.
- A short `walk` (under about 2 studs) has no room to stop, sinks into a deep squat and pops when it lets go. Shots 3 and 11 use `legs_to()` instead; `mkplan.py` bakes them and puts the lower sole on the snow.
- A friend who walks gets no lean correction from `mkplan.py`: the walk plants the feet itself.

### Traps met
- `make_video.py grey` redraws a shot only when its **bake** changed. After a change in `setlib/sparkly_snow.py`, delete `grey/segs/<index>/done` for the shots concerned (index = place in the list of 25 shots, from 0).
- Never leave a second `make_video.py board` or `grey` running on this clip: both write the same `grey/segs/*/bake.json`, and a shot is then drawn from the wrong one.
- Blender hides errors in per-frame handlers. This set now stops the drawing (exit 4) when its handler fails.
- `grey/frames` (320 MB) is rebuilt every time and can be deleted.

### Weak points seen in the grey film
- `make_video.py check` still lists 10: shot 1 is 3.9 s long and has no big movement in its first second (both wanted: bells and lights), and 8 light body overlaps of 0.5 to 1.0 studs (shots 4, 14, 15, 20, 23).
- Walking feet drift up to 0.47 studs (Tavi turning away in 10), 0.35 in 2, 3 and 7. Standing feet 0.10 at most.
- Shot 2: Tavi covers 30 % of Lolo and 16 % of Moko for a moment. Shot 25: a snowy tree stands at the left edge beside Moko.
- Shot 20: thin outlines and a few specks on prints that are not pressed yet. Seen in grey; check it in colour.
- Shot 13 shows the bag beside the orange feet before the face.

### Open before colour
- The finished look of: cloth in front of the lens (16), pool of light (19), glitter, prints that appear (20), lights that come on ring by ring (they switch, they do not fade in yet: `ring` in the bake holds the strength), a real warm light on the faces from the tree. Only grey was drawn.
- On "flower" the petals go from 0.72 to 1.0; a stronger glow needs the shader.
- No sound effects or music yet. `sfx_phone.py` has not been run.
- Tavi, Moko and Lolo are the older models; film 5 cleaned lips and lids only for its own friends.

---

# Picture tests (older)

## Round two (2027-01-01), after the vice-president's and the copyright team's reviews
Sheets: `tests/7-round2-prints.jpg`, `tests/8-round2-tree-bag-evening.jpg`. Everything below "Round one" is the older state and is kept for its measurements.
**Answered since: a stranger said "paw prints" first and counted three toes; the copyright team cleared prints, bag and tree.**

### Prints
One sole with three toes grown onto it, pressed 0.085 deep into the snow. The hollow is the snow's own shade turned soft violet (no blue), its far wall dark, a few crumbs round it. Gold is light lying in the bottom, strongest in the middle, no line round the edge. Same material for all four friends.

| Pass line | Measured |
|---|---|
| 1: nearest print at least 22 % of the width | 22.3 % |
| 1: toes countable at 180x320, both eyes whole | yes by my eye, in the 2.1 s picture; **his forehead and brows are cut by the top edge, so the whole face does not fit at this closeness** |
| 1: shadow not on the nearest print | clear of it |
| 4: no gold with the foot down | none |
| 4: dent at least 1.25 times the print | 1.5 times |
| 4: no mouth, nose or eye in the picture | none |
| 4: both above 72 % | print 70 %, the soft edge of the dent 74 % |
| 6: nearest print at least 18 % | 18.2 %, its toes end at 73.5 % |
| 6: faces 4 % from the edge and each other | Moko 4, Lolo 3; gaps 3 and 8 |
| 6: no Moko toe | hidden by a low heap of snow |
| 4: three toes, "too big", "footprint" first, "curious" for Tavi | **needs a stranger** |

- My worry: a round heel with three toes toward us can still be read as a small animal (turtle). Three shapes are kept in `SOLES` (`SOLE=a|b|c`, c is used). b has the toes apart: the clearest paw, but that is the shape the copyright team warned about in blue.
- The dents are there from the first frame. The times of the three lights are not built yet: these are stills.
- The wood's sun now stands beside the camera (`SUN`), only for the shots looking back along the trail.

### Tree, bag, evening
- **Tree:** 23 uneven heaps, limbs forking from the trunk, the branch grows out of the trunk and ends in leaves. 44 lights thrown over the crown, none on the top. From above the branch still shows in 24; it can be hidden (`branch=False`).
- **Bag:** yellow cloth, gathered neck with a cord, folds, one round hole low in front, no letter or badge. Turned round in 13, so the hole does not show. Inside Wobi: 0 in 13, 14, 26 and the 14 flying frames measured; 0.03 (0.3 % of it) at rest after landing.
- **Evening:** peach-pink snow, lilac shadows, fresher teal, lights with a soft halo that warm the snow. Faces in 26: Wobi 60, Lolo 75, Tavi 53, Moko 66 (before: 59, 71, 52, 64). Lolo is still pink on pink, the weakest outline of the four.
- 26: every face at least 4 % from the edge; gaps 3, 4 and 2 % (wanted: 4).

### Not done then, done in round three
Petals at even quarter turns (they are 90 degrees apart), faces in 14 away from the edge (at least 4 %), wider wings, Tavi's brows in 11, feet planted in every first frame, storyboard text.

---

# Round one

Block pictures only. No finished tree and no finished bag exists. Sheets are in `tests/`. Red ticks on a sheet = the 72 % line.

| Test | Result | Main number |
|---|---|---|
| 1 Prints in blue shade, shots 1 and 4 | **Shot 1 as written: fail. Both pass with a steeper camera** | toes countable at 180x320 from 35 degrees down, not at 25 |
| 2 Flower from above, 24 | **Looks right to me, not proven**: no stranger has been asked | 4 petals, 168 prints |
| 3 Layouts 6, 7, 11, 14, 19, 26 | **Pass, with wider pictures**, except Lolo's gill tips in 6 | lowest chin 72 %, faces 100 % uncovered |
| 4 Wobi's glide | **Pass** | bag inside Wobi: 0 in all 29 measured frames |
| 5 Pink evening light | **Pass** | faces 52 to 71 of 100, by day 55 to 79 |

## Feet on the models (film size, `tests/0-wobi-moko-feet.jpg`)
| | long x wide | toes |
|---|---|---|
| Wobi | 0.845 x 0.598 | 3 |
| Moko | 1.087 x 0.788 | **3, cream coloured** |
| Lolo | 0.737 x 0.490 | smooth |
| Tavi | 0.876 x 0.582 | smooth |

The storyboard says 0.88 / 1.19 / 0.86 for Wobi / Moko / Lolo. Moko is still clearly too big (1.29 times as long). **But "three toes" alone no longer points to Wobi: Moko has three as well.** Size has to rule him out.

## 1 Prints (`tests/1-prints.jpg`)
- Shot 1 as written (25 degrees down, picture 7): the toes are about 2 pixels high. Fail.
- 42 degrees down, picture 5.4: pass. 35 degrees down, picture 7, with Tavi's face coming in: pass, and the best picture.
- Shot 4, 42 degrees down, picture 3.6: pass. Moko's foot hides the print except for specks of gold at two sides. Lolo's smooth foot beside the three toes is clear.
- "Feet only" is not possible in shot 4 from the front. Chins and bellies come in at the top.
- One print in the exact shape of the sole looked like a turnip. Now the heel and three toes are separate pads inside the real outline, 1.05 times real size (0.887 long).
- Deep hollows hid the toes. Depth is 0.05 with a thin gold edge.
- The trail has 12 prints, not 16: 16 stood too close together for his steps.
- The late-afternoon fallback is not needed if the steeper camera is accepted.

## 2 Flower (`tests/2-flower.jpg`)
- One friend per petal, double lines of hops, from 4.7 to 12.9 from the trunk. At 180x320 the lines read, not the single prints.
- **The pass line asks for someone who does not know the film. That has not been done.** A second possible reading is a four-leaf clover.
- The forest trees are hidden in this shot, because they look like leaves. Wobi's branch is visible from above.

## 3 Layouts (`tests/3-layouts-day.jpg`; 26 is in `tests/5-evening.jpg`)
Percent of the picture. "Chin" is the lowest chin.

| Shot | picture written | picture used | faces from..to | chin |
|---|---|---|---|---|
| 6 | 14 | 10 at the print | 1..96 | 36 |
| 7 | 21 | 22.5 | 12..96 | 72 |
| 11 | 19 | 18.5 | 13..86 | 52 |
| 14 | 20 | 25.5 | 1..95 | 71 |
| 19 | 20 | 23 | 5..95 | 72 |
| 26 | 20 | 23 | 4..96 | 71 |

- Failed first: 6 cut Moko and Lolo; 14, 19 and 26 cut or covered faces at the written width.
- **Still open in 6:** Lolo's outer gill tips reach 110 %, so they are cut. Her face is whole.
- Shot 6 looks down 20 degrees. The storyboard wants it low, looking up. I did not render the low version.
- Shot 11 asks for the last print at 60 % and feet at 80 %, but the friends stand behind that print, so their feet must be higher. Used: print 70 %, feet 53 to 58 %.
- Edges are tight: in 14 and 26 a face or ear comes within 1 % of the edge. The film needs still cameras there.
- Soles against the ground: 0.000 standing, at most 0.012 in the walk. Bent friends floated up to 0.098 before this was corrected.

## 4 Glide (`tests/4-glide.jpg`, every frame from 0.38 to 1.42 s)
- Off the branch at 0.45 s, down at 1.25 s, one curve. He reads as an owl coming down. Feet sink 0.10 into the snow, as written.
- First version failed: he crossed Tavi's face, and at rest the bag was 0.165 deep in his wing. The path now goes round, and the bag hangs in front.
- His wings open only half way, so he drops more than he sails. The finished shot needs more wing.
- **Shot 19:** with the wing down, the bag still goes 0.079 into it (8 % of the bag). Not visible in the picture. To be solved with the real bag. It is 0 in 13, 14 and 26.

## 5 Evening (`tests/5-evening.jpg`)
Mean face brightness, 26 against day shot 19: Wobi 59 / 59, Lolo 71 / 79, Tavi 52 / 55, Moko 64 / 71. Wobi's head stands in front of pale snow and the far hill is paler than he is, so he stays clear.

## For the copyright team (`tests/6-copyright-blocks.jpg`)
Blocks of 13 (one side branch, wings uneven, nothing round behind him), 23 (separate white and peach dots, no star) and 24 (flower with stem). They have not looked yet.

## Decisions for the vice-president
1. Moko has three toes. Keep his true big print and let size decide (my advice), or draw it smooth, which would not match his foot?
2. Shot 1 at 35 degrees down with Tavi's face coming in (my advice)?
3. Shot 4 with chins and bellies in the picture?
4. Wider pictures in 14, 19 and 26 (25.5, 23, 23), and shot 6 from above?
5. Who is the stranger for the flower?

## For whoever builds the film
- New files: `bounce/core/sparkly.py`, `sparkly_feet.json`, `bounce/render/setlib/sparkly_snow.py/.json`, `bounce/scenes/sparkly_layout.py`, `bounce/tools/sparkly_sheet.py`, `studio/know-how/props-tools/sparkly/`. No existing file was changed.
- Run from the repo root: `OUT=<dir> LOCK=<lock> studio/know-how/props-tools/sparkly/go.sh <group> 360x640 12`, then `SPARK=<group> python3 bounce/tools/sparkly_sheet.py <dir>/<group> sheet.jpg`. Groups: prints1, prints4, six, flower, blocks, glide, day, evening. Always set `SPARK`.
- `feet.py`, `slice.py` and `mkfeet.py` are the record of how the soles were measured. They were moved here after use and not run again from this folder.
- Prints are real cuts in the snow, fixed per render. The film needs separate grounds before and after the petals appear (shot 20 on).
- The flower build reports 36 crossing print edges. Nothing shows in the picture.
- Tree, branch, lights, bag and strap are blocks.
