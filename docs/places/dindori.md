# The Road from Surat, 17 October 1670

Cut by `tools/geo/places/dindori.json`; the train, the bands and the camp of the guns are set in `js/missions/shivaji_road.js`. Sketch plan: [dindori.jpg](dindori.jpg) (left: the measured ground; right: the land of the game). North is up on the screen. One tile is about 218 m; the land is 110 by 127 tiles.

## Sources
- [Shivaji](https://en.wikipedia.org/wiki/Shivaji): the Mughals sent Daud Khan to meet him on his way home from Surat; they fought at Vani-Dindori near Nashik.
- [Prataprao Gujar](https://en.wikipedia.org/wiki/Prataprao_Gujar): commander of the Maratha army.
- Sarkar's *Shivaji and His Times*, after Bhimsen, who was there. It was read when `docs/writing/shivaji.json` was written, and the link stands there; it could not be opened again from this workplace.
- Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/).

## Real
The feet of the Satmala hills in the north with the single rocks beside the road; the Kadva and the two rivers that join it, each in its measured valley; the open plain between Vani (20.33 N, 73.89 E) and Dindori (20.20 N, 73.83 E); the gap between two small hills south of Dindori, through which the road goes on towards Nasik. In October, after the rains, the rivers have water; the train goes through fords.

## Squeezed
The country, 24 by 28 km, on 110 by 127 tiles. The men: perhaps 10,000 riders with the Maharaj, by Sarkar, are fifty here; the emperor's men come up in bands of about ten.

## Guessed
Where between Vani and Dindori they fought. The line of the road, the fords, and the camp of Daud Khan on a flat rise east of the road; we read of no exact place. That he came from the east, from Chandwad, is the usual account and was not checked again. The villages other than Vani and Dindori.

## Free
The slow train of thirty loads in three parts, that it stops without riders, that loads are led away and brought back, that tired bands turn round, that the pass is so narrow, and that Daud Khan rides up himself while the last loads go through. The riders who come back after bringing the first loads home are free too, and so is Daud Khan's wound: we read only of Ikhlas Khan's. How the treasure was carried is not told; one later book says that it went ahead with a separate party.

## Left out
The lakes behind the dams of today (Karanjwan, Ozarkhed): the rivers run through them as before. The temple hill north of Vani lies outside the land.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 47 by 54 km at the scale of the field. Cut by `python3 tools/geo/bigland.py dindori`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Kadva and Kolvan outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round -12, 9; 60 tiles to walk from where the player begins, 100 from the enemy. 42 of the 625 tiles were too steep and have been levelled.
- **Room for the enemy's camp:** 25 by 25 tiles round -31, 69; 68 steps on foot from the player's hall, 110 from where he begins.
