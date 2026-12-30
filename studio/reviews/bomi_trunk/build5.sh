# build5.sh <out dir> <names...>   current build files, hinged mouths, own bodies, the soft lower rim for bomi and tali
S=/tmp/claude-0/s/391583893702/scratchpad; W=$S/bomi_work; o=$1; shift; mkdir -p $o; cd $S/bomi_wt
for n in "$@"; do
  K3D_BODY=1 K3D_HINGE=1 KIDS3D_EXTRA=kids_3d_toon K3D_RIM=${RIMS:-bomi:under,tali:under,wobi:under} K3D_OUT=$o PYTHONDONTWRITEBYTECODE=1 blender -b --python tools/kids_3d.py -- $n > $W/b5_$n.log 2>&1
  grep -c "built $n" $W/b5_$n.log; grep -n "Error" -B3 -A6 $W/b5_$n.log | tail -12
done
