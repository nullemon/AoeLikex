GOOD with one small rest: everywhere above 50 pictures a second on the Intel graphics, except over the hall in the first seconds after a match is opened (44 to 48; after half a minute 51 to 54, after a minute 53 to 57). The long stop at Continue did not come back in seven tries.

Version 87 (`ea82d4f8`), 28 December 2026, 12:00 to about 12:25, on mains, Chrome without a window, silent, fresh page for every run, no page error. The town of 83 buildings of `v85_speed.md` (Kaveri, Easy, 17:20), the match running, clear weather. Card: `ANGLE (Intel, Intel(R) Arc(TM) Graphics (0x00007D55) Direct3D11)`, `ready` true in all runs.

## 1. Pictures a second

| | 1600 x 900, plain | `?ready=canvas` | 1920 x 1080, plain | `?ready=canvas` |
|---|---|---|---|---|
| hall, start | **44 48 48** | **47 46 49** | **48 48 48** | **49** 50 **47** |
| one screen north, start | 103 109 98 | 99 94 107 | 86 78 88 | 82 72 77 |
| river, start | 89 109 96 | 86 78 84 | 73 75 77 | 72 74 78 |
| hall, zoomed in | 84 93 99 | 93 95 97 | 60 60 55 | 51 61 60 |

In Version 86 north had 31 and 32, the river 28 and 30. **Finished bitmaps against canvases:** perhaps a little better north and at the river at 1600 x 900, over the hall no difference that can be told from chance.

**The hall gets quicker by itself** (plain, view kept on the hall, two runs each, 4 seconds measured):

| begun after the view was set | 1600 x 900 | 1920 x 1080 |
|---|---|---|
| 3 seconds | 45 46 | 47 48 |
| 30 seconds | 52 54 | 51 52 |
| 60 seconds | 57 57 | 53 55 |

Why, I have not measured. In these first seconds the far land is still being painted (`painted` grew for over a minute in Version 86); that would fit. The match itself also goes on in that time.

## 2. What the hall costs

1600 x 900, start zoom, one page, each group left out for 3 seconds, two rounds, the whole picture in between. In sight: 100 trees and goods, 50 buildings and pieces of wall, 35 people, 6 animals.

| left out | pictures a second | milliseconds in `draw()` |
|---|---|---|
| nothing (10 times) | 46 to 61, middle 57 | 8.2 to 11.3 |
| **trees and goods** | **72 87** | 7.6 6.9 |
| **walls** | **72 67** | 8.8 8.8 |
| all houses, walls, people, trees, animals | 195 223 | 3.1 2.6 |
| people | 59 61 | 7.1 8.1 |
| houses | 52 55 | 8.8 8.5 |
| sights | 53 63 | 9.5 7.4 |
| tall grass | 44 61 | 8.6 8.5 |
| fog | 54 59 | 9.6 8.6 |
| weather | 58 57 | 10.4 8.7 |
| ground (`drawTerrain`) | 61 54 | 8.4 7.9 |
| wear, field work, weathering, `behind`, birds and cattle | 52 to 64 | 8.3 to 11.2 |

So: **the trees first, then the walls.** Everything else is lost in the ups and downs. Leaving the walls out does not shorten `draw()`: they cost the graphics side, not the script.

Where the script's time goes in a picture of 17 ms (6 seconds of profile): `draw` with all it calls 10.2 ms, of it `blit` 5.3, and in that mostly `put()` 4.8 (1.7 in `put` itself, most of the rest in `drawImage`); `put` of js/bits.js 1.6, `drawBuilding` 1.4; the rules 0.6. My measuring wrapper round `drawImage` is included, so the true numbers are a little smaller.

## 3. Continue with a large saved match

Ganges, Hard, 45:00, Shahi Age, 225 buildings and 144 people of both sides (grown by two computer players). Pressed with the mouse 2 seconds after the menu had come.

| | match stands after | longest without a new picture |
|---|---|---|
| fresh browser profile, Continue as the very first thing | 4.3 s | 0.68 and 0.65 s |
| the same profile, browser closed and opened again | 3.8 s | 0.68 and 0.63 s |
| fresh profile, one minute of looking round, "Save and leave", Continue | 4.0 s | 0.65 and 0.44 s |
| the same once more | 4.1 s | 0.65 and 0.55 s |

**The stop of 10 seconds is not found.** Together with `v85_speed.md` that makes seven tries without it. It came twice of two in the hand play, in one browser that had been open for over an hour, on Version 82. That length of time is the one thing I have not rebuilt.

What fills the two stops there are (two of the four traces read):

- **0.63 to 0.66 s, about 1.1 to 1.6 s after the press:** one task: `start` → `thaw` → `new Game` → `GameMap` → `generate` → `lay` (js/regions.js), about 0.35 s, and `setGroundImages` (js/ground.js), about 0.25 s
- **0.41 to 0.64 s, about 3.5 s after the press:** the first `draw()`, in it `wear` → `wearGround` → `groundFields` (js/ground.js), about 0.2 s
- from then on pictures of about 120 ms: `lay` (js/render.js) → `groundWork` → `fill` (js/groundfill.js), the ground painted behind the loading picture
- meanwhile the menu picture goes on: `matte` (js/startview.js), 0.2 to 0.45 s of every second until the match stands
- the graphics process: longest single task 44 ms (fresh profile) and 132 ms (after leaving); in the second the main thread waits for it 128 ms in `getImageData` or the like (`ReadbackImagePixels`)

**Not measured:** the NVIDIA card on this version, rain, other lands, a browser open for an hour.
