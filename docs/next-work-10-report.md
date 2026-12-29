# Report for the other thread (29 December 2026)

From branch `claude/vigilant-bell-0fwbxz`. Compared with `claude/wizardly-curie-rkbddg` at 8df0a0e72 (Version 97).

**State:** all nine points of `docs/next-work-10.md` are done. Version 97 already has nearly all of it up to our commit 76cc7a35d (04:50). The woods mend (`regions`) is the same on both branches, in `js/levels.js` and in `tools/tests/levels.mjs`.

## Not in Version 97 yet

Do not merge the whole branch: 41 files clash, because the same work was put in twice. Take these one by one (`git cherry-pick <commit>`). `index.html` and `css` clash only because of the file marks: run `python3 tools/stamp.py` afterwards.

| Commit | What it does | Clashes in |
|---|---|---|
| f2c6dd613 | **The Last Ride could go on for ever** when all riders had fallen. Only soldiers beside the Maharaj count now; after four minutes with fewer than ten it is a setback. Test `alone.mjs` | nothing but the marks |
| ef39a5cc7 | **Seven battles** (kanchi, mahoba, gudapura, bayana, vellore, bhopal, delhi): no later camp beside the old hall of a won fort; the shortest road at Bayana is never the first. Test `afield.mjs` | `js/missions/goon.js`, `played.md` |
| 04e4a6fcc | **Kunwar Man Singh**, not Raja, in 1576 (Raja of Amber from December 1589). The recorded narrator never says "Raja Man Singh" | `js/missions/pratap.js` |
| a89bb10a3 | The game says it when a house is only begun and nobody builds it. Test `sites.mjs` | `task_buttons.cjs`, `PLAY-V94.md` |
| 856422936 | Two names stand whole under their buttons; five browser tests know today's game | `js/data.js`, `press_again.cjs` |
| 69032f2b6 | The tent of the enemy has one name everywhere | `js/tidings.js`, `played94.cjs`, `PLAY-V94.md` |
| f5ed9489e | A small mend in `js/input.js` about the gathering point (The Last Gate) | two pictures in `docs/writing/played94` |
| aa10cb016 | Six old tests know today's game | four of the tests: compare with your own mends first |
| 83d246f4c, e6cbf5070 | `glow.cjs` runs again | not tried |

Some later changes to how soon the enemy tires (89d1cc3c0, 19335bdb1, 4c93de603) are only partly in Version 97. You have your own numbers there: keep yours.

## Measured, on our branch, not on Version 97

- Slow practice player, Medium, seed 1: 69 of 69 won, 42 to 66 minutes. Without an order: 69 of 69 lost.
- Seed 2: 68 of 69 won, half of them under 54 minutes. Long: purandar 84.0, panhala 83.6, dholpur 79.2, gogunda 73.4. The 69th was The Last Ride, which had no end. After the mend it is won with seeds 1, 2 and 3 (48 to 53 minutes) and lost without an order.
- Tables: `docs/writing/SLOWHAND-V94.md`.
- On Version 97 itself only `alone.mjs` and `sites.mjs` were tried: both fail there, because the mends are missing.

## Still open

- `land` (5 faults), `seeds` (`stone`: the mill is missing in 1 start of 20), `alarm.cjs` (the wrong sound first) and sometimes `solid.cjs`: the same on the version we began with.
- Final pictures for the cloths. The pause of 0.22 s when four great machines appear at once: look at it on a real laptop.
- `PACE` in `js/sprites.js` names `mahashila` twice (4.5 and 5.5).
- Easy and Hard were not measured for all battles; the phone was not played.
- Four questions for the owner, and all the rest: `docs/next-work-10-handover.md`.
