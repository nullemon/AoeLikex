# The really big lands, checked on the laptop (job B)

Branch `claude/wizardly-curie-rkbddg` at 6eb9b0b. Two copies side by side: **plain** (the branch as it is) and **wide** (the branch with `tools/jobs/wide_1`, `wide_1b`, `wide_2`, `wide_3`, `wide_4` put on in that order with `git apply`; `smooth_a` not used). The patched game is not committed anywhere.

Note on putting the patches on: on this Windows machine git turns line ends into CR LF when it checks files out (`core.autocrlf=true`), and the patch files themselves get the same treatment. With such a checkout `wide_2` did not apply (three files in `tools/geo/places`). Both copies were therefore cloned again with `core.autocrlf=false`; then all five patches applied cleanly, in order, without any change.

## Part 1: the field in the middle of every land

**Measured.** All 69 battles of `js/campaigns.js`, each built in both copies in Node (`new Game({ seed, difficulty: 'standard', mission })`), seeds 1, 2 and 3. Script: `driver/wide_field.mjs` on the laptop (not in the game). For each battle:
- the size of the land (`W x H x 2` tiles) and the shift (`O` in `js/missions/kit.js`: 29 before, 87 now, so 58 tiles);
- the ground of the old field tile for tile (`terrain`, `variant`, `block`, `deep`, `shoal`), plain tile (i, j) against wide tile (i + 58, j + 58), over every tile of the field (`land.within` of the wide copy), and that every one of them is marked `map.core`;
- every man, house, tree, rock and animal of the battle (ids under 1,000,000), by kind, type, side, place (to 0.01 tile) and health or amount, as two lists that must match one for one after the shift;
- the places where the two sides begin.

**Result.**
- Every land now has **40,128 tiles** (132 by 152), against 8,400 or 14,040 before. The shift is 58 tiles in every battle.
- **67 of 69 battles: the field is the same**, tile for tile and thing for thing, on all three seeds (55,587 things compared per seed). The starts are the same everywhere.
- **2 battles differ, the same way on every seed:**
  1. **khatoli**: one of the player's houses stood at (47, 124) on the old field; on the wide land it stands at (46, 126), off the field on the new country. Four `block` tiles differ with it.
  2. **narrai**: the third of Asaf Khan's cannon stood at (34.5, 43.5); on the wide land it stands at (34.5, 41.5), off the field. The cannon follow a road (`CART` in `js/missions/durgavati.js`), so I think it is worth checking that the last gun still finds its way; I have not checked that here.
  Both stood at the very edge of the field, where a tile next to them now belongs to the country, so the game put them on the nearest free place. Not measured: whether this changes either battle (part 2 plays them).
- The four outermost corner tiles of every old field now belong to the country, as `js/lands.js` says (48 tiles per land). In the plain copy 218 things stood there over all 69 battles, every one of them a tree; no man, house or rock.
- The new country holds between about 1,700 and 4,400 trees and rocks per land (218,906 in all for seed 1).

**Not measured in this part:** heights and slopes that are not stored in these five arrays (the ground is compared only by what the rules read), wells, sights and the drawing.

