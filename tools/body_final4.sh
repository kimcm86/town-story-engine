#!/bin/bash
# The last build of the four friends on their own bodies with the hinged mouth, one run.
#   tools/body_final4.sh <work dir> [out dir = studio/reviews/img]     (BUILD="nubi moko" rebuilds only those)
# Builds into <work dir> (K3D_OUT; assets are not touched), then: coloured line-up with the resting face
# (front, three-quarter, side, back; tall frame), open-mouth and laugh faces, poses in the built colours
# (arms 60 / 90 / 110, sitting front / three-quarter / side), sheets final4-*, lip test, eye test, overlap.
set -u
T="$(cd "$(dirname "$0")" && pwd)"; W="$1"; O="${2:-$T/../studio/reviews/img}"; L="${LOCKS:-/tmp/claude-0/s/391583893702/scratchpad}"
N="nubi moko lolo tali"; mkdir -p "$W" "$O"
C=""; for n in ${BUILD:-$N}; do C="$C (K3D_BODY=1 K3D_HINGE=1 KIDS3D_EXTRA=kids_3d_toon K3D_OUT='$W' blender -b --python '$T/kids_3d.py' -- $n > '$W/b_$n.log' 2>&1) &"; done
flock "$L/asset_build.lock" bash -c "$C wait"
grep -h "half arm\|iris points\|Traceback\|hinge" -A4 "$W"/b_*.log > "$W/checks.txt"
I=""; for n in $N; do I="$I $W/$n:$n"; done
flock "$L/asset_blender.lock" bash -c "GREY_COLOUR=1 GREY_ROWS=arms60,arms90,arms110,sitfront,sittq,sitside blender -b --python '$T/body_types_render.py' -- '$W' '$W/p' $N > '$W/r_pose.log' 2>&1"
for f in happy happy_open joy_open; do
  flock "$L/asset_blender.lock" bash -c "COL_HT=7.4 COL_PPU=180 blender -b --python '$T/colour_lineup.py' -- '$W/c' $f $I > '$W/r_col_$f.log' 2>&1"
done
python3 "$T/body_final4_sheets.py" "$W" "$O" > "$W/sheets.log" 2>&1
for n in $N; do K3D_HINGE=1 JAW_WT="$T/.." PNAME=$n PNEW=1 AZ=90 SS=0.5,1,1.35,1.9 python3 "$T/jaw_proto.py" "$W/lip_$n.jpg" 2>&1 | grep "silhouette" | sed "s/^/$n /"; done > "$W/lip.txt"
python3 - "$W/lip.txt" <<'P' > "$W/lip_test.txt"
import sys, re
for l in open(sys.argv[1]):
    n, s = l.split()[0], re.search(r"s=([\d.]+)", l).group(1)
    low = max(float(v) for v in l.split("line:")[1].split("|")[0].split())
    up = float(l.split("upper lip")[1])
    print("%-5s opening %s: lower lip furthest %.2f, upper lip %.2f -> %s" % (n, s, low, up, "pass" if low <= up else "FAIL"))
P
python3 "$T/body_overlap.py" --clothed --vox 0.021 > "$W/overlap_clothed.txt" 2>&1
python3 "$T/eye_check.py" $N > "$W/eyes.txt" 2>&1
echo done
