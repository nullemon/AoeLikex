# The plain south of Koilkonda (Kovilkonda), 1509

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/diwani.json`. Used by `diwani` (js/missions/krishnadevaraya.js). Sketch plan with north, scale and tile numbers: [diwani.jpg](diwani.jpg) (left: the measured ground; right: the land of the game).

North is up. One tile is about 400 m; the land is 44 by 50 km.

## Why here
**Where Diwani lay nobody knows.** The books say only that the lords fell back from there to Kovilkonda and were beaten again near it. So the field is laid in the open plain directly south of Kovilkonda, on the way to the river Krishna, with the hills of Kovilkonda at the top.

## Sources
- [Krishnadevaraya's Bahmani expedition](https://en.wikipedia.org/wiki/Krishnadevaraya%27s_Bahmani_expedition): read. Diwani "unidentified" (Sarma 1992), the Sultan wounded, the retreat to Kovilkonda; Eaton 2005 on the fight at Koilkonda, "sixty miles southwest of Hyderabad".
- [Koilkonda](https://en.wikipedia.org/wiki/Koilkonda): read. 16.7586, 77.7888. The fort stands on a hill, a deep canyon in the west, streams in the east, seven gates; the first has an inscription of Ibrahim Qutb Shah of 1550.

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| Kovilkonda | 16.7586, 77.7888 | 32, 14 | Wikipedia |
| Foot | about 16.73, 77.79 | 39, 19 | open ground south of the fort, measured |
| Camp of Krishnadevaraya | about 16.42, 77.74 | 88, 90 | invented |
| Camps of Golconda, Ahmadnagar, Bidar, Parenda, Bijapur | see the recipe | 100, 44; 43, 99; 53, 59; 17, 73; 68, 22 | invented |

## Real
The hills around Kovilkonda, the plain, the stream that comes out of the hills west of the fort and runs south.

## Squeezed
The stream is drawn far too wide (two tiles). The fort is drawn as a small walled place on level ground at the foot of its hill.

## Guessed
The three fords, the roads between the camps, two villages, what the fort looked like in 1509.

## Left out
The other streams, the towns of today, the later gates and buildings of the fort. The mosque inside the fort is not shown.

## After the second reader (26 December 2026)
From `docs/writing/REVIEW-krishnadevaraya.md` (Venkataramanayya, *Further Sources of Vijayanagara History* I pp. 189–196).
- **The year 1509 holds:** a stone at Hampi of 28 January 1510 already praises the victory. One Persian chronicle has 1517.
- **The five separate camps are ours.** In the books the lords fought at Diwani as one army with centre, right and left, and their right wing broke the emperor's left (p. 192). The true story after the battle says so.
- **The Sultan** was thrown from his horse; one text seems to say that an officer of the emperor made him a gift of his life (p. 192, "perhaps").

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 86 by 97 km at the scale of the field. Cut by `python3 tools/geo/bigland.py diwani`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of stream outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 112, 109; 32 tiles to walk from where the player begins, 80 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 24, 124; 94 steps on foot from the player's hall, 78 from where he begins.
