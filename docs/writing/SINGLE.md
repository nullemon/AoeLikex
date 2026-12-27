# Single Player against the computer: is it winnable, and does it end?

**Yes, with `single_balance.patch`: a slow newcomer wins against every character on every land, nobody wins without orders, and every match measured to its end is decided. Without the patch, 12 of 60 matches on Medium were still open after an hour.**

What was wanted, and what was measured:

| Wanted | Without the patch | With the patch |
|---|---|---|
| Medium: the newcomer wins at least 1 of 3 for every character and land | yes (48 of 60 won, 12 open) | yes, at least 2 of 3 (58 of 60 won, 2 lost) |
| Easy: at least 2 of 3 | yes (53 of 60 won, 1 lost, 6 open) | yes (59 of 60 won, 1 lost) |
| Nobody without orders wins, on any level | yes (30 of 30 lost) | yes (30 of 30 lost) |
| First blow on Medium not before minute 7 | yes, minute 8.5 at the earliest | the same |
| Two kingdoms: no match hangs open for an hour | **no**, 18 of 120 | 4 of 120 pass the hour; they end at 65, 69, 72 and 91 minutes |
| Three and four kingdoms on Medium | **no**, 20 of 36 still open after 100 minutes | 34 won, 2 lost; 4 pass the hour, the last ends at 69 minutes |
| Places on all lands, in all sizes | 80 of 80 good | 80 of 80 good |

**How far to trust it.** The newcomer is a practice player (`tools/tests/levels_play.mjs`: one order in three seconds, late houses, no walls, no improvements), not a person. Three seeds for each cell show a direction, not an average. The matches "without" were played on 0eccc5b2 and "with" on 4d189223, so the small mends between the two are in the difference as well; the matches with three and four kingdoms were compared on the same version. "Without" stopped at 60 minutes for two kingdoms: how those 18 would have ended is not known.

## With the patch: matches won out of three

In brackets the minute in which each of the three seeds ended. First blow: the earliest minute in which anything of the player's was struck.

### Medium

| Character | Mewar | Punjab | Kaveri | Godavari | First blow |
|---|---|---|---|---|---|
| Even-handed | **3** (20, 35, 48) | **3** (36, 24, 28) | **3** (42, 24, 30) | **3** (29, 26, 25) | 9.9 |
| Raider | **3** (24, 22, 50) | **3** (43, 24, 24) | **3** (37, 32, 28) | **3** (25, 29, 25) | 8.5 |
| Builder | **2** (30, 69, lost 91) | **3** (51, 29, 38) | **3** (48, 35, 32) | **3** (34, 30, 32) | 15.3 |
| Horse lord | **3** (26, 25, 31) | **3** (26, 29, 30) | **2** (lost 72, 32, 31) | **3** (36, 30, 26) | 9.8 |
| Elephant lord | **3** (24, 47, 30) | **3** (36, 26, 29) | **3** (47, 34, 34) | **3** (28, 26, 31) | 10.9 |

### Easy

| Character | Mewar | Punjab | Kaveri | Godavari | First blow |
|---|---|---|---|---|---|
| Even-handed | **3** (25, 65, 30) | **3** (56, 53, 54) | **3** (40, 51, 32) | **3** (26, 27, 26) | 14.1 |
| Raider | **3** (30, 51, 31) | **3** (48, 32, 41) | **3** (38, 46, 29) | **3** (26, 30, 27) | 11.6 |
| Builder | **3** (34, 34, 33) | **3** (30, 38, 33) | **3** (31, 36, 36) | **3** (34, 30, 30) | 16.2 |
| Horse lord | **3** (37, 31, 30) | **3** (52, 33, 40) | **2** (32, lost 36, 31) | **3** (31, 32, 29) | 14.0 |
| Elephant lord | **3** (26, 30, 33) | **3** (39, 29, 33) | **3** (34, 51, 36) | **3** (31, 32, 31) | 16.2 |

## Without the patch, for comparison

### Medium

| Character | Mewar | Punjab | Kaveri | Godavari | First blow |
|---|---|---|---|---|---|
| Even-handed | **2** (24, 36, open) | **3** (32, 38, 30) | **3** (52, 25, 29) | **3** (26, 26, 24) | 9.9 |
| Raider | **2** (24, 22, open) | **2** (open, 26, 24) | **3** (41, 31, 28) | **3** (25, 29, 25) | 8.5 |
| Builder | **1** (40, open, open) | **1** (open, 33, open) | **2** (open, 32, 31) | **3** (38, 28, 35) | 15.3 |
| Horse lord | **3** (29, 26, 47) | **3** (26, 29, 30) | **2** (open, 27, 32) | **3** (27, 29, 33) | 9.8 |
| Elephant lord | **2** (37, open, 39) | **2** (open, 25, 34) | **2** (open, 36, 50) | **3** (32, 26, 33) | 10.9 |

### Easy

