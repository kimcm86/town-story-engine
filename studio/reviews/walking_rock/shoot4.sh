#!/bin/bash
# shoot4.sh stills <outdir> [res] [id,id..]      the film-4 Duru's stills (toon look)
# shoot4.sh walk <rock|awake|wiggle> <side|front> <outdir> [step]     grey frames, with the numbers (every frame is measured)
# shoot4.sh wake <side|front> <outdir>     lines 15 to 17 in grey      NOMEASURE=1 draws only, ROCK_ONLY=1 measures only      PICK=1,2,3 draws these frames in colour
# shoot4.sh ride <cover|shell> <side|back|front> <outdir>     Sori, Pado and the drum on his back
# KIDS_AVATARS = the folder that holds duru_rock. One Blender at a time (shared lock), nice 19. Files are overwritten by name.
S=/tmp/claude-0/s/391583893702/scratchpad; H=$(cd "$(dirname "$0")"; pwd)
export PYTHONDONTWRITEBYTECODE=1 KIDS_AVATARS="${KIDS_AVATARS:-$S/avatars_film4}"
if [ "$1" = stills ]; then
  O=$2/stills; mkdir -p "$O"; export ROCK_STILLS=1
  K=$(python3 "$H/duru4.py" stills "$O.json" | sed 's/^stills //'); [ -n "$K" ] || exit 1
  P=$(echo "$K" | tr , '\n' | { [ -n "$4" ] && grep -E "^($(echo "$4" | tr , '|'))=" || cat; } | cut -d= -f2 | paste -sd,)
  A="--res ${3:-480x400} --samples ${SAMPLES:-8} --blur 0 --dof -1 --quality preview --pick $P"
elif [ "$1" = wake ]; then
  O=$3/wake_$2; mkdir -p "$O"; python3 "$H/wake4.py" "$2" "$O.json" || exit 1
  N=$(python3 -c "import json;print(len(json.load(open('$O.json'))['frames']))")
  A="--res 540x400 --grey workbench --pick $(seq -s, 1 "$N")"
  [ -n "$PICK" ] && O=${O}_colour && mkdir -p "$O" && cp "$3/wake_$2.json" "$O.json" && A="--res 810x600 --samples ${SAMPLES:-8} --blur 0 --dof -1 --quality preview --pick $PICK"
elif [ "$1" = ride ]; then
  O=$4/ride_$2_$3; mkdir -p "$O"; python3 "$H/ride4.py" "$2" "$3" "$O.json" || exit 1
  N=$(python3 -c "import json;print(len(json.load(open('$O.json'))['frames']))")
  A="--res 540x400 --grey workbench --pick $(seq -s, 1 ${STEP:-1} "$N")"
  [ -n "$PICK" ] && O=${O}_colour && mkdir -p "$O" && cp "$4/ride_$2_$3.json" "$O.json" && A="--res 810x600 --samples ${SAMPLES:-8} --blur 0 --dof -1 --quality preview --pick $PICK"
else
  O=$4/$2_$3; mkdir -p "$O"; python3 "$H/duru4.py" walk "$2" "$3" "$O.json" || exit 1
  N=$(python3 -c "import json;print(len(json.load(open('$O.json'))['frames']))")
  A="--res 540x400 --grey workbench --pick $(seq -s, 1 ${5:-1} "$N")"
fi
(flock 9; while [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -lt 4 ]; do sleep 20; done
[ -n "$NOMEASURE" ] || export ROCK_MEASURE="$O.m.json"
nice -n 19 blender -b --python "$H/hook4.py" -- "$O.json" "$O" $A > "$O.log" 2>&1) 9>>$S/asset_blender.lock
grep "Error\|Traceback" -A8 "$O.log" | grep -v EGL | head -20; grep "\[duru4\]" "$O.log"; ls "$O" | wc -l
