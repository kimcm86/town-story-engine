# Film 5 "Pipo's Tiny Puff": from grey motion to colour (30 Dec 2026)

Motion is finished: 24 shots, 48.51 s, 24 fps, 1164 frames, VP 91 points (first pass 70). Made on Opus. You do the colour.
First repeat the open points in your own words, then compare one still with the approved pictures.
Read: `studio/savings-trial.md`, `studio/ceo-taste.md` (29 and 30 Dec), `studio/reviews/vp/2026-12-29-little-cloud-grey3.md` with its addendum
(all in the main repo), `studio/know-how/little-cloud-shapes.md` (branch `little_cloud_props`).

## 000. The final (1 Jan 2027)
- **Start, only after the CEO's yes:** `cd <worktree> && python3 studio/reviews/little_cloud/final.py --start`. The log with frames done, speed and estimated end: `bounce/clips/little_cloud/final/log.txt`. `--stop` ends it, the same command goes on. Result: `bounce/clips/little_cloud/final/film5_final.mp4`. The head of the script explains the rest. About 13 hours (12 to 15), 1.1 GB of disk.
- Every shot keeps its own list of files: a file first opened by a later shot redraws nothing. Proved: killed with -9 and resumed (S18); a set file changed during a run stopped it and cost only the turn.
- The last step was proved with the preview's pictures: its sound is the preview's, sample for sample.
- **Changed after the preview:** S22 Tali stays sideways, eye and mouth seen; the first caption starts at 0.92 s; the sandy path's rim has no notches (`PATH_EDGE` in `kids_hill.py`, on for this set only). S08's breath is clear of the muzzle.
- **Seconds a picture, two at once:** S18 21, S03 30, S22 68.
- **Left as it is:** S07 at 15.2 s, a dark dot of about 4 points where Bomi's brow shows between two balls of the cloud hat; S03, the brow ends lie over the hat's edge (the VP found it natural).
- Do not run `story_render.py` or `preview.py` here while the CEO judges `out.mp4`; a copy is `preview_for_ceo_f745c605.mp4`.

