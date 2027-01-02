# Thread "game": the rival's army on Medium, memory, and the screen

Branch `claude/loi-game`, made from `claude/wizardly-curie-rkbddg` (e624999).

| Piece | Commit | Result |
|---|---|---|
| a) Medium's army | `393691a`, `f70f74e` | It never stops raising men by rule. Against a player who stays at home it has 38 to 53 soldiers at minute 50 (before: 25 to 44; a slow settler: 17 to 28, before 6 to 12). Newcomers win 6 of 7, ordinary players 7 of 8. Easy and Hard play exactly as before. |
| b) Memory | `f88719a` | After 50 minutes 2.16 GB instead of 2.64 GB, at the highest point 2.46 instead of 2.86 GB. |
| c) Screen | `834b2fd`, `29dc0b0` | Names readable at 1280 x 720, puddles look like water, two sheets with the weakest portraits. No portrait was changed. |

`tools/stamp.py` was **not** run, so that `index.html` does not clash when the branches are joined. It must be run once after that (there is one new script, `js/lately.js`).

## a) The rival's army on Medium

### What was wrong
Measured with `tools/tests/army.mjs` (new): full matches, and every 5 minutes what kept the rival from having more men.

1. **It was "tired" from minute 38 on** against every kingdom of 10 to 79 people, even if nobody had ever attacked it. Then it raised nobody and let its numbers shrink. This was the main cause.
2. **Its size was tied to the player's** (`follow`: 0.93 of the player's people). Whoever grew slowly met a small rival, however long the match lasted.
3. The number of soldiers was limited by the size of one attack, not by what it could feed.

Goods, villagers and houses were not the cause: 7,000 to 18,000 food lay unused.

### What changed (`js/ai.js`, `js/rivals.js`, only the setting `steady` of Medium)
- **Left alone, it grows by its own clock** from 18:30 on: 54 people and 0.7 more in every minute. Against a small kingdom less: twice the player's people less 60, but at least 40, and 0.9 more in every minute from the 29th on.
- **Half of them are soldiers.** Villagers it has too many of no longer take a soldier's place.
- **It never stops raising men by rule.** Before, it was "tired" from minute 38, and with its hall in ruins it kept only 8 people. Whoever has pulled down 4 of its buildings, or lost 120 men against it, has now *worn it down*: it raises men three times more slowly (from minute 50 slower still), wants 8 to 16 soldiers, marches less often, and no longer builds new towers and walls. It loses because its losses are larger than what it raises.
- **It asks for peace when it is beaten**: after minute 48, with 35 buildings gone, when it has had less than a third of the player's soldiers for a minute and a half. Without this rule a beaten rival hid behind thirty villagers, and matches were still open after 75 minutes.
- A third of the men at home march together, no longer always nine to twelve.
- The gentle beginning (`soft`, until about 18:30) is untouched: the numbers at minute 10 and 15 are the same in all matches.

A first version (commit `393691a`) still let the rival grow tired against a player who attacks. The lead found that with seeds 901 to 906; they are in the tables.

### Who wins (same seeds, before and after, 75 minutes at most)

| Player | Before | After |
|---|---|---|
| careful newcomer | 6 won (minute 48 to 60), 1 still open | 6 won (minute 44 to 66), 1 still open |
| ordinary player | 6 won (minute 49 to 58), 2 lost (minute 69 to 74) | 7 won (minute 50 to 61), 1 lost (minute 56) |
| good player | 3 won (minute 31 to 36) | 3 won (minute 32 to 38) |
| marches for the first time at minute 50 | 4 won (minute 57 to 65) | 2 won (both minute 63), 2 lost (minute 72 to 74) |
| stays at home and never marches | 4 lost (minute 66 to 71), 2 still open | 1 won (minute 69), 5 lost (minute 65 to 68) |
| the same, slow at building | 5 still open | 3 lost (minute 64 to 66), 2 still open |
| does nothing | 1 lost (minute 22) | 1 lost (minute 22) |

Soldiers of the rival at minute 50, all matches still running then:

| Player | Before | After |
|---|---|---|
| newcomer | 1, 5, 5, 7, 9, 10 | 11, 16, 19 |
| ordinary | 1, 1, 2, 3, 7 | 0, 7, 10, 12, 15 |
| late | 18, 25, 29, 44 | 38, 42, 48, 53 |
| settler | 25, 29, 33, 39, 42, 44 | 38, 42, 48, 49, 52, 53 |
| slowsettler | 6, 7, 8, 11, 12 | 17, 17, 19, 19, 28 |


### Several rivals at once
Medium, the same seeds before and after, 75 minutes at most. Each rival's own growth is smaller when there are several.

| Match | Before | After | Soldiers at minute 50, player / rivals: before, after |
|---|---|---|---|
| 2 rivals, newcomer, 188 / 1 | won, minute 54 | won, minute 55 | 33 / 0, 6 and 30 / 0, 22 |
| 2 rivals, settler, 188 / 2 | won, minute 73 | won, minute 68 | 32 / 54, 51 and 27 / 55, 48 |
| 3 rivals, newcomer, 219 / 3 | lost, minute 55 | open | 4 / 0, 7, 10 and 8 / 0, 11, 14 |
| 3 rivals, settler, 219 / 4 | open | open | 24 / 17, 3, 20 and 28 / 19, 20, 43 |

(The rivals also fight each other here.) Four matches only: no sign that several rivals have become overwhelming, but no proof either.


### What gets harder on Medium
- **Who marches for the first time at minute 50** meets 38 to 53 soldiers instead of 18 to 44. Such a player now wins 2 of 4 matches, before 4 of 4.
- **Who never marches mostly loses** at about minute 65, when the rival's last great attack comes: 8 of 11 matches, before 4 of 11. Before, 7 of these 11 simply stayed open.
- A fight against a worn-down rival lasts a little longer, because it goes on raising men.

If that is too hard: `least` and `each` in `steady` (`js/rivals.js`) are the two numbers to lower.

Against a small quiet kingdom (`slowsettler`) the rival has 17 to 28 soldiers at minute 50. That is in most matches a few fewer than the player has, and it grows to 26 to 31 at minute 60.

These players are programs. They play the same way before and after, but no person has played the new Medium yet. Single matches react strongly to small changes, so one seed alone says little.

