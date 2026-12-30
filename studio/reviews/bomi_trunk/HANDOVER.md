# Clean young faces: handover (2026-12-30)

For the colleague who takes on Pipo's beak nick, Bomi's blink gap, trunk crease and tongue band, and later
the eight other friends. Goal: no line, groove, ridge or shading step from the eye white to the cheek; the
upper lid line and lashes stay; the approved look stays.

## Branches and what must be merged for film 5

- `bomi_trunk` (426afb7): this work. Film 5 models in `assets/avatars_film5/`, film 4 copies in `assets/avatars_film4_eyes/`.
- `rock_eyes` (0565b3e): film 4's models and the same `toonlib.py`, on top of `rock`.
- `rock` (8bc70d4 or later): has the NEWER lip tools: `tools/lip_edge.py` and `tools/lip_even.py` (the fix for Duru's mouth: the finely cut lip kept the flat faces of the coarse mesh).
- Film 5 needs both: merge `rock` into the film 5 branch for the lip tools, and take from `bomi_trunk`: `bounce/render/toonlib.py` (keys below), `tools/soft_lower_lid.py`, `tools/kids_3d.py` (Tali's tongue), `blender/kids3d.py`, and `assets/avatars_film5/`. `tools/lip_edge.py` exists on both; keep rock's and re-add the empty-"tuck" fallback from bomi_trunk only if rock's still stops on Pipo or Duru.

## Recipe for one friend

Scripts are in this folder (`relid.sh`, `rend.sh`, `build5.sh`, `stepm.py`, `browm.py`). They carry the paths of my
scratch folders (`S=`, `W=`, the worktree): change those three at the top first. Every Blender run on the shared
machine: `flock <lock> nice -n 19 ...`, one waiting job at a time, each under 5 minutes.

1. Two folders: `old/<friend>/` and `new/<friend>/`, each with `character.blend`, `avatar.json`, `toon.json`
   (and `cover.npz` if the friend has one). Without `avatar.json` the render stops.
2. Eye step, about 1 minute: `bash relid.sh new/<friend>`. It runs `tools/soft_lower_lid.py` with `UNDER=lid`
   and must print `face patch cap_skin_L/R points N of 681`. `PATCH_CUT` default 6.1 (Pado needed 7.0).
3. `new/<friend>/toon.json`: add `"brow_shadow": false` under `"toon3d"`.
4. Lips, only if the lip edge is torn or toothed: rock's `tools/lip_edge.py` (SMOOTH=32), then `tools/lip_even.py`.
5. Render, about 1.3 minutes per 720 px frame:
   `bash rend.sh "n_a:<new>:<friend>:1-2" "n_b:<new>:<friend>:6-8"` ... and the same for the present model with
   `TOON_RIM=rigid TOON_CAP=rigid TOON_LID=ownmat` in front (that is how the present film draws it).
   Frames: 1 front, 2 three-quarter, 5 talk, 6 open mouth with raised brows, 7 laugh, 8 eyes shut, 14/15/16 blink
   at 25/50/75 %. Always look at 1, 2, 6, 7, 8, 15 BEFORE sending anything. Close-ups: `RES=1440x1440`.
6. Measure. Steps: `python3 stepm.py <png> <out jpg> x0 y0 x1 y1` (neighbour difference of 2 px box means on the
   skin; clean skin reads about 2-3, a visible arc 5 and more; pass was 3 or less). Brows:
   `python3 browm.py <friend> <present png> <new png>` (width, height, area, overlap).
7. Sheet: present row above, new row below, same frames, same crop, 480 px tiles (a ten-line PIL script; see the
   `film5-*-present-new.jpg` pictures in `studio/reviews/img/`). Every picture goes to the VP before the CEO.
8. Test switches (never in a film): `TOON_HIDE=<name prefixes>`, `TOON_NOSHADOW=<prefixes>`, `TOON_EYE_SHADOW=0`,
   `TOON_BROW_SHADOW=0`, `TOON_BROW="x,y,z"`. Hide one part at a time to learn which part draws a mark.

`toon.json` keys under `"toon3d"`: `brow` (x, y, z size), `brow_up` (lifts the brow's resting place),
`eye_shadow` false (eyeball throws no shadow), `brow_shadow` false. Tali is built anew with
`bash build5.sh <out dir> tali` (about 4 minutes), then steps 2 and 3.

## Film 5's friends

| Friend | Present model | New model | Passed by my look | Open |
|---|---|---|---|---|
| Pipo | `assets/avatars_classic/pipo` | `assets/avatars_film5/pipo` | under-eyes clean in frames 1, 2, 6, 7, 8 | beak nick |
| Miso | `assets/avatars_classic/miso` | `assets/avatars_film5/miso` | under-eyes clean | nothing found |
| Tali | `assets/avatars_classic/tali` | `assets/avatars_film5/tali` (rebuilt, `mound` tongue) | tongue fuller, eyes clean | thin pale rim round the tongue |
| Bomi | `assets/avatars_classic/bomi` | `assets/avatars_film5/bomi` (trunk B, not touched in this round) | trunk B and the face as approved earlier | blink gap, trunk crease, tongue band |

None of the four new models has been seen by the VP or the CEO yet, and none was drawn with film 5's cameras.

- **Pipo, beak nick** (pass: no dark mark at the beak's corner in frame 2). It is the ragged corner of the
  shut-mouth patch `mouthcap` plus the end of `mouthline`: with the line hidden a smaller nick stays, with the
  patch hidden the open slit shows. Tried: `tools/tuck_deeper.py` (does nothing, his "tuck" key is empty);
  lifting the patch 0.02 (frame 2 unchanged, front view worse). Not tried: shortening the line's ends, a wider patch.
- **Bomi, blink gap** (pass: no dark triangle at the inner lower eye corner at 25, 50, 75 % of the blink). It
  comes from the eye ring `rim_*`: hidden, the gap is gone. The ring cannot be switched off, a dotted line then
  shows under the eye at rest. Shadows are not the cause. Not tried: reshaping only the ring's inner lower corner.
- **Bomi, crease beside the trunk** (VP's pass mark: steps of 4 or less in rows 346-364 of the mirrored-light
  test, no notch). Not worked on. The rebuild with the eye step changed nothing there.
- **Bomi, pale band on the tongue** (reads as lower teeth; only if easy). Not worked on.
- **Tali, tongue rim**: the `mound` switch in `tools/kids_3d.py` removed the double thinning of the lining; a thin
  brownish rim is still there.
- **All**: at half blink a faint arc of the upper lid's edge shows above the eye. Fainter than before, not a shadow.

## Update, second round (film5b, 2026-12-30): the open points above

Scripts in `film5b/` (they carry my scratch paths). Blender's own Python has no scipy: tools marked "scipy" run outside on a dump
(`dump.py`), the result is written in with `apply.py`. Last step of all four: `film5b/build_all.sh`.

| Point | Cause | What worked |
|---|---|---|
| Pipo, beak nick | the cut of the mouth runs further back than the shut-mouth patch; skin under the patch was pushed down and left a step | `pipo_fix.py` (patch longer), then `pipo3.py`: a small smooth skin piece over each corner, made for still, smiling, sad and round mouth, its border under the skin. It belongs to `mouthcap`, so it is gone when the mouth opens |
| Bomi, blink sliver | faces of the eye ring seen from BEHIND through a fold of its lip, always the same six spokes | `tools/rim_corner.py` takes those 18 faces a side out |
| Bomi, trunk crease | normals turn 20 to 70 degrees at the joint | `tools/soft_trunk_root.py` (normals only, shape untouched) |
| Bomi, tongue band | skin blue mixed into the tongue's paint | `tools/plain_tongue.py` |
| Tali, brown rim | the lip's rolled edge carried half skin, half mouth paint | `tools/lip_line.py` after `lip_edge.py` and `lip_even.py` |
| Miso, fur edge | face patch three times coarser than the face | `tools/fine_face_patch.py` |
| Miso, muzzle scallops | jagged step where the eye's dish cuts the muzzle, beside the patch | `tools/smooth_step.py` before `fine_face_patch.py` |
| Pipo and Miso, ragged lower eye edge with raised brows (found when looking at all states; came with the clean under-eyes) | teeth of the face patch's coarse inner edge over the white of the eye | `tools/clear_lid_line.py`, last step, with the line from `film5b/lid_line.py` |
| Miso, Tali: border of the face patch seen on the muzzle with a round or sad mouth | those mouth shapes pull the cheek in under the still patch | `film5b/keep_cheek.py`: the face keeps its height under the patch |
| Lips of Pipo, Miso, Tali | as Duru | `lip_edge.py`, `lip_even.py`; Pipo with `lip_beak.py`, KEYS=150 REST=90 SKIN=20 TONGUE=soft; Miso KEYS=100 REST=60 SKIN=0 TONGUE=soft; Tali with the defaults |

Looked at for all four final models: rest front and three-quarter, half shut, shut, brows raised, wide open, laughing, eyes far to both
sides (480 px pictures; sheets by `film5b/sheet3.py`). Small rests, seen only enlarged 3 times or more: a 1 to 2 px mark under Bomi's inner
eye corner at the trunk; pale tips at the sides of Bomi's tongue (older than this work); a tiny hook at the end of Pipo's beak line. Not
done: a moving test, the step number of Bomi's trunk joint (`stepm.py`), blinks at 25 and 75 % drawn (Bomi: checked on the mesh only).

Failed: laying Pipo's skin and patch on one fitted surface (the lining came out as folds); painting the end of his cut like the beak
(orange teeth in the open mouth's corners); `lip_even.py` with its defaults on Pipo (spikes, where the few tongue points at the lip were
held still) and on Miso (a crease on the lower lip); lifting Miso's dish or the patch's border rows (the step only moved).

Useful: `ring.py` runs the film's own eye-ring code without Blender, `ids.py` draws which part is in front and whether it is seen from
behind. A border set per picture has no effect in an animation render: one border per run (`bin2/blender`).

## Must not change

Eye size, colour and place; upper lid line and lashes; Bomi's trunk B; brows 100-110 % of the present width with
round ends and no dark underline; original design (no likeness to any known character). Tone: gentle, for toddlers.

## Traps

- `brow_cut` (leaning the brow into the face): breaks raised brows (a spike, two plates). Shrink the whole brow with `brow` and lift it with `brow_up`.
- `brow_up` must change `b["base"]`; `blender/kids3d.py` rewrites `b.location` every frame.
- An arc under the outer eye that survives every reshaping is probably the eyeball's shadow: `eye_shadow: false`.
- Empty "tuck" key (Duru, Pipo): tools that read it stop or do nothing.
- Sinking the mouth lining tore the tongue. Evening out the lip's shape, face keys or paint did not remove
  Duru's marks; `lip_even.py` did.
- Lifting the shut-mouth patch or pushing the body under it draws creases or dents.
- A new avatars folder needs `avatar.json` beside the blend. Film 4 stills need sori, pado, duru_rock and `_skins` in one folder.
- Do not hold the Blender lock with a loop of several runs; I blocked the others for ten minutes that way.
