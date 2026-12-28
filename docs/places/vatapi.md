# Vatapi (Badami), 642

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/vatapi.json`. Sketch plan with north, scale and tile numbers: [vatapi.jpg](vatapi.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. The land is 3.6 by 4.2 km, one tile about 42 m in both directions. Nothing is squeezed or turned round.

## Where was it?
The town is certain: Vatapi is Badami in Karnataka, at the mouth of a ravine between two rocky hills. Where on its outskirts Pulakeshin met the Pallavas is not known. **Our choice: the open plain south-west of the town**, the easiest ground for a large army that comes from the south.

## Sources
- [Battle of Vatapi](https://en.wikipedia.org/wiki/Battle_of_Vatapi), [Pulakeshin II](https://en.wikipedia.org/wiki/Pulakeshin_II), [Narasimhavarman I](https://en.wikipedia.org/wiki/Narasimhavarman_I): the war, the general, the outskirts of the capital. That both sides claimed the first battle (Pullalur) is in *Pulakeshin II*: the Pallava Kasakkudi inscription says that Mahendravarman won at Pullalur, though it does not name the enemy; the Aihole poem claims the campaign for Pulakeshin.
- [Badami](https://en.wikipedia.org/wiki/Badami), [Pulakeshin I](https://en.wikipedia.org/wiki/Pulakeshin_I): the ravine, the fort begun about 543, the lake (7th century).
- Not found: a plan of the town or of the fort walls of that time, or the road the Pallavas took.

## Coordinates and tiles
| Place | Lat, lon | Tile |
|---|---|---|
| Middle of the town | 15.9197, 75.6813 | 33, 39 |
| Northern hill | 15.9230, 75.6842 | 32, 27 |
| Southern hill | 15.9165, 75.6874 | 49, 34 |
| Dam, town end of the lake | 15.9199, 75.6838 | 37, 34 |
| Behind the northern hill | 15.9262, 75.6872 | 31, 16 |
| Foot of the southern hill, outside | 15.9120, 75.6850 | 54, 46 |
| Paranjothi's camp | 15.9075, 75.6745 | 43, 73 |

## Real
The two hills and their steep sides, the ravine between them, the lake in it behind the town, the plain in the west and south, the cliffs along the south.

## The town in the game
About twenty houses, stores and a market stand for the capital. It fills the mouth of the ravine from the plain up to the dam of the lake. One street leads from the gate to the market place, one from there to the dam; between the houses are lanes one or two tiles wide, as in the grown towns of [towns.md](towns.md). The wall towards the plain has two towers at the way in. **That a town lay here is certain; its streets, wall and gate in 642 are our guess.** The dam is not drawn as a building and has no steps: our picture of steps faces the wrong way for this shore.

## Guessed
The size and outline of the town and the lake. The ways up: two to each hill, one from the town and one from behind; in truth there are more clefts, and the steep edges between ours are closed by us. On each hill a run of wall with towers, and a wall with a gap across the way from behind, stand for the fort of Pulakeshin I, of which we have no plan. The camp, the two fires, the march round by the north, and the attack at night.

## Left out
Because later: the walls, stores and gun places of the Vijayanagara time and after on both hills, and the town of today. Because the game does not make them a target: all temples, and the cave halls in the southern hill, which stood by 642.

## Free
Trees, houses, tents, carts.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 9.1 by 10.4 km at the scale of the field. Cut by `python3 tools/geo/bigland.py vatapi`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round -38, 38; 70 tiles to walk from where the player begins, 95 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 14, 96; 80 steps on foot from the player's hall, 65 from where he begins.
