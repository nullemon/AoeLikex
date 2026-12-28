# Udayagiri: the eastern side of the fort hill, 1513 to 1514

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/udayagiri.json`. Used by `udayagiri` (js/missions/krishnadevaraya_sieges.js). Sketch plan with north, scale and tile numbers: [udayagiri.jpg](udayagiri.jpg) (left: the measured ground; right: the land of the game).

**North is to the right.** One tile is about 45 m; the land is 5 by 5.8 km. The plain with the town lies below on the screen (east), the hill and the fort above (west).

## Why this side
The town of Udayagiri lies east of the hill, and the camp of a besieger who came from the south-west through Gooty and Gandikota and wanted the town and its water would lie there. Wikipedia says that the fort could be entered only by "a jungle track in the east side and a pathway on the west side". The game shows the eastern side: the plain, the scarp, and the top of the hill.

## Sources
- [Udayagiri, Andhra Pradesh](https://en.wikipedia.org/wiki/Udayagiri,_Andhra_Pradesh): read. 14.8667, 79.3167 (the town). The fort "inaccessible on most sides", the two ways in, a siege of 18 months; the hill "of 1000 feet height" west of the town, thirteen strongholds, eight on the hill and five below; cliffs "in places nearly 1,000 feet high".
- [Prataparudra Deva](https://en.wikipedia.org/wiki/Prataparudra_Deva): read. The garrison of 10,000 foot and 400 horse under Tirumala Routaraya, uncle of the king of Odisha; "Vijayanagara forces had to cut the rocky boulders and build paths through the surrounding hills"; no help reached the fort; it gave up in 1514.
- [Krishnadevaraya](https://en.wikipedia.org/wiki/Krishnadevaraya): read. The siege began in 1512 and "lasted for a year before the Gajapati army disintegrated due to starvation".
- The chronicle of Fernão Nuniz in R. Sewell, [A Forgotten Empire](https://www.gutenberg.org/ebooks/3310): used by the writer of the story (boulders broken, roads made where one man could walk; hunger, then force). That site was closed to the builder of the land, who has it only through the two pages above.
- The page "Udayagiri Fort" of Wikipedia did not answer (too many requests) and was not read.

## Coordinates and tiles
| Mark | Lat, lon | Height | Tile | How we know |
|---|---|---|---|---|
| Fort, on the top | 14.8723, 79.2707 | 830 m | 31, 23 | measured: the flat top of the hill; where the walls ran on it is guessed |
| Gate | 14.8680, 79.2734 | 866 m | 28, 35 | guessed |
| Small door of the fort (north) | 14.8763, 79.2728 | 814 m | 41.5, 19.5 | invented |
| Camp of Emperor Krishnadevaraya | 14.8688, 79.3031 | 183 m | 79, 83 | guessed: the plain between the hill and the town |
| Foot of the new road | 14.8660, 79.2923 | 213 m | 56, 70 | ours |
| The five bends of the new road | 14.8596, 79.2887 to 14.8602, 79.2758 | 265 to 663 m | 39, 75; 47.5, 55.5; 27, 65; 36, 46; 18.5, 52.5 | ours |
| Gully path, lower end | 14.8873, 79.2851 | 225 m | 81, 21 | measured gully, the path in it invented |
| Ridge path | 14.8861, 79.2695 | 536 m | 53, -3 | measured spur, the path on it invented |

## Real
The hill: its height (the plain at 155 to 215 m, the top at more than 800 m, the highest point of the box 907 m), the scarp of about 600 m that faces east, the flat top, the gullies and the spur in the north. The plain in the east.

## Squeezed
Nothing in the plan: the box is cut as it is measured. But the new road climbs 650 m in six straight pieces; a real road would need many more bends. The six rocks stand for a year of work.

## Guessed
Where the camp stood. Where the walls and the gate were in 1513; the fort of the game is a plain square of walls on the top, with a gate towards the road and a small door to the north. What stood inside. The old path "one man wide" is not drawn; the story speaks of it.

## Ours (invented for the game)
The course of the new road and its six rocks. The stones rolled from above. The two paths in the north by which grain is carried in, and the carriers themselves. That hunger decides how many stand at the gate in the end: Nuniz says that the fort could be taken only by hunger and then that it was taken by force, and so there is always a fight at the gate, small if the fort is hungry. It has two parts: first the men of the gate, then Tirumala Rautaraya with the last of them.

## Left out
The town of Udayagiri and its walls east of the camp (just outside the box). The temple on the hill, from which the Emperor took an image to his capital: no temple is a target or stands in the fighting, and the true story tells it in one sentence. The mosque and the tombs on the hill are later. The western way up.

## After the second reader (26 December 2026)
From `docs/writing/REVIEW-krishnadevaraya.md`, which names the books and pages.
- **The prisoner:** the stone at Udayagiri names Tirumala Rautaraya, the paternal uncle of the king of Odisha, who commanded the fort (*Nellore Inscriptions* III, Udayagiri no. 40, p. 1383); the emperor's own poem says that this uncle laid his turban at his feet (*Further Sources of Vijayanagara History* I pp. 202–203). The aunt is Nuniz alone (Sewell p. 317). The true story now names the uncle first.
- **How long:** about January 1513 to June 1514, a year and a half (*Further Sources* I pp. 201–202).
- **How it fell** is told in four ways: hunger and then force (Nuniz), surrender while still full of food (*Rayavachakamu*), a man named Rangapati over the northern wall (a kaifiyat, *Further Sources* III pp. 107–108), assault (Aiyangar).
- **The image** was set up at Vijayanagara on 16 February 1515 by the reader's reckoning from the stone (*Annual Report 1908–09* pp. 176–179). The temple still stands at Hampi, damaged: 15.330 N, 76.460 E.
- **The village of Udayagiri** lies at 14.8792 N, 79.3006 E (OpenStreetMap), about 2 km from the point used here. The land of the game has not been changed for this.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 9.7 by 11.2 km at the scale of the field. Cut by `python3 tools/geo/bigland.py udayagiri`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 112, 109; 44 tiles to walk from where the player begins, 154 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 112, 12; 97 steps on foot from the player's hall, 85 from where he begins.
