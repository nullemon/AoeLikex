# Pavan Khind (Ghod Khind), 13 July 1660

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/pavankhind.json`. Sketch plan with north, scale and tile numbers: [pavankhind.jpg](pavankhind.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. One tile is about 35 m.

## Sources
- [Battle of Pavan Khind](https://en.wikipedia.org/wiki/Battle_of_Pavan_Khind): position 16°52′ N, 73°50′ E, given only to the minute, so right to about one kilometre; a narrow ravine near Vishalgad; three attacks beaten off; the guns of Vishalgad as the sign.
- [Durgbharari](https://durgbharari.in/pavankhind/): beyond Pandharpani, about 15 km before Vishalgad, the source of the Kasari, a cleft only a few feet wide. Its exact place is disputed.
- We could not open Sarkar's *Shivaji and His Times*, the gazetteers, OpenStreetMap's search or Sahapedia from here (the network of this workplace does not allow them, or they did not answer). 

## Coordinates and tiles
| Mark | Lat, lon of the tile | Tile | How we know |
|---|---|---|---|
| Pass | 16.8736, 73.8268 | 13, 35 | the narrowest valley nearest to the position in Wikipedia |
| East | 16.8701, 73.8300 | 27, 36 | guessed |
| Rest | 16.8762, 73.8241 | 1, 35 | guessed |
| Shelf | 16.8779, 73.8221 | -7, 35 | guessed |
| West | 16.8799, 73.8191 | -18, 37 | direction to Gajapur and Vishalgad |
| Army | 16.8561, 73.8393 | 78, 47 | direction from Pandharpani, guessed |

## Real
The valley and its stream, which comes down a narrow cleft in the north-west and opens to a broader valley in the south-east; the high ground on both sides. The one army came up this valley, the other wanted to go on to the north-west. The Sahyadri is built of level beds of black basalt, with flat tops and steep steps, and red earth. The hills of the game are painted so (`crag: basalt`). Teak has no picture of its own: sal stands in for it, with bamboo and mango.

## Squeezed
The cleft is said to be less than five metres wide. One tile is 35 m, so six tiles are many times too wide: otherwise nobody could fight there.

## Guessed
That this cleft is the one of 1660. It lies about one kilometre from the position in Wikipedia, which itself is rounded. The second narrow place behind it and the small open ground between them are formed after the valley but widened. That the stream here is the Kasari's source follows the description, not a map. The two rows of black rock that close the pass on both sides are ours too (`ROCKS` in js/missions/shivaji_rain.js): walls of rock are told of, their shape and height are not known, and the relief of the game shows the southern one too flat.

## Left out
The memorial and its steps, roads. All other valleys that really open here are closed, so that there is no way round.

## Free
Trees, animals.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 7.6 by 8.7 km at the scale of the field. Cut by `python3 tools/geo/bigland.py pavankhind`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Kasari outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 8 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round -30, -5; 81 tiles to walk from where the player begins, 96 from the enemy. 29 of the 625 tiles were too steep and have been levelled.
- **Room for the enemy's camp:** 25 by 25 tiles round 44, -38; 97 steps on foot from the player's hall, 178 from where he begins.
