# ground.py: living ground for every scene

    import ground
    G=ground.Ground(land, seed=3, path=road, stream=[(x,y),...])      land(x,y) = height of the bare land in metres; road(x,y) = 0..1 where columns tread
    z=G.height(x,y)                       put men, beasts and wheels on THIS, not on land()
    G.feet=scipy.spatial.cKDTree(places)  (x,y) of all who stand: grass there is trodden flat (for scenes with field.Host: H.spots)
    G.mesh(air,(x,y),a0,a1,near=70)       earth, fine near (x,y); angles 0 = towards -Y, positive = +X
    G.grass(air,t,eye,area)               area(x,y) True where things may grow; eye a FIXED point, never the moving camera, or the grass jumps
    G.reeds(air,t); G.stones(air,eye,area); G.trees(air,[(x,y,radius,number,{'neem':2,'palash':1},size)],avoid=f)
    G.strip(air,t,P,('tall','flower'))    tufts at given places (n,3): foot of a wall, edge of a rock
    ground.rays(air,sun,[(x,y,z,width,height)],t)      shafts of low sun
- `air` is `field.Air`; the haze is put on everything here by itself. Scenes with another haze: give an object with a `veil(materials)` that does nothing, and add your own.
- Trees: banyan, neem, mango, babul, palash (flowering), palmyra, date, scrub. Tufts: turf, mid, tall, gold, flower, flat (trodden), reed.
- `rings=((from,to,tufts per square metre,coarseness),...)`: for a camera at a man's height near the grass use e.g. `((0,25,7,0),(25,90,2.6,0),(90,210,.75,1),(210,620,.085,2))`.
- Wind `(-1,.35)` is that of the flag of scene 11: from +X to -X, in waves 17 m long. The grass bends in five phases of that wave; the same place always has the same phase, so nothing jumps.
- `lush` (0.62): how much of the land carries grass. `wide`, `deep`: the stream.
- Memory: all of it is instances. Scene 11 with 6,584 figures, 54,000 tufts, 6,700 stones and 640 trees and bushes: 2.4 GB in the renderer (its own number, on the processor; `STATS=1` prints it), 9.7 GB of ordinary memory for the whole program; it stops growing after three pictures.
- Not good enough for: a tree trunk or a single blade filling the picture (trunks have no bark relief).