### Easy, Hard and the battles
- Easy, 7 matches (newcomer, stays at home, does nothing; 3 land sizes): every number in every row is the same as before.
- Hard, 6 matches (ordinary, good, stays at home; 3 land sizes): every number the same as well.
- Battles: they do not use this rival. `single_course.mjs` on 18 battles (every fourth), 90 seconds each: all lines the same before and after.

### The numbers
Soldiers + villagers = people counted against the limit (age). An elephant or a machine counts for more than one, so the sum can be larger. First column: size of the land / seed, and the rival's character.

| newcomer | | result | side | 10 min | 20 min | 30 min | 40 min | 50 min | 60 min |
|---|---|---|---|---|---|---|---|---|---|
| 161 / 2 even | before | open 75 | rival | 15+19=34 (2) | 20+20=40 (2) | 16+27=45 (3) | 18+35=57 (3) | 9+37=51 (4) | 1+39=43 (4) |
| 161 / 2  |  |  | player | 21+17=40 (1) | 27+17=45 (2) | 13+23=40 (3) | 14+23=41 (3) | 36+23=59 (3) | 13+23=36 (3) |
| 161 / 2 even | after | won 66.1 | rival | 15+19=34 (2) | 20+20=40 (2) | 23+28=53 (3) | 24+33=62 (3) | 19+32=56 (3) | 4+32=41 (3) |
| 161 / 2  |  |  | player | 21+17=40 (1) | 27+17=45 (2) | 20+23=50 (3) | 19+23=50 (3) | 2+23=25 (3) | 17+23=40 (3) |
| 161 / 5 elephant | before | won 57.2 | rival | 8+18=26 (2) | 15+18=39 (3) | 18+23=45 (3) | 1+27=31 (3) | 10+21=31 (3) |  |
| 161 / 5  |  |  | player | 17+17=35 (1) | 27+17=45 (2) | 31+23=58 (3) | 17+23=48 (3) | 16+23=39 (3) |  |
| 161 / 5 elephant | after | won 49.9 | rival | 8+18=26 (2) | 15+18=39 (3) | 15+26=44 (3) | 20+5=37 (3) |  |  |
| 161 / 5  |  |  | player | 17+17=35 (1) | 27+17=45 (2) | 28+23=56 (3) | 27+23=56 (3) |  |  |
| 188 / 1 horse | before | won 48.3 | rival | 14+19=33 (2) | 15+20=43 (2) | 10+22=44 (3) | 3+30=45 (3) |  |  |
| 188 / 1  |  |  | player | 21+17=40 (1) | 27+17=46 (2) | 18+22=44 (3) | 35+22=71 (3) |  |  |
| 188 / 1 horse | after | won 49 | rival | 14+19=33 (2) | 15+20=43 (2) | 18+25=53 (3) | 5+33=49 (3) |  |  |
| 188 / 1  |  |  | player | 21+17=40 (1) | 27+17=46 (2) | 34+23=70 (3) | 21+23=54 (3) |  |  |
| 188 / 2 even | before | won 56.9 | rival | 15+19=34 (2) | 20+20=42 (2) | 16+22=47 (3) | 4+26=33 (3) | 1+10=23 (4) |  |
| 188 / 2  |  |  | player | 21+17=40 (1) | 27+17=45 (2) | 18+23=51 (3) | 6+22=28 (3) | 17+22=49 (3) |  |
| 188 / 2 even | after | won 60.4 | rival | 15+19=34 (2) | 21+20=43 (2) | 19+20=48 (3) | 25+33=63 (3) | 11+25=39 (3) | 3+21=28 (3) |
| 188 / 2  |  |  | player | 21+17=40 (1) | 27+17=45 (2) | 21+23=54 (3) | 34+23=69 (3) | 10+23=35 (3) | 16+23=41 (3) |
| 188 / 3 raider | before | won 52.4 | rival | 11+19=30 (1) | 4+19=33 (2) | 5+23=41 (3) | 0+33=43 (3) | 5+15=20 (3) |  |
| 188 / 3  |  |  | player | 21+17=40 (1) | 26+17=45 (2) | 19+23=44 (3) | 16+23=43 (3) | 16+23=45 (3) |  |
| 188 / 3 raider | after | won 44 | rival | 11+19=30 (1) | 2+19=31 (2) | 5+31=45 (2) | 2+8=18 (2) |  |  |
| 188 / 3  |  |  | player | 21+17=40 (1) | 26+17=45 (2) | 26+23=59 (3) | 20+23=49 (3) |  |  |
| 219 / 6 even | before | won 60.2 | rival | 15+19=34 (2) | 10+19=29 (2) | 20+21=45 (3) | 8+13=40 (3) | 7+13=20 (3) | 2+5=9 (3) |
| 219 / 6  |  |  | player | 21+17=40 (1) | 25+17=44 (2) | 4+22=28 (3) | 18+23=43 (3) | 14+23=39 (3) | 25+23=50 (3) |
| 219 / 6 even | after | open 75 | rival | 15+19=34 (2) | 10+19=29 (2) | 23+24=51 (3) | 17+34=56 (3) | 16+35=57 (3) | 11+32=49 (3) |
| 219 / 6  |  |  | player | 21+17=40 (1) | 25+17=44 (2) | 34+22=62 (3) | 13+22=37 (3) | 29+22=53 (3) | 14+22=36 (3) |
| 219 / 903 even | before | won 54.3 | rival | 15+19=34 (2) | 20+19=39 (2) | 10+20=31 (3) | 12+20=44 (3) | 5+22=31 (3) |  |
| 219 / 903  |  |  | player | 21+17=40 (1) | 25+17=43 (2) | 27+23=53 (3) | 15+23=42 (3) | 18+23=43 (3) |  |
| 219 / 903 even | after | won 49.9 | rival | 15+19=34 (2) | 20+19=39 (2) | 10+22=33 (3) | 1+10=22 (3) |  |  |
| 219 / 903  |  |  | player | 21+17=40 (1) | 25+17=43 (2) | 27+23=53 (3) | 19+23=52 (3) |  |  |

