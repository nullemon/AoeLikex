NOT GOOD yet: on the Intel graphics the hall (46), one screen north (32) and the river (29) stay under 50 pictures a second in Version 86 too. The cause of the two at the river is found, and one line mends them (109). Empty black land is good now (237). The long stop at Continue did not come back in three tries.

# Version 86 (`dfcfcbaf`), 28 December 2026, 11:20 to about 12:20

Measured as below for Version 85, same match, clear weather, no page error. Every number is one run of 4 seconds, `ready` true in all plain Intel runs, false with `draw=old` and on NVIDIA.

| Intel Arc Graphics | 1600 x 900, plain | `draw=old` | **with the one line of part 2** | 1920 x 1080, plain | `draw=old` | **with the one line** |
|---|---|---|---|---|---|---|
| hall, start | **47 46** | 23 21 | 45 | **46 49** | 22 21 | 48 |
| one screen north, start | **31 32** | 15 16 | 109 | **27 26** | 16 16 | 90 |
| river, start | **28 30** | 14 15 | 109 | **27 28** | 16 14 | 70 |
| one screen south, start | 132 130 | 90 92 | 131 | 125 130 | 137 137 | 128 |
| hall, in | 102 103 | 141 143 | 105 | 67 66 | 101 99 | 64 |
| north, in | 117 123 | 129 130 | 121 | 84 79 | 103 88 | 89 |
| river, in | 114 123 | 122 129 | 126 | 81 85 | 110 112 | 88 |
| south, in | 114 119 | 178 176 | 119 | 109 114 | 177 185 | 110 |

NVIDIA RTX 4060 Laptop, plain and `draw=old`: 1600 x 900 hall 98 and 100, north 179 and 185, zoomed in 149 and 160, 201 and 209; 1920 x 1080 hall 84 and 85, north 159 and 161, zoomed in 127 and 127, 184 and 183.

**Black land nobody has seen** (Intel, 1600 x 900, no bank in sight as far as I could tell), pictures a second, and in brackets how far `app.renderer.painted` had grown since the jump:

| after the jump | 5 seconds | 20 seconds | 60 seconds |
|---|---|---|---|
| Version 85 | 176 179 (524 510) | 237 238 (762 765) | 236 233 (762 765) |
| Version 86 | 237 239 237 (238 235 240) | 237 239 238 (361 359 363) | 224 229 233 (659 658 661) |

So the slower painting helps, but it was not the main cause of row 2 in `hand82.md` (32 to 40 there). Black land with a river under it is still slow: that is the foam, part 2 below. That row 2 was a place with a river under it I conclude, I have not gone back to it.

**First look at the rival's new town**, three tries: longest 110, 118 and 114 ms, again the first picture after the jump (longest task 98, 111 and 104 ms: `drawTerrain` → `groundWork`).

**Continue.** The match that stood still for 10 seconds is gone with its browser. Rebuilt three times: a match opened, a tour over the whole land, "Save and leave", then Continue 2 seconds after the menu had come, with a trace of all processes. The pressing was done by script, not by mouse.

| | tour | graphics process before leaving | longest stops after Continue |
|---|---|---|---|
| Version 86, Ganges, 17:20 | 1 minute | 2.1 GB | 0.66 and 0.63 s |
| Version 82, Ganges, 20:50, Kila Age | 3 minutes | 2.3 GB | 0.65 and 0.37 s |
| Version 86, the same | 9 minutes | 2.7 GB | 0.63 and 0.45 s |

**The stop of 10 seconds did not come back, so I cannot name its functions.** In the hand play the graphics process held 4.6 GB, which I did not reach. What the main thread does in an ordinary Continue (first two runs read):

- first stop, 0.65 s: `start` → `thaw` (js/save.js) → `Game` → `GameMap` → `generate` → `lay` (js/regions.js), about 0.35 s, and `setGroundImages` (js/ground.js), about 0.26 s
- second stop, 0.35 to 0.62 s: the first `draw`, in it `wear` → `wearGround` → `groundFields` (js/ground.js)
- after that some seconds of 120 ms each: `lay` (js/render.js) → `groundWork` → `fill` (js/groundfill.js), the ground being painted behind the loading picture
- before the press the main thread is busy with `matte` in js/startview.js (the moving picture of the menu), about 0.4 of every second; it goes on until the match stands
- the graphics process: no single task over 43 ms in the 6 seconds after the press (first run)

# Version 85, measured before it

Version 85 (`f59dde19`), 28 December 2026, 10:47 to about 11:20. Chrome without a window, silent, on mains, a fresh page for every run, plain and `?draw=old` in turn. No page error in any run.

