# Motion know-how (animator and rigger, run v3-v6, 2026-12-23)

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
- Start: crouch 0.34 x hip height, full after 0.15 s, released between 0.17 and 0.27 s: head 8-9 % down at the 4th frame. Stop: one compress of 0.26 x, lowest 3-4 frames after the bracing contact, up 9 frames later, plus 6 degrees of lean back starting 1 frame after the bracing contact (4 frames at 15-17 degrees back in all).
- Failed: start 0.40 folds the knee to its limit (128) and a planted foot slides 4-5 %; a release slower than 0.10 s does the same. Stop 0.30 slides 7 % in a two-step run (mellow_race2 b19); 0.27 passes, 0.26 is used.
- Failed: a lean back that starts before the bracing contact changes the last flight: `check` says "in the air 51 %". Start it after the contact.
- Trap: in a two-step run the start and the stop overlap. Take the deeper crouch of the two (`dip = max(...)`), never the sum.
- After touching start or stop run `check` on mellow_race2, run_v5, run_v4, mellow_race, nubi_ball: all must say 0.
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

- Ear limit (v6, `EAR_OUT` 26, `EAR_IN` 3, `EAR_FB` 30 degrees): an ear swings out from the head and front / back, but not into the cheek; a hanging ear rests about 18 degrees out, so 26 more keeps the tip below the root. The old limit was 42 degrees in ANY direction, also into the head. `KIDS_EAR_LIMIT=0` switches it off.
- Yoke swing (`swing_set_kids_v`): the grip is one fixed point on the bow, 0.3 arm lengths under the neutral shoulder; the elbow bend comes from the distance (bisection on `limb_point`). Failed: looking for the point where a straight arm ends on the bow jumps between two solutions as the body pumps (raise 23 -> 41 -> 10 in 6 frames).

## Arms
- `anim.clear_arms` is the one clamp on the final pose: swing above `up` - 12 eases into `up`; the rest opens the arm to the side (`out`) with a bent elbow. Defaults up 100, out 74, elbow 32. Per friend: avatar.json `"arm_clear"`.
- Failed: out 62 / elbow 70 put nubi's fists against the ears. A straighter, wider arm is clear.
- Failed: a flat clamp froze the wave (the wave rocks `raise`, which the clamp removes). The rocking now goes to the elbow.
- Kids `shock` is NOT exempt any more: straight-up arms sit inside the head sides (arm x 1.0-1.8, head side 1.25, nubi ears 1.2-1.7). Hands now come up in front of the chest: swing 10, raise 2, elbow 132 (`act.KIDS_SHOCK`), fist at x 1.14, y 0.58, z 2.44 (head bottom 2.47).
- Trap: `check` BLOCK uses the block-body box. Arm swing 22 forward or raise 14 already trips it for friends 2.4 apart in a diagonal row (nubi_ball b10); keep such a pose close to the chest.
- Trap: named poses did not reset the elbows; `_full()` now sets both to 0, or a bent-elbow pose stays bent for the rest of the clip.
- Meant touches must be exempt with `anim.arm_free(a, t0, t1, side)`: block-body shock (hands on head), facepalm, think, eat, hold, selfie, high five, swing ropes, lying on the tummy.
- Trap: the clamp makes cheering friends wider; mellow_race b14 reported BLOCK until shock was exempt. Run `check mellow_race` and `nubi_ball` after touching it.
- `KIDS_ARM_CLEAR=0` switches the clamp off to compare.

## Timing (lessons)
- Gasp (`surprise`): ready 0.17 s (4 frames), on the pose at 0.42 s, held 0.5 s (12 frames) before `then`; `"big": true` holds 24.
- Look after a stop: the acting kit already leads with the eyes; head follows 2-3 frames later, body 5-6 frames later. Start the look 3 frames after the body is still.
- `count3` is not used (CEO 2026-12-23 cancelled the ritual). The move stays in `moves/ritual.py`; the lines below are kept for what they teach about crouches, hops and staging.
- Ritual `count3` (v6): every friend on the same frame. Nod 30 degrees + bow 9, down 6 frames, held 2-3 on "one", up 6: the nose comes down 22-28 % of the height. Crouch on "two": head top 20-22 % down. Hop on "three": nubi 1.46 studs (36 %), mellow 1.17 (30 %). Landing lowest 2 frames after contact, up in 9.
- The legs are a fifth of a friend: knees alone lower the head 3 %. A crouch that reads needs the bow (26 degrees, chin up 18 against it) and a squash (0.15). Squash 0.21 alone gave 23 % but flattens the head.
- Trap: bowing the torso lifts the soles (the torso is the root): add the same angle to both leg swings.
- Trap: `Actor.bounds` is the block body: it knows nothing of squash, knees or elbows. Measure a crouch with the head top from `world()` and the squash, not with `bounds`.
- Ritual timing: 0.85 s between the counts (crouch held 18 frames); 0.3 s before "one" in the same beat, or the nod-down is cut off by the beat start (S24 of mellow_race2 starts on the word).
- Failed (v5): per-friend delays of 0.06-0.15 s read as "not together". Friends now differ only in size and in how late the arms settle.
- Kids jump landing: `w = smooth(u/0.083) x (1 - smooth((u-0.083)/0.375))`: lowest 2 frames after contact, up in 9. Head back 3 degrees in the air (12 hid the face), both legs swing to the torso pitch before contact (one-leg kick only at the top).
- `jump` on a kids3d friend runs the kids jump with height 0.9 and `spread` 0.45; the wide arms (spread 1.0) trip BLOCK in mellow_race b18, where four friends jump in a row.

## Rendering and tools
- Screen left and right: a camera at +y looking toward -y shows world +x on the LEFT. A shot `"side": 0.15` moves the subject 15 % of the frame width to the right.
- A shot on a list of friends frames the group by itself and ignores `size`; a shot on one friend obeys `size` (about the friend's share of the frame height).
- Two friends at different distances overlap on screen sooner than their 3D distance says: nubi's head with ears is 4 studs wide, 2.4 studs of sideways gap put the ear over the friend's face. Side by side at the same distance, 5 studs apart, both are whole (each 26-28 % of a 9:16 frame).
- Check framing with 2-3 single frames (start, lowest pose, top of the jump) before a whole clip.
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
