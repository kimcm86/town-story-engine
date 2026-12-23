#!/bin/bash
# before + after film frames and the picture checks in ONE hold of the shared Blender lock
P=/tmp/claude-0/s/391583893702/scratchpad/pf_exam
export ASSET_TMP=$P/ac/x
export KIDS_AVATARS=/tmp/claude-0/s/391583893702/scratchpad/avatars_new
(
flock 9
cd $P
for t in B A; do
  R=../exam_wt; [ $t = B ] && R=../exam_before
  for j in $(cat jobs_$t.txt); do
    mkdir -p r_$j; rm -f r_$j/*.png
    blender -b --python $R/bounce/render/blender_render.py -- bk/$j.json r_$j --res 405x720 --samples 8 --blur 0 --dof -1 --quality preview > $j.log 2>&1
    echo done $j $(ls r_$j | wc -l) tb=$(grep -c Traceback $j.log)
  done
done
cd ../exam_wt
for a in "prop finish_ribbon_long --set kids_track" "prop puddle_kids --set kids_track" "set kids_track"; do python3 tools/asset_check.py $a --render 2>&1 | tail -1; done
echo ALLDONE
) 9>>/tmp/claude-0/s/391583893702/scratchpad/asset_blender.lock
