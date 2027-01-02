# Film 7, "The Picnic Came by Boat!": shot plan

Follows `dialogue.md`, approved by the CEO on 2027-01-02 (20 lines, 79 words). **No word is changed.** **28 shots, 50.7 s.** Written for the people who make voices, props, set and staging.

VP: 92, PASS on 2027-01-02 after repairs made in this file (`studio/reviews/vp/2027-01-02-rainy-picnic-shots.md`).

Nothing is drawn yet. The places of the heads, baskets and boats below were calculated with the engine's own camera formula and the friends' measured sizes, so they are good starting values, not proof. The times are arithmetic (2.3 words a second) until the voices exist. After that every cut hangs on a spoken word, as in film 6.

# 1. Fixed for the whole film

## Left and right never change

| On screen | What is there |
|---|---|
| **LEFT** | the low grassy rise where the rain water starts, the picnic spot, the basket |
| **RIGHT** | the little house with its porch |
| **Left to right** | the stream flows, the boats sail, the friends run home |

- Who talks **to the porch** looks right. Who talks **to the picnic spot** looks left.
- This holds for every camera angle (`world_az`) from **-42 to 138**. Outside that range everything flips, so no camera goes there. At az 0 the camera stands on the +y side, and +x is screen left.
- **When a friend calls toward the house, the camera stands at az 105 to 115**, on the house side. From the usual front we would only see the back of the head.

## Ground map (studs; house, trees and path are where `kids_meadow` has them)

```
 far side (-y)                 screen RIGHT = -x

                                        [ house (-9,-26), door to us ]
                                      +-------- porch roof ---------+
                                      |   Tori(-7.5,-19) Nubi(-10.7,-19.3)
                                      |     [ blanket (-9,-16.8) ]  |
                                      |  Mellow(-5,-14.9)   Pado(-12.5,-15.8)
                                      +--( pool (-5.9,-12.8) )------+
                                            |
                                            |  (-4.9,-9)
                 Nubi(1.7,-2.4)             |
                                            /  (-4.3,-4.5)
   Tori(4.9,2.6)[BASKET (1.8,0.4)]  Pado(-1,-0.5)
                                        __ bend (-3,1)
          ________(4,4)_________________/
  rise __/ (8.5,6.2)
 (13,9)
 near side (+y)  CAMERA             screen LEFT = +x
```

| Thing | Place | Size |
|---|---|---|
| Blanket at the start | middle (1.5, -3.3) | 6 x 4.4 |
| Basket | (1.8, 0.4), **on the grass just in front of the blanket, never on it.** It stays there all film, so Nubi can pick the blanket up | 2.6 x 2.0 x 1.7 high |
| Stream | (13, 9), (8.5, 6.2), (4, 4), bend (-3, 1), (-4.3, -4.5), (-4.9, -9), pool (-5.9, -12.8). About 22 from basket to porch | 2.2 wide, pool 3.6 wide |
| Porch floor | x -15 to -3, y -22.3 to -13.7, top at z 0.35 | 12 x 8.6 |
| Porch roof | front edge y -13.5 at z 6.6, rising back into the house cap | posts (-3.4, -14.1) and (-14.6, -14.1) |

- Nubi stands by the door from 9 to 15. He is **never switched off**: a friend who is there in 10 and gone in 12 looks like a mistake. In 9, 11, 12 and 15 he may be half covered or cut by the edge, that is natural (CEO, 2026-12-22). Only if his face touches another face, he stands up to 1.5 studs further to the side, and then in all shots from 9 to 15.
- Nobody stands deeper than y -19.6 on the porch: behind that the house cap hangs too low for a head.
- **Needed in the set:** the sand disc of the clearing becomes grass (rain on sand looks like mud), the front garden fence goes, because the porch stands there, and the front steps disappear under the porch floor. VP: **all as a switch for this film only**, the approved meadow stays as it is. The **whole** fence goes, so that no cut ends stand about, and so does every garden flower, bush and toy inside the porch floor or the stream. `ground_kind` must say grass for the clearing too, or the feet throw up sand. The sand path behind the porch stays.
- The script said a stream about 1.5 wide. A leaf with fruit needs 2.2 (VP: yes, and never wider).

## Three states of the water (a continuity trap)

| Shots | Water |
|---|---|
| 1, 2, 3 | **no water**: a shallow line of smooth pebbles in the grass |
| 4, 5 | the same line, wet and shining in places |
| 8 to the end | the clear, toe-deep stream |

It is raining from shot 3 to the last picture. Light stays bright. No rainbow and no sun.

## The fruit adds up

Basket at the start: **6 strawberries, 4 orange slices, 1 banana.**

| Boat | Seen in |
|---|---|
| strawberry 1 | 10, 11, 12; on the deck beside Mellow in 19 |
| strawberry 2 | ready at Pado in 13, leaves in 14, bumps Mellow in 19 |
| strawberry 3 | sails ahead in 17 |
| orange slice 1, Tori's | 17 |
| strawberry 4, slice 2, **banana**, slice 3, strawberry 5, slice 4 | the line of six in 20 |
| **strawberry 6, the late one** | turns slowly at the bend in 23, arrives in 28 |

On the porch: four plates, each with one strawberry and one slice. The banana lies on its own leaf in the middle, for everybody. Mellow ate the fifth strawberry. In 27 and 28 Tori and Pado hold their strawberries and Nubi his slice, so those are missing from their plates.

The blanket: flies and lies down (1, 2), bundle in Nubi's arms (3 to 7), lies on the porch floor as a bundle behind Tori's feet (9 to 16), spread smooth by Mellow (24 to 28).

