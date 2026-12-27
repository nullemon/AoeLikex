# GOOD: the big lands run smoothly on both cards, and the mended drawing works. No single picture over 300 ms while zooming (longest 125 on the big lands, 278 in the large town, both Intel). Two small faults in how the game judges the graphics, see below.

Complete, 27 December 2026, 20:15. Runs from 18:38 to 20:05, alone on the laptop, on mains. 44 runs, no page error.

**What was wanted**
| | |
|---|---|
| NVIDIA plain as fast as `draw=old` | nearly. Large town: standing 89 and 94 pictures a second (old 96), scrolling 129 and 130 (127), zooming 159 and 158 (176). Big lands: usual picture mostly within 10%, at Chittor calm 7.3 and 7.1 ms (old 5.9) and by the edge 7.6 and 8.2 (6.2) |
| Intel plain as fast as `draw=kept` | yes, once the game has noticed the weak graphics. Large town: standing 57 and 53 (kept 55, old 17), scrolling 25 and 24 (25, old 13), zooming 90 and 74 (77, old 64) |
| no picture over 300 ms while zooming | yes. Longest on NVIDIA 37 ms on the big lands and 68 in the town; on Intel 125 and 278. The town on Intel comes near the limit |
| `ready` and `weak` at the end | below for every run. `weak` was never set |

**Fault 1: a strong card can be taken for a weak one.** In one of the twelve plain runs of the three places on NVIDIA (`nvidia_open_new2`) the kept pictures were switched on when the battle began and stayed on: battle 10.2 ms a picture, in the other three plain runs there 7.5 to 7.7. Read in `judge()` in js/render.js, not tried by itself: the trial begins when 0.8 seconds go slower than 36 pictures a second, whatever the reason. A single short stutter is enough, here probably my own putting of 200 men onto the field. The next second is faster anyway, so the trial counts as a success and the way stays for the rest of the visit. Any stutter of a player's computer could do the same. A guard: two or three slow stretches in a row before the trial, or a second look later.

**Fault 2: Intel gets the faster way late when the view is only fairly slow.** In the open match on Intel the calm view ran at 12.1 to 12.4 ms with `ready` still false in all four plain runs; with `draw=kept` it was 5.1 ms (one run). 12 ms are 80 pictures a second, so nobody suffers from it.

**Big lands against online, usual picture in ms**
- NVIDIA: Chittor (26,092 to 61,262 tiles) calm 4.7 to 6.1 before, 7.1 to 7.3 now; by the edge 4.6 to 4.9, now 7.6 to 8.2; battle of 200 12.7 to 14.2, now 14.4 to 15.1. Panipat (48,118 to 53,222 tiles) calm 4.6 to 5.6, now 6.6 to 7.3; battle 9.7 to 10.3, now 11.5.
- Intel: Chittor calm 14.1 to 19.1 before, 12.4 to 12.9 now; battle 21.6 to 32.4, now 27.5 to 27.6. Panipat calm 5.9 to 6.4, now 7.5 to 7.6; battle 18.2 to 19.2, now 17.5 to 19.1.
- The heaviest scene is the battle of 200 at Chittor on Intel: about 36 pictures a second, the slowest 1 in 100 at 70 ms.
- The open match has the same land in both copies (the largest that can be chosen, 48,407 tiles).

**Order to 60 men across the land** (Chittor 108 steps, Panipat 88, open match 100): the longest picture was 25 to 46 ms on both cards in the plain runs of the big lands; the reckoning of the ways never held the game up for more than 20 ms there.

**Not measured:** Firefox and Edge; rain and night on the big lands; memory; the look for faults in the picture; `smooth_1.patch` (it did not exist at the time).

## The large town of speed.md (71 buildings) on version 63: pictures a second / longest picture in ms

