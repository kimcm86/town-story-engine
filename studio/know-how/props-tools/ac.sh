#!/bin/bash
# one hold of the shared lock; asset_check's own lock is pointed at a private file inside it
cd /tmp/claude-0/s/391583893702/scratchpad/fix_wt
export ASSET_TMP=/tmp/claude-0/s/391583893702/scratchpad/pf/ac/x
(
flock 9
for a in "$@"; do python3 tools/asset_check.py $a --render 2>&1 | tail -2; done
) 9>>/tmp/claude-0/s/391583893702/scratchpad/asset_blender.lock
