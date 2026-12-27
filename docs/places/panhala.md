# Panhala, 12 July 1660

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/panhala.json`. Sketch plan with north, scale and tile numbers: [panhala.jpg](panhala.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. The land is 110 by 127 tiles. One tile is about 45 m.

## Sources
- [Panhala Fort](https://en.wikipedia.org/wiki/Panhala_Fort): coordinates (16.8089, 74.1092); more than 7 km of walls and natural scarps round a roughly triangular top; the main gate Teen Darwaza in the west; the bastion Rajdindi; Pavangad, the neighbour fort.
- [Siege of Panhala (1660)](https://en.wikipedia.org/wiki/Siege_of_Panhala_(1660)): the siege and the way out by night, in the rain.
- Descriptions of today's walk [Panhala to Pavan Khind](https://www.indiahikes.com/documented-trek/panhala-to-pawankhind-trek): over the Masai plateau, then to Pandharpani.
- We could not open Sarkar's *Shivaji and His Times*, the gazetteers, OpenStreetMap's search or Sahapedia from here (the network of this workplace does not allow them, or they did not answer). 

## Coordinates and tiles
| Mark | Lat, lon of the tile | Tile | How we know |
|---|---|---|---|
| Fort | 16.8106, 74.1086 | 78, 38 | measured, position from Wikipedia |
| Gate | 16.8146, 74.1030 | 63, 41 | Teen Darwaza, west side, from Wikipedia |
| Rajdindi | 16.8163, 74.1082 | 68, 29 | name from Wikipedia, side from tradition |
| Exit | 16.8181, 74.0742 | 8, 82 | direction from the walk |
| Ring1 | 16.8125, 74.0957 | 54, 56 | guessed |
| Ring2 | 16.8193, 74.0996 | 49, 38 | guessed |
| Ring3 | 16.8166, 74.0859 | 30, 65 | guessed |
| Ring4 | 16.8313, 74.0942 | 19, 26 | guessed |
| Ring5 | 16.8298, 74.0777 | -5, 56 | guessed |
| Ring6 | 16.8027, 74.0895 | 60, 84 | guessed |
| Masai | 16.8174, 74.0859 | 29, 64 | measured; name from the walk |
| Pavangad | 16.8055, 74.1255 | 115, 19 | direction, outside the land |

## Real
The three-cornered top of the fort with its scarps, the narrow neck in the west, the long flat Masai plateau behind it, over which the way to Vishalgad really goes, the wooded valleys in the north and the low country in the south. The Sahyadri is built of level beds of black basalt, with flat tops and steep steps, and red earth. The hills of the game are painted so (`crag: basalt`). Teak has no picture of its own: sal stands in for it, with bamboo and mango.

## Squeezed
The fort's narrow tail in the south-east is left off. The wall runs in steps along the tiles.

## Guessed
Where the besiegers' posts stood (Ring1 to Ring6). The second road through the northern valley is ours: the ground allows it, no source tells of it. The way down to the south too.

## Left out
The roads and houses of today, reservoirs. The granaries and other buildings are named in the sources and may be placed by the mission. Pavan Khind lies about 45 km farther west and has a land of its own; the road between them is left out, not shortened.

## Free
Trees, fields, animals.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 9.7 by 11.2 km at the scale of the field. Cut by `python3 tools/geo/bigland.py panhala`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 9, -12; 89 tiles to walk from where the player begins, 125 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 76, -24; 109 steps on foot from the player's hall, 99 from where he begins.
