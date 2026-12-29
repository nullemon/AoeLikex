# Point 6: old tests

| Test | Who was wrong | What was done | Now |
|---|---|---|---|
| `regions` (13 faults) | **the game**, in `js/levels.js`, which was not to be touched | nothing mended; the cause is below, and every fault now also prints how the land was laid out | still 13 faults |
| `newplay` (2 faults) | the test | see below | all good |
| `goldword` | the test: right, but 16 matches of 20 minutes took more than three minutes | it takes a land, `digs`, `cuts`, or a quarter of the lands (`1/4` to `4/4`, under a minute each) | all well |
| `single_mouse.cjs` | the test | see below | all well |
| `newpages.cjs` at 1920 | once the game, once the test; and `leave` took 2 minutes 40 | see below | all well at 1920; `pages` also at 1366 |

**regions, the cause.** `js/regions.js` lays out the wood near the two halls equally (within five parts of a hundred). Afterwards `unveil` in `js/levels.js` takes away every tree that would hide gold or stone from the player, and it does so without looking at the other side. In all 13 cases the whole difference comes from there, for example Mewar 219, second age: laid out 65 against 68, then 11 trees gone on one side and none on the other, 54 against 68. The test is right: it asks for a difference of at most 15 parts of a hundred. To mend it, `unveil` would have to take as many trees, the ones farthest from the hall, from the side that lost fewer, or plant them again a little farther off. That belongs to whoever works at `js/levels.js` and the forests.

**newplay.** (1) That the Royal Hall is lost is now said by the match itself, with the price of a new one (`js/game.js`, `hallFell`), and the test did not listen there. It now hears both, and asks that it is said once, with the price. (2) "None left: the match is won" was older than the rule of long rounds (`js/again.js`): before minute 48 a prince of the fallen house founds a new town. The test now asks for that town and its message, and for the victory when the round was long enough.

**single_mouse.** Home (H) once let go of a chosen villager; since part 9 he stays chosen, and a second press at once chooses the hall. The test asks for both.

**newpages at 1920.** (1) The game: the page "Your first match" had grown by a sentence, and its last line was cut off at 1920x1080. The six points stand five pixels closer together now, and the page is whole. (2) The test: it ended a battle with a village by "the fort is lost", which no longer ends one. It now ends it the way it can end, hall and leader lost, and asks for the advice that belongs to that. (3) `leave` is split into `leave`, `young`, `again` and `storypage`; each ends within about 90 seconds and can run alone.

**Not sure.** `newpages` was run at 1366 only for `pages`. `leaders.mjs` has 52 faults, in the untouched copy as well; nobody has asked for it, so it was left.

**regions, a mend that is ready.** `docs/handover10/regions.patch` changes only `js/levels.js`, so it is not put in: that file belongs to whoever does the balance. After `unveil`, the side that kept more trees gives up the outermost ones until the woods near the halls differ by no more than a tenth. With it `regions` has 0 faults instead of 13. But `levels` then has **one fault** (Mewar, seed 4; without the patch it has none): on Easy three trees near the player go for the extra gold and stone, and so two more go at the edge of the rival's wood. That is harmless, but the test asks that only trees beside the new rocks are missing. Whoever takes the patch has to let `gone` in `tools/tests/levels.mjs` accept that. Matches on lands that were already even keep every tree. To take it: `git apply docs/handover10/regions.patch`, then `python3 tools/stamp.py`.

**leaders** asked for the old rule (the battle is lost as soon as the leader is wounded). It now asks for the new one and passes in all battles. Run it in three parts (`1/3` to `3/3`), each under two minutes.

**regions, put in** (29 December, at the owner's word): the patch is in `js/levels.js`. `tools/tests/levels.mjs` now also accepts trees gone at the edge of the wood near a hall, with the same line as in Version 97. `regions` and `levels` are all well.
