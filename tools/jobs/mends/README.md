# Mends for the battles of Chhatrapati Shivaji Maharaj and Maharana Pratap

Made against the coming release: `claude/wizardly-curie-rkbddg` (9c3d40c) with `04_mend4_2`, `08_wide_joined`, `09_wide_mend`, `10_whole` and `11_villages` from `tools/jobs/queue/`. They go on in any order (checked together). Without `11_villages` all but `gogunda.patch` fit too.

- `small_map.patch` keeps share B's mend of `know()` and adds one thing: land that a battle keeps dark on purpose (value 9) stays dark in the wide country too. It goes with The Last Ride and The Lake and the Seven.
- `panhala.patch` holds only the longer times; the palanquin that obeys is online already.
- Withdrawn: Ponda and Pratapgad. With their villages the slow hand wins both 6 of 6 without help.

## Battles fought fully (base: 32825ed3 or later)
- `full_panhala.patch`: takes the place of `panhala.patch`. Changes js/missions/shivaji_rain.js, js/data.js (two new types), js/tally.js and the practice player. Numbers: docs/writing/PLAY-FULL.md. `small_map.patch` was dropped.
- `salher.patch`: every chase ends. Only js/missions/shivaji_salher.js.
- `salher_village.patch` (base fe498c6f or later): a fixed place for the village; cures the early defeats on Hard.
- `full_pavankhind.patch`, `full_mohi.patch`, `full_kolhapur.patch` (base fe498c6f or later): one file each, in any order, also together with `salher_village.patch`.
- `full_mohi_easy.patch` (on top of `full_mohi.patch`), `mouse_dewair.patch`, then `mouse_pratapgad.patch` and `mouse_pune.patch` (both need the new `among()` in `kit.js` from `mouse_dewair.patch`). Base 351226df with the patches of the second lot.

## Single Player
- `single_balance.patch` (base 22f188a7 or 4d189223): only js/ai.js and js/rivals.js. No open match hangs for ever; the Builder on Easy sends fewer men. The 69 battles stay the same. Numbers: docs/writing/SINGLE.md.
- `single_hard.patch` (base d0c1608b, on top of `single_balance.patch`): a word about gold and stone for whoever never digs (js/tidings.js), gentler marches on Easy (js/ai.js, js/rivals.js), practice players who dig, and one more of them, `able`. Hard itself is unchanged. The 69 battles stay the same.
- `single_long.patch` (base 1294237c, before or after `inside.patch`): js/ai.js, js/rivals.js, js/tidings.js, and the test agewaits.mjs. No match with rich stores or a small limit of people gets stuck. The 69 battles stay the same.

## Into the houses
- `inside.patch` (base 634f2d57): in campaign battles too a right click on an own finished house, hall or tower, or the button Go inside, sends people in, the leader as well, also when he rides. Come out brings them out. In a battle those inside stay on the list of people with the number of their house, so no battle ever thinks that its leader is gone; they hold no place and reach nothing from there. Test: tools/tests/inside.mjs.

### `inside_2.patch` (base 03f3b1a9)

- A place that has to be held until an hour has come (Chakan, Purandar 1665, Chittor, the gorge of Narrai, the last gate of Ranthambore) is not held from inside the houses: `manned()` and `unmanned()` in js/missions/kit.js. While more than two in five sit inside and an enemy of the attack is still there, the hour does not end the battle, and a message says why. At Chittor the attackers do not go home in the evening then.
- Purandar: after the third attack their camp must be burnt within ten minutes. A line in the panel and two messages say so.
- Gagron: when the village is gone and nobody strikes back for some minutes, a message comes, and then the day is lost. Before, the Sultan hunted the Maharana round and round without end.
- `tools/tests/lasthide.mjs <battle> <level> <seconds>`: a battle played well, and for the last seconds everybody goes inside.

### `camp_delhi.patch` (base 03f3b1a9, fits a65a7d3e)

The village for "Before Delhi", the enemy's camp beside the road to Mathura, and a practice player who uses the village. The enemy's waves were NOT softened: what changed the results is that the practice player now trains riders in the village. Mir Hasan Khan does not end the battle, because three more armies are on the way.

| | player who uses the village | player who only waits and rides |
|---|---|---|
| Medium, slow | 3 of 3 | 2 of 3 |
| Hard, good | 2 of 3 | 0 of 3 |
| Medium, good / Easy, slow | 1 of 1 each | not run |
| nobody plays (Easy 1, Medium 2, Hard 1) | lost, 4 of 4 | |

After these runs only the first message and the rings on the small map were changed; one slow match on Medium was run again (won).

### `wits.patch` (base 03f3b1a9)

