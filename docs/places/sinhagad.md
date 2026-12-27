# Sinhagad (Kondhana), night of 4 February 1670

Cut by `tools/geo/places/sinhagad.json`; rope, lamps, watch and gate are set in `js/missions/shivaji_sinha.js`. North is up on the screen. One tile is about 22 m; the land is 110 by 127 tiles.

## Sources
- [Sinhagad](https://en.wikipedia.org/wiki/Sinhagad): an isolated cliff of the Bhuleshwar range, 1317 m above the sea; very steep slopes; two gates, the Pune gate in the north-east and the Kalyan gate in the south-east (other descriptions put it in the south-west); stables, a temple, tanks.
- [Battle of Sinhagad](https://en.wikipedia.org/wiki/Battle_of_Sinhagad): scaled at night with rope ladders, Tanaji Malusare killed, the fort taken; a ballad tells of it.
- [Tanaji Malusare](https://en.wikipedia.org/wiki/Tanaji_Malusare): the ballad has no certain date.
- The chronicle of Sabhasad and the books of Sarkar and Takakhav, read when `docs/writing/shivaji.json` was written; the links stand there. They differ about numbers and about where the climb was.
- Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/).

## Real
The outline of the plateau, about a kilometre from tip to tip, with its three arms; the rock on every side; the ridge that carries the path down from the Pune gate to the north. Taken from the measured ground.

## Squeezed
The men: 300 climbers are 30 here, a garrison of more than a thousand is about 80.

## Guessed
The place of the climb (the western cliff; disputed), the exact plot of the Pune gate, the hall, the store and the huts of the garrison.

## Free
The rope that breaks, the lamps and rounds of the watch, Suryaji waiting before the gate. The burning hut as a sign for the king is often told, but no source for it was found among those read here, so our texts leave it out.

## Left out
The temple and the shrines on the hill: nobody fights at a holy place here. The Kalyan gate stands only in this text; the watch above it is there. The memorials, the bungalow and the television tower are later.

## For the test
`tools/tests/land.mjs` knows that the foot of the ropes and the fort above are two places on purpose.

## After the gate
When the gate is open, three more bodies of the garrison come one by one, from the eastern bastion, the southern gate and the far huts; then Uday Bhan makes his last stand before the hall, with the men of his house. Until then his guards lead him back when he is wounded. The order in which they come and their numbers are ours. The night in the game lasts 16 minutes.

## After Uday Bhan (27 December)
Told: nearly the whole garrison fell. Ours: that men still held out at the horse lines and above the southern gate when Uday Bhan was beaten, their numbers, and those who come to help them. In the game more of the garrison fall than the scale of the field would give.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 4.7 by 5.4 km at the scale of the field. Cut by `python3 tools/geo/bigland.py sinhagad`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 8 small villages, which have no names because they are invented.
- **Room for a base:** 17 by 17 tiles round 2, 136; 82 tiles to walk from where the player begins, 86 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round -56, 61; 107 steps on foot from the player's hall, 181 from where he begins.
