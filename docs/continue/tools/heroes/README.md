# The heroes' new pictures: how they are made
`jobs.txt`: one line for each hero and direction: `unit:direction picture-numbers [figures-1]`, best known first. The numbers are already chosen so that a sheet grows by about one third at most.

- One job, from the repository's folder: `python3 tools/blender/moment_pics.py <out> <unit>:<dir> <numbers>` (one core, about 1 GB of memory, 2 to 6 minutes).
- When all eight directions are there: `python3 tools/blender/moment_pics.py <out> pack <unit>` writes the sheet and `manifest.json`. **Never two packs at the same time.**
- `same.py <unit>`: compares the old pictures with a worktree of commit `9e783a92` (`before`); it has to say `changed old pictures 0`.
- `q.py <tool folder> <out> <jobs> <parallel>` runs the list, `autopack.py <jobs> <repository> <log>` packs, compares, commits and pushes. `look.py <repository> <unit> <directions> <movements> <picture>` shows pictures. The paths at their heads (`S`, `R`), the branch and the commit line have to be changed for another machine.

**The eleven riders marked `figures-1`** (sidhoji, bahirji, ranmastkhan, husainmirza, shahbazkhan, jalaluddin, ikhtiyar, ramya, shadikhan, azizkoka, dewaircommander): their models are only in the branch `claude/figures-1`. Make a second folder with `tools/blender` of that branch, copy into it `moves_horse.py`, `moves_elephant.py`, `moves_line.py`, `moment_pics.py` of this branch, link `assets` to the repository, and let `heroic(kind)` in that `moment_pics.py` return True for the eleven. Render and pack them from there. Made in this way their old pictures come out the same to the pixel.

Already finished (not in the list): pratap, shivajirides, mansingh. Riders with bows (prithviraj, babur, bangash, dilerkhan, muhammadshah) have only `wind`.
