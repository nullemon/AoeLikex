# The Vidyapitha: a house of learning, and what is studied there

The owner's wish (26 December): a university as other games of this kind have one, but Indian; research in it that makes, for example, the soldiers' aim reach farther; each research takes its time by its weight; up to 15 at once.
The rules live in `js/vidya.js`, the building is modelled in `tools/blender/vidya.py`, the button pictures in `tools/blender/studies.py`, the tests are `tools/tests/vidya.mjs`.

## The name

**Vidyapitha**: vidya, knowledge, and pitha, seat. A seat of learning. The owner chose this name and the four looks on 26 December. No page of Wikipedia could be opened for the compound itself, so the name rests on the two words, not on a source.
Others that would fit: **Vidyashala** (hall of learning; plainer), **Pathshala** (a village school: too small for the last ages), **Gurukula** (the house of one teacher, where pupils live: right for the Gram Age only).

What it shows is the worldly side of old Indian higher learning. Of Taxila, John Marshall wrote that students could get instruction there "in almost any subject, religious or secular, from the Veda to mathematics and medicine, even to astrology and archery"; and Taxila "was not a university town with lecture halls and residential quarters, such as have been found at Nalanda": teachers taught in their own houses ([University of ancient Taxila](https://en.wikipedia.org/wiki/University_of_ancient_Taxila)). That is the picture taken: a teacher, a court, a few pupils, books of palm leaf.

**Why the great monasteries are not shown.** Nalanda, Vikramashila, Valabhi and the others were monasteries, and the rule of this game is that no temple, mosque, church or monastery is ever a target and no religious figure is drawn or played. A building that can be attacked and burnt must therefore not be one of them. The Vidyapitha has no shrine, no image, no sign of any faith; its teachers and pupils are plain scholars, not monks and not priests. The subjects carry the old names of worldly sciences (Dhanurveda, the knowledge of the bow; Ayurveda, of long life), nothing of worship is studied.

## The building

One building, key `vidya`, 3 by 3 tiles, 175 wood and 75 stone, 45 seconds, 600 health (more in later ages, as for all buildings), armour 2. From the Nagar Age (until 27 December from the Gram Age; its Gram look is still seen where a map of one's own puts it). One for each side at a time; if it is lost a new one may be built. Only in open matches: a battle of the campaign has it only if its mission says `learns`.

| Age | Look |
|---|---|
| Gram | A thatched hall open to a swept court; the teacher sits on the earthen seat round a living neem, grown as the neems of the map are (`game_tree` in `vidya.py` uses `trees.py`); nobody fells it, four pupils before him; a bed of healing plants, a straw target with bows |
| Nagar | A court of burnt brick with pillared verandas under tiles, an upper room with a barrel roof; shelves of palm-leaf books; the teacher on a low seat, pupils round him |
| Kila | A hall of dressed stone, two storeys of pillars; in the court a stone with a gnomon and the copper bowl of the water clock |
| Shahi | A college of red stone and white marble with a library hall behind a pierced screen; gnomon, a sphere of brass rings, a small fountain |

The scholars are part of the picture: they are not people of the game, cannot be chosen, struck or killed. In the pictures of the hurt and of the fallen building they are not there (`PEOPLE` in `vidya.py`): they have left. Nobody is shown harmed.
The gnomon and the instruments of the last two ages follow what Aryabhata describes (gnomon, shadow instrument, water clocks) and the great stone instruments Jai Singh built between 1724 and 1735 ([Jantar Mantar](https://en.wikipedia.org/wiki/Jantar_Mantar)); the building itself is not a copy of any one that stands.

## The studies

Each is bought once for the whole side. Each runs **on its own clock**: up to **15** together (the board says "Studies running n of 15"; the sixteenth is refused with a notice). A running study can be called off and its whole cost comes back. If the building is destroyed or pulled down, what was running stops, its cost comes back (as for soldiers waiting in a building that falls) and its progress is lost; what was finished stays known. A saved match keeps both.

| Name | Row | Age | Effect | Price | Time | What it rests on |
|---|---|---|---|---|---|---|
| Long Draw | Dhanurveda | Nagar | Arrows of your soldiers fly 1 tile farther | 150 food, 150 wood | 60 s  Dhanurveda: "an ancient treatise on the science of archery and its use in warfare" ([Dhanurveda](https://en.wikipedia.org/wiki/Dhanurveda)). Every arrow hits, so a better aim is told as a longer reach. |
| Master Bowmen | Dhanurveda | Kila, after Long Draw | Arrows of your soldiers fly 1 more tile | 250 food, 200 wood, 100 gold | 120 s  The same. Archery was taught at Taxila ([University of ancient Taxila](https://en.wikipedia.org/wiki/University_of_ancient_Taxila)). |
| Closed Ranks | Dhanurveda | Nagar | Foot soldiers take 1 less from every blow | 150 food, 100 gold | 60 s  A rule of the game: foot soldiers drilled to stand close. No source was read for it. |
| Matchlock Drill | Dhanurveda | Shahi | Matchlock men load 15% faster | 200 food, 200 gold | 75 s  Loading by counted steps. A rule of the game; no Indian drill book was read for it. |
| Village Physician | Ayurveda | Nagar | Villagers have 10 more health | 100 food | 30 s  Medicine was one of the subjects Taxila was known for; Charaka is said to have studied there (University of ancient Taxila). |
| Field Surgeons | Ayurveda | Kila | Wounded soldiers who rest away from the fight get well anywhere, not only beside the Royal Hall | 250 food, 75 gold | 75 s  The Sushruta Samhita has "historically unique chapters describing surgical training, instruments and procedures" ([Sushruta Samhita](https://en.wikipedia.org/wiki/Sushruta_Samhita)). |
| Healing Herbs | Ayurveda | Shahi, after Field Surgeons | Resting soldiers get well twice as fast | 350 food, 150 wood | 90 s  The same book "contains descriptions of 1,120 illnesses, 700 medicinal plants" (Sushruta Samhita). |
| Horse Care | Ayurveda | Nagar | Horsemen and chariots have 10% more health | 175 food, 75 wood | 50 s  Shalihotra, the old Indian teaching on the care of horses ([Shalihotra](https://en.wikipedia.org/wiki/Shalihotra)). |
| Elephant Care | Ayurveda | Kila | Elephants walk 10% faster | 250 food, 100 wood | 60 s  The same tradition has a book on elephants, "including the anatomy of elephants" (Shalihotra). Care, not armour: Elephant Armour stays at the Elephant Yard. |
| Signal Drums | Arthashastra | Nagar | Towers, watchtowers and the Royal Hall see 3 tiles farther | 100 wood | 30 s  A rule of the game. Drums as signals are common knowledge; no source was read. |
| Scouts | Arthashastra | Nagar | Horsemen see 3 tiles farther | 100 food, 50 gold | 45 s  "The Arthashastra dedicates many chapters on the need, methods and goals of secret service" ([Arthashastra](https://en.wikipedia.org/wiki/Arthashastra)). In the game only sight grows; nobody spies. |
| Weights & Measures | Arthashastra | Nagar | The dealers of the market keep 5 in a hundred less | 100 wood, 50 gold | 45 s  Among the offices the Arthashastra lists in book II: "standards for balances and weight measures, standards for length and time measures" (Arthashastra). |
| War Office | Arthashastra | Shahi | Soldiers are trained 15% faster | 350 food, 200 gold | 120 s  The Arthashastra wants the state's "armed forces prepared and resourced" (Arthashastra). The office itself is a rule of the game. |
| Royal Roads | Arthashastra | Kila | Villagers and soldiers on foot walk 12% faster | 150 wood, 150 stone | 150 s  The king "should keep trade routes [roads] clear" (Arthashastra). How much faster is a rule of the game. |
| Water Clock | Ganita and Jyotisha | Nagar | Studies take 15% less time | 75 wood, 25 stone | 30 s  "Water clocks called ghati or kapala that measure time in units of nadika (around 24 minutes)"; "a floating and sinking copper vessel is mentioned in the Surya Siddhanta" ([Water clock](https://en.wikipedia.org/wiki/Water_clock)). |
| Builders' Geometry | Ganita and Jyotisha | Nagar | Villagers build 25% faster | 100 food, 50 stone | 60 s  Aryabhata's Ganitapada covers "measurement, arithmetic and geometric progressions, gnomon / shadows" ([Aryabhata](https://en.wikipedia.org/wiki/Aryabhata)). |
| Rule of Three | Ganita and Jyotisha | Kila | Stone throwers and cannon aim at where a marching enemy will be | 150 wood, 100 gold | 75 s  The *trairashika*, the rule of three, in the words of Aryabhata ([Trairashika](https://en.wikipedia.org/wiki/Trair%C4%81%C5%9Bika)). That gunners reckoned with it is a rule of the game, not a record. |
| Season Calendar | Ganita and Jyotisha | Nagar | Fields are harvested 15% faster | 100 food, 75 wood | 45 s  Jyotisha as the keeping of time and seasons (Water clock, Aryabhata). No horoscope, no omen. |
| Siege Reckoning | Ganita and Jyotisha | Kila | Stone throwers and cannon hit buildings 15% harder | 200 wood, 150 gold | 90 s  A rule of the game: range and weight reckoned before the shot. |
| Fortification | Shilpa | Kila | Walls, gates and towers are 20% stronger | 150 wood, 200 stone | 75 s  "The description of fortifications in the Arthashastra is pretty accurate when compared with archaeological remains" (Schlingloff, in Arthashastra). |
| Arrow Slits | Shilpa | Shahi, after Fortification | Towers and the Royal Hall shoot 1 tile farther | 250 stone, 150 gold | 90 s  A rule of the game. It keeps towers ahead of archers who have learnt both reach studies. |
| Mail and Plate | Shilpa | Shahi | Horsemen take 1 less from every blow | 250 food, 250 gold | 100 s  A rule of the game. The page Indian armour, used in improvements.md for the quilted coat, was not read again for mail with plates. |
| Gun Founding | Shilpa | Shahi | Matchlocks and cannon hit 10% harder | 150 wood, 250 gold | 100 s  A rule of the game. Mughal artillery is the page used in improvements.md for the gun carriages; it was not read again for the founding of guns. |

**The numbers are rules of the game, not measured facts.** In particular:

- Arrows, javelins and bullets never miss, so the aim of an archer cannot be made better as such. (Heavy shots can miss since 1 January 2027, in open matches: a cannon ball or a thrown stone comes down where the enemy stood when it was let off. *Rule of Three* lets the gunners aim ahead of who marches.) The owner's example (10 blocks to 14) is done in two steps of one tile, 6 to 7 to 8 for an archer (his sight grows with it, or he could not use it): a third more in all, close to the example's two fifths, but not in one step, because archers who outreach every tower would leave the spearmen and the walls without work. Arrow Slits lets towers keep up (Kila tower 8 + 1).
- Nothing makes a unit useless against what beats it: bonuses against kinds of soldier are untouched; armour grows by 1 only (a spearman's blow against a horseman loses 1 of many); speed by a tenth.
- Times run from 30 seconds for village knowledge to 150 for the Royal Roads, which change the whole kingdom.
- The thirteen improvements of the other buildings (improvements.md) stay where they are, and no study does again what one of them does: Stronger Bow Strings makes arrows hit harder, Long Draw makes them fly farther; Quilted Coats gives health, Closed Ranks armour; Elephant Armour health, Elephant Care speed.

## The board

While the player's Vidyapitha is the one chosen building, a strip of the bar's own carved stone stands right above the bar (`#studies` in `js/ui.js`, `css/game.css`): at the left its name, how many studies run and what the pointed study gives; then five columns, one for each subject. A study is a stone tile with its picture, its name and its price beside it. While it is studied its tile is the lit one and a strip fills beside the time left; a study that is known has a small stone stud in the corner of its tile; one that waits for an age or for another study is dim, and pointing at it says why. A click begins a study, a click on a running one calls it off. If the building would lie under the strip, the view moves up so that it stays in sight.

## The rival

The computer builds a Vidyapitha once it has 14 villagers and 4 soldiers (Easy from minute 22, Standard from about minute 9, Hard from minute 7). Its studies have a turn of their own beside the improvements: Easy one at a time, Standard two, Hard four, each paid out of what is left after the next building and a few soldiers, and never more for learning than a twelfth of all it has gathered. It takes first what pays early for what it has: the Season Calendar when it has fields, Long Draw when it has archers, Closed Ranks, Horse Care, then Builders' Geometry, Royal Roads and the War Office; what only helps to see or to trade comes last (`FIRST` in `js/vidya.js`). For one of the first eight it saves; it does not buy a lesser one meanwhile.
What that brings is measured by `tools/tests/vidya_gain.py`: the same match with the building for nobody, for one side only, for the other only.

Measured on 26 December, Standard, 20 minutes, each side against itself in the match where nobody studies:

| Seed, side | Studies known | Goods gathered | Soldiers raised | Killed | Lost |
|---|---|---|---|---|---|
| 3 A | 4 | 11875 to 12281 (+3.4%) | 43 to 47 | 11 to 20 | 14 to 22 |
| 3 B | 5 | 12310 to 12488 (+1.4%) | 45 to 44 | 14 to 14 | 11 to 12 |
| 5 A | 4 | 13660 to 13908 (+1.8%) | 65 to 51 | 25 to 26 | 24 to 22 |
| 5 B | 2 | 13082 to 13302 (+1.7%) | 48 to 49 | 24 to 18 | 25 to 16 |
| 8 A | 5 | 13089 to 13542 (+3.5%) | 49 to 47 | 21 to 16 | 14 to 26 |
| 8 B | 5 | 13182 to 13116 (-0.5%) | 53 to 44 | 14 to 12 | 21 to 13 |
| 11 A | 6 | 13655 to 13831 (+1.3%) | 52 to 46 | 30 to 28 | 17 to 16 |
| 11 B | 0 | 13293 to 13338 (+0.3%) | 49 to 50 | 17 to 15 | 30 to 34 |

Mean: goods +1.6%, three soldiers fewer raised, fights unchanged. By minute 20 the studies pay back a little in goods and nothing that can be seen in the fights. (The matches were played in pieces of 400 seconds and taken up again from a saved game, all three of a seed alike.)

## Not done

Hindi names for the board; sounds of its own; a mission that uses it.