How the computer leads its troops in Single Player: the new file js/wits.js, four lines in js/ai.js, and the test tools/tests/wits.mjs with one small scene for each rule. The first of an army wait for the slow ones, above all the cannon; an army that is clearly too weak goes home; somebody goes for archers who shoot and whom nobody troubles; those beside a cannon guard it; two or three men of a larger troop do not run at a tower alone. Nobody becomes stronger, and no more men come. The battles of the campaigns do not use it. `single.mjs` now also says when the rival reached its ages and who marched.

| 63 matches each, on 03f3b1a9 | won before | won after | minutes before | after |
|---|---|---|---|---|
| Easy, newcomer | 10 of 10 | 10 of 10 | 34.1 | 33.5 |
| Medium, newcomer | 14 of 15 | 15 of 15 | 39.9 | 35.7 |
| Medium, ordinary | 15 of 15 | 15 of 15 | 19.6 | 20.9 |
| Hard, able | 6 of 10 | 6 of 10 | 33.6 | 37.8 |
| Hard, good | 9 of 10 | 9 of 10 | 33.4 | 39.8 |
| nobody plays (Easy 2, Medium 1) | 0 of 3 | 0 of 3 | | |

### `rivals_2.patch` (on top of wits.patch, fits a65a7d3e)

The five characters on Medium differ from each other, and the ages come sooner. Only Medium changes; three matches on Easy and Hard were compared and are the same to the last number. The 69 battles are unchanged in their first 120 seconds. With nobody playing all five characters win (17.2 to 63.5 minutes).

Before = wits.patch alone, 15 matches each (seed 1). After = 18 matches each (seed 2, the horse lord also seed 1). Three lands.

| Medium | before | after |
|---|---|---|
| newcomer won | 15 of 15, 35.7 min | 17 of 18, 41.9 min (builder on Mewar still open at 100 min) |
| ordinary won | 15 of 15, 20.9 min | 18 of 18, 34.2 min |
| Nagar Age | 15 min | 8 to 12 min |
| Kila Age | 29 to 30 min, if ever | elephant lord about 14.5 min, the others 22 to 31 min, in some matches never |
| elephant lord | no elephants | mostly 2, up to 3, first seen at 18 to 29 min |
| horse lord | mostly spearmen | 5 to 8 horsemen in the first march at 11.5 min |
| raider | | 3 to 6 men at 8 min, then every 3 minutes |
| builder | | 1 or 2 stone throwers in most marches from 15 min |

Weak spots: against the ordinary player the elephant lord brought elephants in only 1 of 3 matches of seed 2; once he was beaten in 19.2 minutes without a single march. The even one on Mewar is still beaten in about 19 to 20 minutes.

### `camp_ahmednagar.patch` (base 98127b82 + camp_delhi)

