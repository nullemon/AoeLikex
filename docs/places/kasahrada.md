# Kasahrada at the foot of Mount Abu, 1178

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/kasahrada.json`. Sketch plan with north, scale and tile numbers: [kasahrada.jpg](kasahrada.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. One tile is about 177 m from north to south; from east to west 147 m, and 267 m in the middle of the plain, which is squeezed to a little more than half. The whole land is 15 by 17.5 km. Nothing is turned round.

## Where was it? The sources disagree
| What is said | By whom |
|---|---|
| At **Kasahrada** | The inscription of Sundha Hill, which praises the Chauhan Kirtipala for this victory (13th century) |
| At a pass called **Gadararaghatta** | Merutunga, *Prabandha-Chintamani*, about 1304 |
| The lord of Abu let the enemy into **a pass** and closed it behind him | *Prabandha-Kosha*, 14th century |
| No place, only "Nahrwala" (Patan), the capital | Minhaj, writing for Delhi in the 13th century |

**Our choice: Kayadra, locally Kyara, a village at the foot of Mount Abu, about 12 km north of Abu Road.** The article on Mularaja II names it as the modern Kasahrada. It also says that it is not certain whether Kasahrada and Gadararaghatta are the same place. An inscription of Dharavarsha himself, dated 1220 of the Vikrama era (1163 or 1164 CE), was found there, so the place existed and belonged to one of the men who fought. The road from Nadol to Patan has to pass between Mount Abu and the hills to the east of it.

**Not certain:** we have no exact coordinates for the village. It is placed where the distance and the words "at the foot of Mount Abu" lead, near 24.58 N, 72.84 E, and may be off by one or two km. We also found nobody who says where Gadararaghatta was. For it we chose the place 6 km further up where the plain is narrowest, between the mountain and a rocky hill.

## Sources
- [Battle of Kasahrada](https://en.wikipedia.org/wiki/Battle_of_Kasahrada), [Naiki Devi](https://en.wikipedia.org/wiki/Naiki_Devi), [Mularaja II](https://en.wikipedia.org/wiki/Mularaja_II), [the second battle, 1197](https://en.wikipedia.org/wiki/Battle_of_Kasahrada_(1197)) (Wikipedia, with Majumdar 1956, Konow 1907, Hooja 2006).
- [Kelhanadeva](https://en.wikipedia.org/wiki/Kelhanadeva): Kelhana and Kirtipala in this battle; Nadol taken by the Ghurids before it (Dasharatha Sharma 1959; R. B. Singh 1964).
- [Paramaras of Chandravati](https://en.wikipedia.org/wiki/Paramaras_of_Chandravati): Dharavarsha of Abu in this battle. [Chandravati](https://en.wikipedia.org/wiki/Chandravati): his town, south of our map.
- [Kayadra stone inscription of Dharavarsha](https://whatisindia.com/inscriptions/paramaras/paramaras-part2/inscriptionsoftheparamarasofchandravati20.html) ("locally Kyara, about 12 km due north of Abu Road"). Read only in the extract of a search engine; the page itself could not be opened from here.
- [Kivarli station](https://en.wikipedia.org/wiki/Kivarli_railway_station): 24.5405, 72.8424, used as a fixed point.

## Coordinates and tiles
| Place | Lat, lon | Tile |
|---|---|---|
| Kayadra (Kyara), about | 24.578, 72.843 | 31, 60 |
| The queen's camp | 24.545, 72.852 | 51, 70 |
| Where the water begins | 24.585, 72.860 | see `WATER` in js/missions/naiki.js |
| Ford at the bend | 24.563, 72.848 | 41, 64 |
| The middle of the plain | 24.603, 72.884 | 36, 33 |
| The narrow way | 24.638, 72.891 | 22, 16 |
| The enemy comes from | 24.672, 72.920 | 15, -7 |

## Real
The steep eastern side of Mount Abu; the plain at its foot; the rocky hill in the east and the edge of the Aravalli hills in the south-east; the course of the West Banas from north-east to south-west; the road from Nadol in the north to Chandravati and Patan in the south. The enemy comes from the north, the army of Gujarat stands in the south. The lords of Nadol, Jalor and Abu fought here.

## Squeezed
The middle of the plain, from east to west. The river is drawn wider than it is, so that its bends can be seen.

## Guessed
The narrow way: in truth about 6 km of open plain lie between the mountain and the hill. We let thick woods on both sides leave only the road and the river bed open. Who stood where. That the upper river bed was dry and water stood only further down: the West Banas does not run all year, but we do not know the month of the battle.

The size of the village: seven houses and a store among fields. It was a village then as now, so it is not drawn as a town.

## Left out, because later
Abu Road and its railway, the highway, the dams, the fields and villages of today. The village had a shrine, as its inscription shows; we do not draw it.

## Free
Trees, houses, tents, wells, carts and animals.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 34 by 44 km at the scale of the field. Cut by `python3 tools/geo/bigland.py kasahrada`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of West Banas and West Banas, dry outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 7 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 20, 144; 86 tiles to walk from where the player begins, 151 from the enemy. 34 of the 625 tiles were too steep and have been levelled.
- **Room for the enemy's camp:** 25 by 25 tiles round 61, 102; 66 steps on foot from the player's hall, 37 from where he begins.
