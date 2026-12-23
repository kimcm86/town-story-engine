#!/bin/bash
P=/tmp/claude-0/s/391583893702/scratchpad/pf
export ASSET_TMP=$P/ac/x
(
flock 9
cd $P
for j in g1; do
  mkdir -p r_$j; rm -f r_$j/*.png
  blender -b --python ../fix_wt/bounce/render/blender_render.py -- bk/$j.json r_$j --res 480x480 --samples 8 --blur 0 --dof -1 --quality preview > $j.log 2>&1
  echo done $j $(ls r_$j | wc -l) tb=$(grep -c Traceback $j.log)
done
cd ../fix_wt
for a in "prop finish_gate_track --set kids_track" "prop swing_set_kids_v --set kids_track" "prop finish_ribbon_low --set kids_meadow"; do python3 tools/asset_check.py $a --render 2>&1 | tail -1; done
) 9>>/tmp/claude-0/s/391583893702/scratchpad/asset_blender.lock
