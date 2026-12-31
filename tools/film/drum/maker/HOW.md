# The maker's sign before The Drum (6 seconds, 144 pictures)
A spark, a sun of light, "Kang Way Games", and the sun folds down into the ropes of the drum of scene 1. Idea after the owner's word of 31 December (one move, no cut); nothing is copied.
- `python tools/blender/letters.py let maker`, then `stack.py` in the same folder: the name in two lines (`name.png`, already here).
- `intro.py 0 143 <folder> <picture 0 of scene 1> name.png`: `END` in it is the rim of the drum in that picture; when the camera of scene 1 changes, fit it again.
- `sound.py docs/trailers/drum/sound.mp3 out.wav`: six seconds before the music, on its beat (a blow every 2 seconds), and the whole music after it without a gap.
- `maker.mp4` ends on an older still of scene 1; pictures 110 to 143 are drawn again with the new picture 0.

## Second style: embers in the night (`docs/trailers/drum/maker-embers.mp4`)
- `embers.py 0 143 <folder> drum_end.jpg` draws all pictures (about 1 minute on 4 cores when four run side by side: first picture 0 1 2 3, and a step of 4 as the last word).
- To change the end: put the new last picture (1920x1080) beside a `.json` of the same name with the rim of its drum and its horizon, like `drum_end.json`, and draw 94 to 143 again. Everything before stays.
- `drum_end.py` rendered the single drum that stands in until picture 0 of scene 1 has one.
