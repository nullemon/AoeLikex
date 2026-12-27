# NOT GOOD as it is: on the Intel graphics the town is 2 to 3 times as fast when the view stands (44 and 69 pictures a second, before 21 and 22), but zooming now hangs for 0.8 to 1.3 seconds at a time. How it looks is not yet judged.
**On NVIDIA `after` is slower than `before` in every row of pictures a second of the town and the battle, mostly by far more than 5%: standing town 88 and 62 (before 101 and 107), zooming without pause 47 and 42 (before 114 and 118), battle standing 48 and 43 (before 58 and 62).** With `draw=old` the same version is as fast as before or faster on NVIDIA (135 standing, 122 zooming). (Since then the drawing was changed: version 63, 21aa84a. It is measured in `smooth-big.md`.)

Final report, 27 December 2026, 18:25. It is about e7a045e; the drawing of version 63 is not in these numbers.

**Firefox** (its own choice of card, it names Intel): mixed. Town standing slower (37 and 30 before, 22 and 27 after), scrolling 17 and 27 before, 26 and 31 after, battle standing faster (16 and 12 before, 25 and 20 after). A click shows its mark after 0.74 and 0.89 seconds before, 0.52 after: slow either way.
**Heavy rain in the town, Chrome:** Intel standing 6 before, 26 after; zooming 4.5 before, 9.6 after. NVIDIA standing 56 before, 46 after (slower); zooming 43 before, 49 after.
**Memory after 3 minutes of zooming and scrolling:** no harm on Intel (graphics process 2,596 MB before, 2,503 MB after; page 1,058 and 1,164 MB). On NVIDIA about 280 MB more in the graphics process (1,729 and 2,010 MB; page 1,123 and 1,267 MB).
**Page errors:** none in any run, Chrome and Firefox. In Firefox js/groundfill.js is loaded as a worker.

**What it points to:** the way without the kept pictures (`draw=old`) is the best on NVIDIA in nearly every row, and the kept pictures help only the Intel graphics. If the new way were used only where the graphics are weak, NVIDIA would lose nothing. That is a conclusion from the numbers, it was not tried.

## Not measured, and what to be careful with

- d) of the entry, the look for faults at five zooms (outlines, ships, men in the court, puddles, hills at Haldighati): not done.
- Firefox on the NVIDIA card: not measured, it would need a change in the Windows settings.
- Rain and memory: one round each only.
- The round `draw=old` in Firefox was disturbed by a large download of mine: take it as rough.
- Whether every single zoom hangs on Intel or only some was not taken apart; version 63 came first.

## How it was measured

- before = `1359d28`, after = `e7a045e`, both the plain branch, stamped, each on its own port. Third way: after with `&draw=old`.
- Chrome 159 in a normal visible window, 1920x1080 at scale 1, normal speed, sound muted, no switch that lifts the limit of pictures. The laptop's screen has 240 Hz. On mains, the battery was charging meanwhile (percentage below).
- No other work on the laptop; the load of the processor before each run is below (wanted: under 25%).
- Order: before, after, after, before, after with `draw=old`. 15 seconds for each row, the first 5 seconds after loading left out.
- Town: the saved match of `browsers.md` part c (71 buildings, 56 people), zoom 1.15 over the Royal Hall. Battle: `tools/film/battle_scene2.js` filled up to 100 a side, zoom 1, nobody can die.
- A first start of the measurement at 16:54 was thrown away: the zoom had moved by itself in one run (somebody probably touched the wheel). Since then every row begins with the same view, and input that does not come from the script is ignored and counted ("foreign").
- "Slowest 5%" is the rate during the slowest twentieth of the pictures. "-": no zoom came to its end in that row.
- `weak` is the switch by which the game notes weak graphics: it came on in both rounds on Intel, never on NVIDIA.

## chrome_intel : ANGLE (Intel, Intel(R) Arc(TM) Graphics (0x00007D55) Direct3D11 vs_5_0 ps_5_0, D3D11)

