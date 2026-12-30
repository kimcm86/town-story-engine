# set.sh <out> <avatars> <friend> [env]: the nine sheet pictures of one model (480 px), 290 s a turn until all are there
S=/tmp/claude-0/s/391583893702/scratchpad; W=$S/f5b; cd $W; export PYTHONDONTWRITEBYTECODE=1 BLENDER=$W/bin2/blender KIDS_SHAPE= LOOK=toon3d
V=$(for x in happy/0 happy/-42 blink50/0 sleep/0 surprise/0 joy_open/-42 joy/0 happy/0 happy/0; do echo -n "$3/$x "; done)
case $3 in bomi) B=0.06,0.94,0.24,0.93;; tali) B=0.2,0.8,0.2,0.97;; *) B=0.2,0.8,0.22,0.9;; esac
for t in 1 2 3 4; do
  k=1; while [ -s r_$1/frames/$(printf %04d $k).png ]; do k=$((k+1)); done; [ $k -gt 9 ] && break
  [ $(df --output=avail -m /tmp | tail -1) -lt 2450 ] && { echo DISK LOW; exit 1; }
  exec 9>>$S/asset_blender.lock; flock 9; t1=$(date +%s)
  ( cd $S/bomi_wt; env $4 F5_END=$((t1+250)) KIDS_AVATARS=$W/$2 F5_VIEWS="$V" F5_BORDER="$B" F5_GAZE="8:-30,0;9:30,0" python3 bounce/run.py $W/multi.py --sheet-only --out $W/r_$1 --frames $k-9 --res 480x480 --samples 16 --quality final > $W/render_$1.log 2>&1 9>&- )
  flock -u 9; echo "$1 from $k: held $(( $(date +%s)-t1 ))s, $(ls r_$1/frames | wc -l)/9 $(date +%H:%M)"
done
