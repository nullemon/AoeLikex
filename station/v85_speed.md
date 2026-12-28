NOT GOOD yet, but twice as fast as before: on the Intel graphics three of the four places stay under 50 pictures a second (46, 31, 30). For two of them the cause is found, and one line mends them (78 to 91).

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
