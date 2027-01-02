# Faces that say what the words say (film 6, 2027-01-02)

The CEO: "check that they don't just speak lines without expression; expression together with the line is important."

**Rule: every line has a planned face: before, during, after; each visible listener gets a reaction.** Write it into the shot's `faces` table in `mkplan.py`, never leave "talk" for a whole line.

## What was wrong
Lip sync (`bounce/core/lipsync.py`) moves only the mouth. Lids and brows stay those of the face named in the plan; the only thing it adds is a small lift over a question (0.055 studs). "talk" has level brows and normal lids, so a whole film of "talk" is one face with a moving mouth.

## The talk faces (`blender/kids3d.py`, EXPR)
| Speaking | Shut mouth: before, after, listening | Feeling | What you see |
|---|---|---|---|
| `excited_talk` | `bright` | thrilled, calling | eyes wide, cheeks up, brows high |
| `amazed_talk` | `amazed` | wonder, "ooh" | roundest eyes, all white free, high brows |
| `curious_talk` | `curious` | wondering, asking | normal eyes, **one brow higher** (`one_brow`, without it it is weak) |
| `amused_talk` | `amused` | laughing, playful | lower lid up, upper lid open, big smile |
| `gentle_talk` | `touched`, `kind` | kind, telling softly | soft lids, inner brow ends up, smile |
| `shy_talk` | `touched` | caught, sheepish | lids and brows fall outward, small smile |
| `proud_talk` | `joy_open` | "I did it!" | brows high, cheeks up, biggest smile |
| `letdown_talk` | `concern` | small, let down | lids and brows fall far outward, no smile |
| `worried_talk`, `kind_talk`, `puffed_talk`, `sleepy_talk` | `concern`, `kind`, `puffed_shut`, `sleepy` | from films 3 to 5 | |

## How to plan a line
- The thought comes first: change the face 0.1 to 0.2 s before the word. Up to 0.2 s before the line the mouth stays shut by itself, so the talk face may start there; earlier use the shut twin.
- Where the feeling turns inside the line, change the face about 0.15 s before the turning word ("Oh." shy, "This way!" excited).
- After the last word use a shut twin. An open laugh only where he really laughs.
- Listeners react 0.2 to 0.4 s after the word that matters to them, one after the other, each with another face. One change per listener and line is enough.
- `"speech": {"lift": {who: 0.03}}`: brows and upper lid lift a little on each stressed word.
- `sparkly` key `one_brow` {who: [[t, -1..1], ...]}: one brow up (+ his right, - his left). Fade it over about 0.2 s. So far only film 6's set draws it: copy the block from `setlib/sparkly_snow.py`.
- `brow_gain` {who: [lift, tilt]} (top level or in a beat) multiplies the brows of one friend. Lolo's are tiny: 1.7 and 1.6.
- `soft` adds to the brows of the face. 0.4 to 0.8 is enough for a level head, 1.5 for Wobi's V-shaped mask, 1.8 to 2.3 while Tavi bends his head down (from above his brows look like a V even at 36 degrees of tilt).
- A small head tilt (5 to 9 degrees, away from the neighbour) says "I wonder" or "aww" before the brows are seen.

## Traps
- **No half-shut lids for friendly feelings.** `proud`, `shy`, `smug`, `relief` look nearly the same on the fox, and a little sly.
- Lower lid above -25: the engine pulls the upper lid down too (a shut-eye laugh begins). Stop at -25.
- Brow lift over about 0.2 in all (face + soft + lift + question) lies over Tavi's ears and sticks out over Moko's head.
- A head thrown back, or a camera from below: high brows float over the outline of the head (Lolo in 12, Wobi in 13). `brow_gain` lift 0.3 to 0.45 in that shot.
- A head bent down makes every level brow look stern. Look at each such moment alone.
- Lolo has bead eyes: a raised lower lid (`bright`, `amused`) cuts them to half moons. Give her `amazed`, `curious`, `kind`.
- Brow tilt above 0 (inner ends down) reads as cross: never.
- At phone size the amount of white round the iris is seen first, then the brows, the mouth last.

## Check
`python3 studio/reviews/sparkly/faces_look.py draw <plan.json> <folder>` draws each line before, during and after; `... sheets <old> <new> <stem>` puts old and new together, also at phone size. Cover the words: can you name the feeling? `checks.py` lists lines still spoken with "talk" and listeners who never react.
