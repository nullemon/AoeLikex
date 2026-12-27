# Eight battles fought fully: 8 of 8 handed in

**For the main thread, because the rules are changing (Version 77).** Delhi, Sonpet and Umberkhind are measured on `c700f75`. Their patches also go on `aff60e9` (Version 76) without a conflict, one by one and together, but nothing was measured there: I stopped when I read "start no new ones". With "a battle won goes on as a war" and "lost only when the leader is badly wounded or the main house has fallen", their clocks have to be looked at once more: the evening at Umberkhind (780 s) and Sonpet, and the last road at Delhi end a battle as lost.

**Worth having whatever becomes of the patches:**
- Umberkhind, a fault that is in main too: when nobody of the column is left and no answer is given, Rai Bagan asks for peace again and again and the battle never ends (seen with my patch, in 2 of 14 games without orders; read in the code of main). In the patch the evening ends it, and peace is offered only to somebody who has given an order.
- Delhi: the ring in the south was 5 tiles wide, and an army of 90 men pushes the Peshwa out of it; two games were lost on time so, with the road free. Now 8.

The Delhi patches of the commits 3dc7c8a and 5307877 are out of date; use only the newest file.

Base: `claude/wizardly-curie-rkbddg` at `d3a8519`. One patch for each battle: `mends/full_<battle>.patch`. Each one goes on by itself with `git apply`, and all go on together in the order of the table. Only files in `js/missions` and `tools/tests` are changed, nothing in `js/game.js`.

**Umberkhind, Delhi and Sonpet have a newer base:** `claude/wizardly-curie-rkbddg` at `c700f75`. The first five are already in the game there (some words are different), so their patches need not be put on again.

**How it was measured.** `tools/tests/full.mjs` from `claude/figures-1` (not in the patches), without a browser. "Good plan": the practice player. "Slow hand": one order every 6 seconds, carried out 2 seconds later. "Nothing": no order at all. Medium: seeds 1 to 6; Easy and Hard: seeds 1 to 4. "Fought": enemies who gave or took a blow, of all who came. A person at the screen was not measured, and nothing was looked at in the browser.

| battle | before, good plan, Medium | good plan, Medium | slow hand, Medium | nothing: won on Easy / Medium / Hard | good plan, Easy / Hard | slow hand, Easy / Hard | fought (won games) |
|---|---|---|---|---|---|---|---|
| haldighati, `field` | 5:50 to 5:55 | 6 of 6, 7:19 to 7:28 | 5 of 6, 7:53 to 8:42 | 0 of 4 / 0 of 6 / 0 of 4 | 4 of 4 / 4 of 4 | 4 of 4 / 3 of 4 | all, but for at most 2 men |
| haldighati, `pass` | 3:58 to 4:03 | 6 of 6, 7:19 to 7:28 | 5 of 6, 7:53 to 8:08 | the same | 4 of 4 / 4 of 4 | 4 of 4 / 3 of 4 | all, but for at most 2 men |
| dewair | 5:47 (one game) | 12 of 12 (two plans), 7:14 to 7:23 | 6 of 6, 7:45 to 8:10 | 0 of 4 / 0 of 6 / 0 of 4 | 8 of 8 / 8 of 8 | 4 of 4 / 1 of 4 | all |
| sinhagad | 2:58; won 1 of 3 | 5 of 6, 5:25 to 6:19 | 6 of 6, 5:10 to 6:53 | 0 of 4 / 0 of 6 / 0 of 4 | 4 of 4 / 2 of 4 | 4 of 4 / 1 of 4 | all |
| pratapgad | 3:15 to 3:20 | 6 of 6, 6:32 to 7:24 | 6 of 6, 6:44 to 7:24 | 0 of 4 / 0 of 6 / 0 of 4 | 4 of 4 / 4 of 4 | 4 of 4 / 0 of 4 | all but 1 to 4 men |
| purandar | 3:55 to 4:01 | 6 of 6, 6:38 to 6:49 | 6 of 6, 6:45 to 7:53 | 0 of 4 / 0 of 6 / 0 of 4 | 4 of 4 / 4 of 4 | 4 of 4 / 3 of 4 | all |
| umberkhind (on `c700f75`; times of the battle, after the village) | 6:55 (one game on `a65a7d3`) | 6 of 6, 6:12 to 7:15 | 6 of 6, 6:06 to 7:25 | 0 of 4 / 0 of 6 / 0 of 4 | 4 of 4 / 4 of 4 | 4 of 4 / 4 of 4 | all soldiers of the column but at most 2; not the carters, Rai Bagan and the guards of the camp |
| delhi (on `c700f75`; times of the battle, after the village) | 4:19 (one game on `a65a7d3`, without village) | 6 of 6, 6:11 to 6:40 | 6 of 6, 7:08 to 8:03 | 0 of 4 / 0 of 6 / 0 of 4 | 4 of 4 / 4 of 4 | 4 of 4 / 1 of 4 | everybody who is meant to be beaten; not the cannon, most men in the trench, the guards of the camp and most of the three armies, from whom the Peshwa rides away |
| sonpet (on `c700f75`; times of the battle, after the village) | 5:27 (one game on `a65a7d3`) | 6 of 6, 7:26 to 7:31 | 5 of 6, 7:27 to 7:53 | 0 of 4 / 0 of 6 / 0 of 4 | 4 of 4 / 4 of 4 | 4 of 4 / 1 of 4 | all but 2 bowmen in one game; the guards of the enemy's camp stay there |

