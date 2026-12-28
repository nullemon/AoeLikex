# Kumbhalgarh, October 1577 to April 1578

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/kumbhalgarh.json`. Sketch plan with north, scale and tile numbers: [kumbhalgarh.jpg](kumbhalgarh.jpg) (left: the measured ground; right: the land of the game).

North is to the upper right of the screen (the grid's own north, smaller y). One tile is about 41 m.

## Sources
- [Kumbhalgarh](https://en.wikipedia.org/wiki/Kumbhalgarh) (Wikipedia): place, height, walls, gates, the siege of 1577 to 1578.
- [Kumbhalgarh Fort](https://asi.nic.in/kumbhalgarh-fort/) (Archaeological Survey of India), read only in extracts through a search engine: the row of gates from Aret Pol to Ram Pol, Vijay Pol, the gates on the way up to the palace.
- Geotagged photographs on Wikimedia Commons for the palace, the gates and the wall.

## Coordinates and tiles
| Place | Lat, lon | Tile |
|---|---|---|
| Palace on the summit | 25.1492, 73.5806 | 51, 47 |
| Ram Pol, main gate, south | 25.1475, 73.5829 | 58 to 61, 56 |
| Vijay Pol, east | 25.1500, 73.5930 (guessed) | 83, 42 to 45 |
| Western gate | guessed | 49, 41 to 44 |
| Hanuman Pol, Aret Pol, on the southern road | guessed | 58, 69 and 55, 82 |

## Real
The fort on the ridge between Mewar and Marwar, the palace on the highest point near the western edge, lower ground with houses and water east of it; the steep valleys in the west and north; the way in from the south through Aret Pol, Hanuman Pol and Ram Pol; forest on all sides; the escape to the west, down towards Marwar.

## Squeezed
The wall. It is said to be 36 km long and follows many ridges. Ours is a loop round the inner fort, about 45 tiles long and 35 wide. It was made wider so that 80 men can stand inside it and be seen one by one.

## Guessed
The course of our loop: straight pieces near the ridges, not a survey. The slopes in the east and south, where the enemy stands, are gentler than in truth, or nobody could fight there. Both paths in the west, the western gate and the pickets. How Pratap left the fort is not certain: the Maasir, a Mughal book written much later, says in the dress of a holy man, and the translator of the Akbarnama doubts it (note in [vol. 3](https://archive.org/details/in.ernet.dli.2015.55650), page 340). The palace gates (Bhairon, Nimboo, Chaugan, Pagda, Ganesh Pol) are not shown.

## Where sources differ
A gate called Danibatta joined Mewar and Marwar. One page puts it in the east, but Marwar lies in the west.

## The houses
**Certain:** the palace stands on the highest point near the western edge; the lower ground with houses and water lies east of it.

**In the game:** ten houses, a store and stables, all east of the palace, with the cistern between them and free ground of about 12 by 12 tiles behind the eastern wall, where the men gather. A path leads up to them from Ram Pol. None stands behind the eastern and southern wall, where the men must be seen, nor on the way to the western gate.

**Guessed:** the place of each house; we found no survey of the dwellings of 1578. A slope on the other side of the palace has none, because nobody could fight or walk there in the game.

## Left out, because later
Badal Mahal (1885 to 1930), the Badshahi Bavdi (after 1578). No temple is marked or can be a target.

## Free
Houses, camps, trees.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 8.8 by 10.2 km at the scale of the field. Cut by `python3 tools/geo/bigland.py kumbhalgarh`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 13 by 13 tiles round 75, 41; 7 tiles to walk from where the player begins, 28 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 131, 26; 62 steps on foot from the player's hall, 69 from where he begins.
