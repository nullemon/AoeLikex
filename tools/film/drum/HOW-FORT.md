# fort.py: the great fort grown out of its hill
    import fort
    F=fort.Fort((x,y,z),yaw,scale,ground)      place, turn and size as in field.fort; ground = height of the plain there
    F.land(x,y)                                what hill and saddle add to the plain: put it into the bare land of the scene
    F.build(air,t)                             palace, cliffs, slope, fallen blocks, outer walls, road, gates, town, tank, green
    F.ranges(air)                              three broken ranges of hills behind (scene 11; scene 3 keeps its own, the sun rises behind them)
    python fort_look.py out.png 1280 64        the fort alone, near (CAM=b: from the side)
- Palace and great walls are those of `greatfort.blend`: same place, size, outline. Their feet go 17 m deeper, because the edge of the rock now rises and falls under them.
- `ring()`: for each direction the rock's edge, the height of the cliff (4 to 38 m), its bays and spurs, how far the slope runs out. `hill()`: slope with gullies, ledges of the same layers, the road cut into it. `WAY`: the bends of the road. `OUTER`: the line of the outer wall; it crosses the road once, at the lowest gate.
- Keep grass and trees of `ground.py` 325 m away from the middle (at scale 1.15): the hill has its own.
- No temples: palace, houses with flat or tiled roofs, a stepped tank.
