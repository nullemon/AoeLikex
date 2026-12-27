# Khatoli, 1517

**Which Khatoli it was is disputed.** We chose one of several villages of this name; see "Where sources differ".

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/khatoli.json`. Sketch plan with north, scale and tile numbers: [khatoli.jpg](khatoli.jpg) (left: the measured ground; right: the land of the game).

North is up. One tile is about 55 m.

## Sources
- [Sarda, Maharana Sanga](https://archive.org/download/maharanasangahin00sardrich/maharanasangahin00sardrich_djvu.txt), page 56: read. "Near the village of Khatoli on the borders of Haravati"; two pahars, five hours; a Lodi prince taken; the arm and the arrow.
- [Tod, Annals of Mewar](https://archive.org/download/annalsantiquitie01jame/annalsantiquitie01jame_djvu.txt): read. He writes Ghatolli and names it beside Bakrole; he does not say where it lies.
- [Rana Sanga](https://en.wikipedia.org/wiki/Rana_Sanga), Wikipedia: read. Khatoli on the border of Hadoti.
- (x) [Battle of Khatoli](https://en.wikipedia.org/wiki/Battle_of_Khatoli) and [the page of rajras.in](https://rajras.in/battle-of-khatoli/): not opened; only what a search showed of pages on this battle, namely "present-day Lakheri" and "District Bundi".
- Nominatim and OpenStreetMap: the villages called Khatoli and where they lie.

## Coordinates and tiles
| Mark | Lat, lon of the tile | Tile | How we know |
|---|---|---|---|
| Khatoli | 25.8712, 76.0712 | 62, 56 | the village of today in Uniara Tehsil, Tonk; Nominatim |
| Sanga | 25.8610, 76.0475 | 46, 102 | guessed; Chittor lies to the south-west |
| Banner | 25.8655, 76.0545 | 48, 86 | guessed; where Mewar draws up |
| Ibrahim | 25.8860, 76.0850 | 59, 17 | guessed; on the low rise to the north-east, towards Agra |
| Afghans | 25.8810, 76.0790 | 58, 32 | guessed; where the riders of Delhi draw up |
| Nala | 25.8797, 76.0625 | 38, 55 | the stream bed west of the village; measured, dry outside the rains |
| Pagra | 25.8725, 76.0400 | 19, 95 | village of today |
| Gangli | 25.8465, 76.0610 | 84, 105 | village of today |
| MewarRoad | 25.8560, 76.0400 | 43, 118 | direction only |
| DelhiRoad | 25.8900, 76.0868 | 55, 9 | direction only |

## Real
A wide, nearly flat plain, 270 to 296 m high. Two low rises, one in the south-west and one in the north-east, with a shallow hollow between them, in which the village stands and the water runs off to the north-west. No hill, no river. The border of Bundi, that is of Haraoti, runs two to three kilometres south-west of the village today.

## Squeezed
Little. The rises are so flat that one hardly sees them; the two camps stand about four and a half kilometres apart.

## Guessed
- That the battle was here at all.
- Where the two armies stood, and from where they came. Only the directions of Chittor and Agra speak for it.
- The month. The streams are drawn dry, as they are most of the year.
- That the village was there in 1517, and how big it was.

## Where sources differ
**The owner chose the village by Lakheri (25 December 2026).** The dispute itself is still open:
- **Khatoli by Lakheri**, 61, 55 (Uniara Tehsil, Tonk): on open ground beside the border of Bundi. Pages of today name Lakheri. This is the one we drew: it fits "on the border of Haraoti" and the open field of the story best.
- **Khatoli by the Parbati**, 25.6799, 76.4755 (Pipalda Tehsil, Kota): a bigger place, 45 km to the south-east, on the high bank of a broad river, also on the edge of Haraoti, and nearer the road from Agra and Gwalior. It is just as possible.
- Another account puts the battle near Gwalior; Tod's spelling is Ghatolli, which some take for another place.
- The year is 1517 with most, 1518 with some.

## Left out
The road SH 29, power lines, pumps and the many wells of today.

## Free
Trees, woods, fields, animals.

## To build
| What | Tiles | Note |
|---|---|---|
| Walls, gates, towers | none | open field |
| Khatoli | 61, 55, within 6 tiles: 10 houses of mud and straw, two lanes | number ours |
| Well and pond of the village | 65, 55 and 61, 61 | guessed; no source |
| Pagra and Gangli | 19, 94 and 83, 104: 4 huts each | number ours |
| Sanga's camp | 45, 100: 12 tents, horse lines, a forge, a healer's tent at 45, 105 | the healer's tent matters: here his arm is cared for |
| Ibrahim's camp | 58, 16: 14 tents, the largest white and blue, elephants at 63, 15 | elephants are usual for Delhi; no source names them for this day |
| Lines of battle | Mewar from 38, 85 to 58, 85; Delhi from 49, 32 to 67, 32 | guessed |
| Cannon, boats | none | an older book speaks of a cannonball; Sarda has a sword. No gun is shown |

## What may be fought over, and what not
Fought over: the open ground and the two camps. Never a target: Khatoli, Pagra and Gangli, their people, wells and fields. No temple, mosque or tomb is drawn, as we know of none for that time.

## In the game
The battle is `khatoli` in `js/missions/sanga.js`. Four attacks come from the north-east: riders at the banner, riders round both wings, foot soldiers with bows, and at last the Sultan with an elephant. Each attack comes in two or three lines, with a rest after it, and the Sultan is not driven off before all of them have come. Then a Lodi prince covers his way, and he is taken prisoner (Sarda, page 56; his name is not known to us, so the game gives none). The one idea: when Maharana Sanga is badly hurt he does not fall but loses something for good, first the arm, then the leg, and for a minute his men fight harder. A third time he dies. If he stays far away, his men lose heart. Whoever goes to the Sultan's camp too early meets his guard, and the next men come at once.
- Ours: the number of attacks and lines, the fresh men of Mewar who come up between them, that the prince stayed behind to cover the Sultan, and that wounds make the men fight harder.
- The village has ten houses, spread wider than in the list, so that soldiers can walk between them. Maharana Sanga keeps his wounds in all later chapters: a weaker blow.
- Horseman, king and Sultan wear figures that the game already had.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 11.7 by 13.5 km at the scale of the field. Cut by `python3 tools/geo/bigland.py khatoli`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of dry stream outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round -10, 90; 60 tiles to walk from where the player begins, 101 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round -15, 12; 80 steps on foot from the player's hall, 98 from where he begins.
