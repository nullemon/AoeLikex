# Kalinga, about 261 BCE (chapter `kalinga`)

Real ground by Dhauli and Sisupalgarh, just south of Bhubaneswar, Odisha. Built 25 December 2026. Recipe: `tools/geo/places/kalinga.json`; battle: `js/missions/ashoka.js`.
**(x)** = read only as an extract in a search result, or remembered.

**Centre** 20.2118 N, 85.8490 E. **Cut** 4.9 by 5.7 km. **North is turned 35 degrees to the right**: the walls of the city stand 10 degrees off north and so lie along the grid, without being bent. **Scale** 45 m to a tile.

## Where was it? Not known
- No ancient text names a battlefield. That it was by Dhauli hill on the Daya is **presumed** ([Kalinga War](https://en.wikipedia.org/wiki/Kalinga_War), [Daya River](https://en.wikipedia.org/wiki/Daya_River)), mainly because Ashoka's edicts were cut there. The 13th edict speaks of a conquest, not of one battle.
- **Tosali**, the seat of his officers named in the Dhauli edicts, is looked for at Sisupalgarh, at Dhauli, or at Radhanagar in Jajpur ([Tosali](https://en.wikipedia.org/wiki/Tosali); Upinder Singh, [Gonda lecture 2022](https://storage.knaw.nl/2022-11/Inscribing-power-on-the-realm-Gonda-Lecture-28-web.pdf) (x)). Sisupalgarh may instead be Kharavela's Kalinganagara. The game never calls the city Tosali.

## What is known
- **Year:** the eighth after Ashoka's consecration, usually 261 BCE. The season is unknown.
- **The hill:** Dhauli, on the left (south) bank of the Daya ([ASI report](https://ignca.gov.in/asi_reports/orkhurda280.pdf) (x)). The measured heights show the Daya bending round its north and west foot, and the Bhargavi leaving it east of there.
- **The city** ([Sisupalgarh](https://en.wikipedia.org/wiki/Sisupalgarh)): nearly square, 1,125 by 1,115 m on the crest, 10 degrees clockwise off north, **two gates in each side**. Its rampart is still seen in the heights.
- **Inside:** long streets lead in from the eight gates and form a grid (survey with instruments); reservoirs; a pillared building of stone near the middle, perhaps of a palace; stone-footed houses; open ground (Smith and Mohanty, [UCLA papers](https://anthro.ucla.edu/wp-content/uploads/2025/11/2009MohantyandSmithME.pdf) (x)). The pillars are not dated to Ashoka's time with certainty.
- **Gates:** the one dug in 1948 had a passage 7 m wide, two doors, guard rooms and stairs ([Puratattva](https://www.puratattva.in/sisupalgarh-an-early-historical-city-of-odisha/) (x)).
- **Date of the rampart, disputed:** 2nd century BCE by the first dig (Lal), after the war; 510 to 400 BCE for the north side by the later one (Smith and Mohanty 2016, on the same Wikipedia page), before it. We follow the later one, so the wall stands. The brick on top is thought to be younger (x).
- **After the war:** the diggers found no break; the city went on and grew ([Smith and Mohanty 2012](https://anthro.ucla.edu/wp-content/uploads/2025/11/2012_smith_and_mohanty_backdirt_sisupalgarh.pdf) (x)).
- **Way of the army:** perhaps through Sarguja (Chakrabarti, in the article on the war).
- **Coast:** the delta has grown and Chilika was once an open bay ([study](https://www.researchgate.net/publication/316922150_Morphological_Reconstruction_of_Southern_Mahanadi_Delta_and_Chilika_Lagoon_India_-_a_critical_study) (x)). We found no dated shore line for the 3rd century BCE. The sea is some 45 km off today and lies outside this cut.
- **Moat:** a southern one is probable from ground radar. Yule warns that it was not today's Gangua stream (x). As its line and width are not known to us, it is left out.

## What is unknown
Everything about the fighting: camps, numbers, ways, whether this city was attacked at all, the name of Kalinga's king; the river beds of that time; fields, villages and woods.

## Sketch in tiles
Picture: [kalinga.jpg](kalinga.jpg) (north arrow, scale). x and y count on the 72-tile square, without `O`.

| Place | Lat, lon | Tile |
|---|---|---|
| City, middle | 20.2266, 85.8530 | 58, 18 |
| Its walls | | x 43 to 72, y 3 to 32 |
| Gates | | 4 tiles wide, from the 7th and 19th tile of each side, counted from 0 |
| Dhauli | 20.1922, 85.8390 | 40, 107 |
| Ashoka's camp | 20.1985, 85.8495 | 61, 87 |
| Fords | 20.2118, 85.8420; 20.2098, 85.8512; 20.2087, 85.8605 | 39, 58; 61, 59; 83, 58 |

## Real, squeezed, guessed, free
- **Real:** the hill, the Daya and the Bhargavi (today's beds, measured), the city's place, size, turn, eight gates, streets in a grid, reservoir, great building in the middle.
- **Squeezed:** the city has 30 tiles to a side instead of 25. The rivers are drawn some 230 m wide.
- **Guessed:** that the battle was here; that the wall stood; the camp below Dhauli on the left bank; what stood in each block; which gates were watched; the old river beds.
- **Free:** ore, fruit, trees, fields, the fords, Ashoka's Royal Hall and workshops.
- **Left out:** the rock edict with its elephant (later than the war), the peace pagoda of 1972, the later temples of Bhubaneswar, bridges, canals, the Gangua drain, today's houses.

## The blocks of the city
**Certain:** a street led in from each of the eight gates, and together they formed a grid; there were several stone-lined tanks, wells, stone-footed houses, open ground, and the pillared building in the middle (sources above). **Seen only as search extracts:** houses averaged 7.5 by 10 m, had tiled roofs, two or three rooms and a veranda; the diggers guess 20,000 to 25,000 people, on a city of a later date than the war.

**In the game:** 25 buildings inside the wall: the hall, thirteen houses, a market, a store, the yards of the soldiers, a tank and four guard houses, in the blocks between the streets. Every street is four tiles wide, far wider than the real ones, because armies and elephants must pass. South of the hall lies an open square of 16 by 14 tiles, where 80 men stand in rows. Two rice fields lie outside the northern wall.

**Guessed:** which block held what, the market by the northern gates, and the place and size of the square; the sources speak only of open ground. One tank stands for several.

## How it is played
The gates are shut. Those towards the river and the camp (south and west) are watched and have a guard house behind them; those to the north and east are not. The way over the eastern ford to the eastern gates is longer and safer. Practice player: `node tools/tests/kalinga.mjs <difficulty> <seed> [smart | east]`.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 9.5 by 11.1 km at the scale of the field. Cut by `python3 tools/geo/bigland.py kalinga`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Bhargavi and Daya outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 103, 118; 54 tiles to walk from where the player begins, 121 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 143, 78; 94 steps on foot from the player's hall, 86 from where he begins.
