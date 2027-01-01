# Film 6, "The Sparkly Footprints": storyboard in words

VP: 92, PASS on 2026-12-29, with all the VP's fixes and simplifications put in (`studio/reviews/vp/2026-12-29-sparkly-footprints-storyboard.md`). Follows `dialogue.md`, approved by the CEO (23 lines), no word changed. **25 shots**, 48.8 s. The VP took out shot 21. The other shots keep their numbers, so the review still matches. Films 4 and 5 come first.

**Brought up to date on 2027-01-01** after the picture tests, the vice-president's changes (`studio/reviews/vp/2027-01-01-sparkly-tests.md`) and the voices. What a shot says under "2. The shots" holds unless this table says otherwise. The film is built by `studio/reviews/sparkly/mkplan.py`; every time there hangs on a spoken word.

| Shot | Real time (s) | Changed against the text below |
|---|---|---|
| 1 | 0.00 to 3.92 | 35 degrees down, picture 4.6, Tavi's whole face comes in at 2.0. Three unlit dents from the first frame. Real bells at 0.25, 0.92 and 1.58: each lights one print within one frame. Nobody says "Ting" |
| 2 | 3.92 to 6.04 | Moko comes on the left, Lolo behind on the right, looking at the tree tops |
| 3 | 6.04 to 8.83 | picture 13, Tavi's whole face beside him |
| 4 | 8.83 to 11.08 | 35 degrees down, picture 2.95: legs and bellies, no mouth, nose or eye. Opens on the clean print. Moko's foot covers it, leaves a wide dent, and the small print shines in it |
| 5 | 11.08 to 11.96 | only "toes." Moko is not in the picture and does not look at his own toes |
| 6 | 11.96 to 13.50 | 19 degrees from above, print 18 % of the width. Moko's feet are hidden by a heap of snow. Tavi curious, one brow up. He does not set off here, 7 does that |
| 7 | 13.50 to 14.42 | picture 21, seen from the tree's side, camera goes along |
| 8 | 14.42 to 15.83 | 33 degrees down |
| 9 | 15.83 to 17.79 | as written |
| 10 | 17.79 to 19.58 | as written |
| 11 | 19.58 to 21.38 | picture 18.5, last print at 70 %. Curious brows |
| 12 | 21.38 to 23.33 | the sparkle lands at 21.65. Tavi and Moko are not in the picture |
| 13 | 23.33 to 25.92 | feet alone until 23.8. The bag is turned: its hole is not shown |
| 14 | 25.92 to 27.50 | picture 25.5. Opens with Wobi sitting on the branch. Off at 26.37, down at 27.17, wings wide |
| 15 | 27.50 to 29.46 | Moko left, Wobi right, the bag between them |
| 16 | 29.46 to 31.21 | empty hole for 0.2 s, then the eye |
| 17 | 31.21 to 33.54 | as written |
| 18 | 33.54 to 35.25 | as written |
| 19 | 35.25 to 36.42 | picture 23 |
| 20 | 36.42 to 38.96 | opens with both of Moko's feet planted, then hops. 30 degrees from above; the prints join into curved lines |
| 22 | 38.96 to 41.54 | real prints in curved lines behind them |
| 23 | 41.54 to 43.42 | picture 22. Rings 1, 2, 3, 4 at 41.75, 42.08, 42.42 and 42.75, one bell each |
| 24 | 43.42 to 44.96 | branch hidden, petals at even quarter turns, glow stronger on "flower". "A flower?" is heard over this view |
| 25 | 44.96 to 46.21 | "Where?" only |
| 26 | 46.21 to 48.79 | picture 23. Opens with Wobi already standing |

**Sounds need a cause one can see:** `bounce/clips/sparkly_footprints/picture_events.tsv` lists every picture event with its time and the sound it wants.

# 1. Fixed for the whole film

## The place
`kids_snow_hill`, with the flat snow round the origin as the stage: it is level for about 19 studs all round, so cameras can circle.

