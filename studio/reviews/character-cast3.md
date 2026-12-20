# R&D report: sculpted 3D characters (cast 3, "kids3d"), 2026-12-20

**Status:** built and test-rendered through the real renderer. Waiting for the general manager's review, then the CEO.
Not committed. Names and species are unchanged from cast 2 (moko, lolo, mellow, nubi), so the earlier name check still holds.

Pictures (all rendered by `bounce/render/blender_render.py` on `kids_meadow`, graded with the `kids` preset):
- `studio/reviews/img/cast3-lineup.jpg`: all four, 1920x1080, 32 samples
- `studio/reviews/img/cast3-angles.jpg`: per character: face close-up, 3/4, side, back
- `studio/reviews/img/cast3-expressions.jpg`: per character: neutral, happy, talk, sad, angry, sleep
- `studio/reviews/img/cast3-pose.jpg`: per character: wave + step, both arms up, walk from the side, arms out + "shock"

## Why cast 2 was rejected and what changed
Cast 2 stacked separate ellipsoids (visible ball seams) and used a flat face picture. Cast 3 uses a different method:

| | cast 2 | cast 3 |
|---|---|---|
| body | 6 separate ball groups | one continuous surface: head, neck, torso, arms with mitten hands and thumbs, legs, feet, tail, ears/gills/plates |
| joints | rigid parts | skinned mesh on 6 bones (same R6 joints), soft bends at shoulder, hip, neck |
| eyes | painted on the face picture | real eyeballs (iris, pupil, limbal ring, painted highlights, glossy), upper + lower eyelids that rotate, eyebrows |
| mouth | painted | a real cavity with a tongue; shape keys close / widen / smile / frown / "o"; a clean smile line when shut |
| surface | plain plastic | fur shader (fuzz rim, sheen, fine grain) for nubi and mellow; soft skin for moko and lolo; fabric for clothes |
| outfit | none (a scarf blob) | overalls with buttons and pocket (moko), dress with collar and hem (lolo), knitted jumper + flower (mellow), knitted scarf (nubi) |

## How it is built
`tools/kids_3d.py` (run by Blender). Each character is a list of soft shapes (ellipsoids, tapered capsules, rounded boxes)
joined with a smooth union into a distance field, so shapes melt together like clay. The field becomes a quad mesh
(surface nets, about 110-125k vertices), skin weights come from which shape a point belongs to (smoothed along the
surface), colours are painted per vertex (belly, muzzle, eye patch, freckles, paw pads). Clothes are the same field
pushed outwards and cut by a region, with the same weights, so they follow the body. Head shapes are scaled 1.26x (loop 1; was 1.14x) for
big-head proportions (head is about 45% of the height; total height about 4.7 studs).

Rebuild (about 20 s per character):

    /opt/blender/blender-gl -b --python tools/kids_3d.py -- [moko lolo mellow nubi]

Output: `assets/avatars_classic/<name>/character.blend` (12-14 MB) and `avatar.json` (`"style": "kids3d"`).
The cast-2 `avatar.json` is kept beside it as `avatar_cast2.json` (cast-2 face pictures are untouched).

## Engine changes (small, marked "kids3d")
- `blender/kids3d.py` (new): loads the .blend, creates the same joint empties as before, makes each bone copy its
  empty, provides stand-in objects for `parts[...]` (hand props use the fist box), and `FaceCtl`: expression name ->
  eyelid angles, brow pose, mouth shape keys, eased over a few frames, with automatic blinks.
- `blender/rbx_import.py`: 3 lines, `style == "kids3d"` goes to the new loader.
- `bounce/render/blender_render.py`: kids3d counts as a kids style (soft landings); prepares and applies `face_ctl`.
- `bounce/render/sets.py`: optional `rim` back light in a look; the `kids` look now has a weak one. This also slightly
  brightens edges for cast 1 on `kids_meadow`.
- `bounce/tools/thumb_blender.py`: keeps smooth shading and uses `face_ctl` for kids3d (compiled, not run).

Checked: cast 1 (one_cookie segment 15) and a Roblox demo frame still render. The one_cookie segment also renders
with cast 3 swapped in (jumps, motion blur, held cookie pieces, expressions, blinks).

## Render cost
CPU only, 540x960, 16 samples, four characters in frame, two renders running side by side:
cast 3 about 15-24 s per frame, cast 1 about 12-13 s per frame in the same shot. So roughly 1.3x-1.8x slower.
No particle hair is used (shader fuzz only), to keep a 1000-frame episode affordable.

