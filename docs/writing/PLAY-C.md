# Share C, played by the slow hand

Base: main line `51945b0a` with the coming release on it (`04_mend4_2`, `08_wide_joined`, `09_wide_mend`, `10_whole`), so newer than the base named in the job. Standard. Real mouse events on the real page, one click in 1.5 seconds of battle time (`tools/tests/slow_hand.cjs`). No fault on the page in any game.

**How far to trust it.** The hand carries out a plan that is already known. "Won" means: it can be won at this pace, not that a newcomer finds the plan. Palkhed and Bhopal were played with a simpler plan of whole troops (`tools/tests/hand_plans_c.mjs`), because the practice plan moves man by man. There the better result comes from the plan and the mend together.

| battle | before | time | doing nothing | what was wrong | mend | after |
|---|---|---|---|---|---|---|
| uncle | 0 of 3 | 4:23-25:00 | lost 6:26 | **Nobody could send a grain cart by mouse.** The interface passes over whoever is unarmed and untouchable, and the carts are both. No village was ever fed. This is in the main line too | `mends/uncle.patch` | 3 of 3, 5:24-6:20 |
| bhopal | 0 of 3 | 3:18-4:34 | lost 4:14 | the riders chased his horsemen into the guns by themselves; whoever stood where the square came was shot | men without an order of the player draw back out of reach (not on Hard); riders hold out longer; he marches a little slower; 12 carts instead of 8 may come through; the text says where to stand | 5 of 6, 4:16-5:34; doing nothing lost 4:55; riding at the guns still loses |
| delhi | 0 of 3 | 4:32-5:00 | lost 6:01 | half of the men were gone after the first riders | riders hold out longer; the turn is worth more, fighting without it costs more; the third force is smaller | 5 of 6, 4:24-5:15; doing nothing lost 6:50; all wrong plans still lose |
| palkhed | 0 of 3 | 1:31-2:50 | lost 1:22 | the ride needs one point after another in time, which the practice plan does in small steps; then the ring bled out | riders hold out longer (the ride itself is unchanged) | 6 of 6, 4:43-4:44; doing nothing lost 1:27 |
| jaitpur (in work) | 0 of 3 | 3:40-4:03 | lost 2:45 | lost twice for too few men, once for the wounded son. Not looked into, because it is in work elsewhere | none | - |
| puri | 2 of 3 | 3:22-3:59 | lost 6:35 | a close fight for the town, but fair. Short | none | - |
| narmada | 3 of 3 | 6:46-7:09 | lost 7:18 | - | none | - |
| vatapi | 3 of 3 | 6:43-6:45 | lost 5:05 | - | none | - |

`mends/bajirao.patch` holds palkhed, delhi and bhopal together, because they share one helper. The mends change Standard, a few also Easy; Hard is as it was. Checked with the practice players: the good plans win on Easy, Standard and Hard except one of three games of delhi on Hard (Hard is not changed there).

**Too short.** All eight are over in 3 to 7 minutes; the goal is 8 to 25. Not changed here, because the village starts are in work.

**To record again** when `bajirao.patch` goes in: the message "Do not charge the guns. Stay near and follow him." is now "Do not charge the guns. Stay between the two rings, best on the road before him: there no grain gets through either."

**Quick check without a browser:** `node tools/tests/slow_head.mjs <plan file> <battle> <plan> standard 1 2 3` plays at the same slow pace in a few seconds. It is somewhat kinder than the mouse; use it for tuning only.

The other thirteen battles of this share were played by the second account: `PLAY-C2.md` on `claude/vigilant-bell-0fwbxz`.
