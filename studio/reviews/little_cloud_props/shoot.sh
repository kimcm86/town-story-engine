#!/bin/bash
# shoot.sh <outdir> [picks, like 1,5,9] [res]: bake of tiles.py + stills, one Blender at a time (shared lock), low priority
# TILES=faces shoot.sh <outdir>: the face sheet (faces.py)
# CLIPS=1 shoot.sh <outdir>: the four short grey clips of clips.py (cover.mp4, hat.mp4, beard.mp4, rain.mp4)
S=/tmp/claude-0/s/391583893702/scratchpad; export LC_DIR=$(cd "$(dirname "$0")"; pwd) PYTHONDONTWRITEBYTECODE=1
export KIDS_AVATARS="${KIDS_AVATARS:-$S/lc/av}"; O="${1:?outdir}"; mkdir -p "$O"
if [ -n "$CLIPS" ]; then
  R=$(python3 "$LC_DIR/clips.py" "$O/bake.json") || exit 1; echo "$R"; OPT="--grey ${GREY:-1} --res ${3:-360x640}"
else
  N=$(python3 "$LC_DIR/${TILES:-tiles}.py" "$O/bake.json" | sed 's/ stills.*//') || exit 1
  OPT="--res ${3:-405x720} --samples 8 --blur 0 --dof -1 --quality preview --pick ${2:-$(seq -s, 1 $N)}"
fi
(flock 9; while [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -lt 4 ]; do sleep 20; done
nice -n 19 blender -b --python "$LC_DIR/hook.py" -- "$O/bake.json" "$O" $OPT > "$O/log.txt" 2>&1) 9>>$S/asset_blender.lock
grep "Error\|Traceback" -A8 "$O/log.txt" | grep -v EGL | head -20; grep "\[lc\]" "$O/log.txt"; ls "$O"/*.png 2>/dev/null | wc -l
if [ -n "$CLIPS" ]; then
  for c in $(echo "$R" | sed 's/.*pictures: //; s/, /\n/g' | tr ' ' ':'); do n=${c%%:*}; r=${c##*:}; a=${r%-*}; b=${r#*-}
    ffmpeg -loglevel error -y -framerate 24 -start_number $a -i "$O/%04d.png" -frames:v $((b-a+1)) -pix_fmt yuv420p "$O/$n.mp4"; done; ls "$O"/*.mp4
fi
echo ALLDONE
