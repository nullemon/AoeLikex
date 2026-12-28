# Purandar, 1648

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/purandar.json`. Sketch plan with north, scale and tile numbers: [purandar.jpg](purandar.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. The land is 110 by 127 tiles. One tile is about 38 m.

## Sources
- [Purandar Fort](https://en.wikipedia.org/wiki/Purandar_Fort): coordinates (18.2808, 73.9736), 1,374 m; two levels, the lower one (machi) on the north side with a gate between two towers; Vajragad, the smaller fort, on the east.
- [Early life of Shivaji](https://en.wikipedia.org/wiki/Early_life_of_Shivaji): the siege of 1648 as such. How it went is told only in later tales.
- We could not open Sarkar's *Shivaji and His Times*, the gazetteers, OpenStreetMap's search or Sahapedia from here (the network of this workplace does not allow them, or they did not answer). 

## Coordinates and tiles
| Mark | Lat, lon of the tile | Tile | How we know |
|---|---|---|---|
| Fort | 18.2783, 73.9720 | 56, 84 | on the measured ridge; Wikipedia gives a point 300 m north-east of it |
| Gate | 18.2805, 73.9744 | 56, 75 | north side from Wikipedia, exact place guessed |
| Bend1 | 18.2842, 73.9836 | 67, 49 | guessed |
| Bend2 | 18.2864, 73.9767 | 49, 58 | guessed |
| Bend3 | 18.2798, 73.9790 | 67, 67 | guessed |
| Stones1 | 18.2827, 73.9820 | 67, 55 | guessed |
| Stones2 | 18.2849, 73.9750 | 49, 64 | guessed |
| Stones3 | 18.2783, 73.9773 | 67, 73 | guessed |
| Camp | 18.2943, 73.9803 | 39, 34 | guessed |
| Vajragad | 18.2845, 73.9889 | 77, 38 | measured peak, name from Wikipedia |

## Real
The long narrow ridge from west-south-west to east-north-east, its fall to both sides, the peak of Vajragad in the east, the open country in the north from which one climbs, the lower spurs. The way up on the north side. The Sahyadri is built of level beds of black basalt, with flat tops and steep steps, and red earth. The hills of the game are painted so (`crag: basalt`). Teak has no picture of its own: sal stands in for it, with bamboo and mango.

## Squeezed
The ridge is so narrow that the fort had to be made broader than it is. Upper and lower fort are drawn as one.

## Guessed
The three bends and the ledges above them come from our mission, not from a source. The camp at the foot: tradition speaks of Belsar, about 12 km away, far outside this land.

## Left out
The cantonment, the church and the statue, all later. The temple on the summit is not drawn. The southern valleys are closed: nobody came from there, and it would only lead players astray.

## Free
Trees, fields and wells in the plain.

The wall was made longer than before (18 by 10 of the old tiles), so that eighty men can stand in the yard and be seen; a rule of the game.

## The three attacks
Each of the three attacks has a second line, which follows on the path about three quarters of a minute behind the first. An attack is beaten only when both lines have come. The lines, their numbers and the rests between the attacks are ours.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 8.2 by 9.4 km at the scale of the field. Cut by `python3 tools/geo/bigland.py purandar`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for the enemy's camp:** 25 by 25 tiles round 5, -8; 114 steps on foot from the player's hall, 114 from where he begins.
- **No room for a base:** there is no level ground of 17 by 17 tiles within 90 steps of the player that is not nearer to the enemy.
