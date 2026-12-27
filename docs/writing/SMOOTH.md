# No halts: the thinking of the computer players, the search for ways, the save

**Later the same day: `smooth_paths` renewed for version 78, fits 79 too.** Only this one is still to be taken in; it needs nothing else. `smooth_save` and `smooth_nusrat` are in the game, and `smooth_minds` is void: the game has its own version of that work. What follows below is the first report, against version 76.
- What it does: all the work of finding ways in a step is counted (js/map.js, `work`: also the straight looks and the numbering of the land, not only the searched tiles), the limit is lower (js/game.js, `BUSY`), and whoever walks to a thing or attacks waits his turn, too.
- 60 people sent off at once, the longest order over six lands, 78 -> with the patch: across the land 38 -> 11 ms, near by 27 -> 7, to a place nobody can reach 31 -> 9. The price: the longest step afterwards 4.6 -> 11.4 ms, and the last man sets out 6 steps (0.2 s) after the order. In an ordinary match with 200 people no real difference (two matches of 30 minutes: 44 -> 41 steps over 12 ms).
- All 69 battles, one seed, on 78 without and with it: the same, battle for battle: 66 won; `ranthambore_akbar` and `ahmednagar_murad` lost by the practice player both ways, `sinhagad` undecided after two hours both ways. On 78 orders, saves, boats, people, siege, newstart, land_ai, single, dock, market, walls and improve pass. On 79 only saves, siege and orders were run: `orders.mjs` has 5 faults there, with and without this patch; they come with `unveil` (js/levels.js), without that call it passes.

27 December. Four patches in `tools/jobs/mends`, each on its own files, in any order: `smooth_paths` (js/map.js, js/game.js), `smooth_minds` (js/ai.js, js/rampart.js, js/dock.js), `smooth_save` (js/save.js, js/main.js), `smooth_nusrat` (js/missions/hammir.js). They need nothing else than main version 76 (aff60e9e).

## What was slow, and what was done

**The computer players.** Nearly all of it was the wall of the town: for every plan it walked over the whole land several times.
- The land is read off once in one go, and walked over in plain number lists. 1,445 results compared one by one with the old way: all the same.
- A thought is no longer thought in one step. Goods and buildings, the wall, the studies and the soldiers, the defence: each has a step of its own, the plan of a wall and the search for the place of a Boat Yard several. Whoever falls between two of them is no longer counted.

**The search for ways.**
- After 600 tiles a search asks first whether there is a way at all (all ground that can be walked to, one quick walk over it, kept for the comrades in the same step). If not, he goes straight to the place nearest to the goal. Before, every man searched the whole land in vain.
- One step looks for so many ways and no more (`WORK` in js/game.js, counted in tiles and not in time, so a match runs the same on every machine). Whoever has no turn goes on as he went and gets his way in the next step, a thirtieth of a second later.

**The save that writes itself every minute** halted the picture for longer than anything else that was left. The text of a tree that nobody has touched is kept; the save is written down in one picture and put away in the next; and it no longer reads its own million letters again to see whose they are. The saved text is the same letter for letter.

**Far from the view.** js/folk.js, js/around.js, js/herds.js and js/court.js were measured in the browser, every part by itself. There is nothing to gain: people of a town 0.01 ms a picture, sounds 0.02, birds and beasts for the eye 0.05 to 0.1 (they rest already when nobody sees them), advice and hints 0.003. The court is only reckoned for whoever stands in it. Deer and sheep of a match are food and must live everywhere; all herds together cost 0.02 ms a step. So nothing was changed there.

## Measured

Before: the main version 76 (aff60e9e) as it is. After: the same with the four patches. One machine, one after the other, in thousandths of a second (ms).

**A match with 200 people** (Narmada, 48,407 tiles, four kingdoms, Medium, three matches of 40 minutes, 216,000 steps):

| | before | after |
|---|---|---|
| computer players, steps over 12 | 739 | 1 |
| computer players, longest step | 38 | 13 |
| the game itself, steps over 12 | 289 | 32 |
| both together, steps over 12 | 1,479 | 48 |
| both together, one step in a thousand is longer than | 18 to 21 | 9 to 10 |
| both together, longest step | 40 | 56 |

**60 people sent off** (six lands, each 48,407 tiles, three ways of giving the order; the longest of all):

| | before: the order | before: a step after it | after: the order | after: a step after it |
|---|---|---|---|---|
| near by | 19 | 14 | 7 | 7 |
| across the land | 41 | 36 | 18 | 11 |
| to a place nobody can reach | 174 | 142 | 6 | 9 |

**Battles** (steps over 12, and the longest): Gudapura 41 (42) before, none (7) after. Haldighati 1 (12) before, 3 (17) after. Khanwa none before, none after.

**The save** in the browser with 5,800 things on the land: 25 (at most 29) in one picture before; after, 13 (at most 25) in one and 9 (at most 14) in the next.

**The aim was not quite reached.** No step over 12 was wanted; 48 of 216,000 are left, and the longest single one is not shorter than before. In most of them no part of the search or of the thinking took long. Probably the machine was tidying its memory, but that was not proved. Two were many people looking for new work in the same step (17 and 18). The order across a whole land took 18 once, and writing the save can still take 25.

## Is it still the same game?

- **Single Player, slow newcomer, with the rules:** 24 matches on each side, Easy and Medium. Won 22 before and 22 after. Whoever gives no order loses 3 of 3, before and after.
- **The Punjab on Medium** took both matches that were not won with the patches (one lost, one still open after an hour). Without them it was the same lost match, and an open one in Mewar.
- **Easy without the rules of Single Player** (tools/tests/levels_play.mjs, on an older main version, af983aa9): a first round of 27 matches gave 23 won against 26 before. As that looked worse, 40 new ones were played: 36 against 37. Together 59 against 63 of 67. That can well be chance, but it does not prove that nothing changed.
- **Battles, good plan, Medium, seed 1:** 68 of 69 won with the patches. Only Sinhagad is lost, in the same second with and without them. Seven end a little after half an hour (Khatoli, Vellore, Chittor, Hydaspes, Umrani, Pataliputra, Seleucus, at 30 to 35 minutes); a practice player that stops at 30 minutes calls them not won.
- **Tests:** saves, orders, boats, dock, people, campaign, newstart, walls, fields, texts, quiet, land_ai, single, levels, siege, kalinga, hydaspes, burning_tower, open_match, market, improve and naiki pass with the patches.

## Found on the way

- **"The Stone" (Hammira) could wait for ever:** if his own spearmen stood on the spot Nusrat Khan rides to, he stopped a step beside it and never went on. `smooth_nusrat` mends it (12 of 12 seeds won, on af983aa9).
- **walls.mjs fails on the main version without the patches:** with seed 2 no wall is planned at all. With them it passes, but only because that match runs a little differently; the cause was not looked for.
- **On af983aa9, not tried again on 76:** pratap.mjs, pulakeshin.mjs, prithviraj.mjs and shivaji.mjs did not finish in the time they were given. They count a battle as endless after 25 minutes, and with the village before it many last longer. mended.mjs has the same seven faults with and without the patches.
