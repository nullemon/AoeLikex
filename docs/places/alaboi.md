# The plain of Alaboi, about 5 August 1669

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/alaboi.json`. Sketch plan with north, scale and tile numbers: [alaboi.jpg](alaboi.jpg) (left: the measured ground; right: the land of the game).

North is up. One tile is about 77 m. The player comes from the lower right, through the narrow way between hill and river; the Mughal camp lies at the top. The wider country is in [earthwall.md](earthwall.md).

**The exact place of the battle is not known.** The names agree with this plain, and nobody has dug here.

## Sources
- [S. K. Bhuyan, Lachit Barphukan and His Times](https://archive.org/download/in.ernet.dli.2015.528968/2015.528968.lachit-barphukan_djvu.txt) (1947): read, pages 63 to 71. "Near Alaboi Hill in the vicinity of Dalibari", a vast plain before the Mughal camp, "the level lands touched the Brahmaputra on one side and the Sesa river on the other"; the fight on the plains south of the hill; the four lines, the trenches, the second attack while the Ahoms went home.
- [Battle of Alaboi](https://en.wikipedia.org/wiki/Battle_of_Alaboi): read. The date.
- [The Assam Tribune, Moidams believed to be of Alaboi martyrs](https://assamtribune.com/moidams-believed-to-be-of-alaboi-martyrs-discovered): read. Hundreds of small mounds near Posoria village in the Dadara area, on Molong Pahar in the Sitalabari forest. People there say that they are the graves of the fallen. Not dug.
- [Kamrup district](https://kamrup.assam.gov.in/about-us/battle-alaboi-and-saraighat) **(x)**: "Alaboi near present day Dadara, Village-Pacharia".
- [E. Gait, A History of Assam](https://archive.org/download/historyofassam00gait/historyofassam00gait_djvu.txt) (1906): read, a defeat of 1669 near Sessa, with the loss of the ships, and Lachit severely blamed. Whether this is Alaboi is not clear.
- Today's map (OpenStreetMap) and a photograph from above, taken in the dry season: looked at only, for the banks, the sand and the hills. Coordinates of temples and stones: OpenStreetMap and [Wikidata](https://www.wikidata.org/).

## Coordinates and tiles
| Mark | Lat, lon of the tile | Tile | How we know |
|---|---|---|---|
| Alaboi hill | 26.2425, 91.6515 | 58, 24 | **guessed**: the northernmost of the three small hills north-east of Dadara; it is wooded today |
| Mughal camp | 26.2385, 91.6440 | 55, 35 | "near Alaboi Hill"; exact place guessed |
| Dadara | 26.2179, 91.6258 | 60, 73 | today's village, OpenStreetMap |
| Trenches | 26.2130, 91.6410 | 79, 64 | **guessed**, where the plain narrows towards the way home |
| The narrow way | 26.1914, 91.6452 | 105, 82 | foot of the ridge at the river, measured |
| The bank | 26.1868, 91.6640 | 127, 69 | Ahom line at Sarai, see earthwall.md |
| Molong mounds | 26.2345, 91.6530 | 68, 31 | **guessed** near the wooded hills; the article gives no coordinates |

## Real
The plain, as flat as a table, the ridge of Agyathuri in the east, the three small hills in the north, the Sesa with its bends, and the narrow way of about 400 m between ridge and river: the only road home. This fits the words of the sources better than any other plain we looked at.

## Squeezed
Nothing. The Sesa is 20 to 40 m wide in truth and is drawn wider, or its bends would vanish.

## Guessed
- **The Brahmaputra.** Below the rocks it wanders. We took today's northern bank and filled the sands, because in August the river is at its highest. In 1669 the bank may have lain elsewhere by a kilometre and more.
- The Sesa in today's bed; its four fords.
- That the rice stood in water. In August it does; how much, and how it hindered the horses, no source tells.

## Where sources differ
- 5 August (Wikipedia) or no day at all (Bhuyan); one report names the 14th **(x)**.
- Ten thousand dead is the number of the Assamese chronicles only.
- Madanavati: Assamese chronicles only.
- The present town of Dalbari lies 30 km farther to the north-west. "Dalibari" of the chronicle was near the front and is not that town, as far as we can see.

## Left out
Roads and villages of today, the great sands of the dry season.

## Free
Trees, animals, wells.

## To build
Walls: none, but the end of the Ahom line at the lower right.

| What | Tiles | Note |
|---|---|---|
| Ahom line with gate | from 124, 64 to 127, 76, gate at 126, 69 | bank of earth; who comes through is safe |
| Four Ahom lines | at 73, 58; 74, 60; 77, 61; 78, 64 | the chronicle counts four; the first men wear the white of Brahmins, as a trick |
| Trenches | 69, 71 to 81, 59, and a second row 82, 77 to 91, 65 | dug by the player; pointed bamboos in them |
| Lachit's place | 94, 73 | watched from a distance, behind screens |
| Mughal camp | round 55, 36 | about 12 tents, Ram Singh's red tent, his elephant, drum house |
| Horse lines | 50, 42 and 63, 39 | |
| Guns | 54, 45 | three light guns; not told for this day |
| Boats of the Ahoms | on the water at 89, 89 | "a detachment of Assamese soldiers" stopped riders at the river |
| Dadara | 60, 73 | 7 houses of bamboo and thatch; the people have left |

## What may be fought over, and what not
Fought over: the plain, the trenches, the road home. Never a target: the village, its rice, the hill of the **mounds** (68, 30), which people of today honour as graves: in the game of 1669 there are none yet, only wood.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a medium land of 35,216 tiles, about 13.4 by 15.5 km at the scale of the field. Cut by `python3 tools/geo/bigland.py alaboi`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Brahmaputra and Sesa and south water outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 6 small villages, which have no names because they are invented.
- **Room for a base:** 17 by 17 tiles round 144, 54; 24 tiles to walk from where the player begins, 118 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 62, -38; 138 steps on foot from the player's hall, 148 from where he begins.