| Battle | Old land, tiles | New land, tiles | Field tiles compared | Men, houses, trees, rocks compared | Seeds 1 / 2 / 3 |
|---|---|---|---|---|---|
| hydaspes | 8400 | 40128 | 8482 | 822 | same / same / same |
| hotdish | 14040 | 40128 | 14160 | 701 | same / same / same |
| pataliputra | 14040 | 40128 | 14160 | 780 | same / same / same |
| seleucus | 14040 | 40128 | 14160 | 213 | same / same / same |
| kalinga | 14040 | 40128 | 14160 | 952 | same / same / same |
| threekings | 14040 | 40128 | 14160 | 489 | same / same / same |
| forestkings | 14040 | 40128 | 14160 | 1315 | same / same / same |
| kanchi | 14040 | 40128 | 14160 | 500 | same / same / same |
| uncle | 8400 | 40128 | 8482 | 228 | same / same / same |
| puri | 14040 | 40128 | 14160 | 591 | same / same / same |
| narmada | 8400 | 40128 | 8482 | 219 | same / same / same |
| vatapi | 8400 | 40128 | 8482 | 366 | same / same / same |
| kasahrada | 8400 | 40128 | 8482 | 1079 | same / same / same |
| gudapura | 8400 | 40128 | 8482 | 702 | same / same / same |
| mahoba | 8400 | 40128 | 8482 | 1852 | same / same / same |
| tarain | 8400 | 40128 | 8482 | 376 | same / same / same |
| tarain2 | 8400 | 40128 | 8482 | 346 | same / same / same |
| ranthambore | 14040 | 40128 | 14160 | 993 | same / same / same |
| hinduvat | 14040 | 40128 | 14160 | 1007 | same / same / same |
| stone | 14040 | 40128 | 14160 | 896 | same / same / same |
| lastgate | 14040 | 40128 | 14160 | 1197 | same / same / same |
| diwani | 14040 | 40128 | 14160 | 590 | same / same / same |
| udayagiri | 14040 | 40128 | 14160 | 1123 | same / same / same |
| kondavidu | 14040 | 40128 | 14160 | 751 | same / same / same |
| raichur | 14040 | 40128 | 14160 | 373 | same / same / same |
| khatoli | 14040 | 40128 | 14160 | 602 | DIFFERS / DIFFERS / DIFFERS |
| dholpur | 14040 | 40128 | 14160 | 536 | same / same / same |
| gagron | 14040 | 40128 | 14160 | 549 | same / same / same |
| bayana | 14040 | 40128 | 14160 | 558 | same / same / same |
| khanwa | 14040 | 40128 | 14160 | 398 | same / same / same |
| bazbahadur | 14040 | 40128 | 14160 | 1263 | same / same / same |
| narrai | 14040 | 40128 | 14160 | 926 | DIFFERS / DIFFERS / DIFFERS |
| narrai2 | 14040 | 40128 | 14160 | 1025 | same / same / same |
| chittor | 14040 | 40128 | 14160 | 635 | same / same / same |
| haldighati | 8400 | 40128 | 8482 | 483 | same / same / same |
| gogunda | 14040 | 40128 | 14160 | 1075 | same / same / same |
| mohi | 8400 | 40128 | 8482 | 747 | same / same / same |
| kumbhalgarh | 14040 | 40128 | 14160 | 1294 | same / same / same |
| dewair | 8400 | 40128 | 8482 | 1321 | same / same / same |
| lasthunt | 8400 | 40128 | 8482 | 912 | same / same / same |
| purandar | 14040 | 40128 | 14160 | 678 | same / same / same |
| pratapgad | 14040 | 40128 | 14160 | 2967 | same / same / same |
| kolhapur | 14040 | 40128 | 14160 | 532 | same / same / same |
| panhala | 14040 | 40128 | 14160 | 1104 | same / same / same |
| pavankhind | 8400 | 40128 | 8482 | 591 | same / same / same |
| chakan | 14040 | 40128 | 14160 | 417 | same / same / same |
| umberkhind | 14040 | 40128 | 14160 | 1579 | same / same / same |
| pune | 14040 | 40128 | 14160 | 349 | same / same / same |
| purandar1665 | 14040 | 40128 | 14160 | 753 | same / same / same |
| sinhagad | 14040 | 40128 | 14160 | 838 | same / same / same |
| dindori | 14040 | 40128 | 14160 | 304 | same / same / same |
| salher | 14040 | 40128 | 14160 | 1694 | same / same / same |
| panhala1673 | 14040 | 40128 | 14160 | 776 | same / same / same |
| umrani | 14040 | 40128 | 14160 | 364 | same / same / same |
| ponda | 14040 | 40128 | 14160 | 1971 | same / same / same |
| vellore | 14040 | 40128 | 14160 | 1018 | same / same / same |
| lastride | 14040 | 40128 | 14160 | 1170 | same / same / same |
| palkhed | 14040 | 40128 | 14160 | 219 | same / same / same |
| jaitpur | 14040 | 40128 | 14160 | 809 | same / same / same |
| delhi | 14040 | 40128 | 14160 | 523 | same / same / same |
| bhopal | 14040 | 40128 | 14160 | 1087 | same / same / same |
| ahmednagar | 14040 | 40128 | 14160 | 461 | same / same / same |
| sonpet | 14040 | 40128 | 14160 | 499 | same / same / same |
| panipat_vanguard | 14040 | 40128 | 14160 | 320 | same / same / same |
| ranthambore_akbar | 14040 | 40128 | 14160 | 1147 | same / same / same |
| ahmedabad_akbar | 14040 | 40128 | 14160 | 515 | same / same / same |
| haldighati_amber | 8400 | 40128 | 8482 | 517 | same / same / same |
| gogunda_amber | 14040 | 40128 | 14160 | 1093 | same / same / same |
| ahmednagar_murad | 14040 | 40128 | 14160 | 507 | same / same / same |

