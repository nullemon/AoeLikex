# NO, not with `stone` (The Stone) as it is: it is lost with every plan, 0 of 6, and should go back to its old form. The other seven battles named first are good: slow hand 3 of 3, good plan 3 of 3, never won without orders. The other 47 battles with a village are running. Two battles do not end within 30 minutes without orders on Easy (hinduvat, mahoba).

Tested: `claude/wizardly-curie-rkbddg` at `850fd4b` with `20_villages2.patch.gz` (md5 of the unpacked patch f1a09fc2..., as in the queue), then `python3 tools/stamp.py`. The patch went on cleanly. 27 December 2026.
Played with the practice player and the slow hand of the game (`tools/tests/village_play.mjs`), saved and loaded once at 3:20. Tried against `tools/tests/village.mjs` in three games: the same result each time. No difference after saving and loading in any game.

## a) and b), the eight battles named first

| Battle | Plan (slow / good) | Slow hand | Good plan | No orders, Medium | No orders, Easy | Time won: slow | Time won: good | Time, no orders (Medium, Easy) |
|---|---|---|---|---|---|---|---|---|
| stone | lead | 0 of 3 | 0 of 3 | 0 of 2 | 0 of 1 | - | - | 14:29, 18:05 |
| gagron | yield | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 11:05 | 10:06 | 12:47, 16:56 |
| vatapi | hold | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 13:52 | 13:37 | 10:42, 13:02 |
| hinduvat | height | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 14:37 | 14:40 | 23:12, 40:00 |
| diwani | posts | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 15:32 | 14:11 | 10:02, 12:57 |
| umrani | truce | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 18:14 | 18:41 | 11:21, 14:42 |
| mahoba | plan | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 15:02 | 15:02 | 27:27, 35:51 |
| raichur | bait | 3 of 3 | 3 of 3 | 0 of 2 | 0 of 1 | 13:05 | 10:14 | 9:18, 12:18 |

The times count from the start of the game, the time in the village included.

### The Stone: cannot be won as it is

| What was tried (Medium) | Seeds | Result |
|---|---|---|
| good plan `lead` | 1, 2, 3 | lost at 13:45, 13:40, 19:15 |
| slow hand `lead` | 1, 2, 3 | lost at 15:29, 13:06, 13:18 |
| `lead`, but Hammir Dev Chauhan stays at the hall | 1, 2 | lost at 15:47, 13:34 |
| `chase`, `late`, `sally` | 1 each | lost at 20:00, 16:32, 8:16 |

- **How it goes** (good plan, seed 1): the mound falls (8:31), Nusrat Khan is hit (12:20), and the ride out to the camp of Ulugh Khan begins (12:42). A minute later Hammir Dev Chauhan is badly wounded. By then 169 of the own people have fallen, and the gate is broken.
- **Too few men are left for the ride out.** At 5 minutes there are 77 soldiers, at 10 minutes only 21 to 30 in five of the first six games, 71 in one.
- In its old form (`whole` b), the same plan won 6 of 6, after 3:36.
- With the king at the hall the battle still ends in defeat, so his riding along is not the only reason.

### No orders on Easy, longer than 30 minutes

- `hinduvat`, seed 1: no end after 40:00, stopped there. Not won.
- `mahoba`, seed 1: lost, but only after 35:51.
