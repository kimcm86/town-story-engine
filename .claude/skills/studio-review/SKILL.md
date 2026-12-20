---
name: studio-review
description: Run the 꼬마숲 studio reviews and write the reports - pass 1 content review of a kids script, pass 2 screen review of rendered contact sheets, character checklist, copyright look-alike check, legal clause check. Use for any "검수", "검토", review of a kids episode, or before a sign-off.
---

# Studio reviews

Every report: `studio/reviews/<episode>-<kind>.md`, in Korean, in this order:
**결론 한 줄 (통과 / 수정 필요 / 반려) → 근거 → 남은 문제 → 다음 할 일.** Write "확인 못 함" for anything not
checked. A report with open problems can never say 통과.

After every report, record the gate: 통과 → `python tools/studio_gate.py pass <name> <gate>`; 수정 필요 / 반려 →
`python tools/studio_gate.py fail <name> <gate> --reason "..."` (this starts the fix loop: meeting → fix → every later
review again). A bug noticed during any review → `python tools/studio_gate.py bug <name> --reason "..."`.

## Pass 1: content (`-pass1.md`)
- [ ] 40 s or longer (words / 2.5 ≥ 40, or measured voice length)
- [ ] Hook in line 1, then problem, try, twist, warm ending, one-line lesson
- [ ] The twist makes sense and is set up earlier (no surprise from nowhere)
- [ ] Short easy English, no scary, hurtful, teasing or dangerous-to-copy moments
- [ ] Every line can be shown with existing verbs, props and places
- [ ] No names, catchphrases or songs from other shows

## Pass 2: screen (`-pass2.md`)
Open every `bounce/clips/<episode>/sheet_*.jpg`. For each problem give time, beat, what, why, fix.
- [ ] Nobody cut off, tiny, overlapping, back of head, hidden behind another
- [ ] Nothing behind a head that reads as a hat (trees, houses)
- [ ] Held items sit in the hand; faces match the line; characters keep their own colours
- [ ] No camera inside a prop, no empty or black frames, no popping
- [ ] Captions match the words on screen; motion is smooth, no jumps between frames
- [ ] `ffprobe`: 1080x1920 (or note the preview size), fps, length ≥ 40 s, an audio stream
After fixes, look at every sheet again from the start (fixes break other shots).

## Character check (`-character.md`)
Line up the cast (one frame each) and check shape, eyes, colour, silhouette, and every new expression.

## Copyright (`-copyright.md`)
- Compare each character with well-known preschool shows (shape + colour + species + name + catchphrase together).
  Name the closest show and say why ours is different; if it is close, it fails.
- Sounds, music, fonts, textures: each must appear in a `LICENSES.md` in `assets/`. Unknown source = not usable.

## Legal (`-legal.md`)
- Top line: "법률 자문이 아님". Quote every clause from its official source (www.law.go.kr, the platform's own
  policy page) and compare line by line in a table: clause / original text / our reading / match.
- A clause whose original text was not fetched is marked "원문 미확인" and is not used for a conclusion.
