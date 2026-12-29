# Bridges (`bridges` in `assets/sprites/manifest.json`): `wood` and `stone`

The rules are finished (`js/bridges.js`, drawn by `js/bridgeview.js`). They wait for these pictures. Try them now on this computer with `?standins`: planks and railings are then cut out of the ground of the game.
As soon as `wood_x_mid` and `wood_y_mid` are in the manifest, open matches show wooden bridges (ages I and II; also later while there is no stone one). With `stone_x_mid` and `stone_y_mid` the ages III and IV get stone ones. So put **all** pictures of one kind in together.

## The pieces
A bridge is 5 tiles broad and any even number of tiles long (6 to 30). It is put together from pieces of **2 x 5 tiles**: one `far`, any number of `mid`, one `near`.

| Name | What it is |
| --- | --- |
| `<kind>_x_far` | the upper left end of a bridge that leads to the lower right of the screen (+x): the ramp up from the bank |
| `<kind>_x_mid` | the middle: one whole arch of the stone bridge, or one row of posts of the wooden one. It must join itself without a seam |
| `<kind>_x_near` | the lower right end: the ramp down to the bank |
| `<kind>_y_far`, `<kind>_y_mid`, `<kind>_y_near` | the same for a bridge that leads to the lower left (+y); `far` is the upper right end |
| each of these with `_front` | the **near railing alone**, on an empty ground |

`<kind>` is `wood` or `stone`: 2 kinds x 2 directions x 3 pieces x 2 layers = **24 pictures**. The `y` pictures must be rendered, not mirrored: the light comes from the same side for both.

## The two layers
- **Without `_front` (behind the soldier):** posts, piers, arches, the planks or paving, and the far railing (x: along the upper right side; y: along the upper left side). It covers boats that go under it. Soldiers walk on it.
- **`_front` (before the soldier):** only the near railing with its posts (x: along the lower left side; y: along the lower right side). It hides feet and wheels. The game cuts it into two upright strips, one for each tile, exactly in the middle of the near side: no post stands on that line.
- No railing across the ends, and no gate or tower: machines three tiles broad pass here.

## Sizes, in sheet pixels (`pixel: 2`, as for all buildings; one tile is 128 x 64)
- The plot of a piece is 448 broad and 224 high. Its anchor (`ax`, `ay`) is the middle of the plot **at the height of the bank**, for both layers.
- The deck lies **28** above the bank for `stone` and **16** for `wood` (`LIFT` in `js/bridges.js`: 14 and 8 map pixels). `far` and `near` rise evenly from 0 at the outer edge to the full height at the inner edge, over their 2 tiles. `mid` is level. The game lifts everybody who crosses by just as much.
- Railing: 22 high for stone, 18 for wood, and no more than 12 thick. It stands on the outermost edge of the plot.
- The near face with the arch or the posts may hang **up to 40 below** the lower edge of the plot, into the water. Leave the opening of the arch empty (transparent), so that water and boats show through. Paint no water.
- The canvas may be cut close. It will be about 470 x 320 for the lower layer and 170 x 130 for `_front`.
- Form of an entry, as for buildings: `"stone_x_mid": { "file": "bridge_stone_x_mid.png", "w": 470, "h": 320, "ax": 235, "ay": 168, "pixel": 2 }`.

## True history
1. **Wood, about two thousand years ago.** The Arthashastra, an old book on statecraft, says how an army crosses water: by elephants, "planks spread over pillars erected, bridges, boats, timber and mass of bamboos" ([Book X, chapter 2, translated by Shamasastry](https://franpritchett.com/00litlinks/kautilya/book10.htm)). This is our wooden bridge: posts, planks, a railing of poles.
2. **Workmen for it.** In the same book the free labourers of an army examine camps, roads, bridges, wells and rivers ([Book X, chapter 4](https://franpritchett.com/00litlinks/kautilya/book10.htm)).
3. **Vijayanagara.** Rows of stone pillars still stand in the Tungabhadra between Hampi and Anegundi. They carried a bridge more than 400 metres long ([Penn Museum, roads of Vijayanagara](https://www.penn.museum/sites/VRP/html/RoadWays.html)).
4. **Atharanala at Puri** has 18 openings between piers of laterite stone. It is often dated to the Eastern Gangas of the 13th century; other sources give the 18th century for the bridge that stands today, so the game names no date ([Atharanala](https://en.wikipedia.org/wiki/Atharanala)).
5. **The Shahi Bridge at Jaunpur** over the Gomti was ordered by the Mughal emperor Akbar and completed in 1568-69 by Munim Khan. It is still in use ([Shahi Bridge](https://en.wikipedia.org/wiki/Shahi_Bridge,_Jaunpur)). It is a good model for the stone bridge of the Shahi Age: broad piers, pointed arches, a plain parapet. Leave out the pavilions on it; they would hide the soldiers.

**What is a rule of the game:** where the bridges stand in an open match, their breadth, that boats pass under stone and stop at wood, and that nobody can pull one down yet. The sources do not say so.
