# From the Pravara to the fort Patta, November 1679

Cut by `tools/geo/places/lastride.json`; the guards, the hidden paths and the pursuit are set in `js/missions/shivaji_last.js`. Sketch plan: [lastride.jpg](lastride.jpg) (left: the measured ground; right: the land of the game). North is up on the screen. One tile is about 218 m; the land is 78 by 90 tiles, about 24 by 28 km, round 19.665 N, 73.900 E.

## Sources
- [Patta Fort](https://en.wikipedia.org/wiki/Patta_Fort): 19.707278 N, 73.836278 E, about 1,392 m above the sea, in the Kalsubai range between Nashik and Ahmednagar; also called Vishramgad; taken by Moropant Pingale in 1671, lost in 1672, taken again in 1675; "Shivaji Maharaj arrived at this fort in November 1679 after fleeing the battle at Jalnapur. The Mughal army trapped him on three sides. Thanks to Bahirji Naik [...] Shivaji was able to reach Patta safely." The article asks for more sources itself.
- [Shivaji](https://en.wikipedia.org/wiki/Shivaji) for the year and the end of his life. Wikipedia has no article of its own on the fight near Sangamner (looked for on 26 December 2026).
- Sarkar (Ranmast Khan, Sidhoji Nimbalkar, Kesari Singh's warning, Bahirji's unknown path, three days and nights to Patta), Sabhasad, Kincaid, Grant Duff and the English letters, read when `docs/writing/shivaji.json` was written; the links stand there, with what the books do not agree on.
- Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/).

## Real
The relief: the open valley north of the Pravara in the south-east at about 600 m, the two chains of basalt hills that lie across the way to the north-west, 250 to 400 m above the valleys, and the high ground of Patta at more than 1,000 m. The gaps Pass1 and Pass2 are real low places in these chains. The fort Patta stands where the real one stands (our mark is about 1 km east of the top, on the side one climbs from).

## Squeezed
From Jalna to Patta is about 200 km, and the fight in which Sidhoji Nimbalkar fell was near Sangamner, some 40 km east of the fort. The land shows only the last 25 km. Three days and nights take about eight minutes: a night with its short grey morning passes in 170 seconds, and it is dark nearly all the way. Some thousands of riders are 26, with eight loads; every post of the emperor's riders is 14 to 18.

## Closed and opened by us
Four low places in the chains that the measured ground leaves open are closed (`shut` in the recipe), so that each chain has one known pass and one hidden path. The two hidden paths (Door1 to Exit1, Door2 to Exit2) follow real gullies, but they are cut wider than the heights give, to seven tiles, so that a column can pass, and their mouths are grown over with thorn until Bahirji has found them. One more gully in the south-west is opened so that no ground lies shut in.

## Guessed
The whole way. No book says by which valleys Bahirji Naik led the army; they say only that it was a path nobody knew and that it took three days and nights. We laid the ride from the south-east, from the side of Sangamner, because the fight was there. That the emperor's riders stood at the passes and closed in "on three sides" is told; where they stood is ours.

## Free
That a load left on the ground draws the guards of a way out from their place, and that they carry it off; the two resting places; the six riders who can be sent back to Sidhoji Nimbalkar; the lights of Patta.

## Left out
The river Pravara itself, which runs just south of our piece of land. The villages of the valleys: no unarmed people are in this battle. The temple on the fort Patta and the caves below it: nothing sacred is shown here. The oxen that carried the loads are led away and never harmed.

## After the second reader (26 December 2026)
From `docs/writing/REVIEW-shivaji-last.md`, which names the books and pages.
- **"Because the fight was there"** (above) should read: because Grant Duff (p. 210) puts the fight near Sangamner. Sabhasad and the Jedhe chronicle name no place; Sarkar took Sangamner out of his later editions and writes "near Jalna". The true story names no place.
- **The treasure:** Sarkar says that much of it had to be given up; Kincaid and Balkrishna say that it came home. The ending now says "much of the treasure".
- **The loss:** the printed English letter (Rajapur, 30 December 1679, letter 467) has "above 5000 horse"; Sarkar quotes it as 4,000. The true story says "four or five thousand".
- **Patta was renamed Vishramgad**, the place of rest, after this ride (Grant Duff p. 210, note).
- **The month is settled:** a Bombay letter of 29 November 1679 (letter 447) knows him at Patta.

## The two fights (27 December)
Told: Ranmast Khan struck the rear of the column, and Sidhoji Nimbalkar turned to face him. Ours: that the riders of the Maharaj struck beside him twice before they rode on, that some of his riders went with them, and the fight before the gate, where the horsemen of Patta come down to help.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 47 by 54 km at the scale of the field. Cut by `python3 tools/geo/bigland.py lastride`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 147, 58; 30 tiles to walk from where the player begins, 141 from the enemy. 17 of the 625 tiles were too steep and have been levelled.
- **Room for the enemy's camp:** 25 by 25 tiles round 117, -4; 74 steps on foot from the player's hall, 89 from where he begins.
