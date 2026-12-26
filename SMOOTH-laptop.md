# Smoothness on the laptop's graphics card (job A)

Measured on 27 December 2026 with commit 6eb9b0b of `claude/wizardly-curie-rkbddg`. Three copies: `old` (the branch as it is), `smooth` (`smooth_a.patch`), `wide` (`smooth_a`, `wide_1`, `wide_1b`, `wide_2`, `wide_3`, `wide_4`). All patches went on without a conflict.

The computer: Intel Core Ultra 9 185H, 64 GB, NVIDIA GeForce RTX 4060 Laptop, on mains power, screen of 240 pictures a second (a frame can be as short as 4.2 ms). Installed Chrome, 1920x1080, **without a visible window**, drawing on the NVIDIA card. Other work (Blender among it) ran on the processor the whole time; I did not touch it. "Load" is all processors together during the step, my own test included.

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

## 3. `smooth` against `wide` in Panipat: The Vanguard

**In short:** the wide land scrolls well, but not quite as evenly. With the arrow keys, `wide` had 1, 7 and 7 frames over 50 ms in its three runs (the longest 58 to 113 ms); `smooth` had 0, 1 and 0. The memory grows little: after a walk over the whole land the page and the graphics process together held about 0.1 GB more than `smooth`.

| All three runs, `smooth` → `wide` | Frames per second (middle run) | Slowest 5% over (middle run) | Frames over 50 ms |
|---|---|---|---|
| First zoom out | 38 → 63 | 67 → 29 ms | 23 of 452 → 11 of 685 |
| Standing still | 203 → 92 | 8 → 17 ms | 0 of 2939 → 0 of 1718 |
| Arrow keys | 141 → 100 | 13 → 17 ms | 1 of 4060 → 15 of 3258 |
| Edge of the window | 114 → 104 | 13 → 17 ms | 0 of 3237 → 8 of 2708 |
| Zooming in and out | 125 → 87 | 13 → 17 ms | 5 of 2776 → 0 of 2307 |
| The army on the march | 101 → 83 | 17 → 17 ms | 0 of 2166 → 2 of 1555 |
| Men walking and fighting | 37 → 35 | 54 → 42 ms | 49 of 1405 → 36 of 961 |

- **Pair 1 is unfair to `wide`:** the load was 45% to 51% for `smooth` and rose from 38% to 91% while `wide` ran. In pairs 2 and 3 both had 91%, so those two compare best, though on a very busy computer.
- **The first zoom out does not compare the same thing.** `wide` allows at most a third of its land in the window, so it stops at zoom 0.68; `smooth` goes out to 0.47 and has to draw about twice the area. `smooth` stopped for up to 717 ms here, `wide` for up to 446 ms.
- "Zooming in and out" has the same difference.
- The army: 59 of ours sent at the 59 enemies. They met after about 7 seconds, and the view was put on the place where they met.
- In run 3 of `smooth` one frame took 712 ms while zooming in and out. It came once in six runs; I do not know why.

**Why `wide` works more while nothing moves.** I counted the ground pieces painted while the view stood still (one run each):

| | While the land is painted in the background | How long that takes | Afterwards |
|---|---|---|---|
| `smooth` | 5.7 to 6.4 ms of own work in a middle frame | about 11 seconds, up to 259 coarse pieces | 2 ms |
| `wide` | 7.5 to 8.5 ms | about 18 seconds, up to 400 pieces (its limit) | 3.5 to 4 ms |

What remains at the end, 2 ms against 3.8, is not the painting. `wide` has 2044 things on the land and `smooth` 326; whether that is the reason was not measured.

**Memory after the view had been over the whole land** (two runs each; rows from edge to edge at 2600 screen pixels a second; the load was 90% to 91%):