| ordinary | | result | side | 10 min | 20 min | 30 min | 40 min | 50 min | 60 min |
|---|---|---|---|---|---|---|---|---|---|
| 161 / 5 elephant | before | won 49.6 | rival | 17+22=39 (2) | 20+26=53 (3) | 5+31=40 (3) | 12+33=46 (3) |  |  |
| 161 / 5  |  |  | player | 27+25=55 (1) | 19+36=56 (3) | 15+39=54 (3) | 25+39=64 (3) |  |  |
| 161 / 5 elephant | after | won 60.6 | rival | 17+22=39 (2) | 20+26=53 (3) | 16+31=60 (3) | 13+31=50 (3) | 12+27=49 (3) | 0+16=27 (3) |
| 161 / 5  |  |  | player | 27+25=55 (1) | 19+36=56 (3) | 11+39=50 (3) | 11+39=50 (3) | 26+39=65 (3) | 18+39=57 (3) |
| 161 / 901 builder | before | lost 73.6 | rival | 17+22=39 (2) | 21+23=50 (2) | 7+32=46 (3) | 13+33=59 (3) | 7+35=55 (4) | 0+32=45 (4) |
| 161 / 901  |  |  | player | 27+25=57 (1) | 21+37=63 (3) | 4+38=42 (3) | 13+38=51 (3) | 29+38=67 (3) | 12+38=50 (3) |
| 161 / 901 builder | after | won 55.5 | rival | 17+22=39 (2) | 21+26=53 (2) | 15+27=54 (3) | 18+31=66 (3) | 10+32=59 (3) |  |
| 161 / 901  |  |  | player | 27+25=57 (1) | 21+37=63 (3) | 12+38=50 (3) | 19+38=57 (3) | 24+38=62 (3) |  |
| 188 / 1 horse | before | won 50 | rival | 21+23=44 (2) | 36+32=73 (3) | 19+31=63 (3) | 9+33=56 (3) |  |  |
| 188 / 1  |  |  | player | 28+25=57 (1) | 36+38=77 (3) | 30+38=69 (3) | 15+38=54 (3) |  |  |
| 188 / 1 horse | after | won 53.1 | rival | 21+23=44 (2) | 38+33=73 (3) | 27+34=67 (3) | 24+33=66 (3) | 7+31=48 (3) |  |
| 188 / 1  |  |  | player | 28+25=57 (1) | 33+38=73 (3) | 29+38=68 (3) | 30+38=68 (3) | 20+38=58 (3) |  |
| 188 / 2 even | before | won 52.1 | rival | 28+23=51 (2) | 29+28=61 (2) | 17+32=58 (3) | 22+28=56 (3) | 1+18=28 (4) |  |
| 188 / 2  |  |  | player | 27+25=57 (1) | 22+26=51 (3) | 34+38=72 (3) | 7+38=45 (3) | 22+37=59 (3) |  |
| 188 / 2 even | after | won 56.9 | rival | 28+23=51 (2) | 29+28=61 (2) | 21+32=58 (3) | 16+29=51 (3) | 0+10=20 (3) |  |
| 188 / 2  |  |  | player | 27+25=57 (1) | 22+26=51 (3) | 27+37=64 (3) | 18+36=54 (3) | 13+36=49 (3) |  |
| 188 / 3 raider | before | won 57.6 | rival | 23+22=48 (1) | 9+23=34 (2) | 18+10=28 (3) | 11+32=43 (3) | 2+15=18 (3) |  |
| 188 / 3  |  |  | player | 27+25=57 (1) | 15+37=53 (3) | 28+39=67 (3) | 20+39=59 (3) | 9+39=48 (3) |  |
| 188 / 3 raider | after | won 49.9 | rival | 23+22=48 (1) | 9+23=34 (2) | 16+12=28 (3) | 9+8=32 (3) |  |  |
| 188 / 3  |  |  | player | 27+25=57 (1) | 15+37=53 (3) | 27+38=65 (3) | 22+38=60 (3) |  |  |
| 188 / 4 builder | before | won 48.8 | rival | 18+22=40 (2) | 14+27=43 (2) | 0+3=20 (3) | 6+28=35 (3) |  |  |
| 188 / 4  |  |  | player | 27+25=57 (1) | 16+37=55 (3) | 15+37=54 (4) | 19+39=58 (4) |  |  |
| 188 / 4 builder | after | won 50 | rival | 18+22=40 (2) | 14+27=43 (2) | 0+3=20 (3) | 7+21=29 (3) |  |  |
| 188 / 4  |  |  | player | 27+25=57 (1) | 16+37=55 (3) | 15+37=54 (4) | 22+39=61 (4) |  |  |
| 188 / 904 raider | before | won 53.1 | rival | 26+23=52 (1) | 21+32=63 (3) | 3+32=49 (3) | 18+32=50 (3) | 3+13=16 (3) |  |
| 188 / 904  |  |  | player | 27+25=57 (1) | 23+37=60 (3) | 42+38=80 (3) | 27+38=65 (3) | 17+38=55 (3) |  |
| 188 / 904 raider | after | won 49.9 | rival | 26+23=52 (1) | 21+32=63 (3) | 1+27=40 (3) | 25+11=36 (3) |  |  |
| 188 / 904  |  |  | player | 27+25=57 (1) | 23+37=60 (3) | 17+37=56 (3) | 26+37=65 (3) |  |  |
| 219 / 6 even | before | lost 69 | rival | 29+22=52 (2) | 30+27=60 (3) | 14+31=46 (4) | 17+32=55 (4) | 1+21=27 (4) | 11+26=42 (4) |
| 219 / 6  |  |  | player | 27+25=57 (1) | 37+37=77 (3) | 13+38=51 (4) | 18+38=56 (4) | 13+38=51 (4) | 6+38=44 (4) |
| 219 / 6 even | after | lost 56.2 | rival | 29+22=52 (2) | 34+27=64 (3) | 33+32=73 (4) | 18+32=56 (4) | 15+32=53 (4) |  |
| 219 / 6  |  |  | player | 27+25=57 (1) | 37+37=77 (3) | 26+38=64 (4) | 5+38=43 (4) | 0+38=38 (4) |  |

