# Balance of all battles: before and after (26 December)

Patch: `/tmp/claude-0/s/147468862314/scratchpad/balance.patch` (against the shared working tree, checked with `git apply --check`). Result lines of every run: `/tmp/claude-0/s/147468862314/scratchpad/bal/out/` (mine) and `/tmp/claude-0/s/147468862314/scratchpad/critic/bal3/` (the runs of the agent before me).
Counts are "won/played" by the practice player with the good plan. Goal: Easy nearly always, Standard about 5 of 6, Hard 3 to 4 of 6; doing nothing loses; the wrong plans lose.

## What the patch changes
Numbers in five battles, and the test players. No text is touched, no rule of the whole game.

| battle | file | number | before | after |
|---|---|---|---|---|
| Delhi | js/missions/bajirao.js | life of the player's riders | Standard x1, Hard x1.2 (only Hard had help) | Standard x1.02, Hard x1.08 |
| Palkhed | js/missions/bajirao.js | guards of the water parties | Standard x1, Hard x0.83 | Standard x0.86, Hard x0.805 |
| Gudapura | js/missions/prithviraj_early.js | garrison inside the town | Standard x0.88, Hard x1 | Standard x0.8, Hard x0.9 |
| Umrani | js/missions/shivaji_umrani.js | FORCE, size of Bahlol Khan's army on Hard | 0.97 | 0.94 |
| The Hot Dish | js/missions/chandragupta.js | TRACK, trackers sent into a wood on Hard | 18 | 16 |

Test players (tools/tests): chandragupta_play.mjs wrote a number into `u.stay`, which the leader code of the game now uses for an object; renamed to `u.postAt` (Pataliputra plays again). naiki, pratap, prithviraj, shivaji .mjs: the saved game loaded in the middle of a test now gets a fixed `luck` (see "Same seed, different result").
`pulakeshin.mjs` needs the same one line; the agent for Krishnadevaraya has exactly this line in `S/krishna-2-diwani-letters.patch`. So that both patches apply, it is NOT in balance.patch but alone in `/tmp/claude-0/s/147468862314/scratchpad/balance-seed-pulakeshin.patch`: apply it only if that other patch is not applied.

## Same seed, different result: found
`js/save.js` line 26 writes `luck: Math.floor(Math.random() * 1e9)` into every save, and a loaded game seeds its random numbers from it (`js/game.js` line 32). The test players save and load at 4:00 and play on in the loaded game, so every run got new dice from there. The game itself is exact. (Found also by the Krishnadevaraya agent; I checked it: Palkhed seed 3 gave 4:03 and 4:04 in one process.) With the fix the patched fresh tree and my measuring tree gave the same lines in 17 of 17 battles compared.
All "before" numbers of the agent before me were taken with the open dice: they are honest samples, but cannot be repeated run by run.
Not fixed, only seen: Palkhed seed 5 reports "DIFF cleared" (the list of trees cleared at the start differs after loading; `js/save.js` line 43). Pataliputra on Hard: 4 of 12 battles were not over when the test stops at 15:00; they count as not won.

## The changed battles
| battle | level | before | measured on the way | after | Easy after | wrong plans after |
|---|---|---|---|---|---|---|
| Delhi | Standard | 33/46 (x1: 5/6, 14/20, 14/20) | x1.03 20/20, x1.06 19/20, x1.12 20/20 | x1.02: 19/20 | 6/6 | 0/18 (six wrong plans, doing nothing among them) |
| Delhi | Hard | 26/26 (x1.2) | | x1.08: 13/20 | | 0/12 |
| Palkhed | Standard | 10/26 (3/6, 7/20) | x0.9 12/20, x0.83 18/20 | x0.86: 16/20 | 6/6 | 0/9 |
| Palkhed | Hard | 9/26 (2/6, 7/20) | x0.82 7/20, x0.81 7/19, x0.80 16/20, x0.76 15/20 | x0.805: 13/20 | | 0/6 |
| Gudapura | Standard | 17/26 (4/6, 13/20) | | x0.8: 35/40 | 6/6 | 0/9 |
| Gudapura | Hard | 11/26 (2/6, 9/20) | x0.95 10/20, x0.8 13/20 | x0.9: 14/20 | | 0/9 |
| Umrani | Standard | 11/12 (truce 5/6, sunset 6/6) | | same | 6/6 | 1/6 ("mute" won once) |
| Umrani | Hard | 1/12 (truce 1/6, sunset 0/6) | 0.92: truce 5/8, sunset 8/8; 0.95: truce 2/8, sunset 5/8 | 0.94: 11/16 (truce 4/8, sunset 7/8) | | 1/9 ("mute" won once) |
| The Hot Dish | Hard | 6/20 | chariots less sharp (3 to 2.7) 3/12; one rider fewer 2/12; trackers 14: 9/12 | trackers 16: 7/12 | 2/2 | 0/8 |
| Pataliputra | all | no result (test player crashed) | | Easy 6/6, Standard 11/12, Hard 7/12 | | not run |

