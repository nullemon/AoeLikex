# NOT READY YET: four of the new lands have places that cannot be reached, one of them in the present game (Panhala 1673). The battles themselves are fine: the good plan wins as often as before, and giving no orders loses except in Tarain and Narrai 2, as on the old land.

Tested: `claude/wizardly-curie-rkbddg` at `f81cc21` with the seven patches of `03_wide_final.tar.gz` as renewed at 18:15 UTC (`1-bigland_1` to `7-bigland_mend`). All seven went on in order without a conflict. "Unpatched" is the same commit without them. 27 December 2026, ten processes at a time, below normal priority. A first run with the older archive was stopped; none of its numbers are used here.

## a) The general tests

| Test | Result |
|---|---|
| `levels`, `quiet`, `campaign`, `played`, `regions` | no fault |
| `land` | **4 of 71 lands fail**, and the test stops half way (see below) |

| Land | What is wrong | Unpatched |
|---|---|---|
| **panhala1673** (used by the campaign) | a pocket of 157 tiles at (62, 23) is shut in; besides it the fort above, which is apart on purpose | only the fort |
| itakhuli | nearly all of the land is cut off from the place where the test's men stand: only 619 tiles hang together, 11,240 at (88, -18) are out of reach | no fault |
| kayamkulam | a pocket of 120 tiles at (38, 117) is shut in | no fault |
| saraighat | the place for the player's village at (111, 113) cannot be reached by the enemy. The Brahmaputra lies between the banks, so this may be meant, and only the new check does not know it | no fault |

- Itakhuli, Kayamkulam and Saraighat belong to the paused campaigns and are not in `js/campaigns.js`. **Only Panhala 1673 concerns the present game.**
- **`land.mjs` breaks off at `regions_wide`.** That file in `js/lands/` is not a land, but the test takes it for one ("the land regions_wide has not been fetched"). The test leaves out only `regions`; it must leave out `regions_wide` too. I ran the 14 lands after it by name.

## b) The battles

66 battles with a practice player, every good plan, and no orders at all, Standard, seeds 1 to 4; First Tarain with no orders as well. Same program as in WIDE-laptop.md, part 2 (`wide_play.mjs`), so the numbers can be compared. No saved game came back different.

| | Now | WIDE-laptop.md, wide land, 3 seeds | WIDE-laptop.md, old land, 3 seeds |
|---|---|---|---|
| Good plan won | **280 of 296** (95%) | 207 of 222 (93%) | 210 of 222 (95%) |
| No orders won | **4 of 268** | 7 of 201 | 4 of 201 |

Good plans that did not always win:

| Battle | Now | Before, wide | Before, old land |
|---|---|---|---|
| chittor (two plans) | 5 of 8 | 4 of 6 | 5 of 6 |
| umrani (two plans) | 6 of 8 | 5 of 6 | 6 of 6 |
| kondavidu | **1 of 4** | 3 of 3 | 2 of 3 |
| mahoba, khanwa, udayagiri | 3 of 4 | 2 of 3 | 2 of 3 |
| tarain2, delhi | 3 of 4 | 2 of 3 | 3 of 3 |
| umberkhind, bhopal | 3 of 4 | 3 of 3 | 3 of 3 |
| jaitpur | 3 of 4 | 3 of 3 | 2 of 3 |

- **Kondavidu looked bad, so I played ten seeds on both:** wide 6 of 10, unpatched 8 of 10. That is no proven difference.
- The others differ by one battle, which is within chance. I did not play more seeds for them.
- **Won with no orders:** First Tarain 2 of 4, `narrai2` 2 of 4. Both are known from the old land.
- **Dewair with no orders never ends** (4 of 4, stopped after 25 minutes), as on the old land.
- `hydaspes.mjs`: won 4 of 4. It has no fixed places; it asks the game where the player begins.
- `kalinga.mjs`: won 4 of 4. **It was mended** by patch 7.
- `tarain.mjs`: wings 3 of 4, hold 2 of 4.

## c) Men who leave the old field

Counted once a second in all runs of b), both sides. **Of the six named battles, Mahoba and Sonpet are mended: nobody leaves.** In 59 of 67 battles nobody left at all.

| Battle | Who, where and when | Runs |
|---|---|---|
| **tarain2** | 80 of ours and 56 of theirs follow each other off the field while fighting, up to 23 at once. **Only when the player gives no orders;** with the good plan nobody leaves | 4 of 4 without orders, 0 of 4 with |
| lastride | Sidhoji's ten riders and he himself ride back at the start. They are out of the fight by the story, so this seems meant | 8 of 8 |
| kanchi | the supply cart and six spearmen of ours take a way outside the field, about 60 seconds in | 4 of 4 with the good plan |
| bazbahadur | one to three riders of Malwa at (39, 118), standing without an order | 8 of 8 |
| pratapgad | one or two horsemen of Bijapur near (125, 47) | 4 of 4 with the good plan |
| narmada | Pulakeshin with eight spearmen and Harsha, late, near (51, 5) | 1 of 8 |
| jaitpur | one Mughal horseman | 2 of 8 |
| delhi | one Maratha horseman at 27 seconds | 2 of 8 |

Where the men stand is given in tiles of the old land. Not measured: Easy and Hard; whether a man who left ever comes back; what the wide country looks like (that is part e, another thread).

## d) Frame times

Follow.