| | time | standing | scrolling | zooming without pause | zooming, 2 s rest | kept pictures at the end |
|---|---|---|---|---|---|---|
| nvidia, plain, first | 19:51:41 | 89.4 / 51 | 128.5 / 21 | 158.9 / 68 | 166.5 / 35 | no |
| nvidia, draw=old | 19:53:20 | 95.9 / 52 | 126.7 / 39 | 175.5 / 26 | 177.7 / 33 | no |
| nvidia, draw=kept | 19:54:54 | 67.5 / 52 | 95.8 / 43 | 116.7 / 214 | 131.3 / 201 | yes |
| nvidia, plain, second | 19:56:22 | 94.4 / 51 | 130.1 / 50 | 157.9 / 66 | 168.1 / 33 | no |
| intel, plain, first | 19:58:01 | 57.3 / 64 | 24.8 / 125 | 89.9 / 202 | 108.7 / 110 | yes |
| intel, draw=old | 19:59:29 | 16.8 / 210 | 12.8 / 333 | 64.3 / 143 | 84 / 157 | no |
| intel, draw=kept | 20:01:03 | 54.8 / 56 | 24.9 / 125 | 77 / 221 | 110.7 / 110 | yes |
| intel, plain, second | 20:03:16 | 52.5 / 58 | 23.7 / 134 | 74.3 / 278 | 110.4 / 107 | yes |

For comparison, before the mend (e7a045e, speed.md): NVIDIA standing 88 and 62, zooming 47 and 42; Intel zooming with single pictures of 1,185 and 1,331 ms.

## How it was measured

- online = `867176b` ("Version 63"). Big lands = the same with large_grid and large_1 to large_9 and inside.patch. Compared with "Version 65" (af983aa), which came online meanwhile: drawing, lands, rules and units are the same, 12 files differ by a few lines (single battles, js/ai.js, js/rivals.js).
- Three ways: plain, `?draw=old`, `?draw=kept`. Order: online, big, big old, big kept, big, online.
- Chrome 159, normal visible window, 1920x1080, scale 1, muted, no limit lifted, screen of 240 Hz. Real mouse for edge, wheel, box and orders. Weather fixed (dry), saving switched off. Load of the processor before each run below.
- Panipat is `panipat_vanguard`. The open match: seed 7, Punjab, size 219 (the largest that can be chosen), age 4, one opponent.
- The place of the view is the most open ground near one's own hall, so at Chittor and Panipat it is not the same place on the old and the new land. 60 men and 200 men are put there by the script and cannot die.
- Every cell: usual picture / slowest 1 in 100 / worst, in milliseconds. 16.7 ms are 60 pictures a second. "Row by row": `ready`, `judged`, `weak` after each row, 1 is yes; "undefined" is no.

### chittor, intel: online 26092 tiles, big lands 61262 tiles

| | online 1 | online 2 | big lands 1 | big lands 2 | big lands, draw=old | big lands, draw=kept |
|---|---|---|---|---|---|---|
| calm | 19.1 / 33.6 / 61 | 14.1 / 28.4 / 48 | 12.4 / 24.2 / 34 | 12.9 / 25.6 / 37 | 16.8 / 32.1 / 43 | 13.4 / 26.2 / 51 |
| edge | 9.7 / 62.6 / 170 | 8.5 / 48.9 / 113 | 9.9 / 48.9 / 85 | 10.5 / 51.2 / 115 | 9.8 / 94.4 / 154 | 10.4 / 56.8 / 119 |
| zoom | 5.9 / 57 / 140 | 4.5 / 31.2 / 112 | 5.5 / 37.6 / 112 | 5.3 / 36.4 / 125 | 5 / 86.2 / 153 | 5.7 / 39.1 / 129 |
| zoom, rests | 4.5 / 20.5 / 110 | 4.5 / 16.1 / 94 | 4.5 / 17.4 / 99 | 4.4 / 19.6 / 80 | 4.6 / 63.6 / 94 | 4.6 / 18.3 / 92 |
| box round 60 | 12.5 / 22.7 / 42 | 8.1 / 15.7 / 30 | 7.7 / 17.4 / 24 | 7.9 / 17 / 26 | 14.3 / 23.5 / 39 | 7.6 / 16 / 26 |
| order across | 11.1 / 29.8 / 64 | 10.1 / 23.7 / 58 | 10.1 / 23.4 / 34 | 10.4 / 27.1 / 45 | 13.6 / 33.4 / 40 | 9.8 / 21.3 / 36 |
| order back | 12.6 / 30.1 / 44 | 13.1 / 33.8 / 48 | 12.9 / 24.6 / 36 | 13 / 25.8 / 32 | 22.8 / 39.8 / 47 | 12.6 / 26.1 / 40 |
| battle of 200 | 32.4 / 76.4 / 122 | 21.6 / 63.7 / 118 | 27.5 / 69.9 / 122 | 27.6 / 67.5 / 107 | 34.5 / 104.7 / 116 | 26 / 56.1 / 88 |
| step of the rules in the battle | 2.5 / 6.3 / 15 | 2.1 / 5 / 17 | 2.3 / 6.8 / 70 | 2.4 / 7.1 / 31 | 2.3 / 6.4 / 24 | 2.3 / 6.5 / 23 |
| step of the rules after the order | 1.8 / 8.4 / 39 | 1.7 / 7.8 / 37 | 1.1 / 2.3 / 18 | 1.1 / 2.9 / 20 | 1.3 / 2.6 / 22 | 1.1 / 2 / 17 |
| loading, seconds | 7.6 | 7.6 | 7.7 | 7.6 | 7.6 | 7.6 |

