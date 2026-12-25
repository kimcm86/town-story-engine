#!/bin/bash
# runpick.sh "job picks" ...: chosen stills only, one Blender at a time (shared lock), nice 19, 4 GB free first
P=/tmp/claude-0/s/391583893702/scratchpad/hl
export KIDS_AVATARS=/tmp/claude-0/s/391583893702/scratchpad/avatars_film1b
(
flock 9
cd $P
for jp in "$@"; do
  set -- $jp; j=$1; pk=$2
  while [ $(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo) -lt 4 ]; do sleep 30; done
  mkdir -p r_$j; rm -f r_$j/*.png
  nice -n 19 blender -b --python ../hills_wt/bounce/render/blender_render.py -- bk/$j.json r_$j --res 405x720 --samples 8 --blur 0 --dof -1 --quality preview --pick $pk > $j.log 2>&1
  echo done $j $(ls r_$j | wc -l) tb=$(grep -c Traceback $j.log)
done
echo ALLDONE
) 9>>/tmp/claude-0/s/391583893702/scratchpad/asset_blender.lock