## The friends, from today's models

| Friend | High | Head wide | Model to use |
|---|---|---|---|
| Tori | 4.5 | 2.8 | film 3 |
| Nubi | 4.9 | 3.9 with ears | film 3 |
| Mellow | 4.9, seated about 4.0 | 2.8 | film 3, **normal mouth** |
| Pado | 4.9 | 3.0 | film 4, the version with clean eyes |

## Rules in every shot

- "Picture" = how many studs fit from top to bottom. Its width is 0.56 of that.
- Caption at about 76 %. Faces and the thing that matters stay **above 72 %**.
- Nubi's ears may reach behind another head. Faces may not touch: 4 % of the width between them.
- **Heads stay up.** Who looks at something on the ground looks with the eyes and bends at the hips, at most 10 degrees of nod. Tori's snout hides her mouth from 15 degrees. Cameras from above (4, 12, 17) are for short looks, then the head comes up.
- Inner ends of the brows up when anyone looks down. Nobody looks cross, bored or blaming.
- Resting face: closed smile, open eyes. Mouth open only for the speaker and the one laugh.
- Arms at most 60 degrees to the side. Only Mellow sits.
- From shot 3 on a few drops on the heads, nothing on faces. No wet fur.
- No leaf boat ever passes another.

# 2. The shots

| # | Start | Length | Line | Picture | Camera |
|---|---|---|---|---|---|
| 1 | 0.0 | 2.1 | 1 | blanket flies, basket, four friends | low front, 19.5 |
| 2 | 2.1 | 1.8 | 2 | drop on Mellow's nose | face, 7.5 |
| 3 | 3.9 | 1.7 | 3 | Tori shuts the lid, points | medium, slanting, 18 |
| 4 | 5.6 | 1.2 | end of 3, 4 | Pado in the rain, others run | from above, 16.5 |
| 5 | 6.8 | 1.7 | end of 4 | **scenic wide** | side, high, 32 |
| 6 | 8.5 | 1.6 | 5 | Tori looks at Nubi's arms | medium, 17 |
| 7 | 10.1 | 2.5 | 6 | Nubi behind the bundle | close, from below, 8.5 |
| 8 | 12.6 | 1.6 | - | **Pado cannot move the basket** | whole figure, 12.5 |
| 9 | 14.2 | 1.7 | 7 | Tori looks at the rain | close, 9.5 |
| 10 | 15.9 | 1.4 | "Tori." | strawberry comes behind her back | low along the water, 17 |
| 11 | 17.3 | 2.3 | rest of 8 | Mellow and the boat | low, close, 9.5 |
| 12 | 19.6 | 1.6 | 9 | Tori finds it | from above, 12.5 |
| 13 | 21.2 | 2.3 | 10 | Pado waves at the basket | house side, 12 |
| 14 | 23.5 | 1.5 | 10 | down the stream to the porch | over Pado's shoulder, 20 |
| 15 | 25.0 | 1.9 | 11 | **Tori's hand in the rain** | close, 9 |
| 16 | 26.9 | 0.8 | end of 11 | feet step out | feet, 3.4 |
| 17 | 27.7 | 1.5 | - | her first boat | from above, 11 |
| 18 | 29.2 | 1.0 | 12 | she calls Mellow | house side, close, 8 |
| 19 | 30.2 | 1.8 | 13 | boat bumps his foot | low, close, 8.5 |
| 20 | 32.0 | 2.7 | 14 | **boats sail home** | glide, 9.5 to 21 |
| 21 | 34.7 | 0.8 | "Wait..." | empty basket | straight down, 7 |
| 22 | 35.5 | 1.8 | rest of 15 | three faces | low front, over the basket's rim |
| 23 | 37.3 | 1.7 | 16 | they run | front, moving back, 18.5 |
| 24 | 39.0 | 2.2 | 17 | **four plates** | from behind, rising, 21 to 17 |
| 25 | 41.2 | 2.5 | 18 | Tori and Mellow | two faces, 12.5 |
| 26 | 43.7 | 2.4 | 19 | the strawberry top | close, 7 |
| 27 | 46.1 | 1.8 | 20, "I hope it rains" | Tori, happy | close, 9 |
| 28 | 47.9 | 2.8 | "next time!" | all four, last boat | pull back, 20 to 23 |

Ends at **50.7 s**. Limit 55 s.

## Shot 1 · 0.0 to 2.1 · line 1, "Picnic time!" (voice 0.8)
- **Camera:** front, az 0, 11 degrees down, aimed at (1.0, -2.5). Picture 19.5, but the basket stands 6 studs nearer and takes 27 % of the width. Still.
- **Where:** basket in front at (1.8, 0.4), lid open to the left, fruit above the rim. Behind it the blanket. Behind that, left to right: Tori (4.2, -5.9), Pado (1.5, -8.4), Mellow (-1, -5.9), Nubi (-3.9, -8).
- **During:** first frame: the blanket is **already up in the air** as a round arch, daylight and four pairs of feet under it, the open basket clear in front. Tori and Mellow hold its two back corners. It sinks, covers nobody after 0.3 s, and lies flat at 0.5. Four faces. Tori lets go, chest out, arms a little open, says her line.
- **Looks:** Tori to us. The others at the basket, then at her.
- **Contact:** 0.0 cloth whoosh. 0.5 soft flop, a few grass blades hop at the edge.
- **Join:** Mellow's head tips back a little. Next picture is his face.