| | `smooth` | `wide` |
|---|---|---|
| Land that the view can cover | 3322 x 2117 map pixels | 6778 x 4101 |
| The game's own data, before → after | 314 → 323 MB | 323 → 324 MB |
| Ground pieces kept, before → after | 115 to 132 → 316 | 106 to 110 → 454 |
| Those pieces, reckoned from their size | 137 to 147 → 254 MB | 124 to 126 → 338 MB |
| Page (renderer), before → after | 770 → 825 MB | 808 → 917 MB |
| Page at its most, while moving | 849 MB | 989 MB |
| Graphics process, before → after | 993 → 1094 MB | 949 → 1099 MB |
| Graphics process at its most | 1155 MB | 1273 MB |
| Frames over 50 ms on the way | 13 and 15 of about 970 | 88 and 76 of about 1900 |

- Page and graphics process are the private memory that Windows reports. Eight seconds after the walk both had fallen again (`wide`: 825 and 981 MB).
- The memory on the card itself is not given: other programs used the card at the same time, and the total rose by several GB without my doing.
- This walk is about three times as fast as the arrow keys. At that speed 4 to 5 in 100 frames of `wide` were over 50 ms.

Frame times of every run:

| | Run | Frames per second | Middle frame | Slowest 5% over | Slowest 1% over | Longest | Over 50 ms | Load |
|---|---|---|---|---|---|---|---|---|
| **first zoom out** | smooth 1 | 85 | 8.3 ms | 16.7 | 150.1 | 237.5 | 4 of 244 | 50% |
|  | wide 1 | 119.8 | 8.3 ms | 12.5 | 20.8 | 24.9 | 0 of 323 | 47% |
|  | smooth 2 | 37.7 | 12.5 ms | 66.7 | 287.5 | 641.6 | 8 of 125 | 91% |
|  | wide 2 | 62.7 | 12.5 ms | 29.2 | 141.7 | 266.7 | 6 of 197 | 91% |
|  | smooth 3 | 21.8 | 16.6 ms | 287.5 | 716.9 | 716.9 | 11 of 83 | 91% |
|  | wide 3 | 51.4 | 12.5 ms | 37.5 | 179.1 | 445.9 | 5 of 165 | 91% |
| **standing still** | smooth 1 | 239.8 | 4.2 ms | 4.3 | 4.3 | 8.4 | 0 of 1203 | 49% |
|  | wide 1 | 160.4 | 4.3 ms | 8.4 | 12.5 | 16.7 | 0 of 802 | 38% |
|  | smooth 2 | 202.9 | 4.2 ms | 8.4 | 8.4 | 29.1 | 0 of 1018 | 91% |
|  | wide 2 | 90.9 | 8.5 ms | 16.7 | 20.8 | 25 | 0 of 456 | 91% |
|  | smooth 3 | 143.5 | 8.2 ms | 12.5 | 16.7 | 33.4 | 0 of 718 | 91% |
|  | wide 3 | 91.9 | 8.4 ms | 16.7 | 20.9 | 33.3 | 0 of 460 | 91% |
| **arrow keys** | smooth 1 | 176.2 | 4.2 ms | 8.4 | 12.6 | 37.5 | 0 of 1633 | 47% |
|  | wide 1 | 150.8 | 8.2 ms | 12.4 | 12.6 | 58.2 | 1 of 1397 | 58% |
|  | smooth 2 | 140.5 | 8.3 ms | 12.5 | 16.7 | 54.2 | 1 of 1304 | 91% |
|  | wide 2 | 99.8 | 8.4 ms | 16.7 | 41.7 | 108.2 | 7 of 932 | 91% |
|  | smooth 3 | 120.6 | 8.3 ms | 12.6 | 20.9 | 45.8 | 0 of 1123 | 91% |
|  | wide 3 | 99.5 | 8.4 ms | 16.7 | 41.7 | 112.5 | 7 of 929 | 90% |
| **edge of the window** | smooth 1 | 173.7 | 4.2 ms | 8.4 | 12.5 | 20.9 | 0 of 1399 | 48% |
|  | wide 1 | 128 | 8.3 ms | 12.5 | 16.7 | 70.6 | 2 of 1032 | 88% |
|  | smooth 2 | 114.2 | 8.3 ms | 16.6 | 20.9 | 33.4 | 0 of 920 | 91% |
|  | wide 2 | 102.2 | 8.4 ms | 16.7 | 29.2 | 108.3 | 3 of 832 | 91% |
|  | smooth 3 | 114.2 | 8.3 ms | 12.6 | 16.8 | 41.7 | 0 of 918 | 91% |
|  | wide 3 | 103.8 | 8.4 ms | 16.7 | 29.1 | 95.8 | 3 of 844 | 91% |
| **zooming in and out** | smooth 1 | 190.5 | 4.2 ms | 8.4 | 8.5 | 16.6 | 0 of 1270 | 45% |
|  | wide 1 | 162.7 | 4.2 ms | 12.4 | 12.6 | 20.7 | 0 of 1110 | 89% |
|  | smooth 2 | 124.6 | 8.3 ms | 12.6 | 16.7 | 33.3 | 0 of 847 | 91% |
|  | wide 2 | 86.9 | 12.4 ms | 16.7 | 20.9 | 25.1 | 0 of 611 | 91% |
|  | smooth 3 | 82.6 | 8.4 ms | 20.8 | 41.7 | 712.4 | 5 of 659 | 91% |
|  | wide 3 | 83.8 | 12.5 ms | 16.8 | 20.9 | 29.2 | 0 of 586 | 91% |
| **the army on the march** | smooth 1 | 165.9 | 4.2 ms | 8.4 | 12.5 | 29.1 | 0 of 998 | 51% |
|  | wide 1 | 101.3 | 8.4 ms | 16.6 | 20.9 | 45.8 | 0 of 608 | 90% |
|  | smooth 2 | 101 | 8.4 ms | 16.6 | 20.8 | 37.4 | 0 of 607 | 91% |
|  | wide 2 | 83.3 | 12.5 ms | 16.7 | 25 | 45.8 | 0 of 500 | 91% |
|  | smooth 3 | 93.5 | 8.4 ms | 16.8 | 25 | 50 | 0 of 561 | 91% |
|  | wide 3 | 74.4 | 12.5 ms | 20.9 | 29.2 | 58.3 | 2 of 447 | 91% |
| **men walking and fighting** | smooth 1 | 86.4 | 8.4 ms | 20.8 | 29.1 | 137.5 | 1 of 778 | 49% |
|  | wide 1 | 41.9 | 21 ms | 41.7 | 58.2 | 83.4 | 7 of 377 | 91% |
|  | smooth 2 | 37.3 | 25 ms | 54.2 | 79.2 | 91.6 | 20 of 336 | 91% |
|  | wide 2 | 35.2 | 29.1 ms | 41.7 | 50 | 66.7 | 3 of 317 | 91% |
|  | smooth 3 | 32.3 | 29.2 ms | 62.5 | 79.1 | 87.4 | 28 of 291 | 91% |
|  | wide 3 | 29.7 | 33.3 ms | 58.4 | 70.9 | 83.3 | 26 of 267 | 91% |

