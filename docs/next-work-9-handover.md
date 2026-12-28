# Handover of part 9 (28 December 2026, evening UTC)

For whoever goes on. The list is `docs/next-work-9.md`, the branch `claude/vigilant-bell-0fwbxz` (Version 93 of `claude/wizardly-curie-rkbddg` is merged in). Read `HANDOFF.md` for the owner's rules.
The work was stopped early because the limit was nearly used up. Look at the ticks in the list for the newest state; a point without a tick is not done, even where parts of it are in.

| Point | State | Where |
|---|---|---|
| 1 Great siege machines | done; they grow by themselves when the new pictures come | `js/bigsiege.js`, test `bigsiege.mjs`; `node --import ./tools/great.mjs tools/tests/<x>.mjs` runs any test with the great sizes |
| 2 Balance of whole matches | begun, not done | `docs/writing/BALANCE-part8.md`; a second handover of balance came from the session of part 8, see `git log --grep=alance` |
| 3 Higher ground | done | `js/highground.js`, `highground.mjs` |
| 4 Bridges | rules done; 24 pictures missing, hidden online until then | `js/bridges.js`, `docs/buildings/bridge.md`, `bridges.mjs` |
| 5 Map builder | done; no match was started from the builder in a browser | `mapmaker.mjs`, `mapcolours.cjs` |
| 6 Page of all things | done | `js/almanac.js`, `docs/writing/ALMANAC.md`, pictures `docs/writing/played/almanac-1.jpg`, `-2.jpg` |
| 7 Clear colours | done | `js/eyes.js`, `eyes.mjs` |
| 8 Old test reports | mostly done; eleven lines not checked, three still wrong | `docs/writing/OPEN-POINTS.md` |
| 9 Played by hand | NOT begun | report is to be `docs/writing/PLAY-V93.md` |
| 10 The third hour | NOT begun | |
| 11 Broken on purpose | begun | `docs/writing/BROKEN-V93.md`, `broken.mjs` |
| 12 All words | begun | `docs/writing/WORDS-V93.md` |

## Also mended
- In Panhala 1673 and Bhopal men began inside a house: now beside it (`outdoors()` in `js/levels.js`).
- The tests `ages`, `levels` and `aside` were red and are green.

## Known and open
- **The suite after point 8 (6b6f53b0c):** 110 of the `.mjs` tests were run, after 9 others; 93 were green. `newplay` (2), `played` (2) and `regions` (13) fail, each with the same faults as in Version 93 or 91. `mended` shows two faults (the end of Kalinga; Palkhed is not lost without an order), the same as in Version 93. `land` prints 2 lines BAD: not compared with the old game. `goon`, `mended`, `pratap`, `prithviraj`, `pulakeshin`, `seeds`, `shivaji` and `village_life` were cut off at nine minutes: no result. `no_end`, `single_course`, `single_open`, `storm_camp` and `village` need arguments. The browser tests (`.cjs`) were not run, save `open_points.cjs`.
- The first 40 seconds of all 69 battles are the same as in Version 93 (`single_course.mjs`), except Panhala 1673 and Bhopal, where the men were moved out of the house.
- Before that, only parts of the suite had been run. In the first half, run just after Version 93 was merged, the red ones were `ages`, `aside`, `levels` (green since) and `drawings` (Shivaji 18: the "truth" text differs from `docs/writing/shivaji.json`). Of the second half only single tests were run.
- `regions` has 13 faults (uneven trees near the starts); the session of part 8 found the same 13 in Version 91.
- `full`, `lasthide`, `see` and `seen` need the name of a battle and stop with an error without it.
- `goon` and `land` were cut off at nine minutes on an overloaded computer: result unknown.
- The practice players for Ranthambore, Chittor and Haldighati (Medium, seed 1) print "NO END", with small machines too. Not looked into.
- `newpages.cjs` passed at 1366x768; 1920x1080 is not proven. `single_mouse.cjs` was not run.
- The siege battles Purandar and Ahmadnagar were not replayed with the great machines.

## Next, in this order
1. Run the tests that were cut off, with more time, and the browser tests.
2. Finish 8, 11 and 12 from their reports, then 2.
3. Then 9 and 10.

## Work that is saved but NOT in the game
The owner stopped the work before it was put together. It lies in `docs/unfinished/` as patches, unreviewed: read each before it goes in. Apply with `git apply --3way docs/unfinished/<name>`; afterwards run `python3 tools/stamp.py` and the tests, and take the patch out.
- Point 8 is in the game now.
- `point2.patch`: the tool `balance.mjs` and a report of five matches. No number was changed. The branch already has another `BALANCE-part8.md`, from the session of part 8: join the two.
- `point11-screen-test.patch`: the unfinished screen test of point 11. No `BROKEN-V93.md` was written.
- Point 12 was pushed (c6b8b3f29); what was not read is in `WORDS-V93.md`.
