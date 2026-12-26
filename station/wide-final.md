# NOT READY YET: (1) Haldighati on the wide land scrolls at half the speed, and its ground takes 20 seconds to be painted after loading instead of 10. (2) Four of the new lands have places that cannot be reached, one of them in the present game (Panhala 1673). The battles themselves are fine: the good plan wins as often as before, and giving no orders loses except in Tarain and Narrai 2, as on the old land.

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

## d) Frame times on the graphics card

**In short: the open matches hold up. The two battles are slower on the wide land, mostly while its ground is painted.** After loading Haldighati this takes about 20 seconds instead of about 10, at some 50 to 70 frames a second. Once it is done, standing still is nearly as fast as before (190 to 201 against 211 to 231). Scrolling over Haldighati stays slow: 53 frames a second against 114 and 121, with 21 and 22 frames over 50 ms against 6 and 7.

Old is the branch as it is (f81cc21, which has the smoother ground), wide is the same with the seven patches. Measured as in SMOOTH-laptop.md: installed Chrome without a window, 1920x1080, NVIDIA RTX 4060 Laptop, real keys, pointer and wheel, two runs of each, in turn, one at a time. All processors together were at 66% to 90%, my own test included; Blender and one more browser of another thread were working. No page error in any run.

**Panipat: The Vanguard (large)**

| | Frames per second, old | wide | Slowest 5% over, old | wide | Frames over 50 ms, old | wide | Own work, middle, old | wide |
|---|---|---|---|---|---|---|---|---|
| First zoom out | 57, 55 | 85, 70 | 37, 29 ms | 21, 25 ms | 6, 5 | 0, 1 | 8, 9 ms | 9, 10 ms |
| Standing still | 237, 232 | 108, 109 | 4, 4 ms | 17, 13 ms | 0, 0 | 0, 0 | 2, 2 ms | 7, 7 ms |
| Arrow keys | 153, 150 | 107, 109 | 12, 12 ms | 17, 17 ms | 1, 0 | 4, 4 | 5, 5 ms | 7, 6 ms |
| Edge of the window | 151, 142 | 118, 116 | 9, 9 ms | 13, 17 ms | 0, 0 | 1, 1 | 5, 5 ms | 6, 6 ms |
| Zooming in and out | 160, 157 | 143, 133 | 9, 9 ms | 13, 13 ms | 0, 0 | 0, 0 | 5, 5 ms | 4, 5 ms |
| The army on the march | 135, 136 | 124, 106 | 12, 12 ms | 13, 17 ms | 0, 0 | 2, 0 | 7, 7 ms | 7, 8 ms |
| Men walking and fighting | 58, 71 | 33, 36 | 29, 25 ms | 46, 46 ms | 0, 1 | 7, 14 | 11, 10 ms | 28, 24 ms |

**Haldighati (medium)**

| | Frames per second, old | wide | Slowest 5% over, old | wide | Frames over 50 ms, old | wide | Own work, middle, old | wide |
|---|---|---|---|---|---|---|---|---|
| First zoom out | 38, 37 | 43, 45 | 108, 67 ms | 46, 46 ms | 9, 8 | 3, 6 | 12, 12 ms | 17, 15 ms |
| Standing still | 212, 207 | 56, 57 | 8, 8 ms | 42, 38 ms | 0, 0 | 6, 3 | 2, 2 ms | 14, 13 ms |
| Arrow keys | 114, 121 | 53, 53 | 25, 21 ms | 50, 46 ms | 6, 7 | 21, 22 | 6, 5 ms | 10, 10 ms |
| Edge of the window | 111, 105 | 65, 66 | 25, 25 ms | 33, 33 ms | 12, 14 | 15, 13 | 6, 6 ms | 9, 9 ms |
| Zooming in and out | 135, 129 | 59, 54 | 13, 13 ms | 33, 42 ms | 2, 4 | 5, 8 | 4, 4 ms | 11, 11 ms |
| The army on the march | 96, 90 | 79, 74 | 21, 21 ms | 25, 33 ms | 1, 3 | 5, 2 | 5, 5 ms | 8, 9 ms |
| Men walking and fighting | 51, 66 | 35, 36 | 33, 29 ms | 58, 71 ms | 5, 10 | 33, 43 | 15, 9 ms | 21, 16 ms |

**Open match, 128 against 188**

