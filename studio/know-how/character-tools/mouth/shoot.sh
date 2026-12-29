#!/bin/bash
# shoot.sh <tag> <avatars dir> <line from 1> <seconds> <who> [res]: every forced mouth of mouths.py on that frame -> $M/<tag>/
S=/tmp/claude-0/s/391583893702/scratchpad; M=$S/mouth; export RW=$S/rock_wt PYTHONDONTWRITEBYTECODE=1
T=$1; export KIDS_AVATARS=$2; LN=$3; SEC=$4; WHO=$5; O=$M/$T; mkdir -p $O
[ -n "$BAKE" ] && cp "$BAKE" $O/bake.json || { cd $RW && SEG=$((LN-1)) python3 - "$O/bake.json" <<'PY' || exit 1
import json, os, sys
W = os.environ["RW"]
sys.path[:0] = [os.path.join(W, "bounce", p) for p in ("core", "moves", "camera", "tools")] + [W]
import plan_story
FPS, SEG, frames_of, build = plan_story.load(os.path.join(W, "bounce", "clips", "walking_rock"))
json.dump(build(int(os.environ["SEG"])).bake(FPS), open(sys.argv[1], "w"), default=float)
PY
}
export MOUTHS="$(python3 $M/mouths.py $WHO $ONLY)" FRAME=$(python3 -c "print(int(round($SEC*24))+1)")
(flock 9; while [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -lt 4 ]; do sleep 20; done
nice -n 19 blender -b --python $M/mhook.py -- $O/bake.json $O --res ${6:-540x960} --samples ${SAMPLES:-12} --quality ${QUAL:-preview} $EXTRA > $O/log.txt 2>&1) 9>>$S/asset_blender.lock
grep "Error\|Traceback" -A8 $O/log.txt | grep -v EGL | head -20; ls $O | wc -l; echo ALLDONE $T
