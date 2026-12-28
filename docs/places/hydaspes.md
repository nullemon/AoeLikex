# The Hydaspes, 326 BCE (chapter `hydaspes`)

Real ground from Haranpur to Jalalpur Sharif on the Jhelum, Punjab, Pakistan. Built 25 December 2026. Recipe: `tools/geo/places/hydaspes.json`; battle: `js/missions/porus.js`.
**(x)** = read only as an extract in a search result, or remembered, not checked at the source: Arrian's full text was out of reach that day.

**Centre** 32.592 N, 73.318 E. **Cut** 31 by 30 km, north at the top. **Scale** about 333 m to a tile (365 across, 303 down).

## Where was it? Disputed
| View | For it | Against it |
|---|---|---|
| **Camp at Haranpur, crossing at Jalalpur** (Aurel Stein, "The Site of Alexander's Passage of the Hydaspes and the Battle with Poros", Geographical Journal 80, 1932, 31-46 (x)). **We follow this.** | A headland on a bend with an island before it, about 17 or 18 miles above the camp, as Arrian describes: [Salman Rashid](http://odysseuslahori.blogspot.com/2013/07/Hydaspes.html) (x). Cunningham too favoured the Jalalpur side ([vici.org](https://vici.org/vici/18310/)) (x). A later note says that M. Wood's work on the ground supports Stein (x). [Jalalpur Sharif](https://en.wikipedia.org/wiki/Jalalpur_Sharif) and [Mong](https://en.wikipedia.org/wiki/Mong,_Punjab) keep the tradition. In the measured heights the last spur of the Salt Range does reach the river here, and nowhere else downstream. | Livius: research on old river beds shows that the Jhelum was far from both places until the 8th century CE ([Livius](https://www.livius.org/articles/battle/hydaspes)) (x). An older Wikipedia text, copied on [a fan wiki](https://military-history.fandom.com/wiki/Battle_of_the_Hydaspes), calls the site "certainly erroneous" (x). |
| **Near the town of Jhelum**, on the old main road | Livius, as above; several early researchers (x) | A crossing 27 km upstream of Jhelum would lie near today's Mangla dam and lake, where the old ground is changed or drowned |

**We could not find the study of the river beds itself.** So the site is disputed and our choice is not proven. [Today's article](https://en.wikipedia.org/wiki/Battle_of_the_Hydaspes) gives a point at 32.828 N, 73.639 E, between the two. The [article on Porus](https://en.wikipedia.org/wiki/Porus) says that the exact site is unknown.

## What is known
- **River and season.** Deep, fast and swollen; a storm hid the crossing ([Wikipedia](https://en.wikipedia.org/wiki/Battle_of_the_Hydaspes)). The month is usually given as May; some writers say July (x). Its width then is not known.
- **Camps.** Alexander on the north or right bank, Porus on the south or left bank, face to face (same article).
- **Crossing.** About 27 km (17 miles) upstream, at a wooded, uninhabited island by a headland where the river bends, 150 stades from the great camp (Arrian V.11 (x)). He took the island for the far bank and had to wade a second channel.
- **Others.** Craterus stayed in the camp, with orders to cross if Porus took his whole force away. Meleager, Attalus and Gorgias stood between camp and island with the hired troops (Arrian V.12 (x)). Ambhi's Indians were with the army; that they crossed with Craterus is our reading.
- **The prince** met the landing with chariots, which stuck in the mud; he fell.
- **The field.** Porus drew up where the ground was sand, level and firm, not clay (Arrian V.15 (x)). He left a small force opposite Craterus.
- **After.** Alexander founded Nikaia at the battlefield and Boukephala across the river. Neither has been found ([Boukephala and Nikaia](https://en.wikipedia.org/wiki/Boukephala_and_Nikaia)).

## What is unknown
The bed of the river and the shape of the island in 326 BCE, the exact field, the plan of either camp, villages, fields and woods. Of the roads only the general direction is likely: from Taxila south through the hills.

## Sketch in tiles
Picture: [hydaspes.jpg](hydaspes.jpg) (north arrow, scale). x and y count on the 72-tile square, without `O`.

| Place | Lat, lon | Tile |
|---|---|---|
| Haranpur | 32.600, 73.165 | 6, 62 |
| Jalalpur, under the headland | 32.664, 73.403 | 33, 2 |
| Landing by the island | 32.617, 73.438 | 51, 8 |
| Middle crossing, Meleager | 32.604, 73.327 | 35, 31 |
| Lower ford before the camp, Craterus | 32.556, 73.215 | 27, 64 |
| Porus's hall | 32.500, 73.265 | 50, 70 |
| The prince's post | 32.602, 73.402 | 49, 18 |
| Sandy field | 32.572, 73.305 | 39, 44 |
| Tents of Craterus | about 32.61, 73.20 | 12, 53 |

## Real, squeezed, guessed, free
- **Real:** the scarp of the Salt Range and the spur at Jalalpur; the flat plain on Porus's side; the river from north-east to south-west (today's course, measured); which bank was whose; the landing upstream, camp opposite camp, other crossings between.
- **Squeezed:** the river is drawn 1.7 km wide, its side channel 1.1 km: the whole flood bed rather than the stream. The 27 km come to some 21 km and about 65 tiles.
- **Guessed:** the place itself; the old bed; the size of the island and its second channel; where the lines met; the king's camp; all ways; the woods.
- **Free:** ore, fruit, trees, fields, wells. The three crossings can be waded in the game; in truth it was rafts, boats and floats stuffed with hay. The Royal Hall, workshops and houses of the camp.
- **Left out:** the Rasul barrage, canals and railway bridge, the shrine of Jalalpur, today's towns, the fort of Nandana (medieval).

## How it is played
The scouts report the feint opposite the camp and the movement by the island. If no elephant, nor Porus, stays within 30 tiles of the ford or the hall, Craterus crosses early with some of his men, as he had been ordered; they are then missing from his last landing. The old map had the landing upstream on the wrong side.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 79 by 75 km at the scale of the field. Cut by `python3 tools/geo/bigland.py hydaspes`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Hydaspes and second channel outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 71, 92; 31 tiles to walk from where the player begins, 75 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round -11, 71; 101 steps on foot from the player's hall, 71 from where he begins.