| settler | | result | side | 10 min | 20 min | 30 min | 40 min | 50 min | 60 min |
|---|---|---|---|---|---|---|---|---|---|
| 161 / 7 builder | before | lost 67.2 | rival | 16+21=37 (2) | 34+26=66 (3) | 30+31=78 (4) | 37+31=88 (4) | 39+33=90 (4) | 46+33=99 (4) |
| 161 / 7  |  |  | player | 27+25=56 (1) | 24+37=65 (3) | 29+43=78 (4) | 29+45=91 (4) | 24+45=87 (4) | 25+48=93 (4) |
| 161 / 7 builder | after | lost 67.6 | rival | 16+21=37 (2) | 34+26=66 (3) | 27+31=73 (4) | 37+32=91 (4) | 42+32=97 (4) | 38+28=91 (4) |
| 161 / 7  |  |  | player | 27+25=56 (1) | 24+37=65 (3) | 24+38=69 (4) | 33+38=90 (4) | 31+40=92 (4) | 30+41=92 (4) |
| 188 / 1 horse | before | open 75 | rival | 21+23=44 (2) | 33+30=75 (3) | 29+32=75 (4) | 34+32=83 (4) | 25+32=74 (4) | 33+34=82 (4) |
| 188 / 1  |  |  | player | 28+25=57 (1) | 29+37=70 (3) | 32+38=82 (4) | 27+39=76 (4) | 25+41=76 (4) | 22+43=74 (4) |
| 188 / 1 horse | after | lost 64.9 | rival | 21+23=44 (2) | 33+30=75 (3) | 29+32=75 (4) | 38+32=87 (4) | 38+34=90 (4) | 39+36=95 (4) |
| 188 / 1  |  |  | player | 28+25=57 (1) | 29+37=70 (3) | 33+37=84 (4) | 30+38=83 (4) | 25+40=84 (4) | 10+43=62 (4) |
| 188 / 2 even | before | lost 66.1 | rival | 28+23=51 (2) | 29+27=58 (3) | 36+31=72 (4) | 39+31=77 (4) | 44+31=83 (4) | 61+32=101 (4) |
| 188 / 2  |  |  | player | 27+25=57 (1) | 24+37=65 (3) | 28+39=73 (4) | 32+40=85 (4) | 24+43=79 (4) | 31+46=98 (4) |
| 188 / 2 even | after | lost 67.2 | rival | 28+23=51 (2) | 31+27=60 (3) | 41+31=78 (4) | 44+31=82 (4) | 53+31=92 (4) | 61+31=100 (4) |
| 188 / 2  |  |  | player | 27+25=57 (1) | 24+37=65 (3) | 28+40=75 (4) | 32+44=89 (4) | 33+49=102 (4) | 30+52=100 (4) |
| 188 / 3 raider | before | open 75 | rival | 23+22=48 (1) | 29+27=71 (3) | 26+33=75 (4) | 25+33=75 (4) | 29+33=83 (4) | 35+34=90 (4) |
| 188 / 3  |  |  | player | 27+25=57 (1) | 24+37=66 (3) | 29+38=75 (4) | 31+40=81 (4) | 25+40=76 (4) | 31+42=88 (4) |
| 188 / 3 raider | after | lost 67.3 | rival | 23+22=48 (1) | 29+27=71 (3) | 32+32=79 (4) | 37+32=88 (4) | 48+35=102 (4) | 58+39=115 (4) |
| 188 / 3  |  |  | player | 27+25=57 (1) | 24+37=66 (3) | 28+39=76 (4) | 24+41=77 (4) | 20+43=85 (4) | 29+43=107 (4) |
| 188 / 902 elephant | before | lost 66.5 | rival | 18+23=41 (2) | 31+29=68 (3) | 33+33=75 (4) | 33+35=77 (4) | 42+38=87 (4) | 45+38=95 (4) |
| 188 / 902  |  |  | player | 27+25=57 (1) | 27+36=69 (3) | 28+36=72 (4) | 32+36=80 (4) | 27+36=83 (4) | 30+37=89 (4) |
| 188 / 902 elephant | after | lost 64.6 | rival | 18+23=41 (2) | 31+29=68 (3) | 34+34=77 (4) | 31+34=75 (4) | 52+38=100 (4) | 49+41=99 (4) |
| 188 / 902  |  |  | player | 27+25=57 (1) | 27+36=69 (3) | 26+37=70 (4) | 29+38=77 (4) | 29+40=90 (4) | 26+41=90 (4) |
| 219 / 9 even | before | lost 71.1 | rival | 27+22=52 (1) | 37+29=71 (3) | 38+32=76 (4) | 35+34=79 (4) | 33+36=79 (4) | 41+41=89 (4) |
| 219 / 9  |  |  | player | 27+25=57 (1) | 25+38=68 (3) | 28+40=73 (4) | 31+42=82 (4) | 25+43=76 (4) | 24+43=81 (4) |
| 219 / 9 even | after | won 69.2 | rival | 27+22=52 (1) | 37+29=71 (3) | 37+33=75 (4) | 41+33=85 (4) | 49+36=93 (4) | 65+37=111 (4) |
| 219 / 9  |  |  | player | 27+25=57 (1) | 25+38=68 (3) | 27+41=72 (4) | 25+43=79 (4) | 27+43=87 (4) | 29+46=102 (4) |