- online1: 19:14:49, load 22, Online 100%, ready true, judged true, weak false (row by row 000 110 110 110 110 110 110 110), chosen 60, way 82, in the battle 200, clicks 120 106 ms, input not mine 0, over no
- online2: 19:24:47, load 19, Online 100%, ready true, judged true, weak false (row by row 110 110 110 110 110 110 110 110), chosen 60, way 82, in the battle 200, clicks 71 115 ms, input not mine 0, over no
- new1: 19:16:43, load 11, Online 100%, ready true, judged true, weak false (row by row 110 110 110 110 110 110 110 110), chosen 60, way 108, in the battle 200, clicks 102 87 ms, input not mine 0, over no
- new2: 19:22:53, load 12, Online 100%, ready true, judged true, weak false (row by row 110 110 110 110 110 110 110 110), chosen 60, way 108, in the battle 200, clicks 113 85 ms, input not mine 0, over no
- newold: 19:18:37, load 24, Online 100%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 108, in the battle 200, clicks 108 104 ms, input not mine 0, over no
- newkept: 19:21:05, load 3, Online 100%, ready true, judged true, weak false (row by row 110 110 110 110 110 110 110 110), chosen 60, way 108, in the battle 200, clicks 106 109 ms, input not mine 0, over no

### panipat_vanguard, intel: online 48118 tiles, big lands 53222 tiles

| | online 1 | online 2 | big lands 1 | big lands 2 | big lands, draw=old | big lands, draw=kept |
|---|---|---|---|---|---|---|
| calm | 6.4 / 13.9 / 20 | 5.9 / 13.6 / 24 | 7.6 / 18.2 / 24 | 7.5 / 17.5 / 20 | 7.5 / 18.7 / 28 | 7.1 / 16.2 / 20 |
| edge | 11.4 / 96.3 / 153 | 11.5 / 90.7 / 168 | 8.8 / 47.9 / 134 | 9.3 / 70 / 158 | 8.6 / 69.1 / 149 | 9.1 / 72.4 / 116 |
| zoom | 4.4 / 18.6 / 124 | 4.3 / 16.2 / 110 | 5 / 25.7 / 107 | 5.1 / 22.5 / 114 | 4.5 / 84.8 / 98 | 4.4 / 17.2 / 74 |
| zoom, rests | 4.2 / 14 / 99 | 4.1 / 14.3 / 92 | 4.6 / 16.2 / 88 | 4.6 / 18.1 / 108 | 4.3 / 68.4 / 103 | 4.1 / 14 / 85 |
| box round 60 | 6.3 / 15 / 24 | 4.8 / 10.8 / 18 | 5.8 / 13 / 27 | 5.9 / 13.4 / 20 | 9.7 / 26.7 / 33 | 5.5 / 13.4 / 19 |
| order across | 7.7 / 21.5 / 27 | 7.2 / 18 / 22 | 8.3 / 17.9 / 31 | 8.3 / 21.2 / 25 | 10 / 22.5 / 30 | 7.9 / 18.1 / 27 |
| order back | 8.5 / 19.5 / 27 | 6.6 / 17.2 / 25 | 8 / 18.5 / 26 | 8.4 / 21.1 / 25 | 13.5 / 27.4 / 43 | 8.3 / 19.5 / 25 |
| battle of 200 | 18.2 / 60.6 / 278 | 19.2 / 61.9 / 264 | 17.5 / 45.9 / 78 | 19.1 / 53.5 / 74 | 30.6 / 72.3 / 90 | 20.1 / 62.2 / 65 |
| step of the rules in the battle | 2 / 10.2 / 13 | 2 / 7.8 / 11 | 2.1 / 9 / 10 | 2.6 / 9.6 / 13 | 2.7 / 10.3 / 13 | 2.2 / 9.3 / 12 |
| step of the rules after the order | 1.1 / 2.8 / 4 | 1 / 2.5 / 3 | 1 / 2.5 / 3 | 1 / 2.3 / 3 | 1.2 / 3.3 / 4 | 1 / 3.4 / 4 |
| loading, seconds | 6.7 | 6.9 | 6.7 | 6.8 | 6.8 | 6.8 |

