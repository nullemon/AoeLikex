# House of Healing (`arogya`, ages 3 and 4), 3x3 tiles

**Known by**: two low white wings under tiles in an L, open to a herb garden with one shady tree. Beds in the veranda, two mortars, herbs drying on a frame, coloured jars.

**What is known**
- Faxian, about 400 CE, on Pataliputra: nobles and householders founded hospitals in the city, where the poor and sick of all countries were helped free: [Travels of Fa-Hian, Beal](https://www.wisdomlib.org/south-asia/book/the-travels-of-fa-hian/d/doc220127.html), [Legge](https://gutenberg.org/cache/epub/64535/pg64535-images.html).
- Ashoka's second rock edict speaks of medical care for people and animals and of planting healing herbs. It does **not** prove that he built hospitals; that common belief is disputed: [Wujastyk 2022](https://releve.erudit.org/fr/revues/hssa/2022-v10-hssa06896/1087981ar.pdf). The text in the game should say "medical care", not "Ashoka's hospitals".
- Charaka Samhita, Sutrasthana 15, asks for a strong house, out of the wind but airy, with water, pestle and mortar, and kind, clean attendants: [appendix at wisdomlib](https://www.wisdomlib.org/hinduism/essay/charaka-samhita-and-sushruta-samhita/d/doc1147007.html), [chapter 15](https://www.planetayurveda.com/library/charak-samhita-sutrasthana-chapter-15-upakalpaniya-adhyaya/).

**What is ours**: the plan in an L, the blue-green foot of the walls, the string beds in the veranda, the herb beds, the small pavilion of age 4. No sacred sign, no figure.

## The files
Named as in `assets/sprites`. Size 3x3 tiles, `pixel` 2; the place of the feet (`ax`, `ay`) is the middle of the plot.

| File | What it shows |
|---|---|
| `arogya_a3.png, arogya_a4.png` | the building |
| `_rise` | going up, 4 steps; the garden's tree stands there from the first day |
| `_hurt` | battered, broken |
| `_fall` | the fall, 5 pictures, the last is the ruin |
| `_grow` | moss and plants, 4 steps |
| `_wild` | the ruin overgrown, 2 steps |
| `wet_arogya_a3.png ...` | the film of rain |
| `hearth_arogya_a3.webp ...` | evening light on the beds |

- `entries.json`: the entries for `assets/sprites/manifest.json`, group by group.
- `wet_entries.json`: the entries for `assets/sprites/wet.json`.
- Button picture: no file of its own; the game cuts a building's button from its sprite (`data-pic="building:..."` in `js/ui.js`).
- To draw them again: `new/tools/new8.py` belongs in `tools/blender/`; `new/tools/states.patch` registers it in rise, hurt, ruin, grow and soak.
- Evening light: `hearth.py <outdir> arogya_a3 door=.35,.70,.17,y`.
- **Nobody is in the pictures**, so nobody lies ill in a burning house. The tree and the herbs live on after the fall; they are never burnt.
- `burns` in `entries.json` (where the flames stand) comes from `tools/fireplaces.py`, run on these pictures.