| slowsettler | | result | side | 10 min | 20 min | 30 min | 40 min | 50 min | 60 min |
|---|---|---|---|---|---|---|---|---|---|
| 161 / 5 elephant | before | open 75 | rival | 8+18=26 (2) | 12+18=38 (3) | 18+19=47 (3) | 11+32=49 (3) | 8+34=45 (3) | 8+34=47 (3) |
| 161 / 5  |  |  | player | 17+17=35 (1) | 21+17=41 (2) | 21+23=49 (3) | 26+23=58 (4) | 24+23=56 (4) | 26+23=62 (4) |
| 161 / 5 elephant | after | lost 64.6 | rival | 8+18=26 (2) | 12+18=38 (3) | 21+20=51 (3) | 13+25=42 (3) | 17+31=56 (4) | 27+31=68 (4) |
| 161 / 5  |  |  | player | 17+17=35 (1) | 21+17=41 (2) | 26+23=52 (3) | 20+23=46 (4) | 26+23=54 (4) | 22+23=50 (4) |
| 161 / 905 horse | before | open 75 | rival | 13+19=32 (2) | 15+19=42 (2) | 16+22=48 (3) | 9+30=51 (3) | 7+33=50 (3) | 7+36=54 (3) |
| 161 / 905  |  |  | player | 19+17=37 (1) | 23+17=41 (2) | 22+23=48 (3) | 22+23=49 (4) | 21+23=48 (4) | 21+23=48 (4) |
| 161 / 905 horse | after | lost 63.5 | rival | 13+19=32 (2) | 15+19=42 (2) | 15+22=47 (3) | 17+34=66 (3) | 19+37=70 (4) | 30+40=85 (4) |
| 161 / 905  |  |  | player | 19+17=37 (1) | 23+17=41 (2) | 16+23=42 (3) | 21+23=55 (4) | 22+23=55 (4) | 20+21=61 (4) |
| 188 / 1 horse | before | open 75 | rival | 14+19=33 (2) | 10+21=39 (2) | 15+22=47 (3) | 6+30=48 (3) | 6+30=48 (3) | 6+30=50 (3) |
| 188 / 1  |  |  | player | 21+17=40 (1) | 20+17=40 (2) | 22+23=49 (3) | 20+23=47 (4) | 20+23=47 (4) | 20+23=47 (4) |
| 188 / 1 horse | after | open 75 | rival | 14+19=33 (2) | 14+21=43 (2) | 19+21=52 (3) | 12+27=54 (3) | 17+31=64 (4) | 26+32=72 (4) |
| 188 / 1  |  |  | player | 21+17=40 (1) | 20+17=40 (2) | 23+23=51 (3) | 25+23=54 (4) | 20+23=49 (4) | 26+23=64 (4) |
| 188 / 2 even | before | open 75 | rival | 15+19=34 (2) | 18+19=39 (2) | 21+20=44 (3) | 13+31=50 (3) | 12+31=49 (3) | 12+31=49 (3) |
| 188 / 2  |  |  | player | 21+17=40 (1) | 23+17=41 (2) | 19+23=45 (3) | 24+23=51 (4) | 25+23=54 (4) | 25+23=54 (4) |
| 188 / 2 even | after | lost 65.7 | rival | 15+19=34 (2) | 21+19=42 (2) | 23+19=46 (3) | 14+28=46 (3) | 28+32=65 (4) | 31+33=70 (4) |
| 188 / 2  |  |  | player | 21+17=40 (1) | 23+17=41 (2) | 20+23=46 (3) | 18+23=43 (4) | 27+23=62 (4) | 23+23=56 (4) |
| 219 / 6 even | before | open 75 | rival | 15+19=34 (2) | 16+19=37 (2) | 23+21=44 (3) | 20+31=55 (3) | 11+33=50 (3) | 11+33=49 (3) |
| 219 / 6  |  |  | player | 21+17=40 (1) | 20+17=39 (2) | 26+23=53 (3) | 22+23=49 (4) | 26+23=55 (4) | 26+23=55 (4) |
| 219 / 6 even | after | open 75 | rival | 15+19=34 (2) | 20+19=41 (2) | 25+23=50 (3) | 20+27=51 (3) | 19+31=53 (4) | 27+32=65 (4) |
| 219 / 6  |  |  | player | 21+17=40 (1) | 20+17=39 (2) | 21+23=47 (3) | 23+23=49 (4) | 24+23=50 (4) | 20+23=47 (4) |

| late | | result | side | 10 min | 20 min | 30 min | 40 min | 50 min | 60 min |
|---|---|---|---|---|---|---|---|---|---|
| 188 / 1 horse | before | won 62.7 | rival | 21+23=44 (2) | 33+30=75 (3) | 29+32=75 (4) | 34+32=83 (4) | 25+32=74 (4) | 8+30=50 (4) |
| 188 / 1  |  |  | player | 28+25=57 (1) | 29+37=70 (3) | 32+38=82 (4) | 27+39=76 (4) | 25+41=76 (4) | 25+41=85 (4) |
| 188 / 1 horse | after | lost 74.1 | rival | 21+23=44 (2) | 33+30=75 (3) | 29+32=75 (4) | 38+32=87 (4) | 38+34=90 (4) | 34+32=80 (4) |
| 188 / 1  |  |  | player | 28+25=57 (1) | 29+37=70 (3) | 33+37=84 (4) | 30+38=83 (4) | 25+40=84 (4) | 17+40=65 (4) |
| 188 / 2 even | before | won 65.2 | rival | 28+23=51 (2) | 29+27=58 (3) | 36+31=72 (4) | 39+31=77 (4) | 44+31=83 (4) | 1+30=35 (4) |
| 188 / 2  |  |  | player | 27+25=57 (1) | 24+37=65 (3) | 28+39=73 (4) | 32+40=85 (4) | 24+43=79 (4) | 26+45=79 (4) |
| 188 / 2 even | after | lost 71.5 | rival | 28+23=51 (2) | 31+27=60 (3) | 41+31=78 (4) | 44+31=82 (4) | 53+31=92 (4) | 41+32=81 (4) |
| 188 / 2  |  |  | player | 27+25=57 (1) | 24+37=65 (3) | 28+40=75 (4) | 32+44=89 (4) | 33+49=102 (4) | 21+50=75 (4) |
| 188 / 3 raider | before | won 59.6 | rival | 23+22=48 (1) | 29+27=71 (3) | 26+33=75 (4) | 25+33=75 (4) | 29+33=83 (4) |  |
| 188 / 3  |  |  | player | 27+25=57 (1) | 24+37=66 (3) | 29+38=75 (4) | 31+40=81 (4) | 25+40=76 (4) |  |
| 188 / 3 raider | after | won 63.2 | rival | 23+22=48 (1) | 29+27=71 (3) | 32+32=79 (4) | 37+32=88 (4) | 48+35=102 (4) | 2+38=56 (4) |
| 188 / 3  |  |  | player | 27+25=57 (1) | 24+37=66 (3) | 28+39=76 (4) | 24+41=77 (4) | 20+43=85 (4) | 21+39=70 (4) |
| 219 / 906 elephant | before | won 57.1 | rival | 18+23=41 (2) | 33+28=76 (3) | 26+32=80 (4) | 19+32=72 (4) | 18+34=69 (4) |  |
| 219 / 906  |  |  | player | 27+25=57 (1) | 25+37=68 (3) | 30+39=74 (4) | 26+40=69 (4) | 30+42=77 (4) |  |
| 219 / 906 elephant | after | won 63.1 | rival | 18+23=41 (2) | 33+28=76 (3) | 23+32=76 (4) | 24+32=77 (4) | 42+33=97 (4) | 6+32=54 (4) |
| 219 / 906  |  |  | player | 27+25=57 (1) | 25+37=68 (3) | 26+38=72 (4) | 31+39=85 (4) | 31+40=91 (4) | 22+40=72 (4) |

