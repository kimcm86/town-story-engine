#!/bin/bash
# run.sh job...  : the jobs in ONE lock hold (the queue is long and not first-come: fewer, slightly longer holds)
cd /tmp/claude-0/s/391583893702/scratchpad/pf
(
flock 9
for j in "$@"; do
  mkdir -p r_$j; rm -f r_$j/*.png
  blender -b --python ../fix_wt/bounce/render/blender_render.py -- bk/$j.json r_$j --res 480x480 --samples 8 --blur 0 --dof -1 --quality preview > $j.log 2>&1
  echo done $j $(ls r_$j | wc -l) tb=$(grep -c Traceback $j.log)
done
) 9>>../asset_blender.lock
