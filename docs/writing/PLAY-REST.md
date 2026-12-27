# The later battles of the campaigns, by mouse, as a newcomer

What goes wrong, worst first. Played on aa587dfb.

**How it was played.** All 41 battles with a village that were not the first of their campaign, on Medium, seed 1, one match each. Each was started from the campaign map with the battles before it noted as won. The map offered the right battle every time. The player is a modelled hand (`tools/tests/first_hand.cjs`): real mouse events, slow clicks and few orders. It follows a written plan, so "won" means "can be won at this pace" and not "a newcomer finds the way". A lost battle was played again after "Next time".

**Result.** 37 of 41 were won at the first try and three more at the second. Ponda was won only when the plan went to the other wall. No script error in any match.

## What goes wrong

1. **Umberkhind: the battle is won, and nothing comes after it.** Whoever presses "Let them go home" is left on a field that stands still: no page of the end, and the victory is not noted, so the next battle stays closed. Seen in both matches, and again in a separate test in the real page (nothing for 12 seconds). The game looks for the end only when its own clock moves, and this button ends the battle between two steps. It is the only button in all battles that does so. *Mended:* `rest_umberkhind.patch` (js/main.js). `tools/tests/end_button.cjs` guards it: FAULT before, ok after.

2. **From the Edge: the battle begins by itself after 1:55 instead of 6:33.** New soldiers went to their gathering point ready to attack, met the guards there and struck the first blow. That started the battle and took 4:38 of building time. Lost twice that way (18:42 and 21:23, "villages"). *Mended:* while the village is built, new soldiers only walk to the gathering point. With it the battle begins at 6:33. The moment the battle begins was compared for the practice players of all 41 battles: only this one changes. `rest_pataliputra.patch` (js/game.js).

3. **Ponda: the easier wall is kept secret.** The north wall needs no mine and is one step ahead from the start, but the goals name only the east wall. East: lost 14:59, 20:32 and, with seed 2, 15:36. North: won 15:45 and, with seed 2, 16:23. *Mended in words:* the goals say "Or the north wall: no mine needed, only a bank (25 wood)", and "Next time" says it too. `rest_ponda_udayagiri.patch`.

4. **The Road Up the Rock: the stonecutters are not at the rock, and the goals do not say so.** Lost at 20:53 with 0% of the first rock done. For seven minutes the goals showed 14 shields "beside them" and "Stonecutters: 12, least 6", which looks right, but nobody was working. *Mended in words:* "Stonecutters: 12, at the rock: 0. Least 6", red while nobody is there, and "Next time" names the button. With the two buttons it was won at 15:19. Without them it was lost again with seed 2 (16:56). Same patch.

5. **Sonpet: "Three Kingdoms" is cut off** on the statistics page. *Mended:* `rest_pages.patch` (css/end.css), looked at.

Dholpur was lost at 11:01 through the hand: its plan walks in short steps, and at one order every 14 seconds the generals agreed before it arrived. Sent straight at the camp it won.

## Kalinga, the fuller battle (d0c1608b)

It no longer stays open: ten matches by mouse, all decided. The messages say at every moment what comes next: the gate, the streets by the wall, the market, the Royal Hall.

| Hand | Level, seed | Result | Own lost | Enemies lost |
|---|---|---|---|---|
| goes with 40, all together | Easy, 1 | won 12:27 | 25 | 70 |
| the same | Medium, 1 | won 14:33 | 61 | 108 |
| the same | Medium, 2 | won 12:59 | 73 | 104 |
| does what the message at 3:01 says: ten stay, the others march | Easy, 1 | won 12:11 | 20 | 72 |
| the same | Medium, 1 | won 18:44 | 51 | 118 |
| the same | Medium, 2 | **lost 9:13**, Samrat Ashoka badly wounded; tried again, won 8:02 | 19; 46 | 31; 102 |
| the same, with `rest_box.patch` | Medium, 2, 3 and 4 | won 17:19, 19:12, 15:16 | 87, 88, 71 | 106, 116, 106 |

- **A box round the army takes the leader along.** The Army button leaves the leader out "to stay out of danger", but a box drawn round the men beside the Samrat took him too, and in the match that was looked at he marched 60 steps into the city. The lost match was not recorded step by step, so this is its likely cause and not a proven one. *Mended:* a box round soldiers leaves the leader out and says so once; a box round the leader alone still takes the leader. It holds for all battles. Tried in The Hot Dish, Khanwa, Haldighati, Jaitpur and Narrai: all won. `tools/tests/clicks.cjs` is well. `rest_box.patch` (js/input.js, js/main.js).
- **Is the advice at 3:01 a trap,** since the city attacks at 3:50? No. A practice player that obeys at once won 6 of 6 on Medium (15 to 33 minutes) and 6 of 6 on Easy (12 to 15).
- **33 minutes is long.** On Medium the army that marches with twenty is sometimes beaten, and new men follow in tens. A word at 3:01 such as "with fewer than thirty, wait for the next attack first" would shorten it. Proposal, not changed.

