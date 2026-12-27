# NVIDIA: GOOD, with one fault. The big lands cost little, no picture over 300 ms while zooming (longest 37), plain is nearly as fast as `draw=old`. Intel is still being measured.
**The fault: in one of the twelve plain runs the game took the NVIDIA card for a weak one and kept the pictures from then on** (`nvidia_open_new2`: `ready` false until the order back, true after the battle began; battle 10.2 ms a picture, in the other three plain runs there 7.5 to 7.7).

Interim report, 27 December 2026, 19:20. Runs from 18:38, alone on the laptop, on mains.

**How the fault can come about (read in `judge()` in js/render.js, not tried by itself):** the trial begins when 0.8 seconds go slower than 36 pictures a second, whatever the reason. A single short stutter is enough, here probably my own putting of 200 men onto the field. After it the next second is faster anyway, so the trial counts as a success and the pictures are kept for the rest of the visit. A player could get the same from any stutter, for example another program starting. Two or three slow stretches in a row before the trial, or a second look later, would guard against it.

**Big lands against online on NVIDIA, usual picture:** Chittor (26,092 to 61,262 tiles) calm 4.7 to 6.1 before, 7.1 to 7.3 now; moving by the edge 4.6 to 4.9, now 7.6 to 8.2; battle of 200 12.7 to 14.2, now 14.4 to 15.1. Panipat (48,118 to 53,222 tiles) calm 4.6 to 5.6, now 6.6 to 7.3; battle 9.7 to 10.3, now 11.5. The usual picture stays under 16.7 ms (60 a second) everywhere. The open match has the same land in both copies and is the same but for the fault.

**Order to 60 men across the land** (Chittor 108 steps, Panipat 88, open match 100): the longest picture was 25 to 46 ms, not longer than before; the reckoning of the ways never held the game up for more than 18 ms on the big lands.

## How it was measured

- online = `867176b` ("Version 63"). Big lands = the same with large_grid and large_1 to large_9 and inside.patch. Compared with "Version 65" (af983aa), which came online meanwhile: drawing, lands, rules and units are the same, 12 files differ by a few lines (single battles, js/ai.js, js/rivals.js).
- Three ways: plain, `?draw=old`, `?draw=kept`. Order: online, big, big old, big kept, big, online.
- Chrome 159, normal visible window, 1920x1080, scale 1, muted, no limit lifted, screen of 240 Hz. Real mouse for edge, wheel, box and orders. Weather fixed (dry), saving switched off. Load of the processor before each run below.
- Panipat is `panipat_vanguard`. The open match: seed 7, Punjab, size 219 (the largest that can be chosen), age 4, one opponent.
- The place of the view is the most open ground near one's own hall, so at Chittor and Panipat it is not the same place on the old and the new land. 60 men and 200 men are put there by the script and cannot die.
- Every cell: usual picture / slowest 1 in 100 / worst, in milliseconds. 16.7 ms are 60 pictures a second. "Row by row": `ready`, `judged`, `weak` after each row, 1 is yes; "undefined" is no.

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