## Shot 2 · 2.1 to 3.9 · line 2, "My nose is wet." (2.3)
- **Camera:** az -22, a little from above. Picture 7.5, his face 29 to 63 %. Still.
- **During:** at **2.15** one fat drop lands on his nose and sits there, round and shining. He holds still, pupils a little inward and down, then tells us calmly, warm closed smile after it.
- **Contact:** 2.15 one clear water drop, with a tiny crown on the nose.
- **If the small eyes do not show it:** no crossed eyes, only a slow blink and a short look down.
- **Join:** a second drop passes in front of him. His eyes go up.

## Shot 3 · 3.9 to 5.6 · line 3, "Rain! Under the..." (4.2)
- **Camera:** slanting, az 14, 14 degrees down. Picture 18. Slow push in.
- **Where:** Tori left of the basket at (4.2, -0.2). Nubi right (-1.3, -2.6). Pado small behind, he comes forward from (3.6, -8.8) to (3.6, -5.5), so that he does not jump to his place in 4. Mellow half behind Nubi (0.9, -7.2), already turning to the right.
- **During:** at 4.0 the lid swings shut under her hand (short, 0.25 s). Head up: "Rain!", open, excited eyes. On "under" her arm goes out to the right, toward the house. Nubi has the blanket in both arms, one corner trailing.
- **Looks:** Tori to us, then right. Nubi at the blanket. **Pado up at the sky, already smiling.**
- **Contact:** 3.9 light rain starts and stays to the end. 4.0 basket lid, soft creak. 4.4 cloth rustle.
- **Join:** the arm points right, and in the next picture they run right.

## Shot 4 · 5.6 to 6.8 · "...roof!", line 4, "Hooray!" (6.1)
- **Camera:** from above, 36 degrees down, az -8. Picture 16.5, moving in to 12 on Pado. Shut basket in front.
- **Where:** Pado left, his last steps from (3.6, -5.5) to (3.6, -3) in the first 0.4 s. Mellow (-0.2, -7.4) and Nubi (-3, -7.8) leaving to the right, Tori already half outside.
- **During:** the three run out on the **right**. Pado does not. He opens his arms wide (not up), turns his face to the sky and bounces on his toes.
- **Contact:** running steps in wet grass, getting quieter. Two tiny drops hop off his hands.
- **Join:** "Rain!" is heard over the wide picture.

## Shot 5 · 6.8 to 8.5 · end of line 4 · **scenic wide, the only one without fruit**
- **Camera:** side and high, az 14, 13 degrees down. Picture 32. Very slow move to the right with the runners.
- **Where:** in front wet grass and a few flowers, in the middle three friends one behind the other, Mellow (-1.4, -6), Nubi with the bundle (-4.4, -9), Tori first (-6.6, -12.2). On the right the house with porch, smoke from the chimney. Lilac hills and silver rain behind.
- **Size:** friends 13 to 16 % of the height. Not wider: below 12 % nobody is recognised.
- **Looks:** all three to the porch, right.
- **Contact:** quiet running steps. At 8.3 Tori's first foot on wood.
- **Join:** the wooden step carries into 6.
- **Too long?** This shot loses 0.5 s first.

## Shot 6 · 8.5 to 10.1 · line 5, "Where's the basket?" (8.6)
- **Camera:** front, az 10, 7 degrees down. Picture 17. Still. **The first dry picture:** rain in front of the roof, none under it.
- **Where:** Nubi left (-5.3, -16.6), Mellow behind in the gap (-7.9, -19), Tori right (-10.2, -15.4).
- **During:** Tori counts the friends with her eyes, sees the bundle, asks kindly, hands open. Nubi looks at his own arms: only blanket.
- **Looks:** Tori left at the bundle. Mellow at Tori. Nubi at the bundle.
- **Contact:** 8.5 to 8.9 last steps on wood, three friends, three sounds.
- **Join:** her look goes to the bundle. Next picture is the bundle.

## Shot 7 · 10.1 to 12.6 · line 6, "Um... I saved the blanket!" (10.2)
- **Camera:** az -10, a little from below. Picture 8.5. Still. The bundle's top edge at 60 %, so his mouth is free when he speaks.
- **During:** first only two eyes and two ears over peach cloth. "Um..." with a look to the left and to the right. On "I" the face comes up whole. On "blanket" he hugs it, very proud. Hopeful smile held 0.2 s.
- **Looks:** down at the bundle, then right at Tori.
- **Contact:** 10.9 cloth rustle as he comes up.
- **Join:** quiet half second of rain. Cut to what was left behind.

## Shot 8 · 12.6 to 14.2 · no words · **why the food will sail**
- **Camera:** whole figure, az 10, 14 degrees down. Picture 12.5. Still, so the basket can be seen *not* to move.
- **Where:** basket left. Pado right of it at (-1.3, -0.3), both hands on its side loop, leaning back to the right. The stream runs between them and us.
- **During:** **one** long pull, one thought after the other. In the first frame he is already leaning back. To 13.1 the basket tilts a hair and sinks back, his heels slide 0.3 stud. 13.0 a green leaf sails in from the left past his toes (13.0 to 13.7). He lets go, eyes on the leaf. 13.8 eyes to the basket, brows up: an idea.
- **Time:** this picture carries the reason for the whole film. **When the voices come out shorter than counted, the first spare time goes here, up to 2.0 s.**
- **Face:** round cheeks, playful effort, never angry. No groan.
- **Contact:** 12.7 willow creak. 12.75 heels in wet grass. 13.0 small trickle as the leaf passes.
- **Join:** the leaf leaves on the right, toward the house.

