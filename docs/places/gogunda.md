# Gogunda, summer 1576

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/gogunda.json`. Sketch plan with north, scale and tile numbers: [gogunda.jpg](gogunda.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. One tile is about 82 m. Nothing is squeezed.

## Sources
- [Gogunda](https://en.wikipedia.org/wiki/Gogunda) and [Maharana Pratap](https://en.wikipedia.org/wiki/Maharana_Pratap) (Wikipedia): the town's place and height, the Mughal garrison, the hunger, the barricades (after Badayuni).

## Coordinates and tiles
| Place | Lat, lon | Tile |
|---|---|---|
| Gogunda | 24.7550, 73.5330 | 55, 55 |
| Northern road, where the paths meet | 24.7830, 73.5350 | 30, 27 |
| Eastern road, behind the ridge | 24.7420, 73.5560 | 87, 47 |
| Western road | 24.7620, 73.5095 | 28, 69 |
| Pratap's hiding place | 24.7205, 73.5405 | 95, 82 |

## Real
The wide upland basin, about 850 m high; the long ridge east of the town and the gap at its southern end; the rows of hills in the south, west and east. Khamnor and Haldighati lie to the north, Udaipur to the south-east, Marwar to the west.

## Guessed
The three roads. We found no old map of them: they follow the easiest walking towards those three countries. The stockade and the plan of the town: we found no plan, only that streets were barricaded. Where Pratap's men lay hidden.

## The town
**Certain:** Gogunda was the seat of the Rana after Chittor was lost; Udai Singh died here in 1572, and Pratap was made Rana here. In 1576 the Mughal garrison lay in the town and barricaded the streets.

**Seen only as search extracts:** a stepwell at the edge of the old fort, where Pratap is said to have been enthroned.

**In the game:** a stockade of 27 by 27 tiles (42, 42 to 68, 68) with three gates: north 54 to 57, 42; east 68, 54 to 57; west 42, 54 to 57. Two streets, four tiles wide, run from gate to gate. The hall stands at 59, 59, nine houses, a market and a store in the north and beside the hall, three towers. The south-west (44 to 53, 59 to 67) is a free square, where the army of Man Singh stands. The barricades are only hinted at: carts and logs stand by the streets, because the supply carts must get through and there is no picture of a real barricade yet.

**Guessed:** the plan of all this. Nine houses stand for some hundreds; we show few, so that soldiers have room and can be seen.

## Left out, because later
Reservoirs, today's town and highway.

## Free
Trees, fields, the place of each house, the hidden path round the basin.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 17.5 by 20 km at the scale of the field. Cut by `python3 tools/geo/bigland.py gogunda`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 3 small villages, which have no names because they are invented.
- **Room for a base for `gogunda`:** 25 by 25 tiles round 119, 131; 60 tiles to walk from where the player begins, 108 from the enemy. 48 of the 625 tiles were too steep and have been levelled.
- **Room for a base for `gogunda_amber`:** 25 by 25 tiles round -3, -6; 85 tiles to walk from where the player begins, 133 from the enemy. 40 of the 625 tiles were too steep and have been levelled.
- **Room for the enemy's camp for `gogunda`:** 25 by 25 tiles round 20, 120; 159 steps on foot from the player's hall, 100 from where he begins.
- **Room for the enemy's camp for `gogunda_amber`:** 25 by 25 tiles round -62, 45; 80 steps on foot from the player's hall, 127 from where he begins.
