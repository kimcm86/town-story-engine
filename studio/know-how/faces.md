# Faces that say what the words say (film 6, 2027-01-02)

The CEO: "check that they don't just speak lines without expression; expression together with the line is important."

**Rule: every line has a planned face: before, during, after; each visible listener gets a reaction.** Write it into the shot's `faces` table in `mkplan.py`, never leave "talk" for a whole line.

## What was wrong
Lip sync (`bounce/core/lipsync.py`) moves only the mouth. Lids and brows stay those of the face named in the plan; the only thing it adds is a small lift over a question (0.055 studs). "talk" has level brows and normal lids, so a whole film of "talk" is one face with a moving mouth.

## Two passes, one lesson
The first pass gave every line its own brows and lids: right, and far too timid. Brow changes of 0.05 to 0.1 are seen only when both pictures lie side by side. What a child sees on a phone, in this order: **hands and arms, tilt and height of the head, white round the iris (or eyes shut in a laugh), open mouth, brows.** So: the widest face that stays kind, plus ONE clear pose of the whole body per line.

## The talk faces (`blender/kids3d.py`, EXPR), second pass
Numbers: upper lid, lower lid, lid tilt, brow lift, brow tilt.
| Speaking | Shut mouth: before, after, listening | Feeling | Numbers | What you see |
|---|---|---|---|---|
| `excited_talk` | `bright` | thrilled, calling | 84, -30, 0, 0.15, -10 | eyes wide, cheeks up, brows high |
| `amazed_talk` | `amazed`; listener's "oh!": `gasp`, round open mouth, 0.5 s at most | wonder, "ooh" | 92, -80, 0, 0.17, -14 | all white free, round mouth |
| `curious_talk` | `curious` | wondering, asking | 70, -60, 0, 0.11, -16 | **one brow far up** (`one_brow` 1.5 to 2; Moko 1.1) |
| `amused_talk` | `amused`; the "Haha" itself: `joy`, eyes shut | laughing | 62, -25, 0, 0.10, -8 | lower lid up, big smile |
| `gentle_talk` | `touched` | kind, telling softly | 56, -42, -18, 0.14, -34 | soft lids, inner brow ends up |
| `shy_talk` | `shy_smile` | caught, sheepish | 46, -34, -28, 0.08, -46 | lids and brows fall outward, and a smile |
| `proud_talk` | `joy_open` | "I did it!" | 66, -27, 0, 0.15, -8 | brows high, cheeks up, biggest smile |
| `letdown_talk` | `letdown` | small, let down | 40, -56, -34, 0.10, -52 | lids and brows fall far outward, no smile |
| `worried_talk`, `kind_talk`, `puffed_talk`, `sleepy_talk` | `concern`, `kind`, `puffed_shut`, `sleepy` | films 3 to 5 | | |

The renderer does not limit brow travel. The acting kit eases lids over 0.13 s, brows 0.17 s, mouth 0.20 s: a face needs 0.25 s or more to arrive. From 0.2 s before a line to 0.45 s after it lip sync shuts the speaker's mouth in every pause, also between two sentences of one line.

Bigger mouth on the words: beat key `speech.mouth {who: {"shut": 1.0, "open": 1.2}}` gives happy words a laughing shape (1.3 for "Haha"); `"swap": {"EH": "AH"}` opens the short vowels. The sounds and their times stay. `"nods": 1.5` makes the nod on stressed words visible.

## Acting with the hands (`ARMS` and `HANDS()` in film 6's `mkplan.py`)
`HANDS("moko", (0, "rest"), (t, "cheeks", 0.26), (t2, ("rest", "me")))`: a small move the other way, the pose, 7 % too far, settle. Numbers = swing, raise, twist, elbow.
| Pose | Numbers | Says |
|---|---|---|
| `cheeks` | 68, 6, 0, 76 | "ooh!", "oh dear!", VERY surprised |
| `chin` | 62, 0, 30, 75 | touched, giggling, asking nicely |
| `belly` | 40, 0, 40, 60 | laughing; for Tavi also in place of `chin` (his snout covers the hands) |
| `shrug` | 30, 42, -40, 70 | "where?", "who?" |
| `ask` | 38, 50, 0, 12 | the same for Tavi: with bent elbows (70 and 45) his skin comes through the sleeves |
| `think` + `hold` | 70, 0, 25, 95 / 25, 0, 40, 60 | wondering |
| `me` | 50, 0, 34, 100 | "me?", "I" |
| `shy` | 30, 0, 45, 45 | caught, let down |
| `open`, `give` | 45, 45, 0, 15 / 58, 8, 0, 18 | "look!", "for you" |
| `up` | 8, 84, 0, 6 | a cheer. From raise 100 on the hands touch the cheeks, at 135 they vanish behind the head |

