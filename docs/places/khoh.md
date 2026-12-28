# Khoh and the valleys of the forest kings, about 345

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/khoh.json`. Used by `forestkings` (js/missions/samudragupta_far.js). Sketch plan with north, scale and tile numbers: [khoh.jpg](khoh.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. One tile is about 115 m. The plain lies on the right, the plateau west of Unchehara (Satna district, Madhya Pradesh) on the left, and its valleys open towards the plain.

## Sources
- [Parivrajaka dynasty](https://en.wikipedia.org/wiki/Parivrajaka_dynasty): read. Plates found at Khoh; Hastin about 475 to 517; the eighteen forest kingdoms, whose place is uncertain, most likely in the Vindhya region.
- [Campaigns of Samudragupta](https://en.wikipedia.org/wiki/Campaigns_of_Samudragupta): read. The forest kingdoms around Dabhala, near Jabalpur.
- A web search gave Khoh as a village about 3 km south-west of Unchehara (24.3933, 80.7853). No exact coordinates of Khoh were found.

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| Khoh | 24.3830, 80.7630 | 86, 26 | from distance and direction to Unchehara; a few hundred metres uncertain |
| Spring, Bamboo, Elephants, Bow, Rock | see the recipe | 55, 66; 35, 40; 31, 11; 100, 81; 50, 95 | valleys measured, villages **guessed** |

## Real
The plateau, every valley and spur, the two streams in their valleys.

## Guessed
All villages and all paths over the ridges. Both streams are drawn as dry beds.

## Left out
Later temples and forts of the region. Nothing of them stood in 345.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 25 by 28 km at the scale of the field. Cut by `python3 tools/geo/bigland.py khoh`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of the northern stream and the stream of the long valley outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 97, -3; 34 tiles to walk from where the player begins, 117 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 27, -30; 81 steps on foot from the player's hall, 82 from where he begins.
