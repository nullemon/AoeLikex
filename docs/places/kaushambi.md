# Kaushambi on the Yamuna, about 340

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/kaushambi.json`. Sketch plan with north, scale and tile numbers: [kaushambi.jpg](kaushambi.jpg) (left: the measured ground; right: the land of the game).

**North points to the upper left** (turned 45 degrees), so that the city walls lie along the grid. The land is 5.7 by 6.6 km on 110 by 127 tiles, one tile about 52 m in both directions. Nothing is squeezed.

## Was the battle here? Not certain
The poem on the Allahabad pillar names no field. K. P. Jayaswal thought of Kaushambi; later historians reject much of what he wrote about the Naga kings. The pillar most probably first stood here, though some disagree.

## Sources
- [Kosambi](https://en.wikipedia.org/wiki/Kosambi) (after G. R. Sharma, J. Heitzman and others): place, circuit of about 6.5 km, mud rampart later faced with brick, bastions; gates found in the east, west and north; the southern one lost to the river; moat on three sides; palace; a pillar still stands in the ruins.
- [Allahabad pillar](https://en.wikipedia.org/wiki/Allahabad_Pillar): where it first stood, and who disagrees.
- Only read as extracts in a search engine (the pages are closed to us): Cunningham's sides, north 4,500, south 6,000, east 7,500, west 5,100 feet; moat up to 480 feet wide; palace in the south-western corner ([A Historical Study of Kaushambi](https://www.wisdomlib.org/history/essay/kaushambi-historical-study/d/doc1239602.html)).

## Coordinates and tiles
| Place | Lat, lon | Tile |
|---|---|---|
| Middle of the city | 25.3445, 81.3825 | 74, 47 |
| North-western corner | 25.3514, 81.3761 | 59, 59 |
| North-eastern corner | 25.3519, 81.3900 | 58, 32 |
| South-eastern corner | 25.3352, 81.3905 | 94, 31 |
| South-western corner | 25.3425, 81.3741 | 78, 63 |

## Real
The mound of the city, which still stands out in the measured heights; the length of the northern side (about 1.4 km) and the shape: straight in the north, west and east, slanting along the high bank of the Yamuna in the south. The course of the river (today's bed) and its steep northern bank. The moats on three sides: their hollows are still there. The palace in the south-western corner. A pillar inside the walls.

## Guessed
Where in each side the gate stood. The streets: they run from the gates to an open place. The houses, market, stores, barracks. The spot of the pillar inside the city. Whether there was water in the moats in that year. The three roads: only their directions are thought through, from Ahichchhatra in the north, Mathura in the north-west and Padmavati in the west. The field where the kings want to meet.

## The town in the game
Room comes before number: the walls enclose about 28 by 27 tiles. The three streets are 4 tiles wide and meet in a square of 10 by 10 with the pillar; the drill ground (8 by 9) lies in the north-east before the barracks; 5 tiles are free on both sides of every gate. 15 houses, a market, two stores, barracks, stable, cistern and the palace stand for a city of many thousands: their number is ours.

## Left out
The Ghoshitarama monastery: it stood here, but we do not want it in a battle. Today's villages, roads and bridge. No temple is shown.

## The pillar
One plain shaft of sandstone with a few worn lines of writing. It is Ashoka's, six centuries older than this war. The poem was cut into it only after these battles, so it cannot be read there yet. It cannot be chosen or struck, and nobody worships at it. How it looked at the top in 340 we do not know: we show no capital.

## Free
Trees, wells, haystacks, carts, fields.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 11.1 by 12.7 km at the scale of the field. Cut by `python3 tools/geo/bigland.py kaushambi`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Yamuna outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 100, 0; 57 tiles to walk from where the player begins, 95 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 17, -20; 91 steps on foot from the player's hall, 93 from where he begins.