Remarks, also the bad ones:
- Delhi on Standard is now above the goal (19/20): 2 percent more life is the smallest step, and it turns 14/20 into 19/20. Anything between does not exist with this number.
- Palkhed on Hard has a cliff: with 15 riders in the last water party the player wins 7 of 20, with 14 riders 13 to 16 of 20. x0.805 is the hardest setting on the good side of it (first parties as before, last party one rider fewer).
- Gudapura on Hard: the size of the garrison moves little (x1 9/20, x0.95 10/20, x0.9 14/20, x0.8 13/20); 14/20 is a little above the goal.
- Delhi's wrong plans were run with x1.03 on Standard (a little more help than the x1.02 of the patch) and still lost every time.
- The comment behind `soft` in bajirao.js still says "a fifth fewer on Hard"; it is a note in the code, not a text of the game, and I left it.
- Umrani on Hard is steep too: 0.95 gives 7/16, 0.94 gives 11/16. With the truce accepted it is 4 of 8 now (was 1 of 6).

## Every battle
"same" = nothing changed there. Standard and Hard hold all runs that exist (seeds 1 to 6 of the agent before me, plus my seeds 7 to 12 or more wherever 6 did not decide). Easy: 2 runs each (seeds 1, 2), 6 for the changed ones. Doing nothing: 1 run each at Standard, more where it won.

| battle | Easy | Standard before | Standard after | Hard before | Hard after | doing nothing, Standard |
|---|---|---|---|---|---|---|
| threekings | 2/2 | 6/6 | same | 5/6 | same | 0 won of 1 |
| uncle | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| narmada | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| vatapi | 2/2 | 6/6 | same | 5/6 | same | 0 won of 1 |
| forestkings | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| kanchi | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| puri | 2/2 | 6/6 | same | 6/12 | same | 0 won of 1 |
| ranthambore | 2/2 | 6/6 | same | 6/6 | same | 2 won of 6 |
| hinduvat | 2/2 | 6/6 | same | 9/12 | same | 0 won of 1 |
| stone | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| lastgate | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| khatoli | 2/2 | 6/6 | same | 8/12 | same | 0 won of 1 |
| dholpur | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| gagron | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| bayana | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| khanwa | 2/2 | 6/6 | same | 5/6 | same | 0 won of 1 |
| ahmednagar | 2/2 | 6/6 | same | 5/6 | same | 0 won of 1 |
| sonpet | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| bazbahadur | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| narrai | 2/2 | 6/6 | same | 5/6 | same | 0 won of 1 |
| narrai2 | 4/4 | 12/12 | same | 12/12 | same | 0 won of 1 |
| palkhed | 6/6 | 10/26 | 16/20 | 9/26 | 13/20 | see below |
| jaitpur | 2/2 | 15/18 | same | 6/6 | same | 0 won of 1 |
| bhopal | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| haldighati_amber | 2/2 | 6/6 | same | 5/6 | same | 0 won of 1 |
| gogunda_amber | 2/2 | 6/6 | same | 5/6 | same | 0 won of 1 |
| ahmednagar_murad | 2/2 | 6/6 | same | 6/12 | same | 0 won of 1 |
| ranthambore_akbar | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| panipat_vanguard | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| ahmedabad_akbar | 2/2 | 6/6 | same | 9/12 | same | 0 won of 1 |
| haldighati | 4/4 | 12/12 | same | 11/12 | same | 0 won of 1 |
| gogunda | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| mohi | 2/2 | 6/6 | same | 5/6 | same | no such plan in the test player |
| dewair | 4/4 | 12/12 | same | 12/12 | same | no such plan in the test player |
| chittor | 4/4 | 10/12 | same | 11/12 | same | 3 won of 6 |
| kumbhalgarh | 4/4 | 12/12 | same | 9/12 | same | no such plan in the test player |
| lasthunt | 2/2 | 6/6 | same | 9/12 | same | no such plan in the test player |
| gudapura | 6/6 | 17/26 | 35/40 | 11/26 | 14/20 | see below |
| mahoba | 2/2 | 12/14 | same | 10/20 | same | no such plan in the test player |
| tarain2 | 2/2 | 17/18 | same | 6/6 | same | 0 won of 1 |
| purandar | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| kolhapur | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| panhala | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| pavankhind | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| chakan | 2/2 | 31/36 | same | 6/6 | same | 0 won of 1 |
| pratapgad | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| purandar1665 | 2/2 | 6/6 | same | 5/6 | same | 0 won of 1 |
| pune | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| umberkhind | 2/2 | 6/6 | same | 5/6 | same | 0 won of 1 |
| sinhagad | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| dindori | 2/2 | 6/6 | same | 5/6 | same | 0 won of 1 |
| kasahrada | 4/4 | 10/12 | same | 12/12 | same | 0 won of 1 |
| tarain | not run | 6/6 | same | 9/12 | same | no such plan in the test player |
| hydaspes | not run | 6/6 | same | 5/6 | same | no such plan in the test player |
| delhi | 6/6 | 33/46 | 19/20 | 26/26 | 13/20 | see below |
| hotdish | 2/2 | 6/6 | same | 6/20 | 7/12 | see below |
| pataliputra | 6/6 | 11/12 | same | 7/12 | same | see below |
| seleucus | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| salher | 2/2 | 6/6 | same | 6/12 | same | 0 won of 1 |
| panhala1673 | 2/2 | 6/6 | same | 6/6 | same | 0 won of 1 |
| kalinga | not run | 6/6 | same | 6/6 | same | no such plan in the test player |
| umrani | 6/6 | 11/12 | same | 1/12 | 11/16 | see below |
| diwani | 3/3 | 3/3 | same | 2/3 | same | see below |

