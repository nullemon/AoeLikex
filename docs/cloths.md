# Cloths in the player's colour: how the files must look and where they go

Awnings, hangings and banners of a building can be drawn as a layer of their own. The game lays it over the picture of the building (`js/cloths.js`). As long as a building has no layer, nothing changes for it. No layer is in the game yet.

## For the laptop

1. **One picture for each picture of a building**, with the same name: `new/cloths/<name>.png`, where `<name>` is the name of the building in the group `buildings` of `assets/sprites/manifest.json`. Examples: `barracks.png`, `barracks_a2.png`, `barracks_a3.png`, `barracks_a4.png`, `house2_a3.png`, `gate_x_a2.png`, `gate_x_open_a2.png`. Every age needs its own. A name that is missing hangs nothing; an older age is not used in its place.
2. **The Royal Hall:** the hall with its court is `sabha`, `sabha_a2` and so on. The older hall that stands alone is `town`, `town_a2` and so on.
3. **Only the cloth, nothing else.** All other points are fully see-through. No shadow on the ground.
4. **Magenta (`#ff00ff`, darker in the folds) where the player's colour goes**, as in the other pictures. Borders, tassels and patterns in other colours are allowed.
5. **At most 256 colours with a palette, and 2 picture points for each point of the map** (`"pixel": 2`), like the buildings.
6. **The same foot point.** The picture may be cut close to the cloth. `ax`, `ay` is the foot of the building, counted from the upper left corner of the cut picture. It may lie outside the picture.
7. **The entries** go in `new/cloths/cloths.json`:

```json
{ "barracks_a2": { "file": "cloth_barracks_a2.png", "w": 160, "h": 120, "ax": 80, "ay": 110, "pixel": 2 } }
```

8. **A hurt building.** With one picture, the game looks at each cloth by itself: where the wall behind it has fallen, the cloth is gone too. Nothing has to be drawn for that. Whoever wants torn cloths gives three pictures in one file, whole, battered and broken, in this order:

```json
{ "stable": { "file": "cloth_stable.png", "per": 3, "pixel": 2, "frames": [[0, 0, 90, 60, 45, 70], [90, 0, 90, 60, 45, 70], [180, 0, 90, 60, 45, 70]] } }
```

   Each frame is `[x, y, width, height, ax, ay]`.

9. **A wall** (`wall`, `wall_a2` ...) has 16 frames, one for each way its neighbours can stand, in the same order as the wall itself; with `"per": 3` it has 48. The end of a wall in open ground carries no cloth.
10. **Not needed:** pictures for rain (the game darkens the cloth itself), for evening, for building sites and for ruins. There nothing hangs.

## Putting them into the game

1. Copy `new/cloths/<name>.png` to `assets/sprites/cloth_<name>.png`.
2. Put the entries into `assets/sprites/manifest.json` as the group `"cloths"`.
3. Run `python3 tools/stamp.py`, then `node tools/tests/cloths.cjs`.

Nothing in the code has to be changed. The layers are fetched together with the houses, before a match. If one cannot be had, the match begins all the same and the building stands without it.

## Where else it is seen

The same layer hangs, without any further file, on the pictures of the buttons, in the book of buildings, on the house under the pointer while one chooses a place, and in the map builder (`clad` in `js/cloths.js`).

## What the layer does not do yet

- The cloth hangs still. It does not move in the wind.
