# Point 3: every battle with a slow hand, Medium

The table of all battles: [../writing/SLOWHAND-V94.md](../writing/SLOWHAND-V94.md). Practice players are programs, not people.

**Measured** (Medium, seed 1, one game each)
- Slow hand: all 69 battles played to the end, all 69 won. The shortest takes 41.6 minutes, the longest 65.9 (Khatoli). Since no battle was lost, no second or third try was needed.
- Not one order: all 69 played, none won. Nine were still standing after two hours of the game or not yet played then; with a limit of four hours all nine are lost, the last one at 161 minutes.
- All 69 battles have a village now. No raid is left to be judged by won or lost alone.

**Changed**
- The practice player itself was at fault for the longest rounds: with a handful of men it went on walking into the towers of a camp. It goes home below eight men now and comes again with many (`tools/tests/village_play.mjs`).
- `war: { tire: seconds }` for 22 battles: there the enemy runs short of men sooner, but only once the player has struck at a camp. Panhala 1673, Kondavidu and Vellore have a few more numbers. Their rounds took 65 to 91 minutes and take 47 to 65 now. All are in the last column of the table; nothing else in the mission files was changed.
- Against somebody who never strikes at a camp the enemy keeps two thirds of his men, not one third. After an hour and a half of such a war every attack is larger than the last. Before, one village (Hinduvat) without an order stood for more than four hours.
- A fault in the game: at Umrani there was no room for the second army's camp, and then the round was won in the second in which that army arrived. Now it marches on the village in the open field and must be beaten there (`FIELD` in `js/missions/goon.js`, test `tools/tests/field_army.mjs`).

**Not sure**
- One game with one seed says little about luck: the same battle took 56 and 81 minutes in two games that differ only by saving once.
- The table was made while the numbers were being mended. A battle without a number in the last column was played before the last two changes of `goon.js`; these cannot help an idle player, and a slow hand strikes at a camp long before they matter.
- The slow hand knows the plan of each battle. A true newcomer does not.
- Easy and Hard were not played.

**Tests**: field_army, losing, texts and leader_home all well; goon: one sixth of the battles all well, the rest not run. The whole suite was not run by me.

**A second round, seed 2, on the final numbers** (added in the morning): 68 of 69 won, half of them in less than 54 minutes, the longest in 84. The one that was not won, The Last Ride, had no end at all; that was a fault in the game and is mended (`tools/tests/alone.mjs`). The tables stand at the end of `../writing/SLOWHAND-V94.md`.