## Known limitations
1. Closed eyelids are sphere shells, so a closed eye looks like a smooth dome with a line, and there is a thin ring
   between lid and face. Fine at story distance, visible in extreme close-ups.
2. Mouth corners show small folds in extreme close-ups when shut. Sad and angry mouths are nearly flat on the wide
   mouths (moko, lolo); the difference is carried by lids and brows.
3. Extras from the 2D faces are not there yet: tears, sweat drop, heart eyes, spiral eyes, "zz". Those expression
   names work but fall back to lids/brows/mouth only. Eyes always look straight ahead.
4. Fur is a shader, not strands. Hands are mittens with a thumb, no fingers.
5. Clothes are not simulated: a very high arm raise passes through the dress cap sleeve; the scarf is rigid on the torso.
6. mellow reads as "bear-like capybara": the long blunt muzzle helps, but the silhouette needs another pass.
7. moko shows only one back plate from the front (the plates are clear from 3/4 and side).
8. Hand props sit at the fist like cast 1, not gripped. `make_video.py cast` / thumbnails with kids3d were not run.
9. Story docs (CLAUDE.md, STORY_PIPELINE section 8) still name cast 1; not edited here.

## Honest self-review against the reference style
- Sculpted, continuous body: **yes**. No ball seams; silhouettes differ per species.
- Eyes: **close**. Glossy, layered, with lids, lashes line and brows; this is the strongest part. The reference has
  softer lid shapes and eye direction acting.
- Sculpted face with a working mouth: **yes**, with the close-up flaws above.
- Fur/skin/fabric: **partly**. Velvet fuzz and knit ribs read well at story distance; the reference bunny has finer,
  softer fur and richer lighting (warm interior light, bounce, depth).
- Overall: a clear step from "primitive toy" to "3D animated-film toy", about 70% of the reference. The gap is in
  hand-sculpted finesse (lids, lips, fingers), real fur, cloth folds and lighting, not in the method.

Side-by-side with the CEO's reference screenshots (lesson 9): made outside the repo at
`/tmp/claude-0/s/569696336716/scratchpad/k3/cast3-vs-reference.jpg`, because it contains third-party screenshots.

## Loop 1 fixes (2026-12-20, after the failed character review)

Meeting note: `studio/meetings/2026-12-20-cast3-character_review-loop1.md`. Same files, nothing committed.

1. **Closed eyes.** The lid shells are no longer used for a shut eye. Each eye now has a "shut-eye patch"
   (`cap_L/R`): a piece of the face as it was before the socket was cut, with the face's own colours and normals,
   plus one thin curved lash line (`capline_L/R`). `FaceCtl` swaps it in when the lids meet (sleep, blink, joy,
   cry) and hides the eyeball and lids. Result in close-up: smooth skin with a clean curved line, no dome, no ring.
   The swap is a one-frame pop at the end of a blink (the half-shut frames still use the lid shells).
2. **Side view.** Eyes are now flattened discs (depth 0.55 of the radius) lying in the face along its normal and
   sunk into a socket, instead of full spheres. In profile they sit almost flush; a thin sliver of white still shows
   at the silhouette on moko, lolo and nubi.
3. **Mouth.** A fully shut mouth now shows a "shut-mouth patch" (`mouthcap`, the uncut face over the lips) and the
   lip line on top, while the cut mouth and tongue tuck back under it (`tuck` shape key). No corner folds or seam
   in the neutral, sad, angry and sleep close-ups. Sad is a frown (corners down, middle up), angry is a short flat
   line; they are different on all four, but the sad frown on moko and lolo is still mild. One rule
   (`mouth_move`) moves the body, the patch and the line together. Half-open mouths (close 0.7 to 0.97) still use
   the squeezed mesh and can show small corner folds for a frame or two in motion.
4. **mellow.** Rebuilt as a capybara: barrel body, long flat-topped boxy head and snout, dark nose pad painted high
   on the snout with soft nostrils, tiny round ears set high and back, small eyes far apart, softer snout edge (no
   mask seam). Honest view: the 3/4 and side views read as capybara; straight from the front in the lineup it can
   still be taken for a bear or a dog, mostly because of the upright body and the dark nose.
