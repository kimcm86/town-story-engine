#!/bin/bash
# run.sh job...: small stills, one Blender at a time (shared lock), low priority, only with 4 GB free
P=/tmp/claude-0/s/391583893702/scratchpad/hl
export KIDS_AVATARS=${AV:-/tmp/claude-0/s/391583893702/scratchpad/avatars_film1b}
(
flock 9
cd $P
for j in "$@"; do
  while [ $(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo) -lt 4 ]; do sleep 30; done
  mkdir -p r_$j; rm -f r_$j/*.png
  nice -n 15 blender -b --python ../hills_wt/bounce/render/blender_render.py -- bk/$j.json r_$j --res ${RES:-405x720} --samples 8 --blur 0 --dof -1 --quality preview > $j.log 2>&1
  echo done $j $(ls r_$j | wc -l) tb=$(grep -c Traceback $j.log)
done
if [ -n "$CHECK" ]; then
  export ASSET_TMP=$P/ac/x; mkdir -p $ASSET_TMP; cd ../hills_wt
  echo "$CHECK" | tr ';' '\n' | while read a; do nice -n 15 python3 tools/asset_check.py $a --render < /dev/null 2>&1 | tail -1; done
fi
echo ALLDONE
) 9>>/tmp/claude-0/s/391583893702/scratchpad/asset_blender.lock