## 00. After the vice-president's 88 points (31 Dec, evening)
- Fixed and redrawn in the preview: S05, S12, S13, S14, S15, S16, S21, S22, S23, S24. The other shots were not drawn again: a picture of S18 and S20 with the new code is equal to the old one, point for point.
- **S08 is fixed in the plan only** (`"seen": 0.42`: Tali's breath shows from beside the muzzle on; proved with stills). `preview.py` without `--shots` would redraw it (33 pictures).
- **Feet:** `meshfeet.py` (inside Blender, nothing drawn) measures the real skin over the grass; the old `feet.py` does not see gaps. Beat key `hill_sink` {who: [hips lower, soles deeper]}: Bomi's round soles need it; his lower leg did not reach the slope. Listed in `mkplan.py` (`SINK`).
- **Rainbow:** colours in `cloudbits.BOW` are now written as seen (0..255) and turned into light; before, they were read as light and came out nearly white. Place and height: `BOW` in `little_cloud_layout.py`.
- **S15:** cloud keys `petal` (the middle tulip's loose petal) and `slim` (KIDS_SLIM_SHADOW for this shot only). The final uses it for all shots, see below.
- **S21:** all hangs on `back` (picture 960). S22 starts with the little cloud's eyes still happily closed.
- **`preview.py`** keeps a drawn shot when the plan differs only by rounding (0.0011, `near()`); before, a merge marked four shots as changed.
- **Joined with the new sound** (`little_cloud_sound`), music 18 dB under the voice. The bounce sound `f5_spring_big` moved from 40.58 to 40.29 s, because the family now arrives earlier (picture 967). Join: `SFX_PHONE=1 python3 bounce/tools/story_render.py bounce/clips/little_cloud --only-post --music-db 18`.

## 0. Colour: what changed after this note (30 Dec, same day)
- **One branch now:** `little_cloud_layout` holds the props (`kids_hill_cloud`, real cloud face, rainbow, tulips) and all models in `assets/avatars_film5`. Points 4.1, 4.2 and 4.5 below are done; every camera is inside the set's free lanes (`lanes_film.py`).
- **Body motion, cameras and cloud paths are unchanged.** `fingerprint.py bake <folder>` / `compare <before> <after>` shows it: only face values and the eye holes in the cloud cover (`peep`, S01 and S02) differ.
- **New plan keys** (film or beat): `lips_clean` (no torn, nearly shut mouth), `lids_low` (`{who: degrees}` or `[from second, degrees]`: the lower lid opens no further, or the eye's lower edge looks pointed), `small.oh` (round mouth of the cloud, S02 only; an error if breath is in the shot), `tuft` (gusts for Pipo's head feather),
  `peep.z` and `peep.lids` (height of the eye holes, and the lower lid behind them: S01 needs its own, or a yellow line shows under the eye).
- **Lines under the eyes** were shadows of the thin eye parts. A bake with the cloud sets `TOON_NOSHADOW` for them.
- **Pipo's head feather** is soft only in this film (`TUFTS` in `blender/kids_joints.py`). Its place is measured on Pipo's model: never shift it with the head height, or the crown moves too.
- **Stills:** `stills.sh <bakes> <test bakes> <out> [names]` draws the list `stills.txt`. `blink` and `trunk_side` are test bakes, not shots: S07 with Bomi's lids at 25, 50 and 75 %, S19 with the camera at Bomi's side.
- **After the vice-president's 90 points:** S23 Bomi and S19 Tali speak with a smile (`speech.mouth`), S11 wider between the faces (`gap.py` measures it from the real models), no stemless clover in this set, no small balls after the puff in S20, rounder eyes in S01.
- **Colour preview:** `setsid nohup python3 studio/reviews/little_cloud/preview.py --join > <log> 2>&1 &` draws 540x960 with 4 samples (a draft: a little grain on sleeves), two Blenders at once, S21, S23, S11, S19 first. Turns of 280 s on the shared lock; stop it at any time and start it again, whole pictures stay; a shot whose plan changed is drawn anew. After a change of drawing code or models delete `segs/<shot - 1>`. `--dry` says what is missing.
- **Checks on the colour wiring:** `ends` 0, `twitch` the 4 known ones, cameras 100 % in their lanes, `make_video.py check` 8 known points (S11's is gone).
- **For the final:** draw with `KIDS_SLIM_SHADOW=pipo:0.05`: it takes away the dotted lines above Pipo's upper lids (S15). The preview was drawn without it.

## 1. What the CEO said and approved
| What | Words | Picture or file |
|---|---|---|
| Cloud's face: navy eyes, one white glint, small smile, pointed top | "구름 귀엽다 구름좋네"; "오기의 구름과 안닮앗다". Rights check: clear | `studio/reviews/img/little_cloud-face-sheet.jpg` (branch `little_cloud_props`) |
| Bomi's trunk B: long, curled round tip | "b처럼 긴게 좋네", "새코 됏다" | `studio/reviews/img/bomi-trunk-seven-b.jpg` (branch `bomi_trunk`, eedf9f5) |
| Under the eyes | "눈밑에 자국이 좀 남으니 주름처럼 늙어보이는데?": no line, groove or shade at all. No approved picture for film 5 yet | VP checks at 3x |
| Words | Script approved 29 Dec; Pipo's first line is the CEO's own idea | `bounce/clips/little_cloud/script.txt` |
| Voices | "오케이" (48.8 s take). Never an annoyed tone | `bounce/clips/little_cloud/audio/vo.wav` |
| Story after the other studio's cloud film | "무지개는 안 나왔다 그대로 진행해라": the rainbow stays | |
| For everything | "우린 유아애니메이션이다^^" | |

**Rule of film 5: our cloud never blows.** No round blowing mouth, no puffs out of it, no filling cheeks, no "Pfff" at the goodbye. Only the friends' breath lifts it.

## 2. Where things are
- **Start here:** the motion is `little_cloud_layout`, 19f5598 plus this note; worktree `lcl_wt`. The local branch `little_cloud_props` (worktree `lcp_wt`,
  ed84eaa) has already merged 19f5598 and adds the real face, soft rainbow and tulips. On 30 Dec origin still had its old 29e156e, and that worktree
  had uncommitted edits: ask a29d6591cd143ef7a to commit and push, then make your own colour worktree from that commit.
- **Plan:** change only `studio/reviews/little_cloud/mkplan.py`, then run it; it writes `plan.json` and `captions.json`. One beat = one shot (shot 21 = segment 20).
- **Cloud and breath:** `bounce/moves/cloudplay.py` (motion), `bounce/render/cloudfx.py` (drawing; `SOFT` = puff and breath in colour). New faces `delight`, `puffed_shut`: `blender/kids3d.py`.
- **Sound:** `bounce/clips/little_cloud/sound.py`. The friends' blows sit in its list `BLOWS` at film seconds: if a blow moves, change both.
- **Not in git** (S = `/tmp/claude-0/s/391583893702/scratchpad`): the models `$S/gm5` (Bomi and Tali are own copies, the rest are links into
  `rock_wt` and `avatars_f3n`), `grey.mp4` (OLD: grey pass 3), `$S/lc_sheets/s21_grey.mp4` (new S21), and `bounce/clips/little_cloud/story.py`,
  which a new worktree needs: copy it from `lcl_wt`.
- **Commits** in the clip folder need `git add --sparse -f`. No pictures of tests, no mp4.

## 3. Commands
Run from the worktree. `KIDS_AVATARS` = folder with the models. One Blender at a time through `$S/asset_blender.lock`, nice 19, turns under 5 minutes;
keep 1.5 GB of disk free; stop only your own processes.
```
bash studio/reviews/little_cloud/still.sh grey|colour|final <out> 15:22 20:53,56      # stills; frames count from 0; takes the lock itself
flock $S/asset_blender.lock env KIDS_AVATARS=<models> nice -n 19 python3 bounce/tools/story_render.py bounce/clips/little_cloud --res 540x960 --samples 8 --quality preview --jobs 1 --music-db 18 --segs 14      # one shot (S15)
... same without --segs: whole film with captions and sound -> out.mp4;  --only-post: join again without drawing
```
- The finished film is 720x1280, `--samples 12` (same command). `--music-db 18` is this film's level.
- `story_render.py` does not take the lock itself. With `--segs` it still tries to join all 24 shots at the end and stops with an error until all are drawn; the drawn shot is safe in `segs/<n>/frames`.
- Times: one still including the Blender start: grey 18 s, colour 41 s, final size about 55 s; grey film about 0.7 s a frame. I never ran `story_render.py` on film 5: time one short shot (S18) first, and split shots that would hold the lock over 5 minutes.
- Checks without drawing, after every plan change: `make_video.py check little_cloud` (9 known points), and in `studio/reviews/little_cloud/`: `ends.py` (0 findings), `twitch.py` (known: S05, S10, S15, S20), `trunk.py`, `feet.py`, `cover.py`.

## 4. Open points and pass marks
1. **S15 still at final quality with the new Pipo** (eye maker). Pass at 3x: no crescent or dotted line under the eyes, no black nick at the left corner of the beak, no grain under the brows. Only then S15's colour.
   Seen with the OLD Pipo at 720x1280 and 24 samples, quality "preview": the grain is still there. More samples than 12 alone do not cure it; next try `--quality final` or the shadow settings.
2. **Bomi's and Tali's new models** (eye maker). Pass at 3x: smooth from eye to cheek; Bomi's trunk as approved; mouth inside red, the pale band on Bomi's tongue in the tongue's colour. Then redraw S16 at 31.46 s.
3. **S23, Pipo's joy** (43.9 to 44.4 s). Pass: glad, not surprised and not sleepy; beak clearly open. My colour still at 44.25 s looks glad to me; the VP has not seen it. Face: `delight`.
4. **The cloud's real face and the sky** (a29d6591cd143ef7a). Pass: the face lies on the surface in S03, S04, S08, S09, S10; the closed smile while any breath is on screen and in S18.
   The lower half of the sky in S18 and S21 is almost white: a slightly deeper blue so that puff and underside stand out.
5. **Set:** the plan uses `kids_hill_sea`; the props maker made `kids_hill_cloud` (free sight for the cameras). Cameras have moved since: check with `lanes.py` before switching.
6. **S17 breath in colour:** one still; the last material change came after my picture of it.
7. **Order I suggest:** S15 (the model test), S18 and S21 (cloud and sky only, no new models), S20 and S23 (Pipo), S16, S17, S19 (all models), then the rest in film order.

## 5. What failed, and why
- **Feet swapped at the start of a walk:** the step began with the foot that was already ahead. Set `lead` in `steps()`; `twitch.py` finds it. More in `studio/know-how/motion.md` on this branch.
- **S21 seemed to climb by itself:** the squash swung back and made the cloud faster again after the puff was gone. Use `"soft"` in `"sq"`. A puff that stays under the cloud, or bits trailing below it, look like its own breath.
- **White bits at the landings (S01, S06, S09):** they flew out beside the smile, as if the cloud puffed. Removed; do not bring back `fluff`.
- **Puffs as hard beads in colour:** solid white balls. Now see-through toward the rim (fade ends before the edge), no far side, a little blue in the shade. A rim that fades only in its last tenth still looks hard when small.
- **Breath from under the chin, or across an eye:** a straight line from mouth to cloud crosses the face. Use waypoints (`"by"`), then look at every frame.
- **Checking an old picture:** a bake made before the last plan change shows the old film. `still.sh` bakes again every time.

## 6. Must not change
- Words, voices, cut times, and the touch in S21 at 39.03 s (the boing sits there).
- S11, the closeness in S17, the cloud on the rainbow in S22, the gap in S23, Pipo's one weak puff in S15.
- S17's breath ends one ball below the cloud: only Pipo's puff ever touches it. The puff looks the same in S15, S20 and S21.
- Our plan has no balloon, plane, parachute or blowing practice, and none may come in. The spoken lines never say "Little Cloud".
- Raised arms and Bomi's trunk stay clear of faces; half-closed eyes only during a blink; mouths closed at rest; no whisker dots.

Proof pictures of the final motion: `studio/reviews/img/little_cloud-grey4-s21.jpg` (before the last speed fix), `-grey4-fixes.jpg`, `-grey5-last.jpg`, `-colour-puff.jpg`, `-colour-s15-s16.jpg` (before the soft puff).

## Sound since 2027-01-01 (branch little_cloud_sound)
- CEO: narration never stands in for an effect (no spoken "plop"), nothing is said three times ("Up, up, up" is now "Up it goes..."). `voice_lines.json` holds the reasons.
- `mkplan.py`: the picture keeps the old word times (`PIC`); beat starts and captions take the new words. Every shot, move and cut is the same as before.
- Join: run the render's last step with `SFX_PHONE=1` in the environment and `--music-db 18`. Without `SFX_PHONE=1` the effects fall back to one wrong flat level.
- Check: `MUSIC_DB=18 python3 audio_tools/sfx_phone.py bounce/clips/little_cloud` prints every effect's level on a phone and names those nobody would hear.
