# FOUND: on the Intel card it is the smoothing of the pictures (`imageSmoothingQuality`). Set to "low", the town runs at 97 to 111 pictures a second instead of 11 to 19, and at 66 to 72 instead of 15 to 17 further out. Shared sheets alone make it far worse.

Tested: the branch at `790465f`, without any patch, `tools/film/smooth_intel.cjs`, installed Chrome, with `--enable-gpu --use-angle=d3d11 --ignore-gpu-blocklist --force_low_power_gpu`. The first line names the Intel card. 27 December 2026, 03:38 to 03:53. **It was not quite alone:** Blender and, in the second run, the map tools of other threads worked on the processor (64% to 77% in all just before). No test of the station was running.

## Read this one: two rounds with the usual limit of pictures

The script switches off Chrome's limit of pictures (`--disable-frame-rate-limit --disable-gpu-vsync`). With that the first run was useless (below). So I ran a private copy without these two switches, 2 rounds of 4 seconds; nothing else was changed. Here the rounds agree.

```
card: ANGLE (Intel, Intel(R) Arc(TM) Graphics (0x00007D55) Direct3D11 vs_5_0 ps_5_0, D3D11)

zoom 1.15 | pictures a second in each round | middle frame ms | slowest 5% over ms
as it is             10.6, 19.3 | 83.2, 52.5 | 142.3, 62.1
low                  96.7, 111.3 | 9.9, 8.9 | 15.7, 11.2
bitmaps              13.9, 16.7 | 72.9, 60 | 84.5, 69.5
shared sheets        1, 0.6 | 855.7, 1730.1 | 1423.3, 1730.1
shared sheets, low   117.9, 125.7 | 8.3, 7.8 | 10.9, 10.5
no small canvases    74.7, 74.1 | 13.1, 13.3 | 17.8, 17.6
no shapes            20, 18.2 | 50.3, 54 | 58.6, 66.5
no small map         21.4, 20.3 | 46.8, 43.2 | 55.4, 81.2
no weather           21.4, 23 | 46.7, 44.1 | 54.7, 52.3
no pictures          224.5, 228.5 | 4.3, 4.2 | 6.1, 5.9
drawn in a frame, as it is: {"fillRect":1,"large canvas":22,"image file":539.9,"fill":4,"small canvas":298.4,"read back":0}

zoom 0.7 | pictures a second in each round | middle frame ms | slowest 5% over ms
as it is             16.8, 14.9 | 58.9, 67.2 | 68.9, 76.1
low                  72.3, 66.1 | 13.7, 14.9 | 17.6, 18.1
bitmaps              14, 13.8 | 71, 72.7 | 82.3, 86
shared sheets        0.5, 0.4 | 2208, 2667.1 | 2208, 2667.1
shared sheets, low   25.8, 17.2 | 14.5, 16.5 | 19.5, 29.3
no small canvases    50.4, 43.8 | 19.7, 22.6 | 24.1, 28.2
no shapes            15.6, 13.4 | 63.5, 73.6 | 75.3, 91.3
no small map         16, 19.9 | 60.8, 48.9 | 75.9, 64.1
no weather           14.3, 16.6 | 69.2, 59.8 | 82.1, 69.2
no pictures          182.9, 170.5 | 5.3, 5.7 | 7.1, 8
drawn in a frame, as it is: {"fillRect":1,"large canvas":22,"image file":1211,"fill":4,"small canvas":166}
```

- **"low" is five to nine times as fast** close up and four times as fast further out. It is one line: the game sets "medium" in `js/render.js:209`.
- **The small canvases are not the reason by themselves.** Leaving them out helps (74), but with "low" they may all stay and it is faster still. My guess is that with "medium" the card first has to make smaller copies of every picture it is given; that is not measured. It would explain why one large shared sheet is the worst of all.
- **Shared sheets only together with "low",** and then they gain little close up (118 and 126) and lose further out (26 and 17).
- Bitmaps, shapes, the small map and the weather make no difference worth the work.
- Not measured: how "low" looks (edges of shrunken pictures may flicker or look harder), and what it does on the NVIDIA card.

## The run exactly as asked for: 3 rounds, 4 seconds

**Do not use these numbers.** The rounds contradict each other (0.7 against 22 for the same way), with stops of up to eight seconds, and the page crashed in the second half. Probably more pictures are handed over than the card can draw, and they pile up.

```
card: ANGLE (Intel, Intel(R) Arc(TM) Graphics (0x00007D55) Direct3D11 vs_5_0 ps_5_0, D3D11)

zoom 1.15 | pictures a second in each round | middle frame ms | slowest 5% over ms
as it is             11.9, 38.3, 36.7 | 19.5, 8.9, 8.2 | 460.9, 113.9, 150.2
low                  103.6, 19.9, 3.3 | 9.3, 8.4, 7.3 | 13.8, 360.4, 376.8
bitmaps              14.7, 20, 21.7 | 8.5, 8.7, 7.6 | 412.3, 363.1, 332.6
shared sheets        19.2, 0.7, 26.7 | 10.9, 635.4, 7.9 | 332.5, 5586.9, 18.8
shared sheets, low   0.7, 0.5, 0.8 | 307.7, 1036.4, 321.2 | 4106.8, 5789.3, 5729.7
no small canvases    1, 0.8, 0.7 | 9.5, 6.7, 9 | 6040.8, 6012.3, 8248.8
no shapes            0.8, 0.8, 22 | 14.4, 10.5, 8.2 | 5165.7, 4880.3, 335.4
no small map         1.3, 9.8, 20.6 | 11.6, 8.6, 8.3 | 5423.5, 305.9, 367.2
no weather           0.7, 0.5, 16.7 | 9.1, 14, 8.1 | 5668.2, 5934.6, 415.6
no pictures          7.7, 201.8, 225.8 | 4.2, 3.9, 3.6 | 131.1, 5.7, 5.1
drawn in a frame, as it is: {"fillRect":1,"large canvas":22,"image file":597,"fill":4,"small canvas":272.8,"read back":0.2}
FAIL page.evaluate: Target crashed 
```
