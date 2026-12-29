#!/bin/bash
# shoot.sh <outdir> [picks, like 1,5,9] [res]: bake of tiles.py + stills, one Blender at a time (shared lock), low priority
S=/tmp/claude-0/s/391583893702/scratchpad; export LC_DIR=$(cd "$(dirname "$0")"; pwd) PYTHONDONTWRITEBYTECODE=1
export KIDS_AVATARS="${KIDS_AVATARS:-$S/lc/av}"; O="${1:?outdir}"; mkdir -p "$O"
N=$(python3 "$LC_DIR/tiles.py" "$O/bake.json" | sed 's/ stills.*//') || exit 1
K="${2:-$(seq -s, 1 $N)}"
(flock 9; while [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -lt 4 ]; do sleep 20; done
nice -n 19 blender -b --python "$LC_DIR/hook.py" -- "$O/bake.json" "$O" --res "${3:-405x720}" --samples 8 --blur 0 --dof -1 --quality preview --pick "$K" > "$O/log.txt" 2>&1) 9>>$S/asset_blender.lock
grep "Error\|Traceback" -A8 "$O/log.txt" | grep -v EGL | head -20; grep "\[lc\]" "$O/log.txt"; ls "$O"/*.png 2>/dev/null | wc -l; echo ALLDONE
