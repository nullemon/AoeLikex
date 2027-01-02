ready

# Scene 7 (0:29 to 0:30.833) and scene 10a (0:40 to 0:41.5), the drummer by day

Python with `bpy==5.3.1 numpy pillow scipy`, and `ffmpeg` on the path. Commands from the root of the repository, all with one and the same `HERO_TMP` (work folder).

    python tools/film/drum/figure7/ranks.py                                   once, for scene 7: six spearmen, ranks.blend (112 MB) in HERO_TMP
    python tools/film/drum/figure7/scene7.py   684  751 1920 128 <folder>     44 pictures of the film, 696..739, and 12 more before and after
    python tools/film/drum/figure7/scene10a_new.py 960 995 1920 128 <folder>  36 pictures of the film, 960..995 (the old scene10a.py is out)

- File number = picture + 1000 (picture 720 is 1720.png). A picture that exists is not drawn again: use an empty folder, above all for scene 7, which is an entirely new picture.
- Files: the whole folder `tools/film/drum/figure7`, `tools/film/drum/ground.py` (grass), and the whole folder `tools/film/men/scripts`. Nothing of the rider's folder is needed.
- Fast pictures, and in scene 7 the six after the blow (flying sand), are made of up to 12 moments and joined by `moments.py` with ffmpeg; they take as many times longer. The moments stay in `<folder>/moments` and may be deleted afterwards.
- Trial: `BLUR=1` draws one moment only, `PART=x0,x1,y0,y1` a part, `STRANDS=0` no hair. Scene 7 has more, see there.
- `figure7` is for these two scenes alone; other scenes load `figure`. Do not draw scene 1 from `figure7`: its `scene1.py` and `backdrop.py` only lend small functions.

## The army marches (walk.py), scenes 7 and 10a

    python tools/film/drum/figure7/walk.py        once, a quarter of a minute: walk.blend and walk.npz (160 MB) in HERO_TMP; then scene7.py and scene10a_new.py as before

- The owner wanted the soldiers behind the drum to move. They turn their backs to us now and march away (before, they stood facing us). Only `army` in scene7.py is changed: it calls `walk.army`; `ARMY=stand` draws the old standing army. Drum, sand, sticks, hands, camera, sun and grass are the same.
- `walk.py` builds the six men of ranks.py again with their bones and poses each at 24 moments of one true step loop (one second, two steps, 1.24 m): heel, sole, toes, hips, shoulders against the hips, free arm, the skirt pushed out by the legs. Between two moments the shape is mixed, so every picture and every moment of a blurred picture has its own pose.
- The pace comes from the standing foot (`STEP`), so nothing slides. Everyone has his own start moment, pace (0.90 to 1.15) and way (5 degrees at most); `paces` draws again until nobody comes nearer than 0.72 m to another in both scenes (the log says MARCH).
- `NEARER` (0.7 m): how much nearer they are in the middle of scene 7 than they stood. `AGAIN` (2.1 s of marching) and `CALM` (0.72): where scene 10a takes the march up, and how slow it is there.

Drawing with little memory, and 10a as it is in the film (five moments for every picture):

    python tools/film/drum/figure7/moment.py 10 tools/film/drum/figure7 978 1920 48 <folder>        again and again while it ends with 7; the picture is there when it ends with 0

(`7` instead of `10` for scene 7, with its own number of moments.) The army is the same on two computers when walk.npz gives these numbers (man: shape, mean of the absolute values):

    skin   0: 24x10576x3 0.4356; 1: 24x10544x3 0.4480; 2: 24x10415x3 0.4847; 3: 24x10662x3 0.4099; 4: 24x10550x3 0.4475; 5: 24x10544x3 0.4481
    coat   0: 24x2686x3 0.4743; 1: 24x2687x3 0.4915; 2: 24x2668x3 0.5373; 3: 24x2731x3 0.4440; 4: 24x2692x3 0.4920; 5: 24x2687x3 0.4913
    skirt  0: 24x14400x3 0.3134; 1: 24x14400x3 0.3269; 2: 24x14400x3 0.3592; 3: 24x14400x3 0.2900; 4: 24x14400x3 0.3284; 5: 24x14400x3 0.3269
    grip   0: 24x3 0.5794; 1: 24x3 0.5810; 2: 24x3 0.5854; 3: 24x3 0.5723; 4: 24x3 0.5768; 5: 24x3 0.5806

