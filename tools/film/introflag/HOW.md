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
