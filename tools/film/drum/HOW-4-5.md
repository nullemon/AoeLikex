scene 4 ready (the commit that wrote this line, or later). FIRST the preparation below, in a new folder. Compare with stills/scene4.jpg, picture 406 (there the tip of the trunk is already curled: the trunk is slower now); movement: ../../../docs/trailers/drum/scene4-test.mp4, every fourth picture

    python scene4b.py 324 419 1920 128 <new folder>      in tools/film/drum; HERO_TMP = folder W4; film 336..407

scene 5 ready (the commit that wrote this line, or later). FIRST the preparation below, in a new folder. Compare with stills/scene5.jpg, picture 466; movement: ../../../docs/trailers/drum/scene5-test.mp4, every fourth picture. Since then the eye tilts up a little earlier and farther, so that the whole blade stays in the picture

    python scene5b.py 396 539 1920 128 <new folder>      in tools/film/drum; HERO_TMP = folder W5; film 408..527

File number = picture + 1000; a picture that exists is not drawn again; a sixth word is the step. `scene4.py` and `scene5.py` are the library below and belong to the opening film as well: draw with the files that end in b.

# Once before, processor only
`export PYTHONHASHSEED=0 SCENE2=<scene2/scripts> HERO_GPU=0`. Two NEW folders of their own: both keep files of the same name, and files of the older making do not fit. Work in `tools/film/drum/scene45`. Seconds on four slow cores.

    export HERO_TMP=W4                                              export HERO_TMP=W5
    python ../scene4b.py bull                       150 s           copy horse.blend and horse_0.0019.npz (scene 2)
    python commander2.py                            590 s           python horse5.py                                        29 s
    python commander2.py finish                      10 s           python ride2.py                                       1005 s
    python driver2.py                               311 s           LOOKS="<below>" python ../../opening2/act6.py finish    10 s
    python driver2.py finish                         10 s           python thin.py ride5                                     5 s
    python thin.py cmd4 mah4                         20 s           python prep5.py b0 b1 b2                               130 s
    (`cast` in W4 must be new: another head) host.npz                              python ../scene5b.py prep hair; the same with 0, 1 ... 7  136 s, three at a time

    LOOKS: {'eyebrows-left-down': .9, 'eyebrows-right-down': .9, 'nose-compression': .9, 'nose-left-dilatation': .8, 'nose-right-dilatation': .8, 'eye-left-slit': .40, 'eye-right-slit': .38, 'mouth-open': .46, 'mouth-upward-retraction': .5, 'mouth-depression': .8, 'mouth-depression-retraction': .5, 'mouth-eversion': .4, 'nose-left-elevation': .5, 'nose-right-elevation': .5, 'neck-platysma': .7}

# Memory: read this first
Drawing takes about 14 GB of ordinary memory for scene 4 and more than 14 GB for scene 5 (here with 10 GB of swap space on the disk). Nothing else may run beside it. The renderer itself says 4.3 GB (scene 4) and 6.3 GB (scene 5). If the card has less: `FUR=60000 STRANDS=.35 GRASS=9000` for scene 5. No card was tried.

# What is where
- `scene45/land45.py`: the land of scenes 3 and 11 (`ground.py`, `fort.py`, `field.Air`) for scenes that look the other way and keep their scene from picture to picture. `banks()`: mist; the veil of the air must never lie on it twice, or the sheets show an edge. `Far`: the castle with a third of the points of its hill. `Ranks`: waiting beasts of `host.npz`. `near(whip=)`: the grass before the riders.
- `scene45/truefist.py`: a hand that closes round a shaft. `driver2.py`: the driver's hand on the goad. `thin.py`: skin under the clothes is dropped.
- Scene 4: throw and trumpet call of `opening2/act.py`; `commander2.py` holds the hand bent before it. `head2.py`: softer forehead and its embroidered cloth. Seen from the side, a slow push in: head of the elephant with eye, ear and trunk, the commander above it, the castle between his hand and the trunk. `CX CY CT`: the castle, in the sun.
- Scene 5: gallop, body and shout of `opening2/lean.py` and `act6.py`; `ride2.py`: the sword arm, bent, blade forward on the stroke at 19.0 s. `PLACE` in scene5b.py: where the riders go. Side view from the grass; the opening film sees him from before. No castle: the horses fill the land.

# Weak
- Scene 4: waiting foot soldiers only sway; the wrinkles round the elephant's eye are very even rings.
- Scene 5: the horse's mouth is shut; the other riders are good from 2 m, not nearer, and do not shout; the land is seen only in gaps.
