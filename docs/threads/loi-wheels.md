# Thread 4: true steps and turning wheels

Branch `claude/loi-wheels`. **Waiting for the owner's yes to the chariot.** No other figure has been drawn anew.

## Chariot: done
See `loi-wheels/chariot.png` (old left, new right) and `loi-wheels/chariot.gif` (moving; the ground goes by at the true speed).

| Check | Result |
|---|---|
| Model against the picture in the game, before the work (24 pictures, 4 directions) | the same, point for point |
| `prove`, hooves | trot 0.1 %, gallop 0.2 % slip |
| `prove`, wheels: way of the rim against way of the car, picture by picture | 0.00 % in both |
| Turn from picture to picture (spokes are 36 degrees apart) | trot 13.5, gallop 12 degrees: under half the gap, so the spokes go forward |
| Real game, 8 at 2.7 tiles a second and 8 at 1.4 (60 pictures a second) | slip at most 1.0 % |
| Old pictures and movements | all the same |
| bigsiege, ages, herds, memory | 0, 0, 0, 0 |
| Looked at: eight directions, the game itself | nothing cut off (no CLIPPED), no flag, no dust |

**How:** the wheel looks the same again after a fifth of a turn. The stride of the trot is exactly three fifths of the rim, that of the gallop four. The trot has 16 pictures, the gallop 24: with 16 the spokes would go on by half their gap and could seem to stand still. The pole and the floor of the car rise and sink with the necks of the horses.

**Differences seen:** the strides are a little longer than a rider's (trot 1.33 tiles instead of 1.22, gallop 1.77 instead of 1.75). In the gallop the pair goes 2 points further ahead and carries its tails lower than a rider's horse; otherwise tails and a hoof would go into the front of the car. The sheet `chariot_gait.png` has 3.1 MB (a rider: about 1.1; here two horses, a car and 40 pictures).

**Open or not tested:**
- When trot changes to gallop in the middle of a round, the spokes stay in their places but a cream and a red one change places for one picture.
- Very fast play or a slow computer that shows fewer than about 30 pictures a second can still make spokes seem to jump. The pictures cannot prevent that.
- The wheel is measured on the model and through the `pace` of the sheet, not point by point on the filmed picture.
- Slow walk: Thread 2 builds it. For chariots its stride must again be whole fifths of the rim (one fifth is 0.443 tiles).

## Changed files
- `tools/blender/gaits_wheels.py` (new): steps, wheels and harness. `tools/blender/gaits_mounted.py`: small hooks, and rounds of other lengths than 16.
- `tools/blender/gait_wheels.py` (new): `match` compares a model with the game, `show` makes the picture and the GIF.
- `js/render.js`, one line in `stride()`: divides by the number of pictures in the round instead of by 16. Nothing changes for the others.
- `assets/sprites/manifest.json`: only `chariot`.

## The other figures: do the models still give today's pictures?
Two or three pictures of each, one or two directions, compared point for point.

| Figure | Recipe | Result |
|---|---|---|
| camelgun | `camelgun.py` | the same |
| achyuta, bhaddasala, nilaraja, prince | `heroes.py` | the same; they can take the chariot's steps |
| supplycart | `pratap.py` | the same |
| caravan | `newcarts.py`, brought from `claude/laptop-reports` | the same |
| jinjicart | `carts2.py` and `guns2.py`, brought from `claude/figures-2` | the same |
| stonethrower | `siege.py` with `siege_stonethrower.py` (not `stonethrower.py`, which is older) | the same |
| packload | `packox.py` | the same |
| jalnaload | `vellore.py` and an older `heroes.py`, in `claude/figures-1` | found, not tried |
| **hunter** | none in any branch | needs a new model: the man of `people.py`, dressed after the picture |
| **trader** | none in any branch | needs a new model: a man dressed after the picture, with the ox of `packox.py` |
