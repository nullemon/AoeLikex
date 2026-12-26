# The plain of Alaboi, about 5 August 1669

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/alaboi.json`. Sketch plan with north, scale and tile numbers: [alaboi.jpg](alaboi.jpg) (left: the measured ground; right: the land of the game).

North is up. One tile is about 77 m. The player comes from the lower right, through the narrow way between hill and river; the Mughal camp lies at the top. The wider country is in [earthwall.md](earthwall.md).

**The exact place of the battle is not known.** The names agree with this plain, and nobody has dug here.

## Sources
- [S. K. Bhuyan, Lachit Barphukan and His Times](https://archive.org/download/in.ernet.dli.2015.528968/2015.528968.lachit-barphukan_djvu.txt) (1947): read, pages 63 to 71. "Near Alaboi Hill in the vicinity of Dalibari", a vast plain before the Mughal camp, "the level lands touched the Brahmaputra on one side and the Sesa river on the other"; the fight on the plains south of the hill; the four lines, the trenches, the second attack while the Ahoms went home.
- [Battle of Alaboi](https://en.wikipedia.org/wiki/Battle_of_Alaboi): read. The date.
- [The Assam Tribune, Moidams believed to be of Alaboi martyrs](https://assamtribune.com/moidams-believed-to-be-of-alaboi-martyrs-discovered): read. Hundreds of small mounds near Posoria village in the Dadara area, on Molong Pahar in the Sitalabari forest. People there say that they are the graves of the fallen. Not dug.
- [Kamrup district](https://kamrup.assam.gov.in/about-us/battle-alaboi-and-saraighat) **(x)**: "Alaboi near present day Dadara, Village-Pacharia".
- [E. Gait, A History of Assam](https://archive.org/download/historyofassam00gait/historyofassam00gait_djvu.txt) (1906): read, a defeat of 1669 near Sessa, with the loss of the ships, and Lachit severely blamed. Whether this is Alaboi is not clear.
- Today's map (OpenStreetMap) and a photograph from above, taken in the dry season: looked at only, for the banks, the sand and the hills. Coordinates of temples and stones: OpenStreetMap and [Wikidata](https://www.wikidata.org/).

## Coordinates and tiles
| Mark | Lat, lon of the tile | Tile | How we know |
|---|---|---|---|
| Alaboi hill | 26.2425, 91.6515 | 58, 24 | **guessed**: the northernmost of the three small hills north-east of Dadara; it is wooded today |
| Mughal camp | 26.2385, 91.6440 | 55, 35 | "near Alaboi Hill"; exact place guessed |
| Dadara | 26.2179, 91.6258 | 60, 73 | today's village, OpenStreetMap |
| Trenches | 26.2130, 91.6410 | 79, 64 | **guessed**, where the plain narrows towards the way home |
| The narrow way | 26.1914, 91.6452 | 105, 82 | foot of the ridge at the river, measured |
| The bank | 26.1868, 91.6640 | 127, 69 | Ahom line at Sarai, see earthwall.md |
| Molong mounds | 26.2345, 91.6530 | 68, 31 | **guessed** near the wooded hills; the article gives no coordinates |

## Real
The plain, as flat as a table, the ridge of Agyathuri in the east, the three small hills in the north, the Sesa with its bends, and the narrow way of about 400 m between ridge and river: the only road home. This fits the words of the sources better than any other plain we looked at.

## Squeezed
Nothing. The Sesa is 20 to 40 m wide in truth and is drawn wider, or its bends would vanish.

## Guessed
- **The Brahmaputra.** Below the rocks it wanders. We took today's northern bank and filled the sands, because in August the river is at its highest. In 1669 the bank may have lain elsewhere by a kilometre and more.
- The Sesa in today's bed; its four fords.
- That the rice stood in water. In August it does; how much, and how it hindered the horses, no source tells.

## Where sources differ
- 5 August (Wikipedia) or no day at all (Bhuyan); one report names the 14th **(x)**.
- Ten thousand dead is the number of the Assamese chronicles only.
- Madanavati: Assamese chronicles only.
- The present town of Dalbari lies 30 km farther to the north-west. "Dalibari" of the chronicle was near the front and is not that town, as far as we can see.

## Left out
Roads and villages of today, the great sands of the dry season.

## Free
Trees, animals, wells.

## To build
Walls: none, but the end of the Ahom line at the lower right.

| What | Tiles | Note |
|---|---|---|
| Ahom line with gate | from 124, 64 to 127, 76, gate at 126, 69 | bank of earth; who comes through is safe |
| Four Ahom lines | at 73, 58; 74, 60; 77, 61; 78, 64 | the chronicle counts four; the first men wear the white of Brahmins, as a trick |
| Trenches | 69, 71 to 81, 59, and a second row 82, 77 to 91, 65 | dug by the player; pointed bamboos in them |
| Lachit's place | 94, 73 | watched from a distance, behind screens |
| Mughal camp | round 55, 36 | about 12 tents, Raja Ram Singh's red tent, his elephant, drum house |
| Horse lines | 50, 42 and 63, 39 | |
| Guns | 54, 45 | three light guns; not told for this day |
| Boats of the Ahoms | on the water at 89, 89 | "a detachment of Assamese soldiers" stopped riders at the river |
| Dadara | 60, 73 | 7 houses of bamboo and thatch; the people have left |

## As built in the game (js/missions/lachit_alaboi.js)
Everything in this list is **ours**, chosen for the play, unless it says otherwise.
- **The Ahom line** closes the way at the lower right: a bank from the foot of the ridge (121, 64) to 125, 64 and down to the river at 125, 75, with its gate at 125, 68 to 71. It is drawn with the palisade of the first age until the earth bank has its own picture. Who comes within 4.5 tiles of the gate (123.5, 69.5) is through and safe. Within 7 tiles of the gate the horsemen turn round: the arrow-shot of the bank.
- **The four lines** stand at the start round 75, 61, facing the camp; Lachit Borphukan on the road behind them at 93, 73 (the chronicle: he watched from a distance).
- **Digging before the fight is ours.** In Bhuyan's book the first three lines of the Ahoms were broken first, with heavy losses; only then did Lachit Borphukan order trenches to be dug, in the middle of the battle, and those stopped the riders. The game lets the men dig before the horsemen come, so that the player has a plan to make. The words after the battle tell it as the book does.
- **Seven places for trenches**, three pieces each. Four in a row across the way from the camp (61, 64; 67, 58; 73, 52; 79, 46), two at the mouth of the narrow way (91, 81; 97, 75), one in the narrow way (104, 81). The chronicle tells of trenches with the Ahom lines; where they lay is not told, and the rows of the table above were moved forward so that the first row lies before the lines.
- **A trench** stops the horses that ride into it for ten seconds (six on Standard: with ten the good plan won every time there) and costs each half its strength; a piece holds four to seven horses and is then trodden flat. A horseman whom no trench has stopped strikes half as hard again (the gallop). Both are rules of the game. Bamboo points in the ditches are an Ahom custom reported by the Persian writers (Gait); for this day they are our guess.
- **The first Mughal force** comes in four bodies, a minute apart, the first led by the rider called Madanavati, the last by Mir Nawab. Four bodies are ours (an echo of the four Ahom lines). Madanavati is hit and carried off, never shown dying; Mir Nawab gives up his sword when the last body is beaten near your men (captured: Bhuyan).
- **The great charge**: 48 to 70 Rajput horsemen of Amber leave the camp soon after the last body. Raja Ram Singh stays at his tent and is never a target of the plan. In Bhuyan's book he watched the battle from the seat on his elephant; the tent is ours, because no elephant is on this field.
- **The gate stays shut** until the first force is broken or the great charge has begun: the king's order. Ours.
- **Most of the men**: fifty-five of every hundred on Standard (35 of the 63 on the field), fifty on Easy, sixty-five on Hard. Between the first attack and the second the men have 50 s on Easy and 40 s on Standard to start for the gate (Hard: none); if the first attack is not beaten in time, the gate opens all the same and the same pause runs. The number is the game's; the chronicles' ten thousand dead are told after the battle.
- Dadara: five houses, empty, nobody's target. The Mughal camp: eight tents; no guns, no elephant on the field. No boats.
- Weather: monsoon sky. The rice fields do not slow anybody; that would be right for August and is not built.

## What may be fought over, and what not
Fought over: the plain, the trenches, the road home. Never a target: the village, its rice, the hill of the **mounds** (68, 30), which people of today honour as graves: in the game of 1669 there are none yet, only wood. The tents of the Mughal camp stand at least five tiles from that hill (the nearest at 62, 33), the nearest trench is 28 tiles away, and no order of the battle sends anybody there.

**Changed after a hand player's list of faults:** one word throughout: the Mughal riders are the first attack, the Rajput horsemen the second. The first message says that the army must meet the first attack at the trenches and that the gate in the bank is shut until that attack is over; the panel shows the gate's state, the second way to win, and the trenches as rings (seven, three pieces each). Home is behind the bank: a man counts when he has gone through the gate by order (the place INSIDE), and before the gate opens nobody gets through. Lachit Borphukan stands behind his four lines at the start. The more men stand in a ring the faster they dig, up to sixteen; ranks that reach over the edge of a ring close up into it, and when a trench is ready its diggers go on to the nearest ring that is not. Men of the army who stand idle within eight tiles of an enemy join the fight. A horse is held 14 s at a trench on Standard (Easy 16, Hard 10), and dust shows where it went down. **Eased on Easy and Standard:** the first attack begins after 285 s (Easy 300), the men dig 1.4 times as fast (Easy 1.5; Hard 0.85), a piece of trench stops six horses on Standard, the first attack is 0.75 of its number (Easy 0.7), the second has 56 horsemen and comes at the earliest 8 s after the first is beaten. No place names stand on the small map: the game has no such labels for a battle yet.