The camp of Prince Murad by Bhingar, east of the fort, where docs/places/ahmednagar.md puts the prince's big camp (before, the automatic place lay far to the south). Also the Hindi line for Delhi's new hint; no Hindi speaker has read it. Jaitpur needs no change: its camp stands at 13, 125 and there is a way to it (the test that found none had taken the fort's own gate for shut).

| | Ahmadnagar | Jaitpur |
|---|---|---|
| Medium, slow | 3 of 3 | 2 of 3 |
| Hard, good | 3 of 3 | 2 of 3 |
| Easy, slow | 1 of 1 | 1 of 1 |
| nobody plays (Easy, Medium, Hard) | lost, 3 of 3 | lost, 3 of 3 |

### `rivals_3.patch` (on top of rivals_2, fits 33ec1575)

**Medium, one rival.** 30 matches each (three lands, two seeds, five characters).

| | rivals_2 | rivals_3 |
|---|---|---|
| newcomer won | 17 of 18, 41.9 min | 30 of 30, 34.7 min |
| ordinary won | 18 of 18, 34.2 min | 30 of 30, 33.5 min |
| elephant lord marches with elephants against the ordinary player | 1 of 3 matches (seed 2) | 6 of 6 |
| the even one falls to the ordinary player | from 20.3 min | from 27.5 min (Mewar, 4 seeds: from 24.3) |
| longest match | open at 100 min | 56.4 min |

The shortest win of the ordinary player is now against the raider: 20.4 minutes on Mewar.

**Giving up.** A computer's kingdom that has clearly lost says "... can fight no more. Its people ask for peace." and is gone 20 seconds later: when its hall has fallen and at most 8 people are left (after minute 20), or after minute 65 with less than half the people of its strongest enemy. On every level; never the player's own kingdom. After 65 minutes a rival on Easy and Medium also puts more people into its army. This is no hard limit: two equal kingdoms could still go past 75 minutes. None did in the last runs (longest 74.7).

**Two and three rivals, newcomer, five lands each.** all = everybody against everybody, against = all against the player.

| | won | average length of a win |
|---|---|---|
| Medium, two rivals, all / against | 5 of 5 / 4 of 5 | 44 / 41 min |
| Medium, three rivals, all / against | 5 of 5 / 5 of 5 | 50 / 49 min |
| Easy, two rivals, all / against | 5 of 5 / 5 of 5 | 41 / 42 min |
| Easy, three rivals, all / against, before the mend | 3 of 5 / 1 of 5 | 59 / 45 min |
| Easy, three rivals, all / against, now | 4 of 5 / 5 of 5 | 49 / 52 min |

- They do fight each other, in a ring: the first marches against the second, the second against the third, the last against the player. They rarely destroy each other; nearly always the player ends them.
- Easy was harder than Medium against three, because nothing kept each of them small. Now each stays smaller there: three quarters with two rivals, a little over half with three.
- Step times on a quiet machine (only the rules and the computer players, no drawing): usually 0.8 to 0.9 ms, one in a thousand 7 to 13 ms, the longest 30 to 72 ms. With four matches running at once the longest was 100 ms.
- Nobody plays: lost in all 10 matches with several rivals, and in all 7 with one.

Easy and Hard with one rival: 13 matches each before and after, the same winners; losers end up to a minute and a half sooner, and the longest on Hard ends at 74.1 instead of 77.2 minutes. 68 of the 69 battles are the same in their first 120 seconds; the other is Ahmadnagar, whose camp was moved.

### `hindi_hints.patch` (on top of camp_ahmednagar.patch)

Every hint of a battle has its Hindi row again: 22 rows changed (17 in docs/hindi-legends.md, 5 in docs/hindi.md), 46 new ones in a section of their own in docs/hindi-legends.md. No Hindi speaker has read them. Documents only; no voice is touched.

**No voice is silent or wrong.** Recordings are found by the battle's name, not by the English text, and no hint was ever recorded. All 245 texts that are spoken (stories, sheets) are word for word the sentences that were recorded, and every recording has its file.

### `chief.patch` (on top of rivals_3 and camp_ahmednagar): the leader kept safe, in all battles

New file `js/missions/chief.js` (needs its stamp).

- **Why he rode into the fighting.** While the village was being built no battle knew its leader yet, so there he marched with "Army" in all 56 village battles. At Khatoli and Khanwa he also rode after every enemy he saw, because those two battles never said that he keeps his place. Both mended.
- **(a)** The leader is left out of "Army", of a box, of a number key and of an attack given to a troop. A click on him alone, or on his picture, moves him. It is said once in a battle.
- **(b)** Inside a house: attack of his men at Khatoli 0.9 (before 0.7 and the warning), at Ahmadnagar 0.88 (before 0.6); at Bazbahadur nobody goes home for it. No "Nobody sees the Maharana" while he is inside; outside at most every 90 seconds, with an eye button.
- **(c)** A house with the leader inside stands at least about 260 / 190 / 120 seconds (Easy / Medium / Hard) from full health; before, on Medium, 19 to 102 seconds. A message with an eye button at the first blow and again below 45 of 100. When it falls he comes out on the side with the fewest enemies and goes a few steps on.
- **(d), (e)** A house of the land, or a tent, says why nobody can go in, and names the nearest open house with an eye button.
- **(f)** Alone and wounded he stepped back in circles for minutes, with riders behind him. Now this ends after about 12 steps without a soldier of his near. Enemies who stand beside a lone leader for 14 seconds attack him, or the house he is in. Khatoli without an army: 522 seconds to the end before, 104 now.
- **Tested.** Slow player on Medium, 56 battles: 50 won with seed 1. The six others end the same way without this patch, checked with seeds 1 to 3 (Kanchi, The Uncle, Bayana, Purandar 1665 and Jaitpur are won with seeds 2 and 3). "Haldighati: Raja Man Singh" was lost with all three: `mansingh_stand.patch`. Khatoli, Khanwa, Narrai, Ahmadnagar: 3 of 3 each. In the browser at 1366 and 1920 no fault.

### `single_end.patch`: Single Player with two and three rivals

- After the last kingdom fell the goal said "Destroy all buildings of undefined ... 0 are left." Now: "No kingdom is left that stands against you."
- Statistics: the small figures of the third and fourth kingdom had each other's colour.
- Statistics: sites that were only marked out counted as lost ("17 raised, 89 lost"). No longer.
- Looked at and left: nothing on the screen says which colour belongs to which kingdom until one of its buildings or men is seen.

### `mansingh_stand.patch`: "Haldighati: Raja Man Singh", the last stand before the pass

The slow player lost it on Medium with seeds 1 to 3: the last line of Mewar came back almost whole and struck 1.3 times as hard on every level. Now strength 1.0 / 1.1 / 1.3 and health at least 0.65 / 0.7 / 0.9 (Easy / Medium / Hard; Hard as before). Slow on Medium 3 of 3 won, slow on Easy 3 of 3, good on Medium and Hard 3 of 3 each, doing nothing lost 6 of 6.