- online1: 19:26:41, load 23, Online 100%, ready true, judged true, weak false (row by row 000 110 110 110 110 110 110 110), chosen 60, way 83, in the battle 200, clicks 89 86 ms, input not mine 0, over no
- online2: 19:36:15, load 13, Online 100%, ready true, judged true, weak false (row by row 000 110 110 110 110 110 110 110), chosen 60, way 84, in the battle 200, clicks 82 85 ms, input not mine 0, over no
- new1: 19:28:34, load 16, Online 100%, ready true, judged true, weak false (row by row 000 110 110 110 110 110 110 110), chosen 60, way 87, in the battle 199, clicks 104 84 ms, input not mine 0, over no
- new2: 19:34:21, load 20, Online 100%, ready true, judged true, weak false (row by row 000 110 110 110 110 110 110 110), chosen 60, way 87, in the battle 199, clicks 92 77 ms, input not mine 0, over no
- newold: 19:30:28, load 21, Online 100%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 87, in the battle 199, clicks 101 105 ms, input not mine 0, over no
- newkept: 19:32:22, load 2, Online 100%, ready true, judged true, weak false (row by row 110 110 110 110 110 110 110 110), chosen 60, way 87, in the battle 199, clicks 103 66 ms, input not mine 0, over no

### open, intel: online 48407 tiles, big lands 48407 tiles

| | online 1 | online 2 | big lands 1 | big lands 2 | big lands, draw=old | big lands, draw=kept |
|---|---|---|---|---|---|---|
| calm | 12.3 / 22 / 38 | 12.1 / 20.9 / 38 | 12.3 / 21.6 / 36 | 12.4 / 22.3 / 41 | 12.5 / 22.3 / 37 | 5.1 / 12 / 31 |
| edge | 11.2 / 42.3 / 69 | 10.5 / 35.8 / 62 | 10.9 / 45.1 / 63 | 10.3 / 41.4 / 78 | 12.2 / 41.1 / 73 | 15.3 / 49.6 / 58 |
| zoom | 4.3 / 21.5 / 94 | 4.3 / 18 / 92 | 4.3 / 20.9 / 96 | 4.3 / 21.4 / 104 | 4.2 / 84.2 / 100 | 4.2 / 20 / 95 |
| zoom, rests | 4.1 / 12 / 92 | 4.2 / 11.9 / 83 | 4.1 / 10.8 / 90 | 4.2 / 12.2 / 91 | 4.3 / 76.5 / 93 | 4.1 / 11.3 / 93 |
| box round 60 | 5.6 / 11.8 / 26 | 5.5 / 13.9 / 25 | 5.3 / 11.9 / 24 | 5.5 / 11.6 / 25 | 14 / 22.9 / 50 | 5.4 / 12.5 / 26 |
| order across | 6.5 / 15.6 / 33 | 6.3 / 14.5 / 29 | 6.2 / 15.5 / 42 | 6.1 / 14.3 / 35 | 9.4 / 29.4 / 46 | 7.5 / 17.8 / 30 |
| order back | 6 / 13.3 / 22 | 5.8 / 13.8 / 21 | 5.5 / 11.6 / 23 | 5.8 / 12.4 / 25 | 13.8 / 22.2 / 24 | 6 / 13.9 / 42 |
| battle of 200 | 11.6 / 29.6 / 92 | 11.6 / 27.7 / 100 | 12.4 / 31.7 / 188 | 10.4 / 26.8 / 95 | 21.3 / 62.8 / 78 | 12 / 30.4 / 118 |
| step of the rules in the battle | 1.8 / 4 / 5 | 1.5 / 3.9 / 5 | 1.6 / 3.9 / 5 | 1.4 / 3.4 / 4 | 1.5 / 3.3 / 4 | 1.7 / 3.3 / 4 |
| step of the rules after the order | 0.8 / 1.9 / 3 | 0.8 / 2.1 / 9 | 0.8 / 1.8 / 2 | 0.8 / 1.8 / 2 | 0.8 / 1.6 / 2 | 0.9 / 1.7 / 10 |
| loading, seconds | 6.4 | 6.6 | 6.6 | 6.5 | 6.7 | 6.6 |

