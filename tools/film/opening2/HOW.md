# The new cut of the opening film
**Turned down by the owner on 1 January 2027, after the first version: the present opening film is better and stays. Only the view of the great fort from afar (`shot3.py`) was liked. Do not put this cut into the game.** The redraw of the commander and the charge was stopped.

Made beside the present one; `assets/film` and the game are not touched.
| file | what |
|---|---|
| `shot1.py` | the skin of the one great drum, one stroke, dust |
| `shot3.py` | the great fort in the morning behind the opening gate |
| `act.py`, `shot5.py` | the commander's gesture, the elephant's call |
| `shot6.py` | the charge, from before the young rider |
| `score.py`, `cut.py` | the sound; the join with the kept parts of the present film |

## Before, once (processor only)
`HERO_TMP`: a work folder. `export PYTHONHASHSEED=0` always: cloth folds follow hash(name). `tools/film/drum/figure` must be the newest of the laptop's branch.
- shot 6: the jobs of `tools/film/drum/scene45/HOW.md` for scene 5.
- shot 5, into a folder of its own: `python act.py bull`, `act.py cmd4`, `act.py finish cmd4`, `act.py mah4`, `act.py finish mah4` (270, 890, 12, 330, 11 s).

## The pictures
    python shot1.py  12  83 1920 48 st1        HERO_TMP of any kind
    python shot3.py   0  83 1920 40 st3        same
    python shot5.py 336 407 1920 44 st5        HERO_TMP = folder of act.py
    python shot6.py 408 527 1920 40 st6        HERO_TMP = folder of scene 5; takes 13 GB of memory: nothing beside it
    python cut.py out.mp4 folder_with_st1_st3_st5_st6 1920
Four processor cores, 1920 wide, one picture: shot 1 about 300 s (30 samples; up to six moments where the stick is fast), shot 3 310 s (32), shot 5 190 s (44), shot 6 230 s (36). No card was tried.
A missing picture is replaced by its nearest neighbour, so `cut.py` can be run at any time.

Draw shot 5 and shot 6 each in ONE run from first to last picture: the trees are planted a little differently at every start, a shot that is interrupted and goes on jumps at that place (seen between pictures 358 and 359). On several machines or in parts only if the trees are made equal first. Shots 1 and 3 may be interrupted.
Measured at 1280 wide, 14 to 16 samples, four cores: shot 1 about 60 s, shot 3 80 s, shot 5 65 s, shot 6 80 s a picture.
