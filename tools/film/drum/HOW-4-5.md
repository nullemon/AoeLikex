scene 4: wait (clip is being drawn)

    python scene4b.py 324 419 1920 128 <new folder>      in tools/film/drum; HERO_TMP = folder W4; film 336..407

scene 5: wait (still and clip are being drawn)

    python scene5b.py 396 539 1920 128 <new folder>      in tools/film/drum; HERO_TMP = folder W5; film 408..527

File number = picture + 1000; a picture that exists is not drawn again; a sixth word is the step. `scene4.py` and `scene5.py` are the library below and belong to the opening film as well: draw with the files that end in b.

# Once before, processor only
`export PYTHONHASHSEED=0 SCENE2=<scene2/scripts> HERO_GPU=0`. Two folders of their own, because both keep files of the same name. Seconds on four slow cores, partly with other work beside.

    HERO_TMP=W4                                                     HERO_TMP=W5
    cd ../opening2; python act.py bull              258 s           python horse_full.py .0019      (scene 2) or copy horse.blend and horse_0.0019.npz
    python act.py cmd4; python act.py finish cmd4   670 s           cd scene45; python horse5.py                            29 s
    cd ../drum/scene45; python driver2.py           311 s           WIND=6.5 python ride2.py; python ride2.py finish       962 s
    python driver2.py finish                         10 s           python prep5.py                                        266 s
    python thin.py cmd4 mah4                         20 s           python thin.py ride5                                    10 s
    copy host.npz (host.py of today) into W4

# Memory: read this first
Drawing takes about 14 GB of ordinary memory for scene 4 and more than 14 GB for scene 5 (here with 10 GB of swap space on the disk). Nothing else may run beside it. The renderer itself says 4.3 GB (scene 4) and 6.3 GB (scene 5). If the card has less: `FUR=60000 STRANDS=.35 GRASS=9000` for scene 5. No card was tried.

# What is where
- `scene45/land45.py`: the land of scenes 3 and 11 (`ground.py`, `fort.py`, `field.Air`) for scenes that look the other way and keep their scene from picture to picture. `banks()`: mist; the veil of the air must never lie on it twice, or the sheets show an edge. `Far`: the castle with a third of the points of its hill. `Ranks`: waiting beasts of `host.npz`. `tame()`: finer creases in the elephant's hide.
- `scene45/truefist.py/.npz`: a hand that closes round a shaft, thumb across the fingers. `ride2.py`: the sword arm with a straight wrist, blade upright; `driver2.py`: the driver's hand on the goad. `thin.py`: skin under the clothes is dropped.
- Scene 4: gesture and trumpet call of `opening2/act.py` (stroke at 16.0 s). `CX CY CT`: place and turn of the castle. Scene 5: `ears()` shorter ears, apart; `low()` in it keeps the saddle's horn under his coat.

# Weak
- Scene 4: the commander's eyes are narrow and dark under the turban; waiting foot soldiers only sway. The castle is in the shade, a flat shape in the haze.
- Scene 5: the castle is mostly hidden behind the riders at the left. The other riders and runners are those of the older film: good from 4 m, not nearer. Grass near the eye is only streaks (the speed).