- online1: 19:38:03, load 3, Online 100%, ready true, judged true, weak false (row by row 000 110 110 110 110 110 110 110), chosen 60, way 100, in the battle 1, clicks 94 95 ms, input not mine 0, over no
- online2: 19:48:39, load 4, Online 100%, ready true, judged true, weak false (row by row 000 110 110 110 110 110 110 110), chosen 60, way 100, in the battle 2, clicks 94 72 ms, input not mine 0, over no
- new1: 19:39:57, load 18, Online 100%, ready true, judged true, weak false (row by row 000 110 110 110 110 110 110 110), chosen 60, way 100, in the battle 2, clicks 79 73 ms, input not mine 0, over no
- new2: 19:46:40, load 11, Online 100%, ready true, judged true, weak false (row by row 000 110 110 110 110 110 110 110), chosen 60, way 100, in the battle 2, clicks 103 67 ms, input not mine 0, over no
- newold: 19:43:04, load 17, Online 100%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 100, in the battle 3, clicks 86 83 ms, input not mine 0, over no
- newkept: 19:44:52, load 19, Online 100%, ready true, judged true, weak false (row by row 110 110 110 110 110 110 110 110), chosen 60, way 100, in the battle 1, clicks 86 68 ms, input not mine 0, over no

### chittor, nvidia: online 26092 tiles, big lands 61262 tiles

| | online 1 | online 2 | big lands 1 | big lands 2 | big lands, draw=old | big lands, draw=kept |
|---|---|---|---|---|---|---|
| calm | 6.1 / 14.7 / 24 | 4.7 / 13.8 / 21 | 7.3 / 18 / 36 | 7.1 / 18.8 / 28 | 5.9 / 14.9 / 32 | 6.1 / 17.6 / 37 |
| edge | 4.9 / 15.3 / 23 | 4.6 / 14.3 / 25 | 7.6 / 24.6 / 34 | 8.2 / 25 / 33 | 6.2 / 16.9 / 25 | 7.9 / 21.4 / 32 |
| zoom | 4.2 / 12.7 / 22 | 4.2 / 11.5 / 22 | 5.4 / 16.7 / 24 | 5.7 / 17.6 / 29 | 4.4 / 12.8 / 20 | 5 / 16.4 / 173 |
| zoom, rests | 4.2 / 10.2 / 19 | 4.2 / 10.1 / 18 | 4.2 / 13.2 / 23 | 4.3 / 15.8 / 28 | 4.1 / 11.3 / 20 | 4.1 / 12.1 / 63 |
| box round 60 | 4.5 / 11.4 / 16 | 4.3 / 9.6 / 16 | 5.5 / 14.6 / 22 | 5.4 / 13.6 / 25 | 4.7 / 11.3 / 16 | 5 / 11.5 / 21 |
| order across | 5.6 / 15.4 / 38 | 5.5 / 15.3 / 52 | 6.5 / 16.1 / 46 | 6.3 / 15.7 / 38 | 6 / 15.5 / 36 | 6.7 / 17.9 / 42 |
| order back | 6.5 / 17.6 / 29 | 6 / 15.6 / 27 | 7 / 16.8 / 28 | 6.6 / 16.8 / 28 | 6.5 / 17.6 / 34 | 7.2 / 18 / 30 |
| battle of 200 | 14.2 / 33.3 / 48 | 12.7 / 24.9 / 44 | 14.4 / 34.3 / 47 | 15.1 / 30.8 / 48 | 13.2 / 26.8 / 48 | 17.4 / 41.3 / 69 |
| step of the rules in the battle | 1.9 / 5.1 / 12 | 1.8 / 5.3 / 10 | 2 / 6 / 26 | 2.4 / 6.7 / 25 | 1.9 / 5.4 / 26 | 2 / 6.3 / 37 |
| step of the rules after the order | 1.8 / 7.6 / 33 | 1.7 / 6.5 / 41 | 1.1 / 2.3 / 18 | 1.2 / 2.5 / 15 | 1.1 / 2.1 / 20 | 1 / 2.8 / 19 |
| loading, seconds | 7.6 | 7.2 | 7.8 | 8.0 | 7.9 | 7.5 |

