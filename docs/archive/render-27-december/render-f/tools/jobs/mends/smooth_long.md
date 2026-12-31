# No long steps (smooth_long.patch, then walls_mend.patch)

Both against main at aff60e9e (Version 76; stuck.patch is in it). They do NOT fit 29ea2905. Order: smooth_long, then walls_mend.

**smooth_long.patch** (js only, 40 files)
- map.js: the land is numbered in connected areas, so a goal nobody can reach is found out once for all, and the troop goes to the nearest place that can be reached; faster search for ways. Whoever changes `terrain` or `block` directly must call `map.shifted()`.
- game.js: a large order is spread over a few steps when many ways are searched at once (BUSY).
- rampart.js, dock.js, ai.js: the plan of the wall and of the dock in smaller, faster pieces. 30 battle files, tidings, scout, herds, wits: look through `g.active` instead of `g.ents` (without trees and rocks).

**walls_mend.patch** (rampart.js, tools/tests/walls.mjs, inside.mjs)
- A town grown too wide found no line for its wall: it now draws it closer. Builders were sought only within 30 tiles, so far pieces were never built: now 75.
- walls.mjs counted boats as people locked in. inside.mjs never hung, it only took 256 s: battles now run side by side.

**Measured on the base before Version 76** (c700f750 with stuck.patch)
- Steps over 20 ms: Chittor 134 -> 0, Raichur 167 -> 1 (longest 500 -> 21 ms).
- Long match, largest land, 4 kingdoms, 40 min: 467 -> 14 over 20 ms. The first figure is from size 215 with all rivals thinking in the same step, the second from size 219 with their thinking staggered as in the game, so part of the fall comes from the measuring. Longest now 36 to 38 ms: 12 ms is not reached there.
- 300 shut out by a river: longest 200-300 -> 9-11 ms.
- 55 battles, standard slow, seed 4, against the state before stuck.patch: 53 the same winner (ahmednagar_murad now won, haldighati_amber now lost). 53 of 55 won.
- walls.mjs seeds 1 to 6 on the old land and on Ganges: all well.

**Different in play**: some of a large troop set out a few steps later; ways of equal length can differ, so matches run differently in detail; rivals begin the wall and the dock a moment later; with walls_mend more towns have a closed wall.

**Not tested on Version 76**: battles, long matches, the other tests, saves. Only stuck.mjs was run there with both patches (all well). The comparison was stopped as asked.

haldighati_amber: 22 of 40 before stuck.patch, 18 of 40 after (may be chance). Version 76 without these patches: 20 of 20, so nothing was changed; the bad plans were not tried there.
