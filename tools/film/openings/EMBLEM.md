# The sign on the gate: "The call"

The golden elephant with raised trunk before the red sun, a gilt relief in two halves. All our own modelling.

| file | what |
|---|---|
| `emblem.py` | the model itself and `build()` for Blender. `python3 emblem.py` makes `emblem.npz` anew (about 3 minutes, 4 GB) |
| `emblem.npz` | the finished halves and maps, 11 MB |

## Hanging it on the gate

```python
import sys; sys.path.insert(0, 'tools/film/openings'); import emblem
left, right = emblem.build(diameter=3.4)      # metres; two objects with their materials
left.parent, right.parent = leaf_left, leaf_right   # they turn with the leaves about the hinges
```

- Axes: x right, z up, front towards **-Y**, back flat at **y = 0**. Origin of both halves: the middle of the ring, on the outer face of the leaves. Put it on the line where the leaves meet.
- When parenting keep the place: `ob.matrix_parent_inverse = leaf.matrix_world.inverted()`.
- The cut is at x = 0. It runs through the cloth just behind the ear, never the eye. Its face is plain dark teak within a bronze edge.

| at 3.4 m | of the diameter | metres |
|---|---|---|
| edge of the ring from the middle | 0.500 | 1.70 |
| tusk tip to the right (right half) | 0.549 | 1.87 |
| trunk tip upwards (right half) | 0.561 | 1.91 |
| standing out, left / right half | 0.106 / 0.128 | 0.36 / 0.44 |

- **Frame and lintel:** the leaf must be wider than 1.9 m and reach more than 1.95 m above the middle of the ring. A leaf opened flat against a wall needs 0.45 m of room for the relief. Too deep? `ob.scale.y = 0.8` on both halves.
- **Which way the leaves open:** towards the looker, nothing touches. Away from the looker, the standing relief of the two halves presses together by up to about 2 cm each in the first 15 degrees. Then use `build(..., bevel=2.7)` (distance from the cut to the hinges in metres): the cut faces lean back just enough to pass. The price is a seam of up to about 5 cm at the most outstanding places of the closed sign, so change to `bevel=0` for a close, closed picture.

## Materials (made by `build`)

| | colour (linear) | metal | roughness |
|---|---|---|---|
| gold of hide, ornaments, ring | 0.98 0.58 0.165 / 1.0 0.66 0.24 / 0.97 0.56 0.155 | 1 | 0.31 / 0.20 / 0.24, less on worn heights |
| thin gold, red ground showing | towards 0.46 0.14 0.03 | 1 | +0.10 |
| patina in the hollows | 0.040 0.017 0.009 | 0.55 | +0.32 |
| sun / petals (enamel) | 0.36 0.013 0.001 / 0.19 0.003 0.005 | 0 | 0.34 / 0.14 with glaze |
| cloth ground | 0.30 0.004 0.006 | 0 | 0.72, hardly any gloss |
| tusks | 0.80 0.66 0.45 | 0 | 0.24 |
| eye | 0.022 0.008 0.004 | 0 | 0.10 |
| edge / cut and back | 0.52 0.25 0.07 / 0.030 0.013 0.007 | 1 / 0 | 0.38 / 0.62 |

Light: a warm sun raking from the upper left, and something bright and large for the gold to mirror. Without surroundings to mirror it looks brown.

## The arrays

`left_*`, `right_*`: `v` points (float32, diameter 1), `f` triangles (int32), `part` of each triangle (0 front, 1 bronze edge, 2 teak).
Maps seen from the front, 2401 x 2401, row 0 lowest, from -`extent` to +`extent` (0.60) of the diameter: `material` (0 ground, 1 hide, 2 ornament, 3 ring, 4 enamel, 5 ivory, 6 none, 7 sun, 8 cloth, 9 eye), `cavity` and `wear` (0 to 85 = 0 to 1), `height` (differences along the row; `cumsum(axis=1, dtype=uint16) / 400 - 4` gives hundredths of the diameter).
`build()` makes float images from them (about 280 MB of memory in Blender).
