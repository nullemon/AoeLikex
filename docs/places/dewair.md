# Dewair, autumn 1582

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/dewair.json`. Sketch plan with north, scale and tile numbers: [dewair.jpg](dewair.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. One tile is about 85 m. Nothing is squeezed.

## Sources
- [Dewair](https://en.wikipedia.org/wiki/Dewair), [Battle of Dewair (1582)](https://en.wikipedia.org/wiki/Battle_of_Dewair_(1582)) and [Battle of Dewair (1606)](https://en.wikipedia.org/wiki/Battle_of_Dewair_(1606)) (Wikipedia): place and events.
- [The memorial and the battle](https://udaipurbeats.com/know-about-maharana-prataps-vijay-smarak-in-dewair-and-the-historic-battle-of-dewair/): the valley called Dewair ki Naal.

## Coordinates and tiles
| Place | Lat, lon | Tile |
|---|---|---|
| Pratap's start | 25.3745, 73.7528 | 42, 88 |
| Post 1 | 25.3900, 73.7545 | 30, 72 |
| Post 2 | 25.4085, 73.7583 | 16, 52 |
| Post 3 | 25.4172, 73.7750 | 21, 30 |
| Top of the valley | 25.4283, 73.7975 | 30, 1 |
| Post 4, Dewair | 25.4164, 73.8041 | 47, 6 |

## Real
The long valley between two walls of hills that climbs from the side of Marwar to the edge of Mewar; Dewair on the open upland at its top; Kumbhalgarh to the south-west, whence Pratap comes; the open country in the north-east, whence help comes for the Mughals.

## Guessed
That there were just four posts, and where. The sources speak of one main post at Dewair and many smaller ones. The beacons are ours. The last climb out of the valley is made wider than it is. The hill path is ours too: it crosses the ridge east of the start, at its lowest place, where the ground is really too steep. Without it the soldiers from the town walked 200 tiles round the hills and past the last post; now it is 41.

## Left out, because later
The memorial of 2012, the highway and the railway.

## Free
Trees, houses, towers. Five houses on the far side of the last post are the village of Dewair; we found no plan of it. Nobody attacks them.

## The last post
When the four posts are taken, five troops come up from the plain one after the other, an elephant with the last, and all five have to be beaten. With each troop from the third on, men of the valley join. The troops, their numbers and the men who join are ours.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 18.2 by 21 km at the scale of the field. Cut by `python3 tools/geo/bigland.py dewair`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 77, 86; 46 tiles to walk from where the player begins, 126 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 73, -9; 97 steps on foot from the player's hall, 110 from where he begins.
