# Kolhapur, 28 December 1659

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/kolhapur.json`. Sketch plan with north, scale and tile numbers: [kolhapur.jpg](kolhapur.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. The land is 110 by 127 tiles. One tile is about 91 m.

## Sources
- [Shivaji](https://en.wikipedia.org/wiki/Shivaji) and a [summary by Vajiram](https://vajiramandravi.com/current-affairs/battle-of-kolhapur/) (weak): open country near Kolhapur, Rustam Zaman coming from Miraj towards Panhala, blows against the wings, the centre in flight by the afternoon.
- We could not open Sarkar's *Shivaji and His Times*, the gazetteers, OpenStreetMap's search or Sahapedia from here (the network of this workplace does not allow them, or they did not answer). 

## Coordinates and tiles
| Mark | Lat, lon of the tile | Tile | How we know |
|---|---|---|---|
| Field | 16.7430, 74.2106 | 53, 57 | guessed |
| West | 16.7430, 74.1985 | 43, 67 | guessed |
| East | 16.7430, 74.2214 | 62, 48 | guessed |
| Panhala | 16.7800, 74.1800 | -4, 50 | direction, just outside |
| Kolhapur | 16.7053, 74.2430 | 113, 63 | the old town, from memory of the map |

- [Kolhapur](https://en.wikipedia.org/wiki/Kolhapur): seat of the Shilahara kings from about 940 to 1212, so an old town by 1659.

## Real
The plain between the foot of Panhala's hills and the bend of the Panchganga, the river itself, the low hills in the north-west, the town of Kolhapur in the south beyond the river. That one army comes from the east and the other from the side of Panhala, which Shivaji had taken a month before.

## Squeezed
Nothing.

## Guessed
No source we could read names the field. We chose the flat land on the way from Miraj to Panhala. The fords, the villages and all roads are guessed. The river bed follows the lowest ground of today.

The streets, the 28 houses, the square and the market of Kolhapur: that the town stood there is known, how it looked in 1659 we did not find.

## Left out
The city of today, Rankala lake, roads and dams. The great temple of the town is not drawn.

## Free
Trees, fields, wells.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a medium land of 35,216 tiles, about 15.9 by 18.3 km at the scale of the field. Cut by `python3 tools/geo/bigland.py kolhapur`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 5 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 97, 124; 79 tiles to walk from where the player begins, 90 from the enemy.
