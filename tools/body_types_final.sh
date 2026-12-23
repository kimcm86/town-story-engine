#!/bin/bash
# Body types step 1, the last sheet: bare grey bodies at full quality, old and new, one run.
#   tools/body_types_final.sh <work dir> [out dir = studio/reviews/img]
# 1 builds the five friends bare (K3D_NAKED=1), old frame and new (K3D_BODY=1), into <work dir> (never into assets/)
# 2 renders both line-ups in grey with Blender (front, three-quarter, side)
# 3 makes the sheets and the overlap table without Blender
# Locks: builds under asset_build.lock, pictures under asset_blender.lock (LOCKS = their folder).
set -u
T="$(cd "$(dirname "$0")" && pwd)"; W="$1"; O="${2:-$T/../studio/reviews/img}"; L="${LOCKS:-/tmp/claude-0/s/391583893702/scratchpad}"
mkdir -p "$W/new" "$W/old" "$O"
flock "$L/asset_build.lock" bash -c "
  (K3D_BODY=1 K3D_NAKED=1 K3D_OUT='$W/new' blender -b --python '$T/kids_3d.py' -- nubi moko lolo > '$W/b1.log' 2>&1) &
  (K3D_BODY=1 K3D_NAKED=1 K3D_OUT='$W/new' blender -b --python '$T/kids_3d.py' -- tali mellow > '$W/b2.log' 2>&1;
   K3D_NAKED=1 K3D_OUT='$W/old' blender -b --python '$T/kids_3d.py' -- nubi > '$W/b2b.log' 2>&1) &
  (K3D_NAKED=1 K3D_OUT='$W/old' blender -b --python '$T/kids_3d.py' -- moko lolo > '$W/b3.log' 2>&1) &
  (K3D_NAKED=1 K3D_OUT='$W/old' blender -b --python '$T/kids_3d.py' -- tali mellow > '$W/b4.log' 2>&1) &
  wait"
flock "$L/asset_blender.lock" bash -c "
  blender -b --python '$T/body_types_render.py' -- '$W/new' '$W/new' nubi moko lolo tali mellow > '$W/r1.log' 2>&1
  blender -b --python '$T/body_types_render.py' -- '$W/old' '$W/old' nubi moko lolo tali mellow > '$W/r2.log' 2>&1"
python3 "$T/body_types_sheet.py" --vox 0.021 --px 100 --out "$O" --blender "$W" > "$W/sheet.log" 2>&1
python3 "$T/body_overlap.py" --vox 0.021 > "$W/overlap_new.txt" 2>&1
python3 "$T/body_overlap.py" --vox 0.021 --old > "$W/overlap_old.txt" 2>&1
echo done
