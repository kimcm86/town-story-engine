# Handoff to a new session (2026-12-21)

This was written by the previous Claude session. The old session was bound to the user's GPU PC, which made
approval-box buttons unable to wake it. A fresh session (no PC attached) fixes that. Read CLAUDE.md, STUDIO.md and
studio/archive/lessons.md first, then this file.

## First job in the new session: approval box wakes the session

- Goal: when the CEO (the user) presses 승인/수정요청 in the approval box, this session wakes and acts without the
  user typing in chat.
- Approval box artifact: slug `a8f2fd36-deb4-4055-95b9-a2e0503006dc`
  (https://claude.ai/artifact/Ms2fhJJFJXDwzbAhbkEZ4w), collection `items`.
  - Item fields: kind, title, from, summary, pics[{cap,src:"img/.."}], sections[{head,points}], gm, status
    ("wait" new / "approved" / "revise"), order, submitted, note, followup, decidedAt.
  - Pictures: upload with publish_files, `as` = "img/<name>.jpg".
- Try the claude-artifacts `watch` tool on that slug (or `watch_url` + the artifact service's subscribe).
  - Do NOT attach the user's computer in this session. Attaching binds the session and breaks webhooks.
- After a decision:
  1. db_get the item.
  2. Act on the decision.
  3. db_write update with ifVersion, setting `followup` to what was done.
- Office artifact: slug `1e4d473c-2c24-431a-8674-202725b69817` (local copy studio/office.html).

## Work in progress

1. **mellow_race (kids, 44 s): CEO approved the preview.**
   - The ceo gate is passed. The 1080 final render was started and then stopped for the move.
   - Next steps:
     1. Run `python make_video.py final --fast mellow_race` (CPU only, takes hours).
     2. Review the result twice, as CLAUDE.md says.
     3. Put the final in the approval box.
     4. Give the user the file path, plus a title, description and tags.
   - Box item: `items/mellow_race-preview`.
2. **umbrella prop (big shared umbrella): loop 2, fix at asset_build.**
   - The Opus re-review gave 78 and failed it. See studio/reviews/asset-review-umbrella.md and
     studio/meetings/2026-12-22-umbrella-asset_review-loop2.md.
   - The prop agent was stopped mid-fix. Some fixes may be partly done in propinfo.py, proplib.py, proptest.py
     and tools/asset_check.py.
   - Must-fix items:
     - (a) Put the under-umbrella spots in propinfo (`under_spots`) and pull the front spot inward, so the
       whole head is under the canopy. proptest must read the spots from propinfo. Re-shoot the share
       pictures.
     - (b) asset_check `big_hand`: add a hard size cap (about 6.5) and allow it only for props on an approved
       list. Show that a 30-wide test prop still fails.
     - (c) Put `umbrella_down` back to its earlier size, or mark it "미검수·사용 금지" in catalog.md.
   - After the fixes, the gates run again: asset_check → Opus review → copyright → legal → gm_test → box.
   - Build work uses the Fable model; review uses Opus.
3. Approved today and finished:
   - kids_snow_hill set
   - fx_snow and fx_rain effects
   - stepping_stones prop
4. Engine bug to check: kids3d actors hidden with `show(t, False)` may leave eye/snout parts visible
   (the prop team suspects this).

## User rules (short)

- Talk to the user in Korean, plain words. The videos themselves are in English.
- No automatic uploads: give the file only.
- Review every video twice.
- Put every finished video in the approval box.
- Kids episodes are 40 s or longer. A new episode script needs CEO approval before production.
- Character work uses Fable; character review uses Opus.
- Ask before using a new Claude skill. deep-research and Workflow are not approved.
- Outside assets: CC0 only, logged in studio/assets/licenses.md, and only after the copyright team clears them.
- Git:
  - Branch `claude/edge-tts-proxy` on the fork `kimcm86/town-story-engine`.
  - `bounce/clips/` and `.claude/settings.json` are gitignored; add them with `git add -f`.

## 대표님께 보내는 파일의 자동 잠금 (2026-12-23, 대표님 허락 "켜라")
- 부대표의 `CEO-OK <지문>` 줄이 없는 파일은 `SendUserFile`과 결재함 그림·영상 올리기가 막힌다 (`tools/ceo_gate.py hook`). 순서는 `studio/reviews/gap-ledger.md`.
- **함정:** 세션이 `/home/user`에서 시작되면 저장소의 `.claude/settings.json`은 읽히지 않는다. 새 컴퓨터에서는 `/root/.claude/settings.json`이 없으면 `tools/setup/ceo-lock-settings.json`을 거기에 복사하고(있으면 hooks만 합치고), 표시 없는 작은 파일을 보내 봐서 "CEO GATE STOP"이 나오는지 꼭 확인한다.
- 끄고 켜는 것은 대표님만 정한다: 오피스 맨 위의 스위치. 누르면 오피스 db `control/request` {on,id,at}가 바뀌고 이 대화가 깨어난다.
  총괄이 할 일: `control/request`를 직접 읽고 → `studio/ceo-lock.json`에 {on, requestId: 그 id, at} → `ceo_gate.py hook`으로 확인 → `control/state`에 같은 값을 쓰고(ifVersion) → 커밋. 총괄은 `control/request`를 절대 쓰지 않는다. 파일이 없거나 깨지면 켜진 것으로 친다.
