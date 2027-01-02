# Thread 4: true steps and turning wheels

Branch `claude/loi-wheels`. The chariot passed on 2 January; the others follow one by one. Each finished figure is pushed by itself.

## Where each figure stands
Slip in the real game is the worst of 16 figures filmed at 60 pictures a second (limit 5 %). The model column is `prove`: feet / wheels against the ground.

| Figure | Movements | Slip in the game | Model: feet / wheels | bigsiege, ages, herds, memory | State |
|---|---|---|---|---|---|
| chariot | walk, trot, gallop | walk 0.7 %, trot 0.9 %, gallop 1.7 %, and 3.7 % once while speeding up | 0.2 % / 0.00 % | 0, 0, 0, 0 (see memory below) | in the game |
| achyuta | walk, trot, gallop | walk 0.7 %, trot 0.9 %, gallop 1.3 % | 0.2 % / 0.00 % | 0, 0, 0, 0 | in the game |
| camelgun | walk, pace (both legs of a side together) | walk 1.4 %, pace 0.5 % | 0.8 % / none | 0, 0, 0, 0 | in the game |
| bhaddasala | walk, trot, gallop | walk 1.3 %, trot 1.0 %, gallop 2.0 % | 0.2 % / 0.00 % | 0, 0, 0, 0 | in the game |
| nilaraja | walk, trot, gallop | walk 0.3 %, trot 0.9 %, gallop 6.6 %; measured finely 0.0 %, see below | 0.2 % / 0.00 % | 0, 0, 0, 0 | in the game |
| prince | walk, trot, gallop | not yet | 0.2 % / 0.00 % | not yet | being drawn |
| caravan, supplycart, jinjicart, stonethrower, packload | walk; caravan, jinjicart and packload also a light trot | not yet | 0.2 % / 0.00 % | not yet | waiting to be drawn |
| hunter, trader | walk, and run or trot | not yet | 0.0 % / none | not yet | new models passed the lead's look; drawn last |
| jalnaload | none | none | none | none | not tried |

**How the measuring differs:** `tools/blender/gait_film.js` has a small addition, `SPEEDS=1.1,2.8`, because achyuta's own speed (2.08) lies below the gallop (2.2): he gallops only when he is made faster. Camel and carts are filmed with `tools/film/gaitfolk.js`.

**Nilaraja's 6.6 %, over the limit, and why he is in the game all the same:** the film reads a foot at the last whole picture. In the gallop a picture lasts only two frames of the screen, so one frame early or late is already about 7 % of a footfall; eight figures at one speed gave between -5.2 and +2.9 %. With `FINE=1` (new in `gait_film.js`: the foot where the round really stands) nilaraja and chariot both have 0.0 % at walk, trot and gallop. That shows that the game moves the round exactly with the ground; that the drawn hooves do the same is the model's 0.2 %. What is left to the eye is half a picture (about 3 points) forward and back, as with every rider, and it does not add up. The same explains the chariot's single 3.7 %.

**memory.cjs** once found a fault with the chariot's walk: 2 pictures of the supply cart came late. Repeated under the same load it was well 4 times of 4; the game as it was before this thread shows the same fault in 1 of 4. It comes from a busy computer, not from these figures.

**Hunter and trader:** `tools/blender/wayfolk.py`, made after today's pictures. Compare `hunter-compare.png` and `trader-compare.png`. Outline differs 9 to 13 % (hunter) and 5 to 7 % (trader). Face, build, size, load and weapon agree. Left over: the blue band on the quiver sits a little lower and single points at the edges differ.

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
- Solved: the movement changes only at the start of a round (`once` in `pace`), where the spokes lie alike. So a change can come up to one round later than before.
- Very fast play or a slow computer that shows fewer than about 30 pictures a second can still make spokes seem to jump. The pictures cannot prevent that.
- The wheel is measured on the model and through the `pace` of the sheet, not point by point on the filmed picture.
- Slow walk: Thread 2's, with a stride of two fifths of the rim (0.89 tiles). It is a little shorter than a rider's.

## Changed files
- `tools/blender/gaits_wheels.py` (new): steps, wheels and harness. `tools/blender/gaits_mounted.py`: small hooks, and rounds of other lengths than 16.
- `tools/blender/gait_wheels.py` (new): `match` compares a model with the game, `show` makes the picture and the GIF.
- `js/render.js`, one line in `stride()`: divides by the number of pictures in the round instead of by 16. Nothing changes for the others.
- `js/render.js`, `js/sprites.js`: Thread 2's walk (`amble`) merged from `claude/loi-riders-1`.
- `tools/blender/gaits_carts.py` (new): camel, ox carts, hand cart, stone thrower, pack ox, trader. `tools/blender/camelgun.py`: a small hook.
- `assets/sprites/manifest.json`: only the finished figures of the list above.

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
| **hunter** | none in any branch | new model in `wayfolk.py` |
| **trader** | none in any branch | new model in `wayfolk.py`, with the ox of `packox.py`, which is the same one |
