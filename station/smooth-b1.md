# GOOD: the patch keeps what it promises. The longest stop in the first zoom out falls from 333-471 ms to 158-167 ms, and scrolling right after loading is almost free of jerks in a town (1 or 2 frames over 50 ms instead of 10 or 11). Not gone: about 9 frames over 50 ms in the first zoom out, and 12 to 16 when scrolling over the hills of Haldighati.

Tested: `790465f` with and without `07_smooth_b1.patch`. NVIDIA RTX 4060 Laptop, installed Chrome without a window, 1920x1080, real keys and wheel, runs in turn, one at a time. All processors together were at 56% to 91% (Blender of another thread was working). No page error. 27 December 2026.

## Frames over 50 ms

"First zoom out": six wheel steps two seconds after loading, then 2.6 seconds of waiting. "Scrolling": the four arrow keys, 2.3 seconds each, begun at once after loading.

| | Without: frames over 50 ms | With | Without: longest frame | With |
|---|---|---|---|---|
| Town, first zoom out (3 runs) | 8, 9, 11 | 9, 9, 9 | 471, 334, 442 ms | **167, 167, 158 ms** |
| Town, scrolling (3 runs) | 10, 11, 11 | **1, 1, 2** | 129, 146, 125 ms | **54, 54, 83 ms** |
| Haldighati, first zoom out (2 runs) | 9, 8 | **4, 4** | 467, 479 ms | **100, 129 ms** |
| Haldighati, scrolling (2 runs) | 25, 27 | **12, 16** | 238, 192 ms | **92, 92 ms** |

In the town's first zoom out the number of long frames did not fall, only their length.

## Which function is behind the long frames that are left

From one run each with the profiler on, which itself slows the page a little. Every frame over 50 ms was looked up; the lines are those of the patched files.

| Where | Frame lengths | What takes the time |
|---|---|---|
| Town, first zoom out | 139, 121, 114, 110, 66, 65 ms | `paint` (render.js:500) still paints up to 23 pieces, now rough ones, in one frame: `groundWork` (ground.js:343) with `survey` (:288) and `bumps` (:37), 46 to 104 ms of the frame |
| | 56 and 52 ms | one step of `groundWork` with `getImageData`; `updateFog` (render.js:816) and `drawImage` |
| Haldighati, first zoom out | 134, 134, 80, 69, 68, 67, 63 ms | the same `paint`, 24 to 108 ms; `survey` is the largest part (68 and 73 ms in the two longest). In four of them also `raise` (ground.js:566), 17 to 25 ms |
| **Haldighati, scrolling** | 92, 82, 80, 77, 77, 64, 59 ms and four shorter | **`raise` (ground.js:566) with `stand` (:547)**: 41 to 83 ms in one go. No piece is finished in these frames, so it is one single step of the work that is never interrupted |
| Town, scrolling | 53, 52 ms | `getImageData` under `damp` (weather.js:139), 14 ms, with the drawing of buildings; five pieces painted in one frame |

So two things are left: `raise` has no pause inside, and the rough pieces are still painted all in one frame (18 to 23 of them at about 5 ms, not the fiftieth part of the time the comment in the code names).

## Haldighati while it is painted for the first time

40 pictures in 10 seconds (one about every 0.23 s) with the patch and 36 without, zooming out, gliding and zooming in again. I looked at 18 and 6 of them; all were searched for black points by program.

- **Holes: none.** No black point inside the land in any picture.
- **Seams: none seen.** Rough and finished pieces meet softly.
- **Flashes: none seen,** but a flash shorter than a quarter of a second could slip between two pictures.
- **What one does see:** the rocky hill is missing from the rough pieces. The ground right of the army is flat and brown first, and the rock, the grass and the bushes on the ground come piece by piece in about five seconds.

![Top: with the patch, 0.6 and 5.2 seconds after the start. Bottom: without it, 0.6 and 6.5 seconds.](smooth-b1.jpg)

## Dust in the rain

38 men of Mewar march for six seconds, seven of them on horses or elephants. Counted: dust clouds that can be seen.

| | Without | With |
|---|---|---|
| Dry | 1161 | 1154 |
| Heavy rain, ground fully wet | 1737 | **0** |

**No dust any more on wet ground,** and no change when it is dry.

Not measured: the Intel graphics, a visible window, the wide lands with this patch. The driver of the NVIDIA card wrote three messages (nvlddmkm, number 13) into the Windows log at 03:33, during my other runs or Blender's; I do not know from which program, and no page failed.
