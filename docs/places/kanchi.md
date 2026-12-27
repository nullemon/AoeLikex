# Kanchi, the Vegavati and the Palar, about 350

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/kanchi.json`. Used by `kanchi` (js/missions/samudragupta_far.js). Sketch plan with north, scale and tile numbers: [kanchi.jpg](kanchi.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. One tile is about 98 m. The land is flat. The Vegavati runs south of the city, the wide sandy bed of the Palar south of that.

## Sources
- [Samudragupta](https://en.wikipedia.org/wiki/Samudragupta), [Campaigns of Samudragupta](https://en.wikipedia.org/wiki/Campaigns_of_Samudragupta): read.
- A web search on digs in Kanchipuram: people lived here some centuries before our era, between the Palar and its side arm Vegavati. A plan of the town of the fourth century was not found.

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| Kanchi | 12.8370, 79.7050 | 42, 49 | the old town |
| Vegavati, Palar | see the recipe | | courses after the measured heights; they may have moved since |
| Tank | 12.8335, 79.7370 | 69, 27 | a flat basin in the heights. Whether there was a tank in 350 is **not known** |
| Camp, Ugrasena, Hastivarman, Nilaraja | see the recipe | 32, 8; 79, 26; 9, 65; 72, 68 | **guessed** |

## Guessed
The wall, its shape and gates, every house, the fords and roads, all four camps. The Palar is drawn dry, as it mostly is outside the rains.

## The coast road
Kubera of Devarashtra and Dhananjaya of Kusthalapura are two of the twelve kings whom the pillar names. That they come down the coast road to help Kanchi, when the first three kings are decided, is ours, and so are their numbers. In the picture they wear the dress of the King of the Forest.

## Left out
The famous temples: they were built centuries later. The monasteries of the town are not shown, because we do not know where they stood.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 21 by 24 km at the scale of the field. Cut by `python3 tools/geo/bigland.py kanchi`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Palar and Vegavati outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 10, -13; 30 tiles to walk from where the player begins, 75 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round -19, 81; 106 steps on foot from the player's hall, 94 from where he begins.