Not run by me: Easy and "doing nothing" for Tarain, Hydaspes, Kalinga (their test players take other words; HANDOFF.md has Tarain Easy 6/6, Hydaspes Easy 2/2).
Doing nothing in the changed battles (Standard and Hard, inside the wrong plans above): Delhi 0/5, Palkhed 0/5, Gudapura 0/6, Umrani 0/5, The Hot Dish 0/2 (Hard).

## Still wrong after the patch (not touched, for a decision)
1. Doing nothing can win at Ranthambore (Standard 2 of 6, Hard 0 of 3) and at Chittor (Standard 3 of 6, Hard 1 of 3). The garrison fights by itself; at Ranthambore the hall was left with 4 percent. A number does not cure this cleanly; it needs a rule in the mission (for example: only men who were ordered out burn a machine).
2. Hard is easier than the goal in about 30 battles (6/6, or 12/12): uncle, narmada, forestkings, kanchi, ranthambore, stone, lastgate, dholpur, gagron, bayana, sonpet, bazbahadur, narrai2, jaitpur, bhopal, ranthambore_akbar, panipat_vanguard, gogunda, dewair, tarain2, purandar, kolhapur, panhala, pavankhind, chakan, pratapgad, pune, sinhagad, kasahrada, seleucus, panhala1673, kalinga. Not made harder: that is a decision about half of all battles, and 6 runs each are too few to tune on.
3. Hard at the lower edge, left alone (12 runs or more each): Puri 6/12, Ahmednagar (Murad) 6/12, Salher 6/12, Mahoba 10/20, Pataliputra 7/12. Tarain 9/12, Khatoli 8/12 are inside the goal.
4. Chittor: Hard (11/12) is easier than Standard (10/12); only Hard gets smaller waves there.
5. Umrani: the wrong plan "mute" won 1 of 3 on Hard and 1 of 2 on Standard.
6. Diwani (measured only, the tree as it is now, another agent tunes it): Easy 3/3, Standard 3/3, Hard 2/3; wrong plans at Standard won 3 of 8 (crowd 2/2, blind 1/2, centre 0/2, doing nothing 0/2).
7. Standard below 5 of 6 by a little: Chakan 31/36, Jaitpur 15/18, Mahoba 12/14, Chittor 10/12, Kasahrada 10/12, Gudapura now 35/40. All within "about 5 of 6".
