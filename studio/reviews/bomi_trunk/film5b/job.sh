# job.sh <name> <build script or -> <seconds in the lock> then lines "avatars|views|borders|gaze|res" on stdin: ONE lock turn
S=/tmp/claude-0/s/391583893702/scratchpad; W=$S/f5b; cd $W; N=$1; mapfile -t R
export PYTHONDONTWRITEBYTECODE=1 BLENDER=$W/bin2/blender KIDS_SHAPE= LOOK=toon3d
[ $(df --output=avail -m /tmp | tail -1) -lt 2450 ] && { echo DISK LOW; exit 1; }
exec 9>>$S/asset_blender.lock; t0=$(date +%s); flock 9; t1=$(date +%s); export F5_END=$((t1+$3))
[ "$2" != - ] && bash $2 9>&- 2>&1 | grep -v "^Blender\|^$\|^Read\|^Info\|^Saved\|^Fra" ; echo "built $(( $(date +%s)-t1 ))s"
k=0; for l in "${R[@]}"; do IFS='|' read av vw bo gz res env <<< "$l"; k=$((k+1)); rm -rf r_$N$k
  n=$(echo $vw | wc -w); b=$(echo $bo | tr ' ' ';')
  ( cd $S/bomi_wt; env $env KIDS_AVATARS=$W/$av F5_VIEWS="$vw" F5_BORDER="$b" F5_GAZE="$gz" python3 bounce/run.py $W/multi.py --sheet-only --out $W/r_$N$k --frames 1-$n --res ${res:-720x720} --samples ${SAMPLES:-20} --quality final > $W/render_$N$k.log 2>&1 9>&- )
  echo "$N$k $(ls r_$N$k/frames | wc -l)/$n pictures, $(( $(date +%s)-t1 ))s"; done
flock -u 9; echo "waited $((t1-t0))s held $(( $(date +%s)-t1 ))s"; df -h /tmp | tail -1
