# Umrani, April 1673, and the pass of Nesari, February 1674

Two places nearly 160 km apart on one land: below the ground of Umrani (`tools/geo/places/umrani.json`), above it the pass of Nesari (`tools/geo/places/nesari.json`), with a closed strip of rock between them (`upper` in the recipe; `under()` in `tools/geo/land.py`). The armies are set in `js/missions/shivaji_umrani.js`. Sketch plan: [umrani.jpg](umrani.jpg) (left: the measured ground; right: the land of the game). North is up in both. One tile is about 54 m; the land is 110 by 127 tiles. The heights of Nesari are moved down by about 150 m so that the two fit together; only their shape is meant.

## Sources
- [Battle of Umrani](https://en.wikipedia.org/wiki/Battle_of_Umrani) (after Mehendale, Takakhav, Balkrishna): 45 km west of Bijapur; 12,000 against 10,000 to 15,000; Anandrao at Prataprao Gujar's side; the enemy cut off from the water in the heat of April; at sunset Bahlol Khan tries to break out, Muhammad Barqi falls and an elephant is taken; he is let go on a promise.
- [Nesari](https://en.wikipedia.org/wiki/Nesari): 16.0667 N, 74.3327 E; [Prataprao Gujar](https://en.wikipedia.org/wiki/Prataprao_Gujar).
- Sarkar, Sabhasad, the English Records and Takakhav, read when `docs/writing/shivaji.json` was written; the links stand there.
- Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/).

## Real
Umrani: the wide, almost flat country, its low swells, and the course of the stream from west to north-east. Nesari: the two steep hills with the gap between them south-east of the village, the stream that runs through it to the east, and the long low ridge in the west with open ground at its end.

## Squeezed
Two pieces of country, each about 6 by 3 km. Two armies of ten thousand and more are about 40 and 100 here (those of the enemy come one body after another). A long hot day takes five and a half minutes. Ten months lie between the two halves.

## Guessed
Where exactly at Umrani they fought, and where the water was: nobody says it. That there was a lake stands only in Wikipedia's article on Prataprao Gujar. The bed is dry, as in April, with a lake and two pools in it. Which Nesari it was is doubtful (the old texts write Jesari or Nivti). The gap in the hills by the village was chosen because the texts speak of a narrow pass. The camp in the east, because the enemy came from Bijapur.

## Free
Horses that get thirsty and drink by turns; how many of the enemy must drink before the ring is worth nothing; the button for the answer to the truce: refusing it was possible only in the game. The attack at sunset is told by Sabhasad; here it comes when the truce is refused. That men lose courage one by one and turn round at the sound of a voice. The riders who come round the western hill. That Hambirrao Mohite and not Anandrao leads (the true story says so). The foot soldiers and archers at Nesari.

## Left out
The villages, the plunder of Hubli after the first battle, and any temple. Prataprao Gujar is not shown dying: he is gone when the dust settles.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 11.7 by 13.4 km at the scale of the field. Cut by `python3 tools/geo/bigland.py umrani`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of nala and stream outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 18, 118; 73 tiles to walk from where the player begins, 104 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 116, 129; 103 steps on foot from the player's hall, 60 from where he begins.
- The pass of Nesari, 160 km away, stands on the same field above Umrani. Rock round it keeps the two apart: no way leads from one to the other through the country.