## Shot 9 · 14.2 to 15.9 · line 7, "No picnic today..." (14.3)
- **Camera:** front, az -8. Picture 9.5, her face 28 to 51 %. Still.
- **Where:** Tori at the right front of the porch (-10, -15.4). A line of drops falls from the roof edge in front of her.
- **During:** she looks out at the rain, to the **right**, away from the stream. Shoulders sink a little. Head stays up. Hands together.
- **Face:** inner brow ends up, small closed mouth after the line, held 0.3 s. No sigh, no tears.
- **Contact:** rain a little nearer, two single drops from the roof edge.
- **Join:** her back is turned to the left. That is where the next thing comes from.

## Shot 10 · 15.9 to 17.3 · "Tori." (16.8) · **the child sees it first**
- **Camera:** low along the water, az 8, 6 degrees down. Picture 17. Goes along behind the leaf, 2 studs in all.
- **Where:** in front on the left the stream and a big leaf with one red strawberry, sailing away from us to the porch. Mellow sits at the end of it on the left (-5, -14.9), heels just over the edge. Tori on the right (-10.4, -15.4), looking out to the right.
- **During:** the leaf comes in from the left edge at 15.95, 28 % of the width, and sails to the pool. Mellow notices it at 16.5: eyes, then head. He says her name.
- **Looks:** Mellow down at the leaf, then right to Tori. Tori away. Nubi stands by the door (-7.4, -19.3) in the gap between them and looks at Tori. He sees the leaf last.
- **Contact:** trickle from 15.9.
- **Join:** the leaf reaches the edge of the deck.

## Shot 11 · 17.3 to 19.6 · line 8, "That strawberry has a boat."
- **Camera:** low, az 14. Picture 9.5. Slow push in.
- **Where:** Mellow seated left of the middle, the leaf with the strawberry right below him at 66 %, 39 % of the width.
- **During:** he says it as if it were the most normal thing. A small nod to the leaf on "boat". Kind closed smile.
- **Looks:** right to Tori, down to the leaf on "strawberry", right again.
- **Contact:** 17.4 soft leaf bump on wood, one ring in the water.
- **Join:** from the right Tori's shadow falls on the deck.

## Shot 12 · 19.6 to 21.2 · line 9, "Who sent it?" (19.8)
- **Camera:** front, from above, az 0, 28 degrees down. Picture 12.5. Still.
- **Where:** leaf in the middle at 65 %. Tori right (-8.8, -14.8), leaning in from the hips. Mellow whole on the left, watching her.
- **During:** she sees it at 19.7. Head up. Brows rise, eyes wide, small round mouth. Almost a whisper. On "sent" her eyes follow the stream back to the left.
- **Contact:** 19.75 one light bell, with the first change in her face.
- **Join:** she looks left. Next picture is who is there.

## Shot 13 · 21.2 to 23.5 · line 10, "Me! The basket's too heavy." (21.3)
- **Camera:** from the house side, az 105, 8 degrees down. Picture 12. Slow push in.
- **Where:** Pado in the middle (-1, -0.5), the basket behind him with its lid open, a leaf with a strawberry in the water on the left.
- **During:** a big wave with one arm, out to the side. On "heavy" he pats the basket and shrugs, laughing. He is pleased, not tired.
- **Looks:** right, to the porch far away.
- **Contact:** 22.6 one pat on willow. Trickle.
- **Join:** he bends to the leaf.

## Shot 14 · 23.5 to 25.0 · "The rain helps!"
- **Camera:** behind Pado's shoulder, az -20, 22 degrees down. Picture 20. Still.
- **Where:** the back of his head left (needed: we look where he looks), the stream from his feet round the bend to the porch on the right, Mellow and Tori small under the roof.
- **During:** he gives the leaf a little push, and it sails off. Far away Tori puts both hands to her cheeks.
- **Looks:** he looks right down the stream, they look left up the stream.
- **Contact:** 23.7 soft slide of the leaf into the water. Rain rings on the stream.
- **Join:** the leaf is halfway to the porch.

## Shot 15 · 25.0 to 26.9 · line 11, "Pado, can I send..." (25.1) · **the turn**
- **Camera:** az 18. Picture 9. Very slow push in.
- **Where:** Tori at the edge of the deck (-8.8, -14.8). Water drops from the roof edge between her and us.
- **During:** she calls "Pado". Then one hand goes out, palm up, past the roof edge. 25.9 two drops land in it. She looks at the hand **with her eyes**, and the smile comes by itself.
- **Looks:** left to Pado, hand, left again.
- **Contact:** 25.9 and 26.1 two drops on her palm.
- **Join:** her weight goes forward.

## Shot 16 · 26.9 to 27.7 · "...one?"
- **Camera:** feet only, az 20, just over the ground. Picture 3.4. Still. No chin in the picture.
- **During:** her foot leaves the dry wood and comes down in wet grass at 27.05. Second foot, then she is off to the left. Behind her Nubi's feet step over the dropped blanket bundle and follow.
- **Contact:** 27.05 first wet step with a few drops (main sound). Then quick light steps.
- **Join:** feet leave on the left. The run itself is not shown.

## Shot 17 · 27.7 to 29.2 · no words · her first boat
- **Camera:** az 8, 20 degrees down. Picture 11. Still.
- **Where:** Tori left, toes at the bank (4.9, 2.6). At (4.9, 1) the water was 2 studs away, too far for her arms. Water and leaf in front of her at 69 %. Basket at the right edge. Strawberry 3 leaving on the right.
- **During:** the orange slice is already on the leaf in the first frame, her hand on the leaf. She sets it straight, lets go at 28.2, and it sails off. Hands to her chest, she beams, mouth closed.
- **Looks:** boat, then along with it to the right.
- **Contact:** 28.2 soft slide.
- **Join:** her head goes up, toward the house.