## Proposals, nothing changed

- **Ponda, east wall, Medium:** the fort throws down a ladder about every 11 seconds, and six were gone in about one minute. 16 seconds would give a slow hand time to bring its men up. Not tried. The practice player wins 6 of 6 on both walls, also with one order every 6 seconds, so this is only about a slow hand.
- **From the Edge:** 33:11 is long. The hand lost and retook villages three times. "At most 4 lost" could stay; I would lengthen the time between two of his marches by a quarter on Medium. Not tried.

## All matches

The battle begins when the building time is over.

| Campaign | Battle | First try | Battle began | Own lost | Enemies lost | Second try |
|---|---|---|---|---|---|---|
| chandragupta | pataliputra | **lost** 18:42 | 1:55 | 132 | 232 | won 33:11, with the mend and the whole building time |
| chandragupta | seleucus | won 19:59 | 6:35 | 0 | 0 |  |
| samudragupta | forestkings | won 13:34 | 6:39 | 37 | 84 |  |
| samudragupta | kanchi | won 11:35 | 6:17 | 48 | 132 |  |
| pulakeshin | puri | won 9:55 | 6:33 | 37 | 112 |  |
| pulakeshin | narmada | won 13:07 | 6:30 | 9 | 46 |  |
| pulakeshin | vatapi | won 14:38 | 6:37 | 38 | 85 |  |
| prithviraj | mahoba | won 16:08 | 6:14 | 27 | 107 |  |
| prithviraj | tarain | won 9:32 | 6:24 | 23 | 29 |  |
| prithviraj | tarain2 | won 14:23 | 6:21 | 45 | 49 |  |
| hammir | hinduvat | won 14:47 | 6:33 | 42 | 150 |  |
| hammir | stone | won 14:19 | 6:01 | 109 | 290 |  |
| hammir | lastgate | won 11:42 | 6:01 | 39 | 76 |  |
| krishnadevaraya | udayagiri | **lost** 20:53 | 6:22 | 64 | 121 | won 15:19, with the two buttons of the battle |
| krishnadevaraya | kondavidu | won 14:26 | 6:34 | 24 | 104 |  |
| krishnadevaraya | raichur | won 13:36 | 6:32 | 95 | 142 |  |
| sanga | dholpur | **lost** 11:01 | 6:29 | 85 | 34 | won 13:03, the army sent straight at the camp |
| sanga | gagron | won 14:05 | 8:41 | 51 | 152 |  |
| sanga | bayana | won 14:30 | 6:28 | 70 | 91 |  |
| sanga | khanwa | won 14:36 | 6:24 | 164 | 203 |  |
| durgavati | narrai | won 10:38 | 6:23 | 25 | 133 |  |
| durgavati | narrai2 | won 10:30 | 6:35 | 19 | 54 |  |
| pratap | haldighati | won 14:40 | 6:23 | 48 | 150 |  |
| pratap | gogunda | won 15:31 | 6:13 | 14 | 47 |  |
| pratap | mohi | won 12:40 | 6:14 | 18 | 34 |  |
| pratap | dewair | won 15:07 | 6:17 | 32 | 98 |  |
| shivaji | pratapgad | won 13:32 | 6:36 | 49 | 85 |  |
| shivaji | kolhapur | won 12:05 | 6:39 | 29 | 41 |  |
| shivaji | chakan | won 14:06 | 6:05 | 19 | 87 |  |
| shivaji | umberkhind | won 14:38 | 6:11 | 23 | 48 |  |
| shivaji | purandar1665 | won 15:10 | 6:09 | 38 | 100 |  |
| shivaji | salher | won 15:55 | 6:15 | 71 | 101 |  |
| shivaji | umrani | won 19:21 | 7:33 | 85 | 117 |  |
| shivaji | ponda | **lost** 14:59 | 6:37 | 79 | 31 | lost again 20:32 (east wall, too late); won 15:45 at the north wall |
| bajirao | jaitpur | won 10:24 | 6:18 | 53 | 113 |  |
| bajirao | bhopal | won 10:51 | 6:33 | 31 | 80 |  |
| chandbibi | sonpet | won 11:46 | 6:33 | 42 | 73 |  |
| akbar | ranthambore_akbar | won 16:10 | 6:24 | 48 | 191 |  |
| akbar | haldighati_amber | won 12:30 | 6:19 | 34 | 53 |  |
| akbar | gogunda_amber | won 14:54 | 6:05 | 21 | 96 |  |
| akbar | ahmednagar_murad | won 16:06 | 7:26 | 54 | 172 |  |
