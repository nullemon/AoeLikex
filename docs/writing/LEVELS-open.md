# Levels of the open match: Easy, Medium, Hard

A measurement for the owner. **Nothing in the game was changed.**


- Game: branch `claude/wizardly-curie-rkbddg`, commit `609a8b4`. Map 128 (the middling size the menu begins with), limit 60 game minutes, seeds 1 to 6, the lands the open match draws from (`NAMES` in `js/regions.js`): Ganges, Mewar, Kaveri, Punjab, Narmada, Godavari, Odisha, Tungabhadra.
- The three practice players of `tools/tests/levels_play.mjs` (newcomer, ordinary, good) against the computer of each level, played exactly as that file plays them (steps of 1/20 s, the game, then the player, then the rival). Only more is written down.
- A match with no end at minute 60 counts as not won ("open"). Who was ahead then is given separately: people (villagers and soldiers), soldiers, buildings (not farms, walls or decoration).
- "Wiped before 15": the player lost the match, or had no villager and no soldier left, before minute 15.
- "The rival's first march" is the first time the computer sends men off to attack (its small visits on Easy and Medium included): the minute it sets out, and how many go.
- Six seeds per land and cell. A practice player is not a person (`docs/levels.md`).

## Summary: the aims, worst first

| | Aim | Measured | |
|---|---|---|---|
| 1 | Ordinary wins Medium half to two thirds (50 to 67 %) | 15 of 48 (31 %) | **not met** |
| 2 | Newcomer wins Medium sometimes (aim: about 1 in 6 to 1 in 2) | 0 of 48 (0 %) | **not met** |
| 3 | Newcomer wins Easy nearly always (aim: 5 of 6 or more, 83 %) | 44 of 48 (92 %) | met |
| 4 | Good wins Hard at least 1 in 3, but not always (33 to 99 %) | 25 of 48 (52 %) | met |
| 5 | Nobody wiped out before minute 15 on Easy or Medium | 0 of 288 matches | met |

## Why the ordinary player is far ahead and does not finish: the practice player, not the game

Checked on Ganges, Medium, seed 1 (21 soldiers against 0 at minute 60, no end). The match was played again with every order counted, and came out the same to the last man (killed 401, lost 310, razed 33). What it shows, per five minutes from minute 20 on:

- **It wants soldiers and its yards stand empty.** It asks to train every two seconds (150 times in five minutes), but only 30 to 45 soldiers are given in each five minutes. **200 to 340 train orders in each five minutes are not given: no hand free.** Of its three yards, 0 to 3 have anything in their queue. Its army stays at 10 to 34 while its own target for a march grows to 50, at 44 to 72 people of 120.
- **One order buys one soldier.** In the game one Shift-click puts five in the queue (`js/ui.js`, line 143); the practice player spends one of its two orders in three seconds on each single man, and the same orders must also send idle villagers back to work (90 to 270 not given per five minutes) and steer the fight, which comes first. So it can never replace what it loses: it lost 310 men, about as many as it trained.
- **It hoards wood and runs short of food and gold.** Wood climbs from 900 to 6,800; food stays at 250 to 700 and gold at 50 to 370. It builds farms only when food is under 90 (8 farms the whole match), and sells little at the market.
- **Its marches are too small to finish.** 10 to 20 men at a time reach the rival's hall, break part of the town (33 buildings by minute 60), and are worn down while the rival, who kept 28 to 33 villagers all match, trains again. To win, every building but farms, walls and watchtowers must fall; 17 were still standing, and it had seen only 3 of them.

**The game's part:** the position is won and the game gives what is needed to finish it. The good player, with five orders in three seconds, won Medium on Ganges 6 of 6 in a median of 22 minutes. A person with the same goods would queue five at a click, build farms with the spare wood, and march with 40. What the game does make long is the ending: every house and storehouse must be razed, and the rival rebuilds while his villagers live. That is a design choice, not a fault, but it is why a player who is "ahead" can still be 15 or more buildings from the end.

**It holds on all eight lands, and for the losses too.** Over all 48 ordinary matches on Medium (medians):

| Result | Matches | Orders not given | Wood unused at minute 20 / 30 | Its soldiers at 20 / 30 | Rival's soldiers at 30 |
|---|---|---|---|---|---|
| won | 15 | 73 % | 910 / 2,959 | 16 / 27 | 2 |
| lost (about minute 34) | 23 | 77 % | 992 / 2,921 | 17 / 3 | 17 |
| no end | 10 | 75 % | 843 / 2,037 | 16 / 16 | 16 |

Won, lost and open look the same until minute 20: about 16 soldiers, nearly 1,000 wood unused, three orders in four not given. What decides the match is whether that small army survives the rival's first big march (20 men and more from minute 14 to 20). With nearly 3,000 wood lying unused at minute 30, a loss is the same fault as an open match: too few soldiers bought, one at a time. By land, wins of 6: Godavari 4, Mewar, Punjab, Odisha and Tungabhadra 2, Ganges, Kaveri and Narmada 1. No land is far from the others.

**The newcomer on Medium is another matter.** It lost all 48, at about minute 28, and it does not hoard: at minute 30 it has 80 wood left and no soldiers, against 30. It simply has too few men when the rival's first real army comes. To make "newcomer wins Medium sometimes" true, either the rival on Medium would have to come later or smaller, or the newcomer is weaker than the people the aim means. Which of the two, this measurement cannot say.

**Not one of your aims, but in the table:** on Hard the newcomer was wiped out before minute 15 in 42 of 48 matches, by an army of 20 at minute 7.

**So the ordinary player's low rate on Medium measures the practice player's hand, not the level.** The aim "ordinary wins Medium half to two thirds" cannot be judged with it until it queues several soldiers per order (as Shift does), or until the farm rule follows the spare wood.

## The nine cells, all complete lands together

Medians over the matches of each cell. In brackets after an age: in how many matches it was reached at all, when not in all.

| Level | Player | Won | Lost | No end (ahead / behind) | Wiped before 15 | Minutes to win, median | Nagar / 3rd / 4th age, median minute | Rival's first march: minute, men | People at 10 / 20 / 30 (you : rival) | Goods unused at 15 |
|---|---|---|---|---|---|---|---|---|---|---|
| Easy | newcomer | **44** of 48 (92 %) | 0 | 4 (3 / 1) | 0 | 37.5 | 15.1 / 26.3 (47) / never | 13.5, 4 | 38 : 21 / 32 : 25 / 37 : 24 | 5050 |
| Easy | ordinary | **47** of 48 (98 %) | 0 | 1 (0 / 1) | 0 | 19.5 | 10.4 / 17 (32) / 26.2 (10) | 13.5, 4 (in 36) | 53 : 21 / 54 : 21 / 54 : 19 | 2996 |
| Easy | good | **48** of 48 (100 %) | 0 | 0 (0 / 0) | 0 | 15.3 | 8 / 12.6 (36) / 19.1 (6) | 13.5, 4 (in 22) | 57 : 15 / 110 : 6 / – : – | 634 |
| Medium | newcomer | **0** of 48 (0 %) | 48 | 0 (0 / 0) | 0 | – | 15.1 (47) / 27.5 (12) / never | 9.3, 7 | 35 : 33 / 32 : 38 / 9 : 60 | 3175 |
| Medium | ordinary | **15** of 48 (31 %) | 23 | 10 (4 / 6) | 0 | 30.3 | 10.4 (47) / 17.4 (47) / 25.2 (34) | 9.3, 7 | 52 : 31 / 51 : 29 / 48 : 47 | 1289 |
| Medium | good | **46** of 48 (96 %) | 2 | 0 (0 / 0) | 0 | 22.8 | 8.3 / 13 (47) / 19.5 (40) | 9.3, 7 | 57 : 31 / 97 : 35 / – : – | 655 |
| Hard | newcomer | **0** of 48 (0 %) | 48 | 0 (0 / 0) | 42 | – | 15.2 (1) / never / never | 7.2, 20 | 7 : 53 / 24 : 73 / – : – | 1245 |
| Hard | ordinary | **0** of 48 (0 %) | 47 | 1 (0 / 1) | 5 | – | 10.4 (42) / 17.4 (38) / 25 (3) | 7.2, 20 | 46 : 48 / 47 : 70 / 34 : 70 | 1095 |
| Hard | good | **25** of 48 (52 %) | 20 | 3 (3 / 0) | 5 | 25.4 | 8.3 (46) / 13.7 (40) / 19.9 (29) | 7.2, 20 | 51 : 49 / 84 : 69 / 66 : 65 | 500 |

## Far ahead, but the match never ended

The test: when minute 60 came, the player had at least twice the rival's soldiers and half as many people again. Ordinary player: 3 matches; all players: 7.

What stood at minute 60 (from the log written every minute):

