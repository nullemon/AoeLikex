# Long matches: memory does NOT grow without end, and NVIDIA stays playable to minute 30. The Intel card is too slow with 200 people a side: 14 to 29 pictures a second in the battle, and zooming hangs for up to 0.23 s.

27 December 2026, `claude/wizardly-curie-rkbddg` at `33ec157` (Version 74) as it is. Queue entry 29. Four games, one after the other, no page errors. Chrome 159, 1920x1080, mains power, muted, NVIDIA RTX 4060 Laptop and Intel Arc. All times in ms per picture; under 17 is smooth (60 a second), 50 is 20 a second.

| Game | Card | View | min 5: usual / slowest 1 in 100 / worst | min 30: usual / slowest 1 in 100 / worst | pictures a second, min 5 and 30 | over 50 ms, min 5 and 30 |
|---|---|---|---|---|---|---|
| open match, 219 land | NVIDIA | town, standing | 9.5 / 22.9 / 29 | 22 / 36.3 / 157 | 93, 45 | 0 of 1112, 1 of 542 |
| open match, 219 land | NVIDIA | in the battle | 25.1 / 37.5 / 52 | 31.5 / 50.6 / 63 | 40, 31 | 1 of 481, 5 of 374 |
| open match, 219 land | NVIDIA | moving the view | 7.2 / 31.4 / 43 | 9.5 / 45.6 / 79 | 106, 78 | 0 of 1067, 2 of 783 |
| open match, 219 land | NVIDIA | zooming at the town | 7.5 / 24.1 / 36 | 9.3 / 31.5 / 57 | 111, 84 | 0 of 1123, 1 of 841 |
| open match, 219 land | Intel | town, standing | 51.1 / 80.5 / 107 | 45 / 99.8 / 122 | 19, 21 | 121 of 233, 74 of 253 |
| open match, 219 land | Intel | in the battle | 69 / 113 / 113 | 49.9 / 126.6 / 218 | 14, 18 | 161 of 169, 105 of 216 |
| open match, 219 land | Intel | moving the view | 18.3 / 82.6 / 107 | 23.7 / 72.1 / 86 | 44, 35 | 44 of 446, 41 of 357 |
| open match, 219 land | Intel | zooming at the town | 34.3 / 218.9 / 226 | 15.5 / 198.2 / 232 | 21, 35 | 76 of 213, 46 of 353 |
| Chittor | NVIDIA | town, standing | 33.9 / 64.9 / 129 | 14.9 / 37.5 / 68 | 28, 62 | 21 of 338, 1 of 737 |
| Chittor | NVIDIA | in the battle | 43.8 / 68.9 / 76 | 22 / 48.1 / 51 | 22, 42 | 64 of 265, 2 of 502 |
| Chittor | NVIDIA | moving the view | 21.9 / 76.8 / 103 | 10 / 38.5 / 107 | 39, 78 | 29 of 399, 2 of 787 |
| Chittor | NVIDIA | zooming at the town | 24.1 / 57.7 / 77 | 9.8 / 27.6 / 48 | 40, 94 | 11 of 398, 0 of 944 |
| Chittor | Intel | town, standing | 65.9 / 153.3 / 159 | 22.4 / 47.5 / 65 | 15, 42 | 142 of 180, 5 of 506 |
| Chittor | Intel | in the battle | 44.3 / 82.9 / 85 | 34 / 68.1 / 140 | 22, 29 | 80 of 261, 16 of 342 |
| Chittor | Intel | moving the view | 21.3 / 95 / 121 | 14.2 / 56.9 / 86 | 36, 56 | 53 of 365, 7 of 562 |
| Chittor | Intel | zooming at the town | 34.7 / 202 / 222 | 17.5 / 135.7 / 144 | 23, 45 | 65 of 236, 20 of 451 |

| Game | Card | page, MB, min 5 → 30 | of it the game's own data (js) | graphics process, MB | things on the land |
|---|---|---|---|---|---|
| open match, 219 land | NVIDIA | 866 → 1067 | 256 → 247 | 1162 → 1565 | 4235 → 4154 |
| open match, 219 land | Intel | 864 → 1012 | 259 → 266 | 1414 → 2007 | 4233 → 4123 |
| Chittor | NVIDIA | 953 → 1094 | 330 → 344 | 1110 → 1566 | 6306 → 6297 |
| Chittor | Intel | 969 → 1141 | 348 → 340 | 1504 → 2027 | 6303 → 6280 |