**Another match than in `hand82.md`:** that saved match was gone with its browser. Instead: the Kaveri, Easy, at 17:20, a town of 83 buildings that a computer player built by itself; the village of the hand play was smaller. The match runs while it is measured, clear weather.

## 1. Pictures a second

Every number is one run of 4 seconds. "Start" is the zoom at which the match opens (1.15; at 1920 x 1080 1.3), "in" is 1.65.

**Intel Arc Graphics** (`ANGLE (Intel, Intel(R) Arc(TM) Graphics (0x00007D55) Direct3D11)`), `ready` was true in all plain runs and false in all `draw=old` runs

| | 1600 x 900, plain | `draw=old` | 1920 x 1080, plain | `draw=old` |
|---|---|---|---|---|
| hall, start | **47 45 46** | 23 22 23 | **47 47 46** | 23 23 21 |
| one screen north, start | **32 30 30** | 16 16 16 | **28 28 29** | 17 16 17 |
| river, start | **29 30 31** | 15 14 14 | **28 28 28** | 14 14 17 |
| one screen south, start | 95 100 101 | 90 89 90 | 99 103 101 | 120 123 128 |
| hall, in | 74 82 88 | 108 107 104 | 62 59 56 | 87 84 89 |
| north, in | 110 116 118 | 151 151 132 | 81 75 76 | 99 100 100 |
| river, in | 112 120 123 | 143 141 130 | 93 88 92 | 107 107 114 |
| south, in | 118 124 122 | 193 201 192 | 120 118 118 | 196 190 197 |

Bold: under the wanted 50. Zoomed in, the kept pictures cost a little, always above 50. In rain (one plain run, 1600 x 900): hall 43, north 29, river 28, south 69; zoomed in 59 to 93.

**NVIDIA RTX 4060 Laptop**, `ready` false everywhere, as wanted

| | 1600 x 900, plain | `draw=old` | 1920 x 1080, plain | `draw=old` |
|---|---|---|---|---|
| hall, start | 89 90 | 92 93 | 79 83 | 88 78 |
| north, start | 131 128 | 138 132 | 116 125 | 129 119 |
| hall, in | 136 131 | 143 142 | 95 108 | 112 94 |
| north, in | 201 204 | 204 204 | 190 189 | 200 180 |

## 2. Why the river places are still slow: the foam along the banks

`drawShore()` in js/water.js draws more than a hundred small pieces for each picture, shrunk to 0.58 with the blending "medium" from canvases of 1600 x 450. The foam is drawn under the black land too, so a river nobody has seen costs just as much.

- Trees, walls or buildings left out: no change (32 to 34). Only the ground left: 38. Everything blended "low": 119 and 140. **"low" for the foam alone: 107 and 111; for everything but the foam: 33 and 34.** (Match paused, one screen north.)
- It is slow only while the foam is shrunk to less than about 0.75: zoom 1.0 gave 96, 1.15 to 1.35 gave 30 to 40, 1.5 and more 136 to 138. Why 1.0 is fast I have not looked into.

**The mend I tried**, in `drawShore()`, exchanged on its way into the browser, no file changed:

```
ctx.setTransform(1, 0, 0, 1, 0, 0);                        // before the loop over the shores:
const blur = ctx.imageSmoothingQuality; ctx.imageSmoothingQuality = 'low';
...
ctx.setTransform(m); ctx.imageSmoothingQuality = blur;     // after it
```

| Intel, match running | 1600 x 900 without | with | 1920 x 1080 with (without: table above) |
|---|---|---|---|
| hall, start | 45 47 | 47 46 | 44 46 |
| north, start | 31 32 | **87 91** | **83 86** |
| river, start | 31 30 | **78 82** | **65 65** |
| south, start | 100 101 | 107 120 | 115 115 |
| hall, in | 76 75 | 101 103 | 66 67 |

I see no difference in the look of the bank (above without, below with, enlarged three times; one still picture compared, not the movement): ![](v85_speed/shore.jpg)

**The hall** stays at 44 to 47 with it. There the game's own drawing (`draw()`) takes 14 of about 22 ms; the rules take 1 ms. With the match paused it is 60. Which part of `draw()` it is, I have not measured.

## 3. First look at a rival's new town

Three tries, page freshly loaded each time, rival razed and his new town founded, 30 of my men fighting before it. Longest time without a new picture after the jump: **128, 119 and 107 ms**. The stop of 3.6 seconds from the hand play did not come back.

Longest task: the first picture after the jump, 122, 112 and 104 ms. About half of that or more is the ground of the new place being painted for the first time: `drawTerrain` → `groundWork` (js/ground.js), in it `surveying` and `fill` (js/groundfill.js). After that nothing above 55 ms.

**Not measured:** other browsers, a hand-played match, other lands, night, the mend on the NVIDIA card.
