# Weapon Smithy (`smithy`, ages 2 to 4), 3x3 tiles

**Known by**: the tall clay smelting furnace with fire at its top; no other building has one. Then the anvil with a glowing blade, five swords in a rack, three shields.

**What is known**
- An excavated furnace base about 55 cm wide; stone slabs that weighed down the bellows were found in place at the same site. The paper also describes the clay furnaces and bellows of recent village smelters: [ISIJ International 54](https://www.jstage.jst.go.jp/article/isijinternational/54/5/54_1010/_html/-char/en).
- Indian steel (wootz), made from the iron of village smelters, was famous for blades: [Scientific Reports 2021, Agaria iron](https://pmc.ncbi.nlm.nih.gov/articles/PMC7896077).

**What is ours**: smelting and forging side by side in one yard, the furnace higher than a man (real ones were lower), a beaked anvil (I found no source for its form), the raised roof for the smoke, the roofs for each age (tiles, stone slabs, sandstone; the raised part is tiled in all three).

## The files
Named as in `assets/sprites`. Size 3x3 tiles, `pixel` 2; the place of the feet (`ax`, `ay`) is the middle of the plot, as in our other buildings.

| File | What it shows |
|---|---|
| `smithy_a2.png` (`_a3`, `_a4`) | the building |
| `_rise` | going up, 4 steps; no fire until it is finished |
| `_hurt` | battered, broken |
| `_fall` | the fall, 5 pictures, the last is the ruin; the forge is cold in it |
| `_grow` | moss and plants, 4 steps |
| `_wild` | the ruin overgrown, 2 steps |
| `wet_smithy_a2.png` | the film of rain; the fire stays bright |
| `hearth_smithy_a2.webp` | evening light: hearth and furnace glow |

- `entries.json`: the entries for `assets/sprites/manifest.json`, group by group (buildings, rises, hurts, falls, grows, wilds, hearths).
- `wet_entries.json`: the entries for `assets/sprites/wet.json`.
- Button picture: no file of its own. The game cuts the button of a building from its sprite (`data-pic="building:..."` in `js/ui.js`).
- To draw them again: `new/tools/new8.py` belongs in `tools/blender/`; `new/tools/states.patch` registers it in rise, hurt, ruin, grow and soak. Evening light: `hearth.py <outdir> smithy_a2 door=.32,.02,.45,y`.
- `burns` in `entries.json` (where the flames stand) comes from `tools/fireplaces.py`, run on these pictures; one place of age 3 that fell on the furnace's own fire is taken out.
