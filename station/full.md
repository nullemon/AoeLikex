# Eight battles fought fully: 7 of 8 handed in; Umberkhind is nearly measured

**Do not use `full_delhi.patch` from commit 3dc7c8a.** It had a fault of mine: one line still named a clock that is gone (`FEASTS`), and the page would have stopped with an error when it drew the clock of the last road. The measurements run without a screen and did not see it. The patch is replaced; only that one line is different, and the rules of the battle are the same. It has not been run in the browser.

**The game has moved on again** (`c700f75`: larger lands, the enemy's camp, and Delhi opens with a village too). `full_sonpet.patch` is new, made for and measured on `c700f75`. **`full_delhi.patch` is still the one for `4c5b338`: please wait for the new one.** It and Umberkhind are being measured on `c700f75` now.

Base: `claude/wizardly-curie-rkbddg` at `d3a8519`. One patch for each battle: `mends/full_<battle>.patch`. Each one goes on by itself with `git apply`, and all go on together in the order of the table. Only files in `js/missions` and `tools/tests` are changed, nothing in `js/game.js`.

**Delhi and Sonpet have a newer base:** `claude/wizardly-curie-rkbddg` at `4c5b338`, with everything that was changed there meanwhile. The first five are already in the game there (some words are different), so their patches need not be put on again.

**How it was measured.** `tools/tests/full.mjs` from `claude/figures-1` (not in the patches), without a browser. "Good plan": the practice player. "Slow hand": one order every 6 seconds, carried out 2 seconds later. "Nothing": no order at all. Medium: seeds 1 to 6; Easy and Hard: seeds 1 to 4. "Fought": enemies who gave or took a blow, of all who came. A person at the screen was not measured, and nothing was looked at in the browser.

| battle | before, good plan, Medium | good plan, Medium | slow hand, Medium | nothing: won on Easy / Medium / Hard | good plan, Easy / Hard | slow hand, Easy / Hard | fought (won games) |
|---|---|---|---|---|---|---|---|
| haldighati, `field` | 5:50 to 5:55 | 6 of 6, 7:19 to 7:28 | 5 of 6, 7:53 to 8:42 | 0 of 4 / 0 of 6 / 0 of 4 | 4 of 4 / 4 of 4 | 4 of 4 / 3 of 4 | all, but for at most 2 men |
| haldighati, `pass` | 3:58 to 4:03 | 6 of 6, 7:19 to 7:28 | 5 of 6, 7:53 to 8:08 | the same | 4 of 4 / 4 of 4 | 4 of 4 / 3 of 4 | all, but for at most 2 men |
| dewair | 5:47 (one game) | 12 of 12 (two plans), 7:14 to 7:23 | 6 of 6, 7:45 to 8:10 | 0 of 4 / 0 of 6 / 0 of 4 | 8 of 8 / 8 of 8 | 4 of 4 / 1 of 4 | all |
| sinhagad | 2:58; won 1 of 3 | 5 of 6, 5:25 to 6:19 | 6 of 6, 5:10 to 6:53 | 0 of 4 / 0 of 6 / 0 of 4 | 4 of 4 / 2 of 4 | 4 of 4 / 1 of 4 | all |
| pratapgad | 3:15 to 3:20 | 6 of 6, 6:32 to 7:24 | 6 of 6, 6:44 to 7:24 | 0 of 4 / 0 of 6 / 0 of 4 | 4 of 4 / 4 of 4 | 4 of 4 / 0 of 4 | all but 1 to 4 men |
| purandar | 3:55 to 4:01 | 6 of 6, 6:38 to 6:49 | 6 of 6, 6:45 to 7:53 | 0 of 4 / 0 of 6 / 0 of 4 | 4 of 4 / 4 of 4 | 4 of 4 / 3 of 4 | all |
| delhi (on `4c5b338`) | 4:05 to 4:10 | 6 of 6, 5:59 to 6:32 | 5 of 6, 6:03 to 7:33 | 0 of 4 / 0 of 6 / 0 of 4 | 4 of 4 / 2 of 4; plan `stages` on Hard 4 of 4 | 4 of 4 / 3 of 4 | everybody who is meant to be beaten; not the cannon, most men in the trench and part of the three armies, from whom the Peshwa rides away |
| sonpet (on `c700f75`; times of the battle, after the village) | 5:27 (one game on `a65a7d3`) | 6 of 6, 7:26 to 7:31 | 5 of 6, 7:27 to 7:53 | 0 of 4 / 0 of 6 / 0 of 4 | 4 of 4 / 4 of 4 | 4 of 4 / 1 of 4 | all but 2 bowmen in one game; the guards of the enemy's camp stay there |

## What was changed
**Haldighati.** The three groups in front stand further apart, and Man Singh's centre stands further back, so that they are fought one after the other. New: the Sayyids of Barha, who did not run with the others. That they held firm is told of the day; where they stood here is ours. After the drums come three columns (rear guard, Madho Singh's reserve, Man Singh with the centre), each in two lines, with a rest between them and more men of Mewar. The way home through the pass opens only when the last line has come and has fought. While I worked on it, Easy was won 4 of 4 times without an order; now Man Singh cannot be driven off by men who have had no order. The slow hand on Medium was lost 4 of 4 times before (measured with the plan `field`); the numbers above are for a simpler plan, `together`, which is new in `pratap_play.mjs`: the whole army in one body.

