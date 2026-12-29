# Handover of part 10

Branch `claude/vigilant-bell-0fwbxz`, night of 28 to 29 December 2026. The base is d68e441a9 "Base: Version 94 in the making", followed by 59d00080d, which only stamps the files. Everything after that is ours. Each point has a page of its own in `docs/handover10/`.

**In one line:** all nine points are done. All 69 battles are won by a practice player with a slow hand and lost by one that gives no order. A second round with another seed found one battle without an end (The Last Ride); it is mended. Eight whole matches were won by hand in the browser. Not touched: `js/ai.js`, `js/rivals.js`, `js/levels.js`, `tools/tests/broken.mjs`, the fort, the drawing, the narrator's recordings, the sounds, the opening film.

## The nine points

| # | Point | State | What is new | Page |
|---|---|---|---|---|
| 1 | Sentences about losing | done | 6154 texts read; 40 descriptions of leaders and the warnings, last pages, "Next time" and How to Play now say the new rule | `point1.md` |
| 2 | Battles with "NO END" | done | They do end; the test tools stopped too early. A true fault beside it is mended: a whole new army just before minute 48 | `point2.md` |
| 3 | Every battle, slow hand, Medium | done | 69 of 69 won, 42 to 66 minutes; without an order 69 of 69 lost. Second round, seed 2: 68 of 69 won (half under 54 minutes, the longest 84), and the 69th is mended. 22 battles got shorter wars | `point3.md`, `../writing/SLOWHAND-V94.md` |
| 4 | Soldiers gather beside their house | done | In rows beside it, never before its picture, its door, a gate or on the way of carts | `point4.md` |
| 5 | Hydaspes: the camp weakens | done | A camp under attack trains nobody and shrinks, and the goals show it | `point5.md` |
| 6 | Old tests | done, but for `regions` | Many tests know today's game again. The mend for `regions` lies ready as a patch, because it belongs into `js/levels.js` | `point6.md`, `regions.patch` |
| 7 | Cloth in the player's colour | done, waits for the pictures | On buildings, buttons, in the book and on the place one chooses. Tried with the laptop's 102 real layers: they sit right | `point7.md`, `../cloths.md` |
| 8 | Five great machines | done | Both kinds together take 68 MB, no picture is missing any more. The pause when four appear at once (0.22 s here) should be looked at on a real laptop | `point8.md` |
| 9 | History in the book | done | 105 sentences checked, 14 corrected, two (`khandait`, `tower`) still have one source only | `point9.md`, `loose-ends.md` |

## Beyond the list

- **Played by hand** (`played.md`, `../writing/PLAY-V94.md`): an open match on Easy and on Medium and six battles on Medium, all won at the first try. About twenty small faults mended on the way.
- **Camps stood right beside the old hall of a fort that was just won**, in seven battles (Kanchi, Mahoba, Gudapura, Bayana, Vellore, Bhopal, Delhi). Now they keep away from it (`tools/tests/afield.mjs`).
- **A house that is only begun** and that nobody builds: the game says so after 45 seconds (`tools/tests/sites.mjs`).
- **Kunwar Man Singh:** in 1576 he was Kunwar, not yet Raja (Raja of Amber from December 1589). Changed in all texts. The narrator never says "Raja Man Singh", so nothing has to be recorded again.
- `memory.cjs` runs again; wishes for the narrator stand in `../writing/NARRATOR-WISHES.md`.

## Tests

Run in the last hours of the night on the state of the branch; the whole suite of 136 `.mjs` and 39 `.cjs` tests.

- **All well, among them after being mended this night:** `heaps`, `newplay`, `open_points`, `played`, `tally`, `village_points`, `leaders`, `broken` (the test itself unchanged; the game had forgotten one thing in a saved game), `goldword`, `single_mouse`, `newpages`, `memory`, `gather`, `press_again`, `story`, `task_buttons`, `names`, `glow` (Kanchi). New: `losing`, `rounds`, `slowhand`, `field_army`, `gathering` (two), `worn_camp`, `cloths`, `greatsheets`, `played94`, `spares`, `hamlet`, `used_up`, `prince`, `toldmost`, `mendhall`, `afield`, `sites`, `alone`.
- **`goon` (all battles, in three parts), `leader_home` (six parts):** all well, about ten minutes a part.

**Not well, and the same on the untouched base** (nobody made them worse):

| Test | What it says | Why it was left |
|---|---|---|
| `regions` | 13 faults: uneven woods near the two halls | mend ready in `regions.patch`; `js/levels.js` is not ours. The patch then leaves one fault in `levels` (Mewar, seed 4), see `point6.md` |
| `land` | 5 faults on the grounds of two battles | same five lines on the base; not looked into |
| `alarm.cjs` | at the first blow the "error" sound comes before the conch | the sounds belong to somebody else |
| `seeds` | in the battle `stone` (Hammir Dev Chauhan) the mill is missing in one start of twenty | the mill is placed by `homestead` in `js/levels.js` |
| `solid.cjs` | small differences while zooming quickly (2.509 px, 2.5 allowed), and sometimes the ground differs by 3 of 255 instead of 2 | goes up and down from run to run, on the base in the same way |

**Not finished:** `mended` and `village_life` are measuring runs that need more than 25 minutes; no fault in what they did. `inside`, `naiki`, `pratap`, `prithviraj`, `pulakeshin`, `shivaji` play whole campaigns for hours; they were stopped after nine minutes, and every battle they had finished ended as it should. `slowhand` covers the same battles. `akbar_play` and other `*_play` files are no tests.

## Questions for the owner

1. Should soldiers without an order help when a house near them is struck? (Bayana)
2. Should a villager who gets three building orders, one after the other, build all three? Today he builds only the last. (Since then the game says it: after 45 seconds "The House is only begun, and nobody is building it. Send a villager to it.", `tools/tests/sites.mjs`.)
3. Should a quick player really have to beat more armies than a slow one? (camps that fall before minute 48 bring a new army)
4. Should there be some trees inside the walls of Ranthambore, or a line that says how long the way round the fort is?

## Not sure

- A practice player is a program, not a person, and knows each plan. A true newcomer is slower. Easy and Hard were not measured for all battles, and the phone was not played.
- Luck matters: the same battle can differ by thirty minutes (Panhala took 50 minutes with one seed, 84 with another).
- `PACE` in `js/sprites.js` names `mahashila` twice (4.5 and later 5.5, and the later one counts). 4.5 is probably meant for the new pictures. Whoever puts them in should look at the wheels.
- Two pieces of part 9 are in the history only: `git show 43f2591db:docs/unfinished/point2.patch` (`balance.mjs`) and `git show 43f2591db:docs/unfinished/point11-screen-test.patch`.
