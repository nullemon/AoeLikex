# Scenes 9 and 10 of The Drum
Scene 9 (0:35.833 to 0:40): through the gap; the young rider first, spearmen beside him; shield against shield; the others give way, throw down their arms and run.
Scene 10 (from picture 996, after the drummer's hand): the young rider on the broken wall sets the flag; the wind takes it.

## Before (once on each machine; the processor does it, not the card)
Needed: Python 3.13 with `bpy==5.3.1 numpy pillow scipy`; `tools/film/men` (base, textures), `tools/film/drum/figure`, and `tools/film/drum/scene2/scripts` (on the branch claude/legends-handover-laptop; if it lies elsewhere: `SCENE2=<folder>`). Results go to HERO_TMP (about 2 GB).

    cd tools/film/drum
    python scene9.py cast            nine men, one after the other; or one by name: python scene9.py cast rider9
    python scene10.py flag
    python scene10.py cast
A man whose file `act_<name>.npz` is there is not made again by `scene9.py cast`: delete the file after changing his movement.

## The pictures (the card draws them)
    python scene9.py  848 971  1920 128 <folder>      film 860..959 and 12 more before and after
    python scene10.py 984 1055 1920 128 <folder>      film 996..1031 (or ..1043) and 12 more on both sides
File number = picture + 1000; a picture that is there is not drawn again. BLUR=0 without blur, PART=x0,x1,y0,y1 a part only.
Quick looks without cloth: `python scene9.py clay out.jpg [first last step]`, `python scene10.py clay out.jpg` (about a minute).

## How it works
- `base.py` finds the scripts of scene 2 and of the drummer and loads them.
- `move.py`: bones in numpy; a walk made from a path and its speed. A foot that stands on the ground does not move until it is lifted; hips, knees and arms follow. `truefist` is the drummer's true fist of the laptop (grip.py, grip.npz, 1de401e4), copied as `truefist.npz` and made as large as each man's own hand.
- `soldier.py`: a man with shield and spear or sword; when he lets go; how spear and shield fall (free fall, then tipping about the foot of the pole). The curved sword.
- `cast.py`: coat, skirt and trousers are cut and dressed as in scene 2, then real cloth through the whole scene. Belt, sash, strap, seams go with the cloth; turban, beard and eyes with the head; shoes bend at the ball of the foot. Result: `act_<name>.blend` and `.npz`.
- `actor.py` sets a man to any moment, with face (blink, brows, fear), eyes and true blur.
- `flag.py`: the flag has its own small solver (threads keep their length, air presses on every piece): Blender's wind did not lift it.
- `skirt.py`: the skirts have a solver of their own as well (Blender let them fly up and crumple when a man runs).
- `ruin.py`: stones, wall with gap, fallen blocks, earth. `people.py`: who wears what.
- `green.py`: grass (tall in patches, trodden where the men go), bushes, neem, babul and palms: a few plants, thousands of copies without memory. If `ground.py` of scene 11 is to be used everywhere, `plants()` in scene9.py and `thicket()` in scene10.py are the two places.
- Ours: red, ochre, white. The others: blue and grey. Ours go to the right.

## Look (after the lead's review)
Sky, low sun and grade are those of scenes 4 and 5 (`shoot.evening` uses `sky_like` and `thin_clouds` of tools/blender/opening_film.py); haze only far away. scene10.py also needs the men A1, A2, A3 of scene 9 (host and climbers): `python scene9.py cast A1 A2 A3` first.

## Measured on four processor cores, no card
- Clothes: rider9, E1, A1, E5 about 5 1/2 min each; A2, A3, E2, E3, E4 about 3 min each; rider10 about 4 min; flag 2 min. Together about 45 min.
- Scene 9: 1 min to build once, then 70 s a picture at 960 wide with 12 samples; 451 s at 1920 with 32 samples. Memory up to about 12 GB.
- Scene 10: 23 s to build, 35 s a picture at 960 with 12 samples; 349 s at 1920 with 48 samples.
- The time on the graphics card is not measured.
- Do not stop and continue `scene9.py cast` from another shell: the loop goes on to the next man.
