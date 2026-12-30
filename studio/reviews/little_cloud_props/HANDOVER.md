# Handover: film 5 little cloud (props), 30 Dec 2026

## CEO's words and approved pictures
- "구름 귀엽다, 구름 좋네" and "오기의 구름과 안 닮았다" about `studio/reviews/img/little_cloud-face-sheet.jpg`: this navy-eyed face is FINAL; copyright says CLEAR.
- Condition (copyright): the small round surprised mouth only for a short surprise (S02); never while a breath is on screen (S06, S08, S11, S17, S19 to S21) and not in S18: there the smile.
- Earlier: no blowing face, no puffed cheeks, no marks under the eyes; "우린 유아애니메이션이다"; nobody sounds or looks annoyed.

## Now: commits, files, settings
- Branch `little_cloud_props` (worktree `<scratchpad>/lcp_wt`), pushed. It holds `little_cloud_layout` up to 19f5598; the film maker merges it back.
- `bounce/render/cloudshape.py` shapes and `FACE` places; `cloudmesh.py` mesh, `face()`, `KIND = 2` (the final face); `cloudbits.py` breath, tulips, rain, `rainbow()`, `day_sky()`; `cloudfx.py` (film maker's file) calls face, rainbow and day sky in colour only (`GREY` keeps the stand-ins).
- Set `kids_hill_cloud` (hill with the film's camera lanes free); the plan still names `kids_hill_sea`.
- Tools in this folder: `shoot.sh` (test stills), `face_fit.py` (measures the face on the surface, no Blender); `<scratchpad>/lc/film.sh <out> <segment> <seconds> [set]` renders stills of the real plan.
- How-to: `studio/know-how/little-cloud-shapes.md`. Test pictures: `studio/reviews/img/little_cloud-film-tests.jpg`.

## Left to do, and when it passes
1. Film maker merges this branch into `little_cloud_layout`. Pass: `face_fit.py` says FACE ON THE SURFACE EVERYWHERE; S03, S08, S09 stills look like the test sheet.
2. Plan: change `"set": "kids_hill_sea"` to `kids_hill_cloud` (film maker's file). Pass: no bush or tree before a friend in any shot.
3. Surprise in S02: the plan has no channel for `oh`; add one only for S02, if wanted. Pass: the copyright condition above.
4. Tulips in the film are still stand-in balls on sticks; mine are `cloudbits.tulips()`. Pass: front right tulip absent in shots 1 and 3.
5. Not done: Pipo's feather flutter; Bomi's trunk puff (waits for trunk B); final-quality renders; check that other hill films render unchanged after my lanes edit in `setlib/kids_hill.py` (empty lists should mean no change; not rendered).

## Tried and dropped, and why
- Eyes as separate objects: stuck out over the edge when the cloud turned. Drawn in the surface instead.
- Round eyes with iris and brows (`KIND` 0, 1; `little_cloud-face-sheet-round.jpg`): made for copyright, not needed; the CEO chose the navy eyes.
- Rainbow lit and glowing at once: bleached to white. Now its own light only (base black, emission 0.85).
- Set's own sky behind the high shots: lower half almost white, puff and underside vanished. `day_sky()` gives puff +34 and underside +60 of 255 over the sky (before: puff 35 darker than the sky).
- Mesh-cut eye holes in the cover: ragged. Cut per pixel in the shader.

## Must not change
- Sizes and origins of the shapes (the motion depends on them); `KIND = 2` and the face's look; family asleep and smiling.
- `sled_wt`; ground shape and walking lines of kids_hill.
- One Blender at a time through `asset_blender.lock`, `nice -n 19`, jobs under 5 minutes.
