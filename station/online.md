# NOT GOOD: two battles sometimes begin without one of their buildings (Salher, Raichur). Everything else that was run passed.

Tested: `claude/wizardly-curie-rkbddg` at `3415fb8`, no patch, 27 December 2026. This is the yardstick for the other entries.
101 runs of the node tests, 8 at a time, below normal priority, 9 minutes. 99 passed, 2 failed. Browser test passed.

## What failed

Both in `node tools/tests/seeds.mjs` (20 random starts of each battle). **Fails always**: run once more alone, the same seeds failed in the same way. There is no patch, so it is a fault of the present game.

| Battle | What differs | Starts where it is missing | Likely place |
|---|---|---|---|
| Salher (`salher`) | the cistern of the fort | 8 of 20: seeds 3, 7, 10, 13, 17, 18, 19, 20 | `js/missions/shivaji_salher.js` line 45, `homes(g, [... ['cistern', 37, 42]])` |
| Raichur (`raichur`) | covered trenches before the guns: 9 instead of 10 | 8 of 20: seeds 1, 2, 4, 6, 8, 13, 14, 18 | `js/missions/krishnadevaraya_sieges.js` line 307: a trench is left out when `canPlace` says no |

The places are a guess from reading; nothing was changed and the cause was not proved.

## Battles where the practice player's good plan lost

One seed each, Standard, so this says little: a yardstick for later entries, not a verdict. The tests themselves do not count a loss as a failure.

| Battle | Plan | Result |
|---|---|---|
| kasahrada | river | lost at 4:58 |
| kasahrada | late | lost at 5:16 |
| chittor | hold | lost at 9:37 |
| jaitpur | choose | lost at 8:31, time ran out |
| kondavidu | door | lost at 11:03 |
| tarain | hold | seed 3 lost, 1 and 2 won; `wings` won 3 of 3 |

All other good plans that were run won. Hydaspes 2 of 2 and Kalinga 2 of 2 won.

## Browser, installed Chrome, 1920x1080, real mouse events

- Start screen, Open Match, Begin: ok. A villager chosen with a click, sent to gather with a right click, a house placed: ok.
- Campaigns, The Hydaspes, Begin: ok. A man chosen: ok.
- Three minutes of the game's clock in each. No error in the console. Chrome asks for `favicon.ico`, which does not exist (404); not counted.
- Pictures a second, only for the record (the computer was busy with the tests at the same time): match 29, battle 10.

## What was run and how

- Without arguments: boats, campaign, drawings, fields, fortworks, herds, improve, land, land_ai, levels, market, mended, people, played, quiet, regions, siege, texts, walls. `seeds` with 20 starts for all battles, in 8 parts.
- With arguments, because alone they would play nothing or only a little: `open_match 100 3 900`; `tarain standard wings 1 2 3` and `hold 1 2 3`; `hydaspes standard 1` and `2`; `kalinga standard 1` and `2`; `wonder standard 8 1`; every battle that has a practice player, one by one, Standard, every good plan, seed 1.
- Not run: `watch.mjs`, `levels_play.mjs`, the `.cjs` tests. Not measured: the battles on Easy and Hard, no orders, more than one seed. Speed was not judged: other programs were using the computer.
