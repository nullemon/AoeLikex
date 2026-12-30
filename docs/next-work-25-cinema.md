# Order 25 (30 December 2026): the trailer is a film of its own, made in Blender. This replaces order 22.

The owner refused the trailer with game scenes ("1/10") and said yes to this: **a trailer is its own little film, not game footage from above**, as great strategy games had one. No shouts, no words but the name. Ours must be unique.

**The new cut** is `tools/film/trailer_cut.py` (44.75 s): the stone elephant wakes | gate and city | night riders | riders out of the mist | the elephant's foot and the army | ride | flag | the arrow over both armies into the shield | black | conch, fort, name. The sound is the opening film's own, with the sounds of the four films below; nothing newly composed.

**The gameplay film and the features film stay as they are ordered** (game scenes belong there).

## For the laptop (thread "Next-work-15-laptop.md tasks" or a new one)
### A. Four finished films in full HD
They exist only small. Render them again at 1920x1080, 24 pictures a second, same camera, same light, same seed; every picture must match the small one, so that the cut and the sound stay right.
| Film | Now | Seconds needed |
|---|---|---|
| 1 the elephant's foot (`1_dusty`) | 960x540 | 1.25 to 5.75; **half as much dust before the foot lands**, the water must be clear |
| 2 the stone elephant | 1280x720 | 0 to 7 |
| 4 the arrow | 1280x720 | 0 to 5.125 |
| 5 riders out of the mist (the calm version) | 1280x720 | 0 to 6.25 |

The scripts are where these films were made (`tools/jobs/queue/OPENINGS.md` names the threads; `tools/blender/opening_*.py`, `tools/film/openings/`). If a script or its data is missing, say which, and do the others.

### B. Two new cinema scenes, first as small stills (three each), then wait for the owner's word
1. **The volley** (4 s). Evening, low sun, smoke against the light. Close along a row of matchlock men from the side, about 1590, gun rests before them. First row fires, a wall of white smoke; the second row steps through between them and fires. The smoke opens: of the row that came on, nobody stands. No blood, no faces of dying men.
2. **The wall** (4 s). A great stone rampart, seen from inside. One blow: dust springs from the joints. A second: a crack of light. The third: the stones come down, light and dust pour in, and out of the dust steps the war elephant, straight at us, shields and riders behind it. No fire on stone.

Same house rules as for the opening films: no shaking, nothing trembles, no holy signs, no oxen near war, faces not close and not photo-like.

Push to your branch: `docs/trailers/hd/` (each film under 60 MB) and `docs/trailers/stills/`. Keep at least 20 GB free on the laptop.

**The owner said yes to the cut on 30 December ("Yes, this is it"). Scenes, order and sound of `tools/film/trailer_cut.py` stay. Only sharper pictures come in; a new scene is added only after the owner has seen it.**

## Film 1 and film 5: here is what was missing (30 December, 22:45 UTC)
- **Film 1, the elephant's foot:** the scripts are now in `tools/film/openings/foot/`. In this order, inside the folder: `python3 move1.py` (the walk; writes bull.npz, flags.npz, elephant2_100.npz), `python3 water1.py` (the puddle; writes water.npz), then `film1.py pic 0-143` with `RES=1920x1080 SAMPLES=` as your laptop allows (`W=960` was the small one; `FAST`, `STEP` and `TEST` are read at the head of film1.py). `film1.py` is already the calmer version: less dust before the puddle, no trembling. `sound1.py` only made the sound; **not needed**, the trailer keeps the sound it has. Do not push the .npz files.
- The small films to compare with, picture by picture: `docs/trailers/small/1_dusty.mp4` and `docs/trailers/small/5_calm.mp4`. Same camera, same moments: the trailer is cut to them. Of film 1 the trailer uses only 1.25 to 5.75 s (pictures 30 to 138), of film 5 only 0 to 6.25 s: **draw no more than that** (a few pictures more on each side).
- If the walk of film 1 comes out different from the small film, say so and stop; then I send the .npz.