## Shot 18 · 29.2 to 30.2 · line 12, "Coming, Mellow?" (29.2)
- **Camera:** from the house side, az 105. Picture 8, her face 30 to 59 %. Still.
- **Where:** Tori alone, green hill and silver rain behind her, drops on her spikes.
- **During:** calls, one hand beside her cheek (not on it), brows up, happy. She hopes, she does not push.
- **Looks:** right, to the porch.
- **Join:** the answer comes from there.

## Shot 19 · 30.2 to 32.0 · line 13, "I'll wait here." (30.3)
- **Camera:** low, close, az 16. Picture 8.5. Still.
- **Where:** Mellow in the middle, his heels and the pool in front at 63 %. On the deck beside him the first strawberry on its leaf, so a sharp eye sees that he is collecting.
- **During:** says it comfortably. 31.4 strawberry 2 bumps his heel. He looks at it. **He looks at us** and holds that for 0.4 s, closed smile, one brow a little up.
- **Looks:** left to Tori, down, us.
- **Contact:** 31.4 soft leaf bump.
- **Join:** music lifts.

## Shot 20 · 32.0 to 34.7 · line 14, "Sail home, little boats!" (32.0) · **the big picture of the film**
- **Camera:** starts low beside the boats, az 8, 10 degrees down, picture 9.5 at (0.4, 2.1). Glides with them round the bend, then a little up to az -4, 17 degrees, picture 21 at (-4, -3.6).
- **Where:** six boats in a line, 2.4 studs apart: strawberry, slice, **banana lying along its leaf**, slice, strawberry, slice. At the end five to six of them lead to the porch, Mellow in the middle of the picture under the roof, house on the right.
- **During:** boats sail 3 studs a second, rock a little, turn slowly in the bend. Mellow sits up straighter when he sees them.
- **Size:** leaf 32 to 36 % of the width at the start, 13 to 20 % at the end.
- **Contact:** trickle with small glints, one tiny bump as the first boat meets a pebble. Music.
- **Join:** the picture cuts, and the music stops with it.

## Shot 21 · 34.7 to 35.5 · "Wait..." (34.8)
- **Camera:** straight down into the basket, 62 to 75 degrees. Picture 7, basket 69 % of the width. Still.
- **During:** **empty.** Willow floor, sage cloth rim, one tiny green leaf. Six little hands come onto the rim.
- **Contact:** 34.75 basket creak. Music silent for 0.8 s, rain stays.
- **Join:** now the three faces over the rim.

## Shot 22 · 35.5 to 37.3 · "who has the food?"
- **Camera:** front, low, just over the basket's rim, looking up a little. The rim runs across the bottom of the picture, three faces above it. Normal lens. Still.
- **Where:** Tori left, Nubi middle, Pado right, as they stand in 17, 23 and 24. Chins above 72 %.
- **During:** Nubi thinks with his whole face. On "who" his eyes get big. Tori looks at Pado, Pado at Nubi. At 37.0 all eyes go **right**, along the stream.
- **How (VP):** not from inside. That would need a separate build, and a wide lens bends the faces. Shot 21 has just shown that the basket is empty. Nubi in the middle stands a little nearer than the other two; their ears and spikes may overlap, the faces may not.
- **Join:** three noses to the right.

## Shot 23 · 37.3 to 39.0 · line 16, "Mellow!" (37.4)
- **Camera:** from the house side, az 115, moving back in front of them. Picture 18.5.
- **Where:** Tori left (-5, 0.3), Nubi middle and behind (-1.6, -1.7), Pado right (-2, -5.5). Heads 24 to 26 % high, all apart.
- **During:** one call together, laughing. They run, three different ways, and hop through the toe-deep bend. On the left the **late strawberry boat** turns slowly round itself.
- **Looks:** right, to the porch.
- **Contact:** three light splashes at 38.0, 38.2, 38.5, drops below the knees.
- **Never:** jumping into the water for fun, mud, lying in it.
- **Join:** the steps stop.

## Shot 24 · 39.0 to 41.2 · line 17, "The picnic is ready." (39.2) · **the second surprise**
- **Camera:** from behind the three, az -4. Starts at 10 degrees, picture 21. Rises in 1 s to 33 degrees, picture 17, then still for 1.2 s.
- **Where:** Tori (-6.6, -10), Nubi (-9.9, -9.6), Pado (-13.1, -10.2). Over their heads the porch: the smooth peach blanket, **four leaf plates** two by two at 45 to 50 %, the banana in the middle. Mellow left, face to us.
- **During:** they stop all at once. The plates come into view one row after the other. Mellow opens one hand toward them.
- **Looks:** they at the blanket, Mellow at them.
- **Contact:** 39.0 three steps stop. 39.9 one warm chord when all four plates can be seen.
- **Why backs:** the surprise is what they see. Faces follow at once.
- **Join:** Tori steps in.

## Shot 25 · 41.2 to 43.7 · line 18, "You saved some for us!" (41.3)
- **Camera:** front, az 10. Picture 12.5. Still.
- **Where:** Mellow seated left (-5, -14.9), Tori right (-9, -15.9), one plate between them, low.
- **During:** Tori looks at the plates, then at him, hands on her chest. Stress on "us". Then for 0.5 s only Mellow moves: a small closed smile, head a little to one side.
- **Looks:** at each other.
- **Contact:** none. Only rain.
- **Join:** he looks at his own hand.
- **Too long?** This shot and line 18 go second.

