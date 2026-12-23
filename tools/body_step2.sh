#!/bin/bash
# Body types step 2, the proof run: the five friends CLOTHED on their own bodies at full quality, one run.
#   tools/body_step2.sh <work dir> [out dir = studio/reviews/img]
# Builds into <work dir> (K3D_OUT; assets/avatars_classic is not touched), then: coloured line-up (front,
# three-quarter, side, back, closed smile), pose strips in the built colours (arms 60, 90, raised, sitting),
# enlarged faces, phone-size picture, clothed overlap table.
set -u
T="$(cd "$(dirname "$0")" && pwd)"; W="$1"; O="${2:-$T/../studio/reviews/img}"; L="${LOCKS:-/tmp/claude-0/s/391583893702/scratchpad}"
N="nubi moko lolo tali mellow"; mkdir -p "$W" "$O"
C=""; for n in ${BUILD:-$N}; do C="$C (K3D_BODY=1 KIDS3D_EXTRA=kids_3d_toon K3D_OUT='$W' blender -b --python '$T/kids_3d.py' -- $n > '$W/b_$n.log' 2>&1) &"; done
flock "$L/asset_build.lock" bash -c "$C wait"
grep -h "half arm\|iris points\|Traceback" -A4 "$W"/b_*.log > "$W/checks.txt"
I=""; for n in $N; do I="$I $W/$n:$n"; done
flock "$L/asset_blender.lock" bash -c "GREY_COLOUR=1 GREY_ROWS=arms60,arms,raise,raisetq,sittq,sitside blender -b --python '$T/body_types_render.py' -- '$W' '$W/p' $N > '$W/r_pose.log' 2>&1"
flock "$L/asset_blender.lock" bash -c "blender -b --python '$T/colour_lineup.py' -- '$W/c' proud $I > '$W/r_col.log' 2>&1"
python3 "$T/body_step2_sheets.py" "$W" "$O" > "$W/sheets.log" 2>&1
python3 "$T/body_overlap.py" --clothed --vox 0.021 > "$W/overlap_clothed.txt" 2>&1
python3 "$T/eye_check.py" > "$W/eyes.txt" 2>&1
echo done