| Thing | Where | Why |
|---|---|---|
| **The big tree** (new) | trunk at (0, 0) | room for the flower and for cameras on every side |
| **The shining trail** | one straight line from (20, 9) to (4, 2), 12 prints, toes toward the tree | from the front camera it runs from left to right |
| **The wood** | 8 to 10 of the set's own round trees moved along the far side of the trail, 6 or more studs from it, two or three on the near side | makes a path without hiding feet or faces |
| Snow house, sled slope | stay far behind | known landmarks |
| **Take out** | the set's old footprint trail to the snow house, the bluish oval of the yard | old prints would give a false clue, and the oval would cut through the flower |

**No falling snow in this film.** The first thing that ever falls from above is the sparkle on Lolo's nose. That is the clue.

Angles are `world_az` starting values: 0 looks toward the snow house, minus is the east side, plus the west side.

## The friends, measured on today's models

| Friend | Height | Width | Largest size that still fits from the front |
|---|---|---|---|
| Tavi | 5.7 | 3.4, tail included | 0.60 |
| Moko | 5.0 | 2.7 | 0.65 |
| Lolo | 5.0 | **5.4 with gills** | **0.44** |
| Wobi | 4.7 | 3.8 with ear tufts | 0.55. With open wings more: measure |

- The three who search are 11.6 studs wide side by side, all four 15.4. So **never in one row**: the front one or two are clear, the others stand behind in the gaps, with background between the faces.
- "Picture" below is how many studs fit from top to bottom. Its width is 0.56 of that.

## Captions
The caption sits at about 76% from the top. In **every** shot faces stay above 72%, and so do the footprint or the bag when they are the point. In pictures more than 18 studs high (7, 11, 14, 19, 24, 26) standing feet are at **80 to 82%**, otherwise the faces touch the caption. In closer pictures they may be lower.

## What a child must be able to compare

| Print or foot | Looks like |
|---|---|
| The riddle, Wobi | **three toes**, 0.845 long, drawn at most 1.05 times bigger |
| Moko | much bigger, 1.087 (he has three toes too: size rules him out), covers it all |
| Lolo | 0.737, nearly the same length, smooth and round, **no toes** |
| Tavi | 0.876, smooth, long, **no toes** |

Friends walk **beside** the trail, never on it. They leave small snow puffs but no plain prints, so only the shining ones count. Tavi's own shining prints are only three, near shot 8. **They are switched off and gone after shot 17**, or they would look like stains beside the stem in shot 24.

**How a print is seen by day:** by its **shape**, not by its light. The inside is a hollow in the snow's own shade turned **soft violet** (no blue). Gold is **light lying in the bottom**, strongest in the middle, no line round the edge. The unlit violet moment stays short (copyright team). The sky is clear day, but **the trail lies in the blue shade of the wood** in shots 1 to 11.

**Light:** clear day until shot 16, a little lower and warmer in 17 to 19, pink evening from 20. The evening is our own `toon3d` look with only the sky and the sun turned pink. Pink is saved for that change and not used earlier. Faces are bright all the time.

**Ears and ear tufts do not act.** They only swing along with the body. Surprise and disappointment come from the head, the shoulders and the eyelids.

**Mood in every shot** (CEO, 2026-12-29): we make animation for toddlers, and no friend ever looks or sounds annoyed. May a 3-year-old copy this face? No sneering, no sulking, no cold stare, no sigh.

**Mouths** open only for the speaker's words, a gasp or the laughs named. Eyes stay open.

# 2. The shots

## Shot 1 · 0.0 to 3.5 s · lines 1, 2
- **Camera:** low over the trail, on the tree side, looking back along it and 25 degrees down. Picture 7. Still.
- **Where:** empty, smooth snow. The wood soft behind.
- **During:** at each bell one print lights up, the third the nearest and largest, at 60% height, its three toes toward us: soft violet hollow, then gold light inside it. Each glows, then stays lit. At 2.1 s Tavi's face pops in from the left, nose almost on the third print, and looks along the trail with big eyes.
- **After:** his head comes up, eyelids wide.
- **Contact:** a pinch of glitter at each bell. A small snow puff where his hands land.
- **Join:** he whips his head round to the left.