## What it means

- **Memory:** the game's own data stay the same from minute 5 to 30 (256 → 247 and 330 → 344 MB). The page grows by 140 to 200 MB, nearly all of it by minute 8, then stays level. The graphics process grows by 400 to 590 MB; it was read only at minutes 5 and 30, so I cannot say whether that growth had stopped.
- **Not slower with time as such:** the open match on NVIDIA slows down somewhat (battle 25 → 32, town 10 → 22). Chittor is faster at minute 30 than at minute 5 on both cards. I did not find out why; the place of the fighting is not the same at both moments.
- **Intel:** in the slow pictures of both games the page most often waits (`(idle)`, see below); how much of a usual picture is waiting was not measured.

## What stands behind the pictures over 50 ms

| Game | Card | slow pictures | first cause, how many times, how long at most (ms) |
|---|---|---|---|
| open match, 219 land | NVIDIA | 10 | `(garbage collector)` 6x, 20; `(idle)` 2x, 100; `drawImage` 2x, 15 |
| open match, 219 land | Intel | 668 | `(idle)` 352x, 160; `drawImage` 234x, 21; `(program)` 29x, 19; `roomAt (game.js:665)` 29x, 16; `(garbage collector)` 20x, 147; `round (render.js:978)` 2x, 12; `apart (ground.js:248)` 1x, 11 |
| Chittor | NVIDIA | 130 | `drawImage` 76x, 32; `raise (ground.js:538)` 23x, 17; `roomAt (game.js:665)` 10x, 19; `(garbage collector)` 8x, 30; `(program)` 4x, 13; `seek (map.js:277)` 3x, 20; `getImageData in ground (bits.js:418)` 2x, 14 |
| Chittor | Intel | 388 | `(idle)` 294x, 159; `drawImage` 23x, 17; `(garbage collector)` 16x, 87; `raise (ground.js:538)` 11x, 21; `(program)` 10x, 22; `getImageData in ground (bits.js:418)` 9x, 55; `nameless (kit.js:33)` 6x, 20 |

The first cause is what took the largest part of that one picture. `(idle)`: the page waits, probably for the graphics card, not for its own work; `(garbage collector)`: the browser clears up memory; `drawImage`: drawing itself. The work around it is spread over many functions: `draw` 26 to 37 ms and the rules (`tick`) 8 to 17 ms on average in these slow pictures.

**Worth mending, by what a player would notice:**
1. **Zooming on Intel:** hangs of 135 to 230 ms, of which 100 to 160 is `(idle)`. The page's own work is only 40 to 70 of it.
2. **`getImageData` on Intel at Chittor:** 50 to 90 ms at a stroke, reading a picture back from the card: `take` in `js/weathering.js:109` (called by `torn`, damaged walls with growth) and `ground` in `js/bits.js:418` (through `dyed`, line 74, and `dried`, line 441). On NVIDIA 6 to 17 ms.
3. **Clearing up memory:** 16 to 30 ms on NVIDIA, up to 147 ms on Intel.
4. **`roomAt`, `separate`, `berthAt` in `js/game.js`** (men making room for each other): together 20 to 40 ms in the worst pictures of the large battle.
5. `judge` at Chittor through `mine` in `js/missions/kit.js:33`: 20 to 30 ms now and then at minute 30. **Careful:** the battle had ended by then (minute 8) and I kept it open, so a real player may never meet this.

## How it was measured, and what is not certain

- Both sides are filled up to 200 every 10 seconds of game time, with ten times the usual life, so that the fight goes on; 230 to 320 of the 400 stand close round the middle of the battle view. The open match got 80 more buildings a side at the start. No real match is this dense for 30 minutes: these are hard conditions, not the usual ones.
- Between minute 5 and 30 the game ran at up to 12 times its speed; it was measured at normal speed, each view about 10 to 12 s.
- The profiler that names the functions ran along and costs some time itself. Without it the numbers would be somewhat better.
- **Were the others' runs paused?** Yes, but not wholly in the first game: beside `open match, NVIDIA` one test of mine ran until 21:53 and one hand-played battle in another browser (two processors) until about 22:03. The two games at Chittor had the laptop to themselves.
- Not measured: Firefox and Edge, rain and night on purpose, other seeds, a second round.