| town | before 1 | before 2 | after 1 | after 2 | after, draw=old |
|---|---|---|---|---|---|
| standing: pictures/s | 21.1 | 22 | 43.8 | 69.2 | 23.2 |
| standing: slowest 5 %, pictures/s | 8.3 | 8.9 | 24.5 | 34.2 | 7.8 |
| standing: longest, ms | 207 | 181 | 64 | 61 | 176 |
| scrolling: pictures/s | 15.9 | 17.3 | 21.5 | 22.3 | 18 |
| scrolling: slowest 5 %, pictures/s | 6.7 | 7.6 | 8.5 | 9.4 | 7.9 |
| scrolling: longest, ms | 168 | 216 | 229 | 239 | 244 |
| zooming without pause: pictures/s | 8.2 | 9.1 | 10.8 | 11.3 | 9.2 |
| zooming without pause: slowest 5 %, pictures/s | 3 | 2.8 | 1.7 | 2.1 | 3 |
| zooming without pause: longest, ms | 625 | 519 | 1331 | 1185 | 550 |
| zooming without pause: longest in the second after a zoom, ms | 458 | 519 | 124 | - | 505 |
| zooming, 2 s rest: pictures/s | 10.5 | 14.9 | 20.6 | 20 | 14.7 |
| zooming, 2 s rest: slowest 5 %, pictures/s | 3.1 | 5.9 | 3.1 | 2.9 | 5.8 |
| zooming, 2 s rest: longest, ms | 738 | 187 | 1069 | 1221 | 182 |
| zooming, 2 s rest: longest in the second after a zoom, ms | 331 | 187 | 237 | 265 | 182 |

| battle | before 1 | before 2 | after 1 | after 2 | after, draw=old |
|---|---|---|---|---|---|
| standing: pictures/s | 10.1 | 15.9 | 39.1 | 42.9 | 17.4 |
| standing: slowest 5 %, pictures/s | 5.9 | 9.7 | 17.5 | 19.3 | 10.3 |
| standing: longest, ms | 207 | 145 | 102 | 106 | 164 |
| scrolling: pictures/s | 12.9 | 16.9 | 41.2 | 43.3 | 18.1 |
| scrolling: slowest 5 %, pictures/s | 9.3 | 12.7 | 18.9 | 18.9 | 14.1 |
| scrolling: longest, ms | 128 | 92 | 119 | 100 | 76 |
| zooming without pause: pictures/s | 14.3 | 17.4 | 14.3 | 15.4 | 18.3 |
| zooming without pause: slowest 5 %, pictures/s | 4.2 | 4.9 | 2.8 | 2.8 | 4.3 |
| zooming without pause: longest, ms | 269 | 217 | 838 | 909 | 701 |
| zooming without pause: longest in the second after a zoom, ms | 141 | 217 | 838 | 909 | 156 |
| zooming, 2 s rest: pictures/s | 7.7 | 9.7 | 10 | 10.6 | 11 |
| zooming, 2 s rest: slowest 5 %, pictures/s | 3.3 | 3.7 | 2.2 | 2.3 | 4.3 |
| zooming, 2 s rest: longest, ms | 326 | 299 | 1297 | 1229 | 255 |
| zooming, 2 s rest: longest in the second after a zoom, ms | 306 | 289 | 180 | 200 | 192 |
| click: middle / longest ms | 283 / 429 (20) | 242 / 329 (20) | 131 / 213 (20) | 129 / 218 (20) | 198 / 332 (20) |

- before1 17:02:07 load 6 Online 48% weak false false workers 0 errors 0 foreign [71,78,3,0,0,0,0,0,0,0]
- before2 17:12:22 load 9 Online 57% weak false false workers 0 errors 0 foreign [0,0,0,0,0,0,0,0,0,0]
- after1 17:05:24 load 2 Online 51% weak true true workers 2 errors 0 foreign [0,0,0,0,0,0,0,0,0,0]
- after2 17:09:05 load 23 Online 54% weak true true workers 2 errors 0 foreign [342,0,0,0,0,0,0,0,0,0]
- old 17:15:36 load 6 Online 59% weak false false workers 2 errors 0 foreign [0,0,0,0,0,0,0,0,0,0]

## chrome_nvidia : ANGLE (NVIDIA, NVIDIA GeForce RTX 4060 Laptop GPU (0x000028E0) Direct3D11 vs_5_0 ps_5_0, D3D11)

