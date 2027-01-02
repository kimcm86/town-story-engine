# Copyright check: film 6 block pictures, "The Sparkly Footprints" (2027-01-01)

**Shots 13, 23 and 24 are CLEAR and can be built in full. One small colour CHANGE for the footprints seen close up (shots 1 and 4).**

Practical check, not legal advice. Looked at `studio/reviews/sparkly/tests/6-copyright-blocks.jpg`, `1-prints.jpg` and `2-flower.jpg` (film 6 worktree), storyboard sections 1, 2 and 4, and the earlier clearances in `copyright-legal-films5-6.md` and `copyright-cast4-cast5.md`. Names and descriptions were searched on the web. No picture, story or studio name was sent out, and nothing was downloaded.

| Picture | Result | Why | Keep in the full build |
|---|---|---|---|
| **13** Wobi on the branch | **CLEAR** | Plum owl with orange belly, yellow bow tie and a small plain bag: no known owl found with this mix. Owls with bags are common as toys and school bags. He sits on a side branch of a round tree, so he is no tree-top angel | Bag stays small, plain pale yellow. No letter, envelope or badge on it (post-owl idea, as in Harry Potter). In the picture the wings are almost level: the storyboard's crooked wings are still to come |
| **23** Lit tree | **CLEAR** | Round teal tree with a snow cap, scattered white and peach dots, pink sky. No cone shape, star, garland, red or green balls, or presents | Dots stay single and uneven, not in garland lines. Peach stays pale, not red or orange. Nothing on the top |
| **24** Flower from above, and `2-flower.jpg` | **CLEAR** | Four loops of prints round the tree with one plain stem. No film, show, game or logo found with this picture | Loops stay open and rounded, not heart-shaped. No leaves |
| **1 and 4** Close prints, `1-prints.jpg` | **CHANGE** | A **bright royal blue paw print used as a clue** in a preschool mystery is the sign of *Blue's Clues*, where a blue paw print is the clue and part of the logo. The rest of ours differs: gold rim, three toes, glitter, a walking trail on snow. The risk is small to medium, and the fix is cheap | See below |

## The exact change (shots 1 and 4, and every other close print)
Turn the **inside of the prints from royal blue to deep plum violet**, close to Wobi's own feathers. Keep it just as dark, so the shape reads as clearly as now. Gold rim, glitter, three toes, size and positions stay. Use the same colour for all four friends' prints. In the storyboard, "deep blue hollow" becomes "deep plum hollow" (section 1, shot 1, section 4).

Also avoid: a single print alone as an icon, on the thumbnail or as a stamp, and the words "clue" or "clues" in the title, description or tags.

## Other glowing footprints and owls
- Glowing tracks appear in *Luigi's Mansion* (ghost dog prints), *Shadow of Mordor* and *Monster Hunter: World*. They are a common idea and need a special device, view or glowing insects. Ours are gold glitter in snow.
- *An Almost Christmas Story* (Disney+, 2024) has a young owl stuck in a Christmas tree taken to New York. Different story. Our round tree without holiday signs keeps the distance.
- *Guess How Much I Love You* has an episode with strange prints in the snow. A common story start, already covered by the earlier rules.

## Could not check
- The actual pictures of the works named above. They were compared by description and memory, including the *Blue's Clues* print and the look of the Disney+ owl.
- Picture search, trademark registers, searches inside YouTube, Japanese and Korean works.
- Movement, final light and colour, the finished bag. The team looks once at **one picture of the finished bag**, as already planned, and **one close print in the new colour**.

Sources (search summaries only, pages not opened): https://bluesclues.fandom.com/wiki/Pawprint , https://logos-world.net/blues-clues-logo/ , https://tvtropes.org/pmwiki/pmwiki.php/Main/FluorescentFootprints , https://ondisneyplus.disney.com/movie/an-almost-christmas-story , https://thetvdb.com/series/guess-how-much-i-love-you/episodes/5304816

---

# Part 2: corrected pictures (2027-01-01)

**All CLEAR. Nothing to change.** Looked at `7-round2-prints.jpg` and `8-round2-tree-bag-evening.jpg`. Compared with part 1 and from memory, no new web search.

