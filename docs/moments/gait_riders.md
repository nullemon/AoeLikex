# True trot and gallop for the 70 riders: where it stands and how to go on

The owner asked for all 70 ("Redraw all 70"). Paused on 1 January 2027 so that the trailer can have the machine.

**Done and pushed (44):** scout, pratap, prithviraj, pulakeshin, ashoka, samudragupta, akbar, krishnadevaraya, shivajirides, prataprao, bajirao, amarsingh, alexander, sanga, chandragupta, hammira, jhala, netaji, hambirrao, muizz, babur, akbarboy, anandrao, asafkhan, aliquli, bahlolkhan, bairamkhan, bangash, bazbahadur, bhoj, bhamashah, birnarayan, daudkhan, dilerkhan, duda, fazlkhan, hakimkhan, ikhlaskhan, jagannath, kartalabkhan, kelhana, kirtipala, mahmudbahmani, malharrao.

**To do (26), in this order:**
1. mangalesha medini muhammadshah mirhasankhan mujahidbeg nagarjuna nagasena
2. nusratkhan raibagan ramshah ranojishinde shivsingh seleucus udal suhail skanda yusufadil
3. ugrasena ulughkhan virama mahmudkhalji sangascars hasankhan ibrahimlodi ajja rustamzaman

A rider is done when `assets/sprites/<kind>_gait.png` is there. Until then he keeps his old walk; nothing is half in the game.

## How to go on
1. Python with Blender, once per machine: `python3.13 -m venv V; V/bin/pip install bpy==5.3.1 numpy pillow scipy`
2. Draw (about 9 minutes a rider on 4 cores, in the background; if it is broken off, start it again, finished sides are kept):
   `PY=$PWD/V/bin/python bash tools/blender/gait_riders.sh draw W mangalesha medini ...`
3. Join and check one group: `PY=$PWD/V/bin/python bash tools/blender/gait_riders.sh land W mangalesha medini ...`
   It must say "old pictures all the same", a slip under 5 % for every rider, and 0 for the four tests. Look at `W/land.png` and one `W/land_<kind>.png`: legs, clothes and weapon as in the first two columns (the old pictures), no flag.
4. Commit `assets/sprites/manifest.json` and the new `*_gait.png`, pull with rebase, push. Keep V and W outside the repository.

## Good to know
- The pictures are made by `tools/blender/gaits_mounted.py`; its head explains the jobs. About 1.1 MB a rider; all `_gait` sheets together will be about 145 MB.
- The gun camels, chariots, carts, the hunter, the trader, the stone thrower and 22 riders without models keep their old walk. The owner knows.
