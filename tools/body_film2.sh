#!/bin/bash
# Film 2 friends (tavi, pipo, miso) on their own bodies with the hinged mouth, one run, one Blender at a time.
#   tools/body_film2.sh <out dir for the models> <work dir> [picture dir = studio/reviews/img]
#   BUILD="tavi" rebuilds only those; BUILD=none only the pictures and tests.
# Models go to <out dir>/<name>/ (assets are not touched). Then: colour pictures (resting face; heads enlarged with
# the mouth shut and open), poses (sitting, arms 60 / 90 / 120, both arms forward-up, head up / down), one sheet per
# friend film2-<name>.jpg, the line-up in the snow in look B beside mellow film2-lineup-snow.jpg, lip, eye, overlap tests.
set -u
T="$(cd "$(dirname "$0")" && pwd)"; A="$1"; W="$2"; O="${3:-$T/../studio/reviews/img}"; L="${LOCKS:-/tmp/claude-0/s/391583893702/scratchpad}"
N="tavi pipo miso"; mkdir -p "$A" "$W" "$O"; B="flock $L/asset_build.lock nice -n 10"
if [ "${BUILD:-}" != none ]; then for n in ${BUILD:-$N}; do
  K3D_BODY=1 K3D_HINGE=1 KIDS3D_EXTRA=kids_3d_toon K3D_OUT="$A" $B blender -b --python "$T/kids_3d.py" -- $n > "$W/b_$n.log" 2>&1
done; fi
grep -h "half arm\|iris points\|left out\|Traceback" -A3 "$W"/b_*.log > "$W/checks.txt"
I=""; for n in $N; do I="$I $A/$n:$n"; done
GREY_SP=3.8 GREY_HT=6.2 GREY_PPU=100 GREY_COLOUR=1 GREY_ROWS=arms60,arms90,arms120,raisetq,sitfront,sittq,sitside,upside,downside,downtq \
  $B blender -b --python "$T/body_types_render.py" -- "$A" "$W/p" $N > "$W/r_pose.log" 2>&1
COL_SP=3.8 COL_HT=6.2 COL_PPU=100 $B blender -b --python "$T/colour_lineup.py" -- "$W/c" happy $I > "$W/r_col.log" 2>&1
for f in happy joy_open; do
  COL_SP=3.8 COL_HT=6.2 COL_PPU=230 $B blender -b --python "$T/colour_lineup.py" -- "$W/h" $f $I > "$W/r_head_$f.log" 2>&1
done
mkdir -p "$W/av"; for n in $N; do ln -sfn "$A/$n" "$W/av/$n"; done; ln -sfn "$T/../assets/avatars_film1/mellow" "$W/av/mellow"
(cd "$T/.." && KIDS_AVATARS="$W/av" LOOK=toon3d $B python3 bounce/run.py bounce/scenes/film2_lineup.py --sheet-only --frames 25-26 \
   --res 960x540 --samples 12 --out "$W/lineup" > "$W/r_lineup.log" 2>&1)
python3 "$T/body_film2_sheets.py" "$W" "$O" > "$W/sheets.log" 2>&1
for n in $N; do K3D_HINGE=1 JAW_WT="$T/.." PNAME=$n PNEW=1 AZ=90 SS=0.5,1,1.35,1.9 nice -n 10 python3 "$T/jaw_proto.py" "$W/lip_$n.jpg" 2>&1 | grep "silhouette" | sed "s/^/$n /"; done > "$W/lip.txt"
python3 - "$W/lip.txt" <<'P' > "$W/lip_test.txt"
import sys, re
for l in open(sys.argv[1]):
    n, s = l.split()[0], re.search(r"s=([\d.]+)", l).group(1)
    low = max(float(v) for v in l.split("line:")[1].split("|")[0].split())
    up = float(l.split("upper lip")[1])
    print("%-5s opening %s: lower lip furthest %.2f, upper lip %.2f -> %s" % (n, s, low, up, "pass" if low <= up else "FAIL"))
P
nice -n 10 python3 "$T/eye_check.py" $N > "$W/eyes.txt" 2>&1
nice -n 10 python3 "$T/body_overlap.py" --clothed --vox 0.03 $N > "$W/overlap_clothed.txt" 2>&1
echo done
