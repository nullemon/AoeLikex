# ready: scene 10 (to picture 1031), second making: `scene10b.py`

Kept from `scene10.py` (not changed, it is the library): the rider, his pose, the climb, the man with the shield, the near broken stones, the camera.
New: the flag of the game's intro (below); from scene 11 the long wall of single rough stones with worn pointed teeth and round towers, mountains, mist without a line, leafy trees, the army in white, red and saffron walking on. The great fort is not in it: this camera looks out over the plain, and the fort of scene 11 stands behind it.

    export HERO_TMP=<work folder> PYTHONHASHSEED=0       (HERO_GPU=0: processor only; SCENE2 as in HOW-3-11.md)
    python scene10b.py cast                              once, about 5 minutes here; NOT scene10.py cast: an act_rider10 from it has the old head movement
    python scene9.py cast A2 A3                          once, about 9 minutes here
    cp <work folder of scene 11>/host.npz $HERO_TMP/     or: python host.py, as in HOW-3-11.md
    python scene10b.py 996 1031 1920 72 <out>            first, last, width, samples, folder, step

Mac: `HERO_GPU=metal`. Draw every picture with its own start (first = last): in a long run the camera's keys of earlier pictures move the frame by up to half a pixel, and memory grows.
His head (`nod`, `gaze` in scene10b.py): up to the flag in 1004 to 1018, to the field in 1019 to 1029, by angle. His clothes have no sweat marks (`wear.DRY`): under the raised arm the mark's edge was a round grey patch.

File number = picture + 1000; what exists is not drawn again. `PART=x0,x1,y0,y1` (0 to 1, y from below) draws only that part.
Still: `docs/trailers/drum/stills/scene10b-sunflag.jpg` (1031, accepted). Clip across the cut: `docs/trailers/drum/scene10b-11-test.mp4` (every 2nd picture 996 to 1070, 640 wide, 24 samples, so it is grainy).

# The flag: `sunflag.py`, for scene 10b and scene 11

The flag of the intro (`tools/blender/opening_film.py`, its own painter, stuff, pole lacquer, knob and cords; that folder must be in the checkout). Everything it needs is baked and lies beside the scripts: nothing is calculated anew for drawing.

    sunflag.npz                      cloth and two cords, pictures 990 to 1201, ONE run for both scenes, in the frame of the pole's top
    sunflag.png, sunflag_a.png       the painted cloth and its holes
    python sunflag.py bake | paint | check       only if something is to be changed (about 2 minutes)

`check` counts for every picture 994 to 1200: cloth through itself 0, cord through the cloth 0, cloth nearer to the pole than its surface 0. Nearest to the man in 996 to 1031: cloth 0.41 m, cord 1.1 m; in scene 11 the flag hangs more than 4 m above him and the stones.
The wind comes up while he sets the pole; from 1032 on the same cloth goes on. Pole with knob is as high as before; the flag begins a little lower, because the intro's knob is taller.
In scene 11 the sun stands behind the cloth: there it has lighter colours, and a soft light from the eye's side falls on the flag alone (`flaglight` in `scene11.flag`; it does not touch land, wall or men), so that it looks the same on both sides of the cut and does not flare up when it turns to the sun.

# ready: scene 11 is to be drawn again as WHOLE pictures, 1032 to 1199, no parts

Shadow and light of the cloth fall on the pole and the land. Only the flag is new; seed, camera, light, name, fort and host are untouched.

    python scene11.py 1032 1199 1920 <samples as before> <NEW empty folder>

An earlier note here named a part (`PART`, 1157 to 1179): that is void, and `flag11.npz` is gone.
