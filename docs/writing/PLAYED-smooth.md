# Played: scrolling and zooming

**Short answer: the ground and the buildings now move as one, in a small town and in a large one. The old sliding is gone, and I found no one-frame flash. What is left are single long frames: about half a second the first time you wheel-zoom, and about a quarter of a second with the arrow keys in a large town.**

## How it was tested

- Judged from the game itself: single pictures taken one after another and saved as PNG. No video.
- Version `4dee542` ("new"), against `0f87218` ("old", just before the smoothing fix `0420cf2`), same saved town, same moves.
- Two towns: a small Shahi Age town with 21 people (new and old version), and a large Kila Age town with 110 to 117 people (new version only).
- **My machine has no graphics card.** Everything is drawn by the processor, so even standing still a frame takes about 74 ms (13 a second). That is not the game's fault. Compare new with old, and the longest frame with the usual one; do not read the numbers as what a player gets.

## Worst faults first

1. **The first wheel-zoom has one very long frame: 532 ms in the large town, 497 ms in the small one** (small town, old version: 521 ms, so the fix did not change it). The second time over the same ground the longest is 163 and 132 ms. In the pictures of the large town the longest frame (420 ms) came while zooming back in. My guess, not checked in the code: something is made the first time each zoom size is needed. Making it before play starts, or in small pieces, should remove it.
2. **Arrow keys in the large town: longest frame 290 ms**, and 3 of 28 frames took more than twice the usual time. The small town has hitches of about 200 ms with the keys and the right button. In the one I could match to a picture, new land came into view and the trees turned sharper in a single frame. It happened once and did not turn back.

## Case by case, small town

| Case | Buildings shift against the ground, new | Same, old | Sharp to soft and back? | Usual / longest frame, new | Usual / longest, old |
|---|---|---|---|---|---|
| Standing still | not measured | not measured | not looked at | 74 / 104 ms | not measured |
| Right-button drag | 0.05 px, worst 0.15 | 0.32 px, worst 0.54 (single spots about 1.1) | No; trees turn sharper once and stay so | 72 / 208 ms | 74 / 219 ms |
| Arrow keys | 0.06 px, worst 0.18 | 0.12 px, worst 0.31 | No | 75 / 202 ms | 77 / 210 ms |
| Wheel, first time | about 0.26 px, never above 0.45 | about 0.48 px | No | 70 / **497** ms | 68 / 521 ms |
| Wheel, second time | not measured separately | not measured separately | not looked at separately | 69 / 132 ms | 63 / 129 ms |
| Slow zoom | about 0.31 px, never above 0.45 | not measured (the run failed) | No | 73 / 126 ms | 74 / 131 ms |

While zooming, the picture itself changes size, and my measuring is only good to about half a pixel there. So the zoom figures mean "no shift I can prove", not "a shift of a quarter pixel". For drag and keys the measuring is finer.

## Case by case, large town, new version

| Case | Buildings shift against the ground | Sharp to soft and back? | Usual / longest frame |
|---|---|---|---|
| Standing still | not measured | not looked at | 113 / 151 ms |
| Right-button drag | 0.19 px, worst 0.44 | No | 112 / 218 ms |
| Arrow keys | 0.14 px, worst 0.22 | No | 123 / **290** ms |
| Wheel, first time | 0.36 px, worst 0.60 (at the limit of my measuring) | No | 98 / **532** ms |
| Wheel, second time | not measured separately | not looked at separately | 107 / 163 ms |
| Slow zoom | not measured | not looked at | 104 / 167 ms |

The shift is that of a typical piece of the picture (100 px wide). Single pieces moved by up to 7 px, but they did so standing still too, at a spot that wandered: I take them for people walking, and did not check each one.

Moving costs the large town hardly more time than standing still. So the usual frame is slow because of my machine and the many people, not because of the scrolling.

## The wheel and the flash

**The wheel** used to jump 16 parts in a hundred at once on every notch. Now it glides: about 10, then 3, then 1.

**The one-frame flash:** not seen in any picture. At 13 frames a second I cannot rule out a flash that shows only on a fast machine.

## What I did not do

- The large town was not tried in the old version, and its slow zoom was timed but not looked at in pictures.
- No test on a machine with a graphics card. Please try that before calling it finished.
- The pictures are not saved in the repo.
- The newer version with the second round of battle mends was not tested for this.

## Sources

The game itself, versions `4dee542` and `0f87218`; frame times read from the page; positions measured between PNG pictures.
