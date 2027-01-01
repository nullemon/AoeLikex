10a ready, 7 wait

# Scene 7 (0:29 to 0:30.833) and scene 10a (0:40 to 0:41.5), the drummer by day

Python with `bpy==5.3.1 numpy pillow scipy`, and `ffmpeg` on the path. Commands from the root of the repository, all with one and the same `HERO_TMP` (work folder).

    python tools/film/drum/figure7/ranks.py                                   once, for scene 7: six spearmen, ranks.blend (112 MB) in HERO_TMP
    python tools/film/drum/figure7/scene7.py   684  751 1920 128 <folder>     44 pictures of the film, 696..739, and 12 more before and after
    python tools/film/drum/figure7/scene10a.py 948 1007 1920 128 <folder>     36 pictures of the film, 960..995, and 12 more before and after

- File number = picture + 1000 (picture 720 is 1720.png). A picture that exists is not drawn again: use an empty folder, above all for scene 7, which is an entirely new picture.
- Files: the whole folder `tools/film/drum/figure7`, `tools/film/drum/ground.py` (grass), and the whole folder `tools/film/men/scripts`. Nothing of the rider's folder is needed.
- Fast pictures, and in scene 7 the six after the blow (flying sand), are made of up to 12 moments and joined by `moments.py` with ffmpeg; they take as many times longer. The moments stay in `<folder>/moments` and may be deleted afterwards.
- Trial: `BLUR=1` draws one moment only, `PART=x0,x1,y0,y1` a part, `STRANDS=0` no hair. Scene 7 also `EXPO` (brightness), `SONNE` (sun), `FILL` (light on the hands).
- `figure7` is for these two scenes alone; other scenes load `figure`. Do not draw scene 1 from `figure7`: its `scene1.py` and `backdrop.py` only lend small functions.

## Scene 7: the daylight sister of scene 1 B
The camera lies at the rim of the drum, at his left side, a hand above the skin. Fists and sticks come in from the right, never his face. From 702 to 717 the hands are above the picture: drum, grass and the waiting army alone, then the blow. Both sticks land on the beat (720), the right 4 ms before it, the left 4 ms after it.
- `when`: when the shutter opens. At 720 it opens with both sticks in the skin, so they stand solid; while they fall it is shorter.
- The sticks leave their rest softly (`swing._S[2]` set in scene7.py; swing.py itself is unchanged).
- The soldiers wear fuller turbans than in `ranks.blend`, made in `army`: as dark shapes the low ones looked like caps.
- `camera`: the keys. Turned 3 degrees more to the right, or a shorter lens, his chin comes into the corner at 720 to 722.
- `army`, `GRASS` and the wind count from `EYE` and `LOOK`, two fixed values near the camera. Change them when the camera is moved far, never let them follow it, or men and grass jump.
- `sand`: every grain keeps its own way through the whole scene.

## Scene 10a
He lays the right stick down with about two thirds of it on the drum, and it stays there; the left hand keeps hold of its stick. Tall grass behind him (`meadow.py`), trodden down where he stands.

## The folds of the cloth
`fabric.py` placed them by Python's `hash(name)`, another number at every start: they jumped where a run was broken off and begun again. Now `zlib.crc32`. Pictures drawn before this change do not match the folds of pictures drawn after it: let a run that is under way finish without a break, or draw the shot anew. The shape of the cloth is the same.
