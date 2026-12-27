# The Indus from Hund to Attock, 305 to 303 BCE

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/seleucus.json`. Used by `seleucus` (js/missions/chandragupta.js). Sketch plan with north, scale and tile numbers: [seleucus.jpg](seleucus.jpg) (left: the measured ground; right: the land of the game).

North is about 25 degrees to the right of up. One tile is about 280 m. Seleucus stands in the plain on the western bank, the Samrat on the eastern one. The heights run from 252 to 664 m.

## Sources
- [Seleucid–Mauryan War](https://en.wikipedia.org/wiki/Seleucid–Mauryan_War): read. Only Strabo, Appian, Plutarch and Justin; Appian says that he crossed the Indus and waged war until they came to an understanding. Nobody names a place.
- [Attock](https://en.wikipedia.org/wiki/Attock): opened, used only for the lie of the place. The page on Hund did not load; that Alexander's army crossed there is from memory.

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| Hund (upper crossing) | 34.0120, 72.4320 | 72, 19 | old ferry; a few hundred metres uncertain |
| Middle | 33.9550, 72.3350 | 50, 51 | **invented** |
| Attock (lower crossing) | 33.8930, 72.2360 | 28, 85 | the narrows, measured |

## Real
The plain, the hills at Attock, the gorge below them, the mouth of the Kabul river.

## Guessed
That this was the place at all: it is the usual way into the Punjab, no more. The middle crossing, both camps, the villages, the tent. Between Hund and Attock the Indus has many arms and changes its bed; one is drawn.

## In the game
All three crossings can be waded. In truth only boats or a bridge of boats would do.

## Left out
The fort of Attock (16th century), the bridges, the lake of Tarbela.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 60 by 69 km at the scale of the field. Cut by `python3 tools/geo/bigland.py seleucus`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Indus and Kabul outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 127, 27; 72 tiles to walk from where the player begins, 110 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 89, -20; 73 steps on foot from the player's hall, 92 from where he begins.