| Level | Land, seed | Soldiers you : rival | Rival buildings that keep him alive (seen by you): kinds | Nearest of your soldiers to one of them, tiles | Your army: median / front (0 home, 1 rival's hall) | Your soldiers marching / idle | Final push since minute | Goods: food, wood, stone, gold | People | Last 10 minutes |
|---|---|---|---|---|---|---|---|---|---|---|
| Medium | Ganges 2 | 16 : 1 | 11 (5 seen): storehouse,house,range,tower,barracks | 4 | 0.9 / 1 | 12 / 3 | 26 | 1748, 9854, 1751, 505 | 52 of 100 | gold under 60 in 0 of last 10 min; wood over 1500 in 10; army near home in 3, at the rival's hall in 3; at the people limit in 0 |
| Medium | Ganges 1 | 21 : 0 | 17 (3 seen): town,house,storehouse,stable,tower,market,barracks | 3 | 0.9 / 1 | 14 / 7 | 26 | 412, 6777, 1928, 53 | 57 of 120 | gold under 60 in 1 of last 10 min; wood over 1500 in 10; army near home in 7, at the rival's hall in 1; at the people limit in 0 |
| Medium | Narmada 3 | 30 : 2 | 17 (11 seen): house,elephantpen,storehouse,tower,town,barracks,range,stable,market | 2 | 0.8 / 0.9 | 26 / 2 | 26 | 2053, 9191, 1836, 196 | 67 of 90 | gold under 60 in 0 of last 10 min; wood over 1500 in 10; army near home in 3, at the rival's hall in 6; at the people limit in 0 |

## Per land

### Ganges

| | newcomer | ordinary | good |
|---|---|---|---|
| Easy | 6 won, 0 lost, 0 open | 6 won, 0 lost, 0 open | 6 won, 0 lost, 0 open |
| Medium | 0 won, 6 lost, 0 open | 1 won, 2 lost, 3 open | 6 won, 0 lost, 0 open |
| Hard | 0 won, 6 lost, 0 open | 0 won, 5 lost, 1 open | 4 won, 2 lost, 0 open |

Every match. Ages: minute of Nagar, third, fourth age. March: the rival's first march, minute and men. People: villagers and soldiers, you : rival. Goods at 15: food, wood, stone, gold unused.

| Level | Player | Seed | Result | Min | Ages | March | People 10 / 20 / 30 | Goods at 15 | Wiped < 15 | At the stop (people, soldiers, buildings, you : rival) |
|---|---|---|---|---|---|---|---|---|---|---|
| Easy | newcomer | 1 | **won** | 35.6 | 15.1 / 28.9 / – | 13.5, 4 | 38:21 / 39:28 / 32:10 | 1660, 1450, 740, 1150 |  |  |
| Easy | newcomer | 2 | **won** | 39.9 | 15.1 / 26.3 / – | 13.5, 4 | 39:20 / 41:25 / 30:21 | 1340, 1400, 970, 930 |  |  |
| Easy | newcomer | 3 | **won** | 39.3 | 15 / 26.3 / – | 13.5, 4 | 38:22 / 31:27 / 28:19 | 1650, 1410, 990, 1000 |  |  |
| Easy | newcomer | 4 | **won** | 40.5 | 15.1 / 27.3 / – | 13.5, 4 | 39:22 / 31:27 / 30:23 | 1967, 1370, 700, 930 |  |  |
| Easy | newcomer | 5 | **won** | 36.2 | 15.1 / 26.3 / – | 13.5, 4 | 39:22 / 40:28 / 45:26 | 1610, 1420, 930, 1100 |  |  |
| Easy | newcomer | 6 | **won** | 29.5 | 15 / 26.3 / – | 13.5, 4 | 39:21 / 42:26 / – | 1910, 1370, 780, 990 |  |  |
| Easy | ordinary | 1 | **won** | 21.6 | 10.3 / 17.6 / – | – | 53:20 / 61:5 / – | 674, 1105, 674, 849 |  |  |
| Easy | ordinary | 2 | **won** | 15.8 | 10.3 / – / – | 13.5, 4 | 52:21 / – / – | 706, 851, 748, 585 |  |  |
| Easy | ordinary | 3 | **won** | 28.7 | 10.3 / 17 / 24.9 | 13.7, 4 | 53:22 / 58:24 / – | 813, 663, 694, 718 |  |  |
| Easy | ordinary | 4 | **won** | 17.6 | 10.7 / 17.4 / – | 13.5, 4 | 51:22 / – / – | 507, 1023, 888, 560 |  |  |
| Easy | ordinary | 5 | **won** | 21.1 | 10.4 / 17.4 / – | 15.4, 4 | 53:22 / 66:0 / – | 559, 771, 744, 721 |  |  |
| Easy | ordinary | 6 | **won** | 14.8 | 10.3 / – / – | – | 54:21 / – / – | – |  |  |
| Easy | good | 1 | **won** | 15.4 | 10.1 / 12.1 / – | 13.5, 4 | 55:11 / – / – | 159, 216, 282, 44 |  |  |
| Easy | good | 2 | **won** | 12.6 | 7.9 / – / – | – | 56:13 / – / – | – |  |  |
| Easy | good | 3 | **won** | 12.2 | 7.9 / – / – | – | 56:15 / – / – | – |  |  |
| Easy | good | 4 | **won** | 16.7 | 7.8 / 12.7 / – | 13.7, 4 | 56:16 / – / – | 72, 142, 240, 198 |  |  |
| Easy | good | 5 | **won** | 12.9 | 7.9 / 12.3 / – | – | 62:7 / – / – | – |  |  |
| Easy | good | 6 | **won** | 12 | 7.9 / – / – | – | 61:11 / – / – | – |  |  |
| Medium | newcomer | 1 | lost | 27.9 | 15.1 / – / – | 9.3, 7 | 34:34 / 31:39 / – | 550, 540, 540, 820 |  |  |
| Medium | newcomer | 2 | lost | 28.3 | 15 / – / – | 9.3, 7 | 35:33 / 26:30 / – | 310, 990, 660, 625 |  |  |
| Medium | newcomer | 3 | lost | 27.9 | 15.1 / – / – | 9.3, 7 | 35:33 / 43:37 / – | 1320, 810, 550, 865 |  |  |
| Medium | newcomer | 4 | lost | 30.2 | 15.1 / – / – | 9.3, 7 | 24:36 / 29:40 / 9:67 | 297, 630, 670, 475 |  |  |
| Medium | newcomer | 5 | lost | 30.3 | 15 / 28.6 / – | 9.3, 7 | 35:35 / 40:42 / 6:63 | 1050, 870, 710, 830 |  |  |
| Medium | newcomer | 6 | lost | 33 | 15.4 / 28.2 / – | 9.3, 7 | 35:33 / 35:22 / 7:32 | 655, 80, 850, 395 |  |  |
| Medium | ordinary | 1 | open | 60 | 10.3 / 17.5 / 25.1 | 9.3, 7 | 52:33 / 54:28 / 51:51 | 202, 490, 432, 66 |  | people 57:28, soldiers 21:0, buildings 18:18 **far ahead** |
| Medium | ordinary | 2 | open | 60 | 10.3 / 17 / 24.9 | 9.3, 7 | 52:34 / 59:32 / 60:50 | 352, 418, 540, 481 |  | people 52:21, soldiers 16:1, buildings 15:12 **far ahead** |
| Medium | ordinary | 3 | lost | 52.4 | 10.4 / 17.6 / 25 | 9.3, 7 | 54:35 / 54:31 / 55:44 | 75, 390, 360, 210 |  |  |
| Medium | ordinary | 4 | lost | 30.7 | 10.4 / 17.4 / 25.3 | 9.3, 7 | 49:36 / 49:42 / 15:61 | 79, 720, 610, 365 |  |  |
| Medium | ordinary | 5 | **won** | 31.2 | 10.3 / 17.6 / 25.3 | 9.3, 7 | 51:33 / 57:19 / 64:5 | 172, 164, 480, 173 |  |  |
| Medium | ordinary | 6 | open | 60 | 10.4 / 17.3 / 25.4 | 9.3, 7 | 53:34 / 38:35 / 51:42 | 287, 314, 410, 60 |  | people 44:46, soldiers 7:13, buildings 13:20 |
| Medium | good | 1 | **won** | 22.3 | 8.1 / 13.2 / 19.1 | 9.3, 7 | 58:28 / 96:28 / – | 35, 218, 102, 68 |  |  |
| Medium | good | 2 | **won** | 21.9 | 8.1 / 13.3 / 19.6 | 9.3, 7 | 58:29 / 97:28 / – | 105, 430, 228, 147 |  |  |
| Medium | good | 3 | **won** | 19.3 | 8.8 / 13 / – | 9.3, 7 | 63:35 / – / – | 110, 95, 62, 72 |  |  |
| Medium | good | 4 | **won** | 25.3 | 8.4 / 13 / – | 9.3, 7 | 59:28 / 97:38 / – | 21, 272, 112, 41 |  |  |
| Medium | good | 5 | **won** | 22.8 | 8 / 12.9 / 20.2 | 9.3, 7 | 57:33 / 107:27 / – | 158, 230, 104, 10 |  |  |
| Medium | good | 6 | **won** | 19.7 | 8.1 / 12.9 / – | 9.3, 7 | 56:30 / – / – | 204, 320, 126, 77 |  |  |
| Hard | newcomer | 1 | lost | 11.7 | – / – / – | 7.2, 20 | 3:54 / – / – | – | 11.7 |  |
| Hard | newcomer | 2 | lost | 12.3 | – / – / – | 7.3, 20 | 1:49 / – / – | – | 10 |  |
| Hard | newcomer | 3 | lost | 10.7 | – / – / – | 7.2, 20 | 3:59 / – / – | – | 10.3 |  |
| Hard | newcomer | 4 | lost | 9.3 | – / – / – | 7.2, 20 | – / – / – | – | 9.3 |  |
| Hard | newcomer | 5 | lost | 11.9 | – / – / – | 7.2, 20 | 2:57 / – / – | – | 9.2 |  |
| Hard | newcomer | 6 | lost | 12.3 | – / – / – | 7.2, 20 | 9:52 / – / – | – | 12.3 |  |
| Hard | ordinary | 1 | lost | 24.8 | 10.3 / 17.1 / – | 7.2, 20 | 42:49 / 41:68 / – | 330, 375, 190, 60 |  |  |
| Hard | ordinary | 2 | lost | 26.3 | 10.4 / 16.9 / – | 7.3, 20 | 45:41 / 48:55 / – | 445, 400, 240, 85 |  |  |
| Hard | ordinary | 3 | open | 60 | 10.3 / 17.5 / 25.1 | 7.2, 20 | 39:51 / 56:54 / 61:62 | 143, 215, 300, 185 |  | people 14:70, soldiers 0:21, buildings 10:18 |
| Hard | ordinary | 4 | lost | 14.8 | – / – / – | 7.2, 20 | 36:52 / – / – | – | 14.3 |  |
| Hard | ordinary | 5 | lost | 26.3 | 10.4 / 17.4 / – | 7.3, 20 | 51:47 / 46:51 / – | 344, 364, 264, 108 |  |  |
| Hard | ordinary | 6 | lost | 25.2 | 10.5 / 21.5 / – | 7.2, 20 | 48:52 / 28:67 / – | 12, 15, 290, 35 |  |  |
| Hard | good | 1 | **won** | 24.1 | 8.2 / 13.2 / 19.3 | 7.4, 20 | 41:46 / 86:38 / – | 90, 230, 160, 200 |  |  |
| Hard | good | 2 | **won** | 23.6 | 7.9 / 14 / 20.5 | 7.6, 20 | 53:48 / 90:58 / – | 4, 274, 152, 147 |  |  |
| Hard | good | 3 | **won** | 19.7 | 8.3 / 13.6 / – | 7.6, 20 | 51:50 / – / – | 125, 300, 170, 195 |  |  |
| Hard | good | 4 | lost | 25.5 | 8.4 / 13.2 / – | 7.2, 20 | 58:51 / 86:66 / – | 60, 242, 142, 56 |  |  |
| Hard | good | 5 | **won** | 21.3 | 8.3 / 13.2 / 19.7 | 7.2, 20 | 50:46 / 85:26 / – | 99, 57, 126, 54 |  |  |
| Hard | good | 6 | lost | 24.5 | 8.1 / – / – | 7.3, 20 | 14:52 / 8:74 / – | 45, 85, 270, 255 |  |  |

### Mewar

| | newcomer | ordinary | good |
|---|---|---|---|
| Easy | 5 won, 0 lost, 1 open | 6 won, 0 lost, 0 open | 6 won, 0 lost, 0 open |
| Medium | 0 won, 6 lost, 0 open | 2 won, 3 lost, 1 open | 6 won, 0 lost, 0 open |
| Hard | 0 won, 6 lost, 0 open | 0 won, 6 lost, 0 open | 3 won, 3 lost, 0 open |

Every match. Ages: minute of Nagar, third, fourth age. March: the rival's first march, minute and men. People: villagers and soldiers, you : rival. Goods at 15: food, wood, stone, gold unused.

| Level | Player | Seed | Result | Min | Ages | March | People 10 / 20 / 30 | Goods at 15 | Wiped < 15 | At the stop (people, soldiers, buildings, you : rival) |
|---|---|---|---|---|---|---|---|---|---|---|
| Easy | newcomer | 1 | **won** | 46.7 | 15.2 / 26.3 / – | 13.5, 4 | 39:21 / 29:25 / 29:29 | 1570, 1580, 740, 1060 |  |  |
| Easy | newcomer | 2 | open | 60 | 15.3 / 27.1 / – | 13.5, 4 | 38:23 / 27:23 / 22:32 | 1286, 1130, 1340, 920 |  | people 35:25, soldiers 13:11, buildings 9:21 |
| Easy | newcomer | 3 | **won** | 41.7 | 15.3 / 26.4 / – | 13.5, 4 | 31:20 / 33:26 / 32:23 | 2010, 1350, 730, 960 |  |  |
| Easy | newcomer | 4 | **won** | 43.7 | 15.1 / 26.3 / – | 13.5, 4 | 37:21 / 32:24 / 39:17 | 2440, 1620, 790, 885 |  |  |
| Easy | newcomer | 5 | **won** | 49.1 | 15.2 / 26.5 / – | 13.5, 4 | 38:20 / 22:22 / 27:25 | 1840, 1130, 800, 1005 |  |  |
| Easy | newcomer | 6 | **won** | 29.6 | 15.1 / 26.3 / – | 13.5, 4 | 35:20 / 40:22 / – | 1720, 1180, 750, 1160 |  |  |
| Easy | ordinary | 1 | **won** | 29.2 | 10.8 / 16.5 / 26.2 | 13.5, 4 | 50:20 / 45:12 / – | 630, 773, 648, 631 |  |  |
| Easy | ordinary | 2 | **won** | 27.3 | 10.4 / 17.4 / – | 13.5, 4 | 52:21 / 51:4 / – | 809, 1041, 746, 736 |  |  |
| Easy | ordinary | 3 | **won** | 14.4 | 10.5 / – / – | – | 54:20 / – / – | – |  |  |
| Easy | ordinary | 4 | **won** | 24.7 | 10.5 / 16.9 / – | 16.2, 4 | 52:21 / 57:15 / – | 1303, 1405, 650, 914 |  |  |
| Easy | ordinary | 5 | **won** | 16 | 10.3 / – / – | – | 54:20 / – / – | 1021, 1227, 788, 857 |  |  |
| Easy | ordinary | 6 | **won** | 16.3 | 10.3 / – / – | – | 49:21 / – / – | 227, 246, 724, 490 |  |  |
| Easy | good | 1 | **won** | 12.4 | 8 / – / – | – | 55:9 / – / – | – |  |  |
| Easy | good | 2 | **won** | 15.6 | 7.9 / 12.5 / – | 13.7, 4 | 52:23 / – / – | 148, 332, 322, 95 |  |  |
| Easy | good | 3 | **won** | 12.3 | 8 / – / – | – | 53:8 / – / – | – |  |  |
| Easy | good | 4 | **won** | 16.1 | 7.9 / 13.1 / – | 13.7, 4 | 58:13 / – / – | 205, 450, 70, 100 |  |  |
| Easy | good | 5 | **won** | 16.5 | 7.9 / 13.1 / – | 13.5, 4 | 53:21 / – / – | 49, 326, 306, 110 |  |  |
| Easy | good | 6 | **won** | 12.4 | 7.8 / 12.2 / – | – | 57:16 / – / – | – |  |  |
| Medium | newcomer | 1 | lost | 26.1 | 15.1 / – / – | 9.3, 7 | 23:34 / 32:43 / – | 830, 710, 500, 520 |  |  |
| Medium | newcomer | 2 | lost | 26.9 | 16.1 / – / – | 9.3, 7 | 36:26 / 34:46 / – | 1559, 1210, 740, 630 |  |  |
| Medium | newcomer | 3 | lost | 29.4 | 15 / – / – | 9.3, 7 | 24:34 / 32:47 / – | 919, 590, 660, 645 |  |  |
| Medium | newcomer | 4 | lost | 29 | 15.1 / 26.6 / – | 9.3, 7 | 37:29 / 37:34 / – | 1610, 1250, 500, 625 |  |  |
| Medium | newcomer | 5 | lost | 21.5 | 15 / – / – | 9.3, 7 | 25:34 / 25:47 / – | 755, 650, 680, 525 |  |  |
| Medium | newcomer | 6 | lost | 30.9 | 15 / – / – | 9.3, 7 | 34:26 / 31:35 / 12:54 | 770, 920, 610, 575 |  |  |
| Medium | ordinary | 1 | open | 60 | 10.4 / 17.4 / 25 | 9.3, 7 | 51:30 / 44:32 / 36:49 | 282, 490, 372, 154 |  | people 41:33, soldiers 4:0, buildings 17:11 |
| Medium | ordinary | 2 | **won** | 36 | 10.3 / 17.2 / – | 9.3, 7 | 49:31 / 59:37 / 49:26 | 549, 165, 410, 325 |  |  |
| Medium | ordinary | 3 | lost | 33.7 | 10.3 / 16.9 / 25.2 | 9.3, 7 | 54:30 / 45:30 / 22:50 | 563, 526, 494, 64 |  |  |
| Medium | ordinary | 4 | lost | 37.4 | 10.3 / 16.8 / – | 9.3, 7 | 54:28 / 37:27 / 41:40 | 508, 512, 278, 123 |  |  |
| Medium | ordinary | 5 | lost | 30.2 | 10.5 / 18.3 / – | 9.3, 7 | 53:29 / 48:31 / 3:70 | 374, 448, 348, 256 |  |  |
| Medium | ordinary | 6 | **won** | 57.7 | 10.4 / 17 / – | 9.3, 7 | 51:29 / 60:33 / 53:43 | 612, 622, 492, 353 |  |  |
| Medium | good | 1 | **won** | 23.4 | 8.1 / 13.1 / 19.4 | 9.3, 7 | 62:33 / 100:38 / – | 105, 450, 240, 205 |  |  |
| Medium | good | 2 | **won** | 26.5 | 8.5 / 13.2 / 19.5 | 9.3, 7 | 58:25 / 80:29 / – | 55, 265, 110, 265 |  |  |
| Medium | good | 3 | **won** | 23.6 | 8.2 / 13 / 19.4 | 9.3, 7 | 59:32 / 90:35 / – | 55, 231, 202, 0 |  |  |
| Medium | good | 4 | **won** | 20.6 | 8.4 / 13.2 / 19.8 | 9.4, 5 | 57:30 / 91:4 / – | 92, 213, 96, 205 |  |  |
| Medium | good | 5 | **won** | 23.5 | 8.2 / 13.2 / 20.1 | 9.3, 7 | 56:32 / 102:25 / – | 25, 182, 94, 275 |  |  |
| Medium | good | 6 | **won** | 23.2 | 8.2 / 12.9 / 19.4 | 9.3, 7 | 59:28 / 96:33 / – | 85, 166, 102, 150 |  |  |
| Hard | newcomer | 1 | lost | 8.8 | – / – / – | 7.2, 20 | – / – / – | – | 8.8 |  |
| Hard | newcomer | 2 | lost | 9.7 | – / – / – | 7.2, 20 | – / – / – | – | 9.1 |  |
| Hard | newcomer | 3 | lost | 9 | – / – / – | 7.4, 20 | – / – / – | – | 9 |  |
| Hard | newcomer | 4 | lost | 12.4 | – / – / – | 7.2, 20 | 17:55 / – / – | – | 11.8 |  |
| Hard | newcomer | 5 | lost | 9.1 | – / – / – | 7.3, 20 | – / – / – | – | 9.1 |  |
| Hard | newcomer | 6 | lost | 9.8 | – / – / – | 7.3, 20 | – / – / – | – | 9.8 |  |
| Hard | ordinary | 1 | lost | 23.4 | 10.7 / – / – | 7.2, 20 | 36:53 / 8:65 / – | 570, 475, 40, 395 |  |  |
| Hard | ordinary | 2 | lost | 10 | – / – / – | 7.2, 20 | – / – / – | – | 9.6 |  |
| Hard | ordinary | 3 | lost | 25 | 11.1 / 19.5 / – | 7.3, 20 | 36:41 / 51:80 / – | 371, 470, 350, 40 |  |  |
| Hard | ordinary | 4 | lost | 27.4 | 10.3 / 16.4 / – | 7.2, 20 | 51:48 / 57:79 / – | 580, 610, 320, 465 |  |  |
| Hard | ordinary | 5 | lost | 24.5 | 10.6 / 17.8 / – | 7.5, 20 | 43:48 / 55:77 / – | 235, 280, 330, 100 |  |  |
| Hard | ordinary | 6 | lost | 24.1 | 10.7 / 17.4 / – | 7.2, 20 | 52:46 / 47:78 / – | 322, 515, 400, 95 |  |  |
| Hard | good | 1 | **won** | 29.2 | 8.2 / 13.7 / 19.4 | 7.2, 20 | 55:51 / 96:74 / – | 60, 255, 290, 55 |  |  |
| Hard | good | 2 | lost | 25.1 | 8.4 / 19.8 / – | 7.2, 20 | 30:50 / 47:82 / – | 25, 325, 80, 275 |  |  |
| Hard | good | 3 | **won** | 24.5 | 8.5 / 14 / 19.7 | 7.2, 20 | 53:45 / 98:79 / – | 117, 237, 108, 52 |  |  |
| Hard | good | 4 | lost | 19.1 | 8.4 / – / – | 7.2, 20 | 15:50 / – / – | 24, 320, 90, 400 |  |  |
| Hard | good | 5 | lost | 32.3 | 8.1 / 15.5 / – | 7.4, 20 | 47:51 / 79:74 / 15:65 | 230, 107, 104, 50 |  |  |
| Hard | good | 6 | **won** | 28.3 | 8.4 / 13.4 / 20.1 | 7.2, 20 | 51:48 / 80:66 / – | 65, 227, 134, 85 |  |  |

### Kaveri

| | newcomer | ordinary | good |
|---|---|---|---|
| Easy | 6 won, 0 lost, 0 open | 6 won, 0 lost, 0 open | 6 won, 0 lost, 0 open |
| Medium | 0 won, 6 lost, 0 open | 1 won, 2 lost, 3 open | 6 won, 0 lost, 0 open |
| Hard | 0 won, 6 lost, 0 open | 0 won, 6 lost, 0 open | 5 won, 0 lost, 1 open |

Every match. Ages: minute of Nagar, third, fourth age. March: the rival's first march, minute and men. People: villagers and soldiers, you : rival. Goods at 15: food, wood, stone, gold unused.

| Level | Player | Seed | Result | Min | Ages | March | People 10 / 20 / 30 | Goods at 15 | Wiped < 15 | At the stop (people, soldiers, buildings, you : rival) |
|---|---|---|---|---|---|---|---|---|---|---|
| Easy | newcomer | 1 | **won** | 38.1 | 15.1 / 27.6 / – | 13.5, 4 | 35:21 / 41:26 / 48:24 | 2073, 1400, 860, 1025 |  |  |
| Easy | newcomer | 2 | **won** | 39.2 | 15 / 26.3 / – | 13.5, 4 | 37:21 / 23:27 / 46:26 | 2270, 1490, 780, 920 |  |  |
| Easy | newcomer | 3 | **won** | 38.7 | 15.1 / 26.5 / – | 13.5, 4 | 39:20 / 38:22 / 28:21 | 1970, 1310, 820, 1000 |  |  |
| Easy | newcomer | 4 | **won** | 37.5 | 15 / 26.4 / – | 13.5, 4 | 39:21 / 30:29 / 34:18 | 2190, 1040, 530, 770 |  |  |
| Easy | newcomer | 5 | **won** | 31.5 | 15 / 26.3 / – | 13.5, 4 | 37:20 / 28:27 / 50:20 | 2460, 1370, 770, 870 |  |  |
| Easy | newcomer | 6 | **won** | 55.9 | 18.1 / 26.3 / – | 13.5, 4 | 18:22 / 21:30 / 35:29 | 2600, 1690, 830, 1280 |  |  |
| Easy | ordinary | 1 | **won** | 21.3 | 10.6 / 16.4 / – | 13.5, 4 | 48:21 / 50:1 / – | 509, 623, 828, 833 |  |  |
| Easy | ordinary | 2 | **won** | 18 | 10.3 / 17 / – | 13.5, 4 | 51:22 / – / – | 674, 759, 878, 703 |  |  |
| Easy | ordinary | 3 | **won** | 23.1 | 10.3 / 18.5 / – | 13.5, 4 | 54:20 / 63:20 / – | 325, 535, 798, 378 |  |  |
| Easy | ordinary | 4 | **won** | 17.2 | 10.5 / 16.6 / – | 13.5, 4 | 52:22 / – / – | 437, 636, 590, 510 |  |  |
| Easy | ordinary | 5 | **won** | 29.5 | 10.3 / 17.6 / – | 13.5, 4 | 54:22 / 46:13 / – | 639, 1089, 860, 643 |  |  |
| Easy | ordinary | 6 | **won** | 16.6 | 10.4 / – / – | – | 53:22 / – / – | 303, 695, 728, 407 |  |  |
| Easy | good | 1 | **won** | 15.3 | 11.1 / 12.5 / – | – | 54:12 / – / – | 140, 281, 40, 330 |  |  |
| Easy | good | 2 | **won** | 19.2 | 7.8 / 13 / 19.1 | 13.5, 4 | 59:18 / – / – | 77, 248, 200, 39 |  |  |
| Easy | good | 3 | **won** | 16 | 7.9 / 13.1 / – | – | 53:15 / – / – | 10, 156, 278, 36 |  |  |
| Easy | good | 4 | **won** | 14 | 10.5 / 13.2 / – | – | 60:9 / – / – | – |  |  |
| Easy | good | 5 | **won** | 14.1 | 7.9 / 12.6 / – | – | 58:14 / – / – | – |  |  |
| Easy | good | 6 | **won** | 12.2 | 8 / – / – | – | 58:9 / – / – | – |  |  |
| Medium | newcomer | 1 | lost | 30.2 | 15 / 28.9 / – | 9.3, 7 | 34:33 / 32:38 / 2:65 | 779, 840, 570, 640 |  |  |
| Medium | newcomer | 2 | lost | 27.9 | 15 / – / – | 9.3, 7 | 26:34 / 35:33 / – | 580, 640, 540, 515 |  |  |
| Medium | newcomer | 3 | lost | 28.3 | 15 / 27 / – | 9.3, 7 | 33:33 / 30:33 / – | 1230, 980, 650, 625 |  |  |
| Medium | newcomer | 4 | lost | 27.8 | 15 / – / – | 9.3, 7 | 38:33 / 36:39 / – | 1139, 650, 440, 520 |  |  |
| Medium | newcomer | 5 | lost | 29.2 | 15 / – / – | 9.3, 7 | 39:32 / 35:38 / – | 860, 820, 660, 810 |  |  |
| Medium | newcomer | 6 | lost | 28.7 | 18 / 26.3 / – | 9.3, 7 | 17:35 / 26:41 / – | 1600, 1050, 610, 695 |  |  |
| Medium | ordinary | 1 | lost | 48.4 | 10.3 / 17.5 / 24.9 | 9.3, 7 | 53:32 / 56:17 / 48:52 | 151, 286, 408, 92 |  |  |
| Medium | ordinary | 2 | open | 60 | 10.3 / 17.4 / 24.9 | 9.3, 7 | 51:30 / 40:29 / 56:50 | 315, 376, 272, 31 |  | people 42:48, soldiers 5:15, buildings 17:25 |
| Medium | ordinary | 3 | open | 60 | 10.3 / 17.4 / 26.1 | 9.3, 7 | 48:32 / 54:21 / 53:44 | 192, 386, 448, 216 |  | people 54:52, soldiers 17:19, buildings 12:19 |
| Medium | ordinary | 4 | open | 60 | 10.4 / 17.4 / 25 | 9.3, 7 | 52:32 / 58:8 / 64:48 | 185, 448, 216, 102 |  | people 44:47, soldiers 7:14, buildings 17:21 |
| Medium | ordinary | 5 | **won** | 27.1 | 10.3 / 17.5 / 24.9 | 9.3, 7 | 53:28 / 60:13 / – | 359, 102, 328, 450 |  |  |
| Medium | ordinary | 6 | lost | 36 | 10.5 / 17.3 / 25.5 | 9.3, 7 | 50:36 / 56:26 / 48:40 | 251, 194, 492, 187 |  |  |
| Medium | good | 1 | **won** | 23.1 | 8 / 13.5 / 19.6 | 9.3, 7 | 55:29 / 102:34 / – | 99, 180, 46, 199 |  |  |
| Medium | good | 2 | **won** | 22.1 | 8.3 / 13 / 19.5 | 9.3, 7 | 60:31 / 107:38 / – | 95, 156, 231, 104 |  |  |
| Medium | good | 3 | **won** | 23.2 | 8.3 / 13 / 19.3 | 9.3, 7 | 54:36 / 94:32 / – | 110, 190, 130, 35 |  |  |
| Medium | good | 4 | **won** | 20 | 8.4 / 12.8 / – | 9.3, 7 | 54:39 / – / – | 15, 70, 230, 45 |  |  |
| Medium | good | 5 | **won** | 23.3 | 8.2 / 13 / 19.3 | 9.3, 7 | 56:34 / 96:35 / – | 156, 277, 202, 285 |  |  |
| Medium | good | 6 | **won** | 22.9 | 8.3 / 13.1 / 19.4 | 9.3, 7 | 57:29 / 98:39 / – | 95, 256, 242, 120 |  |  |
| Hard | newcomer | 1 | lost | 11.8 | – / – / – | 7.2, 20 | 1:55 / – / – | – | 9.8 |  |
| Hard | newcomer | 2 | lost | 12.3 | – / – / – | 7.2, 20 | 7:48 / – / – | – | 9.2 |  |
| Hard | newcomer | 3 | lost | 11.7 | – / – / – | 7.2, 20 | 5:55 / – / – | – | 11.7 |  |
| Hard | newcomer | 4 | lost | 24.2 | 15.2 / – / – | 7.2, 20 | 29:49 / 33:70 / – | 522, 290, 310, 95 |  |  |
| Hard | newcomer | 5 | lost | 13.2 | – / – / – | 7.2, 20 | 7:51 / – / – | – | 13.2 |  |
| Hard | newcomer | 6 | lost | 8.3 | – / – / – | 7.2, 20 | – / – / – | – | 8.3 |  |
| Hard | ordinary | 1 | lost | 25.1 | 10.3 / 17 / – | 7.2, 20 | 51:49 / 61:71 / – | 365, 370, 260, 120 |  |  |
| Hard | ordinary | 2 | lost | 24.8 | 10.3 / – / – | 7.2, 20 | 44:44 / 23:69 / – | 325, 360, 270, 140 |  |  |
| Hard | ordinary | 3 | lost | 25 | 10.9 / 17.1 / – | 7.2, 20 | 47:48 / 50:79 / – | 395, 370, 280, 65 |  |  |
| Hard | ordinary | 4 | lost | 24.6 | 10.8 / 17.1 / – | 7.3, 20 | 39:46 / 37:61 / – | 560, 475, 270, 55 |  |  |
| Hard | ordinary | 5 | lost | 25.8 | 10.3 / 17.7 / – | 7.2, 20 | 52:53 / 47:58 / – | 20, 255, 280, 145 |  |  |
| Hard | ordinary | 6 | lost | 13.7 | – / – / – | 7.2, 20 | 5:46 / – / – | – | 13.7 |  |
| Hard | good | 1 | **won** | 26 | 8.3 / 14.4 / 19.9 | 7.4, 20 | 44:43 / 81:65 / – | 82, 37, 34, 11 |  |  |
| Hard | good | 2 | **won** | 24.6 | 8.3 / 13.3 / 19.6 | 7.3, 20 | 54:49 / 84:68 / – | 10, 133, 109, 0 |  |  |
| Hard | good | 3 | **won** | 46.2 | 8.3 / 15 / 20.7 | 7.5, 20 | 37:51 / 84:73 / 76:56 | 320, 120, 150, 145 |  |  |
| Hard | good | 4 | open | 60 | 8.2 / 15.1 / 21.4 | 7.2, 20 | 47:45 / 67:56 / 73:63 | 330, 60, 60, 25 |  | people 79:59, soldiers 19:10, buildings 21:17 |
| Hard | good | 5 | **won** | 27.5 | 8.4 / 14 / 20.1 | 7.4, 20 | 43:46 / 73:62 / – | 118, 32, 8, 40 |  |  |
| Hard | good | 6 | **won** | 27 | 8.4 / 13.1 / 20.2 | 7.5, 20 | 54:51 / 92:66 / – | 70, 150, 70, 120 |  |  |

### Punjab

| | newcomer | ordinary | good |
|---|---|---|---|
| Easy | 3 won, 0 lost, 3 open | 6 won, 0 lost, 0 open | 6 won, 0 lost, 0 open |
| Medium | 0 won, 6 lost, 0 open | 2 won, 3 lost, 1 open | 6 won, 0 lost, 0 open |
| Hard | 0 won, 6 lost, 0 open | 0 won, 6 lost, 0 open | 2 won, 4 lost, 0 open |

Every match. Ages: minute of Nagar, third, fourth age. March: the rival's first march, minute and men. People: villagers and soldiers, you : rival. Goods at 15: food, wood, stone, gold unused.

| Level | Player | Seed | Result | Min | Ages | March | People 10 / 20 / 30 | Goods at 15 | Wiped < 15 | At the stop (people, soldiers, buildings, you : rival) |
|---|---|---|---|---|---|---|---|---|---|---|
| Easy | newcomer | 1 | open | 60 | 15.1 / 26.3 / – | 13.5, 4 | 39:22 / 17:26 / 44:26 | 2010, 990, 1050, 930 |  | people 51:9, soldiers 28:4, buildings 14:11 **far ahead** |
| Easy | newcomer | 2 | **won** | 43.4 | 15 / 26.3 / – | 13.5, 4 | 39:23 / 38:30 / 37:27 | 2330, 1220, 700, 840 |  |  |
| Easy | newcomer | 3 | open | 60 | 17.2 / 26.8 / – | 13.5, 4 | 37:21 / 21:24 / 51:29 | 2720, 1400, 730, 1005 |  | people 52:1, soldiers 29:0, buildings 13:4 **far ahead** |
| Easy | newcomer | 4 | **won** | 50.4 | 15 / 26.3 / – | 13.5, 4 | 38:21 / 26:28 / 26:24 | 2070, 1530, 740, 925 |  |  |
| Easy | newcomer | 5 | open | 60 | 15.3 / 26.3 / – | 13.5, 4 | 39:22 / 33:23 / 29:27 | 2266, 1170, 730, 780 |  | people 34:25, soldiers 11:11, buildings 13:19 |
| Easy | newcomer | 6 | **won** | 52.6 | 15.1 / 26.3 / – | 13.5, 4 | 31:21 / 21:29 / 24:29 | 1670, 1360, 890, 1005 |  |  |
| Easy | ordinary | 1 | **won** | 17.6 | 10.5 / – / – | 13.5, 4 | 53:21 / – / – | 51, 524, 770, 386 |  |  |
| Easy | ordinary | 2 | **won** | 39.2 | 10.3 / 16.5 / 26.5 | 13.5, 4 | 51:21 / 43:21 / 61:24 | 485, 697, 850, 620 |  |  |
| Easy | ordinary | 3 | **won** | 35.9 | 10.3 / 17.8 / 26.3 | 13.5, 4 | 53:22 / 55:25 / 52:13 | 1111, 1021, 824, 963 |  |  |
| Easy | ordinary | 4 | **won** | 29.9 | 10.3 / 18 / – | 13.5, 4 | 52:20 / 39:4 / – | 388, 1071, 752, 650 |  |  |
| Easy | ordinary | 5 | **won** | 39.4 | 10.3 / 16.7 / 26 | 13.5, 4 | 51:22 / 55:28 / 56:23 | 560, 751, 704, 638 |  |  |
| Easy | ordinary | 6 | **won** | 34.3 | 12.8 / 17.4 / – | 13.5, 4 | 35:23 / 59:23 / 54:19 | 1556, 1550, 680, 1120 |  |  |
| Easy | good | 1 | **won** | 13.8 | 7.9 / 13.2 / – | – | 54:11 / – / – | – |  |  |
| Easy | good | 2 | **won** | 20.5 | 10.5 / 12.8 / 19.1 | 13.5, 4 | 53:23 / 104:6 / – | 60, 189, 280, 62 |  |  |
| Easy | good | 3 | **won** | 11.7 | 10.6 / – / – | – | 58:13 / – / – | – |  |  |
| Easy | good | 4 | **won** | 21.3 | 7.9 / 12.6 / 19.3 | 13.5, 4 | 55:25 / 100:5 / – | 138, 198, 216, 19 |  |  |
| Easy | good | 5 | **won** | 17.1 | 10.5 / 12.3 / – | 13.5, 4 | 57:17 / – / – | 71, 293, 292, 98 |  |  |
| Easy | good | 6 | **won** | 16.9 | 7.9 / 12.8 / – | – | 55:20 / – / – | 120, 240, 284, 204 |  |  |
| Medium | newcomer | 1 | lost | 29.5 | 15.2 / – / – | 9.3, 7 | 34:33 / 39:39 / – | 1070, 640, 750, 570 |  |  |
| Medium | newcomer | 2 | lost | 27.5 | 15 / – / – | 9.3, 7 | 29:34 / 34:38 / – | 760, 750, 490, 595 |  |  |
| Medium | newcomer | 3 | lost | 26.9 | 15 / – / – | 9.3, 7 | 36:34 / 36:36 / – | 1150, 830, 470, 530 |  |  |
| Medium | newcomer | 4 | lost | 28.5 | 15.6 / – / – | 9.3, 7 | 30:34 / 35:42 / – | 774, 750, 630, 590 |  |  |
| Medium | newcomer | 5 | lost | 30.5 | 15 / 28.4 / – | 9.3, 7 | 39:35 / 31:43 / 17:65 | 1120, 1050, 670, 930 |  |  |
| Medium | newcomer | 6 | lost | 27.8 | 15.1 / – / – | 9.3, 7 | 37:36 / 27:41 / – | 939, 810, 540, 560 |  |  |
| Medium | ordinary | 1 | lost | 35.9 | 10.3 / 17.2 / – | 9.3, 7 | 53:32 / 50:31 / 45:46 | 337, 406, 472, 61 |  |  |
| Medium | ordinary | 2 | **won** | 27.2 | 10.3 / 18.1 / 25.2 | 9.3, 7 | 54:35 / 50:7 / – | 127, 250, 344, 131 |  |  |
| Medium | ordinary | 3 | **won** | 35.3 | 10.3 / 18.4 / – | 9.3, 7 | 52:36 / 46:20 / 67:32 | 341, 418, 722, 339 |  |  |
| Medium | ordinary | 4 | lost | 52.1 | 10.3 / 17.1 / – | 9.3, 7 | 52:35 / 56:21 / 44:42 | 430, 454, 382, 39 |  |  |
| Medium | ordinary | 5 | lost | 28.5 | 10.3 / 17.6 / – | 9.3, 7 | 54:35 / 56:37 / – | 65, 206, 246, 109 |  |  |
| Medium | ordinary | 6 | open | 60 | 10.4 / 17.8 / 25 | 9.3, 7 | 51:35 / 44:30 / 56:52 | 358, 510, 350, 125 |  | people 3:62, soldiers 0:29, buildings 6:22 |
| Medium | good | 1 | **won** | 24.5 | 8.4 / 13 / 19.3 | 9.3, 7 | 57:33 / 95:35 / – | 87, 309, 88, 225 |  |  |
| Medium | good | 2 | **won** | 25.3 | 8.4 / 12.7 / 19.7 | 9.3, 7 | 55:37 / 101:28 / – | 206, 250, 190, 50 |  |  |
| Medium | good | 3 | **won** | 24.1 | 8.3 / 12.9 / 19.4 | 9.3, 7 | 58:34 / 86:40 / – | 130, 182, 205, 195 |  |  |
| Medium | good | 4 | **won** | 22.5 | 8.5 / 12.7 / 19.3 | 9.3, 7 | 56:33 / 106:41 / – | 50, 272, 274, 95 |  |  |
| Medium | good | 5 | **won** | 23.4 | 8.4 / 13.6 / 19.9 | 9.3, 7 | 59:29 / 102:39 / – | 20, 216, 92, 195 |  |  |
| Medium | good | 6 | **won** | 23.4 | 8.2 / 13.2 / 19.7 | 9.3, 7 | 52:25 / 100:35 / – | 170, 385, 81, 128 |  |  |
| Hard | newcomer | 1 | lost | 12 | – / – / – | 7.2, 20 | 7:52 / – / – | – | 12 |  |
| Hard | newcomer | 2 | lost | 10.1 | – / – / – | 7.2, 20 | 1:61 / – / – | – | 9.6 |  |
| Hard | newcomer | 3 | lost | 11.9 | – / – / – | 7.4, 20 | 2:57 / – / – | – | 11.9 |  |
| Hard | newcomer | 4 | lost | 9.6 | – / – / – | 7.2, 20 | – / – / – | – | 9.4 |  |
| Hard | newcomer | 5 | lost | 12 | – / – / – | 7.2, 21 | 8:56 / – / – | – | 9 |  |
| Hard | newcomer | 6 | lost | 17.8 | – / – / – | 7.2, 20 | 24:53 / – / – | 18, 330, 450, 270 |  |  |
| Hard | ordinary | 1 | lost | 26.2 | 10.6 / 17.9 / – | 7.3, 20 | 46:45 / 54:75 / – | 176, 514, 212, 116 |  |  |
| Hard | ordinary | 2 | lost | 25 | 10.7 / 17.3 / – | 7.2, 20 | 48:47 / 45:73 / – | 270, 390, 350, 180 |  |  |
| Hard | ordinary | 3 | lost | 26.8 | 10.3 / 16.4 / – | 7.2, 20 | 49:53 / 50:74 / – | 757, 765, 570, 420 |  |  |
| Hard | ordinary | 4 | lost | 22.6 | 10.3 / 16.9 / – | 7.2, 20 | 47:48 / 50:77 / – | 415, 466, 296, 101 |  |  |
| Hard | ordinary | 5 | lost | 26.7 | 10.3 / 17.5 / – | 7.2, 20 | 51:48 / 57:62 / – | 183, 466, 212, 150 |  |  |
| Hard | ordinary | 6 | lost | 30.4 | 10.4 / 17.4 / 25 | 7.2, 20 | 45:49 / 49:70 / 6:77 | 285, 360, 370, 80 |  |  |
| Hard | good | 1 | lost | 25 | 8.2 / 20.7 / – | 7.2, 20 | 32:54 / 46:71 / – | 145, 20, 160, 280 |  |  |
| Hard | good | 2 | lost | 12 | 8.3 / – / – | 7.2, 20 | 5:54 / – / – | – | 12 |  |
| Hard | good | 3 | **won** | 25.1 | 8.3 / 13.2 / 20.7 | 7.4, 20 | 51:44 / 86:77 / – | 34, 235, 146, 70 |  |  |
| Hard | good | 4 | lost | 17.7 | 8.3 / – / – | 7.2, 20 | 12:48 / – / – | 0, 220, 60, 320 |  |  |
| Hard | good | 5 | **won** | 45.4 | 8.4 / 14.1 / 19.6 | 7.2, 20 | 40:49 / 91:82 / 82:56 | 200, 145, 30, 45 |  |  |
| Hard | good | 6 | lost | 35.4 | 8.2 / 16 / – | 7.2, 20 | 22:51 / 64:81 / 66:72 | 105, 40, 50, 140 |  |  |

### Narmada

| | newcomer | ordinary | good |
|---|---|---|---|
| Easy | 6 won, 0 lost, 0 open | 6 won, 0 lost, 0 open | 6 won, 0 lost, 0 open |
| Medium | 0 won, 6 lost, 0 open | 1 won, 4 lost, 1 open | 5 won, 1 lost, 0 open |
| Hard | 0 won, 6 lost, 0 open | 0 won, 6 lost, 0 open | 4 won, 2 lost, 0 open |

Every match. Ages: minute of Nagar, third, fourth age. March: the rival's first march, minute and men. People: villagers and soldiers, you : rival. Goods at 15: food, wood, stone, gold unused.

| Level | Player | Seed | Result | Min | Ages | March | People 10 / 20 / 30 | Goods at 15 | Wiped < 15 | At the stop (people, soldiers, buildings, you : rival) |
|---|---|---|---|---|---|---|---|---|---|---|
| Easy | newcomer | 1 | **won** | 42 | 15 / 27.9 / – | 13.5, 4 | 39:21 / 18:24 / 38:32 | 1770, 1300, 940, 1030 |  |  |
| Easy | newcomer | 2 | **won** | 32.3 | 15.5 / 26.4 / – | 13.5, 4 | 39:23 / 27:25 / 45:2 | 1823, 1450, 800, 960 |  |  |
| Easy | newcomer | 3 | **won** | 33.8 | 15.2 / 26.3 / – | 13.5, 4 | 35:22 / 23:25 / 45:16 | 1900, 1360, 820, 955 |  |  |
| Easy | newcomer | 4 | **won** | 31.4 | 15.3 / 26.4 / – | 13.5, 4 | 38:23 / 35:28 / 49:8 | 2470, 1300, 750, 940 |  |  |
| Easy | newcomer | 5 | **won** | 27.2 | 15 / – / – | 13.5, 4 | 35:21 / 37:24 / – | 1110, 1110, 1090, 920 |  |  |
| Easy | newcomer | 6 | **won** | 36.4 | 15.6 / 26.3 / – | 13.5, 4 | 39:22 / 22:29 / 46:27 | 1405, 1450, 840, 920 |  |  |
| Easy | ordinary | 1 | **won** | 27.9 | 10.3 / 18.8 / 26 | 13.6, 4 | 54:23 / 43:23 / – | 1068, 1235, 764, 905 |  |  |
| Easy | ordinary | 2 | **won** | 20.3 | 10.8 / 16.8 / – | 15.3, 4 | 54:20 / 62:0 / – | 270, 559, 746, 517 |  |  |
| Easy | ordinary | 3 | **won** | 17.4 | 10.5 / – / – | 13.5, 4 | 53:22 / – / – | 674, 1013, 630, 535 |  |  |
| Easy | ordinary | 4 | **won** | 27.4 | 10.6 / 18.4 / – | 13.5, 4 | 52:23 / 49:28 / – | 1806, 1830, 710, 1095 |  |  |
| Easy | ordinary | 5 | **won** | 15.8 | 10.3 / – / – | 13.5, 4 | 52:21 / – / – | 411, 748, 706, 512 |  |  |
| Easy | ordinary | 6 | **won** | 29.5 | 14.7 / 16.3 / 26.4 | 13.5, 4 | 52:22 / 52:30 / – | 1374, 1460, 580, 965 |  |  |
| Easy | good | 1 | **won** | 11.7 | 10.7 / – / – | – | 56:6 / – / – | – |  |  |
| Easy | good | 2 | **won** | 13.6 | 7.9 / 12.3 / – | – | 55:15 / – / – | – |  |  |
| Easy | good | 3 | **won** | 22.4 | 7.9 / 12.6 / 19.3 | 13.5, 4 | 55:27 / 110:26 / – | 131, 145, 190, 64 |  |  |
| Easy | good | 4 | **won** | 15.2 | 9.8 / 12 / – | 13.5, 4 | 60:22 / – / – | 138, 177, 268, 12 |  |  |
| Easy | good | 5 | **won** | 11.4 | 7.8 / – / – | – | 61:14 / – / – | – |  |  |
| Easy | good | 6 | **won** | 13 | 8 / 12.4 / – | – | 60:20 / – / – | – |  |  |
| Medium | newcomer | 1 | lost | 21.2 | – / – / – | 9.3, 7 | 37:28 / 17:43 / – | 1390, 1490, 450, 610 |  |  |
| Medium | newcomer | 2 | lost | 30.1 | 15.1 / – / – | 9.3, 7 | 32:29 / 37:33 / 1:67 | 670, 1110, 550, 620 |  |  |
| Medium | newcomer | 3 | lost | 32 | 15.3 / 27.2 / – | 9.3, 7 | 24:32 / 31:31 / 26:52 | 1150, 810, 650, 630 |  |  |
| Medium | newcomer | 4 | lost | 31.3 | 15.3 / 26.5 / – | 9.3, 7 | 30:31 / 36:24 / 22:57 | 1030, 1030, 610, 530 |  |  |
| Medium | newcomer | 5 | lost | 28.4 | 15.1 / – / – | 9.3, 7 | 38:28 / 23:40 / – | 1180, 1220, 550, 655 |  |  |
| Medium | newcomer | 6 | lost | 27.3 | 15 / – / – | 9.3, 7 | 37:28 / 32:30 / – | 1160, 940, 610, 775 |  |  |
| Medium | ordinary | 1 | lost | 25 | – / – / – | 9.3, 7 | 49:29 / 21:39 / – | 2240, 1260, 490, 800 |  |  |
| Medium | ordinary | 2 | lost | 30 | 10.6 / 17.7 / 24.9 | 9.3, 7 | 50:27 / 42:23 / – | 35, 350, 310, 95 |  |  |
| Medium | ordinary | 3 | open | 60 | 10.6 / 17.5 / 24.9 | 9.3, 7 | 41:29 / 53:28 / 40:45 | 145, 224, 614, 260 |  | people 67:32, soldiers 30:2, buildings 15:18 **far ahead** |
| Medium | ordinary | 4 | **won** | 34.3 | 11.4 / 16.7 / – | 9.3, 7 | 54:28 / 51:32 / 65:26 | 382, 560, 252, 171 |  |  |
| Medium | ordinary | 5 | lost | 30 | 10.4 / 17.1 / 26.1 | 9.3, 7 | 53:29 / 60:39 / 1:68 | 221, 610, 216, 106 |  |  |
| Medium | ordinary | 6 | lost | 31.6 | 10.3 / 17.5 / 25.5 | 9.3, 7 | 54:31 / 55:28 / 18:57 | 169, 94, 234, 196 |  |  |
| Medium | good | 1 | lost | 23.1 | 8.2 / – / – | 9.3, 7 | 56:30 / 38:38 / – | 3105, 950, 90, 770 |  |  |
| Medium | good | 2 | **won** | 22.4 | 8.1 / 12.8 / 19.3 | 9.3, 7 | 61:27 / 98:34 / – | 107, 251, 204, 129 |  |  |
| Medium | good | 3 | **won** | 19.7 | 8 / 13.1 / 19.4 | 9.3, 7 | 57:33 / – / – | 3, 202, 138, 148 |  |  |
| Medium | good | 4 | **won** | 22.1 | 8.2 / 13 / 20.1 | 9.3, 7 | 59:29 / 105:34 / – | 325, 66, 236, 240 |  |  |
| Medium | good | 5 | **won** | 22.5 | 8.6 / 13 / 19.4 | 9.3, 7 | 55:29 / 106:37 / – | 140, 227, 164, 120 |  |  |
| Medium | good | 6 | **won** | 23.3 | 8.4 / 13.2 / 19.7 | 9.3, 7 | 59:29 / 97:36 / – | 131, 215, 170, 65 |  |  |
| Hard | newcomer | 1 | lost | 15.8 | – / – / – | 7.2, 20 | 30:53 / – / – | 820, 960, 390, 490 |  |  |
| Hard | newcomer | 2 | lost | 13.3 | – / – / – | 7.7, 20 | 18:50 / – / – | – | 13.3 |  |
| Hard | newcomer | 3 | lost | 9.1 | – / – / – | 7.2, 20 | – / – / – | – | 8.7 |  |
| Hard | newcomer | 4 | lost | 11.1 | – / – / – | 7.3, 20 | 1:57 / – / – | – | 11.1 |  |
| Hard | newcomer | 5 | lost | 19.2 | – / – / – | 7.3, 20 | 32:48 / – / – | 40, 510, 490, 480 |  |  |
| Hard | newcomer | 6 | lost | 9.3 | – / – / – | 7.3, 20 | – / – / – | – | 9.3 |  |
| Hard | ordinary | 1 | lost | 22.9 | 10.4 / – / – | 7.2, 20 | 44:56 / 1:73 / – | 1410, 1020, 430, 570 |  |  |
| Hard | ordinary | 2 | lost | 24.4 | 10.7 / 17.9 / – | 7.8, 20 | 42:43 / 38:79 / – | 62, 110, 150, 225 |  |  |
| Hard | ordinary | 3 | lost | 13.3 | – / – / – | 7.2, 20 | 8:47 / – / – | – | 12.3 |  |
| Hard | ordinary | 4 | lost | 28.5 | 10.8 / 17.2 / 25 | 7.2, 20 | 44:50 / 46:53 / – | 275, 385, 220, 210 |  |  |
| Hard | ordinary | 5 | lost | 29 | 11.3 / 16.8 / – | 7.3, 20 | 52:47 / 53:62 / – | 425, 505, 250, 70 |  |  |
| Hard | ordinary | 6 | lost | 24.3 | 10.8 / 17.4 / – | 7.2, 20 | 49:45 / 62:70 / – | 210, 340, 262, 253 |  |  |
| Hard | good | 1 | lost | 23.3 | 8.2 / 20.4 / – | 7.4, 20 | 57:45 / 50:82 / – | 1455, 920, 70, 680 |  |  |
| Hard | good | 2 | **won** | 24.5 | 8.1 / 13.5 / 19.6 | 7.9, 20 | 53:39 / 84:71 / – | 65, 176, 222, 30 |  |  |
| Hard | good | 3 | lost | 37.1 | 8 / 15.3 / 20.8 | 7.2, 20 | 56:45 / 77:66 / 65:68 | 250, 34, 78, 190 |  |  |
| Hard | good | 4 | **won** | 25.4 | 8.1 / 13.4 / 20.5 | 7.2, 20 | 58:48 / 94:75 / – | 83, 130, 142, 30 |  |  |
| Hard | good | 5 | **won** | 42.1 | 8.5 / 16.1 / 20.3 | 7.3, 20 | 48:49 / 65:63 / 53:63 | 40, 55, 120, 130 |  |  |
| Hard | good | 6 | **won** | 26.1 | 8 / 13 / 19.9 | 7.5, 20 | 53:44 / 73:58 / – | 40, 190, 120, 105 |  |  |

### Godavari

| | newcomer | ordinary | good |
|---|---|---|---|
| Easy | 6 won, 0 lost, 0 open | 5 won, 0 lost, 1 open | 6 won, 0 lost, 0 open |
| Medium | 0 won, 6 lost, 0 open | 4 won, 1 lost, 1 open | 6 won, 0 lost, 0 open |
| Hard | 0 won, 6 lost, 0 open | 0 won, 6 lost, 0 open | 0 won, 4 lost, 2 open |

Every match. Ages: minute of Nagar, third, fourth age. March: the rival's first march, minute and men. People: villagers and soldiers, you : rival. Goods at 15: food, wood, stone, gold unused.

| Level | Player | Seed | Result | Min | Ages | March | People 10 / 20 / 30 | Goods at 15 | Wiped < 15 | At the stop (people, soldiers, buildings, you : rival) |
|---|---|---|---|---|---|---|---|---|---|---|
| Easy | newcomer | 1 | **won** | 39.6 | 15 / 26.9 / – | 13.5, 4 | 35:22 / 25:28 / 34:26 | 1540, 1510, 790, 1065 |  |  |
| Easy | newcomer | 2 | **won** | 31.6 | 15 / 26.3 / – | 13.5, 4 | 38:21 / 23:20 / 55:5 | 2200, 1180, 1030, 930 |  |  |
| Easy | newcomer | 3 | **won** | 33.6 | 15 / 26.3 / – | 13.5, 4 | 39:20 / 17:25 / 49:19 | 2022, 1280, 850, 880 |  |  |
| Easy | newcomer | 4 | **won** | 44.5 | 15 / 29.4 / – | 13.5, 4 | 39:22 / 37:29 / 39:28 | 1513, 1470, 890, 990 |  |  |
| Easy | newcomer | 5 | **won** | 44.7 | 15 / 26.3 / – | 13.5, 4 | 37:21 / 35:28 / 49:28 | 1850, 1300, 980, 880 |  |  |
| Easy | newcomer | 6 | **won** | 36.7 | 15.1 / 26.3 / – | 13.5, 4 | 35:22 / 22:23 / 41:26 | 2060, 1240, 890, 910 |  |  |
| Easy | ordinary | 1 | **won** | 19.3 | 10.3 / 17.2 / – | 14.5, 4 | 53:21 / – / – | 302, 538, 648, 504 |  |  |
| Easy | ordinary | 2 | **won** | 24.3 | 10.4 / 16.3 / – | 13.5, 4 | 53:22 / 69:25 / – | 1741, 1610, 740, 1245 |  |  |
| Easy | ordinary | 3 | **won** | 15 | 10.3 / – / – | – | 54:20 / – / – | – |  |  |
| Easy | ordinary | 4 | **won** | 17.1 | 10.4 / 16.5 / – | – | 54:22 / – / – | 557, 903, 870, 494 |  |  |
| Easy | ordinary | 5 | open | 60 | 10.3 / 16.5 / – | 22.1, 4 | 54:21 / 50:8 / 30:1 | 1002, 1089, 806, 864 |  | people 30:1, soldiers 0:1, buildings 17:3 |
| Easy | ordinary | 6 | **won** | 29 | 10.4 / 17.8 / 26.2 | 13.5, 4 | 48:22 / 46:26 / – | 1758, 1560, 560, 1070 |  |  |
| Easy | good | 1 | **won** | 12.2 | 8 / – / – | – | 55:8 / – / – | – |  |  |
| Easy | good | 2 | **won** | 17.3 | 10.6 / 13 / – | 13.5, 4 | 60:15 / – / – | 160, 420, 332, 240 |  |  |
| Easy | good | 3 | **won** | 14.8 | 9.5 / 12.2 / – | 13.5, 4 | 58:20 / – / – | – |  |  |
| Easy | good | 4 | **won** | 17.1 | 7.8 / 13 / – | 13.5, 4 | 58:27 / – / – | 33, 246, 88, 135 |  |  |
| Easy | good | 5 | **won** | 12 | 7.9 / – / – | – | 57:4 / – / – | – |  |  |
| Easy | good | 6 | **won** | 16.8 | 8.1 / 12.3 / – | 14, 4 | 61:14 / – / – | 78, 73, 88, 16 |  |  |
| Medium | newcomer | 1 | lost | 29.3 | 15.1 / – / – | 9.3, 7 | 35:31 / 32:29 / – | 1230, 1110, 610, 700 |  |  |
| Medium | newcomer | 2 | lost | 28.3 | 15 / – / – | 9.3, 7 | 35:33 / 30:34 / – | 1250, 1190, 700, 760 |  |  |
| Medium | newcomer | 3 | lost | 28.4 | 16.2 / – / – | 9.3, 7 | 37:32 / 38:41 / – | 1964, 1530, 870, 780 |  |  |
| Medium | newcomer | 4 | lost | 29.2 | 16.8 / – / – | 9.3, 7 | 38:29 / 37:33 / – | 1365, 1680, 720, 890 |  |  |
| Medium | newcomer | 5 | lost | 23.2 | 15.1 / – / – | 9.3, 7 | 38:31 / 24:40 / – | 800, 990, 670, 615 |  |  |
| Medium | newcomer | 6 | lost | 28.7 | 15.4 / – / – | 9.3, 7 | 29:35 / 37:21 / – | 670, 220, 530, 810 |  |  |
| Medium | ordinary | 1 | open | 60 | 10.4 / 17.8 / 25.3 | 9.3, 7 | 52:27 / 41:29 / 44:45 | 118, 525, 420, 255 |  | people 31:46, soldiers 1:13, buildings 14:24 |
| Medium | ordinary | 2 | **won** | 30.3 | 10.4 / 17.4 / 25.1 | 9.3, 7 | 53:31 / 59:27 / 81:3 | 230, 215, 540, 240 |  |  |
| Medium | ordinary | 3 | **won** | 26.6 | 10.4 / 17.2 / 25.9 | 9.3, 7 | 54:28 / 49:18 / – | 454, 414, 352, 59 |  |  |
| Medium | ordinary | 4 | **won** | 38.9 | 10.3 / 17.6 / – | 9.3, 7 | 53:29 / 47:30 / 60:38 | 131, 412, 682, 340 |  |  |
| Medium | ordinary | 5 | **won** | 18.6 | 10.6 / 16.4 / – | 9.3, 7 | 53:30 / – / – | 746, 660, 376, 222 |  |  |
| Medium | ordinary | 6 | lost | 53.7 | 10.3 / 17.2 / 25.7 | 9.3, 7 | 52:28 / 57:29 / 46:45 | 325, 440, 340, 300 |  |  |
| Medium | good | 1 | **won** | 22.1 | 8.3 / 13 / 20.2 | 9.3, 7 | 60:27 / 105:41 / – | 170, 355, 176, 110 |  |  |
| Medium | good | 2 | **won** | 22.4 | 8.2 / 13 / 19.3 | 9.3, 7 | 53:31 / 106:38 / – | 125, 206, 102, 35 |  |  |
| Medium | good | 3 | **won** | 22.3 | 8.1 / 13.2 / 19.5 | 9.3, 7 | 58:32 / 95:40 / – | 35, 251, 266, 115 |  |  |
| Medium | good | 4 | **won** | 23.4 | 8.2 / 12.9 / 19.3 | 9.3, 5 | 58:33 / 97:34 / – | 136, 71, 178, 291 |  |  |
| Medium | good | 5 | **won** | 23.1 | 8.6 / 13 / 19.6 | 9.3, 7 | 56:30 / 102:28 / – | 94, 244, 49, 153 |  |  |
| Medium | good | 6 | **won** | 22.8 | 8.2 / 12.9 / 19.4 | 9.3, 7 | 55:32 / 103:40 / – | 131, 131, 292, 75 |  |  |
| Hard | newcomer | 1 | lost | 9.5 | – / – / – | 7.2, 20 | – / – / – | – | 9.5 |  |
| Hard | newcomer | 2 | lost | 11.2 | – / – / – | 7.2, 20 | 9:52 / – / – | – | 11.2 |  |
| Hard | newcomer | 3 | lost | 11 | – / – / – | 7.2, 20 | 3:56 / – / – | – | 9.4 |  |
| Hard | newcomer | 4 | lost | 10 | – / – / – | 7.2, 20 | – / – / – | – | 9.3 |  |
| Hard | newcomer | 5 | lost | 12.7 | – / – / – | 7.2, 20 | 17:52 / – / – | – | 12.7 |  |
| Hard | newcomer | 6 | lost | 9.2 | – / – / – | 7.3, 20 | – / – / – | – | 9.2 |  |
| Hard | ordinary | 1 | lost | 25.7 | 10.4 / 17.6 / – | 7.2, 20 | 49:53 / 45:68 / – | 156, 490, 240, 115 |  |  |
| Hard | ordinary | 2 | lost | 26.1 | 10.4 / 17.5 / – | 7.2, 20 | 35:49 / 40:67 / – | 160, 50, 300, 50 |  |  |
| Hard | ordinary | 3 | lost | 22.9 | 10.4 / 17.6 / – | 7.2, 20 | 44:47 / 39:91 / – | 90, 425, 200, 310 |  |  |
| Hard | ordinary | 4 | lost | 25.4 | 10.3 / 17.1 / – | 7.4, 20 | 46:51 / 49:53 / – | 385, 522, 344, 51 |  |  |
| Hard | ordinary | 5 | lost | 24.5 | 10.4 / 17.6 / – | 7.2, 20 | 48:48 / 48:72 / – | 470, 462, 314, 41 |  |  |
| Hard | ordinary | 6 | lost | 12.5 | – / – / – | 7.2, 20 | 12:45 / – / – | – | 12.5 |  |
| Hard | good | 1 | open | 60 | 8.2 / 15.2 / 21.3 | 7.2, 20 | 28:51 / 58:67 / 53:65 | 375, 60, 100, 40 |  | people 87:14, soldiers 26:0, buildings 16:3 **far ahead** |
| Hard | good | 2 | lost | 11.8 | 8.2 / – / – | 7.2, 20 | 3:56 / – / – | – | 11.8 |  |
| Hard | good | 3 | lost | 34.2 | 8.2 / 13.6 / 20.7 | 7.2, 20 | 51:51 / 75:60 / 41:68 | 150, 142, 194, 55 |  |  |
| Hard | good | 4 | open | 60 | 8.2 / 15.4 / 20.9 | 7.2, 20 | 51:49 / 88:85 / 84:72 | 34, 10, 80, 130 |  | people 95:52, soldiers 34:3, buildings 27:16 **far ahead** |
| Hard | good | 5 | lost | 12.4 | – / – / – | 7.2, 20 | 3:58 / – / – | – | 10.6 |  |
| Hard | good | 6 | lost | 14.6 | 8.1 / – / – | 7.2, 20 | 22:55 / – / – | – | 10.9 |  |

### Odisha

| | newcomer | ordinary | good |
|---|---|---|---|
| Easy | 6 won, 0 lost, 0 open | 6 won, 0 lost, 0 open | 6 won, 0 lost, 0 open |
| Medium | 0 won, 6 lost, 0 open | 2 won, 4 lost, 0 open | 6 won, 0 lost, 0 open |
| Hard | 0 won, 6 lost, 0 open | 0 won, 6 lost, 0 open | 4 won, 2 lost, 0 open |

Every match. Ages: minute of Nagar, third, fourth age. March: the rival's first march, minute and men. People: villagers and soldiers, you : rival. Goods at 15: food, wood, stone, gold unused.

| Level | Player | Seed | Result | Min | Ages | March | People 10 / 20 / 30 | Goods at 15 | Wiped < 15 | At the stop (people, soldiers, buildings, you : rival) |
|---|---|---|---|---|---|---|---|---|---|---|
| Easy | newcomer | 1 | **won** | 37.4 | 15.1 / 26.3 / – | 13.5, 4 | 34:22 / 17:25 / 45:10 | 2020, 1300, 1020, 940 |  |  |
| Easy | newcomer | 2 | **won** | 36.2 | 15 / 26.3 / – | 13.5, 4 | 38:21 / 39:29 / 29:16 | 2010, 1630, 720, 1160 |  |  |
| Easy | newcomer | 3 | **won** | 37.9 | 15.4 / 26.3 / – | 13.5, 4 | 39:22 / 33:24 / 36:22 | 2490, 1430, 660, 840 |  |  |
| Easy | newcomer | 4 | **won** | 38.7 | 15.1 / 26.3 / – | 13.5, 4 | 39:22 / 24:24 / 47:27 | 1880, 1390, 780, 1000 |  |  |
| Easy | newcomer | 5 | **won** | 37.3 | 15 / 28.4 / – | 13.5, 4 | 39:23 / 42:28 / 42:20 | 1899, 1400, 780, 1070 |  |  |
| Easy | newcomer | 6 | **won** | 32.9 | 15 / 26.4 / – | 13.5, 4 | 35:20 / 37:22 / 32:9 | 1650, 1110, 900, 1030 |  |  |
| Easy | ordinary | 1 | **won** | 26.5 | 10.3 / 17 / 26.2 | 13.5, 4 | 51:20 / 47:19 / – | 1246, 1147, 806, 848 |  |  |
| Easy | ordinary | 2 | **won** | 18.6 | 10.3 / 18.2 / – | 13.7, 4 | 52:20 / – / – | 467, 985, 844, 601 |  |  |
| Easy | ordinary | 3 | **won** | 15.2 | 10.8 / – / – | – | 52:20 / – / – | 1174, 1613, 1034, 964 |  |  |
| Easy | ordinary | 4 | **won** | 19.5 | 10.4 / 16.4 / – | 13.5, 4 | 52:22 / – / – | 1082, 1001, 686, 1008 |  |  |
| Easy | ordinary | 5 | **won** | 27.1 | 10.5 / 16.6 / – | 14.8, 4 | 53:21 / 61:22 / – | 895, 1583, 888, 887 |  |  |
| Easy | ordinary | 6 | **won** | 17.8 | 10.4 / 16.5 / – | 13.5, 4 | 53:20 / – / – | 764, 1133, 744, 871 |  |  |
| Easy | good | 1 | **won** | 16.1 | 7.8 / 13.1 / – | – | 60:15 / – / – | 175, 195, 288, 48 |  |  |
| Easy | good | 2 | **won** | 15.4 | 10.1 / 12.5 / – | – | 60:18 / – / – | 157, 274, 254, 219 |  |  |
| Easy | good | 3 | **won** | 17.9 | 10.1 / 13.2 / – | 13.9, 4 | 56:21 / – / – | 68, 290, 140, 118 |  |  |
| Easy | good | 4 | **won** | 11.6 | 7.7 / – / – | – | 60:10 / – / – | – |  |  |
| Easy | good | 5 | **won** | 18.4 | 10.1 / 12.6 / – | 13.5, 4 | 54:20 / – / – | 39, 125, 156, 24 |  |  |
| Easy | good | 6 | **won** | 15.1 | 10.2 / 12.1 / – | 13.6, 4 | 53:23 / – / – | 87, 161, 218, 108 |  |  |
| Medium | newcomer | 1 | lost | 29.6 | 15 / 26.5 / – | 9.3, 7 | 38:35 / 42:50 / – | 1090, 840, 600, 760 |  |  |
| Medium | newcomer | 2 | lost | 28.5 | 15.1 / – / – | 9.3, 7 | 38:37 / 27:36 / – | 950, 1250, 540, 555 |  |  |
| Medium | newcomer | 3 | lost | 30.2 | 15.7 / – / – | 9.3, 7 | 39:36 / 44:37 / 1:64 | 838, 1530, 770, 635 |  |  |
| Medium | newcomer | 4 | lost | 28 | 15.2 / – / – | 9.3, 7 | 35:35 / 28:37 / – | 530, 610, 860, 460 |  |  |
| Medium | newcomer | 5 | lost | 33.2 | 15.1 / 27.7 / – | 9.3, 7 | 35:33 / 43:34 / 29:49 | 1430, 1010, 710, 615 |  |  |
| Medium | newcomer | 6 | lost | 30.9 | 15 / 28.5 / – | 9.3, 7 | 30:33 / 31:40 / 9:57 | 622, 770, 560, 710 |  |  |
| Medium | ordinary | 1 | **won** | 52.6 | 10.3 / 17.1 / 24.9 | 9.3, 7 | 51:34 / 47:23 / 54:53 | 246, 408, 310, 185 |  |  |
| Medium | ordinary | 2 | lost | 56.4 | 10.3 / 17.3 / 25.3 | 9.3, 7 | 53:33 / 56:28 / 50:47 | 475, 224, 338, 54 |  |  |
| Medium | ordinary | 3 | lost | 46.3 | 10.5 / 18.1 / 26 | 9.3, 7 | 53:33 / 55:24 / 41:45 | 17, 625, 340, 155 |  |  |
| Medium | ordinary | 4 | lost | 28 | 10.4 / 17.1 / 26.7 | 9.3, 7 | 53:33 / 42:30 / – | 443, 480, 384, 128 |  |  |
| Medium | ordinary | 5 | **won** | 29.2 | 10.3 / 17.3 / 25.2 | 9.3, 7 | 49:35 / 63:18 / – | 512, 330, 486, 392 |  |  |
| Medium | ordinary | 6 | lost | 31.9 | 10.4 / 16.8 / 24.9 | 9.3, 7 | 52:34 / 39:31 / 35:56 | 412, 586, 550, 520 |  |  |
| Medium | good | 1 | **won** | 23.5 | 11.5 / 13.9 / 19.6 | 9.3, 7 | 58:27 / 89:30 / – | 45, 270, 110, 80 |  |  |
| Medium | good | 2 | **won** | 25.5 | 8.5 / 13.3 / – | 9.3, 7 | 57:34 / 84:33 / – | 129, 322, 150, 229 |  |  |
| Medium | good | 3 | **won** | 22.7 | 8.2 / 13.1 / 19 | 9.3, 7 | 58:37 / 105:35 / – | 177, 211, 198, 232 |  |  |
| Medium | good | 4 | **won** | 23.6 | 8.2 / 12.9 / 20.3 | 9.3, 7 | 52:30 / 94:35 / – | 174, 210, 80, 195 |  |  |
| Medium | good | 5 | **won** | 22 | 8.2 / 13.6 / 19.3 | 9.3, 7 | 58:28 / 95:29 / – | 107, 372, 124, 125 |  |  |
| Medium | good | 6 | **won** | 18.7 | 8.8 / 13 / – | 9.3, 7 | 55:33 / – / – | 70, 190, 160, 135 |  |  |
| Hard | newcomer | 1 | lost | 11.9 | – / – / – | 7.2, 20 | 10:54 / – / – | – | 11.9 |  |
| Hard | newcomer | 2 | lost | 22.4 | – / – / – | 7.4, 20 | 27:44 / 14:75 / – | 230, 240, 500, 170 |  |  |
| Hard | newcomer | 3 | lost | 14.1 | – / – / – | 7.4, 20 | 24:50 / – / – | – | 13.6 |  |
| Hard | newcomer | 4 | lost | 11.1 | – / – / – | 7.2, 20 | 3:53 / – / – | – | 9.5 |  |
| Hard | newcomer | 5 | lost | 16.1 | – / – / – | 7.2, 20 | 24:47 / – / – | 8, 490, 470, 305 |  |  |
| Hard | newcomer | 6 | lost | 9.2 | – / – / – | 7.2, 20 | – / – / – | – | 9.2 |  |
| Hard | ordinary | 1 | lost | 25.2 | 10.4 / 17.3 / – | 7.2, 20 | 47:48 / 53:75 / – | 408, 330, 230, 45 |  |  |
| Hard | ordinary | 2 | lost | 25.7 | 10.4 / 16.7 / – | 7.7, 20 | 52:45 / 54:65 / – | 591, 550, 432, 157 |  |  |
| Hard | ordinary | 3 | lost | 22.6 | 10.6 / 18.6 / – | 7.3, 20 | 43:46 / 44:79 / – | 16, 830, 500, 335 |  |  |
| Hard | ordinary | 4 | lost | 20.7 | – / – / – | 7.2, 20 | 20:49 / 19:83 / – | 571, 130, 110, 505 |  |  |
| Hard | ordinary | 5 | lost | 21.9 | 10.8 / 16.8 / – | 7.2, 20 | 48:51 / 37:75 / – | 770, 785, 400, 375 |  |  |
| Hard | ordinary | 6 | lost | 23.5 | 10.4 / 17.4 / – | 7.2, 20 | 43:51 / 41:80 / – | 270, 320, 330, 105 |  |  |
| Hard | good | 1 | **won** | 24.2 | 10.6 / 13.6 / 19.9 | 7.2, 20 | 55:53 / 93:65 / – | 110, 185, 80, 30 |  |  |
| Hard | good | 2 | lost | 27.7 | 8.4 / 13.8 / – | 7.7, 20 | 52:47 / 69:63 / – | 0, 80, 190, 0 |  |  |
| Hard | good | 3 | **won** | 32.6 | 8.2 / 14.2 / 19.5 | 7.2, 20 | 55:47 / 85:59 / 85:26 | 30, 226, 182, 25 |  |  |
| Hard | good | 4 | **won** | 25.3 | 8.3 / 14 / 19.5 | 7.2, 20 | 53:54 / 91:79 / – | 150, 88, 262, 105 |  |  |
| Hard | good | 5 | **won** | 23.8 | 8.2 / 13.4 / 19.9 | 7.3, 20 | 51:47 / 99:77 / – | 380, 22, 106, 80 |  |  |
| Hard | good | 6 | lost | 25.7 | 8.5 / 13.7 / – | 7.2, 20 | 44:50 / 63:77 / – | 135, 155, 100, 10 |  |  |

### Tungabhadra

| | newcomer | ordinary | good |
|---|---|---|---|
| Easy | 6 won, 0 lost, 0 open | 6 won, 0 lost, 0 open | 6 won, 0 lost, 0 open |
| Medium | 0 won, 6 lost, 0 open | 2 won, 4 lost, 0 open | 5 won, 1 lost, 0 open |
| Hard | 0 won, 6 lost, 0 open | 0 won, 6 lost, 0 open | 3 won, 3 lost, 0 open |

Every match. Ages: minute of Nagar, third, fourth age. March: the rival's first march, minute and men. People: villagers and soldiers, you : rival. Goods at 15: food, wood, stone, gold unused.

| Level | Player | Seed | Result | Min | Ages | March | People 10 / 20 / 30 | Goods at 15 | Wiped < 15 | At the stop (people, soldiers, buildings, you : rival) |
|---|---|---|---|---|---|---|---|---|---|---|
| Easy | newcomer | 1 | **won** | 36.8 | 15.2 / 26.3 / – | 13.5, 4 | 38:20 / 40:22 / 33:23 | 1749, 1170, 840, 1030 |  |  |
| Easy | newcomer | 2 | **won** | 40.4 | 15.1 / 26.7 / – | 13.5, 4 | 39:21 / 39:24 / 47:26 | 1840, 1270, 860, 1110 |  |  |
| Easy | newcomer | 3 | **won** | 36.4 | 15.4 / 26.7 / – | 13.5, 4 | 39:23 / 30:25 / 29:22 | 1920, 1200, 900, 1030 |  |  |
| Easy | newcomer | 4 | **won** | 27.9 | 15.4 / 26.3 / – | 13.5, 4 | 39:21 / 32:22 / – | 2160, 1250, 770, 990 |  |  |
| Easy | newcomer | 5 | **won** | 36 | 15.2 / 26.3 / – | 13.5, 4 | 39:22 / 41:27 / 36:17 | 1720, 1140, 910, 980 |  |  |
| Easy | newcomer | 6 | **won** | 36.3 | 15.2 / 27.2 / – | 13.5, 4 | 39:21 / 32:25 / 31:25 | 1890, 1230, 920, 1100 |  |  |
| Easy | ordinary | 1 | **won** | 17.5 | 10.3 / – / – | 13.5, 4 | 52:20 / – / – | 763, 935, 658, 794 |  |  |
| Easy | ordinary | 2 | **won** | 17.8 | 10.3 / – / – | 13.5, 4 | 53:21 / – / – | 513, 815, 766, 497 |  |  |
| Easy | ordinary | 3 | **won** | 15.5 | 10.3 / – / – | – | 53:22 / – / – | 954, 1557, 846, 925 |  |  |
| Easy | ordinary | 4 | **won** | 15.7 | 10.5 / – / – | – | 52:22 / – / – | 1481, 1800, 660, 1050 |  |  |
| Easy | ordinary | 5 | **won** | 14.9 | 10.3 / – / – | – | 52:22 / – / – | – |  |  |
| Easy | ordinary | 6 | **won** | 25.9 | 10.4 / 16.7 / 24.9 | 13.5, 4 | 53:21 / 59:23 / – | 560, 564, 746, 763 |  |  |
| Easy | good | 1 | **won** | 16.2 | 7.9 / 12.6 / – | 14, 4 | 58:11 / – / – | 111, 413, 156, 117 |  |  |
| Easy | good | 2 | **won** | 20.1 | 10.5 / 12.4 / 19.1 | 14, 4 | 52:8 / 112:1 / – | 87, 154, 50, 149 |  |  |
| Easy | good | 3 | **won** | 20.8 | 10.2 / 12.5 / 19 | 13.5, 4 | 58:14 / 117:15 / – | 38, 181, 198, 83 |  |  |
| Easy | good | 4 | **won** | 12.4 | 8 / 12.1 / – | – | 60:12 / – / – | – |  |  |
| Easy | good | 5 | **won** | 12.3 | 10.2 / 12.3 / – | – | 60:9 / – / – | – |  |  |
| Easy | good | 6 | **won** | 17 | 10.1 / 12.8 / – | 13.5, 4 | 56:18 / – / – | 60, 336, 254, 95 |  |  |
| Medium | newcomer | 1 | lost | 29.6 | 16.3 / – / – | 9.3, 7 | 33:32 / 37:40 / – | 1070, 1100, 600, 620 |  |  |
| Medium | newcomer | 2 | lost | 27.5 | 15 / – / – | 9.3, 7 | 35:32 / 15:34 / – | 1068, 1310, 530, 635 |  |  |
| Medium | newcomer | 3 | lost | 26.5 | 15.1 / – / – | 9.3, 7 | 35:28 / 23:38 / – | 690, 1350, 580, 760 |  |  |
| Medium | newcomer | 4 | lost | 27.6 | 15 / – / – | 9.3, 7 | 30:36 / 43:32 / – | 1650, 790, 760, 625 |  |  |
| Medium | newcomer | 5 | lost | 27.9 | 15 / – / – | 9.3, 7 | 27:32 / 27:29 / – | 332, 560, 650, 765 |  |  |
| Medium | newcomer | 6 | lost | 29.4 | 15 / – / – | 9.3, 7 | 37:28 / 34:34 / – | 770, 760, 540, 640 |  |  |
| Medium | ordinary | 1 | lost | 59.7 | 10.3 / 17.2 / 25.3 | 9.3, 7 | 52:29 / 47:27 / 40:49 | 308, 302, 422, 425 |  |  |
| Medium | ordinary | 2 | lost | 31 | 10.4 / 23.2 / – | 9.3, 7 | 53:31 / 34:41 / 2:52 | 922, 820, 620, 510 |  |  |
| Medium | ordinary | 3 | **won** | 26.9 | 10.4 / 16.7 / 26.1 | 9.3, 7 | 53:29 / 43:10 / – | 483, 600, 398, 382 |  |  |
| Medium | ordinary | 4 | lost | 34.2 | 10.4 / 19.1 / 25.1 | 9.3, 7 | 50:32 / 54:34 / 24:50 | 12, 484, 524, 93 |  |  |
| Medium | ordinary | 5 | **won** | 21 | 10.3 / 17 / – | 9.3, 7 | 52:28 / 50:5 / – | 440, 495, 376, 433 |  |  |
| Medium | ordinary | 6 | lost | 32.5 | 10.4 / 17.7 / 25.1 | 9.3, 7 | 53:29 / 56:29 / 37:51 | 35, 60, 418, 141 |  |  |
| Medium | good | 1 | **won** | 21.1 | 8.5 / 13.4 / 19.7 | 9.3, 7 | 54:34 / 89:11 / – | 90, 210, 54, 163 |  |  |
| Medium | good | 2 | **won** | 24.1 | 8.2 / 13.1 / 19.9 | 9.3, 7 | 59:30 / 76:36 / – | 582, 833, 456, 55 |  |  |
| Medium | good | 3 | **won** | 20.8 | 8.3 / 12.8 / 19.1 | 9.3, 7 | 57:33 / 110:20 / – | 122, 265, 224, 171 |  |  |
| Medium | good | 4 | **won** | 20.9 | 8.1 / 12.8 / 19.4 | 9.3, 7 | 59:30 / 94:8 / – | 14, 334, 137, 40 |  |  |
| Medium | good | 5 | **won** | 22.2 | 8.5 / 12.8 / 19.5 | 9.3, 7 | 59:31 / 108:40 / – | 110, 305, 280, 105 |  |  |
| Medium | good | 6 | lost | 29.4 | 8.3 / 13 / – | 9.3, 7 | 56:32 / 85:35 / – | 210, 115, 106, 40 |  |  |
| Hard | newcomer | 1 | lost | 8.8 | – / – / – | 7.2, 20 | – / – / – | – | 8.8 |  |
| Hard | newcomer | 2 | lost | 10.8 | – / – / – | 7.3, 20 | 4:54 / – / – | – | 9 |  |
| Hard | newcomer | 3 | lost | 11.3 | – / – / – | 7.2, 20 | 2:55 / – / – | – | 11.3 |  |
| Hard | newcomer | 4 | lost | 9.4 | – / – / – | 7.2, 20 | – / – / – | – | 9.1 |  |
| Hard | newcomer | 5 | lost | 9.3 | – / – / – | 7.3, 20 | – / – / – | – | 8.8 |  |
| Hard | newcomer | 6 | lost | 9.5 | – / – / – | 7.2, 20 | – / – / – | – | 9 |  |
| Hard | ordinary | 1 | lost | 24.8 | 11.3 / 18 / – | 7.2, 20 | 49:51 / 50:67 / – | 180, 265, 270, 70 |  |  |
| Hard | ordinary | 2 | lost | 27.4 | 10.5 / 16.8 / – | 7.2, 20 | 51:48 / 43:59 / – | 225, 720, 250, 150 |  |  |
| Hard | ordinary | 3 | lost | 23.7 | 11.3 / – / – | 7.2, 20 | 46:51 / 5:80 / – | 40, 45, 270, 100 |  |  |
| Hard | ordinary | 4 | lost | 23.6 | 10.4 / 17.7 / – | 7.2, 20 | 29:48 / 41:73 / – | 75, 40, 290, 130 |  |  |
| Hard | ordinary | 5 | lost | 26.2 | 10.3 / 17.7 / – | 7.2, 20 | 50:44 / 62:59 / – | 75, 226, 330, 72 |  |  |
| Hard | ordinary | 6 | lost | 25 | 11.2 / 17.2 / – | 7.2, 20 | 48:50 / 39:66 / – | 300, 420, 310, 185 |  |  |
| Hard | good | 1 | lost | 10.3 | – / – / – | 7.2, 20 | 2:57 / – / – | – | 10.3 |  |
| Hard | good | 2 | lost | 23.5 | 8.3 / 13.6 / – | 7.8, 20 | 52:45 / 53:75 / – | 729, 756, 394, 55 |  |  |
| Hard | good | 3 | **won** | 26.9 | 8.3 / 13.1 / 19.8 | 7.2, 20 | 41:51 / 90:60 / – | 55, 70, 116, 95 |  |  |
| Hard | good | 4 | **won** | 23.1 | 8.2 / 12.8 / 19.3 | 7.2, 20 | 55:46 / 106:73 / – | 180, 200, 112, 115 |  |  |
| Hard | good | 5 | **won** | 26.4 | 8.5 / 13.2 / 20.1 | 7.9, 20 | 35:46 / 78:58 / – | 95, 60, 90, 100 |  |  |
| Hard | good | 6 | lost | 25.7 | 8.2 / 13.1 / – | 7.7, 20 | 51:51 / 84:69 / – | 55, 260, 150, 140 |  |  |

