scene 11 ready for the card, without houses (the commit that wrote this line, or later). FIRST run host.py anew, as for scene 3

    python scene11.py 1020 1211 1920 128 <new folder>      in tools/film/drum; HERO_TMP with host.npz and rider11.blend; SCENE2 if scene2/scripts is not in the checkout

scene 3 ready for the card, without houses (the commit that wrote this line, or later). FIRST run host.py anew: the men of host.npz are new (soft coats, no boards on the back)

    python scene3.py 228 347 1920 128 <new folder>         HERO_TMP with host.npz, rider.blend and horse.blend; pictures drawn before show the old fort: draw all again

# fort.py: the great fort grown out of its hill
    import fort
    F=fort.Fort((x,y,z),yaw,scale,ground)      place, turn and size as in field.fort; ground = height of the plain there
    F.land(x,y)                                what hill and saddle add to the plain: put it into the bare land of the scene
    F.build(air,t)                             palace, cliffs, slope, fallen blocks, outer walls, road, gates, lake, groves
    F.ranges(air)                              three broken ranges of hills behind (scene 11; scene 3 keeps its own, the sun rises behind them)
    python fort_look.py out.png 1280 64        the fort alone, near (CAM=b: from the side)
- Palace and great walls are those of `greatfort.blend`: same place, size, outline. Their feet go 17 m deeper, because the edge of the rock now rises and falls under them.
- `ring()`: for each direction the rock's edge, the height of the cliff (4 to 38 m), its bays and spurs, how far the slope runs out. `hill()`: slope with gullies, ledges of the same layers, the road cut into it. `WAY`: the bends of the road. `OUTER`: the line of the outer wall; it crosses the road once, at the lowest gate.
- Keep grass and trees of `ground.py` 325 m away from the middle (at scale 1.15): the hill has its own.
- No houses at the foot (the owner's word) and no temples. `LAKE`: switched off (`lake=False`): from far it looked like a grey band. `TOWERS`, `under()`, `feet()`: stone courses on the towers and their foot on the rock. `GROVES`: old banyan, neem, mango, palms at the foot and at the bends of the road. `fort.birds()`: a few cranes on their way to the castle.
- Scene 11: the road of the plain (`way`) bends to the foot of the castle's road; `COLUMNS`: the far companies march to the castle, every man with his own steps.
- Measured (scene 11, 4 processor cores): 53 to 70 s a picture at 640 wide and 24 samples, 592 to 723 s at 1920 and 72 samples (before a minute of needless work was taken out of every picture); renderer alone 3.5 GB, whole program 11.9 GB of ordinary memory, steady over twelve pictures. If a machine has less, draw in shorter rows.
