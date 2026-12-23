# Motion know-how (animator and rigger, run v3-v5, 2026-12-23)

One fact per line. Values are the ones that work today.

## Approved run (do not change)
- `flow.GAITS["run"]` is the CEO-approved run (run_v4, commit 5331b98): speed 6.0, cad 3.45, front 0.36, back 0.86, bob 0.085, bob_up 0.24, lift 0.40, kick 0.22, lean 11, twist 8, arm 34, elbow 88.
- Proof after any change: re-bake `run_v4`, compare seg 1 with the v4 bake: loc, yaw, Torso, arms, legs, bends, feet, squash must differ by 0 over 60 frames. Only the head nod may differ (1.44 degrees, per-step variation) and the gaze.
- Measured run: nubi 3.50-3.57 steps/s, planted 65-68 %, slide 0.1-0.7 % of height, hip bob 0.26; moko 3.37, bob 0.34; lolo 3.65, bob 0.19.
- Lanes for running or cheering friends: 4.6-4.8 studs apart, or `check` reports overlapping bodies.

## Feet and ground
- Feet are nailed to world spots and the legs are solved after every layer (post hook `_legs`); a layer that leans the body later cannot make a planted foot slide.
- Hip height = softmin(what the gait wants, what the planted leg can reach). At a braking contact the straight leg in front limits the hips, not the gait: a dip added to `H` shows only 1-2 frames later.
- Walk: `bob` -0.17 (hips highest over the planted leg) gives mellow 0.20 studs, about 4 % of height; `head_ride` 0.15, sway 0.16, roll 4.2.
- Start: crouch 0.17 x stride unit over 0.13 s, released by 0.37 s. Stop: one compress of 0.17 x unit, lowest 2-3 frames after the bracing contact, up 9 frames later.
- Failed: a stop dip timed from the end of the path (`t_end`) made two bounces, because the last braking contact is 5 frames earlier. Time it from the last "step" event (`t_brace`).
- Contact shadow: alpha 0.95 x near^3, near = 1 - sole height / (0.22 x size); gone in the air, darkest at contact.
- Trap: the first version had it inverted (alpha grew with height). Always look at one contact frame and one flight frame side by side.
- Friends without a planted-foot move get `"feet"` from `anim.stand_feet` (standing, hop, jump, landing). Standing soles read 0.015-0.05 studs, so `planted` = under 0.03 x size.
- Raised floors: `climb_to` sets `a.floor_fn`; each feet entry gets the floor height as a 5th value; dust of `jump` / `hop` / `count3` starts there (`_fx_on_floor`).
- Trap: `_ground_z` samples the ground 1.9 studs beside the friend. On a raised path or a stone it returns the grass level and the shadow is hidden under the surface. `_floor_at` casts a ray straight down through the friend's own body instead.

## Soft parts
- Ears, tails, gills, scarf end: spring per part in `kids_joints.flop_keys`; hz 2.1 (ears) / 2.8 (tail), `LIFT` 0.11 (swing out as the body drops).
- Pivots come from avatar.json `"flaps"`; never hard-code them (the character team moves them).
- Ears lie back when an arm passes 50 degrees, 2 frames ahead of the arm (`FOLD` 0.5, `FOLD_LEAD` 2). The run swings to 45: untouched.
- nubi's scarf: restrict the part to meshes named "scarf" (`ONLY`), or the whole torso wobbles.

## Arms
- `anim.clear_arms` is the one clamp on the final pose: swing above `up` - 12 eases into `up`; the rest opens the arm to the side (`out`) with a bent elbow. Defaults up 100, out 74, elbow 32. Per friend: avatar.json `"arm_clear"`.
- Failed: out 62 / elbow 70 put nubi's fists against the ears. A straighter, wider arm is clear.
- Failed: a flat clamp froze the wave (the wave rocks `raise`, which the clamp removes). The rocking now goes to the elbow.
- Meant touches must be exempt with `anim.arm_free(a, t0, t1, side)`: shock (hands on head), facepalm, think, eat, hold, selfie, high five, swing ropes, lying on the tummy.
- Trap: the clamp makes cheering friends wider; mellow_race b14 reported BLOCK until shock was exempt. Run `check mellow_race` and `nubi_ball` after touching it.
- `KIDS_ARM_CLEAR=0` switches the clamp off to compare.

## Timing (lessons)
- Gasp (`surprise`): ready 0.17 s (4 frames), on the pose at 0.42 s, held 0.5 s (12 frames) before `then`; `"big": true` holds 24.
- Look after a stop: the acting kit already leads with the eyes; head follows 2-3 frames later, body 5-6 frames later. Start the look 3 frames after the body is still.
- Ritual `count3`: nod lowest on "one" (3 frames down, 5 up), crouch full on "two" and held to 2 frames before "three", take-off on "three", landing lowest 2 frames after contact, up in 9. Per friend delay: nubi 0, moko 0.06, lolo 0.10, mellow 0.15 s.
- Kids jump landing (`kidjump`) still rises in 2-3 frames: too fast for the lesson's 8-10. Not fixed yet.

## Rendering and tools
- One Blender at a time: `flock /tmp/claude-0/s/391583893702/scratchpad/asset_blender.lock <script>`. The lock is not first-come-first-served; waits of 10-60 minutes are normal.
- About 14-15 s per frame at 270x480 and at 540x960 alike: do not render small to save time, render fewer frames.
- Put every render of a round into one script and start it once in the background; check all bakes first.
- Judge with bakes before pixels: `python3 bounce/tools/gait_stats.py <bake.json> <who>` prints steps/s, planted %, slide, bob.
- `KIDS_FG=0` renders without foreground plants (feet visible); `KIDS_FOOT_SHADOW=0`, `KIDS_JOINTS=0`, `KIDS_FLOP=0` switch parts off.
- `story_render.py <clip> --only-post` needs `segs/<i>/frames`, `segs/<i>/bake.json` and an `audio/` folder; without `audio/` the mix fails with a misleading "file not found" for the step sound.
- Kids camera shots need a numeric `size` (0.3-0.6), not "medium"; `face_y` 0.40-0.46 keeps the feet in frame.
- Side shot of two runners: put the second in the far lane and ahead, or one hides the other; in a front shot keep side friends 3 studs out and 2.5 behind, size 0.37, so nobody is behind an ear.
- A side view (az 76-84) needs `"ok": ["BACK"]`, or `check` reports the profile as a back view.
- Standing soles read 0.02-0.05 studs: the contact shadow counts the first 0.04 x size as contact (added after the last render: not yet seen in a picture).