| able | | result | side | 10 min | 20 min | 30 min | 40 min | 50 min | 60 min |
|---|---|---|---|---|---|---|---|---|---|
| 188 / 1 horse | before | won 31.1 | rival | 23+25=51 (2) | 37+32=79 (3) | 9+15=26 (3) |  |  |  |
| 188 / 1  |  |  | player | 28+31=61 (2) | 46+49=100 (3) | 53+49=117 (4) |  |  |  |
| 188 / 1 horse | after | won 31.9 | rival | 23+25=51 (2) | 38+32=80 (3) | 57+12=73 (3) |  |  |  |
| 188 / 1  |  |  | player | 28+31=61 (2) | 46+49=100 (3) | 59+49=128 (4) |  |  |  |
| 188 / 2 even | before | won 36.3 | rival | 22+27=52 (1) | 24+32=59 (3) | 29+12=41 (3) |  |  |  |
| 188 / 2  |  |  | player | 27+31=62 (2) | 15+49=69 (3) | 45+50=111 (4) |  |  |  |
| 188 / 2 even | after | won 37.5 | rival | 22+27=52 (1) | 24+32=59 (3) | 0+19=23 (3) |  |  |  |
| 188 / 2  |  |  | player | 27+31=62 (2) | 15+49=69 (3) | 27+50=85 (4) |  |  |  |
| 188 / 3 raider | before | won 33 | rival | 29+27=60 (1) | 37+31=79 (2) | 18+10=30 (4) |  |  |  |
| 188 / 3  |  |  | player | 19+31=51 (2) | 41+49=97 (3) | 35+49=86 (4) |  |  |  |
| 188 / 3 raider | after | won 37.5 | rival | 29+27=60 (1) | 43+31=85 (2) | 6+16=22 (3) |  |  |  |
| 188 / 3  |  |  | player | 19+31=51 (2) | 41+49=97 (3) | 26+49=85 (4) |  |  |  |

| idle | | result | side | 10 min | 20 min | 30 min | 40 min | 50 min | 60 min |
|---|---|---|---|---|---|---|---|---|---|
| 188 / 2 even | before | lost 21.5 | rival | 14+19=33 (2) | 15+19=36 (2) |  |  |  |  |
| 188 / 2  |  |  | player | 1+7=8 (1) | 0+0=0 (1) |  |  |  |  |
| 188 / 2 even | after | lost 21.5 | rival | 14+19=33 (2) | 19+19=40 (2) |  |  |  |  |
| 188 / 2  |  |  | player | 1+7=8 (1) | 0+0=0 (1) |  |  |  |  |

Easy, the same before and after:

| newcomer | | result | side | 10 min | 20 min | 30 min | 40 min | 50 min | 60 min |
|---|---|---|---|---|---|---|---|---|---|
| 161 / 3 raider | before | won 35 | rival | 10+14=24 (1) | 0+14=14 (2) | 4+11=15 (2) |  |  |  |
| 161 / 3  |  |  | player | 21+17=40 (1) | 24+17=43 (2) | 37+23=72 (3) |  |  |  |
| 161 / 3 raider | after | won 35 | rival | 10+14=24 (1) | 0+14=14 (2) | 4+11=15 (2) |  |  |  |
| 161 / 3  |  |  | player | 21+17=40 (1) | 24+17=43 (2) | 37+23=72 (3) |  |  |  |
| 188 / 1 horse | before | won 39 | rival | 10+14=24 (1) | 5+14=19 (2) | 1+14=17 (2) |  |  |  |
| 188 / 1  |  |  | player | 21+17=40 (1) | 22+17=41 (2) | 21+23=47 (3) |  |  |  |
| 188 / 1 horse | after | won 39 | rival | 10+14=24 (1) | 5+14=19 (2) | 1+14=17 (2) |  |  |  |
| 188 / 1  |  |  | player | 21+17=40 (1) | 22+17=41 (2) | 21+23=47 (3) |  |  |  |
| 188 / 2 even | before | won 38.4 | rival | 9+15=24 (1) | 14+15=33 (2) | 1+13=17 (2) |  |  |  |
| 188 / 2  |  |  | player | 21+17=40 (1) | 29+17=49 (2) | 29+23=57 (3) |  |  |  |
| 188 / 2 even | after | won 38.4 | rival | 9+15=24 (1) | 14+15=33 (2) | 1+13=17 (2) |  |  |  |
| 188 / 2  |  |  | player | 21+17=40 (1) | 29+17=49 (2) | 29+23=57 (3) |  |  |  |
| 219 / 4 builder | before | won 42.6 | rival | 9+15=24 (1) | 13+15=31 (2) | 8+14=25 (2) | 22+11=33 (2) |  |  |
| 219 / 4  |  |  | player | 21+17=40 (1) | 29+17=48 (2) | 36+23=71 (3) | 32+23=71 (3) |  |  |
| 219 / 4 builder | after | won 42.6 | rival | 9+15=24 (1) | 13+15=31 (2) | 8+14=25 (2) | 22+11=33 (2) |  |  |
| 219 / 4  |  |  | player | 21+17=40 (1) | 29+17=48 (2) | 36+23=71 (3) | 32+23=71 (3) |  |  |

| settler | | result | side | 10 min | 20 min | 30 min | 40 min | 50 min | 60 min |
|---|---|---|---|---|---|---|---|---|---|
| 188 / 1 horse | before | won 54.2 | rival | 9+14=23 (1) | 8+14=22 (2) | 15+14=38 (3) | 21+14=52 (4) | 6+14=29 (4) |  |
| 188 / 1  |  |  | player | 27+25=57 (1) | 27+37=69 (3) | 28+37=72 (4) | 27+37=71 (4) | 47+37=122 (4) |  |
| 188 / 1 horse | after | won 54.2 | rival | 9+14=23 (1) | 8+14=22 (2) | 15+14=38 (3) | 21+14=52 (4) | 6+14=29 (4) |  |
| 188 / 1  |  |  | player | 27+25=57 (1) | 27+37=69 (3) | 28+37=72 (4) | 27+37=71 (4) | 47+37=122 (4) |  |
| 188 / 2 even | before | won 49.4 | rival | 10+15=25 (1) | 13+15=32 (2) | 14+15=37 (3) | 22+16=53 (4) |  |  |
| 188 / 2  |  |  | player | 26+25=54 (1) | 27+37=68 (3) | 24+38=69 (4) | 27+39=74 (4) |  |  |
| 188 / 2 even | after | won 49.4 | rival | 10+15=25 (1) | 13+15=32 (2) | 14+15=37 (3) | 22+16=53 (4) |  |  |
| 188 / 2  |  |  | player | 26+25=54 (1) | 27+37=68 (3) | 24+38=69 (4) | 27+39=74 (4) |  |  |