- online1: 18:38:08, load 10, Online 99%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 82, in the battle 200, clicks 119 88 ms, input not mine 0, over no
- online2: 18:47:40, load 23, Online 99%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 82, in the battle 200, clicks 54 99 ms, input not mine 0, over no
- new1: 18:39:58, load 16, Online 99%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 108, in the battle 200, clicks 109 71 ms, input not mine 0, over no
- new2: 18:45:39, load 10, Online 99%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 108, in the battle 200, clicks 102 76 ms, input not mine 0, over no
- newold: 18:41:54, load 12, Online 99%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 108, in the battle 200, clicks 102 76 ms, input not mine 0, over no
- newkept: 18:43:43, load 19, Online 99%, ready true, judged true, weak false (row by row 110 110 110 110 110 110 110 110), chosen 60, way 108, in the battle 200, clicks 109 96 ms, input not mine 0, over no

### panipat_vanguard, nvidia: online 48118 tiles, big lands 53222 tiles

| | online 1 | online 2 | big lands 1 | big lands 2 | big lands, draw=old | big lands, draw=kept |
|---|---|---|---|---|---|---|
| calm | 5.6 / 12.1 / 68 | 4.6 / 11.2 / 74 | 7.3 / 16.6 / 58 | 6.6 / 16.4 / 73 | 7 / 16.3 / 60 | 7.1 / 16.1 / 24 |
| edge | 4.5 / 12 / 28 | 4.3 / 11.3 / 39 | 5.4 / 15.6 / 23 | 5 / 14.1 / 20 | 5 / 15 / 22 | 5.8 / 15.8 / 22 |
| zoom | 4.1 / 9.7 / 30 | 4.1 / 10.5 / 32 | 4.2 / 13.2 / 27 | 4.2 / 10.7 / 21 | 4.3 / 12.4 / 25 | 4.3 / 14.3 / 109 |
| zoom, rests | 4.1 / 9.3 / 14 | 4.1 / 9.1 / 21 | 4.1 / 10.1 / 15 | 4.1 / 11.3 / 30 | 4.1 / 11 / 16 | 4.2 / 11 / 67 |
| box round 60 | 4.3 / 9.6 / 17 | 4.2 / 10 / 20 | 5 / 12.1 / 24 | 5 / 11.8 / 22 | 4.7 / 11.9 / 21 | 5.4 / 14.5 / 30 |
| order across | 5.3 / 12.9 / 24 | 5.2 / 13.1 / 34 | 6.6 / 16.7 / 25 | 6.3 / 15.2 / 32 | 6.2 / 14.2 / 21 | 7.3 / 18.7 / 33 |
| order back | 5 / 12.5 / 26 | 5.1 / 11.8 / 24 | 6.7 / 15.8 / 21 | 6.6 / 14.1 / 23 | 6.6 / 15.2 / 25 | 7.6 / 16.6 / 22 |
| battle of 200 | 10.3 / 21.6 / 33 | 9.7 / 20.9 / 32 | 11.5 / 25.1 / 43 | 11.5 / 28.4 / 44 | 11 / 26.5 / 32 | 16.8 / 42.4 / 72 |
| step of the rules in the battle | 2.1 / 7.6 / 9 | 1.7 / 6.1 / 10 | 2 / 7.8 / 10 | 2 / 6.5 / 9 | 2.1 / 8.6 / 9 | 2 / 8.7 / 10 |
| step of the rules after the order | 0.9 / 3 / 9 | 0.9 / 2.5 / 4 | 1 / 3.3 / 6 | 0.9 / 3 / 4 | 1 / 2.6 / 4 | 1 / 3.9 / 6 |
| loading, seconds | 6.8 | 6.6 | 6.9 | 6.9 | 7.1 | 7.1 |

- online1: 18:49:45, load 7, Online 99%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 85, in the battle 200, clicks 81 85 ms, input not mine 0, over no
- online2: 19:01:36, load 13, Online 100%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 85, in the battle 200, clicks 79 84 ms, input not mine 0, over no
- new1: 18:51:38, load 19, Online 100%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 88, in the battle 199, clicks 79 72 ms, input not mine 0, over no
- new2: 18:59:42, load 16, Online 100%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 88, in the battle 199, clicks 106 70 ms, input not mine 0, over no
- newold: 18:53:33, load 24, Online 100%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 88, in the battle 199, clicks 84 68 ms, input not mine 0, over no
- newkept: 18:55:27, load 2, Online 100%, ready true, judged true, weak false (row by row 110 110 110 110 110 110 110 110), chosen 60, way 88, in the battle 199, clicks 103 79 ms, input not mine 0, over no

