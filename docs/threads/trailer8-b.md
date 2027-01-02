# Trailer 8, part B: one field, six centuries

One camera that never moves, low behind a commander on a rise. At each stroke of the drum a wave of dust and light runs over the field from the left in half a second, and behind it stands the next century. At the end the camera climbs into smoke.

## The pieces (docs/trailers/drum/v8/)

1920x1080, 24 pictures a second, no sound. Every file has 12 pictures of handle before and after. Pictures are counted from 0 within the file. Where two files meet, the handles show the same pictures, so a hard cut on the stroke is right.

| file | what | length with handles | stroke | other hits |
|---|---|---|---|---|
| b1_bows.mp4 | 326 BCE: bows, long shields, chariots; dawn | 96 | 12 | a cloud of arrows leaves the bows at 37 |
| b2_elephants.mp4 | war elephants in a line; morning | 96 | 12 | |
| b3_riders.mp4 | mailed riders charge through dust; noon | 96 | 12 | the two lines meet at the next stroke (84) |
| b4_fortress.mp4 | the stone fortress, stone throwers, arrows; late afternoon | 96 | 12 | the arms loose at 12, 22, 30 |
| b5_matchlocks.mp4 | rows of matchlock men; evening haze | 96 | 12 | a rolling volley starts at 14, 38 and 62 |
| b6_guns.mp4 | guns, the wall breaks and falls; sunset | 96 | 12 | guns at 12, 14, 17, 19, 21, 25; the wall goes from 28 on |
| b7_rise.mp4 | the camera climbs into smoke and dust | 72 | | the climb starts at 12, all smoke from about 50 |

In the whole scene the strokes fall at pictures 0, 72, 144, 216, 288 and 360; the climb starts at 432. Lay each file so that its picture 12 lies on its stroke.

## How it is made (tools/film/drum/v8/field8/)

Nothing is taken from outside. The land of a century stands still, so it is drawn once, with depth; the people are drawn for every picture without land; their shadows and the commander for every second picture, with the middle of two between them. `comp8.py` lays all together and adds smoke, dust, arrows, fire, the wave and the colours of the film. That is why this scene can be made without a graphics card.

1. `cast8.py` makes the figures, `cmd8.py make 1..6` the commanders, `fall8.py` the falling wall, `puff8.py` the clouds (once).
2. `draw8.py land <century> 1920 36 <folder>`, then `draw8.py people`, `draw8.py shade` and `cmd8.py draw`.
3. `comp8.py clip <folder> <century> -12 83 out.mp4`. `rise8.py` makes the climb.

`set8.py` holds camera, land and the six lights; `people8.py` who stands where and when he fires.
