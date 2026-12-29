#!/bin/bash
# shoot_motion.sh <cam: side|front> <outdir> [step]: grey (Workbench) frames of motion.py, one Blender at a time
S=/tmp/claude-0/s/391583893702/scratchpad; H=$(cd "$(dirname "$0")"; pwd); C="${1:?cam}"; O="${2:?outdir}"; mkdir -p "$O/m$C"
export PYTHONDONTWRITEBYTECODE=1 ROCK_STILLS=1
python3 "$H/motion.py" "$O/m$C.json" "$C" || exit 1
K=$(python3 -c "print(','.join(str(i) for i in range(1,133,${3:-1})))")
(flock 9; while [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -lt 4 ]; do sleep 20; done
ROCK_FEET="$O/m$C.feet.json" nice -n 19 blender -b --python "$H/hook.py" -- "$O/m$C.json" "$O/m$C" --res 540x540 --grey workbench --pick "$K" > "$O/m$C.log" 2>&1) 9>>$S/asset_blender.lock
grep "Error\|Traceback" -A6 "$O/m$C.log" | grep -v EGL | head -20; grep "\[feet\]" "$O/m$C.log"; ls "$O/m$C" | wc -l
