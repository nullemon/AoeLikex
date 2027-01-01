# The fall of the great hall (end of shot 8)

The hall's own model breaks into its stones and falls by weight alone; 132 pictures, 60 a second, from second 5.3 of the shot. `shot8.js` lays `0000.webp` ... `0131.webp` exactly where the hall stood. Crack, hangings, shadow and brick dust are in the pictures.

```bash
python3 -m venv v && v/bin/pip install bpy numpy pillow scipy      # Blender as a module; no graphics card needed
apt-get install libbullet-dev
B=tools/blender; F=tools/film/gameplay2/fall8; W=/some/work/folder
v/bin/python $F/pieces.py $B $W                                     # 8000 pieces, a few seconds
g++ -O3 -march=native -o $W/fall $F/fall.cpp -I/usr/include/bullet -lBulletDynamics -lBulletCollision -lLinearMath
(cd $W && ./fall pieces.txt moves.bin 134)                          # the fall itself, 50 s; prints when the storey breaks
QUICK=1 v/bin/python $F/draw.py $B $W $W/quick 0-131/4              # small and rough, 1 s a picture: look at this first
v/bin/python $F/draw.py $B $W $W/full 0-131                         # 40 s a picture on one core; four at a time with 0-131/4, 1-131/4 ...
v/bin/python $F/finish.py . $W $W/full $F                           # only when all are drawn: they share one set of colours
```
What happens when (seconds after 5.3) stands in `fall.cpp`: `due` (when each part loses its hold), the storey tips from .20, the dome tears off at a tilt of .46, the storey strikes at about .97, the far walls follow from .93.
The model must be that of the game that is filmed (the trailer: commit ca4ebdc0), or the first picture does not match the standing hall.

**The film** `docs/trailers/gameplay2/parts/shot8new/shot8.mp4`: pictures 0 to 209 are those of the film before it (the riders never stand quite the same when the game is filmed twice), from the cut at 3.5 s on it is filmed anew. `heard/shot8.json` is joined at the same place. Its sha1 already stands in `heard/films.json`: `cut.py` must get this film as `shot8.mp4`.
