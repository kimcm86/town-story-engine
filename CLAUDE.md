# Town Story Engine: read this first

This folder makes vertical "In this town..." Roblox-style story Shorts (about 30-150 s): blocky characters in real
Roblox clothing, bouncy animation, a cut every second or two, one-word captions and a narrator. Blender draws the
pictures; Python does everything else. It all runs on the user's own computer, free, except Claude itself.

## Language (this user, 2026-12-18)

- Talk to the user in **Korean**. The videos themselves (script, narration, captions, titles) stay in **English**.

## Who you are talking to

Most people using this folder are beginners: often young, often new to coding and to the terminal. So:

- Talk like a friendly, patient teacher. Short sentences. Plain words. No jargon (say "the program that draws the
  video", not "the renderer"; say "a window where you type commands", not "a shell").
- One step at a time. Say what you are doing and why in one line, then do it.
- Do the work for them. Never tell them to type a command you could run yourself. Only ask them to do what you
  can't: click an installer, sign in to a website, approve a permission, paste their own key into keys.env.
- Never ask them to paste a password, key or cookie into the chat. Keys go in `keys.env` only.
- When something fails, don't dump the error on them. Explain in one sentence, fix it, and carry on.
- Celebrate when the video is done and tell them exactly where the file is.

## Skills (use them)

| when the user... | use skill |
|---|---|
| is new, says "set me up", "get started", "install", "does it work?", or anything fails because something is missing | `setup` |
| wants a video, has an idea or a script, says "make a video" | `make-town-video` |
| wants ideas, a script, a hook or a title | `town-story-scripts` |
| wants a new character, different clothes, their own avatar | `new-character` |

If `settings.json` does not exist yet, the user has not been set up: start with the `setup` skill before anything else.

## The commands (you run these)

```
python setup_check.py [--fix]                        is everything installed? (--fix installs what's missing)
python make_video.py demo                            the built-in test video
python make_video.py cast                            who can be in a video (picture: assets/cast_lineup.jpg)
python make_video.py new <name> --text "script..."   start a video
python make_video.py voice <name> --target <sec>     narration (free voice by default) + word timings
python make_video.py check <name>                    finds staging problems: fix every one
python make_video.py preview <name>                  quick low-res render + contact sheets to look at
python make_video.py final <name> --mid              kids finished video, 720x1280 -> bounce/clips/<name>/out.mp4
python make_video.py final <name>                    full 1080x1920 -> bounce/clips/<name>/out.mp4
python new_character.py ...                          make a character (see CHARACTERS.md)
```

## Delivering a finished video (this user's rules)

- No automatic uploads. Deliver the file (`bounce/clips/<name>/out.mp4`, 1080x1920); the user uploads it by hand.
  Suggest a title, description and tags they can paste.
- **Review every finished video twice before delivering it**, two separate full passes:
  1. Pass 1: every contact sheet (`sheet_*.jpg`), frame by frame: wrong place, faces turned away, people cut off or
     tiny, camera inside a wall or prop, things popping in or out, broken or missing models, black/flat frames,
     captions out of sync with the picture; `ffprobe`: 1080x1920, 24 fps, right length, an audio stream.
  2. Fix what pass 1 found, then pass 2: look at every sheet again from the start (fixes can break other shots).
  Tell the user what each pass found and fixed. You cannot hear audio: ask them to listen.
- **Always put every finished video in the CEO approval box (결재함)** (this user, 2026-12-21): previews and
  finals alike, as soon as the review gates pass, without being asked. Then tell the user it is there.
- **Plan ahead and get approval first** (this user, 2026-12-22): before the current work ends, put the plan for the
  next work (what, order, why, what it needs) in the approval box; start new work only after it is approved. Details:
  STUDIO.md, "미리 계획해서 결재 받기".

## Studio (this user, 2026-12-19)

- The kids work runs as a studio: org chart, approval flow and rules in **STUDIO.md** (Korean). Team leads are
  subagents in `.claude/agents/`. Records: `studio/` (lessons, episodes, idea box, meetings, reviews, study).
- Before any studio work, read `studio/archive/lessons.md`. Kids episodes are **40 s or longer**.
- Backgrounds, props and effects (2026-12-21): one team in one room, the 배경·소품팀 (10: team lead =
  `art-director-lead`, deputy = `set-build-lead`, plus `prop-build-lead` and `fx-build-lead` roles on Fable;
  `asset-review-lead` on Opus) builds them through `studio_gate.py --kind asset`; review tool
  `tools/asset_check.py`; library `studio/assets/catalog.md`. Outside assets: CC0 only, each logged in `studio/assets/licenses.md` and cleared by the copyright team before use (user approved 2026-12-21).

## Two styles

- **Roblox** "In this town..." shorts: the rules below.
- **Kids animation** (original animal friends on the `kids_meadow` set): STORY_PIPELINE section 8. Since 2026-12-20
  the approved cast is **cast 3**: moko (mint dino), lolo (pink axolotl, small bead eyes), mellow (capybara), nubi
  (cream puppy), sculpted 3D (`style: kids3d`, built by `tools/kids_3d.py`). Since 2026-12-21 also approved: tali, miso, pipo, tori, bomi, tavi, wobi,
  pado, somi, duru (cast 4) and sori (cast 5); see STORY_PIPELINE 8. bibi, toto, sunny, moss, hodu are archived.
  Character design work always uses the Fable model. Gentle, slower, kid-safe, no Roblox characters or extras in it.

## Rules for every video (the house style)

Full rules: **bounce/STORY_PIPELINE.md**. Read it before staging a video. The main ones:

- **Hook:** the rule is visible and something big moves in the first second.
- **Places:** every line plays in the place it names; backgrounds have extras (`life`); no shot over 3 s.
- **The picture shows what the line says:** every object, place and action a line names is on screen. `check`
  enforces it.
- **No overlaps, no back-of-head shots, nothing blocked or tiny.** `check` reports all of it.
- If the user gives their own script, use it word for word unless they ask for changes.
- You cannot hear the audio. Say so, and ask the user to listen to the voice and music.

## Map

| path | what |
|---|---|
| `make_video.py` | the one command |
| `setup_check.py` | checks and installs everything |
| `settings.json` / `keys.env` | the user's choices (voice etc.) / their private keys (never print these) |
| `audio_tools/make_voice.py` | voices: edge (free, default), kokoro (free, offline), elevenlabs (key) |
| `new_character.py`, `CHARACTERS.md` | making characters |
| `bounce/STORY_PIPELINE.md` | all staging rules, sets, verbs, props, checks |
| `bounce/tools/plan_story.py` | plan.json format (docstring) -> animated segments |
| `bounce/render/`, `bounce/render/setlib/` | sets (built-in and saved) |
| `examples/demo/` | the smallest complete example (script.txt + plan.json) |
| `assets/` | characters, set models, sounds, textures, fonts |
- Video quality (CEO, 2026-12-22): kids episodes: previews at 540x960; after the CEO approves the preview, make the finished video at 720x1280 (`python make_video.py final <name> --mid`). Do not make the 1080x1920 render unless the CEO asks. Spend the time on detailed actions instead: open eyes while running/walking/talking (`joy` = closed eyes, short laughs only), and every action the words name must really happen on screen.
- Hidden friends (CEO, 2026-12-22): in kids episodes a friend may be covered by trees, bushes, grass or another friend; it is natural, not a fault. Only keep a talking face or the key object of the line visible.
- Goal (CEO, 2026-12-22): high QUALITY animation, not high resolution. Read `studio/quality-guide.md` before animation work, score every video with its table (90+ to submit, no item under 70%), and log the score there.
- Before the CEO sees any video or picture, someone who did not build it checks every prop, friend and set in frame with the "어색함 검사" list in `studio/quality-guide.md` (name it in 1 s, compare with the real thing, no stuck-on parts, real contact, motion in numbers). Old approved props are checked again before reuse.
- Production order (CEO approved, 2026-12-22, `studio/meetings/2026-12-22-pro-workflow.md`): storyboard -> animatic with the voice (CEO look 1) -> real-world notes -> blocking -> motion polish judged in fast grey video and numbers -> only then light, colour and the real render -> sound on the contacts -> two reviews by someone who did not build it (CEO look 2). Never render a finished picture before the motion has passed.
- Staging and motion (plan.json: scene composition, runs, hugs, acting faces, camera) are made on the newest Opus (CEO, 2026-12-24); characters, props, sets and effects stay on Fable. The reviewer is always someone who did not make it.
- Vice-president (CEO, 2026-12-22): everything except finished videos (plans, scripts, storyboards, animatics, test clips, characters, props, sets) is reviewed and decided by `.claude/agents/vice-president.md`, not the CEO. Only finished videos the vice-president passed go into the CEO's approval box. This replaces "CEO look 1" and older "CEO approves" steps for unfinished work. Still the CEO's own: final videos, uploads, money, new accounts/keys/skills, non-CC0 assets, changing the CEO's rules. Read `studio/ceo-taste.md` before any review and add every new CEO comment to it.
- Scores (CEO, 2026-12-22): 90 is only the lowest line to move on; the goal is solving the missing points. Every review lists each lost point as "what -n (cause -> fix)" adding up to 100 minus the score; `studio_gate.py` refuses a pass without it and keeps the rest in `studio/reviews/gap-ledger.md`, which is read first when new work starts.
- When Fable runs out (CEO, 2026-12-25): the Fable parts (characters, props, sets, effects) go on with the newest Opus instead of waiting, and go back to Fable as soon as it is available again. Same quality bar and the same reviews; note in the build report which of the two made it. While Fable is left, those parts stay on Fable.