- Head: tilt 12 to 16 (wondering, shy, touched), nod -10 to -14 with the body 5 to 9 degrees back (surprise, laugh), body 10 to 12 degrees forward (curious, confiding). Under 8 degrees nobody sees it.
- Squash 0.07 to 0.10 about 0.1 s before the big word, -0.05 on it.
- An arm needs 0.26 to 0.34 s (peak about 16 degrees a frame). 0.20 s jerks.
- Start the pose 0.1 to 0.2 s before its word, or it arrives after it.
- Ears, tail and gills have no keys of their own: they swing after the head by themselves.

## How to plan a line
- The thought comes first: change the face 0.1 to 0.2 s before the word. Up to 0.2 s before the line the mouth stays shut by itself, so the talk face may start there; earlier use the shut twin.
- Where the feeling turns inside the line, change the face about 0.15 s before the turning word ("Oh." shy, "This way!" excited).
- After the last word use a shut twin. An open laugh only where he really laughs. Listeners do not go through lip sync, so a listener may laugh or gasp with an open mouth.
- Listeners react 0.2 to 0.4 s after the word that matters to them, one after the other, each with another face. One change per listener and line is enough.
- `"speech": {"lift": {who: 0.03}}`: brows and upper lid lift a little on each stressed word.
- `sparkly` key `one_brow` {who: [[t, -1..1], ...]}: one brow up (+ his right, - his left). Fade it over about 0.2 s. So far only film 6's set draws it: copy the block from `setlib/sparkly_snow.py`.
- `brow_gain` {who: [lift, tilt]} (top level or in a beat) multiplies the brows of one friend. Lolo's are tiny: 1.7 and 1.6.
- `soft` adds to the brows of the face. 0.4 to 0.8 is enough for a level head, 1.5 for Wobi's V-shaped mask, 1.8 to 2.3 while Tavi bends his head down (from above his brows look like a V even at 36 degrees of tilt).
- Tilt the head away from the neighbour: Wobi's ear covered Moko's eye at once (shot 15).

## Traps
- **No half-shut lids for friendly feelings.** `proud`, `shy`, `smug`, `relief` look nearly the same on the fox, and a little sly.
- Lower lid above -25: the engine pulls the upper lid down too (a shut-eye laugh begins). Stop at -25.
- Brow lift over about 0.2 in all (face + soft + lift + question) lies over Tavi's ears and sticks out over Moko's head.
- A head thrown back, or a camera from below: high brows float over the outline of the head (Lolo in 12, Wobi in 13). `brow_gain` lift 0.3 to 0.45 in that shot.
- A head bent down makes every level brow look stern. Look at each such moment alone.
- Lolo has bead eyes: a raised lower lid (`bright`, `amused`) cuts them to half moons. Give her `amazed`, `curious`, `kind`.
- Friend looks out of the corner of his eye at the speaker with a shut mouth: sly. Turn the head too (20 degrees or more), or let him laugh.
- `one_brow` lowers the other brow: on a bent head that looks stern. Only with the head up.
- Brow lift of the strong faces + `soft` above 0.5 puts Moko's brows over his head; lower `soft` when he leans back.
- Brow tilt above 0 (inner ends down) reads as cross: never.
- At phone size the amount of white round the iris is seen first, then the brows, the mouth last.

## Check
`python3 studio/reviews/sparkly/faces_look.py draw <plan.json> <folder>` draws each line before, during and after; `... sheets <old> <new> <stem>` puts old and new together. Judge at 180x320, and draw every third picture of a few shots for the flow. Cover the words: can you name the feeling? `checks.py` lists lines still spoken with "talk" and listeners who never react.
