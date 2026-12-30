#!/bin/bash
# stills.sh <bakes folder (fingerprint.py bake)> <test bakes folder> <out> [names ...]: the list stills.txt at final quality, each line its own turn of the shared lock
W=$(cd "$(dirname "$0")/../../.."; pwd); S=${STUDIO_SCRATCH:-/tmp/claude-0/s/391583893702/scratchpad}; B=$1 T=$2 O=$3; shift 3
export KIDS_AVATARS="${KIDS_AVATARS:-$W/assets/avatars_film5}" PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2; cd "$W"
grep -v '^#' studio/reviews/little_cloud/stills.txt | while read n b p; do
[ $# -gt 0 ] && ! [[ " $* " == *" $n "* ]] && continue
f=$B/$b.json; [ -f "$f" ] || f=$T/$b.json; mkdir -p "$O/$n"
flock "$S/asset_blender.lock" bash -c "date +%s > '$O/$n/t0'; nice -n 10 timeout 295 blender -b --python bounce/render/blender_render.py -- '$f' '$O/$n' --res 720x1280 --samples 16 --blur 0 --dof 0 --pick $p" > "$O/$n/log" 2>&1 < /dev/null
echo "$n $(($(date +%s) - $(cat "$O/$n/t0"))) s $(ls "$O/$n" | grep -c png) pictures $(grep -m1 '^Traceback\|^[A-Za-z]*Error' "$O/$n/log")"; done
