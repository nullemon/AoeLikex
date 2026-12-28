# Sixty Men: Panhala, night of 6 March 1673

Cut by `tools/geo/places/panhala1673.json`; the houses, the watch and the trumpets are set in `js/missions/shivaji_sixty.js`. Sketch plan: [panhala1673.jpg](panhala1673.jpg) (left: the measured ground; right: the land of the game). North is up on the screen. One tile is about 23 m; the land is 110 by 127 tiles. The siege of 1660 has another, wider land of the same place: [panhala.md](panhala.md).

## Sources
- [Panhala Fort](https://en.wikipedia.org/wiki/Panhala_Fort): 16.8089 N, 74.1092 E; walls and natural scarps round a roughly triangular top; the main gate Teen Darwaza in the west; large granaries.
- Sarkar's *Shivaji and His Times*, who draws on Jayaram's Sanskrit poem, a history of Bijapur and the Jedhe chronology. It was read when `docs/writing/shivaji.json` was written; the link stands there. It could not be opened again from this workplace.
- Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/).

## Real
The three-cornered top with its scarps, the straight cliff in the east, the narrow neck in the west where the gate stands.

## Squeezed
The men: sixty are twenty-one here, the garrison (its size is not told) about ninety. The narrow south-eastern tail of the hill is left off.

## Guessed
Where they climbed: only "the steep side" is told, and we took the eastern cliff. The line of the wall by the gate. Where the soldiers slept.

## Free
Four trumpets (the number is not told), how far each is heard, that it must sound from a new place each time, that the frightened crowd leaves through the narrow gate in parts, the lamps and rounds of the watch, the commander's six guards. That another man picks up a fallen trumpet. The signal fire for Annaji Datto. One old source says that some of the garrison had been won over before; the game leaves that to the text.

## Left out
Shrines and tombs on the hill: nobody fights at a holy place here. The beating of officials for hidden money stands in our text, not in the game.

## Added by hand
Two ways down into the plain, `ways` in `js/lands/panhala1673.js` (`land.py` does not write them: put them back after cutting the land anew). One goes on from the gate in the west, where the road to the fort really comes up; the measured ground, 23 m to a tile, shows it as too steep. The other, broader one leads from the foot of the rock, where the village stands, down to the east, and is ours. Without them no camp could be reached in the war after the battle (`js/missions/goon.js`), and the round was over after half an hour. The camps stand on the village's side of the rock (`posts` in `shivaji_sixty.js`).

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 5.0 by 5.7 km at the scale of the field. Cut by `python3 tools/geo/bigland.py panhala1673`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 8 small villages, which have no names because they are invented.
- **No room for a base:** the player begins on a shelf at the foot of the rock. Since 27 December a way leads down from it (see above).
