# The riders' flags of the opening film as real cloth

The old cloth hung straight down while its pole leans. Here the cloth is calculated on the true pole and laid over the film's own pictures. Run everything inside this folder, with `bpy`, numpy, scipy, opencv; `WORK` is a folder for all that is made.

    export WORK=/some/folder CAST=/some/folder/hcast; mkdir -p $WORK/f $CAST; ffmpeg -i ../../../assets/film/intro.mp4 $WORK/f/%04d.png
    python poles.py; python poles_fort.py                     the way of the poles (kept: poles.npz, pfort.npz)
    python art.py                                             paints the cloth: redflag.png
    python bake.py 3; python bake.py 7; python bake_fort.py   calculates the cloth, half a minute each: gallop left, gallop right edge, storm
    python chk.py 3; python chk.py 7; python chk.py fort      does the cloth pass through itself or its pole?
    python drawflag.py sky $WORK/sky 0-95                     the empty sky of the gallop
    WHO='(3,)' SAMPLES=64 python drawflag.py flag $WORK/fa 0-95;  WHO='(7,)' SAMPLES=64 python drawflag.py flag $WORK/fb 0-95
    python box.py; W=1920 SAMPLES=28 python fortfix.py draw $WORK/ft 90-143      the piece of the storm shot round its flag, drawn again with the same rain
    python join.py gallop; python join.py storm               mended pictures: $WORK/n/<picture of the film, from 1>.png
    python encode.py <out>; python prove.py <out>/intro-new.mp4
`encode.py` copies every group of pictures without a mended one bit for bit; `prove.py` compares every picture and the sound with the old film.

## Into another scene (for example the gallop drawn whole)
1. Same riders and paces as `opening_film.draw_horses`: `poles.npz` fits. If a rider, his pace or his pole is changed, run `poles.py` again first, then `bake.py 3` and `bake.py 7`; the cloth hangs on exactly this way of the pole.
2. In the scene take over the class `Show` of `drawflag.py` with its material lines (`art`, `M`, `TONE`, `wood`, `N`); `fortflag.py` shows the same as a module to import. Make `A=[Show(3),Show(7)]` and leave out the old `riderflag` meshes (the list `fl`). The old pole (`'pole'` in `opening_army.py`) must end 0.66 m (rider 3) and 0.25 m (rider 7) lower, see `DOWNS` in `bake.py`.
3. Before every picture call `x.to(k)` for each of them, `k` counted from the first picture of the gallop, 24 a second. Nothing has to be laid over afterwards: `compflag.py` and `join.py` are only for the old pictures.