## Shot 2 · 3.5 to 5.0 s · line 3 · **scenic wide 1**
- **Camera:** front, az -20, chest height. Picture 16, Tavi 0.36. Slow push in.
- **Where:** Tavi near, in the middle. Moko and Lolo small in the wood on the left, coming nearer. Snow trees, blue shadows, the lit trail between them.
- **During:** he waves with one arm, away from his face, beaming: he can't wait to share it. Moko stomps, straight toward him. Lolo drifts along gazing up **at the tree tops**. It is a quiet hint: she always looks up.
- **Listening:** Moko speeds up on his name.
- **Contact:** a snow puff at each of Moko's steps.
- **Join:** Moko keeps coming and fills the next shot.

## Shot 3 · 5.0 to 6.4 s · line 4, "Me? Haha!"
- **Camera:** front, az 15, Moko 0.42. Picture 12. Still.
- **During:** he stops with one stomp, looks down, hopeful, points at himself. "Haha!" as he sees his foot and the print.
- **Listening:** Tavi's snout and eyes at the right edge, looking down too.
- **Contact:** stomp puff, low.
- **Join:** he lifts his foot, and the cut lands with it.

## Shot 4 · 6.4 to 8.7 s · line 4, "Too big!", start of line 5
- **Camera:** feet only, from above at 45 degrees. Picture 4.5, the prints at 45 to 60% height. **Still, so the two feet can be compared.**
- **During:** Moko's foot comes down on "big" and hides the whole print. He lifts it off, and the three toes are still there. Then Lolo's foot sets itself down gently **beside** the same print. Hold 0.7 s: smooth foot, three toes.
- **Contact:** a flat little snow ring for Moko, almost nothing for Lolo.
- **Join:** on "no toes" we go up to her face.

## Shot 5 · 8.7 to 9.7 s · line 5, "no toes."
- **Camera:** front, az -10, Lolo 0.42, all her gills in the picture. Picture 12. Still.
- **During:** she looks from her foot to us, eyebrows up, full of wonder, as if she sees her own foot for the first time. A small smile after the last word.
- **Listening:** Moko behind her in the gap at the right looks at his own toes.
- **Join:** she looks at Tavi.

## Shot 6 · 9.7 to 12.1 s · line 6
- **Camera:** low, from behind the print, looking up a little. Picture 14, Tavi 0.40. Very slow push in.
- **Where:** the three-toed print large in front, at 66 to 70% height. Tavi leans over it in the middle. Moko behind on the left, Lolo behind on the right, both faces in the gaps.
- **During:** "Three toes..." to the print. On "who" he lifts his face, one eye narrow.
- **After:** he sees the trail going on and sets off to the right.
- **Listening:** the other two look at each other on "who is it?"
- **Contact:** his breath makes one small white cloud, below his face.
- **Join:** he leaves on the right.

## Shot 7 · 12.1 to 13.0 s · the walk
- **Camera:** from the side, az 0, moves along with them. Picture 21, feet at 80%. Friends 0.24 to 0.27. In side view the three are 9.8 studs long, over 11 with the gaps.
- **Where:** Tavi in front, bent low, then Moko, then Lolo, one behind the other from left to right, with background between them. The trail runs nearer to us than their feet.
- **During:** four or five real steps. Every print they pass gives a small "ting".
- **Contact:** soft snow puffs behind the heels.
- **Join:** Tavi stops short.

## Shot 8 · 13.0 to 14.5 s · line 7
- **Camera:** from above at 35 degrees, az 20. Picture 13, Tavi 0.42. Still.
- **Where:** Tavi stands proudly, chest out. In front of him one shining print **without toes**, large, at 62% height, his own foot right next to it. One three-toed print at the edge for comparison.
- **During:** he points straight down on "found".
- **After:** hold 0.7 s. **Here a child can shout "No!" before Moko does.**
- **Contact:** sparkles still fall from his sole.
- **Join:** he looks up for applause.