## Part 2: the practice players

**Measured.** Every battle that has a practice player in `tools/tests/*_play.mjs`: 67 of the 69. Each was played on both copies, Standard, seeds 1, 2 and 3. Each battle ran **every "good" plan** of its player (`GOOD[...]`), plus **a run with no orders at all**. I did not call the test scripts themselves, because they only print the result and part 3 needs to watch the men. Instead I used a runner (`driver/wide_play.mjs` on the laptop) that repeats the loop of the matching test line for line:
- `naiki`, `pratap`, `prithviraj`, `pulakeshin`, `shivaji`: a tick of 1/30 s and orders every 45 ticks;
- the game saved and loaded at the same moment (100, 200 or 240 s);
- the same time limit (900 or 1,500 s).
That makes 268 jobs, at most 10 processes at once, 17 minutes in all. No job failed. No save came back different after loading (`DIFF`: none).

**Result.**
- **The good plans win about as often on the big land as on the old one.** Over all 67 battles: 210 of 222 good runs won on the old land, 207 of 222 on the big land. With no orders: 4 of 201 runs won on the old land, 7 of 201 on the big land (khatoli, narrai2, tarain, chittor; see below).
  - Small changes of one run in three, both ways: chakan, delhi, vatapi and tarain2 3/3 → 2/3; umrani and chittor 6/6 → 5/6 and 5/6 → 4/6; gudapura 1/3 → 2/3; jaitpur and kondavidu 2/3 → 3/3.
  - With three seeds a single run is within chance. I did not play more seeds for these.
- **Battles take about as long:** the average length of the good runs is within a few seconds in most battles. Some changed more, and the faster ones are also the ones that gained a win:
  - gudapura 577 → 469 s, jaitpur 333 → 245 s, kondavidu 523 → 456 s;
  - udayagiri 475 → 522 s.
- **Giving no orders loses on the big land wherever it loses on the old one.** No battle that cannot be won with no orders on the old land can be won that way on the big one. Three looked different at first, and were checked:
  1. **tarain** (no practice player, only the no-orders run): won 1/3 with no orders on the old land and 3/3 on the big one. Played again on seeds 4 to 13: old land 5/10, big land 1/10. Over 13 seeds: old 6/13, big 4/13. **This is not a difference between the copies, but a fault on both: with no orders the player wins First Tarain about one time in three to two.**
  2. **chittor**: won 1/3 with no orders on the big land, 0/3 on the old one. Seeds 4 to 13: old 2/10, big 0/10. Over 13 seeds: old 2/13, big 1/13. The same on both: **Chittor can now and then be won with no orders.**
  3. **dewair**: with no orders the battle **never ends**, on both copies and all three seeds. Nobody dies in 25 minutes and the test stops at its limit. On both copies.
- Also the same on both copies, and therefore not caused by the big land, but worth knowing:
  - **khatoli** is won with no orders 2 times in 3;
  - **narrai2** is won with no orders 1 time in 3.
- **Battles that differ, as asked:** none that I can tell from chance with these samples. The ones to look at first, if more seeds are played, are chittor (good plan 5/6 → 4/6) and tarain2 (3/3 → 2/3; this is also where men walk off the field, see part 3).

**Not measured:** easy and hard; the "bad" plans other than no orders; **hydaspes** and **kalinga**. Those two have no `*_play.mjs`. Their own tests (`hydaspes.mjs`, `kalinga.mjs`) send the army to fixed places written without `O` (for example `{ x: 93, y: 74 }` in `kalinga.mjs`), and the patches do not change them, so on the big land they would send everybody to the wrong place. I did not change them, and did not run them.

