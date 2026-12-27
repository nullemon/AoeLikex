# Singorgarh and the Jabera pass (Baz Bahadur), between 1555 and 1560

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/bazbahadur.json`. Sketch plan with north, scale and tile numbers: [bazbahadur.jpg](bazbahadur.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. One tile is about 68 m.

**The place of this battle is not known.** Ferishta says only: on the top of a pass, in the neighbourhood of Garha. We chose the pass under the fort of Singorgarh, about 45 km north-north-west of Garha, because
- it lies on the old way from Malwa (Saugor, Damoh) to Garha, and the fort "commands" it (Cunningham, Sleeman);
- the seat of government was there in the days of Durgavati's husband;
- it is a real pass with wooded hills on both sides, as the story needs. The hill of Madan Mahal at Garha has no pass.

## Sources
- [Ferishta, translated by Briggs, volume 4](https://archive.org/download/in.ernet.dli.2015.533858/2015.533858.history-of_djvu.txt), page 167 (read): Gond infantry strongly posted on the summit of a pass, the ambush, the Sultan alone.
- [Cunningham, Archaeological Survey Reports, volume IX](https://zenodo.org/records/1476940/files/ASI%209.pdf), pages 48 to 50 (read): the "great ruined fortress" commands the Jabera pass; the road runs right under its hill; Dalpat Shah enlarged and strengthened it; the old fort "is not of great size"; a stone pillar of 1307 stands on the hill south-east of it; west of it was once a great lake.
- [Sleeman, History of the Gurha Mundala Rajas, 1837](https://archive.org/download/biostor-280267/biostor-280267_djvu.txt), page 627 (read): the fort on the brow of a hill above the pass, halfway between Garha and Saugor.
- [Singorgarh fort](https://en.wikipedia.org/wiki/Singorgarh_fort) (read): watch towers can still be seen; Singrampur is 4 miles away.
- Names and courses of today: OpenStreetMap (map and Nominatim) and a photograph from above, only looked at.

## Coordinates and tiles
| Mark | Lat, lon of the tile | Tile | How we know |
|---|---|---|---|
| Fort | 23.5397, 79.7475 | 48, 74 | OpenStreetMap has the fort at 23.5374, 79.7461 |
| Tank | 23.5368, 79.7472 | 50.3, 78.5 | seen on the photograph from above; its age is not known |
| Pass | 23.5500, 79.7470 | 35, 63.6 | measured; the road of today runs here too |
| West | 23.5485, 79.7260 | 14.4, 87.6 | the way from Jabera and Damoh |
| Singrampur | 23.5481, 79.7928 | 85.7, 17.2 | OpenStreetMap; Cunningham's "Sangrampur" |
| Gap west | 23.5545, 79.7435 | 26.1, 62.2 | measured: a cut in the northern ridge |
| Gap east | 23.5560, 79.7575 | 39.2, 45.6 | measured |
| Village north, south, behind the ridge | 23.5615, 79.7710; 23.5400, 79.7690; 23.5605, 79.7540 | 47.1, 25; 69.7, 51.8; 30.3, 44 | guessed |

## Real
The pass: a straight valley, 600 to 900 m wide, between the hill of the fort and a rocky ridge in the north. The cuts in that ridge. The hollow top of the fort hill, 70 to 90 m above the road, with its rim and its tank. The high table land in the south and in the north.

## Squeezed
The gaps in the ridge are a little wider than they are. Both table lands are closed.

## Guessed
The line of the wall: it follows the rim of the hollow, about 700 by 900 m; we had no plan of the ruins. Both gates: they stand where tracks of today reach the top. Three of the four villages. The woods.

## Where sources differ
Ferishta tells of one battle. Abul Fazl says she fought Baz Bahadur several times and always won. Sleeman says Raja Belo built the fort; Cunningham thinks of Gaj Singh Pratihar, before 1307.

## Left out
The great lake west of the pass (Cunningham: seven miles long, once twenty-eight villages on its bed). Whether it still held water about 1555 is not known. The road and the gardens of today.

## Free
Trees, fields, animals.

## To build
The fort is a place to hold and to gather. The fight is in the pass.

| What | Tiles | Note |
|---|---|---|
| Wall, corner by corner | 45, 69; 51, 69; 51, 73; 54, 73; 54, 81; 49, 81; 49, 82; 42, 82; 42, 73; 45, 73 | rough stone, low; follows the rim |
| West gate | 42, 77 | the way down to the western mouth of the pass |
| South gate | 52, 81 | the way through the ravine to the villages |
| Towers | 45, 69; 51, 69; 54, 73; 42, 82 and beside both gates | watch towers are attested, places guessed |
| House of the Rani | 47, 71.2 | one stone house with a court, small; ours |
| Tank | 50.3, 78.5 | with steps on the north side |
| Store and horses | 45, 77 and 46, 80 | |
| Houses in the fort | round 45, 74 to 49, 76 | 8 to 10; the number is ours for a small garrison |
| Singrampur | 82, 20 to 87, 16, market on the road | 12 to 15 houses, the largest village |
| Other villages | see marks | 5 to 7 houses each, a well, thatched roofs |
| Hidden men, north | 34, 56 (wood on the ridge foot), and behind both gaps | |
| Hidden men, south | 41, 65 (wood under the fort) | |
| Way in for Malwa | from 14.7, 87.3 along the road | |

## What may be fought over, and what not
The pass and the fort. The villages are homes: the Rani visits them, nobody burns them. The stone pillar of 1307 stands on the hill south-east of the fort, outside the open ground; it is a monument and no target. We found no old temple named inside this land.

## The three attacks
The first two attacks have two lines each, the third has three, and Sultan Baz Bahadur comes with the very last. His wound alone decides nothing as long as his army stands; when it is beaten he escapes alone, as Ferishta tells. The number of attacks and lines is ours.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 14.6 by 16.9 km at the scale of the field. Cut by `python3 tools/geo/bigland.py bazbahadur`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 17 by 17 tiles round 95, 2; 85 tiles to walk from where the player begins, 119 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 63, -45; 60 steps on foot from the player's hall, 119 from where he begins.
