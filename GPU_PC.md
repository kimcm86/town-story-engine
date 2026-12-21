# Rendering on the GPU PC (handoff from the cloud session, 2026-12-21)

The cloud session could not attach to this PC, so a Claude Code session started **on this PC** takes over rendering.
Talk to the user in Korean. Read CLAUDE.md, STUDIO.md and studio/archive/lessons.md first.

1. Get the code (in the TSTORY folder):
   `git clone -b claude/edge-tts-proxy https://github.com/kimcm86/town-story-engine.git` (or `git pull` if it is there).
2. `python setup_check.py --fix` (installs Blender, ffmpeg, Python packages). Keys go in `keys.env` only.
3. Videos use EEVEE (`bounce/render/blender_render.py`), which uses the graphics card by itself on a normal desktop.
   No settings needed. Check speed with `python make_video.py demo`.
4. Work in the queue (the cloud session keeps writing, reviewing and the approval box):
   - `mellow_race`: `python make_video.py preview mellow_race`, then after CEO approval `final mellow_race`.
   - Review every video twice (CLAUDE.md), then commit `bounce/clips/<name>/` with `git add -f` and push to
     `claude/edge-tts-proxy` so the cloud session can put it in the approval box.
5. No uploads to YouTube. Deliver the file only.
