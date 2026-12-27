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

# Second round: fought fully, with villages

Base: claude/wizardly-curie-rkbddg 3009ef91 with 20_villages2.patch. Each patch in `tools/jobs/mends/` was checked alone and all together on that base. Without a browser: practice players and `slow_head.mjs`. "Mouse" is `slow_hand.cjs` on the real page, Medium, seeds 1 to 3.

| Battle | Mouse, Medium | Won at | Good plan Easy / Medium / Hard | No orders | What the mend does |
|---|---|---|---|---|---|
| jaitpur | **1 of 3** | 12:21 | 2 of 2 / 3 of 3 / 4 of 6 (Hard before: 0 of 2) | lost on all three | Qaim Khan is shielded until a quarter of his troop is down. When he reaches the camp, 14 to 40 s are left to drive him out (before: lost at once). His troop is smaller on Medium and Hard. `village: hard: { guard: 0.85 }` |
| threekings | 3 of 3 | 10:33-10:52 | 3 of 3 / 6 of 6 / 4 of 4 (Hard before: 0 of 4) | lost, Easy and Medium, seeds 1 to 8 | The last riders at the gate must be beaten, each king is shielded until half of his men are down, on Easy the enemy strikes harder. `village: hard: { guard: 0.8 }` |
| uncle | 3 of 3 | 10:44-13:21 | 1 of 1 / 3 of 3 / 2 of 2 | lost, Easy and Medium | At most 20 men go home (fewer if few villages were fed), Mangalesha is shielded until half of his marching army is beaten, 9 s of warning when somebody comes near his tents |
| kanchi | 3 of 3 | 11:34-11:57 | 2 of 2 / 3 of 3 / 6 of 6 | lost, Easy, Medium and Hard | New stage: Kubera of Devarashtra and Dhananjaya of Kusthalapura, both named on the pillar, come by the coast road. 45 s to decide about a king instead of 25, the rains come later |
| seleucus | 3 of 3 | 16:48-18:43 | 1 of 1 / 3 of 3 / 4 of 4 (Hard before: 0 of 4) | lost on all three | The need of elephants is said and shown; easier on Medium and Hard |
| hotdish | 3 of 3 | 7:07-7:18 | 1 of 1 / 3 of 3 / 2 of 2 | lost, Easy and Medium | Texts and the clock of the hunt only |

**Still open**
- jaitpur: two plans that ought to lose still win on Medium with the practice player, as before the mend: `heap` (all together from place to place) and `blind` (nobody turns against the son).
- uncle: `alone` (carts without a guard) still wins on Medium, as before the mend. `sit` is lost.
- seleucus: `chase` (everybody runs to the place that is named) wins on Medium and Hard. My own simpler plan for the mouse, whole troops at fixed crossings, lost 3 of 3 on Medium; the three wins above are the practice plan by mouse.
- kanchi: the two new kings use the picture of the King of the Forest.

**Changed text:** the ending of kanchi says "Six kings go home" instead of "Four kings go home".

# Third round: The Ring Around the Ring and Five Hundred Elephants

Same method. These numbers replace those of the second round for the two battles; the patches replace the earlier ones of the same name.

| Battle | Mouse, Medium, seeds 1 to 6 | Won at | Good plan Easy / Medium / Hard | No orders |
|---|---|---|---|---|
| jaitpur | 4 of 6 (2 of 3 in seeds 1 to 3) | 10:26-14:07 | 2 of 2 / 3 of 3 / 4 of 4 | lost on all three |
| seleucus | 5 of 6 (2 of 3 in seeds 1 to 3) | 19:14-20:52 | 1 of 1 / 3 of 3 / 3 of 3 | lost on all three |

- **jaitpur:** on Medium the son comes 30 s later, the rains 90 s later, and Bangash sends men every 76 s instead of 54; on Easy 15 s, 30 s and 62 s. Men who ride too near the camp are warned, and on Medium the camp hurts them less. A whole army (more than 34 men) before the earth wall meets much harder resistance. Cause of the easy win of `heap`: it rode through the camp with everybody and killed the garrison within half a minute. It now loses 3 of 3 on Medium and on Hard, but still wins on Easy.
- `blind` still wins on Medium (2 of 3) and Easy: it holds all four roads as it should, and the troop on the road to Kulpahar stands in the son's way.
- **seleucus:** on Easy and Medium the ferrymen say about 30 s ahead where he will try next, with a mark on the map, a red ring and a line in the goals. The goals said "strength 18 of 15" although two elephants were missing; they now name the elephants. He looks 26 to 28 s before he comes over (14 before), with a message and a countdown. Medium asks for less strength and forgives more dead. A held crossing may be won back for 62 s. Soldiers who crowd the tent go home by themselves after 40 s: before, the battle could stand still there for ever.
- **The simple plan was rewritten too.** The old one dealt the soldiers out by number, so that the mouse kept catching men of other troops. The new one moves whoever stands together, sends elephants where the battle asks for them, and leaves the Samrat in the camp. With the old plan and the first of these mends it still lost.
- `chase` still wins seleucus.

**Kanchi:** the ending is not spoken. The narrator has only `kanchi_story` and `kanchi_truth`, and the texts for him hold no ending. "Six kings go home" stays.
