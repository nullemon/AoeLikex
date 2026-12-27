# Ponda, April to May 1675

Cut by `tools/geo/places/ponda.json`; the fort, the camp and the armies are set in `js/missions/shivaji_ponda.js`. Sketch plan: [ponda.jpg](ponda.jpg) (left: the measured ground; right: the land of the game). North is up on the screen. One tile is about 60 m; the land is 110 by 127 tiles.

## Sources
- [Ponda Fort](https://en.wikipedia.org/wiki/Ponda_Fort): 15.41278 N, 73.98917 E, on a hill at Farmagudi; laterite and mud; destroyed by the Portuguese in 1549, besieged in vain in 1666, taken in May 1675; Sambhaji Maharaj later pulled the old fort down and built Mardangad nearby.
- [Siege of Ponda](https://en.wikipedia.org/wiki/Siege_of_Ponda): 2,000 horse and 7,000 foot; 500 ladders and 500 gold bracelets (called a legend there); Bahlol Khan came no farther than Miraj, because the mountain road was blocked with felled trees; Muhammad Khan among the few who were spared.
- Sarkar and the English Records, read when `docs/writing/shivaji.json` was written (four mines found and stopped; the bank of earth close to the wall); the links stand there.
- Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/).

## Real
The low hills round Farmagudi and Ponda; the high wooded massif in the north-east; the narrow valley at its southern foot through which one comes down from the mountains, and the hill that closes it in the south.

## Squeezed
The country, 6.6 by 7.6 km. The fort is drawn far too large (about 1 km across), so that there is room for soldiers in it; its square shape is not measured. Miraj is 170 km away: Bahlol Khan "leaves" it and stands in the valley less than three minutes later. In truth he never came down to Ponda at all. About a month takes ten minutes.

## Guessed
Where the first fort stood: the coordinates are those of today's fort, which Wikipedia also calls a rebuilt one. Which road was blocked: only "the mountain road" is told; the valley east of Ponda is the natural way down on this piece of land. The camp in the south-east. Three barriers.

## Free
That ladders and barriers use the same wood, and the amounts; that miners fill the ditch with it; the sallies from the gate against miners and ladders; that Bahlol Khan's men cut through the trees one barrier after another; that a second place at the northern wall can be prepared. One mine instead of four. Whoever gives up is spared: in truth nearly the whole garrison was killed, and the true story after the battle says so.

## Left out
The temples of the Ponda country, among the best known of Goa: none is shown and none is near the fighting. The raids into Portuguese villages and the ten boats with food (the true story tells of the boats).

## After the second reader (26 December 2026)
From `docs/writing/REVIEW-shivaji-last.md`, which names the books and pages (*English Records on Shivaji*, letters 81–95).
- **Bahlol Khan** was within two days of Ponda with an army strong enough (Karwar, June 1675, letter 95), not held at Miraj. The road was blocked with felled trees and lined with men (Rajapur, 31 May, letter 91); the English at Karwar wrote that he also took 50,000 pagodas to stay away.
- **How the fort fell:** the first four mines were countermined (Karwar, 20 April, letter 81). The Jedhe chronicle says that it was captured "by firing a mine"; Grant Duff and Kincaid say the same. The English letters, nearest in time, say that it was taken and nearly all in it put to the sword; Muhammad Khan saved himself and four or five more by promising the other forts, and was put in irons (letters 85, 88).
- **The 500 ladders and the gold** are in a letter of 3 May 1675 (letter 83), not a legend; "bracelets" is Sarkar's reading of "shackles" of gold.
- **The day:** more likely 1 or 2 May 1675 (old calendar) than 6 May. "6 May" and "16 May" are the same day in two calendars.
- **"Destroyed by the Portuguese in 1549"** (above, from Wikipedia) was not found: Pissurlencar, *Portuguese-Mahratta Relations*, pp. 73–74, has the fort burnt in 1547 and pulled down in December 1556, and built again both times.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 12.9 by 14.7 km at the scale of the field. Cut by `python3 tools/geo/bigland.py ponda`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 71, 152; 74 tiles to walk from where the player begins, 88 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 15, 143; 67 steps on foot from the player's hall, 108 from where he begins.