**Dewair.** The fault was in one line: the last troop from the plain was not counted. Now it has to be beaten. Five troops instead of four, an elephant with the last, and four men of the valley join with each troop from the third on. On Hard the slow hand loses mostly at the posts, about 2 minutes in, before anything that is new.

**Sinhagad.** After the gate is open, three more bodies of the garrison come one by one (eastern bastion, southern gate, far huts), with a rest between them; then the last stand at the hall, with more men of the house. Uday Bhan can no longer be beaten before that stand: wounded, he goes behind the door. The garrison wakes more slowly at the beginning. The night is longer (14 minutes instead of 10). It is still shorter than the others. The lost games are lost before the gate is open, as before.

**Pratapgad.** The reserve from Wai comes in three parts instead of one: its riders, its foot, and at last men who ran from the camp and have found weapons on the road. There is a rest after each. That the reserve came up at all was ours before, and so are the new parts. On Hard the slow hand loses after 1:20 to 1:47, long before the reserve; that part of the battle is unchanged.

**Purandar.** Still three attacks, as the texts say, but each has a second line behind it on the path, and the rests are longer. The first lines are smaller than before. An attack is beaten only when both lines have come and hardly anybody is left. On Easy, without orders, the battle has no end (still going after 30 minutes): no victory, but no defeat either. I did not measure whether that was so before.

**Delhi.** A third sortie between the two old ones: the riders of the palace. New riders come up from the Maratha camp after each sortie, and men who are out of reach of the guns drink and get their breath back. On the road south the riders of the Wazir have a second troop behind them, and then the foremost riders of the three armies catch up; the road is free only when these are beaten. The feast ends later, so there is time for all of it. The riders of the palace, the second troop and the foremost riders are ours. On Hard the plan `turn` wins 2 of 4, the plan `stages` 4 of 4. Once in 6 games on Medium the slow hand lost at 3:01, because Peshwa Bajirao was too near the first riders. Plan `stages` with a quick hand on Easy did not finish once in 2 games (lost at 13:10, the last road was shut); I did not look into it.

**Sonpet.** Four attacks by day instead of three, with more time between them (the new one: foot soldiers with bows, at the left along the carts), a later evening, and in the morning a last troop for Khan-i-Khanan Abdur Rahim. He is not driven off before it has come and hardly anybody stands round him. Men who are left alone get their breath back. The new attack and the last troop are ours. The slow hand on Medium wins 5 of 6 (seed 5 is lost in the morning with 3 men left), on Hard 1 of 4.

These two were measured with the practice player and the slow hand of the game itself (`village_play.mjs`, one order every 4 to 5 seconds), not with `full.mjs`; seeds as above. The times of the battle count from the end of the village.

## Tests
With the five patches on a clean copy: `played`, `campaign`, `leaders`, `texts` all well. `mended` has one fault, Salher without orders, in a file I do not touch; I did not run it on the plain branch. `quiet` and `levels` were not run (the test station says that they fail online already).

Sonpet, alone on a clean copy of `c700f75`: `campaign`, `leaders`, `texts` well. `played` has one fault, "Chittor: one mason sent, and all go to work (6 of 14 at work)"; plain `c700f75` has the same one. `no_end sonpet` ends in all three modes. `mended` was not run. For Delhi and Umberkhind the tests are NOT run yet; they follow.
