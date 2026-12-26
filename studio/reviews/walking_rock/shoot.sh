#!/bin/bash
# shoot.sh <group> <outdir> [res] [tiles, like 8-10]: bake + stills of tiles.py, one Blender at a time (shared lock), low priority.
# Old pictures are overwritten by name (nothing is deleted).
S=/tmp/claude-0/s/391583893702/scratchpad; H=$(cd "$(dirname "$0")"; pwd); G="${1:?group}"; O="${2:?outdir}"
mkdir -p "$O/$G"; export PYTHONDONTWRITEBYTECODE=1 ROCK_STILLS=1
K=$(python3 "$H/tiles.py" "$G" "$O/$G.json" | sed 's/.*pick //')
[ -n "$K" ] || exit 1
[ -n "$4" ] && K=$(echo "$K" | cut -d, -f"$4")
(flock 9; while [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -lt 4 ]; do sleep 20; done
ROCK_MEASURE="$O/$G.m.json" nice -n 19 blender -b --python "$H/hook.py" -- "$O/$G.json" "$O/$G" --res "${3:-405x720}" --samples ${SAMPLES:-8} --blur 0 --dof -1 --quality preview --pick "$K" > "$O/$G.log" 2>&1) 9>>$S/asset_blender.lock
grep "Error\|Traceback" -A6 "$O/$G.log" | grep -v EGL | head -20; grep "\[rock\]\|\[hand\]" "$O/$G.log"; ls "$O/$G" | wc -l
