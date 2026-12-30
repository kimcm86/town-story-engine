# rend.sh "<out>:<avatars dir>:<friend>:<frames>[:shape]" ...   [RES=720x720 SAMPLES=24]
S=/tmp/claude-0/s/391583893702/scratchpad; W=$S/bomi_work; export PYTHONDONTWRITEBYTECODE=1; cd $S/bomi_wt
for x in "$@"; do IFS=: read o av fr frames shape <<< "$x"
  rm -rf $W/r_$o
  FRIEND=$fr KIDS_SHAPE=$shape KIDS_AVATARS=$av LOOK=toon3d python3 bounce/run.py bounce/scenes/bomi_trunk.py --sheet-only --out $W/r_$o --frames $frames --res ${RES:-720x720} --samples ${SAMPLES:-24} --quality final > $W/render_$o.log 2>&1
  tail -1 $W/render_$o.log
done; echo done
