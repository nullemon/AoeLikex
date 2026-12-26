# Smoothness on the laptop's graphics card (job A)

Measured on 27 December 2026 with commit 6eb9b0b of `claude/wizardly-curie-rkbddg`. Three copies: `old` (the branch as it is), `smooth` (`smooth_a.patch`), `wide` (`smooth_a`, `wide_1`, `wide_1b`, `wide_2`, `wide_3`, `wide_4`). All patches went on without a conflict.

The computer: Intel Core Ultra 9 185H, 64 GB, NVIDIA GeForce RTX 4060 Laptop, on mains power, screen of 120 pictures a second. Installed Chrome, 1920x1080, **without a visible window**, drawing on the NVIDIA card. Other work (Blender among it) ran on the processor the whole time; I did not touch it. "Load" is all processors together during the step, my own test included.

## 1. `old` against `smooth` in a large town

**In short:** `smooth` takes the jerks out of scrolling. While scrolling, the slowest 5 in 100 frames took over 46 to 63 ms with `old` and over 13 to 21 ms with `smooth`. **No frame at all took over 50 ms** while standing, scrolling or zooming in and out in any of the four runs with `smooth`; `old` had 7 to 65 of them per scrolling step. **The first zoom out is not mended:** both copies still stop for about half a second.

| Middle value of the four runs | Frames per second, old → smooth | Slowest 5% over, old → smooth | Frames over 50 ms in all four runs, old → smooth |
|---|---|---|---|
| First zoom out | 22 → 18 | 238 → 310 ms | 50 of 350 → 46 of 308 |
| Standing still | 57 → 64 | 42 → 21 ms | 22 of 1062 → 0 of 1261 |
| Arrow keys | 57 → 108 | 50 → 17 ms | 95 of 2057 → 0 of 4035 |
| Edge of the window | 36 → 100 | 56 → 17 ms | 152 of 1190 → 0 of 3189 |
| Zooming in and out | 61 → 62 | 42 → 21 ms | 24 of 1768 → 0 of 1810 |
| Men walking and fighting | 36 → 46 | 59 → 42 ms | 143 of 1311 → 32 of 1694 |

The town: seed 11, built by the game's own computer player to Kila Age: 67 buildings, 42 people, 3024 things on a land of 182 tiles. One run at a time, in turn. Real arrow keys, the real pointer at the edge of the window, the real wheel. For the men, 60 of ours and 40 enemies (spearmen and archers) were put beside the town hall and sent at each other; 11 to 14 enemies fell in each run.

- Runs 1 and 2 had 47% to 67% load. **In run 3 the load rose while `old` was running** (52% to 91%) and stayed at 91% for `smooth`, so that pair is unfair to `smooth`. I added pair 4, with both at about 91%.
- The middle frame hardly changes, except at the edge of the window (`old` 8 to 42 ms, `smooth` 8 to 13 ms). What became much shorter are the slow frames, which a player sees as jerks.
- Standing still, `smooth` spends slightly more on a middle frame (11 ms of own work against 9 in the two calm pairs), but has none of the long ones.
- First zoom out: the longest frame was shorter with `smooth` in every pair (`old` 592 to 708 ms, `smooth` 413 to 658 ms), but the slowest 5 in 100 were longer in three of the four pairs, and the number of frames over 50 ms is about the same. It was measured once in each run, right after loading, about 2 seconds after the town appeared.
- Not measured: a visible window, other screens, sound (it was off).

Frame times of every run:

| | Run | Frames per second | Middle frame | Slowest 5% over | Slowest 1% over | Longest | Over 50 ms | Load |
|---|---|---|---|---|---|---|---|---|
| **first zoom out** | old 1 | 21.8 | 20.8 ms | 262.5 | 695.8 | 695.8 | 12 of 95 | 57% |
|  | smooth 1 | 27.3 | 20.8 ms | 120.8 | 316.7 | 412.5 | 10 of 103 | 51% |
|  | old 2 | 21.4 | 20.9 ms | 187.4 | 620.8 | 620.8 | 14 of 90 | 49% |
|  | smooth 2 | 22.1 | 20.9 ms | 262.5 | 420.8 | 420.8 | 12 of 88 | 67% |
|  | old 3 | 22 | 20.9 ms | 212.5 | 591.5 | 591.5 | 10 of 92 | 52% |
|  | smooth 3 | 13.8 | 29.2 ms | 358.3 | 508.3 | 508.3 | 12 of 67 | 91% |
|  | old 4 | 14.8 | 29.2 ms | 308.3 | 708.4 | 708.4 | 14 of 73 | 91% |
|  | smooth 4 | 11.6 | 33.3 ms | 379.1 | 658.3 | 658.3 | 12 of 50 | 91% |
| **standing still** | old 1 | 56.7 | 12.5 ms | 41.7 | 54.1 | 70.8 | 4 of 284 | 52% |
|  | smooth 1 | 75.9 | 12.5 ms | 16.8 | 20.9 | 29.2 | 0 of 380 | 47% |
|  | old 2 | 56.9 | 12.5 ms | 41.6 | 54.1 | 104.3 | 3 of 285 | 52% |
|  | smooth 2 | 72.7 | 12.5 ms | 16.8 | 20.9 | 25.1 | 0 of 364 | 59% |
|  | old 3 | 56.5 | 12.5 ms | 41.7 | 50 | 58.4 | 2 of 282 | 55% |
|  | smooth 3 | 55.3 | 16.7 ms | 25 | 29.2 | 29.2 | 0 of 277 | 91% |
|  | old 4 | 42.2 | 16.7 ms | 54.1 | 58.3 | 58.3 | 13 of 211 | 91% |
|  | smooth 4 | 48 | 20.8 ms | 29.2 | 33.4 | 41.8 | 0 of 240 | 91% |
| **arrow keys** | old 1 | 61.4 | 8.3 ms | 45.8 | 62.3 | 70.9 | 15 of 571 | 53% |
|  | smooth 1 | 127.5 | 8.3 ms | 12.6 | 16.7 | 20.9 | 0 of 1184 | 51% |
|  | old 2 | 62.3 | 8.3 ms | 45.8 | 54.1 | 66.6 | 7 of 584 | 53% |
|  | smooth 2 | 121.5 | 8.3 ms | 16.6 | 16.8 | 25.1 | 0 of 1129 | 56% |
|  | old 3 | 53.2 | 8.4 ms | 54.2 | 79.1 | 87.4 | 30 of 505 | 72% |
|  | smooth 3 | 89.5 | 8.5 ms | 16.8 | 25 | 29.3 | 0 of 834 | 91% |
|  | old 4 | 42.1 | 16.6 ms | 54.3 | 66.7 | 79.1 | 43 of 397 | 91% |
|  | smooth 4 | 95.4 | 8.4 ms | 16.8 | 24.9 | 33.3 | 0 of 888 | 91% |
| **edge of the window** | old 1 | 47.5 | 8.4 ms | 50 | 58.4 | 75 | 18 of 384 | 51% |
|  | smooth 1 | 109.1 | 8.4 ms | 16.5 | 20.8 | 25 | 0 of 879 | 56% |
|  | old 2 | 42.1 | 25 ms | 50.1 | 58.5 | 66.6 | 18 of 341 | 58% |
|  | smooth 2 | 111.5 | 8.3 ms | 12.6 | 20.8 | 29.2 | 0 of 900 | 55% |
|  | old 3 | 29.6 | 41.7 ms | 62.5 | 79.1 | 79.2 | 65 of 242 | 91% |
|  | smooth 3 | 84.2 | 12.5 ms | 20.8 | 20.9 | 33.4 | 0 of 679 | 91% |
|  | old 4 | 27.3 | 41.7 ms | 62.4 | 66.7 | 71 | 51 of 223 | 91% |
|  | smooth 4 | 90.7 | 8.4 ms | 16.8 | 24.9 | 33.3 | 0 of 731 | 91% |
| **zooming in and out** | old 1 | 70.7 | 12.5 ms | 37.4 | 50 | 62.5 | 5 of 508 | 56% |
|  | smooth 1 | 73.4 | 12.5 ms | 16.7 | 20.9 | 25.1 | 0 of 520 | 60% |
|  | old 2 | 70.1 | 12.5 ms | 33.3 | 45.8 | 58.4 | 3 of 495 | 57% |
|  | smooth 2 | 76.4 | 12.5 ms | 16.7 | 20.9 | 25.1 | 0 of 541 | 54% |
|  | old 3 | 51.9 | 16.7 ms | 45.9 | 58.3 | 62.5 | 9 of 386 | 90% |
|  | smooth 3 | 51.1 | 20.8 ms | 25.1 | 33.3 | 41.6 | 0 of 378 | 91% |
|  | old 4 | 52 | 16.7 ms | 45.8 | 54.2 | 66.6 | 7 of 379 | 91% |
|  | smooth 4 | 50 | 20.8 ms | 29.2 | 33.2 | 45.9 | 0 of 371 | 91% |
| **men walking and fighting** | old 1 | 40.4 | 20.8 ms | 54.4 | 70.7 | 83.4 | 28 of 363 | 60% |
|  | smooth 1 | 57.7 | 16.7 ms | 33.3 | 41.7 | 70.9 | 1 of 519 | 50% |
|  | old 2 | 42.1 | 20.7 ms | 50 | 66.6 | 116.7 | 17 of 379 | 55% |
|  | smooth 2 | 54.2 | 16.7 ms | 33.3 | 45.9 | 75 | 2 of 488 | 63% |
|  | old 3 | 32.4 | 25 ms | 66.7 | 87.4 | 104.2 | 49 of 292 | 86% |
|  | smooth 3 | 37.7 | 24.9 ms | 50 | 70.9 | 141.6 | 15 of 339 | 91% |
|  | old 4 | 30.8 | 25.1 ms | 62.6 | 91.7 | 95.9 | 49 of 277 | 91% |
|  | smooth 4 | 38.6 | 21 ms | 49.9 | 79.3 | 108.4 | 14 of 348 | 90% |

## 2. Are the pictures the same?

**Yes, as far as the eye can tell.** The game stood still at the same moment (17:30 in the same town) in both copies, and the pictures were compared point by point. As a check, `old` was also compared with a second run of `old`: at rest these two were equal in every point, so what is left is the patch.

| `old` against `smooth` | Points that differ at all | By more than 8 of 255 | Largest difference |
|---|---|---|---|
| Near (zoom 1.15) | 0.009% | none | 6 |
| Middle (0.8) | 0.002% | none | 6 |
| Right out (0.4) | 0.006% | 9 single points | 44 |
| While the view glides, zoom 1.15 | 0.301% | only in the small map | see below |
| At rest after that glide | 0.274% | none | 2 |
| While it glides back, zoom 0.8 | 0.085% | only in the small map | see below |
| At rest after that | 0.041% | none | 1 |

- The glides are my addition: `smooth` keeps the ground as one sheet and moves it along, so seams could only show after moving. **There are none.**
- In the small map the frame of the view and the colours are drawn a moment earlier or later. Two runs of `old` differ there too (by up to 152 while moving), so this is not a fault.
- Not measured: how long new ground stays coarse in `smooth` when the view moves fast into land that was never painted. In these pictures all pieces had time to be finished.

![old on the left, smooth on the right, at three zooms](smooth-shots/old-left-smooth-right.jpg)
