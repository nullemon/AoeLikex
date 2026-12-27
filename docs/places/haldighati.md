# Haldighati, 18 June 1576

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/haldighati.json`. Sketch plan with north, scale and tile numbers: [haldighati.jpg](haldighati.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. One tile is about 71 m. Nothing is squeezed.

## Sources
- [Battle of Haldighati](https://en.wikipedia.org/wiki/Battle_of_Haldighati) and [Haldighati](https://en.wikipedia.org/wiki/Haldighati) (Wikipedia): the pass, the bodies of both armies, Badayuni's account, coordinates of the pass.
- [Balicha](https://mapcarta.com/32846594), [Sema](https://mapcarta.com/32846584) (Mapcarta); [Chetak's memorial](https://yappe.in/rajasthan/balicha/chetak-samadhi-haldighati/752667); [Rakt Talai](https://www.tripadvisor.in/Attraction_Review-g1162444-d1221317-Reviews-Rakht_Talai_Haldighati-Nathdwara_Rajsamand_District_Rajasthan.html), 500 m from Khamnor; [Molela](https://molelaterracotta.com/contact-molela-terracotta/) on the Banas. These are listings, not surveys: right to a few hundred metres.
- [Man Singh's way](https://rajras.in/ras/pre/rajasthan/history/medieval/mewar-guhil-sisodia-dynasty/): Mandalgarh, Molela, Khamnor.

## Coordinates and tiles
| Place | Lat, lon | Tile |
|---|---|---|
| Haldighati, the narrow place | 24.8922, 73.6978 | 46, 67 |
| Northern mouth of the pass | 24.9020, 73.7000 | 37, 54 |
| Balicha | 24.8868, 73.6927 | 46, 78 |
| Rakt Talai | 24.9188, 73.7184 | 37, 17 |
| Khamnor | 24.9235, 73.7205 (Mapcarta: 4 km east of Sema) | 34, 9 |
| Molela | 24.9390, 73.7295 | 26, -17 |

## Real
The ridge and the only easy gap through it; the plain of Khamnor in the north; the Banas, which comes from the west, bends up to the ridge and leaves to the east; Man Singh's camp at Molela beyond the river; Pratap's coming out of the pass; the fight that goes from the mouth of the pass to Rakt Talai; his way back through the pass to Balicha. The yellow earth.

## Guessed
The bed of the Banas is where the ground gathers water today, not where a source of 1576 puts it. It was June, before the rain: we make it narrow, with four fords. Where each body stood: we know their order, not their places. Badshahi Bagh lies on the plain before the pass; we have no coordinates and do not name it.

## Left out, because later
The road through the cutting, the museum, the memorials, reservoirs.

## Free
Trees, and the houses of Khamnor: nine, between the river and the plain where the fight ends. We found no plan of the village. Nobody attacks them.

## The course of the fight
Three groups stand in front, and Man Singh with the centre behind them. The Sayyids of Barha do not run with the others: that they held firm is told of the day; where they stand here is ours. After the drums come three columns, each in two lines: the rear guard, the reserve under Madho Singh, and Man Singh with the centre. The way home through the pass opens when the last line has come and fought. The numbers, the rests between the columns and the fresh men of Mewar are ours.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 15.2 by 17.4 km at the scale of the field. Cut by `python3 tools/geo/bigland.py haldighati`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Banas outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base for `haldighati`:** 25 by 25 tiles round -4, 78; 52 tiles to walk from where the player begins, 107 from the enemy.
- **Room for a base for `haldighati_amber`:** 25 by 25 tiles round 33, -39; 25 tiles to walk from where the player begins, 95 from the enemy.
- **Room for the enemy's camp for `haldighati`:** 25 by 25 tiles round 1, -22; 108 steps on foot from the player's hall, 90 from where he begins.
- **Room for the enemy's camp for `haldighati_amber`:** 25 by 25 tiles round 89, -39; 65 steps on foot from the player's hall, 80 from where he begins.
