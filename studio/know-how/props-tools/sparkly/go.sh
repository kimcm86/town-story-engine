#!/bin/bash
# OUT=<scratch dir> LOCK=<lock file> go.sh <group> <res> <samples> [frames]   (run from the repo root; PYR=<this dir>/meas.py also measures soles and bag)
: "${OUT:?}" "${LOCK:?}"
export SPARK=$1 KIDS_AVATARS=$PWD/assets/avatars_film6; O=$OUT/$1; mkdir -p $O/frames
python3 - $O <<'P'
import sys,os
B="bounce"; sys.path[:0]=[os.path.abspath(p) for p in ("bounce/core","bounce/moves","bounce/scenes")]
import anim,sparkly_layout as L
d=L.build().bake(24); anim.save(d,sys.argv[1]+"/bake.json")
open(sys.argv[1]+"/pick","w").write(",".join(str(L.frame_of(i)) for i in range(len(L.LIST))))
P
[ $? = 0 ] || exit 1
P=${4:-$(cat $O/pick)}
time flock $LOCK timeout 290 nice -n 10 blender -b --python-exit-code 3 --python ${PYR:-bounce/render/blender_render.py} -- $O/bake.json $O/frames --res $2 --samples $3 --blur 0 --dof -1 --quality preview --pick $P > $O/log.txt 2>&1
grep -n "Error\|SPARKLY\|Traceback\|RENDERED" -A3 $O/log.txt | head -20; ls $O/frames | head -3
