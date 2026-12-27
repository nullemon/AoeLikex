# Vellore, May 1677 to summer 1678

Cut by `tools/geo/places/vellore.json`; the fort, the camp and the armies are set in `js/missions/shivaji_vellore.js`. Sketch plan: [vellore.jpg](vellore.jpg) (left: the measured ground; right: the land of the game). North is up on the screen. One tile is about 40 m (64 m in the strip between the fort and the hills); the land is 110 by 127 tiles and shows 4.4 by 5.1 km.

## Sources
- [Vellore Fort](https://en.wikipedia.org/wiki/Vellore_Fort): 12.92083 N, 79.12833 E, at about 220 m; built in 1566 under the Vijayanagara kings, of granite, 133 acres (about 730 m across); double walls and a wide wet ditch all round, in which, an old saying goes, ten thousand crocodiles once swam; held by Bijapur from the 1650s, by the Marathas from 1678 to 1707. The temple of the fort stood then and was used as an arsenal for a long time; the mosque is of the time of the Nawabs of Arcot and the church of 1846.
- [Sajra and Gojra Forts](https://en.wikipedia.org/wiki/Sajra_and_Gojra_Forts) (an article that rests on one source, and says so): two small forts built in 1678 on the hill east of the town, nearly 2 km from the fort, which they overlooked, "allowing it to be effectively bombarded"; Narhari Rudra with 2,000 horse and 5,000 foot; fourteen months; surrender on 21 August 1678.
- Sarkar (gun batteries on the hills; Abdullah Khan, 2,300 men at first, some 300 at the end; the terms), Takakhav, Kincaid and the English diary at Madras, read when `docs/writing/shivaji.json` was written; the links stand there, with what the books do not agree on.
- Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/).

## Real
The flat ground of the town at 200 to 230 m. The broken range of granite hills that rises about 1.2 km east of the fort to more than 450 m, with its two spurs towards the town and the valleys between them. The fort: its place, its size (17 tiles, about 700 m), its ditch full of water on every side, and one way in over the water. That the hills look down into the fort and the fort cannot reach them easily. The road from Jinji comes from the south. Abdullah Khan, of African descent, commanded; Narahari Rudra led the siege after Chhatrapati Shivaji Maharaj had ridden on.

## Squeezed
The plain between the fort and the foot of the hills, about 1.1 km, has only 0.55 of its room. Fourteen months take about ten minutes; a "month" in the task box is 45 seconds, and the king's patience ends after twenty of them. 7,000 besiegers are about 50 soldiers and 18 workers; 2,300 defenders are a bar that runs down, and of them only the night parties are seen. Jinji is 65 km away: its carts come in at the southern edge.

## Turned
The fort is drawn square along the lines of the tiles, so its corners point north, east, south and west; the real fort is an uneven four-sided work whose sides face those ways, about 45 degrees round from ours. Its gate and causeway are on the side towards the hills (south-east on the screen; today's entrance is in the east).

## Guessed
Which tops carried the two small forts. Wikipedia puts both on one hill and gives a point that lies on flat ground at the foot; we took the two nearest tops of the range that look into the fort, Sajra 2 km east of it (456 m) and Gojra 1.3 km north of that (379 m). Which name belongs to which top is not known to us. Where the camp lay: south of the fort, on the road from Jinji, out of reach of the walls. The road to the north by which grain is carried in. The buildings inside the fort (a house for the commander, storehouses, a tank, a few houses): no plan of 1677 was found.

## Free
The fields round the camp and that the camp must be fed from them (the true story says that the farms are invented); the carts every 72 seconds with rice, stone and two men; three towers that make a fort and two guns in each; the stone on the rock south of Sajra; the parties that come out at night against fields, storehouse and towers; the men with sacks on the north road; the balls shot from the fort at the towers by day; hunger and fever shown as one bar; the button "Offer money and land". The guns on the hills aim at walls and storehouses only.

## Left out
The temple inside the fort: it stood then, but nothing sacred is shown inside the walls and nothing sacred is a target. The mosque and the church of the fort are later than 1678. The town outside the walls, the river Palar north of our piece of land, and the crocodiles, which are only spoken of.

## After the second reader (26 December 2026)
From `docs/writing/REVIEW-shivaji-last.md`, which names the books and pages.
- **The two hills are found.** A. F. Cox, *Manual of the North Arcot District* (1881), p. 193: of the three hill forts above the town "Sajjarowghur" is the largest and most southerly, "Gajjarowghur" the next, and the third (Mortizghar, the most northerly) is later. So Sajra is the southern top and Gojra the next one to the north, as the game has them. That the first works were made during the siege is Sarkar's word; Cox does not date them.
- **Jinji is about 80 km from Vellore** in a straight line, not 65.
- **How it ended** (Fort St. George, *Diary and Consultation Book 1678–1679*, pp. 105, 119): Abdullah Khan's men had fallen from 1,800 foot and 500 horse to 200 foot and 100 horse. He gave up for 30,000 pagodas, a small fort and land. He received 15,000 pagodas; then the besiegers' people picked quarrels with him, and he left with his family. Foot soldiers sent from Bijapur to relieve him were beaten near Kanchipuram by about 1,000 horsemen of the siege.
- **Who commanded:** Narahari Rudra in Sarkar's later editions; the Jedhe chronicle gives the taking of Vellore to Raghunathpant and Anandrao; the Madras diary has the horsemen under Santaji.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 8.1 by 9.8 km at the scale of the field. Cut by `python3 tools/geo/bigland.py vellore`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 99, 122; 46 tiles to walk from where the player begins, 99 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 8, 108; 97 steps on foot from the player's hall, 67 from where he begins.
