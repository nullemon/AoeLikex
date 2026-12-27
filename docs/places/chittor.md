# Chittor, October 1567 to February 1568

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/chittor.json`. Sketch plan with north, scale and tile numbers: [chittor.jpg](chittor.jpg) (left: the measured ground; right: the land of the game).

North is to the upper right of the screen (the grid's own north, smaller y), so that the walls run along the tiles. One tile is about 66 m from north to south and 25 m from west to east.

## Sources
- [Siege of Chittorgarh](https://en.wikipedia.org/wiki/Siege_of_Chittorgarh_(1567%E2%80%931568)) and [Chittor Fort](https://en.wikipedia.org/wiki/Chittor_Fort) (Wikipedia): the plateau, 280 hectares, wall of 13 km, seven gates on the western road, Suraj Pol in the east, Lakhota Bari in the north, the batteries, mines and covered ways. Coordinates of the buildings from the same pages and from geotagged photographs on Wikimedia Commons.
- Read only in extracts through a search engine: a HistoryNet article on the siege (camp in the north-east, about ten miles long); R. V. Somani, quoted on Wikiwand (who commanded which battery).
- [Mohar Magri](https://www.optimatravels.com/chittorgarh-rajasthan/mohar-magri-chittorgarh-rajasthan-india.aspx): the mound for which, by legend, a gold coin was paid for each basket of earth.

## Coordinates and tiles
| Place | Lat, lon | Tile |
|---|---|---|
| Lakhota Bari, northern tip | 24.9058, 74.6470 | 54 to 57, 19 |
| Suraj Pol, eastern gate | 24.8893, 74.6509 | 68, 43 to 46 |
| Ram Pol, upper end of the western road | 24.8950, 74.6430 | 40, 36 to 39 |
| Padan Pol, foot of the western road | 24.8932, 74.6385 (guessed) | 24, 36 to 39 |
| Palace of Kumbha | 24.8920, 74.6440 | 47, 39 |
| Tank of Ratan Singh's palace | 24.8992, 74.6447 | 47, 31 |
| Gaumukh tank | 24.8872, 74.6447 | 50, 50 |
| Tank at Padmini's palace | 24.8785, 74.6457 | 48, 64 |
| Chittori, the hill at the southern tip | 24.8560, 74.6497 | 65, 102 |

## Real
The long, narrow plateau with cliffs all round, about 5.5 km by 0.5 to 0.85 km, about 150 m above the plain; the wall on its edge; the winding western road with its seven gates (Padan, Bhairon, Hanuman, Ganesh, Jorla, Laxman, Ram Pol); Suraj Pol; the small northern gate; the tanks; the royal battery and its covered way in the north; the second battery and covered way in the east, before Suraj Pol; Asaf Khan's battery in the south; the great camp in the north-east; Gambhiri and Berach in the west and north-west.

## Squeezed
From west to east everything has 2.6 times its share of room; without that the fort would be about ten tiles wide. The batteries, the camp and the trenches stand closer than they did. The northern covered way begins on the fort's side of the river. The southern battery does not fire: from there no way leads up.

## Guessed
The exact course of the western road and the places of its six lower gates. The ramps under the two covered ways: they climbed the slope, but we know no measures. Fields and the tanks at 59, 79 and 62, 59. The river bed is that of today.

## Where sources differ
Most name two covered ways, one from the royal battery in the north and one in front of Shujaat Khan's, Todar Mal's and Qasim Khan's battery. Somani puts that battery before Suraj Pol in the east; others look for the second one in the south, near Chittori and Mohar Magri. We follow Somani. We could not confirm the place of Mohar Magri and leave the mound out.

## Left out, because later
Fateh Prakash palace, today's palace of Padmini, the lower town (mostly after 1568), roads, railway and reservoirs. No temple is marked or can be a target.

## The town inside the walls
**Certain** ([Chittor Fort](https://en.wikipedia.org/wiki/Chittor_Fort), read again in December 2026): this was the capital, and people lived on the plateau; after the last battle 20,000 to 25,000 people of the town were killed. The palace stood on the highest and safest ground in the west, near Ram Pol, with stables for elephants and horses. There were once 84 tanks, ponds and wells, and the spring-fed Gaumukh tank was the chief water in every siege. A road inside joins the gates. Even today a village of some 5,000 lies within the walls in the north-west.

**Seen only as search extracts:** a palace of Ratan Singh II (about 1528 to 1531) by the northern tank; the houses of Jaimal and Patta, 16th century, near the tanks south of the palace.

**Guessed.** We found no plan of the town of 1567. We put 16 houses, two storehouses, a market, stables and a barracks along a street four tiles wide from Ram Pol past the palace to the great square and on to Suraj Pol, with one lane to Lakhota Bari and one into the south. Most houses stand between the northern tank and the Gaumukh tank, near the palace; the south has fields and a few huts. The capital had many more houses. We show fewer, so that soldiers have room and can be seen.

**Kept empty for the game:** the square (52 to 61, 38 to 47), the drill ground beside the barracks, and the ground behind the eastern and the northern wall, where the gaps open.

**Left out:** the two memorial towers and all temples. They stood there in 1567, but nothing sacred is a target here.

## Free
Where trees stand, and the exact place of each house.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a vast land of 60,912 tiles, about 15.0 by 17.5 km at the scale of the field. Cut by `python3 tools/geo/bigland.py chittor`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Gambhiri and Berach outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 12 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 11, -14; 70 tiles to walk from where the player begins, 91 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 101, 1; 96 steps on foot from the player's hall, 71 from where he begins.
- South of the field the river is drawn by hand, along the foot of the hill: a guess, not measured.
