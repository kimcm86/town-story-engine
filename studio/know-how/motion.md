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

## Body types (own frames, 2026-12-23)
- `core/joints.py body(data)` gives one friend's numbers from avatar.json pivots and boxes: hip_x, hip_z, sh_x, sh_z, head_z, ankle_z, knee_z, leg, hand_r, heel, toe, arm, k_leg, own. `anim.body_nums(avatar)` is the same, scaled for a Sized avatar.
- `own` = any pivot differs from the shared frame (hip 0.42 / 0.8, shoulder 0.68 / 2.2). Every old model and nubi's new body are on the shared frame: they keep the old expressions to the last bit.
- Rule: a new body rule goes behind `own`. Never multiply the shared-frame path by a factor that "is 1.0 anyway" without re-proving 0 difference.
- Proof of 0 difference: bake run_v4, run_v5, nubi_ball, mellow_race, mellow_race2 before and after and compare every number of every frame (scratch tools `bakeall.py`, `cmp.py`). Result 2026-12-23: 0 differing fields in loc, yaw, joints, bends, feet, squash, heads, cameras.
- avatar.json has no ankle, hand or foot numbers. Derived: ankle = max(0.30, 0.83 x half the leg box width), knee halfway hip to ankle, hand radius 0.40 x arm box width, heel 0.41 and toe 0.58 x the leg box depth behind / ahead of the ankle. An avatar.json `"body": {"ankle_z", "knee_z", "hand_r", "heel", "toe", "cheek"}` wins.
- `KIDS_AVATARS=<folder>` makes the engine and the renderer take `<folder>/<name>/` before `assets/avatars_classic/<name>/`: test new models without touching assets.
- Plan `"heights": true`: `heights.size_of` returns 1.0 for an own body type (its model already has its size).
- Cadence: `cad x k_leg^-0.45`, k_leg = sqrt(hip height ratio x leg length ratio). Measured run at 6 studs/s: moko 3.75 steps/s, lolo 3.69, nubi 3.54, mellow 3.48, tali 2.67. Walk: moko 2.53, lolo 2.44, nubi 2.36, mellow 2.32, tali 1.78.
- Vertical amounts (lift, kick, start and stop dip) use the leg unit `Uv = rest leg length / 0.64`; the bob and the dips use the smaller of body unit and leg unit (`Ub`), the stride the larger (`Ug`).
- Failed: bob from the leg unit alone gave tali a hip bob of 0.46 studs (8 % of the height) and 42 % in the air. With `Ub`: 0.39 and 33 %.
- Failed: one unit for everything. Short legs (moko 0.32, mellow 0.40) saturated between straight and folded, the swing foot grazed the ground and `gait_stats` counted 6-7 steps/s.
- Front reach of a step is capped at 1.56 x gait front x leg length, back reach at what the leg reaches over planted toes (`back_cap`). Without the cap the hips of a short-legged friend drop 0.19 studs in one frame at a braking step.
- The heel lifts when the ankle is as far behind the hip, in leg lengths, as on the shared frame. With the fixed share of the stance (`flat`) moko stood on the toes a frame late and the knee popped 20 -> 100 -> 20.
- Sideways lean of a planted leg lifts the sole by ankle height x (1 - cos). Own bodies get the exact height and a sway cap of 0.16 x unit. Old moko still floats 0.03-0.04 in a walk (4.4 "steps/s" in `check`): left alone for the 0-difference rule.
- Free foot (own bodies): toe pitch scaled by `k_toe`, the foot flattens and then the knee folds until heel and toes clear the ground by 0.05 x Uv. This removes the "planted foot slides" at start and stop, which was a trailing free foot with its toes under the ground.
- Trap: on the shared frame that fault is still there (tali 2.8 % in mellow_race2 beat 19, nubi's toes 0.07 under the ground in the start crouch of run_v4). Fixing it changes approved bakes (leg and foot bends up to 36 degrees), so it needs the CEO's yes.
- Measured on the new bodies (bt_run): run slide 0.0-0.8 % of height, start and stop 0.0-0.6 %, walk 0.0-0.3 %, soles -0.018..0.020.
- `root.pivot` "hips" point of an own body: the same share of the way from hip to shoulder as on the shared frame (`anim.PIVOT_UP`); pivot 3 is still the feet.
- Floor sit: the drop uses the friend's own legs on an own body (a frame 0.07-0.30 under the floor instead of 0.49). Seated and standing up: lowest point 0.00.
- Jump, crouch, landing, shock are angles on top of the ground rule (`lowest_point` from the real boxes): they need no body numbers. Measured jump on the new bodies: lowest point 0.00 standing, 0.80-0.90 at the top.
- Side hug with an own body on either side (`gesture._side_hug_own`, needs `other=`): stand `gesture.hug_distance(a, b)` apart (cheek + cheek + 0.2; cheek = the smaller of half head width and half head depth, so ears and gills may overlap). Lean 3-12 degrees until the cheeks touch.
- The body rolls about the chest (pivot Torso, z 3.0), not the hips: a lean moves the head only by (head height - 3) x sin. Heads 0.3 apart at 5 degrees when I assumed a hip pivot.
- Arms are 1.0-1.6 studs: the near hand of a small friend reaches the big friend's near side, not round the back (lolo to mellow: 1.08 short of the middle; mellow to lolo: 0.38 short). The move takes the furthest point it reaches.
- Trap: a free search over all arm angles sent the far arm up over the head. Give the search limits per arm (near: swing -50..10, raise 30..92; far: swing 20..80, raise 0..20, twist 0..72).
- Piggyback: `moves/carry.py`, plan verb `{"who": carrier, "do": "piggyback", "carry": rider[, "on": true]}`. The rider follows the carrier's back each frame (post hook reading `carrier.world(t)`), so the carrier can walk or run.
- A lean of a STANDING body must turn about the hips: move the root by the hip offset and swing the legs by the pitch. Inside a smooth walk `flow._legs` does this itself (`a._flow_wins` tells where); doing both made the feet jump 0.4 studs at the first step.
- Piggyback measured (mellow carries nubi): carrier slide 0.6 % while walking, rider hands 0.43 from the back of the carrier's head, carrier hands 1.1 short of the rider's feet. It lasts to the end of the beat; climbing down is not written.
- Failed: the rider at waist height (hips a third up the carrier's back). The carrier's big head hides the rider completely from the front and from 3/4. The rider's chin now sits a quarter under the top of the carrier's head (`HEAD_IN`), hips at most 0.3 above the carrier's shoulders.
- Failed: carrier arms up to the rider's feet (swing 150, elbow 125). The shoulder skin of the new mellow creases in dark folds; with preserve volume on it also bulges. Arms are limited to swing 95, elbow 105, and the hands no longer reach the feet.
- Preserve volume on / off, looked at in grey: straight raised arm (high five, 147 degrees, no elbow bend) 0 pixels differ; approved run on the old models 782 of 518 400 pixels differ (thin edges at elbows and knees, no dent); bent raised arm: on is worse.
- Trap for test clips: a side camera on five friends in a row shows one friend. Stagger them 3.6 studs along the run and use `track_side` size 0.36, az 72 on kids_meadow; kids_track has bunting in front, baseplate is a walled room.
- Test clips and number tools: `bounce/tools/body_tests/` (`mk_run.py`, `mk_moves.py` write the clips bt_run and bt_moves; `bakeall.py` + `cmp.py` are the 0-difference proof; `nums.py`, `chk.py`, `chk_hug.py` print the numbers).
- Skinning: `use_deform_preserve_volume` is off (`kids_joints.PRESERVE_VOLUME`, env `KIDS_PRESERVE_VOLUME=1` for the old look).
- Soft-part capsules (`FLOPS`) and the foot weight band move with the head / hip height of an own body.
- Resting face: "happy" is a closed smile (close 1.0); "happy_open" is the old soft open smile. The bake stores face values (`act`), so clips with "happy" differ there by 0.7 and nowhere else.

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

## New bodies in a film (mellow_race2, 2026-12-23)
- Rerun `KIDS_AVATARS=<models> python3 bounce/tools/body_tests/fit_film.py <repo>` after every model change (mellow's final model too). It rewrites the plan from the body numbers: row at the ribbon, group hug, shot sizes, faces, `skirt_legs`, `arm_table`. Then `make_video.py check` and `grey`. `studio/reviews/mellow_race2/mkplan.py` is older than the plan: running it wipes these edits (fit_film restores them).
- Swing, own bodies (`moves/swing.py` `OWN`): sit on the thighs, the hand MIDDLE holds one fixed rope point, the elbow is solved, the lean shrinks until the arm reaches. Ropes: narrowest pair at least cheek + 0.1 that the arm reaches (shoulder + 0.90 x arm). moko and tali get 1.4 (were 1.5 / 1.9). Hand middle to rope: was up to 0.27, now 0.04 at most. lolo's gills (2.7 wide) fit no rope the arm reaches: do not put lolo on a swing.
- Trap: measuring the hand bottom ("fist") against the rope said 0.12 while the hand middle was 0.27 off. Measure the hand middle (`body_tests/pts.py` `handL` / `handR`).
- Trap: a check script without `KIDS_AVATARS` reads the OLD body numbers and reports faults that are not there.
- Tall friend bob (`flow.py` `TALL_BOB` 0.3): only the part of the bob above 0.8 x size is cut. tali run hip bob 0.75 -> 0.57 (steady 0.31, 5 % of the height), walk 0.55 -> 0.43. Other friends: no change.
- Row of friends: a straight row of four is 12.4 studs wide with ears and gills; a phone frame is 0.56 x its height wide, so each friend is a fifth of the height. Use a zigzag: moko and mellow in front, nubi and lolo 1.1 behind, x gaps 0.9 x (half head + half head) (lolo 0.75). Ears and gills go behind a neighbour, faces stay free. Row 8.8 wide, friends about 30 % taller on screen.
- Hands of neighbours: at rest a hand middle is 1.2 from the body middle, each degree of arm raise adds 0.015, bent elbows more. Straight row at 3.2: hands met already at the jump's own 14 degrees. `fit_film.py` sets the jump's `open` (new plan key, default 14) and `spread` per friend from the gaps. Now 0.6-0.7 between hand middles (was 0.12-0.17).
- Group hug (S25-S27): side friends at cheek + cheek - 0.1, `side_hug` with `"arms": "near"` for the middle friend, the rider with `piggyback` `"hold": false`, the next beat starts with `"on": true`. "climb to 1.9" left nubi standing on air with the head inside mellow's head.
- Arm limit table: `anim.arm_clear` finds `up` from the head box (hand middle may dip 0.10 into the box): nubi 70, moko 77, lolo 80, tali 96, mellow 100. Own bodies always; shared-frame friends only with plan `"arm_table": true` (approved films bake with 0 difference). avatar.json `arm_clear` still wins. Before: nubi's waving hand (99-104 degrees) sat under the hanging ear.
- Skirt: built hem share 0.95 splits the front hem into a step at every run stride (lolo S22, thigh about 35 degrees forward) and tilts it in the jump (S24). Plan `"skirt_legs": 0.3` (or `KIDS_SKIRT_LEGS`) moves the share back to the torso at load: even hem. Use it for a film where no skirt friend sits.
- Faces: "proud" has half-shut lids (36) and reads sleepy as a resting face. Resting face is "happy" (open eyes, closed smile).
- Grey video shows the eye pictures now (`KIDS_GREY_EYES=0` = old flat discs): gaze and lids can be judged in grey.
- Open mouth in profile: scan the bake for open-mouth faces with the camera 84-96 degrees from the facing; S01 had tali at 94 (az -56 -> -38).
- Failed: side cameras on a row of friends in a test clip (they hide each other, a tree stands in front); a `feet` close-up at size 0.24 on mellow's short legs shows only thighs (0.13 with `face_y` 0.35 works); neighbours' hands still meet in the S24 jump (mellow and nubi).
- Phone framing (second round): group shots are limited by the frame WIDTH. Size for a point target: 5.65 / frame height in studs. Stack friends in depth along the view (S01: camera az -66 along the start line, tali in front, four runners behind her) or zigzag them; a diagonal view of runners (S02 az -40, S03 size 0.36) may cut the nearest one.
- `face_y` on a point-target shot is not the head height on screen: 0.52 put the heads at 70 %, 0.30 at 33 %. 0.38 gives heads near the middle; look at a frame.
- Arm table, elbow: a lower `up` also gets a straighter elbow (32 - 0.8 x cut, at least 8). The bend pulls the hand toward the head: nubi's waving hand lay on the cheek at elbow 50, now it is out beside the ear.
- Failed in S27: tali behind lolo (lolo's gills cover her face: tali's face is at gill height, not above); tali walking straight to the group (through the ribbon). Now she hops over the ribbon and lands beside lolo; the five are 11.5 wide, so the last picture is at size 0.29.
- Failed in S01: az -62 aimed at tali put the camera inside a set piece (frame all beige). Aim at a point on the line and look at frame 1.
- Trap: tali turned 15 degrees to the S01 camera holds the popper in front of her own face. Yaw 0.
- Final mellow in the film (2026-12-23): `fit_film.py` with the final models gave check 0 at once; row -4.48 / -1.56 / 1.45 / 4.52, hug 2.70 and 2.72 away. Walk: slide 0.2 % of the height, planted 100 %.
- Jump arms in a tight row: what cannot open to the side goes forward (`jump` keys `open` and new `fwd`; kidjump adds `fwd` to the arm swing in the air). Hand middles stay 0.70-0.81 apart and the jump is not stiff.
- A talking friend who turns the head across the camera's 90 degrees: move the look target, not the camera. tali in S01 looked at lolo (105 degrees, face turned away); a point ahead of the runners [11, 12, 4] keeps her under 80.
- Trap: mellow has no neck. Looking down at the ribbon (nod 20) with the crouch (pitch 7-13) shows the top of the head from a camera above eye height. Keep the camera low (el 5) for mellow's jumps.
- Trap: two `make_video.py grey` runs at once on the same clip break the ffmpeg step. One at a time.
- **A hug must read from one still (VP, 2026-12-23).** A side hug to the front reads as "arms crossed on the own chest": turn the hugger 35-45 deg to the friend (`side_hug` `"turn": 40`), far hand on the friend's belly side, head half-way back to the camera. A rider behind a big head shows only a head on a head: `piggyback` `"high": true` lifts the chin just over the carrier's head and puts both hands on top of it (mouth and hands in view).
- **Cheer before the hug: sideways `arms.raise`, not `arms.swing`.** A forward swing seen from the front is a T-pose at best. Raise per friend (moko 80 for the straps, mellow 108 for the sleeves, others 125) for 0.4 s, then go in.
- **A friend who joins the last picture stands, and is all in or all out of the shot before.** tali's hop over the ribbon was cut by the S26/S27 edit and her legs vanished in the landing. Now she stands behind the ribbon, placed from the S26 frame width (half width + her half width + 2.0: with +0.5 and +1.2 a sliver of her still showed), and waves from S27's first picture.
- **A calm friend turns slowly: plan `turn` with `"dur": 0.45`.** The snappy turn takes 3 frames and reads as a whip on mellow. And a look at a friend BEHIND him shows the back of the head: aim the look at a point that leaves the face 3/4 to the camera (body -40, look point 65 deg round), not at the friend's real place.
- **No narrowed eyes before a gasp**: "determined" before it AND the lid dip of the staged `surprise` itself (ready phase) read as a glare on big eyes. Open "happy" straight into the surprise with plan `"dip": 0`. (First try changed only the face: the dip was still there in the consecutive frames.)
- **Background commands die at their time limit**: a full grey render needs a long limit; the render resumes per beat when started again.
- **Repaired dresses (body/f6) and the repaired mellow (f5b): plan `skirt_legs` is gone.** After a model swap with the same bake, clear `grey/segs` or the grey render keeps the old pictures (it re-renders only when the bake changes).
- **A plan `pose` without `"keep": true` relaxes the WHOLE body to neutral 1.6 s later** (plan_story, "held reaction poses relax"). A small head pose on mellow at 1.0 s dropped both hug arms at 2.6 s. Any pose inside a held hug or carry needs `"keep": true`.
- **Short arms in a hug (moko): turn more and stand closer.** At turn 40 and cheek distance the far hand stayed 0.95 short of mellow and lay on moko's own belly ("folded arms"). Turn 60, 0.3 closer, target on the friend's near belly side (1.1 x torso half, a little to the front), head tilted 6 deg away: 0.2 short = the hand lies on the friend. 0.55 closer put moko's head into mellow's.
- **A marker flag (2.6 high) that sweeps past a tracking camera crosses faces when the camera is at chest height and outside x 13.3.** Shot `"height": "high", "el": 9` looks over it: the pole passes under the faces.
- **Colour review of the hug (VP 2026-12-24): a rider behind a big head reads as stacked heads, and a far arm that ends on the own belly reads as folded arms, in colour even more than in grey.** The hug that passed the look: all in ONE row, cheek to cheek, `side_hug` `"arms": "lean"` (lean + near arm, far arm down), the middle friends `"arms": "near"` to each side. Everyone steps FORWARD into it (a pure side step needs a turn out and back; a slow root turn on the spot slides planted feet) and stays turned 8-35 deg to the middle.
- **Walk speed into a short step is per friend**: lolo at 3.4 slid a planted foot 4.5 %, at 2.6 none; moko at 4.2 took 4.8 steps a second.
- **Beat places after a walk must carry the arrival yaw**, or the friends snap to yaw 0 at the cut (fit_film `head_()`).
- **Looking at a low prop in a jump shows the tops of the heads** (no necks): look target `"ahead"`.
- **Sand: `sink` `"to"` = 0.9 x knee_z** (nubi 0.49). 3.0 buried him to the nose for 0.4 s.
- **Swing seen from the front: plan `"legs": "low"`** keeps the feet hanging forward-down; legs straight at the lens are two bare lumps on the overalls.
- **Background blur per beat: plan beat `"dof": -1`** (bake "dof", blender_render). The focus is the shot target; a friend far behind a prop target is soft.
- **Shot `size` on a point target with a zoom: check both ends**; S27 zoomed OUT from 0.25 to the fitted size and cut moko in its first half.
- **A hug on a phone needs three signs at once**: heads tilted 10 deg to the friend (`side_hug` `"tilt": 10`; the 3 deg body lean alone is not seen), eyes shut in a smile for about 1 s across the cut (face "blushing": closed eyes with soft brows), and one hand of a long-armed friend visible on the middle one's belly side (`"arms": "both"` for lolo; short arms keep `"lean"`).
- **Hiding a friend for one shot: `show` at the cut time** (`{"do": "show", "at": "w3-0.1"}`) and place them at the final spot. A far waiting place made the last picture wide and still left a sliver at the edge.
- **Failure: a hidden friend showed two floating eyes.** kids3d FaceCtl sets hide_render of eyes and lids every frame after the visibility pass; blender_render now hides the whole collection again after the face when `vis` is false.
- **Last group picture: fit the width to the row plus 0.9 studs, `face_y` 0.585**: feet land at about 0.73 of the height, just above the caption (0.77). face_y 0.52 left the lower half empty.
- **After a jump toward the camera the row is wider on screen**: fit a held shot to the landing, not to the start (S24 0.24 -> 0.212; moko and lolo's gill were cut after landing).
- **A new voice moves the words**: shift the actions tied to a word by the same amount (S24 jump 0.18 s earlier) and hold the eyes open through the jump (`eyes_open` 0.85-2.1 s); a talking face ends when its word ends (beat 0: 0.9 s).
- **`splash` `"gain"`**: a splash far in the background plays at 0.3 (default 1.0).
- **Sun check (toon3d, sun -38)**: only a camera near az 170-180 on a face gave a dark face (beat 16, `sun_az` 134). az 200 on nubi (beat 3), az 26 and 52 (beats 12, 14) show lit faces; az -168 (beat 13) shows a back.
- **A wider head with gills needs room at every edge**: after a model change look at the first and last frame of each shot with that friend at a frame edge (S02, S03, S24 were cut by lolo's new gills).

## One Sled (film 2): sled and hill

- **Plan before Blender**: `studio/reviews/one_sled/stick.py out.jpg one_sled --beats 0,1` draws blobs and prop boxes through the baked camera (no Blender, seconds). Enough to judge who is in the picture, how big, cut at an edge, which way a face points. It caught a friend filling half the frame beside the camera and three shots with a friend cut in half, all before the first grey render.
- **Riding friend and `follow`**: a friend seated on a prop moves by a layer, not by root keys; the follow camera now reads `ride_fn` (set by `sit_on_prop`). Before, the camera stayed at the start and the check said BACK or nothing at all. The same for `on: "prop:sled"` with `follow`: the camera follows the prop's path.
- **A fall that carries over a cut**: the next beat must open with the friends already down: `{"do": "sit", "on": "floor", "seated": true, "at": 0}`. Better still, let them stand up inside the beat of the fall (`stand` at the last words) so the next beat opens standing; a get-up plus a walk in one 3 s beat gave foot slide.
- **Stepping onto a sled seat from beside it**: stand 1.5-2.6 studs from the sled's middle line (rail at 1.4 plus the body). The sit now takes longer when the seat is more than 1.3 studs away (0.4 studs a frame); before it crossed 2 studs in two frames and read as a jump.
- **Walking up the hill** (`climb` plus `walk`): the gait check subtracts the raised floor, else it reports 100 % in the air.
- **Three in a row for the camera**: put them on a line across the camera's view (direction = camera az + 90), 3.8-4.2 studs apart; a line along the view stacks three heads on each other.
- **Three on one sled**: a camera straight ahead of the sled hides the two back faces behind the front head. 35-50 degrees to the side shows all three.
- **Pulling a sled together** (`sled_pull`, `tow`): the leader 0.9 further ahead and 0.3 to the side, pull speed 2.6, or the bodies overlap and feet slide.
- **Second plan (2026-12-24), new verbs in `bounce/moves/sledplay.py`** (its docstring is the manual): `hold_on` (fist stays on a point of a prop, a friend, the own lap or the world), `tug`, `plop`, `scoot` / `seat_at`, `curve`, `laugh`, `puff`. Only plans that use them change.
- **"check: 0 problems" says nothing about hands.** The first plan passed with pullers holding air. `studio/reviews/one_sled/hands.py` prints how far each holding hand is DRAWN from its place and every frame-to-frame jerk; run it before looking. It found a hug with both arms out to the sides: the face-clear rule of the arms (`clear_arms`) turns a high reach outward. Hug at the waist (shoulder line - 0.4 to - 0.75), body lean under 10 deg, and scoot closer instead of leaning.
- **Short arms decide the staging**: a grip must be within 0.95 x arm (pipo 0.94, miso 1.06, tavi 1.23) of the shoulder. Feet close to the thing, body hanging away from it = a pull; feet far away = a friend dragged along (give `tug` the same `left` / `right` as `hold_on` and the lean follows the sled by itself).
- **Tug of war reads by turns**: one hangs back 25 deg while the other is upright, change on every "pull", nose of the sled +-4 deg. All pulling at once looked like standing still. Pullers half turned to the lens (66 deg from the nose), the third face in the gap, lens 14 deg up.
- **A stiff rope does not fit a hill**: `sled_yoke` + `sled_rope_a` + `sled_rope_b`, laid end to end from fist to fist on every frame (mkplan.py `hill_walk`).
- **A climb reads from the side**: lens 60-66 deg from the walking direction, only 4-7 deg up, on the free side of the hill, where the ground is steepest. From the front or from above the hill is flat. Smallest friend first, tallest last, looks aimed past the lens side.
- **A look without `until` is taken over at the next speaker** and the face turns away in the middle of a line. mkplan.py gives every `look_at` an end after the beat.
- **A hop closes the eyes until the next `face`**: set `happy` again 0.4 s later.
- **Sled on snow**: rest height and pitch come from both runner ends on the slope function (mkplan.py `lie`), not by eye; the old table was 0.3 under the snow at the foot.
- **Fast stills**: `studio/reviews/one_sled/look.py out.jpg 5:1-49/3 6:2,8` merges beats into one Blender start (about 75 s for 25 pictures). Snow puffs show only in ranges with step 1.
- **A big head dives when a small friend sits down** (body 36 + nod 41 deg for one frame): `{"do": "soft"}` over the 0.75 s of the sit.
- **Round 3, hands on a rope**: put every puller on the FAR side of the rope and hold with the near hand; rope and hands are then between us and the bodies. Friends on the near side hide the rope behind back and backpack.
- **Lean more on a walk: `bow` (bends from the hips), never a `torso_pitch` curve.** The curve turns the whole body and lifted the feet 0.4 off the hill, which the old check did not see.
- **Feet on a hill: `feet_tilt` with `"line"`** (heights of the snow). Each foot is solved to the snow under it, and the check then measures against that snow. Order in the plan: walk, `bow`, `feet_tilt`, `hold_on` last. A tiny change of the speed or of a spot shifts the step pattern: run the check again after it.
- **Tug with open faces**: stand on the two sides of the front roll, near hand on it, `tug` `"aside"` leans away sideways, other arm out for balance. Pulling backwards from the front showed two backs.
- **Three heads on one sled**: a camera at the side alone still stacks them. Move the seats 0.7-0.8 out of line alternately, lean the bodies apart, lens 20 deg up, and give each of the last shots its own angle.
- **Help up reads in three steps**: hand offered and still, hands join, then both `rise` together over 0.5 s. The helper stands 2.7 aside.
- **Look back from a seat**: the look target straight behind gives no head turn. Share it: root 20, `torso_twist` 56, `head_turn` 70, and hold it 0.5 s before the word.
- **The middle one of a pulling row bends less** (14 deg, the others 22), or the face dips behind the backpack in front.
- **`feet_off` for seated friends**, or the foot shadows stay on the snow under the sled.
- **A thing hidden in the middle of a grey render stays in the picture**: Workbench does not see `hide_render` set by the frame handler. Move it away (z -60) as well. Found only by enlarging frames after "0 problems".
- **Seated hug, three heads**: the hugger 0.3 to the side of the friend in front and body almost upright; closer or leaning puts one head into the next one's eye.
- **Cuts in numbers: `studio/reviews/one_sled/cuts.py`** prints how far body, head and hands jump at every cut. Repair: `{"do": "flow_in"}` opens the beat in the last real pose of the beat before (after `tug` / `bow`, before `hold_on`). Six cuts went from up to 47 deg to 0.
- **Through the sled: `studio/reviews/one_sled/through.py`** lists frames with a foot inside the deck. Stand 1.9 off the rail, then hop; a short `root_z` lift (0.5) for a hop from close by.
- **Turning round between two shots**: open the second one with the last 0.45 s of it (24 deg, a friend pushes from the side in walking direction), so left and right do not flip without a reason.
- **A long snout needs more than one arm of room**: 0.6 more rope cured what a lifted head did not. Look at tails too.
- **Shot `side`**: bigger = the friends move to the RIGHT in the picture.
- **Dark crescent beside a foot in grey** = the grey foot disc under the flat yard mesh, not in colour. Nothing to repair in the set. A single colour still: `ENGINE=toon SAMPLES=8 look.py out.jpg 2:34`.
- **Seat height is a number to check, not a look.** On a tilted sled, a "keep the feet on the hill" step that goes on after the hop lifts the seated friend 1–2 units above the deck. End that step at the hop (`until`), and let a scoot along the deck go down or up with it. Check hip height over the deck: about 0.6–0.9 for a seated friend, the same before and after a cut.
- **What goes through what: `studio/reviews/one_sled/pierce.py`** (real posed meshes, no pictures drawn; about 2 s a frame). It measures hands in 7 places BETWEEN two frames as well, and every friend's hands in the own belly and head. `buried 90%` = the hand has vanished; `seen` = the camera sees the place. Run it over ALL beats after every round: faults of older rounds turn up too. Up to about 0.25 is a press. Look at the deeper ones enlarged. `GAP=miso:snout:pipo:backpack` gives a free distance in numbers. It does not know the set: a snow ripple lay in the sled's lane, found only in a colour still.
- **Pipo's wings are short and the belly is wide**: a wing that lies on the belly needs its hand at y 0.8 or more from the shoulder (`["pipo", 0.8, 0.8, -0.4]`); with 0.6-0.7 the elbow sinks in and two round knobs are left. The far hand cannot reach across the body to a grip on the other side: keep it as a fist before the chest.
- **A hand that comes round a friend who also moves a wing**: the wing goes to its final place first, from the first frame, and stays; the hand ends on the side the wing has left.
- **A hand that must change its place while the sled or the body turns** goes by the own chest first (`HOLD` to a point before the chest), then to the new grip. Straight across, the arm flips over for one frame.
- **A rope that ends in a fist**: make the rope reach the fist at the DEEPEST lean, and let the hand follow the knot. A knot that is right only when upright floats off the hand at every pull.
- **A scenic wide of a walk**: a standing camera on a point of the hill (`on: {x, y, z}`), the top of the slope inside the frame, the friends about 1/4 of the height, faces three-quarter to us, wide lens from inside the near trees. The same spec in the next beat's first shot carries it over the cut of the beats; that beat then opens in the same place with `flow_in`.
- **Crossed thin lines on a flat run-out in grey** are the grey picture's outlines; two sets of six consecutive colour frames showed none.
- A re-spoken voice (`captions.json` in the clip folder) moves the word ENDS: compare each `talk` window with the new end of the spoken words, or the mouth goes on over "says ...". The grey picture now shows these caption times too.
- **Feet of a seated round friend are inside the belly.** On the way up they come out through its sides: turn the toes down (`legs_foot` -70) from the start of the rise until the feet are below the belly, then flat. **Heads pressed together in a hug:** outward hardly helps; move the one behind back along the seat, but only half way (too far = no hug). Hug with the arm NEXT to the friend: the far arm is too short across the own chest and reads as folded hands. No twist towards the friend (it takes the near shoulder away), and measure that the hand really touches: at full stretch it can hover 0.2 beside the belly and look right from the camera.
- **"Seat at floor height" in the bake is not the drawn seat.** The lowest point the bake counts with can lie 0.3 to 0.4 below the real skin, so a friend who sits on the ground hangs in the air although the number says 0. Measure the posed skin: `studio/reviews/one_sled/floor.py 6:33` (no picture drawn). Good on snow: seat 0 to 0.05, heels -0.05 to -0.2. `plop` has `sink` and `legs_down` for it, and `seat_shade` puts a soft dark spot under a sitter; its `z` must be above the snow skin (0.056 in kids_snow_hill), else it is there but hidden.
- **A long shadow across a sitter's feet reads as floating too.** Give that beat its own `sun_az` so the neighbour's shadow falls behind.
- **An empty thing that slides away**: under one own length a second it creeps. One length a second reads as sliding and is not scary. The way must go on over every cut (two shots with "their own stretch" sprang back and both reviewers saw it): if there is no room, move the goal further off in that beat, not the thing back. A jump belongs exactly on the first frame of the new shot: prop keys are rounded to whole frames, so a key between two frames shows one frame too early.
- **Cut in with a size step of at least 1.5 or an angle step of 25 degrees**; 10 % larger from the same side is a jump.
- **Sad, not cross**: only the shoulders sink (torso 5), the face stays level or up (nod -8, not 15), camera at eye height (el 3). A look at the ground bows the head too. From above a lowered head hides the inner brow ends and turns "sad" into "angry". Happy faces under a high camera: chin up 10 to 18 degrees.
- **A rope two friends pull**: short stiff pieces that slide over each other between the fists (`one_sled/rope5.py`), never one stretched piece (it gets thick and thin).
- **A friend who sits down sad**: `plop` with `"gentle": true` (one drop of 7 frames, one squash). A round friend with short legs shows no feet when seated: `"foot": 78` lays them flat ahead in a V. Bends of a `curve` do not reach a `plop`: it writes the legs itself.
- **Quarrel faces**: `cross` / `cross_talk` (half of `determined`, no smile). `determined` has a small smile in it, and the cat's `talk` mouth always smiles.
- **`sad_low` + `LOOK(only="eyes", up=-24)`**: pupils down without the head going down; the lid follows the pupil, so the face has a higher lid to start with. Half-shut `sad` lids looked sleepy.
- **After changing a beat, compare the bakes of its neighbours**: `flow_in` takes the last pose over, so a stronger pull in beat 4 changed the approved beat 5. End on the old pose.
- **A sled that leaves from under a friend**: `plop` with `"off"` only after the tail has passed the hips, plus `"legs_up": [30, 0.16]` so the feet slide off over the boards and come down behind them. Run `pierce.py <beat> STEP=1 SUB=1`: stills hide it, the boards cover the legs that go in.
- **Looking back over the shoulder**: a `look_at` point more than 150 degrees off the hips counts as straight ahead, so the head swings the WRONG way. Keep the point under 147 degrees. `flow_in` has `"keep": {...}`: an approved beat keeps its old opening pose when the beat before it changes.
- **One-frame jumps**: `python3 studio/reviews/one_sled/jumps.py <clip>` lists every body, head, hand and foot that moves far in one frame between calm ones. Run it on the grey, before anybody looks: frames picked every 5th hide such a jump. Usual cause: two keys closer than 0.1 s with different values (end of one pull, start of the next).
- **Standing up from the floor: `"rise"` with `"planted": true`**: soles flat on the ground all the way, the body is carried by the ankles. Without it the feet of a friend with short legs hang in the air.
- **`curve` "at" 0 misses frame 0 in beats that start between two frames** (the pose snaps on frame 2): write "at" -0.1.
- **One sun through a scene**: a beat with its own `sun_az` between two beats without it shows as shadows that jump sides at both cuts. Seats that seem to float want `seat_shade` ("dark" 0.55, with `feet_off`), not another sun.
