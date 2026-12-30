# Film 5: how to call the little cloud's shapes

Files: `bounce/render/cloudshape.py` (numbers, numpy only), `bounce/render/cloudmesh.py` (Blender).

```python
import cloudmesh as CM
ob = CM.little(parent)                 # ONE mesh; the same points in every shape, so shapes flow into each other
CM.pose(ob, frame, {"hat": 1.0})       # keys the shape on a frame; {} = normal; weights may be mixed (sit 0.6)
bigs = CM.big(parent)                  # 4 big clouds; set the same location on all four
```

Move, turn and squash with `ob.location / rotation_euler / scale` as usual. Sizes in studs; x = width, +y = front (the side the friend's face is on).

| shape | wide x high | origin (0, 0, 0) is | put the origin |
|---|---|---|---|
| normal (no key) | 2.77 x 1.95 | middle of the underside | anywhere |
| `tiptoe` | 2.63 x 2.15 | middle of the underside | shot 18: top 0.8 under the low lobe; shot 21: top 0.1 inside it |
| `sit` | 2.81 x 1.58, flat underside | middle of the underside | on a head: Bomi 4.62 above her feet, 0.25 ahead |
| `hat` | 3.17 x 1.36, flat underside | middle of the underside | as `sit` |
| `beard` | 1.72 x 1.44, one round tip | top middle (it hangs down) | on Tali: 3.70 above her feet, 1.00 ahead (her mouth is at 4.02) |
| `cover` | 4.24 x 4.25, hollow, two eye holes | the ground under it | on Pipo: 0.15 above her feet, 0.10 ahead; the holes are at her eyes (x +-0.60, z 3.27, radius 0.31) |

Big clouds: 14.5 wide, about 5 deep, their x axis across the picture (turn them to face the camera). Their origin is the lowest point: the low lobe
of the second cloud, which hangs about 1 under the flat undersides. Shots 18 and 21: origin at 16.5 above the hilltop.

Changes that work (checked as clips, `studio/reviews/little_cloud_props/clips.py`):
- **cover off:** squash 2 pictures (wide 1.10, high 0.84), then `cover` 1 to 0 in 3 pictures while it rises; never hold a half-way cover (the eye holes tear).
- **landing:** scale (1 + s/2, 1 + s/2, 1 - s), s = 0.22 * exp(-4.5 t) * cos(9 t).
- **sit to hat:** 4 pictures, then the same small spring.
- **beard:** `beard` on in about 8 pictures while it slips down before her face; then a stretch and a small swing (tilt about x).

Grey film: the materials carry `["plain"]` (r, g, b, alpha); set `diffuse_color` back to it after the grey setup, or the eye holes close.
Rain over Miso: see the rain part of `studio/reviews/little_cloud_props/apply.py` (streaks stop on her head or the grass, none before her face).

## Small parts (`bounce/render/cloudbits.py`)

```python
import cloudbits as CB
ob = CB.puff(parent)                          # one soft puff of air, radius 1 (in place of a stand-in ball)
ob.color = (1, 1, 1, 0.55)                    # its strength; key it down to 0 as the breath ends
t = CB.tulips(parent, at=(5.0, 6.2), ground=L.ground, which=(0, 1, 2))     # which: leave one out in shots 1 and 3
CB.petal(t, frame, lift)                      # the loose petal: 0 at rest, 1 = lifted 18 degrees; it never comes off
CB.rain(get)                                  # get(frame - 1) -> None or the rain's numbers (see its doc line)
```

- **Breath:** the kinds are only numbers on the same soft puff (radius at the mouth to radius at the end, as in `moves/cloudplay.py`):
  huge 0.22 to 1.1, thin 0.13 to 0.16, round 0.25. The material fades to nothing at the rim, so puffs melt into one soft shape.
  In the grey film it is a plain see-through ball (`["plain"]`).
- **Tulips:** heights 2.3, 2.6, 2.2; `which` numbers follow the layout's order (-0.9, 0.1), (0, -0.3), (0.8, 0.2).
- **Rain:** where a streak lands, three tiny beads hop out and are gone in about 0.1 s.

## The set

Use `"set": "kids_hill_cloud"` for film 5: `kids_hill_sea` with free sight from every camera of the layout to the friends, no flowers
within 9 studs of the hilltop or round the tulips. Same ground and places. If cameras move by more than a few studs, make the lanes
again: `python3 studio/reviews/little_cloud_props/lanes.py <layout.json>` and paste them into `bounce/render/setlib/kids_hill_cloud.py`.

## The face (final since 29 Dec: CEO yes, copyright CLEAR)
Picture: `studio/reviews/img/little_cloud-face-sheet.jpg`. Two tall deep blue eyes with one glint, a tiny smile; the family asleep and smiling.

- It is DRAWN IN THE CLOUD'S SURFACE (shader in `cloudmesh._face`), so it lies on the cloud from every angle and bends with every shape. Never build eyes as separate objects.
- `CM.face(ob, frame, look=(right, up), lid=1 open / 0 closed and happy, oh=1 small surprise, sleep=1 family, on=False to hide)`.
  `CM.pose()` moves the face to its place on each shape (`cloudshape.FACE`). The cover has no face. In the film: `cloudfx.apply()` does it (colour only; grey keeps its stand-ins).
- RULE: the small round mouth (`oh=1`) only for a short surprise (S02). Never while a breath is on screen (S06, S08, S11, S17, S19 to S21) and not in S18: there the smile. The film's plan has no surprise channel yet, so today the cloud always smiles.
- `cloudmesh.KIND = 2` is this face. 0 and 1 are round eyes with iris, shine and brows (`little_cloud-face-sheet-round.jpg`), kept only in case the look must change one day.
- Check without Blender that nothing of the face is cut at the edge: `python3 studio/reviews/little_cloud_props/face_fit.py [segments]`.

## Rainbow
`cloudbits.rainbow(parent, x, y, r, w, up, z0, strength)`: soft band in the set's colours, fading at both rims and toward the water. `cloudfx` uses it in colour with `little_cloud_layout.BOW`.
