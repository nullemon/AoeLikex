# The first twenty minutes, looked at strictly

What annoys or bores a player of the great games of this kind, worst first. Ten points are mended (one small patch each), seven are proposals.

**How it was played.** By real mouse events, silent, with a picture every half minute: twelve matches of Single Player up to 20 minutes (Mewar and Kaveri, Easy and Medium, a newcomer and a good player), and the building time of two battles (Kolhapur on Medium, Kanchi on Easy). The newcomer clicks once in 1.7 seconds, the good player about twice a second. What they decide comes from the practice players (`levels_play.mjs`), so this shows how the game feels to a hand and not what a person would think of. `tools/tests/first20_eye.js` counts once a second: villagers without work, blows without an answer, men who run far, lines on the screen. The first eight matches were on 3e68cb7e (four with the first mends), the last four on a65a7d3e with all mends except the last wording of point 6.

## Mended

1. **The flag of the hall on trees gave no work.** Every new villager walked there and stood idle, for all four goods on all eight lands. A line in `js/game.js` (rally) stood before the wrong `else`, since 429ffeab. It is online already. Test: `rally.mjs`. ![](look20/1_flag.jpg)

2. **In a battle the army is full long before the enemy comes, and nobody says so.** Kolhapur: full in the tenth minute of 20:48 with the mouse, at 6:42 with a quick practice player. Kanchi on Easy: full after 8 minutes, and then about 20 minutes of waiting while 2,400 food and 2,600 wood pile up. Now it is said once: "The army is as large as it can be. Whoever does not want to wait presses “The army is ready”." `feel_7.patch` (js/missions/village.js). The waiting itself stays: see proposal 1. ![](look20/2_waiting.jpg)

3. **Soldiers sent at a building let themselves be killed.** The game even told the player that they do not fight back. Now whoever is struck from near answers, together with those beside him, and then goes on with the building. Elephants and engines go on striking the building. Six against four spearmen at a house: before, six swordsmen lost 1 and killed nobody, and archers and horsemen lost all 6 and killed nobody. Now all four spearmen fall for 0, 3 and 2 men. Open matches only. `feel_3.patch` (js/game.js), test `strike_back.mjs`. It helps the player, so whoever sets the levels should know of it.

4. **Two quick clicks on two different people chose everybody of that kind.** Whoever quickly picked three archers with Shift got all archers on the screen. A double click now needs the same person or the same place. `feel_2.patch` (js/input.js), test `two_clicks.cjs`: 7 chosen before, now 1, and 2 with Shift.

5. **A builder without earlier work stood idle beside his house.** He now goes to the nearest work within twelve steps, to the good of which least is in store. Whoever had work goes back to it as before. Not in the middle of a battle. If nothing lies within twelve steps he still waits, as here at a watchtower. `feel_4.patch` (js/game.js), test `builder.mjs`. ![](look20/4_builder.jpg)

6. **Goods heap up, and nobody says what to do with them.** A newcomer had 4,000 food and little wood. Now, twice at most: "Much food is in store, and little wood. Send some villagers from food to wood." From the Nagar Age on it names the Market, and never before, because the Market cannot be built earlier. Two older lines that could name a Market too early are mended with it. `feel_6.patch` (js/tidings.js), test `heaps.mjs`.

7. **"The Royal Hall of Nagda is destroyed. Strike now" came five times in less than three minutes,** twice on the screen at once: also when only a new foundation fell. Now only when a finished hall falls. `feel_5.patch` (js/tidings.js). ![](look20/3_hall_twice.jpg)

8. **"Your soldiers are under attack" while one looks at that very fight.** 20 times in four matches. Now it stands only in the News when the fight is on the screen. For buildings, and for fights elsewhere, it is said as before. The conch is unchanged. `feel_8.patch` (js/main.js).

9. **A click that slips by 8 pixels chose nothing** and dropped what was chosen. Now up to 14 pixels are a click. `ease_slip.patch` (js/input.js).

10. **Tents and halls that train nobody offered a gathering point.** The button is gone there. `ease_tents.patch` (js/ui.js).

## Proposals, nothing changed

1. **Something to do in the long building time.** The army is full after 7 to 10 of 20 minutes. Best, I think: offer the improvements of the open matches in the battles too, so that the heaps can be spent. It makes the player stronger and needs new trials. Otherwise a higher limit of people, or a shorter time.
2. **A used-up grove leaves up to 14 villagers standing.** The message says what to do, but it came up to three times in a match. They could go to the nearest other work by themselves, as the builders do now. I left it because some players want to decide this themselves. ![](look20/5_stone_out.jpg)
3. **The rival builds his hall again in the middle of the fight,** and it falls again and again. He should wait until no soldiers of the player stand near (js/ai.js).
4. **Defenders run 18 to 20 steps after raiders who are already leaving.** They come back by themselves. 12 to 14 steps would be enough.
5. **The newcomer stands without room for about 220 of 1,200 seconds.** The message comes in time. The House button could shine while there is no room.
6. **Two wordings for the limit of 60** (js/main.js and js/input.js). One is enough.
7. **Three lines on the screen at once** for 30 to 110 seconds of a match. That is bearable, but two would be calmer.

## Looked at and found good

- Villagers do not block each other: 14 at one gold mine find their places, and nobody walked on the spot.
- Loads are short: half of them take 2 to 3 seconds in a match and 6 in a battle.
- The warning of an attack comes about 40 seconds before the enemy is at the town.
- "Trees stand in the way" and "Rocks stand in the way" name the reason where one builds.

## What this does not show

- "Armies that arrive one by one" was measured (the last man 4 to 115 steps behind), but the practice player sends new men after the army one by one. So it says little about the game.
- The brown clouds round the houses in the pictures come from the test, which draws few pictures. They are not a fault of the game.
- Not looked at: a phone, other lands, more than one rival, and whether small pictures can be told apart.

## The levels, with and without the mends

Practice players of `levels_play.mjs`, seeds 1 to 6 each, on a65a7d3e.

| Player, level, land | Without | With |
|---|---|---|
| newcomer, Easy, Odisha | won 6 of 6 | won 6 of 6 |
| newcomer, Medium, Mewar | won 0 of 6 | won 0 of 6 |
| newcomer, Medium, Kaveri | won 0 of 6 | won 0 of 6 |
| ordinary, Medium, Punjab | won 4 of 6 | won 3 of 6 |

The mends do not make the matches easier or harder as far as six seeds can show. But **the newcomer lost all twelve matches on Medium,** with and without the mends, after 27 to 36 minutes. That is beyond the first twenty minutes and I changed nothing there.
