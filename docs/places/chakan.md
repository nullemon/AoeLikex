# Chakan (Sangram Durg), June to August 1660

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/chakan.json`. Sketch plan with north, scale and tile numbers: [chakan.jpg](chakan.jpg) (left: the measured ground; right: the land of the game).

The grid runs with the compass here: north is at the upper right, along -y. The land is 110 by 127 tiles. One tile is about 32 m, which gives the fort its true size.

## Sources
- [Chakan fort](https://en.wikipedia.org/wiki/Chakan_fort): a square fort with towers at the corners, a ditch 15 feet wide and 30 feet deep, once 65 acres, in flat country. That the ditch held water is only in a [travel blog](https://itsmytravelogue.blogspot.com/2013/02), which also counts two gates.
- [Battle of Chakan](https://en.wikipedia.org/wiki/Battle_of_Chakan): 23 June to 14 August 1660, a mine that broke part of the wall, then the storm.
- We could not open Sarkar's *Shivaji and His Times*, the gazetteers, OpenStreetMap's search or Sahapedia from here (the network of this workplace does not allow them, or they did not answer). 

## Coordinates and tiles
| Mark | Lat, lon of the tile | Tile | How we know |
|---|---|---|---|
| Fort | 18.7646, 73.8625 | 55, 43 | form and size from Wikipedia, exact plot from memory |
| North | 18.7701, 73.8625 | 55, 24 | guessed |
| East | 18.7646, 73.8682 | 74, 43 | guessed |
| South | 18.7598, 73.8625 | 55, 60 | guessed |
| West | 18.7646, 73.8568 | 36, 43 | guessed |
| Camp | 18.7732, 73.8625 | 55, 13 | guessed |
| Tower | 18.7672, 73.8649 | 63, 34 | the north-east corner is from memory of Sarkar and not checked |
| Ditch | 18.7646, 73.8592 | 44, 43 | Wikipedia |
| Gate | 18.7646, 73.8664 | 68, 43 | guessed |

- [Chakan](https://en.wikipedia.org/wiki/Chakan,_Pune): long a trading place for farm produce, with a quarter called Bazar Peth. It does not say how old the market is, nor describe a town outside the fort in 1660.

## Real
The flat plain with a small stream south of the fort, the square of about 540 m, the wet ditch, the towers at the corners.

## Squeezed
The ditch was 15 feet wide; here it is two tiles, or it would not be seen.

## Guessed
The plot itself: Wikipedia gives no coordinates, we know it to about half a kilometre. Its distance to the stream. How the square is turned. The gate in the east. The four posts of the besiegers and the camp in the north. At the tower the ditch can be crossed, as if filled in: that belongs to the storm.

**The market town west of the fort is guessed**, all of it: that it stood there in 1660, its side, its lanes, its size (17 houses and a market round an open square). It lies where nobody storms, and nobody can harm it.

## Left out
The town and the factories of today.

## Free
Trees, fields, wells, the course of the roads.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 6.8 by 7.8 km at the scale of the field. Cut by `python3 tools/geo/bigland.py chakan`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 138, 38; 85 tiles to walk from where the player begins, 93 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 94, -26; 82 steps on foot from the player's hall, 85 from where he begins.
