# the last step of all four friends (in the lock) -> fin/<friend>/ (avatar.json and toon.json copied beside). l1/ = after lip_edge.py, new/ = commit 426afb7
# made outside Blender before: <friend>_*.pkl, cheek_*.pkl (keep_cheek.py), line_*.pkl (lid_line.py)
B="nice -n 19 /usr/local/bin/blender -b"; T=../bomi_wt/tools
$B --python apply.py -- l1/pipo/character.blend fin/pipo/a.blend pipo_final.pkl  l1/tali/character.blend fin/tali/character.blend tali_e1t_patch.pkl,cheek_tali.pkl  l1/miso/character.blend fin/miso/a.blend miso_final.pkl,cheek_miso.pkl  new/bomi/character.blend fin/bomi/a.blend tongue_bomi_patch.pkl,trunk_bomi_patch.pkl
$B --python $T/smooth_step.py -- fin/miso/a.blend fin/miso/b.blend
$B fin/miso/b.blend --python $T/fine_face_patch.py -- $PWD/fin/miso/c.blend
$B --python $T/clear_lid_line.py -- fin/miso/c.blend fin/miso/character.blend line_miso.pkl
$B --python $T/clear_lid_line.py -- fin/pipo/a.blend fin/pipo/character.blend line_pipo.pkl
$B --python $T/rim_corner.py -- fin/bomi/a.blend fin/bomi/character.blend
rm -f fin/*/?.blend
