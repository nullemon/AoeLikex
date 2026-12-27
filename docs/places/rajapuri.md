# Rajapuri and the creek, about 615

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/rajapuri.json`. Used by `puri` (js/missions/pulakeshin_puri.js). Sketch plan with north, scale and tile numbers: [rajapuri.jpg](rajapuri.jpg) (left: the measured ground; right: the land of the game).

North is up on the screen. One tile is about 60 m. The headland of Rajapuri near Murud (Raigad district, Maharashtra) lies in the middle, the sea on the left and below.

## Why here
Where Puri lay is not known. [Mauryas of Puri](https://en.wikipedia.org/wiki/Mauryas_of_Puri) names Elephanta, Salsette and Rajapuri. Elephanta is an island and cannot be reached without boats, and critics call it too small and too uneven for a capital. Rajapuri is one of the three real candidates, and an army can walk there.

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| Harbour | 18.3000, 72.9779 | 76, 80 | shore below the present village, by the heights |
| Town | 18.3090, 72.9741 | 60, 73 | **guessed**, on the headland |
| NorthQuay, WestQuay | see the recipe | 14, 70; 31, 77 | **guessed** |
| FordWest, FordMid, FordSouth | see the recipe | 32, 66; 53, 56; 73, 65 | **guessed** |

## Real
The headland, the hills, the low plain behind it, the coastline in broad strokes.

## Changed
Today the headland hangs together with the mainland by low ground. The tidal creek around it is **ours**: the ground there lies only a few metres above the sea, but we have no proof that the sea came in in the seventh century.

## Left out
The sea fort of Janjira: it was built about nine hundred years later. The ships of the poem: the game has no ships, and the story says so.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 12.9 by 14.9 km at the scale of the field. Cut by `python3 tools/geo/bigland.py rajapuri`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed; the sea. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of the stream from the hills outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 5 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round -20, -17; 71 tiles to walk from where the player begins, 128 from the enemy. 37 of the 625 tiles were too steep and have been levelled.
- **Room for the enemy's camp:** 25 by 25 tiles round -71, 31; 71 steps on foot from the player's hall, 110 from where he begins.
