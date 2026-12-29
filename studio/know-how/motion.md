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
- **A hug with big heads: `side_hug` `"arms": "front"`, `"turn": 25`, `"wrap": 0.35`** (2026-12-24). The heads keep the bodies 2.6 apart, so the far hand always ends on the own belly. The NEAR arm reaches the friend's tummy from the front and shows on the jumper. Huggers stand 0.5 nearer the camera than the hugged one.
- **A friend on the sandbox sand at the start of a beat needs `{"do": "climb", "to": 0.55, "dur": 0, "at": 0}`**, else the legs are buried. Start a jump into the box outside its boards.
- **A leap over a board: a short `run` leg first, then `leap` with `"at"`.** A leap alone uses its first 40 % as a run-up on the ground, straight into the board. Read `feet` per frame in bake.json: every foot must be above the board top before it crosses (beat 10: 1.4 against 0.9).
- **Hug that shows on both sides: huggers 0.9-1.0 in front of the hugged one, `"turn": 36`; a short arm that cannot reach the body lies on the friend's arm (`"hold": "arm"`). Start `side_hug` only when the walk has arrived**, or it is aimed from the wrong place (`HUG_DBG=1` prints the gap).
- **`sway` keeps a held hug alive; `turn` with `"steps": 4` turns a friend round on small steps.**
- 한 포즈가 컷을 넘어 이어질 때(포옹): 앞 비트 마지막 프레임과 뒤 비트 첫 프레임의 관절 각도를 숫자로 비교한다. `side_hug`의 `"settled": true`(둘이 멈춘 자리로 조준)와 `"legs"`(앞 비트의 자세 차이를 더함)로 1도 안에 맞춘다. (2026-12-24, 멜로 10차)
- 짧은 팔 셋이 겹치면 팔 하나는 내린다(`"far": "down"`). 앞뒤 순서는 깊이 숫자로 확인한다.
- 뛰어올라 그네 타기: `swing`에 `"lead"`, `"up"`, `"push": "forward"`. 꼬리가 판 밑으로 나오면 `"tail"`과 `"lean"`.
- `hop`은 얼굴을 눈 감은 "joy"로 바꾼다. 눈을 뜨고 뛰려면 `"hop_face": "joy_open"`.
- 검사 전에 KIDS_AVATARS를 꼭 준다: 빠지면 다른 몸으로 재서 걸음 수·발 미끄러짐이 틀리게 나온다.
- 팔끼리 뚫는지는 장과 장 사이까지 잰다: `bounce/tools/arm_check.py <클립> <구간>` (장마다 16번, 모든 짝). 짧은 팔끼리는 때를 늦춰도 안 되고, 한 팔을 친구 등 뒤로 보낸다(`side_hug` `"arms": "back"`). (2026-12-24, 멜로 11차)
- 그네 줄 사이로 뛰어들 때는 두 손을 가슴 앞에 모았다가 앉은 뒤 줄을 잡는다(`swing` `"tuck"`).
- **Hill: plan `"ground": "hill"`** (moves/hillplay.py) reads the grass under each foot every frame. A foot high in the swing may leave the run pose only a little (else the leg solver flips over in one frame); a planted foot must be exact. Hips ride lower only when standing or walking (lower in the run = the swinging foot scrapes the hill and counts as extra steps). (2026-12-25, giant cookie)
- **A contact on the first word of a line (Bonk!, CHOMP!)**: the last 0.3-0.5 s of the line before already shows the next picture with the thing arriving, same camera, no cut on the hit.
- **Whole prop -> bitten prop at the cut**: roll a multiple of one turn (2 pi r) in the beat before, so chips and bite stand right at the swap.
- **A ball hit by a wide wheel**: pop it up AND 1.5 studs toward the camera in 0.2 s, so it passes in front of the wheel, not through it.
- **Wide on the hill from the foot side (az 70, fov 40, target x 10)**: resting friend near and right, runners far and left, whole slope behind. From az 45-60 with a long lens a camera-side tree covers the path.
- **"over" in a plan shot is the END time of the camera move (from the shot's start), not its length**; smaller than `lead_in` = the move runs backwards (line 19 zoomed in instead of out).
- **A bite that reads: whole prop's rim 0.4 stud inside the open mouth for the last 2-3 frames, bitten prop on the frame the mouth shuts**, camera 14.6 studs high from the side, then pull out to 18 so the whole thing is seen standing. Judge roll and bite height only in the grey video: look.py stills do not turn the wheel right.
- **Runners from behind and the side: az -44 to -50, head turn -20 more and chest twist -12 toward the lens** = profile and calling mouth show, and what they chase stays in the picture.
- **Group far away in a tall picture: high camera (el 25-28)** spreads friends who run behind each other, and drops a tree near the lens out of the bottom.
- **The run's stop throws the left arm 30 degrees in one frame**: a `curve` of -34 on that one frame, gone after three, keeps it under 20.
- **No blink within 0.27 s of a cut**: `eyes_open` round every cut (mkplan does it for all friends).
- **A piece of food in the hand (film 3)**: solve its place once per friend from fist to lips (`reviews/giant_cookie/eat.py` SOLVE=1, stored as `grip_by` in propinfo) and lean its top 60 degrees to the viewer: edge-on it reads as a bun. When the hand lowers, straighten the elbow about 30 degrees over 2 frames FIRST, then swing down: straight down goes through the chin. "Nearest distance to the lips" hides that: measure the depth inside the head.
- **Mouth against hand**: the mouth needs 3 frames to open, so open it 0.2 s before the bite touches and shut it as the hand leaves.
- **`hold` starts at 0.017 s**: the hand was empty on frame 0. `"carried": true` now holds from before the beat.
- **A prop with `show` = the cut time appears one frame before the cut**: round up to the first frame of the new shot (mkplan `SHOW`).
- **Mellow's very big mouth** = face `"big_joy"` (opens 0.4 s, shuts in 2 frames, only film 3 line 13). Lean the body back 8 degrees and the head 5, not 16 and 14: further back the eyes look half shut.
- **Same friends on both sides of a cut**: 30 degrees of camera turn, or a clearly other size or height; under 20 degrees at the same size it jumps.
- **A `curve` that starts in the middle of a beat starts at 0**: a first key of [0, 20] throws the arm 20 degrees in one frame (Tori's square, line 19). First key [0, 0]. `studio/reviews/one_sled/jumps.py <clip>` finds it.
- **A sit springs the body upright in one frame** (forward lean cut off by `soft`, then the rebound): head 8 % of the width. A `curve` on torso_pitch/head_nod with keys on whole frames (n/24) opens the bow over four frames; the bump after it stays (One Sled beat 15).
- **Puffs of round balls**: `"quick": true` and `dur` 0.62 instead of 0.75, or the last lone balls hang in the air for 5 frames.
- **A big disc that falls flat**: tip it over its lower rim away from the friends, 5 degrees of wobble first, power 1.8 so it starts slowly, one bounce of 5 degrees; puff only at the rim. The next shot must start from that very place (mkplan `tip(90)`).
- **Danger reads by crossing the picture, not by speed on the ground**: rolling toward the lens it stands still on the screen. Turn the camera until it crosses a quarter of the picture in the line.
- **Pushing in over a cut**: same framing at both ends of the two moves (out until f922, then in), else it reads as a second cut.
- **Chewing without a cheek shape** (`chew`): closed, "o" and a small slit, nod, tilt and small squash, 3 times, then lids half, then eyes.
- **A line about the heart of the story and a big prop action do not share one shot**: words close (the speaker a third of the picture), cut on the last word, two frames still, then the action wide.
- **Places for friends round something that falls**: let a small search place them (distance to the landing disc, gap on the screen between friend and falling thing, nobody half cut in the close shot); by hand it took three grey rounds.
- **Stills of rolling props**: `look.py` now rolls them over the whole beat ("rolled" in sets.py). Before 2026-12-26 it did not: chips and bites in older stills are turned wrong.
- **`zoom_in` without `to_size` ends at "close"** (very near). Always write both sizes.
- **Close smiles for a group in a tall picture**: glide sideways past two at a time (24 degrees of turn, 1.1 s), then the wide picture last.
- **Two tools at once**: never write plan.json while a check is loading it.
- **Foot shadows on a hill need two tilts**: ahead AND across. With only the first, a friend standing sideways on the slope got a disc cut off by the grass (hillplay `feet_across`, 7th value of the baked feet).
- **A glide past faces ends on whole faces**: two complete and the third fully out; stopping "a bit earlier" left two half faces.
- **The first frame of a line may lie up to 0.04 s BEFORE its start** (words are not on whole frames): anything `at: 0` (curve, look, pose) is missing on that one frame and the body pops. Begin at -0.05 (walking_rock mkplan `PRE`).
- **The kids jump lets go of the arms 0.6 s after the landing with 14 degrees left**: a `curve` on arms_raise takes them over on that frame (the arms run 2 frames behind: put the keys 0.083 s earlier).
- **A small second bounce = `hop` with `"soft": true`**, not a low jump: the jump tucks the legs in one frame, so under 1 stud high the body pops half a stud. Hop + `curve` on root_x/root_y = a startled little hop back (better than `backwards`, whose feet slide).
- **On the ridge keep runners within 1.6 studs of its middle line**: beside it the ground falls away, the feet slide 10-20 % and the steps flutter.
- **Two friends listening to a big thing: put them behind it, camera in front, 15-36 degrees up**: both faces look over it at us. At its sides one of them always leaves the tall picture or shows the back.
- **Across the path from the camera**: friends who watch somebody on the path stand on the far side, bodies turned to the lens, and only the head turns to them.
- **"Sorry" reads with the body to the one who is asked, the face three quarters to the camera, hands together, and no `look_at`** (it turns the face away). Then a cut to the kind face.
- **An ear on something: bend SIDEWAYS** (torso_roll 26, torso_pitch 10, head_tilt 24, all to the side of the thing). A bend to the front is not seen from the front: 32 degrees looked like standing. For the close shot stand beside the thing, camera 22 degrees to that side; the second friend 3.5 studs further back.
- **Two `face` verbs of one friend at the same moment: only one is seen**, the later name in the alphabet ("wide" beat "talk", so the asking friend kept the mouth still). `check` finds it now (motion_check `two_faces`).
- **Something lands on a word: count back from the landing**, not forward from the throw (rock act `"throws": [["L7w5", high, air]]`): the top of the flight falls on the word before.
- **Both arms reach forward while running**: arms_swing at most 56. Over 57 the engine turns the lift into arms out to the sides. Go there in two poses (first elbows bent 62 at swing 36, then straight), or the elbow snaps from the run to the reach in one frame.
- **A friend jumps down beside another who sits: `"spread": 0.4`** in the rock's `jumps` keeps the arms narrow on landing.
- **Speakers live in one table** (walking_rock mkplan `SPEAK`): mouths, nods and faces come from it; every other time hangs on a word or on the length of the line.
- **A face name that the models do not have ("shout") is drawn as a shut smile, without a warning**: `check` lists it now (motion_check `no_such_face`). A worried call = `worried_talk`; worried and silent = `concern`.
- **A friend who looks at somebody beside the path**: for the close shot put the camera near the line of that look (line 17: az -8), eyes and half the head turn (`head` 0.5); from 40 degrees further round it was a pure profile.
- **A close shot of the second friend next to a tall prop** (line 10): turn the camera to the other side until the drum leaves the picture, not closer.

## 친구가 직접 말하는 영상 (4편, 2026-12-28)
- 대사는 `voice_lines.json` 표 하나가 전부다. 한 줄을 바꾸면 `audio_tools/dialogue.py`를 다시 돌리고 `mkplan.py`를 다시 돌린다. 목소리, 자막, 입, 동작이 모두 단어에 묶여 있어 따로 고칠 것이 없다.
- 말이 끝나고 다음 말까지 0.1초인 대화에서는 점프할 시간이 없다. 점프는 컷 앞에서 이미 시작한다 (`jumps`의 `at`은 0보다 작아도 된다): "Coming!"에 이미 뛰고, 첫 "boing"에 떨어진다.
- 말 한 줄 안에서 컷할 때는 `to_next`: 뒤쪽 단어 몇 개가 다음 장면으로 간다 ("Shh..." 얼굴, "listen." 귀 대기).
- 짧은 팔은 얼굴 옆으로 들면 볼에 가려 안 보인다. 주먹 자리를 `gesture._fist`로 재고 몸 앞(y 1.1 이상)에 둔다.
- 말하는 친구에게 `look_at`을 안 주면 엔진이 듣는 쪽으로 고개를 돌려 옆얼굴이 된다. 말하는 줄에는 늘 준다.
- 긴 "shh"는 둥근 입이다 (이 앞에는 웃는 실눈 입이었다).

## 4편 회색 4차에서 배운 것 (2026-12-28)
- 컷의 첫 프레임과 끝 프레임은 `studio/reviews/walking_rock/ends.py`로 본다: 누가 컷 없이 사라지거나 나타나거나 튀면 말해 준다. 사라지기(`hide`)는 컷과 같은 시각에 둔다.
- 사과하는 얼굴이 상대 볼에 붙어 보이면 몸을 옮기지 말고 보는 점을 옮긴다: 상대 코앞이 아니라 그 옆 1.5스터드, 카메라는 정면에서 8도. 두 눈이 다 보이고 틈이 생긴다.
- 카메라를 돌리면 뒤 친구의 얼굴이 반만 남는지 다시 본다. 반 얼굴이면 그 친구를 옆으로 1.5스터드 옮긴다 (컷 뒤라 튀지 않는다).
- 아래를 보는 눈은 고개까지 숙이면 화난 눈이 된다. 몸만 20도 숙이고 고개는 16도 들고, 눈만 아래를 본다 (`look_at` head 0.05).
- 소리와 입: "Boing"처럼 막힌 소리로 시작하는 말은 `mouth_early` 0.12초로 입을 먼저 연다.

## 4편 회색 5차에서 배운 것 (2026-12-28)
- **컷에서 자세를 바꾸는 커브는 한 프레임 늦게 온다.** `at 0`으로 시작하는 커브의 단계 시각은 T가 아니라 `T − PRE`로 쓴다. 늦으면 새 컷 첫 프레임에 앞 자세가 남는다(고개, 사라져야 할 친구).
- **컷과 함께 시선을 바꿀 때**는 `LOOK(..., 컷−0.005, speed=60)`. 빠르기 20 이상이면 머리와 몸도 늦지 않게 따라온다.
- **한 친구만 잠깐 화면에서 뺄 때**는 hide/show 대신 자리를 화면 밖으로 옮긴다. 뒤에 show가 있으면 그 장면 처음부터 안 보인다.
- **얼굴 겹침은 바뀐 컷의 모든 프레임을 보고 판단한다.** 스틸 두세 장에서는 첫 프레임의 겹침이 안 보였다.
- **화면 가장자리는 색 그림으로 한 번 더 본다.** 회색에서는 눈이 가장자리에 붙은 것을 놓쳤다. 도구: `studio/reviews/walking_rock/still.py`.
- **서 있는 발이 혼자 튀면** 멈춘 자리를 0.2쯤 옮겨 본다. 걸음의 끝과 자리가 안 맞을 때 생긴다.
- **색 그림은 영화와 같은 설정으로 뽑는다.** `blender_render.py`의 기본은 움직임 흐림 0.5이고, 영화(`run.py`)는 0이다. 색 그림에서 두루만 흐려 보인 것은 초점이 아니라 고개를 돌리는 중의 움직임 흐림이었다. 이제 `still.py`는 `--blur 0`으로 뽑는다.
- **가까운 얼굴 뒤로 물건이 삐져나오면** 그 장면에서만 뺀다: 바위 장면의 `"drum_out": [[시작, 끝]]`.

## 4편 색 미리보기에서 배운 것 (2026-12-29)
- **비탈에 선 다리가 한 프레임씩 튀면** 그 장면에 `"hill_legs": "calm"`을 켠다 (`moves/hillplay.py`). 끄면 전과 똑같이 나온다. 켠 장면은 처음부터 끝까지 다시 그린다.
- **달려와 멈추는 동작이 다음 대사(다음 비트)로 넘어가면** 다리가 거기서 툭 바뀐다. 비트가 끝나기 전에 멈추게 0.4초쯤 일찍, 조금 더 멀리서 출발시킨다.
- **목소리를 바꾸면** `lips.json`과 `audio/vo.wav`를 함께 바꾼다 (입 크기는 소리 크기에서 나온다). 승인된 컷을 지키려면 `timings.json`은 그대로 둔다. 먼저 복사본으로 굽고 비교한다: `DATA=<복사본> colour.py`.
- **반쯤 감긴 눈이 옆이나 아래를 보면 짜증 난 얼굴이 된다.** 졸린 친구는 하품까지 눈을 감긴다 (`rocks`의 wake에 `"shut_until_yawn": true`). 가까이 앉은 친구나 북을 보게 하면 눈꺼풀이 내려오므로, 웃는 장면에서는 카메라를 보게 한다.
- **손에 든 막대는 얼굴 앞을 지나는지 색 그림으로 본다.** 입 가까이 있으면 문 것처럼 보인다. 고개를 카메라 쪽으로 돌리면 손과 막대가 함께 얼굴 밖으로 나온다.
- **자막은 말하는 얼굴이나 하품을 가리지 않게** 낱말마다 높이를 정한다 (`join.py`의 LOW). 웃기만 하는 때에는 말이 끝나고 0.3초 뒤 지운다 (DONE).
- (4편, 찢어진 입술 2026-12-29) 말하는 클로즈업에서 입술이 찢어져 보인 원인은 셋이다. ① 거의 다문 입(close 0.6~0.97): 다문 얼굴 덮개는 이미 꺼졌는데 접힌 입술이 서로 뚫는다. 입을 열고 닫는 한 장짜리 중간 그림이다. ② 소리의 반쯤 벌린 입: 혀가 아랫입술 위로 밀려 나온다. ③ 크게 벌린 입의 옆 가장자리: 살과 입안 색이 성긴 삼각형 하나 안에서 만난다(모델). ①②는 plan 맨 위 `"lips_clean": {"shut": [...], "half": ["sori"]}` 로 없앤다(core/lipsync.py clean). ③은 tools/lip_edge.py (캐릭터 팀 제안, "tuck" 키는 건드리지 말 것: 다문 입에 흰 점이 생긴다).
- 걱정하는 얼굴로 달릴 때 다문 입만 살짝 웃게: 비트의 `"speech": {"rest_smile": 0.35}` (눈과 눈썹은 그대로).
- 그늘 속 덤불·꽃이 비쳐 보이는 것은 투명이 아니라 한 가지 색으로만 칠해지기 때문이다. 세트 재질에 `m["form"] = 0.3` (아래를 보는 면이 어둡다, 구름·언덕은 빼기). 큰 덤불은 카메라에서 광선을 쏘아 어느 것인지 확인한 뒤 BARE 로 뺀다(자리를 비워 두면 다른 식물은 안 움직인다).
- 자막이 얼굴에 걸리면 자막을 내리지 말고 그림을 올린다: 샷의 `face_y` 를 0.5 → 0.36 으로 하면 시점과 크기는 그대로, 화면 전체가 14% 올라간다(4편 S20).
- 완성본은 `studio/reviews/walking_rock/final.py out.mp4` 한 줄: 계획·코드·모델의 지문으로 새 폴더를 만들어 옛 그림이 섞이지 않는다. 720x1280 에서 표본 8개는 한 장 25~34초, 16개는 37~45초(+ 켤 때마다 약 18초). 16개면 소매와 눈썹 그늘의 알갱이가 거의 없어진다.