5. **Appeal.** Head scale 1.14 to 1.26 (head is about 45% of the height), chubbier arms, legs, hands and feet,
   `happy` is now a soft open smile (used in the lineup), bigger iris. Lighting of the `kids` look in
   `bounce/render/sets.py`: warm key (#ffefd8), soft cool fill, warm rim. **This also changes how cast 1 looks on
   `kids_meadow`** (slightly warmer, a little rim light); cast 1 was re-rendered and looks fine.

Pictures (re-rendered): `img/cast3-lineup.jpg`, `img/cast3-angles.jpg`, `img/cast3-expressions.jpg`,
`img/cast3-pose.jpg`. The side-by-side with the references stays out of the repo (it contains other studios'
pictures).

Checks run in loop 1: all four characters build; lineup, 4 angles, 6 expressions and 4 poses each render through the
real renderer; `one_cookie` segment 15 with cast 3 swapped in (frames 20-23, jump + expressions) renders; cast 1
`one_cookie` segment 15 (frames 20-21) renders; Roblox `demo` segment 0 frame 3 renders; no tracebacks; the changed
Python files compile. Not run: `make_video.py cast` / thumbnails with kids3d, a full episode, `check`/`preview`.

Render cost (540x960, 16 samples, three Blender processes side by side): cast 3 about 17-18 s per frame, cast 1
about 14 s per frame. character.blend files are 13-15 MB each.

Still open after loop 1:
- Socket rims look slightly saw-toothed in extreme close-up (the voxel mesh edge); lolo's left lower rim has a small
  notch next to the cheek.
- mellow's sad face shows soft chin wrinkles; mellow's front view is not unmistakably a capybara.
- Raised arms pinch a little at the shoulder; sleeves and skirt do not fold.
- Fur is a shader (velvet sheen + noise), not hair strands; no eyelashes beyond the lid band; no fingers.

Honest score against the references after loop 1: about 75% (was about 70%). Texture, eyes and lighting are close;
the gap is in sculpt finesse (hands, cheeks, lips, real fur) and in mellow's design.

## Loop 2 fixes (2026-12-20, after the second failed character review)

Same files, nothing committed.

1. **Socket rims.** Each eye now has a smooth skin ring (`rim_L/R`, 96 segments) laid over the cut edge of the
   socket: it lies on the face around the opening, stands very slightly proud like a soft lid edge, and rolls down
   into the socket onto the eye. It uses the face's own colours and normals. The saw-toothed white edge is gone in
   the close-ups of moko, lolo and nubi. mellow still shows a thin faint crease at the inner corner of the eyes.
2. **Side view.** The eyes are much flatter (depth 0.22 of the radius, was 0.55), sit deeper (0.8, was 0.62) and
   lie fully along the face normal (was 80%), with the radius raised so the visible eye stays the same size. In
   profile the eye is now a flat lens inside the rim instead of a dome. Honest view: on moko, lolo and nubi the eye
   is still what you see at the front edge of the head at that height (the eyes are big and wrap toward the
   side), so a white crescent is still on the outline; it no longer bulges out of it.
3. **nubi's shut eye.** The patch marking has a soft edge now, the shut-eye patch has a very low lid mound and a
   soft shade along the lash line, and the lash line sits on top. It reads as a shut eye on a patch marking, not a
   flat disc. The same shut-eye shading applies to all four.
4. **mellow.** The box head is gone: a round skull that flows into a long, blunt, forward snout (all round shapes),
   two nostrils on top at the front and no dark nose pad, tiny ears, eyes high on the head, half-lidded default
   (`lid_drop` 20), a white daisy instead of the yellow/orange flower. Side and back are soft and rounded.
   Honest view: it is clearly no longer a bear or dog, and it is a long-snouted calm rodent-like animal, but
   stylised this way a capybara and a hippo are close; some viewers may say "hippo". Two front teeth were tried
   and removed (they did not follow the mouth shapes).
5. **Half-open mouth folds: not done** in this loop.

Also fixed in passing:
- Brows were placed by a straight ray that could miss the head (mellow's brows were floating in front of the face
  and looked like a dark mark on the snout). Brows are now dropped onto the face from the eye's own frame.
- Lifts of the patches now go along the face normal (they went along the eye axis and could sink into steep skin).
- Lid angles are scaled for the deeper eyes (`lid_scale` in avatar.json), so open eyes are fully open.

Checks run in loop 2: all four build; lineup, 4 angles, 6 expressions, 4 poses each through the real renderer;
cast 3 in `one_cookie` segment 15 (frames 20-23), cast 1 `one_cookie` segment 15 (frames 20-21) and Roblox `demo`
segment 0 frame 3 render with no traceback; changed Python files compile. Not run: `make_video.py cast` /
thumbnails with kids3d, a full episode, `check`/`preview`.

Render cost (540x960, 16 samples, three Blender processes side by side): cast 3 about 17-18 s per frame, cast 1
about 15 s per frame.

Still open after loop 2:
- White crescent on the profile outline (see 2); faint crease at mellow's inner eye corners.
- Faint arcs can show where the shut-eye and shut-mouth patches meet the skin on glossy skin (lolo), mostly in sad
  and angry close-ups.
- Half-open mouths can show small corner folds; lolo's open mouth has a glossy double lower-lip edge.
- mellow may read as a hippo; mellow's sad face still has soft chin wrinkles.
- Shoulders pinch with raised arms; no cloth folds; fur is a shader; no fingers.

Honest score against the references after loop 2: about 78% (loop 1: about 75%).

## Loop 3 (CEO change request, 2026-12-20)

CEO note: lolo needs smaller pupils or smaller eyes so it reads more clearly as an axolotl. Same files, nothing
committed.

**lolo (top priority).** Three eye variants were built and rendered side by side in `img/cast3-lolo-eyes.jpg`:
- A: small eye with a violet iris.
- B: small dark bead eye with a highlight (**chosen**).
- C: bigger eye with a tiny dark iris (reads as startled; rejected).
B is the clearest axolotl: small, dark, bead-like eyes set wide apart. With it, the head is broader and flatter
(1.34 wide, 0.74 high, was 1.2 / 0.86), the gill stalks are longer and sit further out, and the smile is wider.
The variants stay selectable in the builder (`K3D_LOLO=A|B|C`, default B). Trade-off, honestly: bead eyes carry
less expression than the big eyes did; lolo's feelings now read mostly from the brows, lids and mouth.

**From the loop 2 review:**
1. Gaze: the iris used to be pushed fully "straight ahead" on a lens that is turned sideways, which slid it to one
   side. It now sits near the middle of the lens with a slight toe-in (`gaze`, default 0.3). In the lineup and the
   3/4 views the characters look at the camera / ahead.
2. Shut-eye outline on moko and lolo: the shut-eye patch sits lower again (0.012, was 0.03), its lid mound is
   smaller, and the rim ring is hidden while the eye is shut. No round outline in the sleep close-ups.
3. moko profile: the eyes were so close together that there was no skin between them, so in profile the eye itself
   was the outline. moko's and nubi's eyes are a little smaller and further apart, which leaves a bridge of skin;
   the outline at eye height is now skin and the eye sits inside it. A sliver of the near eye's rim is still close
   to the edge.
4. mellow: flat-topped skull, a long, soft, rectangular snout (longer face), a brown nose pad with nostrils on the
   blunt end, smaller eyes with a half-lidded default (`lid_drop` 30). The scratch-like creases at the inner eye
   corners were the eye socket cutting through the hollow between skull and snout; the eye is thicker and sits
   higher and further out now, and they are gone in the renders. Honest view: the side and 3/4 views read as a
   capybara. From the front the flat nose pad with two nostrils can read as pig-like, the snout edges catch a pale
   rim of light, and the small high eyes are hard to read at a distance.

The expression sheet and the first angle are framed a little wider than before, so that wide-set eyes stay in frame.

Checks run in loop 3: all four build; lineup, 4 angles, 6 expressions, 4 poses each through the real renderer; cast 3
in `one_cookie` segment 15 (frames 20-23), cast 1 `one_cookie` segment 15 (frames 20-21) and Roblox `demo`
segment 0 frame 3 render with no traceback; changed Python files compile. Not run: `make_video.py cast` /
thumbnails with kids3d, a full episode, `check`/`preview`.

Render cost (540x960, 16 samples, three Blender processes side by side): cast 3 about 19 s per frame, cast 1 about
15 s per frame.

Still open after loop 3:
- mellow front view (pig-like nose pad, pale snout edges, small eyes); soft chin fold on mellow's and nubi's sad face.
- A faint rim outline shows around nubi's eyes in the sad and angry close-ups.
- Half-open mouths can show small corner folds; lolo's open mouth has a glossy double lower-lip edge.
- Shoulders pinch with raised arms; no cloth folds; fur is a shader; no fingers.

Honest score against the references after loop 3: about 80% (loop 2: about 78%).
