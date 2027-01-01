# Recorded human movement on our own men

First used in scene 9 (`scene9m.py`). The machine is `wall/mocap.py`; no Blender is needed for the movement itself, only for looking at it.

## Source and terms
**CMU Graphics Lab Motion Capture Database**, mocap.cs.cmu.edu, turned into BVH files by Bruce Hahne (cgspeed, release of 2010).
Mirror used: `https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/<subject, 3 figures>/<take>.bvh`; list of all takes: `cmu-mocap-index-text.txt` there.

The terms, as written in `READMEFIRST.txt` of that mirror (read on 1 January 2027):
> "CMU places no restrictions on the use of the original dataset, and I (Bruce) place no additional restrictions on the use of this particular BVH conversion."
> "Use this data! This data is free for use in research and commercial projects worldwide."

They would like this line in the acknowledgements; put it in the film's or the game's credits:
> The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

CMU's own page could not be read from here (only the mirror), and by the lead's note the data itself may not be sold. So **no recorded file is in this repository**: only the scripts, this list, and the key frames of our own figures (`scene9m_men.npz`).

## Takes used in scene 9
| take | what CMU calls it | for |
|---|---|---|
| 02_08 | swordplay | the other's cut, and the young rider's whole drive, unbroken |
| 76_04, 76_03 (mirrored) | defensive guard pose; avoid attacker | men behind their shields |
| 76_11 | quick large steps backwards | the man driven back; E2 and E3 giving way |
| 76_02 | walk backwards, feign attacks | waiting, never quite still |
| 77_03 | ready stance | waiting |
| 77_14 | careful creeping | our spearmen pressing forward |
| 77_10 | careful run | the turn on the spot before running away |
| 143_03 | start to run | the first steps of the flight |
| 09_01, 35_17, 35_22 | run; run/jog | running through the gap, running away |
| 16_57, 16_08 | run/jog, sudden stop | braking into the shields |

## Takes used in scene 9r
All are runs (subjects 09, 16 and 35: run, run/jog). Each man runs an unbroken chain, joined where two poses are most alike, and starts at another moment and speed.
| man | takes | speed |
|---|---|---|
| young rider | 16_45, 16_46, 09_01, 09_04, 16_45, 09_05 | 1.10 |
| A1 | 09_11, 35_21, 09_09, 35_24, 09_06, 09_02 | 1.16 |
| A2 | 35_20, 09_05, 35_26, 09_08, 35_19, 09_03 | 1.14 |
| A3 | 09_03, 35_24, 09_07, 35_21, 09_02, 35_18 | 1.20 |
| E1, blue leader | 16_46, 09_06, 16_45, 09_09 | 1.08 |
| E2 | 35_26, 09_02, 35_23, 09_11, 35_24 | 1.17 |
| E3 | 09_08, 35_19, 09_04, 35_22, 09_01 | 1.15 |
| E4 | 35_18, 09_03, 35_21, 09_05, 09_07 | 1.19 |
| E5 | 09_04, 09_11, 35_20, 09_06, 35_25 | 1.14 |

## scene 9r: WAIT, do not draw now (faces, coats and camera of shot C are being changed; the rider gets a beard, so shot A must wait too)
The commands below are right, but `cache9r` does not belong to the present script until this line is gone. Commit 71b13388 is the last state in which both fit together.
"They just run to each other." Pictures 860..959, 24 a second: shot A 860..893, B 894..923, C 924..959. File number = picture + 1000.

**The two shields meet at picture 957 (1957.png); strongest picture 958.** 957, 958, 959 are the blow, then cut. Shot C runs at six tenths of the real speed until 957 and at full speed from there on (at real speed the lines would have to start more than 11 m apart); every step still fits the ground.

### Draw it on any clean Linux machine (processor only)
Tested on 1 January 2027 from a fresh checkout: picture 915 came out the same in every point as on the machine where the scene was made. Needed: 4 cores, 16 GB memory, 8 GB disk, Python 3.13. One Blender at a time on a machine.

