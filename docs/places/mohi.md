# Mohi, autumn 1577

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/mohi.json`. Sketch plan with north, scale and tile numbers: [mohi.jpg](mohi.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. Around Mohi one tile is about 100 m.

## Sources
- [Mohi](https://www.tripmondo.com/india/rajasthan/rajsamand/mohi/) (place and coordinates; a second listing puts it 6 km further west); [Maharana Pratap](https://en.wikipedia.org/wiki/Maharana_Pratap) (Wikipedia): the post at Mohi and its recovery. More on the garrison and Mujahid Beg: docs/campaigns.md, section 5.

## Coordinates and tiles
| Place | Lat, lon | Tile |
|---|---|---|
| Mohi | 25.0400, 73.9570 | 36, 36 |
| Hills of Rajnagar | 25.0720, 73.8780 | western edge |
| Pratap's hiding place | guessed | 5, 58 |

## Real
A flat plain; the Banas close by in the south-east, flowing to the north-east; the low hills of Rajnagar in the west. The columns leave to the north-east, towards Ajmer.

## Squeezed
The 6 km of plain between Mohi and the hills have about a third of their room, and so has the country east of the river.

## Guessed
The bed of the river is that of today, the fords are ours. The stockade, where the columns camped, and the wood in the west.

## Left out, because later
The lake of Rajsamand and its dam (17th century), Nathdwara (17th century), Kankroli's temple.

## Free
Trees, fields, and the houses of the village: three inside the stockade, three before it on the west. We found no plan. Nobody attacks the ones before it.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 60 by 25 km at the scale of the field. Cut by `python3 tools/geo/bigland.py mohi`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Banas outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round -5, 86; 32 tiles to walk from where the player begins, 67 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 73, 91; 80 steps on foot from the player's hall, 82 from where he begins.
