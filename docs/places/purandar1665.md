# Purandar and Vajragad, 1665

The same measured hill as in [purandar.md](purandar.md), cut by `tools/geo/places/purandar1665.json`; other ground is open. North is up on the screen. The land is 110 by 127 tiles. One tile is about 38 m.

## Sources
- [Purandar Fort](https://en.wikipedia.org/wiki/Purandar_Fort): the twin forts; Vajragad is the smaller one, east of the main fort. In 1818 it was enough to hold Vajragad to make Purandar give in, because it commands it.
- [Diler Khan](https://en.wikipedia.org/wiki/Diler_Khan), [Treaty of Purandar](https://en.wikipedia.org/wiki/Treaty_of_Purandar_(1665)): Vajragad was taken first, in the middle of April (13 April by the first page), then the guns fired at the walls of Purandar.
- Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/).

## Real
The peak of Vajragad, the crest that joins it to the ridge of Purandar, the fall to both sides, the plain in the north. That guns on this crest threaten the great fort follows from the ground and from the sources.

## Squeezed
The crest is far narrower than an army of the game needs: it was made about 14 tiles wide. The fort is broader than the ridge, as in 1648, and upper and lower fort are drawn as one.

## Guessed
The Mughal camp north-east of Vajragad, the way up to it, the outline and gate of Vajragad, the gate of Purandar towards the crest, the places of the guns. The distance from the guns to the wall is that of the game.

## Left out
The temples, the cantonment, the statue and everything later. The southern and western slopes are closed.

The wall was made longer than before (18 by 10 of the old tiles), so that eighty men can stand in the yard and be seen; a rule of the game.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 8.2 by 9.4 km at the scale of the field. Cut by `python3 tools/geo/bigland.py purandar1665`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for the enemy's camp:** 25 by 25 tiles round 89, -11; 108 steps on foot from the player's hall, 108 from where he begins.
- **No room for a base:** there is no level ground of 17 by 17 tiles within 90 steps of the player that is not nearer to the enemy.