## Shot 9 · 14.5 to 16.6 s · line 8
- **Camera:** front, az -15, Moko 0.38. Picture 13. Still.
- **Where:** Moko in front, right of the middle. Lolo behind on the left, half hidden, her face clear.
- **During:** Moko looks at the print, at the foot, at Tavi. He leans a little closer and tells him like a secret, with a friendly closed smile. He does not laugh.
- **Listening:** Lolo nods slowly, one time.
- **Join:** both look at Tavi.

## Shot 10 · 16.6 to 18.3 s · line 9
- **Camera:** front, az 10, Tavi 0.46. Picture 12. Still.
- **During:** he lifts his foot and looks at the shining sole. "Oh." A small, sheepish laugh at himself, shoulders up. **Only then** Moko and Lolo laugh with him, off screen. Head up, chest out, "This way!", he turns on his heel and marches off to the right, cheerful and brave.
- **Contact:** a last sprinkle from his sole.
- **Join:** he leaves on the right. It is one quick laugh and never comes back.

## Shot 11 · 18.3 to 21.2 s · line 10 · **the trail ends**
- **Camera:** beside the trunk, looking back along the trail, 20 degrees down. Picture 19, feet at 80%. Friends 0.26 to 0.30. Still.
- **Where:** prints come toward us and **stop at 60% height**. From there to us only smooth, untouched snow. Tavi in the middle, Moko left behind him, Lolo right behind him.
- **During:** they march in and stop all at once, Tavi's toes one step before the last print. Moko bumps softly into his tail: "Huh?" They bend and look left and right. Tavi whispers.
- **After:** quiet, 0.3 s.
- **Contact:** the stop pushes three little heaps of snow.
- **Join:** something glitters down past the top of the picture.

## Shot 12 · 21.2 to 22.7 s · line 11
- **Camera:** front, a little from above, az -10, Lolo 0.44. Picture 11. Still.
- **During:** the sparkle lands on her nose at 21.65 s (one tiny bell). **She freezes.** Her head dips a little toward her nose, then rises **slowly** until she looks straight up. "Maybe... up?" No crossed eyes: they cannot be seen in her small bead eyes.
- **Listening:** Tavi and Moko are behind her, only partly seen, still searching the ground. On "up?" both freeze.
- **Contact:** one tiny flash on the nose. It stays there until line 17.
- **Join:** we look where she looks.

## Shot 13 · 22.7 to 25.0 s · line 12
- **Camera:** from below, up the tree, az 35, the sun at **our** back. Picture 7 on the feet, sliding up to 13 on Wobi (0.36).
- **Where:** a strong **side branch just below the tree top**, sticking out to the left. Blue sky behind.
- **Before:** for **0.6 s only two orange feet with three toes**, dangling. A toe wiggles.
- **During:** Wobi leans over the edge. He spreads his wings to hide the whole tree, crooked, one higher than the other, the bag swinging on its strap. Bashful, eyes wide, half laughing. He never scolds.
- **Never:** in the middle of the top, wings even, a round light behind him, or the tree top lit. He must not look like an angel on a Christmas tree.
- **Contact:** the branch nods. A lump of snow and a few sparkles fall, not onto his face.
- **Join:** a happy shout from below makes him look down.

## Shot 14 · 25.0 to 26.6 s · line 13 · **the glide** · scenic wide 2
- **Camera:** side view, az -5. Picture 20, the whole tree in it, feet at 80%. Still.
- **Where:** the tree right of the middle. Three friends left, staggered. Tavi nearest, his face to us at three-quarters.
- **During:** "Wobi!" with arms up. On "It's you!" Wobi opens his wings and slides down **once** in a smooth curve, 0.8 s, and sinks into the snow up to his ankles.
- **After:** knees bend, a small wobble, wings in.
- **Listening:** three heads follow him down.
- **Contact:** one soft round snow puff, below his bow tie.
- **Join:** the bag swings on after he has stopped.

