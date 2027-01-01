# Film 6, "The Sparkly Footprints": first picture tests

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
- Run from the repo root: `OUT=<dir> LOCK=<lock> studio/know-how/props-tools/sparkly/go.sh <group> 360x640 12`, then `SPARK=<group> python3 bounce/tools/sparkly_sheet.py <dir>/<group> sheet.jpg`. Groups: prints1, prints4, flower, blocks, glide, evening. Always set `SPARK`.
- `feet.py`, `slice.py` and `mkfeet.py` are the record of how the soles were measured. They were moved here after use and not run again from this folder.
- Prints are real cuts in the snow, fixed per render. The film needs separate grounds before and after the petals appear (shot 20 on).
- The flower build reports 36 crossing print edges. Nothing shows in the picture.
- Tree, branch, lights, bag and strap are blocks.
