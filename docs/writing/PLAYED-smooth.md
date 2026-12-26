# Played: scrolling and zooming

**Short answer: in a small town the ground and the buildings now move as one. The old sliding is gone, and I found no one-frame flash. What is left is one long frame, about half a second, the first time you wheel-zoom. The large town was not tested.**

## How it was tested

- Judged from the game itself: single pictures taken one after another and saved as PNG. No video.
- Version `4dee542` ("new"), against `0f87218` ("old", just before the smoothing fix `0420cf2`), same saved town, same moves.
- A small Shahi Age town with 21 people.
- **My machine has no graphics card.** Everything is drawn by the processor, so even standing still a frame takes about 74 ms (13 a second). That is not the game's fault. Compare new with old, and the longest frame with the usual one; do not read the numbers as what a player gets.

## Worst faults first

1. **The first wheel-zoom has one very long frame: 497 ms** (old: 521 ms, so the fix did not change it). The second time over the same ground the longest is 132 ms. Something is made the first time each zoom size is needed. Making it before play starts, or in small pieces, should remove it.
2. **Hitches of about 200 ms while moving with the keys or the right button.** In the one I could match to a picture, new land came into view and the trees turned sharper in a single frame (by 10 to 33 parts in a hundred). It happened once in the drag and did not turn back.

## Case by case

| Case | Buildings shift against the ground, new | Same, old | Sharp to soft and back? | Usual / longest frame, new | Usual / longest, old |
|---|---|---|---|---|---|
| Standing still | not measured | not measured | not looked at | 74 / 104 ms | not measured |
| Right-button drag | 0.05 px, worst 0.15 | 0.32 px, worst 0.54 (single spots about 1.1) | No; trees turn sharper once and stay so | 72 / 208 ms | 74 / 219 ms |
| Arrow keys | 0.06 px, worst 0.18 | 0.12 px, worst 0.31 | No | 75 / 202 ms | 77 / 210 ms |
| Wheel, first time | about 0.26 px, never above 0.45 | about 0.48 px | No | 70 / **497** ms | 68 / 521 ms |
| Wheel, second time | not measured separately | not measured separately | not looked at separately | 69 / 132 ms | 63 / 129 ms |
| Slow zoom | about 0.31 px, never above 0.45 | not measured (the run failed) | No | 73 / 126 ms | 74 / 131 ms |

While zooming, the picture itself changes size, and my measuring is only good to about half a pixel there. So the zoom figures mean "no shift I can prove", not "a shift of a quarter pixel". For drag and keys the measuring is finer.

**The wheel** used to jump 16 parts in a hundred at once on every notch. Now it glides: about 10, then 3, then 1.

**The one-frame flash:** not seen in any picture. At 13 frames a second I cannot rule out a flash that shows only on a fast machine.

## What I did not do

- **No large town.** This was the heart of the question, and it is still open. In an earlier round, on an older version, a town of 54 people had usual frames of 136 to 149 ms and a longest of 390 ms.
- No test on a machine with a graphics card. Please try that before calling it finished.
- The pictures are not saved in the repo.
- The newer version with the second round of battle mends was not tested for this.

## Sources

The game itself, versions `4dee542` and `0f87218`; frame times read from the page; positions measured between PNG pictures.
