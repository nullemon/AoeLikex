# Pratapgad, 10 November 1659

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/pratapgad.json`. Sketch plan with north, scale and tile numbers: [pratapgad.jpg](pratapgad.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. The land is 110 by 127 tiles. One tile is about 49 m.

## Sources
- [Pratapgad](https://en.wikipedia.org/wiki/Pratapgad): coordinates of the fort (17.9362, 73.5776), about 1,080 m; lower fort with the main entrance, upper fort above it; finished 1656; it overlooks the road between Par and Kinesvar.
- [Battle of Pratapgarh](https://en.wikipedia.org/wiki/Battle_of_Pratapgarh): the meeting below the fort, Moropant Pingle's foot in the dense forest, Netaji Palkar's horse, the pursuit towards the reserve at Wai.
- We could not open Sarkar's *Shivaji and His Times*, the gazetteers, OpenStreetMap's search or Sahapedia from here (the network of this workplace does not allow them, or they did not answer). 

## Coordinates and tiles
| Mark | Lat, lon of the tile | Tile | How we know |
|---|---|---|---|
| Fort | 17.9387, 73.5776 | 10, 55 | measured ridge, position from Wikipedia |
| Lower | 17.9338, 73.5819 | 24, 56 | two levels from Wikipedia, place guessed |
| Gate | 17.9318, 73.5806 | 25, 62 | guessed |
| Halfway | 17.9265, 73.5844 | 39, 64 | guessed |
| Meeting | 17.9257, 73.5895 | 49, 58 | at the foot of the fort, side guessed |
| Camp | 17.9160, 73.6057 | 89, 49 | guessed |
| Par | 17.9165, 73.6020 | 82, 54 | from memory of the map, to a few hundred metres |
| Ambenali | 17.9440, 73.5840 | 11, 37 | the saddle is measured, the name from memory |
| Radtondi | 17.9212, 73.6150 | 95, 26 | direction of the way from Mahabaleshwar and Wai |
| Javli | 17.9391, 73.6146 | 65, -1 | direction only |
| Wood1 | 17.9168, 73.5972 | 75, 60 | guessed; the sources say only: in the forest |
| Wood2 | 17.9221, 73.6027 | 75, 43 | guessed; the sources say only: in the forest |
| Wood3 | 17.9225, 73.6108 | 86, 30 | guessed; the sources say only: in the forest |
| Wood4 | 17.9115, 73.6138 | 108, 43 | guessed; the sources say only: in the forest |
| Wood5 | 17.9083, 73.6010 | 94, 68 | guessed; the sources say only: in the forest |
| Wood6 | 17.9111, 73.5963 | 82, 71 | guessed; the sources say only: in the forest |
| Wood7 | 17.9184, 73.6142 | 98, 32 | guessed; the sources say only: in the forest |
| Wood8 | 17.9205, 73.5993 | 72, 51 | guessed; the sources say only: in the forest |

## Real
The fort's spur in the west with its steep fall, the Koyna and its bends, the side valleys, the low saddle in the north-west where the way goes down to the coast, the steep edge towards Mahabaleshwar in the east. That the army lay in a wooded valley below and out of sight of the fort's gate. The Sahyadri is built of level beds of black basalt, with flat tops and steep steps, and red earth. The hills of the game are painted so (`crag: basalt`). Teak has no picture of its own: sal stands in for it, with bamboo and mango.

## Squeezed
Nothing in the valley. The fort is only a few hundred metres long; in the game it is about three times too large, or no wall would fit. So the place of the meeting lies a little farther out than it should.

## Guessed
The exact place of Afzal Khan's camp (we put it on the flat ground by Par), all eight hiding places, the bends of the paths, the side on which the gate stands. The bed of the river is where the ground gathers water today. By which road the beaten men fled is not in the sources we could read; Wai lies behind the eastern edge.

## Left out
Later things: the road of 1957, the statue, the guest house. The temple of Bhavani in the fort and the tomb at its foot are not drawn; nobody fights there.

## Free
Trees, single glades, birds.

## The reserve from Wai
The reserve comes in three parts, with a rest after each: its riders, its foot, and at last men who ran from the camp and have found weapons on the road. That it came up at all is ours, and so are the three parts.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a small land of 25,864 tiles, about 7.3 by 8.4 km at the scale of the field. Cut by `python3 tools/geo/bigland.py pratapgad`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Koyna outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the tracks. There is no level room for a village.
- **No room for a base:** there is no level ground of 17 by 17 tiles within 90 steps of the player that is not nearer to the enemy.

## The gun and the gate
Ours, not told: at the signal gun all five bands run down to the nearest part of the camp at once (that the gun was the sign for all is told, how they ran is not). When the reserve comes, ten men of the garrison stand at the gate of the fort.