## b) Memory

### How it was measured
`tools/tests/longmemory.cjs` (new): the real game in Chromium at 1280 x 720, Medium, seed 7, 6 times the normal speed, a computer plays the player's side, and the view goes round the whole map, near and far. Every 5 minutes of the game the rubbish is collected twice and then everything is counted. Speed 6 gives the same growth as the owner saw (1.9 to 2.9 GB); a match at normal speed was not measured. Both runs used the old rival, so that the two matches are the same one. There is no graphics card here: on a real one part of this lies in the card's memory.

Megabytes, before / after:

| Minute | JS heap | sheets | canvases | bitmaps | pictures | sound | all processes before | after |
|---|---|---|---|---|---|---|---|---|
| 0 | 27 / 27 | 201 / 56 | 160 / 161 | 3 / 3 | 172 / 172 | 30 / 31 | 1542 | 1412 |
| 5 | 32 / 33 | 188 / 59 | 438 / 393 | 15 / 3 | 174 / 174 | 65 / 69 | 1925 | 1691 |
| 10 | 34 / 34 | 206 / 63 | 548 / 490 | 7 / 22 | 177 / 177 | 66 / 70 | 2157 | 1840 |
| 15 | 35 / 36 | 267 / 84 | 598 / 537 | 37 / 32 | 177 / 177 | 77 / 78 | 2322 | 1983 |
| 20 | 37 / 36 | 298 / 91 | 631 / 502 | 17 / 12 | 177 / 177 | 74 / 75 | 2388 | 1934 |
| 25 | 38 / 37 | 305 / 93 | 677 / 591 | 25 / 24 | 177 / 177 | 74 / 78 | 2459 | 2040 |
| 30 | 39 / 37 | 326 / 104 | 816 / 733 | 42 / 7 | 200 / 200 | 105 / 105 | 2710 | 2271 |
| 35 | 39 / 39 | 323 / 103 | 826 / 730 | 34 / 24 | 200 / 200 | 100 / 99 | 2642 | 2254 |
| 40 | 39 / 39 | 344 / 109 | 826 / 685 | 7 / 10 | 200 / 200 | 99 / 98 | 2603 | 2192 |
| 45 | 40 / 40 | 429 / 134 | 931 / 836 | 34 / 36 | 224 / 224 | 100 / 96 | 2860 | 2456 |
| 50 | 39 / 39 | 437 / 137 | 796 / 659 | 33 / 31 | 209 / 209 | 74 / 74 | 2635 | 2162 |

Rain falls at minute 45 in this match, and both sides reach a new age: therefore the peak.

### What it was
Not a leak in the program's own objects: the JS heap stays at 27 to 40 MB. It was what is kept at hand for drawing:
- **The unpacked sheets of the figures.** With every age come new kinds of soldiers, each 8 to 38 MB unpacked for as long as one of them is on the map: 189 MB at minute 5, 437 at minute 50. More than half of that was the empty room round the figures.
- **Copies of pictures that were never let go**: wet walls and wet grass after the rain, puddles on dry land, outlines, the foam of rivers far away, rough pieces of ground where the fine one had long been there.

### What changed
- Sheets lie in folded squares of 64 points (`js/unfold.js`, `js/sheets.js`), about 28 percent of the size. A figure is unfolded in about a tenth of a millisecond when its picture is made. Checked on 223 sheets, every 8th: no point differs.
- Copies nobody has looked at for 40 to 80 seconds are let go (`js/lately.js`), and single figures after 20 seconds instead of 45. Puddles and wet grass go when the land is dry, foam 20 seconds after it was seen last.
- Loading a match saved at minute 45, three minutes later: 2.58 GB before, 2.09 after.

### Is anybody missing?
In the 50-minute run 115,660 figures were drawn. Four times a passing supply cart (part of the village traffic, not a unit of a player) was not there at once, because its sheet was still being fetched. The unchanged code shows the same in a short run (twice). Soldiers and villagers: nobody.

### Does it go on growing? Measured to minute 95
The save of minute 45 went on for 50 minutes more, with a rival that never marches for the end (`LOAD`, `LASTING=1`, `DUMP=1`), new code, MB:

| Minute | people | all processes | the page's process | JS heap | sheets | canvases, by Chromium's count | decoded pictures Chromium keeps | buffers and arrays | "unspecified" |
|---|---|---|---|---|---|---|---|---|---|
| 45 | 95 / 97 | 1843 | 1609 | 29 | 130 | 279 | 494 | 652 | 123 |
| 50 | 110 / 112 | 2264 | 1969 | 35 | 139 | 579 | 472 | 577 | 266 |
| 55 | 132 / 129 | 2308 | 2012 | 37 | 141 | 602 | 453 | 567 | 302 |
| 60 | 127 / 136 | 2302 | 2004 | 38 | 142 | 617 | 425 | 573 | 311 |
| 65 | 128 / 130 | 2353 | 2052 | 38 | 143 | 656 | 401 | 575 | 338 |
| 70 | 144 / 142 | 2329 | 2027 | 40 | 143 | 672 | 373 | 598 | 309 |
| 75 | 165 / 149 | 2465 | 2159 | 39 | 142 | 766 | 369 | 588 | 365 |
| 80 | 172 / 190 | 2507 | 2198 | 39 | 143 | 807 | 340 | 602 | 367 |
| 85 | 158 / 147 | 2545 | 2236 | 42 | 143 | 816 | 369 | 595 | 374 |
| 90 | 178 / 190 | 2420 | 2110 | 39 | 143 | 735 | 365 | 568 | 358 |
| 95 | 162 / 179 | 2404 | 2095 | 41 | 143 | 693 | 353 | 618 | 335 |

