# Narrai, the night and the second day, 24 June 1564

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/narrai2.json`. Sketch plan with north, scale and tile numbers: [narrai2.jpg](narrai2.jpg) (left: the measured ground; right: the land of the game).

The same ground as in [narrai.md](narrai.md), which also says why it is here; a closer cut round the gap. North is up on the screen. One tile is about 55 m.

## Sources
As in [narrai.md](narrai.md), and:
- [Akbarnama, volume II, translated by Beveridge](https://archive.org/download/in.ernet.dli.2015.82733/2015.82733.Akbar-Nama-Vol-Ii_djvu.txt), pages 329 to 331 (read): the council in the evening; "Asaf Khan came with his artillery and fortified the entrance to the pass"; the battle inside the hills until the third watch of the day; the wounded son brought to a quiet place; 300 men left.
- [Sleeman, History of the Gurha Mundala Rajas, 1837](https://archive.org/download/biostor-280267/biostor-280267_djvu.txt), page 629 (read): the river behind her could not be crossed; graves "from that of the queen all the way back to the bed of the river".
- Paintings of the battle, [IS.2:35-1896](https://collections.vam.ac.uk/item/O9723/rani-durgavati-painting-kesav) and [IS.2:36-1896](https://collections.vam.ac.uk/item/O9721/) (seen): rocks above, a small rocky river below. The fort in them is not told of in the text.

## Coordinates and tiles
| Mark | Lat, lon of the tile | Tile | How we know |
|---|---|---|---|
| Mouth | 23.0312, 79.9908 | 41.3, 52.4 | measured |
| Tomb | 23.0290, 79.9925 | 46.7, 53.3 | Sleeman; exact spot guessed |
| Narrai | 23.0190, 79.9935 | 62.3, 66.3 | guessed on the open ground |
| Guns west | 23.0325, 79.9890 | 37, 53 | guessed, at the entrance |
| Guns east | 23.0325, 79.9922 | 41.3, 48.7 | guessed, at the entrance |
| Camp of Asaf Khan | 23.0455, 79.9835 | 11.1, 41.7 | guessed, on the plain by Barha |
| Barha | 23.0427, 79.9866 | 19.2, 41.6 | OpenStreetMap |
| Saddle | 23.0295, 80.0105 | 69.9, 28.7 | measured |
| West hill, East hill | 23.0245, 79.9835; 23.0315, 80.0010 | 41.2, 71.7; 54.4, 38.5 | measured |

## Real
The gap, both hills, the stream behind the camp, the small rock in the valley, the saddle in the east.

## Squeezed
The stream is drawn 2 tiles wide. The gap is about 5 tiles wide.

## Guessed
Both camps, the places of the guns, the fords (67, 77 and one in the west), the woods. **The path over the saddle** from the valley to the enemy's camp is ours: the ground allows it, no source tells of it. It gives the night attack a second way.

## Where sources differ
The rising river is only in Sleeman's story, 270 years later. A mission may close the ford at 67, 77 in the morning for it, and should then say that it is told, not certain.

## Left out, free
As in [narrai.md](narrai.md).

## To build
| What | Tiles | Note |
|---|---|---|
| Village Narrai | houses at 59, 64 and 65, 63, well 59, 68 | 10 to 12 houses, number ours |
| Council fire | 63, 67 | the evening of the first day |
| Camp of the Rani | 61, 71 | tents, 20 to 25 cooking fires |
| Elephants, Sarman among them | 67, 67 | near water |
| Where her son fights | 55, 60 | between camp and gap |
| Way to safety | ford 67, 77, then 73, 81 and the road south | he later reached Chauragarh |
| Guns | 37, 52.9 and 41.3, 48.7; a third at 39, 51 | 3 to 6 bronze guns; number not known. In the night they are still on the road at -2, 25 |
| Low bank of earth and carts before the guns | from 39, 55 to 45, 50 | "fortified"; form guessed |
| Asaf Khan's tent | 11, 41 | red and white tents around it, about 20 |
| Horse lines, gun oxen | 5, 39 and 8, 36 | oxen are never a target |
| Outposts in the night | 27, 46 and 64, 20 | ours |

## What may be fought over, and what not
Guns, camps, gap. Not the villages of Narrai and Barha. No old temple is known to us here. The place of the later grave (46.6, 53.3) should stay free of buildings: many people honour the Rani there today.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 11.7 by 13.5 km at the scale of the field. Cut by `python3 tools/geo/bigland.py narrai2`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of stream of Narrai outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 93, 128; 75 tiles to walk from where the player begins, 134 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 20, 121; 80 steps on foot from the player's hall, 72 from where he begins.