| Battle | Test | Good plan won, old land | Good plan won, big land | No orders won, old | No orders won, big | Avg length of good plan, old / big (s) | Men who stepped off the field, own / enemy (big land, all runs) |
|---|---|---|---|---|---|---|---|
| ahmedabad_akbar | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 239 / 240 | 0 |
| ahmednagar | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 217 / 217 | 0 |
| ahmednagar_murad | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 236 / 238 | 0 |
| bayana | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 299 / 301 | 0 |
| bazbahadur | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 377 / 379 | 1 / 6 |
| bhopal | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 243 / 243 | 0 |
| chakan | shivaji | 3/3 | 2/3 | 0/3 | 0/3 | 480 / 454 | 0 |
| chittor | pratap | 5/6 | 4/6 | 0/3 | 1/3 | 613 / 602 | 0 |
| delhi | pulakeshin | 3/3 | 2/3 | 0/3 | 0/3 | 249 / 247 | 1 / 0 |
| dewair | pratap | 6/6 | 6/6 | 0/3 (no end) | 0/3 (no end) | 346 / 348 | 0 |
| dholpur | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 106 / 109 | 0 |
| dindori | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 505 / 507 | 0 |
| diwani | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 469 / 476 | 0 |
| forestkings | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 237 / 238 | 0 |
| gagron | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 84 / 81 | 0 |
| gogunda | pratap | 3/3 | 3/3 | 0/3 | 0/3 | 513 / 513 | 0 |
| gogunda_amber | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 254 / 252 | 0 |
| gudapura | prithviraj | 1/3 | 2/3 | 0/3 | 0/3 | 577 / 469 | 0 |
| haldighati | pratap | 6/6 | 6/6 | 0/3 | 0/3 | 295 / 298 | 0 |
| haldighati_amber | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 278 / 275 | 0 |
| hinduvat | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 231 / 228 | 0 |
| hotdish | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 284 / 288 | 0 |
| jaitpur | pulakeshin | 2/3 | 3/3 | 0/3 | 0/3 | 333 / 245 | 0 / 1 |
| kanchi | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 203 / 214 | 7 / 13 (13 fleeing) |
| kasahrada | naiki | 4/6 | 4/6 | 0/3 | 0/3 | 277 / 276 | 0 |
| khanwa | pulakeshin | 2/3 | 2/3 | 0/3 | 0/3 | 111 / 110 | 0 |
| khatoli | pulakeshin | 3/3 | 3/3 | 2/3 | 2/3 | 215 / 218 | 0 |
| kolhapur | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 236 / 229 | 0 |
| kondavidu | pulakeshin | 2/3 | 3/3 | 0/3 | 0/3 | 523 / 456 | 0 |
| kumbhalgarh | pratap | 6/6 | 6/6 | 0/3 | 0/3 | 461 / 460 | 0 |
| lastgate | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 435 / 435 | 0 |
| lasthunt | pratap | 3/3 | 3/3 | 0/3 | 0/3 | 421 / 450 | 0 |
| lastride | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 398 / 399 | 0 |
| mahoba | prithviraj | 2/3 | 2/3 | 0/3 | 0/3 | 404 / 390 | 0 / 3 (3 fleeing) |
| mohi | pratap | 3/3 | 3/3 | 0/3 | 0/3 | 379 / 381 | 0 |
| narmada | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 433 / 428 | 0 |
| narrai | pulakeshin | 2/3 | 2/3 | 0/3 | 0/3 | 238 / 239 | 0 / 1 (1 fleeing) |
| narrai2 | pulakeshin | 6/6 | 6/6 | 1/3 | 1/3 | 225 / 240 | 0 |
| palkhed | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 266 / 266 | 0 |
| panhala | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 124 / 116 | 0 |
| panhala1673 | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 315 / 315 | 0 |
| panipat_vanguard | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 253 / 244 | 1 / 0 |
| pataliputra | pulakeshin | 2/3 | 2/3 | 0/3 | 0/3 | 717 / 703 | 0 |
| pavankhind | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 307 / 307 | 0 |
| ponda | shivaji | 6/6 | 6/6 | 0/3 | 0/3 | 600 / 602 | 0 |
| pratapgad | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 201 / 200 | 0 / 15 (1 fleeing) |
| pune | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 196 / 194 | 0 |
| purandar | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 245 / 245 | 0 |
| purandar1665 | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 540 / 540 | 0 |
| puri | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 201 / 209 | 0 |
| raichur | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 277 / 277 | 0 |
| ranthambore | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 274 / 271 | 0 |
| ranthambore_akbar | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 290 / 288 | 0 |
| salher | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 439 / 451 | 0 |
| seleucus | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 633 / 624 | 0 |
| sinhagad | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 179 / 179 | 0 |
| sonpet | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 303 / 317 | 6 / 5 |
| stone | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 215 / 200 | 0 |
| tarain | prithviraj | - | - | 1/3 | 3/3 | 0 / 0 | 0 |
| tarain2 | prithviraj | 3/3 | 2/3 | 0/3 | 0/3 | 479 / 459 | 20 / 19 |
| threekings | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 235 / 235 | 0 |
| udayagiri | pulakeshin | 2/3 | 2/3 | 0/3 | 0/3 | 475 / 522 | 0 |
| umberkhind | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 153 / 158 | 0 |
| umrani | shivaji | 6/6 | 5/6 | 0/3 | 0/3 | 601 / 587 | 0 |
| uncle | pulakeshin | 3/3 | 3/3 | 0/3 | 0/3 | 368 / 369 | 0 |
| vatapi | pulakeshin | 3/3 | 2/3 | 0/3 | 0/3 | 392 / 398 | 0 |
| vellore | shivaji | 3/3 | 3/3 | 0/3 | 0/3 | 592 / 591 | 0 |