## Shot 26 · 43.7 to 46.1 · line 19, "I only ate one." (43.9)
- **Camera:** close, az 18. Picture 7. Still.
- **Where:** Mellow's face, his hand beside it at 48 % of the height, 63 % from the left.
- **During:** the hand is closed until "one". Then it opens: one little green strawberry top, like a small star. Eyes to us, to the top, to us. Shy, honest, a bit pleased.
- **After:** 45.6 the others laugh beside the picture, short and warm.
- **Contact:** a tiny soft tap at the opening. Laughing without words.
- **Join:** the laugh runs on into Tori's picture.

## Shot 27 · 46.1 to 47.9 · line 20, "I hope it rains..." (46.2)
- **Camera:** az -16. Picture 9. Slow push in.
- **Where:** Tori at the back of the blanket (-7.2, -18.8), strawberry in her hand at chest height, rain behind the post.
- **During:** she hugs the thought: shoulders up, both hands round the strawberry. Stress on "rains", with a look out at the rain.
- **Join:** the camera lets everybody in.

## Shot 28 · 47.9 to 50.7 · "next time!" · **last picture**
- **Camera:** front, az 2, 12 degrees down. Picture 20, pulls back slowly to 23 and stops at 50.2.
- **Where:** left to right: Mellow (-5, -14.9), Tori (-7.5, -19), Nubi (-10.7, -19.3), Pado (-12.5, -15.8). Blanket and plates in the middle. Posts, roof and silver rain as a frame.
- **During:** Tori lifts her strawberry a little, Nubi his slice, Pado bounces. At 49.3 **the late boat with the last strawberry** bumps Mellow's heel. He looks at it, and the others at him. Small laugh, held to the end.
- **Contact:** 49.3 soft leaf bump, last notes ring out over the rain.
- **Never:** sun, rainbow, a song, a row with arms round shoulders.

# 3. New things to make

Sizes in studs. A friend is 4.5 to 4.9 high, a foot about 0.9 to 1.2 long. "Seen as" is the word a stranger must say within one second at 180x320.

| Thing | For | Size | States | Look | Seen as | Copyright: never | Film 8 |
|---|---|---|---|---|---|---|---|
| **Rain stream** | 4, 5, 8 to 28 | 2.2 wide, 0.1 high, pool 3.6 | dry pebbles, wet, running (one switch) | clear pale blue, **grass and smooth pebbles seen through it**, soft grass lips 0.15 to 0.25 high on both banks so that it lies *in* the meadow, moving glints, rain rings on its own surface | "water", "a little river". Not "road", not "mud" | dam, bridge, muddy puddle | **yes**, wider, as the brook |
| **Leaf boat** | 8 to 28 | 1.8 x 1.3, edge raised 0.2 | one model. Empty, with fruit, and clean and dry as a plate (1.5 round). Banana leaf = same, 1.25 times longer | thick, fresh green, pale middle vein, short stem, like a small dish | "a leaf", with fruit "a strawberry on a leaf" | sail, mast, paper boat, toy duck, lily pad with a notch | yes |
| **Strawberry** | 1, 10 to 28 | 0.75 high, a little larger than life | whole | warm red, pale dots, green star on top, lying a bit on its side | "strawberry" | a face | food, if needed |
| **Orange slice** | 1, 17, 20, 24, 28 | 0.95 across, 0.22 thick | one round slice | rind, white ring, eight juicy segments | "orange" | - | " |
| **Banana** | 1, 20, 24, 28 | 1.7 long | whole, in its skin | plump curve, two brown tips | "banana" | - | " |
| **Strawberry top** | 26 | 0.55 | one | five green points and a tiny red rest | "strawberry" or "the green bit" | - | no |
| **Basket** | 1, 3, 4, 8, 13, 14, 17, 21, 22 | 2.6 x 2.0 x 1.7 | open, shut, empty (fruit is one group switched off) | honey-brown willow in wide, fat strands, sage-green cloth edge, **two side loops to pull, no high handle**. Flat lid, hinge on the left. Fruit heaped over the rim | "basket", open "a basket with fruit" | yellow basket with a round lid, red and white check, honey pot | yes |
| **Blanket** | 1, 3 to 7, 9, 16, 24 to 28 | 6 x 4.4 | arch in the air, half down, flat; bundle in the arms (2.6 x 1.8 x 1.6); bundle on the floor is the same | plain peach, a slightly deeper stitched edge, soft folds | "blanket" | check, stripes | bundle yes |
| **Porch** | 5, 6, 7, 9 to 12, 14, 15, 16, 19, 20, 24 to 28 | floor 12 x 8.6, roof edge 6.6 high | one | plain warm boards, two round posts, a simple shingle roof in the house's cream and honey | "little house", "roof" | paper flowers or birds, clocks, trolley, mushroom or leaf as shelter | no, but the house keeps it |
| **Dry box for rain** | same | the porch plus 0.5 | - | rain and rings switched off inside | it is dry there | - | yes, for any roof |
| **Roof drops** | 6, 9, 15, 28 | a row at y -13.5 | few | single drops from the edge | - | - | no |

**Reused:** meadow, house, hills and smoke of `kids_meadow`; approved rain `rain`, `medium`; water of `puddle_kids` as the start of the stream's surface; grass and water bits at the feet; smooth run and walk, `look_at`, `reach`, `surprise`; floor sit with the film 3 values for sinking.

**New movements:** pulling with both hands on a loop (8), two friends holding blanket corners (1), carrying a bundle (3 to 6), laying a hand on a leaf and letting go (17), three running abreast through toe-deep water (23). Everything else exists.

**Mellow's seat:** legs straight forward on the deck, heels 0.1 to 0.3 over the edge. So the leaf, whose edge floats at about the same height, can really bump him.

