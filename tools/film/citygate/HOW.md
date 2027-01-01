# The flight through the gate, drawn anew

One command draws a part of it. Pictures 0 to 203 are needed (24 a second; from picture 174 on the film melts into the elephant).

    bash tools/film/citygate/run.sh 0 50 /some/folder        # first picture, last picture, where to put them

- **Python 3.13, `bpy` 5.3.1** (Blender 5.3.1 as a Python module), numpy 2.6.0, scipy 1.18.1, pillow 13.0.0. The script installs them into its own folder if they are missing. Every machine must use the same versions.
- **1920 x 1080, 32 samples, seed 7 for every picture.** Do not change them between machines.
- The pictures lie in `<folder>/gate/0000.png ...`. A picture that exists is left out, so the command can be stopped and started again. Any sharing out is allowed: nothing depends on the picture before.
- **Memory:** the scene swings between 10 and 13 GB (it does not grow). 16 GB are enough if nothing else big runs beside it; only one of these at a time. If the system stops it, the command begins again by itself at the first missing picture.
- **Graphics card:** `GPU=1 bash tools/film/citygate/run.sh 0 203 /some/folder`. Draw all pictures either on processors or on the card: the two differ a little in the grain.

## What is what
| file | |
|---|---|
| `gatecity.py` | the scene: light, camera, doors, town. Camera, doors, houses, stalls, pigeons and palace are as in the old film |
| `paving.py` | the plan of the street: every slab, joint, gutter, kerb and where it is green |
| `green.py` | street, grass, weeds, trees and soft beams in Blender |
| `heaven.py`, `heaven.exr` | the sky: clouds as volumes, drawn once as a wide picture. It is finished and kept here, nobody has to draw it again |
| `heaven_climb.exr` | the same sky for the climb (`heaven.py ... G`), blended in from picture 120 to 156 |
| `heaven_day.exr` | the better sky (`heaven.py ... J`), one for the whole flight; put into the finished pictures with `join/newsky.py` and masks (`SKYMASK=fast`) |
| `morning.py` | people, bullock and cows. NOT used: the owner wants no people in the gate shot (1 January 2027). `PEOPLE=1` would put them in |
| `opening_fort_flame.py` | the fire, taken from `tools/blender/opening_fort.py` |
| `gate6.py`, `houses6.py`, `things6.py`, `palace6.py`, `roofs6.py`, `farpalace.py` | gate, houses, goods, palace and roofs as on the branch `claude/laptop-reports` |

## Handing in
Draw in parts of 12 pictures and make each one into a small film: `bash tools/film/citygate/part.sh <first> <last> <folder>` writes `docs/film/intro-mend/parts/gate_0192-0203.mp4`. Commit and push only these parts.
The first machine draws from 0 upwards, the others from 203 downwards (192-203, 180-191, ...). Look at every part before pushing it.