### open, nvidia: online 48407 tiles, big lands 48407 tiles

| | online 1 | online 2 | big lands 1 | big lands 2 | big lands, draw=old | big lands, draw=kept |
|---|---|---|---|---|---|---|
| calm | 4.8 / 11.9 / 16 | 5.4 / 12.4 / 16 | 4.8 / 12.6 / 34 | 5.9 / 13.7 / 37 | 5.7 / 13.8 / 18 | 6.6 / 14.3 / 19 |
| edge | 4.2 / 9.4 / 35 | 4.2 / 9.9 / 17 | 4.2 / 9.9 / 18 | 4.2 / 10.6 / 37 | 4.2 / 10.2 / 18 | 4.3 / 11.4 / 30 |
| zoom | 4.1 / 9.3 / 19 | 4.1 / 9 / 21 | 4.1 / 10.6 / 37 | 4.1 / 9.5 / 35 | 4.1 / 9.4 / 32 | 4.2 / 12 / 42 |
| zoom, rests | 4.1 / 8.6 / 13 | 4.1 / 9 / 15 | 4.1 / 9.5 / 16 | 4.1 / 8.9 / 13 | 4.1 / 9.2 / 34 | 4.1 / 9.6 / 99 |
| box round 60 | 4.5 / 11.4 / 26 | 4.4 / 11.1 / 26 | 4.4 / 10.3 / 28 | 4.5 / 11.3 / 53 | 4.4 / 10.9 / 30 | 5 / 12.5 / 26 |
| order across | 5 / 12.6 / 38 | 5 / 12.5 / 29 | 4.8 / 13.4 / 33 | 5.2 / 12.8 / 37 | 5 / 11.8 / 28 | 6.1 / 15.9 / 40 |
| order back | 4.4 / 10.1 / 20 | 4.3 / 10.2 / 14 | 4.3 / 9.8 / 19 | 5.6 / 14.2 / 24 | 4.2 / 9.3 / 32 | 5.3 / 13.9 / 35 |
| battle of 200 | 7.6 / 16.4 / 36 | 7.7 / 16.1 / 26 | 7.5 / 16.5 / 25 | 10.2 / 19.5 / 25 | 7.5 / 15.9 / 29 | 10.5 / 20.6 / 57 |
| step of the rules in the battle | 1.4 / 3.3 / 4 | 1.4 / 3.4 / 4 | 1.3 / 3.6 / 4 | 1.4 / 3.5 / 5 | 1.4 / 3.3 / 9 | 1.6 / 4.2 / 7 |
| step of the rules after the order | 0.8 / 2.6 / 3 | 0.8 / 1.8 / 2 | 0.8 / 2.5 / 9 | 0.8 / 2.1 / 3 | 0.8 / 1.8 / 3 | 0.8 / 2.4 / 4 |
| loading, seconds | 6.6 | 6.5 | 6.6 | 6.5 | 6.5 | 6.5 |

- online1: 19:03:29, load 19, Online 100%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 100, in the battle 5, clicks 85 63 ms, input not mine 0, over no
- online2: 19:12:56, load 20, Online 100%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 100, in the battle 9, clicks 94 61 ms, input not mine 0, over no
- new1: 19:05:28, load 22, Online 100%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 100, in the battle 6, clicks 96 66 ms, input not mine 0, over no
- new2: 19:11:02, load 21, Online 100%, ready true, judged true, weak false (row by row 000 000 000 000 000 000 000 110), chosen 60, way 100, in the battle 4, clicks 118 61 ms, input not mine 0, over no
- newold: 19:07:15, load 22, Online 100%, ready undefined, judged undefined, weak false (row by row 000 000 000 000 000 000 000 000), chosen 60, way 100, in the battle 8, clicks 98 64 ms, input not mine 0, over no
- newkept: 19:09:08, load 22, Online 100%, ready true, judged true, weak false (row by row 110 110 110 110 110 110 110 110), chosen 60, way 100, in the battle 3, clicks 97 76 ms, input not mine 0, over no
