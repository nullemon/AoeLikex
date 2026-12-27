# From Pataliputra to the hills, about 322 BCE

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/hotdish.json`. Used by `hotdish` (js/missions/chandragupta.js). Sketch plan with north, scale and tile numbers: [hotdish.jpg](hotdish.jpg) (left: the measured ground; right: the land of the game).

North is about 25 degrees to the right of up. One tile is about 650 m, so the 40 kilometres of a flight fit on one land. The city lies at the top between the Ganges and the Son, the hills of Barabar and Rajgir at the bottom.

## Sources
- [Pataliputra](https://en.wikipedia.org/wiki/Pataliputra): read. At the meeting of the Ganges and the Son; after Megasthenes about 80 by 15 stadia, a wooden wall with 570 towers and 64 gates, a wide ditch. He saw it some twenty years after this battle.
- [Bulandi Bagh](https://en.wikipedia.org/wiki/Bulandi_Bagh): read. The wooden wall that was dug up, 25.6019, 85.18.
- [Punpun River](https://en.wikipedia.org/wiki/Punpun_River): read. Flows north-east, fed by rain, joins the Ganges at Fatuha (25.514, 85.296).
- The old bed of the Son close to the south-west of Patna (Waddell, Buchanan, Beglar): **only extracts in a search engine**. Kumhrar was not read, the page did not load.
- [Dhana Nanda](https://en.wikipedia.org/wiki/Dhana_Nanda): read. A first army was beaten and scattered, a second began at the border villages (Buddhist tradition).

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| City | 25.5900, 85.1650 | 40, 12 | Bulandi Bagh and Kumhrar lie near it |
| FordWest, FordMid, FordEast | about 25.475 to 25.500, 85.055 to 85.235 | 33, 40; 46, 31; 57, 24 | the Punpun runs there; the fords are **guessed** |
| Masaurhi, Jehanabad, Hilsa | see the recipe | 33, 57; 31, 78; 67, 44 | towns of today, only to lay the roads |
| Barabar, Jethian, Rajgir | 25.014, 85.082; 24.997, 85.300; 25.035, 85.425 | 48, 97; 85, 92; 102, 79 | hills, measured |

## Real
The hills in the south and their gaps, the flat plain, the Punpun, the place of the city.

## Squeezed
The plain between the city and the hills is drawn shorter than the ends of the land (458 to 943 m a tile). The city is far too small: it was about 15 km long.

## Moved
The Ganges is drawn 2 to 3 km north-east of its present bed, to make room for the city. It has wandered since; where its bank was in 322 BCE is not known. The Son runs in its old course west of the city. Today it joins the Ganges much further up.

## Guessed
Three roads, three fords, nine woods, three villages, three gates in one side of the wall.

## Left out
The far bank of the Ganges. The caves of Barabar are later, from the time of Ashoka. Old Rajgir with its stone wall and its holy places is not shown.

## The two fights (27 December)
Ours, not in the legend: the three bodies of the vanguard before the gates, and the riders who stand across each road at the foot of the hills. The legend says only that he attacked the centre and was beaten.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 136 by 141 km at the scale of the field. Cut by `python3 tools/geo/bigland.py hotdish`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Ganges and Punpun and Son outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 130, 30; 89 tiles to walk from where the player begins, 98 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 120, 101; 75 steps on foot from the player's hall, 110 from where he begins.