| Character | Mewar | Punjab | Kaveri | Godavari | First blow |
|---|---|---|---|---|---|
| Even-handed | **2** (26, open, 29) | **2** (53, open, 45) | **2** (39, open, 34) | **3** (39, 28, 29) | 14.0 |
| Raider | **2** (30, open, 30) | **3** (47, 32, 43) | **3** (38, 41, 29) | **3** (29, 28, 27) | 11.6 |
| Builder | **3** (37, 38, 35) | **2** (36, 32, open) | **3** (32, 31, 32) | **3** (40, 27, 33) | 16.2 |
| Horse lord | **3** (36, 31, 30) | **2** (open, 33, 46) | **2** (33, lost 40, 30) | **3** (32, 33, 31) | 14.0 |
| Elephant lord | **3** (38, 32, 32) | **3** (39, 32, 34) | **3** (33, 43, 36) | **3** (32, 30, 31) | 16.2 |

## Still not good, worst first

1. **Builder in Mewar, Medium, seed 3:** decided only at 91 minutes, and lost. The newcomer stayed in the first age, had no gold and could not even take a town without soldiers.
2. **Three against you alone** (Medium, four kingdoms, "against") is the hardest match: 4 of 6 won, 2 lost at 67 and 69 minutes.
3. **Horse lord in Kaveri** is the only land and character with a defeat on both levels: Medium seed 1 (72 minutes), Easy seed 2 (36 minutes).
4. **Hard is hard for an ordinary player:** 0 of 15, lost between minutes 25 and 35. The patch does not touch Hard. No wish was given for it, so I only report it. On Medium the same player wins 15 of 15, in 14 to 20 minutes.

## Why matches hung

- On Medium the rival's kingdom follows the player's and is held at 26 people against a small one. About 20 of them are villagers, so it never had the 15 soldiers it needs for a march. It sat behind its towers, mended them after every attack, and the player's small troops fell there one after another.
- A rival whose hall had fallen built a new one and had 19 villagers again a quarter of an hour later.

## What the patch changes

`js/ai.js` and `js/rivals.js`, only in Single Player on Easy and Medium:

- **From minute 30**, against a kingdom of fewer than 70 people, the rival replaces nobody, mends nothing and builds only what it needs.
- **Once its hall has fallen** it keeps to 8 villagers at most, even when a new hall stands.
- **After an hour** (Medium; before: 70 minutes) it grows again and comes with all it has. If its hall has fallen, a quarter of an hour later.
- **The Builder on Easy** marches with 5 men and one more each time (before: 7 and two more).

`tools/tests/levels_play.mjs`: the practice player knew only the first rival and went on searching its ruins when it had fallen. It now looks for the next one. My first numbers for three and four kingdoms (27 of 36 open) came partly from that; the ones above are measured anew.

## Checked

- The 69 battles are the same with and without the patch: `single_course.mjs` over 5 minutes each, and again over 1 minute each with `js/ai.js` running in every battle.
- `single.mjs` without arguments: all 12 checks good, as before.
- No blow at a friend in any match with three or four kingdoms.

## Not run

- The parts `speed`, `same` and `grow` (not asked for).
- Limits of 100 and 300 people, rich stores, later ages at the start, and the other two sizes of land, except for the places. The lands Ganges, Narmada, Odisha and Tungabhadra were not played by the newcomer against one rival.
- No match with a real mouse; those are in PLAY-OPEN.md, played without this patch.

## Second part: Hard, and long matches (`single_hard.patch`, `single_long.patch`)

All above is the state with `single_balance.patch` alone. "able" gives 60 orders a minute, "good" 100.

| Level | Player | Won | Lost | Open |
|---|---|---|---|---|
| Hard | ordinary | 0 of 20 | 19 | 1 at 80 minutes |
| Hard | able | 52 of 60 | 8 | 0 |
| Hard | good | 55 of 60 | 4 | 1 at 80 minutes |
| Medium | newcomer | 60 of 60 | 0 | 0 |
| Easy | newcomer | 60 of 60 | 0 | 0 |

These were measured with `single_hard.patch`. Hard stays exactly as it is, by decision.

**Limits of 100 and 300 people, rich stores, ages 2 to 4 at the start, both other sizes of land** (120 matches, before `single_long.patch`): Easy and Medium 80 of 80 won, Hard 32 of 40 won and 8 lost, none hangs.

Found there, and mended by `single_long.patch`:

- A player who does nothing was still alive after 60 minutes against the Builder and the horse lord on Medium, with the third age and rich stores. Now lost at 61.6 and 62.6 minutes.
- With a limit of 100 people the player could not reach the next age: it waited in the queue behind two villagers for whom there was no room. The game now says so and how to get out of it (js/tidings.js), and the computer clears its own queue.

Repeated with `single_long.patch`, 106 matches against one rival: Easy 51 of 51, Medium 35 of 35, Hard good 8 of 10, able 1 of 4 and ordinary 0 of 2 (the Hard ones are mostly those that had gone badly before), idle lost 4 of 4.

Not run with `single_long.patch`: the full 60 matches on Hard with the good player. The 69 battles are the same with and without it.