| town | before 1 | before 2 | after 1 | after 2 | after, draw=old |
|---|---|---|---|---|---|
| standing: pictures/s | 100.5 | 106.8 | 87.9 | 61.5 | 135 |
| standing: slowest 5 %, pictures/s | 58.3 | 57.3 | 48.5 | 37 | 66.2 |
| standing: longest, ms | 48 | 56 | 39 | 50 | 38 |
| scrolling: pictures/s | 113.3 | 114.7 | 108.4 | 72.2 | 156.6 |
| scrolling: slowest 5 %, pictures/s | 66.1 | 67.1 | 57 | 35.8 | 76.2 |
| scrolling: longest, ms | 72 | 38 | 41 | 69 | 47 |
| zooming without pause: pictures/s | 113.9 | 117.8 | 46.7 | 41.9 | 121.9 |
| zooming without pause: slowest 5 %, pictures/s | 55 | 57.6 | 11.2 | 10.4 | 62 |
| zooming without pause: longest, ms | 44 | 44 | 372 | 383 | 43 |
| zooming without pause: longest in the second after a zoom, ms | - | - | - | - | - |
| zooming, 2 s rest: pictures/s | 142.3 | 148.7 | 81.8 | 66.4 | 148.8 |
| zooming, 2 s rest: slowest 5 %, pictures/s | 78.9 | 80.3 | 28.3 | 23.1 | 84.2 |
| zooming, 2 s rest: longest, ms | 23 | 22 | 239 | 288 | 23 |
| zooming, 2 s rest: longest in the second after a zoom, ms | 15 | 21 | 39 | 81 | 15 |

| battle | before 1 | before 2 | after 1 | after 2 | after, draw=old |
|---|---|---|---|---|---|
| standing: pictures/s | 58 | 61.9 | 48.4 | 42.9 | 68.5 |
| standing: slowest 5 %, pictures/s | 22.8 | 26.7 | 24.7 | 24 | 37.4 |
| standing: longest, ms | 79 | 62 | 120 | 127 | 56 |
| scrolling: pictures/s | 64.4 | 64.4 | 51.1 | 56.7 | 74.7 |
| scrolling: slowest 5 %, pictures/s | 29.4 | 29.8 | 25.7 | 28.9 | 40 |
| scrolling: longest, ms | 60 | 49 | 125 | 106 | 61 |
| zooming without pause: pictures/s | 69.6 | 71 | 29.8 | 30.8 | 75 |
| zooming without pause: slowest 5 %, pictures/s | 29.5 | 31.5 | 7.4 | 8.2 | 34.7 |
| zooming without pause: longest, ms | 221 | 170 | 327 | 482 | 106 |
| zooming without pause: longest in the second after a zoom, ms | 38 | 61 | 63 | 45 | 59 |
| zooming, 2 s rest: pictures/s | 72.9 | 74.6 | 32 | 38.6 | 72.1 |
| zooming, 2 s rest: slowest 5 %, pictures/s | 34 | 37.7 | 8.5 | 10.9 | 38.6 |
| zooming, 2 s rest: longest, ms | 69 | 47 | 434 | 294 | 62 |
| zooming, 2 s rest: longest in the second after a zoom, ms | 52 | 40 | 353 | 294 | 43 |
| click: middle / longest ms | 100 / 149 (20) | 99 / 159 (20) | 131 / 272 (20) | 108 / 147 (20) | 97 / 111 (20) |

- before1 17:18:56 load 5 Online 62% weak false false workers 0 errors 0 foreign [0,0,0,0,0,0,0,0,0,0]
- before2 17:29:13 load 20 Online 70% weak false false workers 0 errors 0 foreign [0,0,0,0,0,0,0,0,0,0]
- after1 17:22:06 load 3 Online 65% weak false false workers 2 errors 0 foreign [0,0,0,0,0,0,0,0,0,0]
- after2 17:25:16 load 4 Online 68% weak false false workers 2 errors 0 foreign [0,0,0,0,0,0,0,0,0,0]
- old 17:32:22 load 10 Online 72% weak false false workers 2 errors 0 foreign [0,0,0,0,0,0,0,0,0,0]

## firefox_own : ANGLE (Intel, Intel(R) Arc(TM) A750 Graphics Direct3D11 vs_5_0 ps_5_0), or similar

| town | before 1 | before 2 | after 1 | after 2 | after, draw=old |
|---|---|---|---|---|---|
| standing: pictures/s | 36.5 | 30.4 | 22.4 | 27.2 | 35.1 |
| standing: slowest 5 %, pictures/s | 25 | 23.2 | 17.4 | 18.9 | 24.8 |
| standing: longest, ms | 52 | 49 | 66 | 62 | 47 |
| scrolling: pictures/s | 16.5 | 27.1 | 25.8 | 31.4 | 18.1 |
| scrolling: slowest 5 %, pictures/s | 9.5 | 16.3 | 16.8 | 15.3 | 9.7 |
| scrolling: longest, ms | 126 | 96 | 73 | 89 | 132 |
| zooming without pause: pictures/s | 17.6 | 18.2 | 17.4 | 15 | 17.3 |
| zooming without pause: slowest 5 %, pictures/s | 7 | 7.4 | 4.8 | 6.1 | 5.8 |
| zooming without pause: longest, ms | 243 | 218 | 313 | 189 | 236 |
| zooming without pause: longest in the second after a zoom, ms | 243 | 218 | 257 | 189 | 236 |
| zooming, 2 s rest: pictures/s | 25.6 | 23.5 | 26 | 25.8 | 25.7 |
| zooming, 2 s rest: slowest 5 %, pictures/s | 13.2 | 13 | 6.6 | 6.7 | 14.4 |
| zooming, 2 s rest: longest, ms | 113 | 126 | 194 | 241 | 106 |
| zooming, 2 s rest: longest in the second after a zoom, ms | 99 | 120 | 177 | 241 | 106 |

