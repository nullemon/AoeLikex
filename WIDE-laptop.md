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
