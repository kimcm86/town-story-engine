---
name: kids-episode
description: Make one 40-second-plus kids animation episode (original animal friends, ages 8 and under) through the 꼬마숲 studio pipeline with every approval gate - idea, script, staging, render, two review passes, copyright, legal, general-manager test, CEO sign-off. Use when the user asks for a kids episode, "키즈 영상", "에피소드 만들어", or picks an idea from studio/ideas/inbox.md.
---

# Kids episode (꼬마숲 스튜디오)

You are the 총괄팀장. Talk to the user (대표님) in Korean; everything in the video is English.
Rules: `STUDIO.md`. Staging rules: `bounce/STORY_PIPELINE.md` section 8. Team leads: `.claude/agents/`.

## 0. Before anything
- Read `studio/archive/lessons.md`. Every lesson applies to this episode.
- Start the gate record: `python tools/studio_gate.py start <name>`. After each step below, record it:
  `python tools/studio_gate.py pass <name> <gate>` (the tool refuses to skip a gate).

## The fix loop (always)
- Any gate that fails (review finding, copyright, legal, GM test, CEO): `python tools/studio_gate.py fail <name> <gate>
  --reason "..." [--fix-at <step>]`. It writes a meeting note in `studio/meetings/`: fill in cause, decision and owner,
  call the team leads (meeting), fix, then walk EVERY gate again from the fix point, in order, until all pass.
- Any bug found at any moment: `python tools/studio_gate.py bug <name> --reason "..."` (same loop; it is also written
  to lessons.md). Fill in cause and prevention after the meeting.
- The same gate failing 3 times: report to the user (대표님) before trying again.
- Note the episode in `studio/archive/episodes.md` with status "기획".

## 1. Idea (gate: 총괄 승인)
- Pick from `studio/ideas/inbox.md` or the user's idea. Planning lead gives 3 options (popular / niche / mixed).
- Approve one in writing in the inbox (status 승인) and say why in one line.

## 2. Script (40 s minimum)
- 100-125 words, sentences of 10 words or fewer, a hook in the first line, problem → try → twist → warm ending →
  one-line lesson. Every line must be showable with existing verbs and props, or listed as an R&D request first.
- Save `scripts/<name>.md`. Run **pass 1 (content review)** now with the studio-review skill. Fix before staging.

## 3. Voice and staging
- `python make_video.py new <name> --script scripts/<name>.txt`
- `python audio_tools/make_voice.py bounce/clips/<name> --provider edge --voice en-US-AvaNeural --speed 0.95`
- `python make_video.py voice <name> --target <seconds>`; the final length must be **≥ 40 s**. If it is shorter,
  go back to the script, do not stretch the voice.
- plan.json: set `kids_meadow`, life [0,0], every line staged. Groups stand in a diagonal line (not side by side),
  hand shots use `height: shoulder`, nothing behind a head.
- `python make_video.py check <name>` until **0 problems**.

## 4. Render
- `python make_video.py preview <name>` (CPU: about 3.5 min of render per second of video; run it in the background).
- Fix only changed segments with `bounce/tools/story_render.py <clip> --segs a,b`.

## 5. Reviews (studio-review skill)
- First the bug gate: `python tools/bug_check.py <name> --preview --record` must report 0 bugs (it loops back by itself if not).
- Pass 2 (screen) on every `sheet_*.jpg` + ffprobe. Fix, then look again from the start.
- Copyright report, then legal report if any legal point came up. Missing report = no sign-off.

## 6. 총괄 test and sign-off
- Watch the result yourself: approve / ask for fixes / reject, written in `studio/reviews/<name>-gm.md`.
- Only then hand the file to the user with title, description, tags and "Made for kids: yes". Ask them to listen.
- Update `studio/archive/episodes.md`. Any mistake found on the way goes to `studio/archive/lessons.md`.

## Teamwork (always)

- Before each step, read `studio/comms.md` for hand-offs and questions sent to that team.
- Pass every gate with `--note` saying what was done and what the next team must watch for.
- When a step touches another team's work, ask early with `studio_gate.py ask` and record the reply with `answer`.
  Partner teams are in STUDIO.md, "협업과 소통".
