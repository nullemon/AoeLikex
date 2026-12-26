**Ready to go in: points 1 and 2 of the wide seams, `tools/jobs/mends/wide_seams_1.patch.gz` then `wide_seams_2.patch.gz` (the rules alone: `wide_seams_1.code.patch`, `wide_seams_2.code.patch`). Points 3 and 4 are not done (stopped at the owner's word); six river ends of point 2 wait for the owner's decision. State: end of part 5.**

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

## Part 4: the pictures of every land, in their final sizes

**A different copy from parts 1 to 3.** Parts 1 to 3 were measured on the first wide patches (`wide_1` to `wide_4`). The pictures were taken from the **final** patches in `tools/jobs/queue/03_wide_final.tar.gz`, as the owner asked:
- I cloned the branch with `core.autocrlf=false`, put it on commit **c872075**, and applied the seven patches with `git apply` in the order of their numbers (`1-smooth_a`, `2-bigland_1`, `3-bigland-zoom`, `4-bigland_2`, `5-bigland_3`, `6-bigland_4`, `7-bigland_open`). All seven applied cleanly.
- **Why not the head of the branch:** on the head (55bac17) `1-smooth_a` does not apply. Commit 47f8119 ("Smoother ground…") already holds a renewed version of it, not the same change; the stable patch-id differs. c872075 has the same game files as 954b7c0, which the queue names as the base; the commits in between change only the queue. The archive is the same file at c872075 and at the head.
- The land sizes match the queue: **21 small lands of 25,864 tiles, 36 medium of 35,216, 7 large of 47,808**, so 64 lands for the 69 battles. Battles that share a land were drawn once: tarain2, ranthambore_akbar, haldighati_amber, gogunda_amber and ahmednagar_murad.
- In every land the old field is framed by new country on all four sides. This was measured from `map.core`, not judged by eye.

**How the pictures were taken.**
- **Whole land:** `node tools/jobs/bigpic.cjs http://localhost:<port> <battle> <file> whole` for one battle of each land, made into a JPEG 1900 px wide, quality 85.
- **Start view:** `bigpic.cjs ... play` for each of the 69 battles, 1920 x 1080, the moment the battle opens.
- **Playwright:** the copy already on the laptop (`browsers/harness/node_modules`), through `NODE_PATH`; nothing was installed.
- **No page errors** in any of the 133 runs.
- **Files:**
  - `lands/<land>.jpg`: the whole lands;
  - `lands/sheets/lands_01..06.jpg`: contact sheets of 12, with the size of each land;
  - `lands/sheets/start_01..06.jpg`: the start views, 12 a sheet;
  - `lands/faults/crops_1..5.jpg`: crops at full size of the places named below. In these crops only, the edge of the old field is dotted in red. The plain pictures carry no marks.

**How they were looked at.** Every whole land was looked at with the edge of the field marked, four lands at a time. Every place listed below was then looked at again at full size (the crops). What is called a seam below lies on the marked edge of the field. The start views were looked at on the contact sheets only.

### What looks wrong, worst first

1. **Straight seams: ground or wood of the old field stops dead on the edge of the field.** The new country does not carry it on, so a ruler line shows that the old field shows through.
   - **dewair**: the thick wood north of the villages is cut off by a straight line down the right edge of the field and another along its lower edge (`faults/crops_1`, top right).
   - **udayagiri**: the rocky wood in the west stops in a straight line down the left edge of the field, with a straight lower edge at the field's corner (`crops_1`, bottom right).
   - **kaushambi**: the rocky ground south of the river ends in a straight line down the right edge of the field (`crops_3`, top left).
   - **delhi**: the rocky ground north of the river ends along the top edge of the field and follows its rounded corner exactly (`crops_5`, bottom right).
   - **umrani**: a dark bank runs dead straight along the whole top edge of the field, from corner to corner (`crops_1`, bottom left).
   - **bhopal**: the part of the lake that lies in the new country is a rectangle, with a straight north shore and a straight west shore. Its north shore jumps where it meets the field (`crops_1`, top left).
2. **Rivers and streams of the old field end in nothing, or hook sharply at the edge of the field, instead of running on into the country.** On the old land they ran to its edge. Now they stop a few tiles inside the field, or are joined to the country's river by a sharp bend.
   - **pune**: the river turns at a right angle on the right edge of the field (`crops_2`, bottom left).
   - **kanchi**: the river makes a Z-bend on the left edge of the field, where the country's river is joined on (`crops_2`, top right).
   - **mohi**: the river ends in a U just inside the left edge of the field (`crops_4`, top left).
   - **kolhapur**: the stream begins in nothing just inside the left edge (`crops_4`, top right). I think its eastern end also stops short of the right edge; I saw that only on the sheet.
   - **chakan**: the stream ends in nothing a little short of the right edge of the field (`crops_2`, top left).
   - **dindori**: the northern branch begins in nothing just inside the left edge (`crops_5`, top left).
   - **hotdish**: the upper channel begins in nothing just inside the left edge (`crops_3`, bottom left).
3. **Water with ruler-straight edges and sharp corners.**
   - **pataliputra**: the sandbanks in the great river are straight lines with sharp corners, and they run on in the same way into the new country (`crops_3`, bottom right).
   - **hotdish**: the sea coast runs as one long straight diagonal across the whole land. I saw this only on the sheet, not at full size.
4. **Smaller things.**
   - **vatapi**: the rocky hill east of the town ends in one long straight cliff. It runs on across the edge of the field, so it is not a seam, but it looks drawn with a ruler (`crops_3`, top right).
   - **lastride**: two dead-straight rows of the same tree on the old field (`crops_5`, bottom left).
   - **panipat1556**: a short straight channel on the field with blunt ends at both sides (`crops_5`, top right).
   - **Repeats:**
     - The invented villages look the same in every land: five to eight of the same huts in a ring or a cluster, often four to six villages per land.
     - **tarain** (large) is a plain of grass with the same round woods and the same ring villages again and again. It is the emptiest-looking land.
   - **hydaspes** (large) is drawn in the dark light of its storm. In the whole picture the new country can hardly be read. This is the battle's weather, not a fault of the land, but it makes this land impossible to judge from the picture.
5. **No fault seen:**
   - roads into rock or water;
   - land that ends in a black or empty corner;
   - two kinds of ground meeting in a straight line anywhere other than the places above.

   In most lands (for example ahmedabad1573, chittor, haldighati, narmada, palkhed, raichur, seleucus, sonpet) the field cannot be told from the new country at all, and the rivers run from edge to edge.

**Start views.** All 69 open with the land drawn, the goals and the hint on screen, and the fog round the army as intended. Night and rain battles are dark as intended: hydaspes, tarain, tarain2, narrai2, panhala, panhala1673, sinhagad, pavankhind. I saw nothing wrong in them on the sheets. They were not looked at at full size.

**Not done:** pictures of the open match lands (161 / 188 / 219); the measures of the station, which are the test station's part (`station/wide-final.md`).

## Part 5: the seams mended (`tools/jobs/wide-seams.md`)

**Base.** `claude/wizardly-curie-rkbddg` at **713e0bd** (the newest), then `04_mend4_2.patch`, `08_wide_joined.patch.gz` (unpacked), `09_wide_mend.patch`, then `python3 tools/stamp.py`. All applied cleanly, in a clone with `core.autocrlf=false`. Every patch handed in here is made against exactly this base and applies to it cleanly (checked with `git apply --check`).

**How the land maker was run on this laptop.**
- **Python:** Python 3.13 with numpy and scipy, from the Blender environment that was already on the laptop. Nothing was installed.
- **Heights:** the public elevation tiles that `tools/geo/heights.py` fetches, kept in a cache outside the repository (`GEO_CACHE`).
- **Two settings, no code change:** `PYTHONUTF8=1`, because Windows otherwise reads some files in its old code page and `delhi` fails. After each run, Windows line ends were turned back into Unix ones.
- **Reproducible:** with these settings the unchanged `bigland.py` writes the same land file again for every land.

### Point 1: straight seams (ready to go in)

**Hand-in.**
- `tools/jobs/mends/wide_seams_1.code.patch`: the rule only, `tools/geo/bigland.py`, 34 lines in, 7 out.
- `tools/jobs/mends/wide_seams_1.patch.gz`: the same rule, plus all 64 battle lands written anew with it (`js/lands/*.js`, the generated part of `docs/places/*.md`), plus `index.html` stamped again. It is large only because each land's `far` line is one long line of data.

**What caused the seams.** All in `tools/geo/bigland.py`:
- **dewair, kaushambi, delhi:** rock and wood of the field went on into the country for only 1 to 14 tiles, in a band parallel to the edge, so the straight line moved out instead of going away. In dewair even that was mostly kept off by a track that runs along the edge, beside the wood.
- **udayagiri:** rock of the country, from the measured slopes, ran right up to a field edge that is open grass.
- **umrani:** the dark bank along the top is the closed ring of `apart`. The field holds two places 160 km apart, and the ring keeps them apart. It hugged the edge of the other place.
- **bhopal:** a lake drawn as a polygon kept its straight sides out in the country, because the land's recipe did not ask for `shore`.

**The rule (`melt` in `bigland.py`).**
1. **Field rock goes on into the country.** Next to the edge the country takes the field's own kind, so the seam itself is continuous. Beyond that, rock of the field goes on 3 to 7 tiles in broad lobes with a ragged rim, but only in front of rock on the field. It grows only into open country that lies in pieces of 4,000 tiles or more.
2. **Field wood goes on into the country.** It goes on 6 to 16 tiles in lobes, up to a track but not over it, and not into villages or the base.
3. **Country rock and wood stop short of open field.** Where they meet open field they stop in a thin uneven rim, 2 to 6 tiles. A pocket of rock taken away that would join the field to open country is shut again, so no new way is made.
4. **Further out the country is exactly as it was.**
5. **Lakes:** a lake that reaches more than 30 tiles out of the field gets `shore` 4 unless its recipe says otherwise. This is the same code as before, now on by default.
6. **`apart` ring:** it becomes rock country in lobes, 5 to 18 tiles. The other place's ground runs 2 to 16 tiles into the country before the rock begins, but always at least 2 tiles inside the rock, and not at all near the player's place. The ring is taken only where it opens nothing to the player. On a land with little open country, it is also taken only if it closes little of it; otherwise the old ring stays. The step that cuts ways (`joined`) still sees the old ring.

**Three things tried and left out, because they changed play:**
- Rock growing 6 to 16 tiles everywhere: ponda lost 3 of its 5 villages.
- Taking country rock away near open field without the pocket check: sinhagad's start, which is cut off from the country, was joined to it.
- A shrinking of the closed edge that the recipes draw: this also opened sinhagad.

**Before and after** (the same picture as in part 4, the edge of the field dotted red; `lands/mended/p1_seams_a.jpg`, `p1_seams_b.jpg`; whole lands in `lands/mended/before/` and `after/`):
- **dewair: mended.** The thick wood runs on past the right and the lower edge of the field and ends in an uneven edge out in the country.
- **udayagiri: mended.** The rocky wood west of the field ends some tiles before the field, unevenly, and no longer on its edge.
- **delhi: mended.** The rocky ground north of the river runs on above the top edge of the field and past its corner, with an uneven edge.
- **bhopal: mended.** The lake out in the country has a natural shore instead of a rectangle. A small step in the north shore where it meets the field is left.
- **kaushambi: better, not gone.** The rock south of the river runs a few tiles past the edge of the field with an uneven edge. Near the corner of the field a faint line can still be made out at the scale of the whole land.
- **umrani: two thirds mended.** Over the left two thirds of the top edge the bank of rock now lies out in the country and bends away from the field. Over the right third it still runs along the edge, because there the ring lies near the player's own place, where it must start at the field.

**Checks (all measured).**
- **The field: identical.** `map.core` and everything on the field are the same in all 69 battles, seeds 1 to 3: every tile of `map.core`, the ground of the field (`terrain`, `variant`, `block`), and every man, house, tree and rock on it (script `driver/wide_same.mjs` on the laptop). Only the country differs.
- **The country.** Compared with the unchanged tool on the same base, all 64 lands:
  - 29 come out exactly the same;
  - none changes whether it has a base, nor whether its start is cut off;
  - closed rock round the field changes by 3 points or less, except umrani, 5 % → 13 %, which is the ring;
  - wood changes by 2 points or less;
  - 4 lands have villages of other sizes, and ponda has 4 villages instead of 5.
- **Tests.** `land`, `campaign`, `regions` and `levels` give the same result on the base and on the mended copy. `campaign`, `regions` and `levels` pass. `land` reports two faults, word for word the same on the base: itakhuli and kayamkulam, lands of the paused campaigns that this mend does not touch.
- **Battles:** every battle with a practice player, Standard, seeds 1 to 3, base against mended copy, 268 runs, none failed. A saved game came back the same in every run: the runner saves in the middle, loads, and goes on.
  - **Good plans:** won 209 of 222 runs on both copies.
  - **No orders:** won 3 of 201 on the base, 4 on the mended copy. The one more is tarain2, seed 2. Played again on seeds 4 to 13: no win with no orders on either copy, so over 13 seeds 0 against 1, which I take for chance.
  - dewair with no orders still never ends, as on the base (part 2).
- **New faults:** none seen. I looked at all 64 lands after the mend on contact sheets.

**Not measured:** the frame time of the drawing; easy and hard.

### Point 2: rivers that end in nothing or hook at the edge (ready to go in: the hooks; the rest needs a decision)

**Hand-in.** `tools/jobs/mends/wide_seams_2.patch.gz`, to be put on after `wide_seams_1` (checked: base + `_1` + `_2` applies cleanly). The rule alone is `wide_seams_2.code.patch`, 47 lines in `tools/geo/bigland.py`. With it come all lands written anew and `index.html` stamped again.

**What was measured first.** Every river end in the seven lands, and how far it lies from the edge of the field (steps of the field's grid; under 0 = already beyond the edge):

| Land | River, end | Steps inside the field | Carried on by the tool? |
|---|---|---|---|
| pune | Mutha, end | beyond (−2.0) | yes; this was the hook |
| kanchi | Vegavati, start | beyond (−15.9; the recipe asks for `bend`) | yes; this was the Z |
| mohi | Banas, start | 9.8 | no |
| kolhapur | Panchganga, both ends | 15.6 and 13.1 | no |
| chakan | stream, end | 11.0 | no |
| dindori | "from Vani", start | 11.5 | no |
| hotdish | Son, start | 15.4 | no |
| pune | Nagzhari, end | 13.3 | no |

**1. The hooks (pune, kanchi): mended by rule.**
- **Cause:** where a river of the field is carried on into the country, the new stretch went straight for the lowest ground from the first tile outside, so it left at a sharp angle (pune: a right angle on the edge; kanchi: a Z just outside it). The smoothing hardly acted at the joint.
- **Rule:**
  1. Out of the field, a river first runs on in its own direction until it is 7 + 2 × its width tiles clear of the field.
  2. After that it may not come back towards the field.
  3. Only then does it follow the ground, smoothed over a longer run (at least 4.5).
  4. A river whose end lies along the edge rather than across it keeps the old way.
- **Before and after** (`lands/mended/p2_rivers_a.jpg`):
  - pune: the Mutha now runs on past the edge and bends away in a soft S.
  - kanchi: the Vegavati now leaves the field in its own direction and winds on.

**2. Rivers that end 8 to 16 steps inside the field: not mended. This needs the owner's word.** mohi (Banas), kolhapur (Panchganga), chakan (stream), dindori ("from Vani"), hotdish (Son), and pune's Nagzhari end on the field itself, 8 to 16 steps from its edge (`p2_rivers_b.jpg`, `p2_rivers_c.jpg`: unchanged). To let them run on, water would have to be laid across those last tiles of the field, and that changes the ground the battle is fought on. `wide-seams.md` forbids that ("the old field itself ... never change"), so I left them.

Two ways, if the owner wants them:
- **(a)** Allow a narrow stream over those few field tiles, and check each of the six battles again.
- **(b)** Leave them as springs. A stream that rises in a meadow is not wrong in itself; only its blunt end is drawn as if cut.

**Field and checks.**
- The field and `map.core` are the same in 68 of 69 battles on seeds 1 to 3, and in all 69 for `map.core` and the ground of the field.
- **The exception is jaitpur:** two of Bangash's camps stand one tile from where they stood (fault 3 below).
- Compared with point 1, 44 of 64 lands come out exactly the same. No land changes whether it has a base or whether its start is cut off.
- Battles: every battle with a practice player on the lands that changed, plus pataliputra and hotdish once more, Standard, seeds 1 to 3, base against mended copy. That is 20 battles and 80 runs; none failed. Good plans: 64 of 69 won on both copies. No orders: 2 of 60 on both. No battle differs, jaitpur included, and no saved game came back different.

**3. A fault of the game found on the way (not mended; game code).**
- **What happens:** `raise` in `js/missions/kit.js` is given fractional places such as `spot(16, 46.4)`. It passes them through `canPlace` and `tileFree` to `map.idx(i, j)`, which does not round them. With j = 142.4 the test reads row 142, **column 244**, about 124 columns away in the country, instead of the tiles under the building.
- **What it does:** whether such a building of the field stands where the battle asks depends on what stands on an unrelated tile out in the country. Any change of the country can move it.
- **Here:** in jaitpur the country tile now holds a tree. Camp 636, which should stand at (120, 142.4) and did on the base, now stands at (119, 141.4); camp 637 is likewise one tile off.
- **The fix:** a `Math.floor` in `raise` or in `canPlace` would mend it. It would itself move such buildings once, so it is for the owner to decide. I have not changed it. I have told the test station.

### Where the seams work stands (stopped here at the owner's word)

| Point | State | Hand-in |
|---|---|---|
| 1. Straight seams (dewair, udayagiri, kaushambi, delhi, umrani, bhopal) | **done**: dewair, udayagiri, delhi, bhopal mended; kaushambi better, a faint line left near one corner; umrani mended over two thirds of the top edge | `wide_seams_1` (on the base) |
| 2. Rivers that end or hook (pune, kanchi, mohi, kolhapur, chakan, dindori, hotdish) | **done as far as allowed**: the hooks of pune and kanchi mended. The six ends that lie 8 to 16 steps inside the field are **not** mended: that needs water on the field, which `wide-seams.md` forbids. The owner's decision is wanted (see above). | `wide_seams_2` (after `_1`) |
| 3. Ruler-straight water, the cliff, the channel (pataliputra, hotdish, vatapi, panipat1556) | **left.** A rule was tried on the laptop and not checked, so nothing is handed in: rivers that the recipe draws straight beyond the field wander a little out there. What was seen so far: the country part of hotdish's coast and pataliputra's sandbanks bend with it. Vatapi's cliff out in the country comes from the measured heights (the real escarpment at Badami), so by the rule "real geography" I would keep it. Panipat's channel lies wholly on the field. | none |
| 4. Repeats (villages; tarain's emptiness) | **left.** A rule was tried on the laptop and not checked, so nothing is handed in. Villages in four patterns, 3 to 9 huts, some with a well, threshing floor or hedge. Plain country (tarain, panipat1556) gets dry stream beds, thorn hedges, fields and low rises. | none |

Also left for the owner: the fault of the game in `raise` / `map.idx` (point 2, fault 3), which can move buildings of a field when the country changes.