| battle | before 1 | before 2 | after 1 | after 2 | after, draw=old |
|---|---|---|---|---|---|
| standing: pictures/s | 16.4 | 12.2 | 24.7 | 20.3 | 16.9 |
| standing: slowest 5 %, pictures/s | 10.6 | 9 | 14.5 | 12.9 | 9.8 |
| standing: longest, ms | 182 | 216 | 218 | 216 | 146 |
| scrolling: pictures/s | 14.6 | 11.6 | 16.8 | 14.9 | 15.6 |
| scrolling: slowest 5 %, pictures/s | 9.3 | 7.1 | 10.2 | 9.6 | 10.7 |
| scrolling: longest, ms | 213 | 253 | 199 | 240 | 127 |
| zooming without pause: pictures/s | 11.5 | 9.8 | 10.5 | 10 | 16.1 |
| zooming without pause: slowest 5 %, pictures/s | 5 | 5.9 | 4.3 | 4 | 7.1 |
| zooming without pause: longest, ms | 273 | 322 | 318 | 293 | 216 |
| zooming without pause: longest in the second after a zoom, ms | 273 | 322 | 318 | 293 | 216 |
| zooming, 2 s rest: pictures/s | 12.1 | 9.6 | 12.6 | 12.5 | 16.4 |
| zooming, 2 s rest: slowest 5 %, pictures/s | 4.4 | 4.3 | 5 | 4.9 | 6.8 |
| zooming, 2 s rest: longest, ms | 320 | 349 | 231 | 298 | 211 |
| zooming, 2 s rest: longest in the second after a zoom, ms | 218 | 349 | 231 | 298 | 156 |
| click: middle / longest ms | 743 / 1542 (20) | 892 / 1448 (20) | 515 / 918 (20) | 518 / 896 (20) | 612 / 1245 (20) |

- before1 17:35:35 load 14 Online 73% weak false false workers 0 errors 0 foreign [0,0,0,0,0,0,0,0,0,0]
- before2 17:47:13 load 24 Online 79% weak false false workers 0 errors 0 foreign [0,0,0,0,0,0,0,0,0,0]
- after1 17:39:34 load 13 Online 75% weak true false workers 2 errors 0 foreign [0,0,0,0,0,0,0,0,0,0]
- after2 17:43:23 load 21 Online 77% weak false false workers 2 errors 0 foreign [0,0,0,0,0,0,0,0,0,0]
- old 17:51:21 load 24 Online 83% weak false false workers 2 errors 0 foreign [0,0,0,0,0,0,0,0,0,0]


## Heavy rain in the town

| | standing, pictures/s | slowest 5 % | longest ms | zooming, pictures/s | slowest 5 % | longest ms |
|---|---|---|---|---|---|---|
| intel, before | 6.1 | 2.7 | 381 | 4.5 | 2.3 | 477 |
| intel, after | 25.8 | 5.4 | 454 | 9.6 | 3.2 | 410 |
| nvidia, before | 56.1 | 34.2 | 51 | 43 | 24.8 | 74 |
| nvidia, after | 46.3 | 25.4 | 144 | 48.7 | 30 | 44 |

## Memory, MB, at the start and after 3 minutes of zooming and scrolling

| | page | graphics process | on the card | shared with the card |
|---|---|---|---|---|
| intel, before | 944, then 1058 | 1498, then 2596 | 0, then 0 | 1269, then 2334 |
| intel, after | 1005, then 1164 | 1517, then 2503 | 0, then 0 | 1163, then 1938 |
| nvidia, before | 928, then 1123 | 1191, then 1729 | 684, then 1140 | 75, then 91 |
| nvidia, after | 1097, then 1267 | 1300, then 2010 | 852, then 1311 | 76, then 105 |
