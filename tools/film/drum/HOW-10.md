# ready: scene 10 (to picture 1031), second making: `scene10b.py`

Kept from `scene10.py` (not changed, it is the library): the rider, his pose, the climb, the man with the shield, the near broken stones, the camera.
New, all from scene 11: the flag (deep red, two long tails, double gold border; its state at 1031 fits the first picture 1032 of scene 11), the long wall of single rough stones with worn pointed teeth and round towers, mountains, mist without a line, leafy trees, the army in white, red and saffron walking on. The great fort is not in it: this camera looks out over the plain, and the fort of scene 11 stands behind it.

    export HERO_TMP=<work folder> PYTHONHASHSEED=0       (HERO_GPU=0: processor only; SCENE2 as in HOW-3-11.md)
    python scene10.py cast                               once, about 5 minutes here
    python scene9.py cast A2 A3                          once, about 9 minutes here
    cp <work folder of scene 11>/host.npz $HERO_TMP/     or: python host.py, as in HOW-3-11.md
    python scene10b.py 996 1031 1920 72 <out>            first, last, width, samples, folder, step

File number = picture + 1000; what exists is not drawn again. `PART=x0,x1,y0,y1` (0 to 1, y from below) draws only that part.
Still: `docs/trailers/drum/stills/scene10b.jpg` (1031; flag and far wall were drawn in a second pass with `PART` and laid in). Clip: `docs/trailers/drum/scene10b-test.mp4` (every 2nd picture from 995, 640 wide, 16 samples, so it is grainy).

# The flag of scene 11: draw again 1157 to 1179, only a part

The folded tail sank through the cloth from 1160 to 1174. It now stays before the cloth (`flag11.npz`, read by `scene11.py`); at 1156 and 1180 the cloth is exactly the old one. Seed, light and camera are the same.

    PART=.28125,.40625,.30,.50 python scene11.py 1157 1179 1920 <samples as before> <out>

At 1920 x 1080 the part is 240 x 216 and belongs at x 540 and, from above, y 540. The cloth moves only inside .31 to .38 and .34 to .43; the rest is room for the seam. Looked at beside the old film at 1160, 1164, 1168, 1172 and 1176: the gold line runs through unbroken and the tail hangs before the cloth.
