#!/bin/bash
# Body types round 2, one run: four changed bare bodies + nubi with the jaw key, grey sheet with poses, jaw sheet.
#   tools/body_types_round2.sh <work dir> <dir with the bare nubi of round 1> [out dir = studio/reviews/img]
# Builds go to <work dir> (never into assets/). Locks: builds under asset_build.lock, pictures under asset_blender.lock.
set -u
T="$(cd "$(dirname "$0")" && pwd)"; W="$1"; N1="$2"; O="${3:-$T/../studio/reviews/img}"; L="${LOCKS:-/tmp/claude-0/s/391583893702/scratchpad}"
mkdir -p "$W/new" "$W/jaw" "$O"
rm -rf "$W/new/nubi"; cp -r "$N1" "$W/new/nubi"
B="blender -b --python $T/kids_3d.py --"
flock "$L/asset_build.lock" bash -c "
  (K3D_JAW=1 K3D_OUT='$W/jaw' $B nubi > '$W/b0.log' 2>&1) &
  (K3D_BODY=1 K3D_NAKED=1 K3D_OUT='$W/new' $B moko lolo > '$W/b1.log' 2>&1) &
  (K3D_BODY=1 K3D_NAKED=1 K3D_OUT='$W/new' $B tali > '$W/b2.log' 2>&1) &
  (K3D_BODY=1 K3D_NAKED=1 KIDS3D_EXTRA=kids_3d_toon K3D_OUT='$W/new' $B mellow > '$W/b3.log' 2>&1) &
  wait"
flock "$L/asset_blender.lock" bash -c "
  blender -b --python '$T/body_types_render.py' -- '$W/new' '$W/new' nubi moko lolo tali mellow > '$W/r1.log' 2>&1
  blender -b --python '$T/jaw_render.py' -- '$T/../assets/avatars_classic/nubi' '$W/jaw/nubi' nubi '$W/jaw/j' > '$W/r2.log' 2>&1
  blender -b '$W/jaw/nubi/character.blend' --python '$T/jaw_same.py' -- '$T/../assets/avatars_classic/nubi/character.blend' > '$W/same.log' 2>&1"
python3 "$T/body_types_stack.py" "$W" "$O" > "$W/stack.log" 2>&1
python3 "$T/body_types_sheet.py" --vox 0.021 --px 100 --out "$W/np" > "$W/sheet.log" 2>&1
cp "$W/np/body-types-sil.png" "$W/np/body-types-phone.jpg" "$O/" 2>/dev/null
python3 "$T/body_overlap.py" --vox 0.021 > "$W/overlap_new.txt" 2>&1
echo done