## Part 3: nobody where he should not be

Two checks.

**a) Walking, before anything moves (measured).** All 69 battles, seeds 1 to 3, both sides (script `driver/wide_reach.mjs` on the laptop). For each side I took the tiles its men stand on and looked at every field tile they can walk to (`map.passable(i, j, side)`, steps to the four neighbours) in three ways:
- on the old land;
- on the big land without leaving the field (`map.core`);
- on the big land with the new country allowed.

Diagonal steps and the size of elephants and guns were not taken into account.

Results:
- **Nobody is shut in.** In no battle does any man have a smaller patch of field to walk on than before.
- **The field walks the same.** Old land and big land, inside the field, reach the same tiles in 68 of 69 battles. Khatoli reaches 4 more, where the moved house stood (part 1).
- **No way round a pass, a wall or a fort through the new country.** In 59 battles a few field tiles can be reached only from outside, but never more than 27 for one side. All of them are scattered single tiles along the edge of the field, not the inside of a fort or the far side of a pass. The most: pratapgad 27, dewair 17, kasahrada 16, bhopal 15, kalinga 14, panhala 11, sonpet 10, everything else 8 or fewer.
- The path finder keeps a walk inside the field whenever both ends are on it (`findPath` in `js/map.js`) and goes out only when there is no way inside. So the new country can be used only where the field itself has no way. This check found no place where that would open a way the old land did not have.

**b) During the battles (measured).** In every run of part 2 on the big land, once a second: every man of either side standing on a tile that is not field, with the time, his order and whether he was fleeing. Worst first:

1. **tarain2, no orders: the fight spills off the field on both sides.** From about 2:13, up to 20 of the player's men and 19 Ghurid archers stand on the new country at once, on all three seeds. Places, in the field's own grid: about (44, 104) and (104, 42).
   - The player gave no order. His men follow the enemy by themselves (their order is the game's own "attack").
   - The archers walk out on "move" orders of the battle script, or with no order.
   - With the "hold" plan nobody leaves.
2. **pratapgad: 14 Bijapur horsemen ride off the field and stand there with no order.** At 2:47, about (125, 46), on all three seeds of the good plan. One fleeing horseman went out at 1:03.
   - On the old land they could not leave. Here they stand outside, and for a player they are gone from the battle.
   - The battle was still won ("broken") in all three, so it did not cost the result here.
3. **bazbahadur: Malwa riders leave the field with no order.** 2 at 3:07, about (38, 117), and up to 6 by 5:41, in every run, with or without orders.
4. **jaitpur: one Mughal horseman leaves the field with no order** at 1:49, about (59, 138), in every run.
5. **mahoba: the enemy's villagers walk out to gather.** From 0:07, about (30, 91), on two of three seeds. They are working, so I think they took a tree or rock of the new country as the nearest thing to gather. On the old land they stayed on the field.
6. **sonpet, one seed: a fight spills off the field.** At 2:45, about (58, 139): Suhail and his riders, and the Mughal horsemen, 6 and 5 men.
7. **Sent off the field by the practice player itself** (its own orders, so not a fault of the game, but the places in the players may want looking at):
   - kanchi: the supply cart and spearmen at about (123, 38), 0:50;
   - delhi: a Maratha rider at (39, 117), 0:27;
   - panipat_vanguard: an archer at (112, 33), 2:55;
   - bazbahadur: the led elephant at (131, 52), 4:13.
8. **As intended:** fleeing men (kanchi 2 to 13, mahoba) run off the field, and narrai's third cannon begins off it (part 1).

**Goals that can no longer be reached:** none found. Every battle that ended on the old land ended on the big land too, with the same kinds of ending. The one battle with no ending (dewair with no orders) has none on the old land either (part 2).

**Not measured:** people shut in by buildings put up during play, and battles without a practice player (hydaspes, kalinga) during play. For those two only the walking check (a) was done. Nothing was seen on the drawn land in this part: that is part 4.
