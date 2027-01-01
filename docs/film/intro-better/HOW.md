# Two better scenes for the intro: stills for the owner

Only stills. `assets/film/intro.mp4` is not changed; nothing is drawn whole before the owner decides. Left is the film as it is, right is the new making.

| Picture | What | Second of the film |
|---|---|---|
| `A-old-new.jpg` | the festive elephant comes out of the gate | 9.2 |
| `A-feet.jpg` | the same elephant at the same moment from low down and further back. **A test look only**: at 9.2 s the film's camera does not show the feet | 9.2 |
| `B-old-new.jpg` | the gallop | 18.4 |
| `C-old-new.jpg` | the war elephant on the same new field | 22.5 |

Proof first: the old scenes were drawn again with the old files (Blender 5.3.1, processor). Gate picture 95, horses 27 and elephant 30 match the film at these seconds.

## What is new

- **A.** Skin with true creases (rings round the trunk, folds across the legs), freckled pink rims of ears and trunk, new eye with lids and lashes, nails that show, flowers and lines painted on brow, trunk, cheeks and ears. A great cloth with folds, border, tassels and small bells; a breast cloth with brass bells; a marigold garland. Squared stone with narrow joints, slabs with a little grass. No dust and almost no mist.
- **My own addition in A:** the passage was closed by a blank wall. It is open now, so one sees a house of the town behind the elephant.
- **B and C.** About 75,000 tufts (gallop) and 39,000 (elephant): turf, meadow grass, dry grass with ears, high grass, wild sugar cane, herbs. Tufts lean with the wind and lie down under hooves and feet. Bushes; mango, tamarind, flat-crowned babul, khejri, palmyra and date palms. Haze without an edge. No dust: bits of turf and blades fly.
- Walk, riders, horses, camera, timing and petals are the old ones. The riders' flag is the one of `opening_film.py`; I did not touch it. If the flag thread mends it in that file, this scene takes it over by itself. If it mends it elsewhere, the two must be joined.

The owner said the old head, two round domes with a cleft, looked wrong. Both gate pictures were drawn anew in one piece with one broad forehead (see below). The war elephant at 22.5 s and the far elephants of the army have it too.

## The new forehead for other scripts

`tools/blender/opening_head.py`. Old scripts that do not call it stay as they are.

- One animal: `from opening_head import forehead`, then `b = Bull(...); forehead(b)`, before the Bull goes to `Tusker`.
- All of them, far ones too: `import opening_head; opening_head.everywhere()` before the first Bull is made.
- The kept movements in `tools/film/*.npz` fit as before. Ears and tusks are not changed.

## How long one picture takes

Measured here at 1920 x 1080 on a processor with 4 cores, without the building of the scene (about 1 minute for each start):

| Scene | Samples | One picture | Pictures in the film | Whole scene on this processor |
|---|---|---|---|---|
| gate | 48 | 8 min | 96 (48 to 143) | about 13 hours |
| gallop | 40 | 4 min | 96 (0 to 95) | about 6 1/2 hours |
| war elephant | 40 | 3 min | 96 (0 to 95) | about 5 hours |

The gate needs 10.3 GB of memory, so never two of them at once on a machine with 16 GB.

## One command for the graphics laptop

From the folder of the game; it fetches Blender by itself the first time, can be stopped and started again, and makes a clip without sound:

    python tools/film/intro_better.py gate
    python tools/film/intro_better.py horses
    python tools/film/intro_better.py elephant

The work lies in `intro-better` beside the folder of the game. First a trial with one picture: `python tools/film/intro_better.py gate 95 95`. The command was tried here with two small pictures, and without a graphics card it fell back to the processor. Nobody has tried it on a graphics card yet, so its time there, and whether the gate fits into the card's memory, are not known. `GPU=0` draws on the processor.

Files: `tools/blender/opening_better.py` (start), `opening_better_gate.py`, `opening_better_field.py`, `opening_head.py`. They lie over the old files and do not change them.

## What is still weak

- **Not seen in motion.** I looked at single moments (gate 49, 72, 95, 140; gallop 2, 27, 50, 94; elephant 2, 30, 60, 94). Whether the grass flickers can only be seen in a clip. Draw a second of each scene small before the whole.
- The great cloth and the breast cloth swing by a formula with the step; they are not worked out as falling cloth. They could touch a leg at some moment.
- Gate: the feet are seen only in the first pictures of the scene; with the old camera they then leave the picture. The eye is alive but small in the picture. The light on the side of the face turned to the sun is strong and makes the painting there paler.
- Gate: the nails are still a little too even and too light, like eggs; it shows only in the first pictures.
- Gate: the house behind is the plain one of the old town, with a simple pierced screen. The garland and the seat on the back are less fine than the skin.
- Gallop: the grass right in front is blurred by the speed of the ride. That is true to a camera at 29 km/h, but single blades are seen only further back. A tuft leans as a whole; its blades do not bend one by one. Few bits of turf are in the air at 18.4 s.
- Gallop: the shutter is shorter than in the old film (0.10 instead of 0.32 of a picture), so the movement will look a little harder.
- War elephant: only the head, ground, trees and air are new. Skin and cloth are the old ones. The soldiers behind now stand to the knee or hip in grass.

## Does the war elephant slide? No: 0.00 cm

Measured in the scene itself, on the points of the skin under each of the four soles, for all 96 pictures. The ground does not move. While the whole sole lies on the ground (from 7 to 80 in a hundred of each standing; after that the heel lifts and the foot rolls over its front edge), its middle drifts **0.00 cm** forward, sideways and in height. That holds for all nine standings seen over more than a few pictures, and for the tenth, which is cut off by the beginning of the scene.

Why it can look different in the clip: the camera goes along. A fixed point of the ground right at the feet moves 2.3 (far side) to 2.4 (near side) points a picture at 640 wide, just as the standing ankle does (2.0 to 2.3). Grass that moves 2.7 points stands nearer to the camera than the feet.

## The gate in motion: `A-small.mp4` (all 96 pictures, 640 wide, 10 samples, no sound)

- **Seen:** all 96 pictures looked at as enlarged sheets, and every step from picture to picture measured. No cloth goes through a leg, nothing jumps, forehead one broad dome, eyes alive, petals calm, no dust, no people, no sudden flicker in ivy, moss or grass. The feet are in the picture only in the first few pictures, so sliding can hardly be judged there; no slip was seen.
- **Mended:** the light grew from picture to picture within one run (the sun was multiplied and the lamps added again before every picture, until the face was white). It is now set once. Stills of one picture were never touched by this.

### Drawing the gate at full size on several machines

- Shares: 48-83, 84-119, 120-143, in dozens: `parts/gate_0048-0059.mp4` and so on. `git fetch` before each dozen; `GPU=0 W=1920 SAMPLES=48`.
- Fetch before you start: commit 3cd8464 must be in, or the pictures grow brighter within each run. Do not change `opening_better_gate.py` or `opening_head.py` any more.
- Convert the clip to bt709, do not only label it, or the colours differ at the joins: `-vf scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int -c:v libx264 -crf 10 -preset slow -pix_fmt yuv420p -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc iec61966-2-1`.
