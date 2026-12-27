# Salher, early 1672

Cut by `tools/geo/places/salher.json`; the armies, the camp and the post at the path are set in `js/missions/shivaji_salher.js`. Sketch plan: [salher.jpg](salher.jpg) (left: the measured ground; right: the land of the game). North is up on the screen. One tile is about 69 m; the land is 110 by 127 tiles.

## Sources
- [Salher Fort](https://en.wikipedia.org/wiki/Salher): 20.7222 N, 73.9455 E; 1,567 m, the highest fort of the Sahyadri; Suryaji Kakde; the battle in open country below.
- [Prataprao Gujar](https://en.wikipedia.org/wiki/Prataprao_Gujar), [Moropant Pingle](https://en.wikipedia.org/wiki/Moropant_Trimbak_Pingle).
- Sarkar, Sabhasad (in Sen's translation), Takakhav and Kincaid, read when `docs/writing/shivaji.json` was written; the links stand there. They could not be opened again from this workplace.
- Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/).

## Real
The long rock of Salher with its flat top and the lower saddle in the west; the ridge that runs on to the east (Salota); the wide open bowl south of it, closed by hills in the east and south; the dry stream beds and the way out of the valley.

## Squeezed
The country, 7.6 by 8.8 km. The men: many thousands on each side (every number in the books is doubtful) are about 80 here. A battle that Sabhasad stretches over most of a day takes about ten minutes.

## Guessed
Where the siege camp stood (the flat middle of the bowl). The way up to the gate from the west over the saddle. That the horse came from the west and the foot from the east is told by Kincaid only; Sabhasad brings Moropant up from the Konkan, which lies to the west.

## Free
Three bodies of riders on three sides of the camp, that each follows by itself and is tired afterwards; the minute between the two blows; that the beaten riders gather again; the rice loaded in the camp and brought up to the gate (that the fort was hungry stands in Takakhav); the post at the foot of the path; that the hungry garrison comes down to help.

## Left out
Temples and shrines on the hill: nobody fights at a holy place here. North of the ridge the ground is shut, because nothing of the battle is told from there.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 14.8 by 17.0 km at the scale of the field. Cut by `python3 tools/geo/bigland.py salher`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round -16, 108; 52 tiles to walk from where the player begins, 99 from the enemy. 10 of the 625 tiles were too steep and have been levelled.
- **Room for the enemy's camp:** 25 by 25 tiles round -47, 50; 71 steps on foot from the player's hall, 105 from where he begins.
