# Panipat, 5 November 1556

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/panipat1556.json`. Used by `panipat_vanguard` (js/missions/akbar.js). Sketch plan with north, scale and tile numbers: [panipat1556.jpg](panipat1556.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. One tile is about 66 m. Samrat Hemu comes from the south (Delhi), the vanguard stands in the north, the town of Panipat lies in the south-east. The Yamuna flows some kilometres farther east and is not on this land.

## Sources
- [Second Battle of Panipat](https://en.wikipedia.org/wiki/Second_Battle_of_Panipat): read. Place, order of the armies, the guns taken before the battle, the elephants on both wings, the deep ravine before the centre, the ride round to the back, the arrow.
- [Hemu](https://en.wikipedia.org/wiki/Hemu): read. His life, the 22 battles, Delhi, his title, what Abu'l-Fazl and Arif Qandhari wrote, the memorial.
- Both pages rest on Sarkar, *Military History of India*, and Chandra, *Medieval India*. We have not read these books.

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| Panipat | 29.3915, 76.9745 | 95, 54 | the mound of the old town, measured: it is the only real height here |
| Vanguard | 29.4215, 76.9655 | 50, 28 | where the player begins. Guessed |
| Centre | 29.4165, 76.9600 | 50, 40 | behind the ravine. Guessed |
| Ravine | 29.4215, 76.9455 to 29.4060, 76.9690 | 29, 49 to 72, 43 | told by the sources, **place guessed** |
| Hemu | 29.3945, 76.9480 | 64, 78 | his centre. Side known, place guessed |
| HemuLeft, HemuRight | 29.4030, 76.9290 and 29.3990, 76.9630 | 34, 88 and 74, 57 | his wings, under Ramya and Shadi Khan Kakar. Sides known, places guessed |
| Guns | 29.3835, 76.9610 | 91, 78 | they travelled ahead of him with few guards. Place guessed |
| Rear | 29.4400, 76.9680 | 31, 3 | road to the camp of Akbar and Bairam Khan, eight miles behind |
| Delhi | 29.3720, 76.9800 | 124, 72 | road to Delhi |

## Real
A plain without hills. The mound of Panipat. The road from Delhi through the town to the north.

## Squeezed
The guns were taken before the day of the battle, probably several kilometres away. In the game this is the first minute.

## Guessed
Everything about the place of the ravine. Modern fields have levelled the ground, and the heights show no ditch of that depth. We draw it with water at the bottom, which is possible a few weeks after the rains but not told. Fields, wells and houses are invented.

## In the game
His four guns, eleven buildings of the town where nobody fights, his camp. The ravine cannot be crossed; both ends are open.

## Left out
The number of men (10,000 to 30,000 against 30,000 riders and 500 elephants), the armour of the elephants, the memorial of today, and the death of Samrat Hemu, which is told in one sentence in the afterword and not shown.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 14.0 by 16.2 km at the scale of the field. Cut by `python3 tools/geo/bigland.py panipat1556`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 89, -11; 55 tiles to walk from where the player begins, 100 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 145, 46; 80 steps on foot from the player's hall, 102 from where he begins.