## Shot 15 · 26.6 to 28.9 s · line 14
- **Camera:** front, az 20. Picture 13, Wobi 0.36, Moko 0.38. Slow push toward the bag.
- **Where:** Wobi left, Moko right and half a step behind. The bag hangs between them, its hole at 60% height.
- **During:** Moko points on "hole", bright and glad to have found it. He does not laugh. A thin line of sparkles runs from the bag onto Wobi's **three-toed feet**, and they begin to shine.
- **Listening:** Wobi looks at Moko, at the bag, at his feet.
- **Join:** he lifts the bag by its strap toward his face.

## Shot 16 · 28.9 to 30.6 s · line 15
- **Camera:** very close, straight on. Picture 3.5. Still.
- **During:** soft yellow cloth fills the picture. The hole is in the middle. **0.5 s of nothing, then one huge golden eye.** It blinks, looks left, looks right, and opens wide on a happy "Ah!". "That's why." comes from behind the bag with a smile.
- **Contact:** two or three sparkles trickle past the eye, not over it.
- **Join:** the bag sinks out of the picture.

## Shot 17 · 30.6 to 33.5 s · line 16
- **Camera:** front, az -20, Wobi 0.46. Picture 10. Very slow push in.
- **Where:** Wobi in front of the big teal tree, never the lilac hills. Behind him only the lowest branch glitters.
- **During:** he looks at the tree on "tree", at his feet on "surprise". Head low, shoulders and eyelids down, wings hanging.
- **After:** a small, soft "oh...". Hold 0.4 s.
- **Contact:** the empty bag settles against his side.
- **Join:** the next picture answers his look.

## Shot 18 · 33.5 to 35.4 s · line 17
- **Camera:** over Wobi's shoulder, az 25, Lolo 0.40. Picture 12. **Completely still.**
- **During:** Lolo with big, wide eyes and a kind face, the sparkle still on her nose. She means it and wants to cheer him up. Only her head tips a little toward him on "very". After the line the sparkle goes "ting" and drops off.
- **Listening:** we see the side of Wobi's face at the left edge. A blink, his head comes up, a small smile, "hoo!".
- **Join:** Tavi leans in from the right.

## Shot 19 · 35.4 to 37.0 s · line 18
- **Camera:** front, az 0. Picture 20, feet at 80%. Friends 0.24 to 0.28. Slow push in.
- **Where:** two in front: Tavi right, Wobi left, facing each other at three-quarters. Moko behind on the right, Lolo behind in the middle gap.
- **During:** Tavi holds out both open hands, low. Wobi nods so hard that his whole body bobs.
- **After:** Wobi tips the bag, and the sparkles run down into a **flat patch of light** on the snow at their feet.
- **Contact:** a gentle spray at knee height.
- **Join:** the patch of light carries over.

## Shot 20 · 37.0 to 40.2 s · line 19 · **pink light begins**
- **Camera:** feet only, low from the side. Picture 5, the feet at 45 to 65% height. Moves along to the right.
- **During:** all four pass one after the other, each on their **own** line. "Big feet!": Moko, hop, hop, big prints lighting up behind. "Little feet!": Lolo, small round ones. Then Tavi's long ones and Wobi's three-toed ones, about 0.5 s each.
- **Contact:** a thump with a wide snow ring for Moko, a tiny puff for the others.
- **Join:** the hops go out of the picture on the right.

*(Shot 21 is out. It showed a bit of the flower too early and was the most expensive second.)*

## Shot 22 · 40.2 to 42.3 s · line 20
- **Camera:** front, az 15, Moko 0.32. Picture 16. Still.
- **Where:** Moko right, Wobi left and a little behind, the dark tree beside them. On the snow behind them a few shining lines can be seen, no more than that.
- **During:** Moko calls upward, both arms high and wide, clear of his face. Wobi bends his knees, flaps twice, jumps and is **out of the top of the picture in half a second.**
- **Listening:** Wobi salutes with one short nod before he goes.
- **Contact:** a round snow puff where he stood.
- **Join:** we go up with him, to the tree.

