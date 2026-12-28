# Point 2: three battles that did not end (Ranthambore, Chittor, Haldighati)

**The answer.** The battles end. The test tools stopped too early: `pulakeshin.mjs` after 15 minutes of the game, `pratap.mjs`, `prithviraj.mjs` and `shivaji.mjs` after 25, `full.mjs`, `see.mjs` and `seen.mjs` after 45. A practice player that does not press "The army is ready" builds for 20 minutes, and since the war for the camps nothing can be won before minute 48. So every battle printed "NO END" there, not only these three.

**A true fault beside it.** Some rounds were much too long: Ranthambore took 79 minutes, because the second army was beaten 42 seconds before minute 48, and then a whole third army came with two camps. Now whoever breaks the last camp between minute 42 and minute 48 has only one small last camp left to beat, and then the round is won (`LATE` in `js/missions/goon.js`). Before minute 42 nothing has changed.

**Done**
- `tools/tests/rounds.mjs`: one limit for these tools, two hours of the game. `LIMIT=<seconds>` sets another one, `FIRST=1` stops when the first battle is decided, as the tools did before. The line now also says how the first battle went. The tools `pratap`, `prithviraj`, `shivaji`, `pulakeshin`, `naiki`, `full`, `see` and `seen` use it.
- `war: { tire: ... }`: a battle may say how soon the enemy begins to run short of men (used in point 3).

**Measured** (Medium, seed 1; practice players, not people)

| Battle | Quick player | Slow hand | Not one order |
| --- | --- | --- | --- |
| Ranthambore | won at 79:29 before the change (see point 3 for after) | won at 53:24 | lost at 50:54 |
| Haldighati | "field" won at 57:33, "pass" at 48:33 | won at 71:30 before the change | lost at 66:48 |
| Chittor | "hold" won at 52:36 | won at 68:00 before the change | lost at 52:12 |

Orders stopped at minute 25 (`no_end.mjs`): Haldighati lost at 50:36, Chittor lost at 64:30. Ranthambore was **won** at 77:42: he had broken two of the three camps by minute 19, and after a long war the enemy gives up a camp that has hardly any men left. That is an old rule and needs a camp broken by force, so somebody who never does anything cannot win by it.

**Palkhed without an order** (`mended.mjs palkhed`) passes: the first battle is lost after a minute and a half and the war goes on. Left alone to the end it is lost at 33:24.

**Seen, not mended**: `tarain.mjs`, `hydaspes.mjs` and `kalinga.mjs` have limits of their own (15 to 30 minutes) and do not press "The army is ready"; `tarain.mjs` stops before its battle begins. Use `slowhand.mjs` or `prithviraj.mjs` for these.