## 4. Where the time goes while scrolling (`smooth`)

**What to mend next, in this order:**

1. **Never paint more than one or two whole ground pieces in one frame.** `paint()` in `js/render.js:498` paints a piece at once wherever there would be a hole. In the first zoom out this happened for up to 19 pieces in one frame, and those frames took up to 552 ms, nearly all of it ground. That is the half-second stop of part 1. For a hole, something cheap for a moment would do: one flat colour, or a very coarse picture of the whole land made while loading.
2. **Make `groundWork` cheaper** (`js/ground.js:342`): 28% of all time on the NVIDIA card, by far the largest item. It reckons every point of the ground one by one. A worker (a second thread) would take it out of the frames altogether.
3. **Fewer single pictures per frame.** About 1050 are drawn in every frame of the town, from some 530 small canvases and 34 image files. On the Intel graphics the smoothing of the pictures matters far more (`station/intel-drawing.md`).

These are proposals from the measurements; none was tried. Everything here is `smooth_a.patch` on 6eb9b0b. The branch has had a renewed smoothing since (47f8119), which was not measured.

### The 15 functions that take the most time, NVIDIA

Ten seconds with the arrow keys over the large town, shortly after loading, so new ground is being painted. Middle of two runs (they agree within about 1 point), load 91% and 87%. The share is of all time, with the browser functions that each one calls directly.