**It levels off in this one run.** From minute 50 to 85 it grows by 280 MB while the kingdoms grow from 110 to about 170 people; then it falls again, and at minute 95 it is 140 MB above minute 50. The highest point was 2.55 GB. Nobody was missing in 227,665 drawn figures.

### What the growth is, and what the counters did not show
Chromium's own account (its memory dump) of the page's process. At minute 95, of 2,095 MB:

| Part | MB at minute 50 | MB at minute 95 | Did our counters show it? |
|---|---|---|---|
| canvases | 579 | 693 | yes (566 and 672) |
| buffers and arrays: sheets, unpacked sound, files of pictures | 577 | 618 | partly |
| pictures Chromium has decoded and keeps for itself | 472 | 353 | no, only the pictures themselves |
| ordinary memory that Chromium itself calls "unspecified" | 266 | 335 | no, apart from about 30 MB of bitmaps |
| V8 with its code, and the page's own objects | 84 | 110 | the heap, yes |
| given back by the program but still held (broken into pieces) | 16 | 41 | no |

So between 600 and 740 MB were never in our counters: the decoded pictures, which fall, and the "unspecified" part. What lies in that one **I could not find out**: the dump has no name for it. It rises with the canvases, from 123 MB at minute 45 to 374 at minute 85, and falls again with them, so it behaves like something that belongs to them and not like a leak. Memory broken into pieces plays no great part.

The part that can be named is **more of the map seen, more people and more kinds of them**: canvases go from 160 MB at the start to between 570 and 810 MB. The largest parts at minute 95 are the painted ground (299 MB), the figures (86 + 65 MB) and the pictures of water (38 MB).

### Is there a cheap bound left?
I found none without a price; each of these already has one: the ground 400 coarse pieces (230 on a phone) and only as many fine ones as the view and its surroundings need, the two stores of smaller pictures (render.js:791 and :806) 96 MB each, single figures (sprites.js:309) 20 seconds without use. The step at minute 50 in the lead's run (render.js:791, 1017 to 1710 pieces) is that store filling up: here it swings between 157 and 2,065 pieces, and is never more than 42 MB. Keeping fewer pieces of ground would save up to about 100 MB, but after a jump on the map the ground would be blurred for a moment. I left that as it is.

### Time in a frame
172 soldiers of twelve kinds, elephants among them, fight in the middle of the picture for 40 seconds; old and new code in turn, three times each, on a quiet machine without a graphics card. Milliseconds:

| | drawing, average | whole frame, average | 99 of 100 frames under | longest frame |
|---|---|---|---|---|
| before | 12.1, 12.4, 12.0 | 23.9, 24.5, 24.1 | 72, 76, 70 | 156, 212, 207 |
| after | 11.1, 12.5, 12.6 | 22.8, 24.7, 27.4 | 72, 71, 74 | 162, 176, 145 |

The differences are as large as those between two runs of the same code: the folding does not show in the frame times. The last run of the new code had the highest average (27.4), with drawing hardly longer; three runs are too few to rule out a difference of a millisecond or two.


## c) Screen

### Names on the maps
- Small map: 13 pixels at 1280 x 720 instead of 11, 15 at 1920 x 1080, 19 at 2560 x 1440. It was 11 everywhere, although the small map grows with the screen.
- Names over places in a battle, and what lies under a resting mouse: 15 percent larger at 1280 x 720. At 1920 and 2560 as before.
- Names of the battles on the map of a campaign: 17 pixels instead of 15 on small screens; the line under the title 15 instead of 13. **Rivers, hills and towns** are painted into the sheets. `tools/blender/campsmall.py` writes each of the 18 sheets once more with these names 1.2 to 1.36 times as large (2.5 MB together), and the game takes them below about 1500 points of width. All 18 were looked at: no name lies on another. The map with all campaigns has no room for larger names at 1280 x 720 (they would lie on each other), so it is unchanged. At 1920 x 1080 the sheet of Shivaji Maharaj is the same as before, point for point.

Pictures: `labels_1280.jpg`, `labels_sizes.jpg`, `labels_campaign_map_1280.jpg`.

### Puddles
They looked like mist because their edge faded out and because white clouds stood in them. Now the edge is sharp, the sky in them is almost even, the far bank throws a dark line on the water, and along the near bank runs a thin broken line of light (`js/puddles.js`; `js/ground.js` needed no change). What is mirrored still stands still.

Pictures, same place and weather: `puddles_near.jpg`, `puddles_rain.jpg`, `puddles_sun.jpg`.

### The weakest portraits
`weak_portraits.jpg`: 15 entries of the 101, each with a reason. Mostly machines and elephants, which turn into brown or grey patches at 44 pixels. Nothing was changed; the owner decides.

`weak_portraits_persons.jpg`: the 12 weakest of the 135 portraits of persons. The clearest faults: the head shows through the turban of three men, and on many portraits two small skin-coloured splinters come through the shirt. `assets/busts` holds older small pictures that no script of the game uses.

## Tests
All on the unchanged code and on the new code. **No test failed, before or after.**

| Test | Before | After |
|---|---|---|
| improve, saves, older, freedom, campaign, foe_village, goon, losing, press, people (.mjs) | passed | passed |
| memory, clicks, names (.cjs) | passed | passed |
| open_match, 4 matches of 50 minutes (computer against computer, by the older rules) | went through | the same, number for number |
| balance, newcomer on Medium, seeds 11 and 12 | won at 48 and 55 | won at 51 and 49 |
| balance, newcomer on Easy, seed 11 | won at 38.8 | the same, number for number |
| campmap.cjs, its part `sizes`, at 1280 x 720 (a size it does not ask for) | 19 faults | the same 19: names of campaigns touch objects, and the panel lies 2 points over the paper |

- **Old saves:** a match saved by the unchanged code at minute 45 was loaded with the new code and played on for 50 minutes. `saves` and `older` pass.
- The long tests ran on the final code. After them only the report was written.

## Open, or not tested
- No person has played the new Medium.
- No real graphics card, no phone, no Windows or Mac app was measured.
- The memory comparison before and after was made with the old rival in both, so that both matches are the same one. The run to minute 95 used the new one.
- The passing supply carts can be missing for a moment when they first appear (as before).
- `tools/stamp.py` has to be run after the branches are joined.

