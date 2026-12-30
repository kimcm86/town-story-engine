#!/bin/bash
# still.sh grey|colour|final <out folder> <shot:frame,frame> ...      frames count from 0 in the shot; pictures land in <out>/<shot>/<frame + 1>.png
# grey 270x480 (about 0.7 s a frame), colour 540x960 / 16 samples, final 720x1280 / 24 samples. One turn of the shared lock for the whole call.
# KIDS_AVATARS = folder with the models (default: the grey film's set)
W=$(cd "$(dirname "$0")/../../.."; pwd); S=${STUDIO_SCRATCH:-/tmp/claude-0/s/391583893702/scratchpad}
export W KIDS_AVATARS="${KIDS_AVATARS:-$S/gm5}" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
K=$1; O=$2; shift 2
case $K in grey) export KIDS_FG=0; A="--res 270x480 --samples 1 --blur 0 --dof -1 --grey workbench";; colour) A="--res 540x960 --samples 16 --blur 0";; final) A="--res 720x1280 --samples 24 --blur 0";; *) exit 1;; esac
for v in "$@"; do mkdir -p "$O/${v%:*}"; done
nice -n 19 python3 - "$O" "$@" <<'P' || exit 1
import json, os, sys
B = os.path.join(os.environ["W"], "bounce")
sys.path[:0] = [os.path.join(B, p) for p in ("core", "moves", "camera", "tools", "scenes", "render")] + [os.environ["W"]]
import plan_story
P = plan_story.Plan(os.path.join(B, "clips", "little_cloud"))
for v in sys.argv[2:]:
    n = v.split(":")[0]
    json.dump(plan_story.build_beat(P, int(n) - 1).bake(24), open(os.path.join(sys.argv[1], n, "bake.json"), "w"))
P
(flock 9
for v in "$@"; do d="$O/${v%:*}"; p=$(python3 -c "print(','.join(str(int(x) + 1) for x in '${v#*:}'.split(',')))"); t=$(date +%s)
nice -n 19 timeout 290 blender -b --python "$W/bounce/render/blender_render.py" -- "$d/bake.json" "$d" $A --pick $p > "$d/log" 2>&1 || echo "shot ${v%:*} FAILED"
grep "^Traceback\|Error:" "$d/log" | grep -v EGL; echo "shot ${v%:*}: $(($(date +%s) - t)) s"; done) 9>>"$S/asset_blender.lock"
