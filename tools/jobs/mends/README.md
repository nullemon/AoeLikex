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

### `camp_delhi.patch` (base 03f3b1a9)

The village for "Before Delhi", the enemy's camp beside the road to Mathura, and a practice player who uses the village. The enemy is as strong as before. Mir Hasan Khan does not end the battle, because three more armies are on the way. Slow on Medium 3 of 3, good on Hard 2 of 3, good on Medium and slow on Easy 1 of 1, with the full time to build 1 of 1 (23.8 minutes); nobody plays: lost on every level (4 runs).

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