| | Frames per second, old | wide | Slowest 5% over, old | wide | Frames over 50 ms, old | wide | Own work, middle, old | wide |
|---|---|---|---|---|---|---|---|---|
| First zoom out | 26, 26 | 26, 27 | 142, 92 ms | 138, 79 ms | 8, 12 | 9, 7 | 23, 24 ms | 21, 23 ms |
| Standing still | 57, 61 | 56, 57 | 25, 21 ms | 25, 25 ms | 0, 0 | 0, 0 | 15, 14 ms | 15, 14 ms |
| Arrow keys | 104, 110 | 78, 92 | 21, 17 ms | 25, 21 ms | 0, 0 | 0, 0 | 7, 6 ms | 9, 7 ms |
| Edge of the window | 90, 96 | 90, 93 | 17, 17 ms | 21, 21 ms | 0, 0 | 0, 0 | 9, 8 ms | 8, 7 ms |
| Zooming in and out | 58, 62 | 49, 52 | 21, 21 ms | 29, 29 ms | 1, 0 | 0, 0 | 15, 14 ms | 17, 17 ms |
| Men walking and fighting | 43, 47 | 45, 52 | 46, 46 ms | 38, 33 ms | 12, 17 | 10, 6 | 17, 15 ms | 17, 14 ms |

**Open match, 152 against 219**

| | Frames per second, old | wide | Slowest 5% over, old | wide | Frames over 50 ms, old | wide | Own work, middle, old | wide |
|---|---|---|---|---|---|---|---|---|
| First zoom out | 21, 18 | 24, 33 | 200, 242 ms | 167, 75 ms | 10, 13 | 10, 7 | 22, 26 ms | 21, 19 ms |
| Standing still | 53, 54 | 45, 47 | 25, 25 ms | 33, 29 ms | 0, 0 | 1, 0 | 16, 16 ms | 19, 19 ms |
| Arrow keys | 84, 91 | 94, 99 | 21, 21 ms | 21, 21 ms | 0, 0 | 0, 0 | 8, 7 ms | 7, 7 ms |
| Edge of the window | 78, 83 | 98, 97 | 21, 21 ms | 21, 21 ms | 0, 0 | 0, 0 | 9, 9 ms | 7, 7 ms |
| Zooming in and out | 53, 50 | 52, 52 | 25, 29 ms | 29, 29 ms | 0, 0 | 0, 0 | 15, 16 ms | 16, 15 ms |
| Men walking and fighting | 39, 44 | 39, 42 | 42, 42 ms | 50, 50 ms | 10, 11 | 15, 19 | 20, 17 ms | 19, 17 ms |

- **"Standing still" in these tables is measured soon after loading, while the wide land is still being painted.** I followed this separately, one run each:

| Standing still after loading | Old | Wide |
|---|---|---|
| Haldighati: painting ends after | about 10 s | about 20 s |
| Haldighati: frames per second, before and after that | 65 to 102, then 211 to 231 | 50 to 72, then 190 to 201 |
| Panipat: painting ends after | about 7.5 s | about 12.5 s |
| Panipat: frames per second, before and after that | 143 to 188, then 240 | 124 to 135, then 235 |

- **Haldighati while scrolling:** a profile of about 8 seconds, two runs each, gives painting the ground (`groundWork`) 8.4 ms a frame against 5.1 to 5.2, and in it the hills (`raise`) 3.4 against 1.7. When the land is fully painted, drawing what stands behind things (`js/behind.js`) takes 1.6 to 1.8 ms against 0.3. The number of trees and rocks (4305 against 473) is not the main reason.
- `07_smooth_b1.patch` shortens the long frames of Haldighati on the old land (`station/smooth-b1.md`). Not measured together with the wide lands.
- **The fight in Panipat** is slower too: 33 and 36 frames a second against 58 and 71.
- **First zoom out:** in the battles wide has fewer long frames, because it may not zoom out as far (0.72 against 0.47 and 0.50). In the open matches there is no clear difference.
- **Open matches:** no loss that stands out from the scatter between two runs, except standing still at 219 (45 and 47 a second against 53 and 54). The towns are not the same: each was built by the game's own player on its own land (67 to 70 buildings, 35 to 42 people).
- In Haldighati the armies stand close together from the start, so "the army on the march" already contains fighting.
- Not measured: a visible window, the Intel graphics, phones.