| Picture | Result | Why | Keep |
|---|---|---|---|
| **Prints** (shots 1, 4, 6) | **CLEAR** | The royal blue is gone. Soft violet pressed into snow, then warm gold light inside: no longer like the *Blue's Clues* print. This replaces the "gold rim, equally dark" wording in part 1 | The unlit violet prints stay a short moment before the gold. No single print as an icon or on the thumbnail |
| **Wobi's bag** | **CLEAR** | Small, plain, pale yellow pouch on a thin strap. Not a Santa sack or a post bag | No sign, letter, coin or red. Hole stays plain |
| **Tree and lights** (14, 23, 26) | **CLEAR** | Round, bumpy teal crown on a forked trunk, single white and peach lights, empty top. Lights on a tree in snow always recall winter holidays a little, but no holiday sign or known tree is copied | No star, garland, coloured balls or presents. Lights no more orange than now |
| **Wobi on the branch** (13) | **CLEAR** | Side branch, tree unlit, no round light behind him | Crooked wings, as in the storyboard |
| **Flower, evening** (24) | **CLEAR** | Same open petals and plain stem as before | No leaves or heart shapes |

Could not check: movement, and the same limits as in part 1.

---

# Part 3: voices (2027-01-01, commit 54b29ee on the film 6 branch)

**CLEAR. Nothing to change.** Read `sf_act.py`, `sf_narrator.py`, `sf_sounds.py`, the 23 script lines and the three licence rows.

- **Descriptions:** only age, accent, mood and manner ("quick British rascal boy, Cockney accent", "little old British professor"). No real person, character, film or show is named or imitated. Same for the 11 wordless sounds.
- **Voices:** tavi, moko, lolo and wobi are the same files as the cleared ones on the main line (checksums match). The narrator is Kokoro af_heart, already approved. The tools load no outside recording.
- **Words:** everyday lines, script cleared on 2026-12-29.
- **Licence rows:** `studio/assets/licenses.md` was not edited here. The three rows exist only on the film 6 branch, and their new text went to the coordinator.

Could not check: sound cannot be heard here, so a chance likeness to a real person's voice is not ruled out.

---

# Part 4: sounds and tune (2027-01-01, branch sparkly_sound)

**CLEAR. No sound or note has to change.** One wrong line in `assets/sfx/LICENSES.md` was corrected: the wing cloth is not pure synthesis.

**earshot (MIT, Leon Lin).** Its README says that what it renders belongs to whoever rendered it, commercial use too, without credit. We keep only rendered sounds, no earshot code, so its MIT notice does not have to be copied. Name, licence and link are in our list anyway. In its code, `step/snow` is pure synthesis, but `whoosh/cloth` is learned from a recording: BigSoundBank "Flag #4", CC0 in earshot's credits. Free to use.

**Notes in order** (`sound.py`)
- Opening bells: G5 B5 D6. Tree: G5 B5 D6 G6. Last print: G6 with G5.
- Waltz "First Snow", G major, 3/4, one bar between lines: G4 B4 D5 | B4 G4 | E4 G4 C5 | A4 | G4 B4 E5 | D5 F#4 | E5 D5 G4 | A4 B4 A4 | G4 B4 D5 | E5 | A4 D5 | B4 D5 G5 | E5 D5 B4 | C5 E5 G5 | F#5 D5 | B4 G4 | E4 G4 | G4 B4 D5 G5 | E5 G5 B5 | G5 E5 C5 | (only chords, the tree bells play) | D5 B4 D5 G5 | E5 G5 A5.

**Near matches**

| Known tune | Shared | Verdict |
|---|---|---|
| "Morning Has Broken" (old Gaelic melody "Bunessan") | The four tree bells are its first four notes, also in three-time. Then ours stops or goes elsewhere | Just a G chord going up. The melody is traditional; only newer arrangements are protected. Do not continue the bells with A F# E D |
| "The Blue Danube" (1866) | G B D going up, in a waltz. Its repeated high notes are missing in ours | Old tune, free, and ours goes on differently |
| NBC chimes (sound trademark) | Three bells from one major chord, but in the order G E C | Different order |
| "Hedwig's Theme" (Harry Potter: owl, celesta, three-time) | Kind of instrument and beat only. Ours is in major with another melody | Fine. Do not turn it into a minor-key mystery tune |

The waltz was also compared by its note steps with about 30 children's songs, carols, waltzes and film tunes written down from memory. The longest run in common was five notes: simple scale steps, as in "Santoki".

**Could not check:** listening, melody search services (nothing was uploaded), sound trademark registers, the "Flag #4" page itself, and songs outside that list.
