# relid.sh <dir with character.blend>: the lower lids lit and painted as the face (UNDER=lid), in place
S=/tmp/claude-0/s/391583893702/scratchpad; d=$1
UNDER=${UNDER:-lid} blender -b $d/character.blend --python $S/bomi_wt/tools/soft_lower_lid.py -- $d/new.blend 2>&1 | grep "soft_lower_lid\|Error" -A3
[ -s $d/new.blend ] && mv $d/new.blend $d/character.blend