## What was changed
**Haldighati.** The three groups in front stand further apart, and Man Singh's centre stands further back, so that they are fought one after the other. New: the Sayyids of Barha, who did not run with the others. That they held firm is told of the day; where they stood here is ours. After the drums come three columns (rear guard, Madho Singh's reserve, Man Singh with the centre), each in two lines, with a rest between them and more men of Mewar. The way home through the pass opens only when the last line has come and has fought. While I worked on it, Easy was won 4 of 4 times without an order; now Man Singh cannot be driven off by men who have had no order. The slow hand on Medium was lost 4 of 4 times before (measured with the plan `field`); the numbers above are for a simpler plan, `together`, which is new in `pratap_play.mjs`: the whole army in one body.

**Dewair.** The fault was in one line: the last troop from the plain was not counted. Now it has to be beaten. Five troops instead of four, an elephant with the last, and four men of the valley join with each troop from the third on. On Hard the slow hand loses mostly at the posts, about 2 minutes in, before anything that is new.

**Sinhagad.** After the gate is open, three more bodies of the garrison come one by one (eastern bastion, southern gate, far huts), with a rest between them; then the last stand at the hall, with more men of the house. Uday Bhan can no longer be beaten before that stand: wounded, he goes behind the door. The garrison wakes more slowly at the beginning. The night is longer (14 minutes instead of 10). It is still shorter than the others. The lost games are lost before the gate is open, as before.

**Pratapgad.** The reserve from Wai comes in three parts instead of one: its riders, its foot, and at last men who ran from the camp and have found weapons on the road. There is a rest after each. That the reserve came up at all was ours before, and so are the new parts. On Hard the slow hand loses after 1:20 to 1:47, long before the reserve; that part of the battle is unchanged.

**Purandar.** Still three attacks, as the texts say, but each has a second line behind it on the path, and the rests are longer. The first lines are smaller than before. An attack is beaten only when both lines have come and hardly anybody is left. On Easy, without orders, the battle has no end (still going after 30 minutes): no victory, but no defeat either. I did not measure whether that was so before.

**Umberkhind.** The column tries eight times to break out before it may ask for peace (up to twelve while many of them have not fought), and the evening comes later (780 s instead of 660). Its middle part joins from the third time on. In the last attacks everybody who has not fought goes where Marathas stand, Kartalab Khan and his guard too, and whoever gets nowhere for seven seconds goes for another man. Three times nine more men of these hills come to help, and men who are left alone get their breath back. The number of attacks and the men who come to help are ours.

**Delhi.** A third sortie between the two old ones: the riders of the palace. New riders come up from the Maratha camp after each sortie, and men who are out of reach of the guns drink and get their breath back. On the road south the riders of the Wazir have a second troop behind them, and then the foremost riders of the three armies catch up; the road is free only when these are beaten. The feast ends later, so there is time for all of it. The riders of the palace, the second troop and the foremost riders are ours. The second troop of the Wazir comes only when the first is mostly beaten. On Hard the slow hand wins 1 of 4: twice the Peshwa is badly wounded, once too few men are left.

**Sonpet.** Four attacks by day instead of three, with more time between them (the new one: foot soldiers with bows, at the left along the carts), a later evening, and in the morning a last troop for Khan-i-Khanan Abdur Rahim. He is not driven off before it has come and hardly anybody stands round him. Men who are left alone get their breath back. The new attack and the last troop are ours. The slow hand on Medium wins 5 of 6 (seed 5 is lost in the morning with 3 men left), on Hard 1 of 4.

Umberkhind, Delhi and Sonpet were measured with the practice player and the slow hand of the game itself (`village_play.mjs`, one order every 4 to 5 seconds), not with `full.mjs`; seeds as above. The times of the battle count from the end of the village.

## Tests
With the five patches on a clean copy: `played`, `campaign`, `leaders`, `texts` all well. `mended` has one fault, Salher without orders, in a file I do not touch; I did not run it on the plain branch. `quiet` and `levels` were not run (the test station says that they fail online already).

Umberkhind, Delhi and Sonpet together on a clean copy of `c700f75`: `campaign`, `leaders`, `texts` well. `played` has one fault, "Chittor: one mason sent, and all go to work (6 of 14 at work)"; plain `c700f75` has the same one. `no_end` ends in all three modes in each of the three. `mended` has 8 faults (Udayagiri, Khatoli, Narrai, Chittor twice, Salher, Dewair, Mahoba); plain `c700f75` has exactly the same 8. Nothing was looked at in the browser.
