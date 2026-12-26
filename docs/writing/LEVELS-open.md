# Levels of the open match: Easy, Medium, Hard

A measurement for the owner. **Nothing in the game was changed.**

**Not finished: 2 of 8 lands so far** (Ganges, Mewar; under way: Kaveri, Punjab). Everything below counts only the complete lands, and is written again after each land.

- Game: branch `claude/wizardly-curie-rkbddg`, commit `609a8b4`. Map 128 (the middling size the menu begins with), limit 60 game minutes, seeds 1 to 6, the lands the open match draws from (`NAMES` in `js/regions.js`): Ganges, Mewar, Kaveri, Punjab, Narmada, Godavari, Odisha, Tungabhadra.
- The three practice players of `tools/tests/levels_play.mjs` (newcomer, ordinary, good) against the computer of each level, played exactly as that file plays them (steps of 1/20 s, the game, then the player, then the rival). Only more is written down.
- A match with no end at minute 60 counts as not won ("open"). Who was ahead then is given separately: people (villagers and soldiers), soldiers, buildings (not farms, walls or decoration).
- "Wiped before 15": the player lost the match, or had no villager and no soldier left, before minute 15.
- "The rival's first march" is the first time the computer sends men off to attack (its small visits on Easy and Medium included): the minute it sets out, and how many go.
- Six seeds per land and cell. A practice player is not a person (`docs/levels.md`).

## Summary: the aims, worst first

| | Aim | Measured | |
|---|---|---|---|
| 1 | Ordinary wins Medium half to two thirds (50 to 67 %) | 3 of 12 (25 %) | **not met** |
| 2 | Newcomer wins Medium sometimes (aim: about 1 in 6 to 1 in 2) | 0 of 12 (0 %) | **not met** |
| 3 | Newcomer wins Easy nearly always (aim: 5 of 6 or more, 83 %) | 11 of 12 (92 %) | met |
| 4 | Good wins Hard at least 1 in 3, but not always (33 to 99 %) | 7 of 12 (58 %) | met |
| 5 | Nobody wiped out before minute 15 on Easy or Medium | 0 of 72 matches | met |


## The nine cells, all complete lands together

Medians over the matches of each cell. In brackets after an age: in how many matches it was reached at all, when not in all.

| Level | Player | Won | Lost | No end (ahead / behind) | Wiped before 15 | Minutes to win, median | Nagar / 3rd / 4th age, median minute | Rival's first march: minute, men | People at 10 / 20 / 30 (you : rival) | Goods unused at 15 |
|---|---|---|---|---|---|---|---|---|---|---|
| Easy | newcomer | **11** of 12 (92 %) | 0 | 1 (1 / 0) | 0 | 39.9 | 15.1 / 26.3 / never | 13.5, 4 | 38 : 21 / 33 : 26 / 30 : 23 | 4984 |
| Easy | ordinary | **12** of 12 (100 %) | 0 | 0 (0 / 0) | 0 | 19.4 | 10.4 / 17.4 (7) / 25.5 (2) | 13.5, 4 (in 7) | 53 : 21 / 58 : 9 / – : – | 2934 |
| Easy | good | **12** of 12 (100 %) | 0 | 0 (0 / 0) | 0 | 12.8 | 7.9 / 12.5 (7) / never | 13.7, 4 (in 5) | 56 : 13 / – : – / – : – | 791 |
| Medium | newcomer | **0** of 12 (0 %) | 12 | 0 (0 / 0) | 0 | – | 15.1 / 28.2 (3) / never | 9.3, 7 | 35 : 34 / 32 : 40 / 8 : 59 | 2712 |
| Medium | ordinary | **3** of 12 (25 %) | 5 | 4 (3 / 1) | 0 | 36 | 10.4 / 17.4 / 25.2 (8) | 9.3, 7 | 52 : 32 / 52 : 32 / 50 : 47 | 1424 |
| Medium | good | **12** of 12 (100 %) | 0 | 0 (0 / 0) | 0 | 23 | 8.2 / 13.1 / 19.5 (9) | 9.3, 7 | 58 : 30 / 97 : 29 / – : – | 540 |
| Hard | newcomer | **0** of 12 (0 %) | 12 | 0 (0 / 0) | 12 | – | never / never / never | 7.2, 20 | 3 : 55 / – : – / – : – | – |
| Hard | ordinary | **0** of 12 (0 %) | 11 | 1 (0 / 1) | 2 | – | 10.5 (10) / 17.4 (9) / 25.1 (1) | 7.2, 20 | 43 : 48 / 48 : 68 / 61 : 62 | 1125 |
| Hard | good | **7** of 12 (58 %) | 5 | 0 (0 / 0) | 0 | 24.1 | 8.3 / 13.7 (10) / 19.7 (6) | 7.2, 20 | 51 : 50 / 86 : 70 / 15 : 65 | 616 |

## Far ahead, but the match never ended

The test: when minute 60 came, the player had at least twice the rival's soldiers and half as many people again. Ordinary player: 2 matches.

What stood at minute 60 (from the log written every minute):

| Level | Land, seed | Soldiers you : rival | Rival buildings that keep him alive (seen by you): kinds | Nearest of your soldiers to one of them, tiles | Your army: median / front (0 home, 1 rival's hall) | Your soldiers marching / idle | Final push since minute | Goods: food, wood, stone, gold | People | Last 10 minutes |
|---|---|---|---|---|---|---|---|---|---|---|
| Medium | Ganges 2 | 16 : 1 | 11 (5 seen): storehouse,house,range,tower,barracks | 4 | 0.9 / 1 | 12 / 3 | 26 | 1748, 9854, 1751, 505 | 52 of 100 | gold under 60 in 0 of last 10 min; wood over 1500 in 10; army near home in 3, at the rival's hall in 3; at the people limit in 0 |
| Medium | Ganges 1 | 21 : 0 | 17 (3 seen): town,house,storehouse,stable,tower,market,barracks | 3 | 0.9 / 1 | 14 / 7 | 26 | 412, 6777, 1928, 53 | 57 of 120 | gold under 60 in 1 of last 10 min; wood over 1500 in 10; army near home in 7, at the rival's hall in 1; at the people limit in 0 |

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