**Sounds.** Have: cloth, grass and wood steps, small splash, film 5's soft rain. New: trickle (one loop, near and far), single drop, soft leaf bump, willow creak, leaf slide, roof drops, one light bell, one warm chord, two short laughs (26, 28). Rights check for each. Every one must be heard on a phone. Nobody says a sound.

# 4. Picture tests, in this order

All at 180x320, without caption, shown to someone who does not know the film. **No finished prop before its test has passed.** Cameras, sizes and places are those of the shots named. Simple shapes are enough for 2 and 3; test 1 needs real colour.

| Order | Test | Passes if | Cheaper way if not |
|---|---|---|---|
| **1** | **Strawberry on its leaf on the stream:** one still of 10, one of 20 at the end, real colours and rain. First because 15 shots need it | within 1 s "water" and "strawberry"; nobody says road, mud or dirty; asked "would you eat it?" yes; the fruit is clear of the water by 0.1 | deeper blue with a white edge of light; camera lower so that sky shows in it; then only the bend and the pool are water close up, and a pale shining ribbon in the wide pictures |
| **2** | **Porch:** stills of 6, 24 at the end, and 28, with rain | no streak and no ring under the roof, rain clearly in front of it; four faces 4 % apart and above 72 %; "how many plates?" gets "four" | banana off the blanket; plates 1.2 times larger; rain only in front of the roof (one layer near the camera) in all porch pictures |
| **3** | **Heavy basket:** three stills of 8 (12.7, 13.3, 13.9), then the moving 1.6 s in grey | "it's too heavy" from the stills alone; he looks playful; in motion the leaf is noticed | basket 1.2 times larger and the fruit showing under a lid that will not close; then shot 8 takes 0.3 s from shot 7 |
| **4** | **Blanket, first second:** frames 0, 4, 8, 12 and the moving 0.8 s | "blanket" and "picnic"; the basket with fruit is seen in frame 0; no corner goes through a friend; no jump between the shapes | **one try only.** Then the script's other opening: Tori and Nubi set the big open basket down in front of the camera at 0.3 s, the blanket already lies there |

Along with these, in simple blocks and captions in: 1, 3, 4, 14, 22, 23, 25.

The copyright team looks once at basket, blanket, leaf boat and porch when they are finished, and at the thumbnail. **Thumbnail:** strawberry on its leaf, big, Tori's amazed face behind it (near shot 12).

# 5. Voice notes

Approved voices: `tori`, `mellow`, `nubi`, `pado10`, narrator `af_heart`. All lines friendly enough for a 3-year-old to copy. Nobody annoyed, tired, whining or blaming. **No spoken sound words and no added words.** Breath and laughing may not turn into words.

| # | Who | Length (s) | Feeling and tempo | Stress, pause | Must not happen |
|---|---|---|---|---|---|
| 1 | Tori | 0.9 | bright, proud, quick | **picnic** | shouting, an announcer |
| 2 | Mellow | 1.6 | calm, high, kind, slow | even | complaining, sounding bored |
| 3 | Tori | 1.6 | surprised, quick, like a game | tiny stop after "Rain!", **roof** | fear, ordering about |
| 4 | Pado | 0.9 | pure joy, raspy shout | **Rain** longer than "Hooray" | screaming that hurts on a phone |
| 5 | Tori | 1.2 | a little out of breath, curious | rises at the end | blame |
| 6 | Nubi | 2.2 | unsure, then very proud | 0.4 after "Um", **blanket** | sounding guilty or silly |
| 7 | Tori | 1.5 | small, soft, slow | falls gently | sigh, crying |
| 8 | Mellow | 2.7 | matter-of-fact, friendly | **0.5 after "Tori."** (the cut lies there), **boat** | joking voice, excitement: the fun is that he has none |
| 9 | Tori | 1.2 | amazed, nearly a whisper | **who** | so quiet that a phone loses it |
| 10 | Pado | 3.5 | called from far, laughing, glad of his helper | 0.3 after "Me!", 0.4 after "heavy" (cut), **rain** | effort, groaning. Full loudness, distance only as a little room |
| 11 | Tori | 2.2 | eager, each word a bit brighter | 0.3 after "Pado", **I** | begging |
| 12 | Tori | 0.9 | warm, called over | rises on "Mellow" | pressing him |
| 13 | Mellow | 1.4 | comfortable, kind | **here**, relaxed end | sad, left out, stubborn |
| 14 | Narrator | 1.9 | merry, waving off a ship | **home** | **singing. She speaks it**, no melody, no long drawn notes: there is a protected song with a similar phrase |
| 15 | Nubi | 2.3 | slow thinking, then a discovery | 0.5 after "Wait" (cut), **who** | worry, accusing |
| 16 | three | 0.6 | together, laughing, surprised | one call, Tori a hair first | scolding. Record each alone, then mix |
| 17 | Mellow | 1.8 | calm, very kind | small smile on "ready" | showing off |
| 18 | Tori | 2.3 | touched, quieter than before | **us** | sobbing |
| 19 | Mellow | 1.8 | honest, a little shy | 0.2 before **one** | guilty |
| 20 | Tori | 2.7 | happy, from the whole heart | **rains**. Can breathe after it, the cut lies there | shouting |

- Silences that carry the story and stay: before 7 (Pado), before 8 (the leaf), before 15, before 17.
- Check each finished line by writing it down from hearing, and "Pado" and "Mellow" by their read sounds.
- All speech together is about 35 s. **If it gets 13 % longer the film is 55.3 s:** then shot 5 loses 0.5 s (54.8 s). If that is still too long, shot 25 with line 18 goes (about 52 s).

