# Rest house (`sarai`), 3x3 tiles, one look

**Known by**: a square closed yard: flat-roofed rooms on two sides, low wall on the other two, a thatched gatehouse, a well with a wheel in the middle. It belongs to nobody, so it has no banner and no player's colour.

**What is known**
- Ashoka's seventh pillar edict tells of banyans for shade, mango groves, wells, rest-houses and watering places along the roads: [The Edicts of Ashoka](https://www.worldhistory.org/Edicts_of_Ashoka). Translators differ on how far apart the wells were.
- A great sarai of 1620, with many rooms and a well inside its yard: [Serai Nurmahal](https://en.wikipedia.org/wiki/Serai_Nurmahal).

**What is ours**: the look. The great sarais that still stand are of brick and stone and much bigger; this small one of clay, timber and thatch is made to fit every age. Beds on the roof, baskets of grain drying, the cart (its oxen are away at grass).

## The files
Named as in `assets/sprites`. Size 3x3 tiles, `pixel` 2; the place of the feet (`ax`, `ay`) is the middle of the plot.

| File | What it shows |
|---|---|
| `sarai.png` | the building |
| `_rise` | going up, 4 steps, without a flag |
| `_hurt` | battered, broken |
| `_fall` | the fall, 5 pictures, the last is the ruin |
| `_grow` | moss and plants, 4 steps |
| `_wild` | the ruin overgrown, 2 steps |
| `wet_sarai.png` | the film of rain |
| `hearth_sarai.webp` | evening light in the yard and the rooms |

- `entries.json`: the entries for `assets/sprites/manifest.json`, group by group.
- `wet_entries.json`: the entries for `assets/sprites/wet.json`.
- Button picture: no file of its own; the game cuts a building's button from its sprite (`data-pic="building:..."` in `js/ui.js`).
- To draw them again: `new/tools/new8.py` belongs in `tools/blender/`; `new/tools/states.patch` registers it in rise, hurt, ruin, grow and soak.
- There is no pixel of the player's colour in any of them (checked).
- If the rules never let it be built, damaged or destroyed, `_rise`, `_hurt`, `_fall` and `_wild` can stay out.
- `burns` in `entries.json` (where the flames stand) comes from `tools/fireplaces.py`, run on these pictures.
