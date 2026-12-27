# The Narmada below the Vindhya hills, winter 618 to 619

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/narmada.json`. Sketch plan with north, scale and tile numbers: [narmada.jpg](narmada.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. The land is 34 by 34 km. One tile is about 400 m from east to west; from north to south 283 m, and 471 m on the plain between the hills and the river, which is squeezed to about 0.6. Nothing is turned round.

## Where was it? Nobody knows
The Aihole poem names the Reva, which is the Narmada, and the Vindhya hills, but no town. **Our choice: the stretch at Maheshwar.** The old road from Ujjain to Pratishthana in the Deccan went by way of Mahishmati on the Narmada, and here the Vindhya hills drop steeply to the plain only some 15 to 20 km north of the river: hills, passes and river lie as near to each other as the poem puts them.

**Disputed:** whether Maheshwar is the ancient Mahishmati. Sankalia and others say so; Pargiter thought of Mandhata (Omkareshwar), further up the river.

**Also disputed:** the year (winter 618 to 619, or about 612 or earlier), and what came after. By one reading of the poem Pulakeshin tried to cross the hills himself and failed. The article on the Aihole inscription says that by Xuanzang's account Harsha won a later battle near the Narmada; the articles on the battle and on Pulakeshin do not have this.

## Sources
- [Battle of Narmada](https://en.wikipedia.org/wiki/Battle_of_Narmada), [Pulakeshin II](https://en.wikipedia.org/wiki/Pulakeshin_II), [Aihole inscription](https://en.wikipedia.org/wiki/Aihole_inscription) (Wikipedia, with Nilakanta Sastri 1960, Dikshit 1980, Ramesh 1984, Bapat and Sohoni 2017).
- [Mahishmati](https://en.wikipedia.org/wiki/Mahishmati): the road from Ujjain, and the dispute about the place.
- Not read, because it could not be opened from here: A. Chaturvedi, "Harsha vs Pulekeshin II: A Game of Stratagems", Cliodynamics 17 (2026).

## Coordinates and tiles
| Place | Lat, lon | Tile |
|---|---|---|
| Western pass | 22.352, 75.503 | -2, 52 |
| Middle pass (near Jam) | 22.345, 75.638 | 25, 29 |
| Eastern pass | 22.362, 75.785 | 47, -2 |
| Maheshwar | 22.178, 75.588 | 47, 70 |
| Fords, west, middle, east | 22.166, 75.530; 22.172, 75.640; 22.170, 75.755 | 40, 83; 58, 62; 80, 41 |
| Pulakeshin's camp | 22.150, 75.645 | 65, 67 |

## Real
The steep southern edge of the Vindhya hills with the high land of Malwa above it; the notch in the middle; the plain that falls gently to the river; the course of the Narmada from east to west. Harsha comes from the north, Pulakeshin stands in the south.

## Squeezed
The plain between the hills and the river, from north to south.

## Guessed
That three passes were used, and which. The west and the east one lie where the measured edge is lowest or cut by a stream; everything between them is closed by us, though men on foot may climb it in truth. The three fords. Who stood where. That a trick with dust was used is our invention.

The streets of the town: fifteen houses, stores and a market in rows down to the bank stand for Mahishmati, an old city. We found no plan of it.

## Left out, because later
The fort, the steps and the temples of Maheshwar (18th century), the dams on the Narmada and their lakes, the roads and canals of today.

## Free
Trees, houses, tents, wells, carts.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 86 by 76 km at the scale of the field. Cut by `python3 tools/geo/bigland.py narmada`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Narmada outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 88, 78; 28 tiles to walk from where the player begins, 113 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 11, 93; 87 steps on foot from the player's hall, 68 from where he begins.