Once (about 3 minutes):

    git clone --depth 1 --filter=blob:none --no-checkout -b claude/wizardly-curie-rkbddg <address of this repository> game
    cd game && git sparse-checkout set tools/film tools/blender && git checkout
    git fetch --depth 1 origin f9ff63f6ace0e0095c584cd35a2819cc70083e39       (the scripts of scene 2; later commits change the cloth's pattern)
    git archive f9ff63f6ace0e0095c584cd35a2819cc70083e39 tools/film/drum/scene2/scripts | tar x
    python3.13 -m venv ../env && ../env/bin/pip install bpy==5.3.1 numpy==2.6.0 scipy==1.18.1 pillow==13.0.0
    cd tools/film/drum
    ../../../../env/bin/python wall/pack9r.py unpack cache9r ../../../../men        (the nine dressed men, 15 seconds, 1.5 GB)

Draw (first, last, width, samples, folder):

    export PYTHONHASHSEED=0 HERO_TMP=$(cd ../../../../men && pwd)/
    unset LIVE
    ../../../../env/bin/python scene9r.py 924 932 1920 48 ../../../../out

Any range and any single picture works. Pictures that are already in the folder are left out, so the same command goes on after a stop. Give one machine pictures of one shot: the building (half a minute to a minute) is done once for every shot and every 20 pictures. Nothing outside the checkout, `env`, `men` and `out` is read or written.

| shot | most memory | minutes a picture, 1920 wide, 48 samples, 4 cores |
|---|---|---|
| A | 8.8 GB | 13 (885, measured while something else was running) |
| B | 9.3 GB | about 7 (reckoned from 960 wide: 1.7) |
| C | 10.4 GB | about 11 (reckoned from 960 wide: 2.7) |

Samples: in 958, in the piece with the two faces, 48 samples differ from 128 by 1.4 of 255 on average, 32 by 1.6; side by side 32 and 48 look alike. 48 is the setting; 32 would do if time is short.

### Measured
- Free way between the two shields (their real shape): 1.37 m at 950, 18 cm at 956, 1.6 mm from 957 to 959; they never go through each other.
- Nearest weapon to a man of the other side, 950 to 959: 2.06 m at 950, 0.62 m at 959 (the leaders' own raised blades).
- Standing feet move 1.2 mm at most between two pictures.

### Changing something
    LIVE=1 python scene9r.py report | near | grey <folder> [first last step]      (needs the recordings; fetched by themselves)
    python scene9r.py bake            then   LIVE=1 python scene9r.py cast [name ...]   (own HERO_TMP; 4 to 8 minutes a man)
    python wall/pack9r.py pack <HERO_TMP> cache9r
New here: `wall/seat.py` (trousers up to the hip: before, they were two tubes that ended 13 cm below it), `wall/teethlight.py` (upper teeth; a soft lamp that lights only heads; `FILL=0` switches it off), `front` in `wall/skirt.py` (the coat's front cannot slip past a runner's knee).

## scene 9m: REPLACED by scene 9r (the owner wants no fight, 1 January 2027); kept, nothing deleted. Its key frames are one step older than its script: bake before any use
Clothes need their OWN empty folder (the files have the same names as those of scene 9). No recording is needed. PowerShell, one after the other, one Blender at a time:

    cd tools/film/drum
    $env:PYTHONHASHSEED=0
    $env:HERO_TMP="<empty folder with 4 GB free>"
    Remove-Item Env:LIVE -ErrorAction SilentlyContinue
    python scene9m.py cast                                  (older act_* files of 9m must not lie there)
    python scene9m.py 905 905 1920 128 <folder>             compare with stills/scene9m-905.jpg
    python scene9m.py 848 971 1920 128 <folder>             film 860..959, 12 more before and after; file number = picture + 1000

The pictures are drawn in portions of 16, each in a fresh process (`PORTION=8` for less memory); the same command goes on where it stopped.

**Measured here (four processor cores, no card):** at 1920 wide with 128 samples picture 905 took 1879 s, picture 945 1747 s; most memory 13.4 GB. Clothes: about 41 minutes one man after the other. Building the scene a good minute for every portion. At 640 wide with 12 samples 37 s. **The card is not measured.**

Needed besides the files of scene 9: `scene9m.py`, `scene9m_men.npz`, `wall/mocap.py`, `wall/dress9.py` (ground, grass, algae, vines, trees), `wall/stone8.py` and `wall/broken8.py` (stones and broken blocks of scene 8, f06b60ac).

Seen: stills `scene9m-905.jpg`, `scene9m-945.jpg` in full size; `sheets/scene9m_strip.jpg`, every tenth picture, the final state; `scene9-mocap-test.mp4` (every second picture) was drawn BEFORE the torn wall, the sharp blocks and the brighter blade. The pictures between were not drawn in the final state.

Faults still seen: in 905 the fast blade is a pale see-through fan (true blur of half a picture's time; in movement it reads as the stroke, as a still it looks like glass); for about four pictures (892 to 896) two shields hide much of the cut he catches; the young rider looks calm for such a fight.

## How a man is described
    Fighter(name, parts, way, face, look, shield=…, turn=…, hand=…, wood=…, …)
- `parts`: `(film second, take, second in the take, speed, mirrored, seconds of mixing)`, one after the other. Speed 0.9 to 1.3 looks right; for a run made longer use `run()` in scene9m.py (the same take again, one pair of steps earlier).
- `way`, `face`: where he is at some moments and where he looks. The recording is only *led* there. Few keys; `report` prints how fast he is led (over 3 m/s for longer than a moment looks pushed). A third number in `face` keeps the recorded turn of the hips against the opponent (sword play lives from it: 80 degrees).
- `shield`, `hand`: places seen from the breast, so they go with every turn and bend. `free`: how much of the recorded arm is added. `wood`: where a spear (or a sword outside true sword play) points. `tip`: degrees the blade is laid forward.
- `tilt`, `lower`: a little more bending or sinking, for a stumble.
- `Blow(me, foe, second)`: the blade is led to the other's shield, rests on it and never goes through it. `kick`: what the blow does to the shield arm.

What the machine does by itself: bone lengths of each of our men; hips, trunk and arms mixed one after the other (0, .05, .11 s); every standing foot gets one place, and a foot that would slide farther than 20 cm takes one step instead; the sole never goes into the ground; the shield opens when the sword hand crosses; the shield stays within the arm's reach; hands closed by the drummer's true fist (`move.truefist`).

## In which order
    export PYTHONHASHSEED=0
    LIVE=1 python scene9m.py report   half a minute of numbers: sliding feet, hands beside the grip, blades near a man, men too close
    LIVE=1 python scene9m.py clay a.jpg 852 967 5          grey men, half a minute; do this until it is right
    python scene9m.py bake            writes scene9m_men.npz; from now on no recording is needed
    python scene9m.py cast            the clothes; then the pictures
`LIVE=1` = work from the recordings instead of the baked file. The takes are fetched by themselves into `HERO_TMP/cmu` (or `CMU=<folder>`).

Aim for: feet under 10 mm between two pictures, hands under 1 mm, blades over .10 m from a body.

## Traps
- Look at the take as a stick figure first. Names in the list say little ("swordplay" 02_07 is two-handed).
- Fast runs (143_01, 141_01) are too short to find the standing feet: use 09_01, 35_17, 16_35.
- The collection has nobody with a shield, a musket or on a horse. Shield and gun come from our keys, the body from the recording.
- Fingers are not recorded. Wrists are; outside true sword play they say nothing about our weapon, so `wood` rules there.

## The other scenes: who would gain most
1. **6a and 6b, the gunmen: most.** They are near, they stand in a row, and a row in step is what one notices first. Nothing in the collection is a musket drill, so hands and gun stay as they are (`pose.aim`); hips, trunk, knees and head come from recordings: standing and shifting weight (77_02, 77_03), the second row stepping forward (slow walks of subjects 07, 08, 35), each man another take and another second. The kick of the shot stays ours.
2. **11, the walkers:** ordinary walks are the best part of the collection (subjects 07, 08, 16, 35; 16_15 and 16_16). Needs `host.py` to take a pose per man and second; far figures, so eight to twelve walks made into loops are enough, each man with his own beginning and speed.
3. **8, the men at the wall:** small and short. Throwing themselves aside: 77_09 (duck), 76_11 (big steps back), 77_10 (turn and run).
Scene 9 itself: the spearmen at the back gain least; they are hardly seen.
The young rider on the horse (4, 5) gains nothing: nobody in the collection rides.

Of this list only scene 9 has been tried. The rest is a judgement from the scripts and the list of takes, not a test.