# 6. What the drawing costs

50.7 s are about **1,220 frames**. Film 4 needed 45 s a frame at full quality with two at once: about **15 hours**, if film 7 is as heavy. Water has never been measured.

| Heavy | Why | Lighter |
|---|---|---|
| 20, 14 | much water, six boats, house, hills, rain | far layer of meadow as one still picture behind a fixed camera in 14; in 20 only the grass near the path of the camera |
| 5, 28, 24 | everything in the picture at once | 5 is only 1.7 s; in 24 and 28 the meadow behind the house is not seen and is switched off |
| 10, 11, 12, 19 | water close to the camera | water as **one** see-through skin, no second layer, no real bending of light; pebbles painted into the ground |
| 1 | cloth | three shapes, no calculated cloth |

- Rain itself is cheap: 0 to 3 % when measured, the same rain in every shot, so it also fits across cuts.
- Rings only on the stream and only near the camera. None in the grass.
- One leaf model, one strawberry, one slice, used again and again. Weave, boards and wood grain as surface, not as shape.
- Lifting the quality in only some shots makes cuts visible: all shots 16 samples.
- **Measure test 1 in seconds a frame.** Over 60 s with two at once: lighten the water before the preview, not after.

# 7. Work order

The computer is busy with film 6. "Computer" = Blender or the voice tools.

| Step | What | Computer | At the same time as |
|---|---|---|---|
| 1 | Vice-president reads this plan | no | 2 |
| 2 | Designs in words with three real-life signs each: stream, leaf, basket, blanket, porch. Code of the stream line, leaf, fruit and dry box, not drawn | no | 1, 3 |
| 3 | Sound search and rights check, list of picture events with times | no | 2 |
| 4 | Voices, heard back, then to the CEO | **yes, short** | 2, 3 |
| 5 | **Tests 1 to 4 in one session** | **yes** | 2 for what does not hang on a test |
| 6 | Faces first: Tori, Nubi and Mellow are film 3 models, from **before** the CEO's word about marks under the eyes. Smooth them, check brows up, lids, mouth states. Pado is done | **yes, short** | 7 |
| 7 | Plan with real word times, positions, movements (calculation only) | no | 6, 8 |
| 8 | Finished props, set change, porch, one look each by the copyright team | **yes, short** | 7 |
| 9 | Grey film with sound, stranger, vice-president | **yes** | 10 |
| 10 | Music and mix | no | 9 |
| 11 | Full-quality stills: largest face of each friend, water, 5, 20, 24, 28 | **yes** | thumbnail, title, texts, tags |
| 12 | Colour preview, CEO, then the final, riskiest shots first | **yes** | film 8 |

Voices and tests 1 and 3 decide the most. Nothing waits for the blanket.

# 8. Check against the script

| Check | Result |
|---|---|
| Every line placed | all 20. Lines 3, 4, 8, 10, 11, 15 and 20 run across a cut, each at a pause or on a word named above |
| Calm | 28 cuts in 50.7 s, 1.8 s each (film 6: 25 in 51). **If the grey film feels busy, join 18 into 17**: she lifts her head and calls in the same picture. Then 21 into 22 |
| Time | the 28 lengths add up to 50.7 s. Longest 2.8 (28) and 2.7 (20), shortest 0.8 (16, 21). Nothing over 3 s |
| Things named in the words are seen | picnic 1, nose 2, roof 5 and 6 (named at 3, pointed at), basket 3, 4, 8, blanket 7, strawberry and boat 10, 11, heavy 8 then 13, rain 3 to 28, boats and home 20, food gone 21, plates 24, "one" 26 |
| Looks fit the map | to the porch = right: 3, 13, 14, 18, 22, 23. To the picnic spot = left: 12, 15, 19. Tori looks right in 9 and 10 on purpose: the leaf comes behind her back |
| Same side from shot to shot | Tori left, Nubi middle, Pado right in 22, 23, 24 and again in 28, with Mellow left of Tori from 24 on. On the porch Mellow is always left and Tori right of him, from 10 to the end. Between 25 and 27 she walks round to the back of the blanket, unseen during 26 |
| Cameras | from above 4, 12, 17, 21; from behind 14, 24; over the rim 22; from the house side 13, 18, 23; feet 16; along the water 10, 20; real moves 20, 23, 24, 28. 25, 26 and 27 are three quiet faces in a row, on purpose, and differ in size and side |
| Seen without sound | rain 2, 3; forgotten basket 6, 8; idea 8; answer 10, 13, 14; Tori's turn 15, 16; everything gone 21; surprise 24 |
| Avoid list | no umbrella, sail, bridge, race, check pattern, rainbow, sun, coat or boots |

**Where the picture differs from `dialogue.md`** (words the same):

| Line | Change | Why |
|---|---|---|
| 1 | basket in front of the blanket, on the grass | on the blanket Nubi could not pick the blanket up |
| 4 | the three run out on the **right** | the house is on the right in the whole film |
| 9 | from above at 28 degrees, not straight down | straight down we would see the back of her head |
| 12 | we see Tori's face, not Mellow over her shoulder | the speaker's mouth is visible; small, dry Mellow is seen in 14 and 20 |
| 15 | first one short look into the empty basket, then the faces over its rim | from inside one cannot see that it is empty, and it costs a separate build |
| 20 | in two pictures, Tori near, then all four | no shot over 3 s |

**Not checked:** no picture, no sound. Water and cloth have never been drawn by us. Head places are calculated for standing figures, leaning and running move them.
