#!/bin/bash
# measure4.sh <beat, from 0> [clip] [outdir]     film 4: cutting and contact in every frame of one beat, straight from the plan (nothing is drawn)
# prints the [duru4] summary and writes <outdir>/bNN.m.json. One Blender at a time: BLENDER_LOCK=<file> (flock), nice 19.
W=$(cd "$(dirname "$0")/../../.." && pwd); C=${2:-walking_rock}; O=${3:-${TMPDIR:-/tmp}/rock_measure}; N=$(printf %02d "$1"); mkdir -p "$O"; cd "$W" || exit 1
export PYTHONDONTWRITEBYTECODE=1 KIDS_AVATARS="${KIDS_AVATARS:-$W/assets/avatars_film4}"
python3 - "$1" "$C" "$O/b$N.json" <<'P' || exit 1
import json, sys
sys.path[:0] = ["bounce/core", "bounce/moves", "bounce/camera", "bounce/tools"]
import plan_story
S = plan_story.load("bounce/clips/" + sys.argv[2])[3](int(sys.argv[1]))
json.dump(S.bake(24), open(sys.argv[3], "w"))
P
B=$(python3 -c "import sys;sys.path.insert(0,'bounce/tools');import grey_video as g;print(' '.join(g._blender()))")
(flock 9; ROCK_ONLY=1 ROCK_MEASURE="$O/b$N.m.json" nice -n 19 $B -b --python studio/reviews/walking_rock/hook4.py -- "$O/b$N.json" "$O" --res 360x640 --grey workbench > "$O/b$N.log" 2>&1) 9>>"${BLENDER_LOCK:-$O/lock}"
grep "Error\|Traceback" -A8 "$O/b$N.log" | grep -v EGL | head -20; grep "\[duru4\]" "$O/b$N.log"; rm -f "$O/b$N.json"
