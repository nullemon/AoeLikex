# From Begin to the first picture

27 December, against main version 77 (bf3b3370). One patch: `tools/jobs/mends/loading.patch` (css/game.css, index.html, js/fresh.js, js/ground.js, js/main.js, js/needs.js (new), js/render.js, js/sprites.js, tools/needs.mjs (new)).

## Where the time went

- **Before the first battle the browser fetched every figure of the whole game:** 328 files, 273 MB (`muster`). Nothing moved but the lamp. At 20 Mbit that is nearly two minutes, at 10 Mbit it would be about four.
- **Then the ground was painted in one go:** 2.5 to 4 seconds in which nothing could change on the screen.

## What was done

- Before the picture only those are fetched who stand there at the beginning, six at a time. Whoever may come later in this campaign follows quietly while the story is told and while the game is played (22 to 69 MB instead of 273). Who is in no list is fetched when he comes.
- The lists stand in `js/needs.js`, written by `node tools/needs.mjs` out of the files of the battles. **When a battle gets new people, run it again**; `node tools/needs.mjs check` says whether it is up to date.
- The ground is painted piece after piece, by the second thread and the first one side by side.
- A quiet line at the lower edge, in our own letters: "The land is being laid out." / "The land is ready. The people are coming. 7 of 27" / "The people are here. The ground is being painted. 7 of 24". Map and lamp are as they were.

## Measured (Khatoli, 1366 x 768, seconds from Begin to the picture)

| | before | after |
|---|---|---|
| nothing in the browser yet, 20 Mbit, 2 cores | 111.7 (272 MB) | 10.9 (21 MB) |
| everything in the browser, 2 cores | 6.6 | 5.1 |
| everything in the browser, 4 cores | 4.0 | 3.3 |
| Single Player, 2 cores | 4.1 | 3.9 |
| Single Player, 4 cores | 2.7 | 2.9 |
| longest time without a new word, 20 Mbit | 111.7 | 4.8 |
| longest halt, 2 cores | 3.3 to 3.6 | 0.8 to 1.1 |

These cores are faster than those of a small laptop; there everything after the fetching takes longer, before and after.

## Checked

- The painted ground is the same point for point in four lands (open match, Khatoli, Hydaspes, Ranthambore).
- A battle, start again, continue a saved game, an open match, the story before a battle, and a fault forced into the painting: the picture opens every time.
- 29 battles, about half an hour of each played by the computer: everybody who came is in the list or is always there from the start page. The other battles were not played.
- opening.cjs (Kalinga), quiet.mjs, texts.mjs pass. first_steps.cjs: 58 points good and no fault, but it did not come to its end within 700 seconds. memory.cjs stops with the same error with and without the patch (it waits for a button that cannot be pressed).

## What is left

- **The start page itself** fetches 61 MB before the button can be pressed: 25 seconds at 20 Mbit. It has its bar, and nothing was changed there. It is now the longest wait of a first visit.
- Not tried in other browsers than Chromium, nor on a real slow laptop.
