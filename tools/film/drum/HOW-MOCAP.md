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
Runs of subjects 09 (run) and 16 (run/jog, the two fastest: 16_45, 16_46), strides made 13 percent longer and feet lifted higher (`+`), some with left and right exchanged (`m`). The list of every man stands in `RUN` in scene9r.py; they run at 4 to 6 metres a second, each with his own takes, pace and start.

## scene 9r: REMOVED FROM THE FILM by the owner (1 January 2027, 23:45 UTC). DO NOT DRAW
The owner's own words, to the worker directly, with pictures 880 and 905 of the new staging: "just remove this part", and then "the clashing one thats it". So this one scene (pictures 860 to 959, the two sides charging at each other) is out, and only this one; the rest of the film stays as it is. Nothing was released, nothing of it was drawn for the film, all work on it is stopped.
**For the main thread:** 100 pictures (4.17 seconds) fall out between picture 859 and picture 960. The cut and the sound must be closed there (`charge_roll.py` is the drum roll of exactly these pictures). The worker has not touched the cut, the sound or any other scene.
Nothing was deleted: scripts, key frames and stills stay in the repository, unused. Everything below describes the scene as it was.

| shot | pictures | what |
|---|---|---|
| A1 | 860..886 | ours come through the gap |
| B1 | 887..911 | the blue line comes |
| A2 | 912..935 | ours again, camera nearer and lower |
| B2 | 936..959 | the blue line again, nearer and lower; at 959 his eyes over the shield's rim, then hard cut |

There is no contact any more, so no shield blow in the sound.

### Draw it on any clean Linux machine (processor only)
Tested on 1 January 2027 from a fresh checkout: a picture came out the same in every point as on the machine where the scene was made. Needed: 4 cores, 16 GB memory, 8 GB disk, Python 3.13. One Blender at a time on a machine.

Once (about 3 minutes):

    git clone --depth 1 --filter=blob:none --no-checkout -b claude/wizardly-curie-rkbddg <address of this repository> game
    cd game && git sparse-checkout set tools/film tools/blender && git checkout
    git fetch --depth 1 origin f9ff63f6ace0e0095c584cd35a2819cc70083e39       (the scripts of scene 2; later commits change the cloth's pattern)
    git archive f9ff63f6ace0e0095c584cd35a2819cc70083e39 tools/film/drum/scene2/scripts | tar x
    python3.13 -m venv ../env && ../env/bin/pip install bpy==5.3.1 numpy==2.6.0 scipy==1.18.1 pillow==13.0.0
    cd tools/film/drum
    ../../../../env/bin/python wall/pack9r.py unpack cache9r ../../../../men        (the ten dressed men, 15 seconds, 1.5 GB)

Draw (first, last, width, samples, folder):

    export PYTHONHASHSEED=0 HERO_TMP=$(cd ../../../../men && pwd)/
    unset LIVE
    ../../../../env/bin/python scene9r.py 860 868 1920 32 ../../../../out

Any range and any single picture works. Pictures that are already in the folder are left out, so the same command goes on after a stop. Give one machine pictures of one shot: the building (half a minute to a minute) is done once for every shot and every 20 pictures. Nothing outside the checkout, `env`, `men` and `out` is read or written.

Most memory 9.4 GB. Minutes a picture at 1920 wide, 32 samples, 4 cores, reckoned from smaller pictures: 7 to 9 for A1 and A2, 4 to 5 for B1 and B2.

Samples: in a piece with two faces (an earlier picture) 32 samples differ from 128 by 1.6 of 255 on average, 48 by 1.4; side by side they look alike. So 32, the same on every machine.

### Changing something
    LIVE=1 python scene9r.py report | near | grey <folder> [first last step]      (needs the recordings; fetched by themselves)
    python scene9r.py bake            then   LIVE=1 python scene9r.py cast [name ...]   (own HERO_TMP; 4 to 8 minutes a man)
    python wall/pack9r.py pack <HERO_TMP> cache9r
The rider's beard and slimmer coat and the leader's pattern stand in `who()`, the woven blue coats in `weave()`, last touches on two faces in `reshape()` (all in scene9r.py; the last two need no new clothes).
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
