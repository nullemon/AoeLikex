# Good so far, nothing that must be mended online at once: with the good plan on Medium each of the 17 battles is won at least 3 times out of 4, Khanwa 4 of 4. Still running: no orders on three levels, the 16 tests, Easy and Hard.

Tested: `claude/wizardly-curie-rkbddg` at `ad2d8c0`, the branch as it is, no patch. In the rules of the game this is the same as what is online (a3cc37f): only notes for the jobs came after it. 27 December 2026.

## a) The 17 battles, good plan, Medium, seeds 1 to 4

`panipat` was taken as `panipat_vanguard`, `kaushambi` as `threekings`, the battle on that land.

| Battle | Plan | Won | Usual time | Longest |
|---|---|---|---|---|
| tarain | hold | 0 of 4 | 4:47 | 5:23 |
| chittor | sally | 3 of 4 | 10:20 | 10:20 |
| jaitpur | choose | 3 of 4 | 4:00 | 4:03 |
| tarain | wings | 3 of 4 | 2:17 | 2:17 |
| udayagiri | road | 3 of 4 | 8:29 | 9:00 |
| bhopal | starve | 4 of 4 | 4:03 | 4:10 |
| chittor | hold | 4 of 4 | 10:20 | 10:20 |
| delhi | turn | 4 of 4 | 3:50 | 3:50 |
| dewair | crowd | 4 of 4 | 5:46 | 5:47 |
| dewair | fires | 4 of 4 | 5:51 | 5:51 |
| khanwa | wing | 4 of 4 | 1:34 | 1:51 |
| mahoba | plan | 4 of 4 | 7:59 | 8:22 |
| narrai | lead | 4 of 4 | 4:02 | 4:02 |
| panipat_vanguard | round | 4 of 4 | 4:17 | 4:17 |
| ponda | both | 4 of 4 | 8:37 | 8:58 |
| ponda | north | 4 of 4 | 9:06 | 9:07 |
| salher | lure | 4 of 4 | 6:59 | 7:14 |
| sinhagad | gate | 4 of 4 | 3:02 | 3:05 |
| tarain2 | hold | 4 of 4 | 7:49 | 8:01 |
| threekings | meet | 4 of 4 | 3:54 | 4:01 |
| umrani | sunset | 4 of 4 | 10:25 | 10:32 |
| umrani | truce | 4 of 4 | 9:55 | 9:57 |

- **The lost ones:** chittor `sally` seed 3 at 10:13 (both captains carried away); jaitpur seed 1 at 4:03 (the help came too late: father and son have met); udayagiri seed 3 at 8:29 (too much grain came in); tarain `wings` seed 4 at 2:09 (Prithviraj Chauhan badly wounded).
- tarain `hold` (the wings stand still) is one of the ways the test can play, not taken as a good plan. It lost every time in `whole` as well.
- **Better than in `whole` b)** (there six seeds): umrani `truce` 3 of 6, khanwa 4 of 6. In `big`, just before the last mends, khanwa was won only 1 time out of 3.
- **khanwa is now won after about a minute and a half** (1:34 usual). Whether that counts as fought fully is for `FOUGHT.md`; it was not looked at here.

## A small trap in the code, harmless today

`raise` in `js/missions/kit.js` hands positions that are no whole tile on to `canPlace`, and `map.idx(i, j)` then reads a tile far away in the country. Found by the thread "age-of-india-7a", checked here on the last patch before going online (`15_release.patch.gz`, same rules): on Medium, seed 1, it happens in hotdish (3 questions) and jaitpur (7), and all ten get the same answer as with whole tiles. But any later change of the country could move a building there by a tile. Rounding in `raise` would end it.
