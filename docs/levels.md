# Easy, Medium, Hard in the open match (26 December)

The owner: "Easy, medium, Hard modes should be there, easy should be easy and more resources like gold/stone, etc and wood and food ... but in any difficulty you should be able to win if you are good."

The middle level reads **Medium** on the screen. Its key in code, in saved games and in the tests is still `standard`.
The battles of the campaigns are not touched by any of this: they keep their own numbers.

## What each level is

| | Easy | Medium | Hard |
|---|---|---|---|
| Stock at the start (food, wood, stone, gold) | 400, 400, 250, 150 | 250, 250, 150, 0 | 250, 250, 150, 0 |
| Villagers at the start | 9 | 7 | 7 |
| Fruit, stone and gold within 15 tiles of the hall | hold half as much again (300, 525, 900) | 200, 350, 600 | 200, 350, 600 |
| One more gold rock and one more stone rock | yes, 7 tiles from the hall, in sight at once, on the way to the other rocks | no | no |
| Deer | one more herd of four, 11 tiles from the hall | as the land gives | as the land gives |
| A rice field holds | 500 food | 400 | 400 |
| The rival (`LEVELS` in `js/ai.js`, not changed) | 14 villagers, first comes at 13:30 with 4 men, leaves after two buildings, never walls | 20 villagers, two small visits (9:20, 13:50), then armies of 19 and more, walls | 30 villagers, first army of 20 from 7:10, riders after villagers from 8:00, walls, up to 160 people |

The player's side is `GIFT` in `js/levels.js`; the rival gets none of it, on any level. `tools/tests/levels.mjs` checks every line of the table on five lands.

## What the computer has that a player has not

It pays the same prices, works at the same speed, starts with the same stock and the same seven villagers, and gets no goods as a gift on any level. That was so before, and it was checked again in `js/game.js`, `js/ai.js`, `js/market.js`, `js/improve.js`: there is no line that gives side 1 anything.
What it does have:

1. **It knows where the player's town is.** So does the player: the first screen names the rival, and the two towns always lie across the land from each other. Keep.
2. **Its marching armies and its riders pick targets from the whole list of the player's people and buildings**, seen or not (`nearest()` in `js/ai.js`). On Medium and Hard three or four riders go for villagers who work far from the hall, wherever they are. This is the one piece of sight through the fog. A wall, a tower beside the far storehouse or a few spearmen answer it, so it can be overcome; it could be made honest (only villagers its men have seen) in about five lines. Kept for now, named here.
3. **It finds stone, gold and wood up to 46 tiles from its hall without having looked**, and builds a storehouse there; the player must send somebody to look before he can build on dark ground. Keep: it saves the computer a scout, not goods.
4. **It never forgets and has as many hands as it needs**: it thinks every 2.2 s (Easy), 1.2 s (Medium), 0.7 s (Hard) and gives all its orders at once. This is what "Hard" is.
5. **Its villagers run into the hall together** when one of them is struck. The player has the bell on the Royal Hall for the same thing.
6. Which soldiers the enemy has it knows only from what its own people have seen. No advantage.

Nothing was removed. Hard has no hidden gift.

## Practice players

`tools/tests/levels_play.mjs`: three kinds of people against the computer. They use the orders the mouse gives and nothing else. Each is the computer's own town-building with three things changed: a **hand** (orders a second; what it has no hand for is not ordered; while its men fight, the fight comes first), **eyes** (it attacks only what the player's fog has shown) and a **head** (what it thinks of, and when).

| | newcomer | ordinary | good |
|---|---|---|---|
| orders | one in 3 s | two in 3 s | five in 3 s |
| villagers | 16, later 22 | 24, later 36 | 36, later 60 |
| houses | only after 25 s at the limit | 6 s late | in time |
| barracks | from minute 4 | from 2:30 | from 1:30 |
| towers, wall | one tower late | two towers | towers, a wall from minute 7 |
| counters, improvements, market, scout | none | counters, improvements, market | all |
| marches | from minute 15 with 14 | from minute 10 with 16 | from minute 8 with 22 |

They are not people. They are weakest at the end of a long match: they hoard wood, run short of gold and do not bring a won match to its end.

## What was played (20 matches, lands Ganges and Mewar, seeds 1 to 4, map 128, limit 55 minutes)

The plan was 4 lands and 4 seeds for each cell. The machine was too loaded: only two lands were played, and four of the nine cells have no match with the players as they are now.

| level, player | won | lost | no end | wiped before minute 15 | length | Nagar Age, third age, fourth age |
|---|---|---|---|---|---|---|
| Easy, newcomer | 4 of 4 | 0 | 0 | 0 | 36 to 47 min | 15, 26, never |
| Medium, newcomer | 0 of 4 | 4 | 0 | 0 | 26 to 29 min | 15, never |
| Medium, ordinary | 0 of 4 | 2 | 2 | 0 | 34 to 55 min | 10, 18, 25 |
| Hard, ordinary | 0 of 4 | 3 | 1 | 0 | 23 to 55 min | 11, 18, 25 |
| Hard, good | 4 of 4 | 0 | 0 | 0 | 20 to 29 min | 8, 14, 19 |

Not played with these players: Easy ordinary, Easy good, Medium good, Hard newcomer. With an earlier, simpler set of players (one match each or two, Ganges): Easy ordinary and good won, Medium good won in 25 minutes, Hard newcomer was wiped at minute 9 to 11.

Easy before and after the change, newcomer, seed 1: Ganges 48 min, now 36; Mewar 46, now 47; Kaveri 40 and Punjab no end in 55 minutes before (not played after).

What this shows and what it does not:
- **Easy**: the newcomer won all four and was never in danger before minute 15. The rival's first visit is four men at minute 13 to 16. Four matches are too few for "5 of 6".
- **Hard can be won**: the good player won 4 of 4. That is more than the goal of "one in three"; Hard may be too mild for a really good player, or the practice player may be better than its name. Not changed.
- **Medium is not proven.** The ordinary practice player won none of four. In the matches without an end it was ahead (killed 328, lost 289; the rival had one soldier left at minute 36) and did not finish: it had 5000 wood and no gold. That is the practice player's fault, but the goal "wins half to two thirds" is not shown, and no number of the level was changed for it.
- The newcomer loses on Medium every time, about minute 28, when the first real army (19 men) comes. The goal said "sometimes".

## For the battles that begin with a start kit

`RULES` in `js/levels.js`, with `stockOf`, `quietOf`, `forceOf`: one rule for every battle, used by none yet.

| | Easy | Medium | Hard |
|---|---|---|---|
| goods at the start | half as much again | as the battle says | four fifths |
| villagers | two more | as the battle says | as the battle says |
| quiet time before the enemy comes, and between his marches | 1.4 times | as the battle says | three quarters |
| size of what he sends | three quarters | as the battle says | 1.2 times |

These four numbers are a first proposal and are not measured: no battle uses them yet.
