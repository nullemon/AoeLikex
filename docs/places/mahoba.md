# Mahoba, about 1182 (chapter `mahoba`)

**Built** on 25 December 2026: recipe `tools/geo/places/mahoba.json`, land `js/lands/mahoba.js`, chapter in `js/missions/prithviraj_early.js`. **(x)** = remembered or seen only as a search extract; read the source before it is relied on.

**Centre** 25.2951 N, 79.8592 E. **Cut** 9.6 km by 11.2 km. **North** points up and to the right (45 degrees), so that the ridge and the wall run along the grid. **Scale** about 113 m to a tile, nothing squeezed. Heights and tiles side by side: `plan-prithviraj.png`, made with `tools/geo/land.py`.

## What is known
- Heights: open terrarium tiles (SRTM), zoom 13, measured on 25 December 2026. They show a flat plain at 195 to 210 m, falling gently to the north-east, with bare rocks standing in it, and two narrow ridges from west to east at 25.289 N, 10 to 45 m high, with a gap at 79.866 E. South of the gap rises a hill of about 300 m (Gokhar hill).
- Four level surfaces in the heights are lakes. Which is which follows from the descriptions, not from a named map (**to be checked**): Kirat Sagar 25.297, 79.860; Madan Sagar 25.284, 79.867, south of the gap; Vijay Sagar 25.296, 79.912, about 4 km east; Rahila Sagar 25.267, 79.846.
- All are older than 1182: Rahila Sagar about 900, Vijay Sagar about 1035-60, Kirat Sagar about 1060-1100 with embankments of granite steps, Madan Sagar 1128-65 (x: [Mahoba district](https://www.indianetzone.com/mahoba_district), [Bundelkhand circuit](https://bundelkhand.in/node/1901); reign dates in [Chandelas](https://en.wikipedia.org/wiki/Chandelas_of_Jejakabhukti)).
- Cunningham writes: "The fort of Mahoba, if fort it be, consists of a long wall running chiefly along the crest of the hills on the north bank of the Madan Sagar", built from older pieces (Reports of the Archaeological Survey, seen only as an extract from [Google Books](https://books.google.com/books/about/Archaeological_Survey_of_India_Reports.html?id=RN9f0P2OKbQC), x). So the wall we know about may be younger than 1182. **Its shape, its length and its gates are guessed by us**; archive.org could not be reached.
- Songs place a fight at Kirat Sagar at the Kajli festival. That is the ballad (*Alha-Khand*), a legend.

## In tiles
| Place | Lat, lon | Tile |
|---|---|---|
| Home, the west | 25.288, 79.820 | 1, 43 |
| Semra | 25.305, 79.836 | 15, 26 |
| Pachar | 25.316, 79.853 | 31, 16 |
| Ichhawar | 25.274, 79.834 | 14, 57 |
| Charkhari | 25.2665, 79.8625 | 39, 64 |
| Field | 25.3115, 79.8715 | 47, 20 |
| Kirat Sagar | 25.2972, 79.860 | 37, 34 |
| Madan Sagar | 25.2842, 79.8675 | 43, 47 |
| Vijay Sagar | 25.2962, 79.9124 | 83, 35 |
| Rahila Sagar | 25.2674, 79.8457 | 24, 63 |
| Gokhar hill | 25.2785, 79.8585 | 35, 52 |
| Wall on the ridge | 25.2895, 79.8755 | 47 to 61, 36 to 43 |
| Old town, no wall | 25.2965, 79.8745 | 50, 31 |

## How the chapter fits
Two roads lead from the west: the northern one past Semra and Pachar, the longer southern one past Ichhawar, Rahila Sagar and Charkhari, round Gokhar hill. Both come to the plain between Kirat Sagar and the town. There Udal attacks first; then the men drink at Kirat Sagar, the second column catches up, Udal comes back from the north; then Alha's foot, a pause, and Alha himself with the guard of the town. The way back leads through the villages to the western edge. The river of the first version is gone: there is none here.

- **Real:** the lakes, ridge, gap, Gokhar hill, the flat plain, granite, old town and fort beside Madan Sagar.
- **Squeezed:** no distance. Kirat Sagar, Madan Sagar and Vijay Sagar are drawn 1.4 times as wide as the water in the heights, so that they read as lakes; how far they reached in 1182 is not known. Houses, walls and men are far larger than the scale, as everywhere in the game.
- **Guessed:** the way the army came, the battlefield, the exact walls, the villages (names from inscriptions of Paramardi, but not from these spots; Charkhari really lies about 17 km to the north-west).
- **Free:** the woods (the thick one between the two roads is there for the game), fields, animals.
- **Left out:** Mughal and later tombs and mosques, the railway and today's town; the temple in Madan Sagar is only mentioned.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 24 by 28 km at the scale of the field. Cut by `python3 tools/geo/bigland.py mahoba`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round -19, 63; 28 tiles to walk from where the player begins, 85 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 42, 110; 80 steps on foot from the player's hall, 84 from where he begins.