## Shot 23 · 42.3 to 44.1 s · the tree lights up, "From up here..."
- **Camera:** front, az 0, low. Picture 18, the tree fills it. Slow tilt from the trunk to the top.
- **During:** sparkles rain down softly from above the picture. Small lights go on **from bottom to top**, white and peach, **four rings**, one after the other. Wobi is only heard.
- **After:** the top lights last, as **several small separate dots**. They never gather into a star.
- **Listening:** three heads at the lower edge, below the tree and above 72%, tip back.
- **Join:** the voice is already up there. The cut lands on "it's".

## Shot 24 · 44.1 to 46.0 s · line 21, "it's a flower!" · **the reward** · scenic wide 3
- **Camera:** Wobi's view, straight down. Picture about 42, so the whole flower fits the width. Still for at least 1.3 s, then a very small turn. No mist.
- **Where:** the round, lit tree crown is the middle of the flower. **Four petals, one friend each:** Moko's of big prints, Lolo's of round ones, Tavi's of long ones, Wobi's of three-toed ones. Petals start **5 studs** from the trunk, so the crown hides none of them, and end at about 11 or 12. Prints stand close enough together to read as a **line**. The first straight trail runs in between two petals and is the **stem**: one plain line, no leaves. **Cleared by the copyright team** (702eed7). The camera is turned so that the stem points to the bottom of the picture.
- **During:** all prints glow a little stronger on "flower". Tavi, Moko and Lolo stand on their petals and look up.
- **Join:** the smallest movement in the picture is Tavi, already turning.

## Shot 25 · 46.0 to 47.6 s · line 22
- **Camera:** from above at 30 degrees, az 20, Tavi 0.38. Picture 15. Still.
- **Where:** Tavi in the middle of his petal, its shining curve on both sides of him. Moko and Lolo small behind.
- **During:** he looks left, right, lifts his foot and looks under it. A child sees the flower, and he does not.
- **Listening:** Moko laughs, Lolo points at the ground with a closed smile.
- **Contact:** sparkles under the lifted foot.
- **Join:** a flutter and a soft landing are heard on the left. He turns there.

## Shot 26 · 47.6 to 50.8 s · line 23 · the last picture
- **Camera:** front, az 0. Starts on Wobi 0.34 (picture 14), pulls back to all four, 0.24 (picture 20, feet at 80%), and stops at 49.8 s.
- **Where:** they stand **in front of** the glowing tree. Wobi and Tavi in front, Lolo behind on the left, Moko behind on the right, all faces apart. The near petals shine on the snow before them. The tree top is in the picture, with nobody on it.
- **During:** Wobi says it to his friends, not to us, wings a little open. On "prettier" the others look at him.
- **After:** one happy "ahh!" together. Tavi looks down at last, sees the petal, and his mouth makes a small "oh". One last print lights up: "ting". Hold 0.8 s.
- **End:** no ring round the tree, no holding hands, no song.

# 3. Checks

| Check | Result |
|---|---|
| Shots | 25 in 51 s, about 2 s each. If it still feels busy, join 7 with 8. Never shorten 4, 8, 11, 13 or 24 |
| Shots of 1 s or less | 5 and 7. The clue "no toes" is already seen in 4 |
| Close shots, long enough to read | 4 (2.3 s, the two feet held 0.7 s), 8 (print held 0.7 s), 16 (1.7 s), 24 (1.9 s) |
| Riddle in pictures only | 1, 4, 8, 11, 13. In sound only: "no toes", "three toes", "your foot", "up?" |
| Same picture twice | 11 is like 1 on purpose: the prints come toward us, and this time they stop |
| Front views in a row | Broken up by feet (4, 20), from above (8, 24, 25), from below (13), through the hole (16) |
| Scenic wides | 2, 14 and 24, each under 2 s |
| Copyright | Straight trail, no circling. Own print is one short laugh. No monster, no star, no red or green balls, no presents. Wobi off the tree top. Flower with one plain stem, no leaves, no heart or wing. Navy hood only for Tavi |

**Pictures that differ from dialogue.md**

