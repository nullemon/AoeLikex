# The first twenty minutes, looked at strictly

What annoys or bores a player of the great games of this kind, worst first. Eleven points are mended: the first ten are online (98127b82), the eleventh is `feel_9.patch`. The proposals are built too, see below.

**How it was played.** By real mouse events, silent, with a picture every half minute: seventeen matches of Single Player up to 20 minutes (Mewar, Kaveri, Odisha and Punjab, Easy and Medium, a newcomer and a good player), and the building time of two battles (Kolhapur on Medium, Kanchi on Easy). The newcomer clicks once in 1.7 seconds, the good player about twice a second. What they decide comes from the practice players (`levels_play.mjs`), so this shows how the game feels to a hand and not what a person would think of. `tools/tests/first20_eye.js` counts once a second: villagers without work, blows without an answer, men who run far, lines on the screen. The first eight matches were on 3e68cb7e (four with the first mends), the next four on a65a7d3e with the first ten mends except the last wording of point 6, and five on the widest land (219), the last of them with point 11 too.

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

11. **A used-up grove left up to 14 villagers standing, and the advice was wrong.** Odisha, wide land, newcomer, 10:02: 13 of 17 stand idle, 2,990 food and 40 wood lie in store, and the game says "Build Rice Fields for more food", which nobody can pay with 40 wood. Now they go to other work by themselves, and one line stands in the News. The same match with a first form of this mend: nobody idle from minute 4 to 16. `feel_9.patch` (js/game.js, js/tidings.js), test `used_up.mjs`. ![](look20/6_thirteen_idle.jpg)

## The proposals, now built

Each is one small patch in tools/jobs/mends, to be applied in this order.

| Patch | What the player gains | Test |
|---|---|---|
| `feel_9` | A used-up grove or heap leaves nobody standing. The villagers go to the same good within 20 steps, else to the good of which least is in store within 14. One line in the News | `used_up.mjs`: 16 of 16 |
| `feel_10` | The rival no longer builds his hall again before the player's eyes: only when no soldier was within 16 steps for 20 seconds | no test of its own |
| `feel_11` | The guards of the town come back after 13 steps when the raiders ride away; it was 27 to 29 | `chase.mjs`: 8 of 8 lands |
| `feel_12` | The House button shines softly while there is no room | `two_lines.cjs` |
| `feel_13` | One wording for the limit of 60 | |
| `feel_14` | Two lines at once, the third waits. An answer to a click comes at once, an alarm takes the place of a plain line. What waited more than 12 seconds stands only in the News, if it belongs there | `two_lines.cjs` |
| `feel_15` | Improvements in the battles with a village, so that the heaps can be spent while waiting: half as dear again, four at most | `battle_gains.mjs` |
| `feel_16` | The last hidden houses are shown on the small map also when the rival has begun a new hall somewhere | `last_houses.mjs` |

**The enemy's answer to the improvements** (`feel_15`): as soon as two are bought, six more men come on Medium and twelve on Hard. A battle does not know which wave is its last, so they come with his next men. If none come for three minutes, they stand near his camp. Falling Beam, Water Engine and Great Capital are not offered, because they do nothing in a battle.

Six battles (Tarain, Khatoli, Kolhapur, Vatapi, Haldighati, Palkhed), seeds 1 to 4, practice players who buy weapons and coats when the army stands:

| Player and level | Won without | Won with | Own fallen | Enemies fallen |
|---|---|---|---|---|
| slow, Medium | 24 of 24 | 24 of 24 | 45, now 39 | 88, now 96 |
| good, Hard | 22 of 24 | 23 of 24 | 63, now 63 | 102, now 112 |

In Kolhapur and Palkhed only the stable trains, so the practice player buys one improvement and the enemy does not answer.

## Looked at and found good

- Villagers do not block each other: 14 at one gold mine find their places, and nobody walked on the spot.
- Loads are short: half of them take 2 to 3 seconds in a match and 6 in a battle.
- The warning of an attack comes about 40 seconds before the enemy is at the town.
- "Trees stand in the way" and "Rocks stand in the way" name the reason where one builds.

## The big lands

- **The way to the enemy is not too long.** On foot 31 to 48 seconds on the small land, 38 to 57 on the middling one, 41 to 62 on the wide one; on horse 19 to 39. In 55 battles with a village the enemy's camp lies 62 to 184 steps from the hall, by my reckoning from the pace of the men half a minute to 80 seconds; the longest are Gogunda (184) and the stone from the hills (175). (`biglands.mjs`, `bigbattles.mjs`; the time in the battles is reckoned, not walked.)
- **People find gold, stone and food.** On all eight lands and in all three sizes some of each good is in sight at the start. Little wood stands near the hall only at Chakan and Ahmednagar, and there 1,000 lies in store at the beginning.
- **Between minute 5 and 15 the good player always has something to do,** the newcomer has a lull: the first blow fell for him between 11:49 and 15:36 and the next age came at about 15 minutes, with up to three minutes without any word from the game. The good player had his first fight at about nine minutes and never more than 93 seconds of silence. A small thing to find on the land around minute 7 to 10 (a proposal) would fill it.

## What this does not show

- "Armies that arrive one by one" was measured (the last man 4 to 115 steps behind), but the practice player sends new men after the army one by one. So it says little about the game.
- The brown clouds round the houses in the pictures come from the test, which draws few pictures. They are not a fault of the game.
- Not looked at: a phone, the other four lands by mouse, more than one rival, and whether small pictures can be told apart.

## The levels, with and without the mends

Practice players of `levels_play.mjs`, seeds 1 to 6 each, on a65a7d3e.

| Player, level, land | Without | With |
|---|---|---|
| newcomer, Easy, Odisha | won 6 of 6 | won 6 of 6 |
| newcomer, Medium, Mewar | won 0 of 6 | won 0 of 6 |
| newcomer, Medium, Kaveri | won 0 of 6 | won 0 of 6 |
| ordinary, Medium, Punjab | won 4 of 6 | won 3 of 6 |

The mends do not make the matches easier or harder as far as six seeds can show. But **the newcomer lost all twelve matches on Medium,** with and without the mends, after 27 to 36 minutes. That is beyond the first twenty minutes and I changed nothing there.