## Scene 7: the daylight sister of scene 1 B
The camera stands at the rim of the drum, at his left side, a hand above the skin. Low sun behind the army at the upper left: sand, grass, sticks and arm are lit from behind. Both sticks come in from the right; before the blow (704 to 717) they hang at the upper edge, then fall. Never his face. Both land on the beat (720), the right 4 ms before it, the left 4 ms after it.
- `camera`: the keys. Turned to the right after the blow, or a shorter lens, his nose comes into the upper right corner at 721 to 723.
- `swing._S[2]` and `left`: the lift, lower than in swing.py (that file is unchanged); the near stick hangs a little lower than the far one.
- **Changed after the first run on the card: pictures 715 to 730 only (the wrist at the blow).** Delete 1715.png to 1730.png and, if they are still there, `moments/1715` to `moments/1730` in the folder (or the old moments are used again), then give the same command. All others stay as they are.
- **Changed after that: pictures 731 to 751 (the wrists at rest); the film uses 731 to 739.** 715 to 730 stay. Delete 1731.png to 1739.png and, if they are there, `moments/1731` to `moments/1739`, then draw them again. `REST` in `arm`: from 731 he holds the sticks 5 cm higher and the hands a little inwards, elbows out; the wrists, 31 to 52 degrees before, are at 20 or less from 733 on.
- `arm`: from 716 to 729 the stick lies slanting across the palm (`grip7.npz`, made with grip.py and thumb_solve.py), the elbow is lower at the blow and the wrist bends 20 degrees at most from 714 to 728 (it was 44 at 720). The sticks' way is the same.
- `when`: when the shutter opens. At 720 it opens with both sticks in the skin, so they stand solid; while they fall it is shorter.
- `BEAR`, `HIGH`: where the sun stands (degrees). `SONNE` its strength, `SKY` the sky, `FILL` light on the hands, `GOLD` how much the flying sand glows, `MIST` metres of haze, `EXPO` brightness: all may be set before the command.
- `army`: the six men of `ranks.blend`, each in three dresses (`DRESS`) with a full turban (`wound`), at mixed distances from 7.6 to 32 m. They, `GRASS` and the wind count from `EYE` and `LOOK`, two fixed values near the camera. Change them when the camera is moved far, never let them follow it, or men and grass jump.
- `sand`: every grain keeps its own way through the whole scene.

## Scene 10a, made new: this one goes into the film

    python tools/film/drum/figure7/scene10a_new.py 960 995 1920 128 <folder>     36 pictures; ranks.py once before, as for scene 7

- Place, light, grass and army of scene 7 (`scene7.py`, unchanged), nearer to the skin, the camera sinks slowly. The blow falls at 957, just before the cut (`BLOW`). The sand lies from about 980, only single grains fall later; the sticks sink (`DOWN`) and rest with their heads on the rim from 983 (far) and 986 (near).
- See `docs/trailers/drum/stills/scene10a-new.jpg` (980, 48 samples) and `docs/trailers/drum/scene10a-new-test.mp4` (640 wide, 12 samples, one moment for each picture, a third of the hair: the real pictures 960 to 963 and 965 to 975 have true blur).
- `python tools/film/drum/figure7/scene10a_new.py check 960 995 5` gives numbers instead of pictures: what of him is in the picture, how the wrists bend, how high the sticks are over the skin. Run it after every change of camera or arms.
- **Do not turn the camera further to the right:** belly and cloth stand just outside the edge, and so does the left hand, whose wrist is bent much too far at rest (about 116 degrees). Only its stick is seen. The right wrist, which is seen, is at 3 degrees at rest and 34 at most.
- 960 to 967: gold grains fly before the far stick, as in scene 7.
- `HERO_GPU=metal` comes from `common.py`, as in scene 7; not tried here. `HERO_GPU=0` was used for still and clip. On 4 processor threads the still took 6 minutes, scene building included.

## Scene 10a, the old one: out, not to be drawn
He lays the right stick down with about two thirds of it on the drum, and it stays there; the left hand keeps hold of its stick. Tall grass behind him (`meadow.py`), trodden down where he stands.
- **Changed: short trodden grass now covers the bare earth (`SHORT` in scene10a.py, `trodden` in meadow.py): standing and lying tufts, straw, small stones, stirred by the same wind.** All pictures 948 to 1007 drawn before it must be drawn again, in an empty folder. Hands, sticks, drum and light are the same.
- **Changed after that: pictures 960 to 966 (the right wrist while he lowers the stick; it was bent 30 degrees at 960, now 18 at most).** The film uses 960 to 995; 967 on keeps its pose, so 968 and 969 join. Draw 960 to 968 with this version; 969 to 995 drawn with the grass (31c3b50d or later) stay as they are. `EARLY` in scene10a.py: between these times the stick goes from lying slanting across the palm into the grip for laying down.

## The folds of the cloth
`fabric.py` placed them by Python's `hash(name)`, another number at every start: they jumped where a run was broken off and begun again. Now `zlib.crc32`. Pictures drawn before this change do not match the folds of pictures drawn after it: let a run that is under way finish without a break, or draw the shot anew. The shape of the cloth is the same.