| Line | Change | Why |
|---|---|---|
| 3 | Lolo looks at the tree tops, not at snowflakes | No falling snow, so the first sparkle is a clear clue |
| 4 | "Me? Haha!" on his face, only "Too big!" on the foot | A talking face first, then the joke |
| 11 | Lolo freezes, dips her head and looks up slowly, not cross-eyed | Her bead eyes cannot show it |
| 16, 17 | Wobi's sadness and smile are in his head, shoulders and eyelids, not his ear tufts | No acting ears are built |
| 21 | The old trail is seen from above as the flower's stem | With a stem it reads as a flower at once. Agreed by the VP, cleared by the copyright team |

# 4. What we have and what must be new

**Ready to use**

| What | Note |
|---|---|
| `kids_snow_hill` | approved. Its round trees with snow caps can be copied for the wood |
| Snow puffs at landings | the engine already gives small ones on snow |
| `sparkle` effect | a short burst, for contact bits only |
| `snow` effect | in a warm colour and slower, it becomes the wide rain of sparkles in 23 |
| Walk, hop, jump, sit | need a look with these four friends. Wobi's arms are his wings |

**New.** Spend the effort on three things: **the three-toed prints, the flower in 24, and Wobi's one glide.** Keep the rest simple.

| # | What | For | Details |
|---|---|---|---|
| 1 | **Shining footprints** | almost all | four shapes from the friends' real feet. Soft violet hollow, gold light in the bottom. No separate states: one light strength from 0 to 1. The petals lie there from the start and are only switched on |
| 2 | **The set, changed** | all | path of trees with blue shade on the trail, old trail and blue oval taken out, large clean snow without mist from high above |
| 3 | **Pink evening** | 20 to 26 | `toon3d` with only sky and sun changed to pink. Not the `dusk` look, which belongs to another style |
| 4 | **Wobi's moves** | 13, 14, 22 | all short: sit and lean over with crooked wings, one glide, and the jump we have plus two flaps, finished outside the picture. Not the engine's buzzing hover |
| 5 | **The big tree** | 11, 13, 14, 17, 22 to 26 | one of the set's round trees made bigger, about 13 studs high, crown about 7 wide, plus **one single branch** just below the top, where Wobi sits. Never a pointed cone |
| 6 | **Tree lights** | 17, 23 to 26 | small white and peach balls in **four rings**. Each ring only changes its brightness. Shot 17 is the lowest ring alone. One real soft light, for the faces |
| 7 | **Three kinds of sparkles** | 11 to 16, 19, 23 | the single one that falls on the nose, the thin line from the hole, the slow warm rain. In 19 and 20 only a flat patch of light on the snow |
| 8 | **Wobi's bag** | 12 to 19, 22, 26 | one bag, small, plain, soft yellow, thin shoulder strap, one round hole at the bottom. It only gets a little flatter. For shot 16: one flat piece of cloth with a hole, and Wobi's present face close behind it |

**Not built:** crossed eyes for Lolo, acting ears, extra branches, a heap of sparkles, full and empty bags.

# 5. Tests, in the VP's order

| Order | Test | Passes if |
|---|---|---|
| 1 | **Prints in blue shade by day**, shots 1 and 4, at 180 x 320. The biggest risk | the three toes can be counted. If not, the whole search moves to late afternoon with a low sun. Not to night, and not to pink |
| 2 | **The flower from above**, shot 24, at 180 x 320 | someone who does not know the film says "flower" within 1 second. The lines of the petals must read, not single prints |
| 3 | **Layouts with simple blocks**, captions in: 6, 7, 11, 14, 19, 26 | all faces apart and above 72%, nobody cut off |
| 4 | **Wobi's one glide**, with the bag | reads as an owl coming down, the bag does not cut through him |
| 5 | **Pink evening light** | four bright faces, Wobi clear of lilac hills |

**No tree and no bag is made before tests 1 and 2 have passed.**

**The copyright team looks again before colour, first at simple block pictures:** the whole lit tree (23 or 26), Wobi on the branch (13), the flower with its stem (24). Then one picture of the bag.

# 6. Still open

- Nothing has been placed or drawn. Widths are from the models standing straight and facing front. Open wings are not measured.
- Moko's toes: nobody has counted them clearly. In shot 4 his foot covers the print, so it does not matter there. In shots 20 and 24 his prints only need to be big.
