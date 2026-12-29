# Film 5: how to call the little cloud's shapes

Plain grey-white, no face, no final colour. Files: `bounce/render/cloudshape.py` (numbers, numpy only), `bounce/render/cloudmesh.py` (Blender).

```python
import cloudmesh as CM
ob = CM.little(parent)                 # ONE mesh; the same points in every shape, so shapes flow into each other
CM.pose(ob, frame, {"hat": 1.0})       # keys the shape on a frame; {} = normal; weights may be mixed (sit 0.6)
bigs = CM.big(parent)                  # 4 big clouds; set the same location on all four
```

Move, turn and squash with `ob.location / rotation_euler / scale` as usual. Sizes in studs; x = width, +y = front (the side the friend's face is on).

| shape | wide x high | origin (0, 0, 0) is | put the origin |
|---|---|---|---|
| normal (no key) | 2.75 x 1.94 | middle of the underside | anywhere |
| `tiptoe` | 2.61 x 2.13 | middle of the underside | shot 18: top 0.8 under the low lobe; shot 21: top 0.1 inside it |
| `sit` | 2.75 x 1.56, flat underside | middle of the underside | on a head: Bomi 4.62 above her feet, 0.25 ahead |
| `hat` | 3.17 x 1.36, flat underside | middle of the underside | as `sit` |
| `beard` | 1.72 x 1.47, one round tip | top middle (it hangs down) | on Tali: 3.70 above her feet, 1.00 ahead (her mouth is at 4.02) |
| `cover` | 4.24 x 4.25, hollow, two eye holes | the ground under it | on Pipo: 0.15 above her feet, 0.10 ahead; the holes are at her eyes (x +-0.50, z 3.45) |

Big clouds: 14.5 wide, about 5 deep, their x axis across the picture (turn them to face the camera). Their origin is the lowest point: the low lobe
of the second cloud, which hangs about 1 under the flat undersides. Shots 18 and 21: origin at 16.5 above the hilltop.

Changes that work (checked as clips, `studio/reviews/little_cloud_props/clips.py`):
- **cover off:** squash 2 pictures (wide 1.10, high 0.84), then `cover` 1 to 0 in 3 pictures while it rises; never hold a half-way cover (the eye holes tear).
- **landing:** scale (1 + s/2, 1 + s/2, 1 - s), s = 0.22 * exp(-4.5 t) * cos(9 t).
- **sit to hat:** 4 pictures, then the same small spring.
- **beard:** `beard` on in about 8 pictures while it slips down before her face; then a stretch and a small swing (tilt about x).

Grey film: the materials carry `["plain"]` (r, g, b, alpha); set `diffuse_color` back to it after the grey setup, or the eye holes close.
Rain over Miso: see the rain part of `studio/reviews/little_cloud_props/apply.py` (streaks stop on her head or the grass, none before her face).
