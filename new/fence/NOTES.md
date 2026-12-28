# Bamboo fence (`fence`), 1x1 tile pieces, and its gate

16 pictures in one sheet, in the order of `wall.png` (1 west, 2 east, 4 north, 8 south, added up). The gate `fencegate_x`, `fencegate_y` is three tiles long with the way through the middle one, and each has an `_open` picture.

**Known by**: open lattice at hip height, through which the ground is seen. The palisade of age 1 is closed, twice as high and stands on a bank.

**What is known**: the stone railings of Bharhut and Sanchi copy older fences of wood: [Stupas in Orissa, study](https://www.wisdomlib.org/history/essay/stupas-in-odisha-study/d/doc1149368.html). Their likeness to tied bamboo is one expert's reading: [Sahapedia](https://www.sahapedia.org/sanchi-stupas-contribution-indian-architecture).

**What is ours**: the crossed lattice (I found no old source for this pattern), the straw roof over the gate, the two small cloths in the player's colour.

**Size of the gate**: three tiles, as drawn; the rules account said yes to it on 29 December 2026.

## The files
Named as in `assets/sprites`. `fence`: 1x1 tile, 16 pictures in one sheet, order of `wall.png` (1 west, 2 east, 4 north, 8 south, added up). `fencegate_x`, `fencegate_y`: three tiles long, the way through is the middle tile. `pixel` 2; the feet are the middle of the piece.

| File | What it shows |
|---|---|
| `fence.png` | the 16 pieces |
| `fencegate_x.png, fencegate_y.png; _open` | the gate, shut and open |
| `fence_rise` | 2 steps for each of the 16 (`per` 2) |
| `fencegate_x_rise, _y_rise` | going up, 4 steps |
| `fence_hurt` | battered, broken for each of the 16 (`per` 2) |
| `fencegate_x_hurt, _y_hurt` | battered, broken shut; the same open |
| `fence_fall; fencegate_x_fall, _y_fall` | 6 pictures; 5 pictures; the last is the ruin |
| `_grow, _wild` | plants; the ruin overgrown |
| `wet_fencegate_x.png, wet_fencegate_y.png` | the film of rain (our walls have none, so the fence has none) |

- `entries.json`: the entries for `assets/sprites/manifest.json`, group by group.
- `wet_entries.json`: the entries for `assets/sprites/wet.json`.
- Button picture: no file of its own; the game cuts a building's button from its sprite (`data-pic="building:..."` in `js/ui.js`).
- To draw them again: `new/tools/new8.py` belongs in `tools/blender/`; `new/tools/states.patch` registers it in rise, hurt, ruin, grow and soak.
- No evening light: walls and gates have none either.
- The damage is modelled in `new8.py` itself (`fence_hurt`, `fencegate_hurt`): the general rules threw down more timber than such a light fence has.
- `burns` in `entries.json` (where the flames stand) comes from `tools/fireplaces.py`, run on these pictures; for the 16 pieces, too small for it, the place of `wall` is taken.