| | Function | File and line | Share | Of that |
|---|---|---|---|---|
| 1 | `groundWork` | js/ground.js:342 | 28.5% | nearly all its own reckoning |
| 2 | `blit` | js/render.js:581 | 13.1% | `drawImage` 12.3% |
| 3 | `draw` | js/render.js:193 | 3.7% | |
| 4 | `step` | js/render.js:491 | 3.2% | |
| 5 | `groundSheet` | js/render.js:550 | 2.1% | `drawImage` 1.7% |
| 6 | `survey` | js/ground.js:287 | 1.8% | |
| 7 | `tintFrame` | js/sprites.js:235 | 1.6% | |
| 8 | `tick` | js/game.js:597 | 1.4% | |
| 9 | `drawTerrain` | js/render.js:476 | 1.1% | |
| 10 | `bumps` | js/ground.js:36 | 1.1% | |
| 11 | a nameless function | js/ground.js:347 | 0.9% | |
| 12 | a nameless function | js/ground.js:457 | 0.8% | |
| 13 | `frame` | js/main.js:284 | 0.8% | |
| 14 | `between` | js/ground.js:335 | 0.8% | |
| 15 | `drawBuilding` | js/render.js:640 | 0.8% | |

- With everything it calls, `drawTerrain` takes 43% of all time, and `paint` (whole pieces at once) 15% to 18%.
- The dearest lines of `groundWork`, in a third run: 432 (the colours of a point, 20% of the function), 398 (grass or bare earth, 11%), 357 (the fields of a row, 11%), 370 (grain and wobble, 9%).
- With the profile running, 1 in 100 frames took over 154 and 188 ms. In part 1 there were none over 50 ms while scrolling, because those runs zoomed and waited first. So a player who scrolls at once after loading will feel some jerks.

### Intel graphics: drawing, reading back, or our own code?

**Mostly handing the drawings to the card. Not reading back, and only partly our own code.**

- The browser's graphics process was busy 95% of the time, and 8.7 of 10 seconds went into one step, the flush that hands the drawings over: about 13 to 16 ms each, against 0.2 ms on the NVIDIA card. Meanwhile our own code was idle for 33% to 37% of the time (NVIDIA: 1%).
- Reading back (`getImageData`) took 2.4% and 7.5% of the time in the two runs. It comes from `take` (js/weathering.js:108) and, in one run, `dyed` (js/bits.js:71).
- Largest of our own functions: `groundWork` 21%, `blit` 4.4%, `step` 2.3%, `take` 1.9%, `draw` 1.8%; all others below that.

Then one kind of drawing was left out at a time, after all ground was painted (two rounds each, frames per second):

| Left out | Intel | NVIDIA |
|---|---|---|
| nothing | 7.0, 6.8 | 63, 63 |
| pictures from the small canvases (about 310 a frame) | 11.5, 12.3 | 79, 27 (disturbed) |
| pictures from image files (about 750 a frame) | 5.7, 9.2 | 88, 86 |
| the ground sheet | 6.2, 7.9 | 62, 63 |
| fog | 6.5, 7.7 | 65, 64 |
| filled areas | 5.5, 8.3 | 65, 70 |
| all pictures | 11.2, 18.0 | 118, 111 |
| everything (nothing is drawn) | 240, 240 | 240, 237 |
| instead: ground drawn piece by piece, as in `old` | 3.1, 4.0 | 61, 64 |

- **Corrected on 27 December (`station/intel-drawing.md`):** the real cause on the Intel graphics is the smoothing of the pictures. With `imageSmoothingQuality` "low" the town runs at 97 to 111 pictures a second instead of 11 to 19, with all small canvases still drawn.
- On the Intel graphics **the many small canvases cost the most of what I could separate**; large pictures (ground sheet, fog) hardly count. The ground as one sheet, new in `smooth`, about doubles the speed there.
- **Part of the cause stays open:** without any pictures it still made only 11 to 18 frames a second. What is left then (shapes, shadows, writing, the small map) was not separated.
- The Intel numbers swing by up to a half from round to round. The load was 90%, and the Intel card also drew the desktop and other browser windows. The NVIDIA card was shared with Blender during parts of this evening.
