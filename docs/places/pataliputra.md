# Pataliputra and its villages, about 321 BCE

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/pataliputra.json`. Used by `pataliputra` (js/missions/chandragupta.js). Sketch plan with north, scale and tile numbers: [pataliputra.jpg](pataliputra.jpg) (left: the measured ground; right: the land of the game).

North is about 25 degrees to the right of up. One tile is about 330 m. The country is flat, 44 to 68 m high.

## Sources
- [Pataliputra](https://en.wikipedia.org/wiki/Pataliputra): read. At the meeting of the Ganges and the Son; after Megasthenes about 80 by 15 stadia, a wooden wall with 570 towers and 64 gates, a wide ditch. He saw it some twenty years after this battle.
- [Bulandi Bagh](https://en.wikipedia.org/wiki/Bulandi_Bagh): read. The wooden wall that was dug up, 25.6019, 85.18.
- [Punpun River](https://en.wikipedia.org/wiki/Punpun_River): read. Flows north-east, fed by rain, joins the Ganges at Fatuha (25.514, 85.296).
- The old bed of the Son close to the south-west of Patna (Waddell, Buchanan, Beglar): **only extracts in a search engine**. Kumhrar was not read, the page did not load.

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| City | 25.6000, 85.1650 | 38, 7 | see above |
| FordWest, FordMid, FordEast | 25.462, 85.030; 25.482, 85.130; 25.497, 85.215 | 15, 66; 41, 49; 64, 35 | on the Punpun; fords **guessed** |
| Camp | see `CAMP` in the mission | 56, 74 | guessed |

## Real
The plain, the Punpun, the place of the city, its long narrow shape along the river (drawn 37 tiles long, 12 km).

## Moved
The Ganges, as on the land of `hotdish`.

## Guessed
All six villages; none has the name of a real one. The one gate, the road.

## Left out
The wide ditch, the 570 towers and 64 gates that Megasthenes counted later. The hall with 80 pillars at Kumhrar is Mauryan and did not stand yet.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 70 by 81 km at the scale of the field. Cut by `python3 tools/geo/bigland.py pataliputra`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Ganges and Punpun and Son outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 15, 115; 58 tiles to walk from where the player begins, 117 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round -26, 75; 91 steps on foot from the player's hall, 88 from where he begins.
