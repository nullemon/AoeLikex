# Scene 6b anew (scene6c.py), pictures 624..695, on another machine
File number = picture + 1000. Everything is in this folder except the body data, which lie in `tools/film/men/base`.

Needed: Python 3.13 with `bpy==5.3.1 numpy scipy pillow`, about 2 GB of disk, 16 GB of memory (measured on Windows: up to about 7 GB for the program while it draws).

Once, from the top of a checkout of `claude/legends-handover-laptop` (sparse: `tools/film/drum/pack6b tools/film/men/base`):

    export D=$HOME/draw6b PY=<python with bpy>
    mkdir -p $D/men && cp -R tools/film/drum/pack6b/scripts $D/men/scripts && cp -R tools/film/men/base $D/men/base
    $PY tools/film/drum/pack6b/pack6b.py unpack tools/film/drum/pack6b/kit $D        (21 files)

Draw (from, to, width, samples, folder, step):

    cd $D
    unset MH_DATA MH_SKIN RUN9 MEN9 CARDLOCK SCENE2 LITE PART BLUR
    export PYTHONHASHSEED=0 LOCKS=c HERO_TMP=$D/work6 HERO_GPU=0        (HERO_GPU=0: processor; leave it out on an NVIDIA card)
    for p in $(seq 695 -1 660); do $PY men/scripts/scene6a_lock.py $p $p 1920 48 out; done

LOCKS=c is a must: without it another scene is drawn. A picture that is already in the folder is left out. Each picture builds its whole scene anew, so any order gives the same picture.
To check: compare with `kit-688-small.png` here: picture 688, 320 wide, 4 samples, processor (`... 688 688 320 4 test`).

`man_*`, `run9`: our own figures. The runs come from CMU recordings (see ../HOW-MOCAP.md for the credit line); no recorded file is in the kit.

**Since 07:15 (laptop): quicker smoke.** scene6c.py now draws smoke with fixed steps (VOLSTEP=.5, the default). The picture is nearly the same (641: 1.3 of 255 on average). Pictures 624..639 were drawn the slow way (VOLSTEP=0), everything from 640 on the quick way: use the newest scene6c.py and do not set VOLSTEP.

**Since 08:00 (laptop): the bare trunk is out.** A far tree without its crown looked like a telephone pole (about x 1243, y 350-460). The new scene6c.py takes it out by itself; the log says `BARE TRUNK ['tree.026']`. Pictures drawn before are mended on the laptop (PATCH=1 draws only the strip), nobody needs to draw them again.
