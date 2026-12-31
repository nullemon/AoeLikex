# Scene 4 (the commander on his elephant) and scene 5 (the charge)

## Before: once each, the processor does it, not the card
`HERO_TMP` is a folder of your own (about 1.5 GB). `SCENE2` = the folder `tools/film/drum/scene2/scripts` of the laptop's branch; if both branches lie together it is found by itself.
Python 3.13 with `bpy==5.3.1 numpy pillow scipy`. Seconds measured on four slow cores, partly while other things ran.

    cd tools/film/drum
    python <SCENE2>/horse_full.py .0019        # head of the horse, eyes, bridle: HERO_TMP/horse.blend     100 s   (MH_DATA and MH_SKIN as for scene 2)
    python scene45/horse5.py                   # the whole horse as one skin                                25 s
    python scene45/ride1.py                    # the young rider's clothes through the whole gallop        920 s
    python scene45/hero.py ride5               # skin, hair, turban, sewing                                 10 s
    python scene45/prep5.py                    # manes and tails of nine horses, three walking elephants   about 500 s
    python scene45/cmd1.py                     # the commander's coat through the fall of his arm          490 s
    python scene45/hero.py cmd4                #                                                            10 s
    python scene45/cmd1.py mah4                # the driver behind the ears                                325 s
    python scene45/hero.py mah4                #                                                            10 s
    python scene45/prep4.py                    # the standing elephant that lifts its trunk                115 s

## The pictures
    python scene5.py 396 539 1920 128 <folder>     120 of the film, 408..527, and 12 more before and after; file number = picture + 1000
    python scene4.py 324 419 1920 128 <folder>      72 of the film, 336..407, and 12 more before and after
Switches: a step as sixth word, `PART=x0,x1,y0,y1`, `HERO=0`, `ARMY=0`, `STRANDS=.3` (fewer hairs), `BLUR=0`, `EXPO`, `EYE=x,y,z:x,y,z` with `LENS` (scene 5: a close look, beside the horse), `HERO_GPU=0`.

Measured here (four cores, no card), one picture 1920 wide with 80 samples: scene 5 338 s to draw and 13 to 20 s to move, scene 4 243 s and 5 s; to build the scene 100 to 120 s and 50 s, once for each start.
Memory: Cycles says that it holds 3.2 GB (scene 5) and 1.7 GB (scene 4); on a card the search tree of the rays comes on top. Blender with scene 5 takes 12 GB of the main memory: close other programs. If it is too much: `FUR=150000 STRANDS=.6 GRASS=9000`.
**Not tested: any graphics card.** Draw one picture first and compare it with `docs/trailers/drum/stills/scene5.jpg` and `scene4.jpg` (pictures 459 and 402).

## How it is made
| file | part |
|---|---|
| `seat.py` | one clock for everything of scene 5: gallop, seat, hands, blade. One stride is half a second, so a hind hoof comes down on every stroke of the drum |
| `ride1.py`, `cmd1.py` | poses for every picture and the cloth simulated through all of them |
| `hero.py` | finishes the men with stage 2 of scene 2; in the scene every seam, belt, stitch and hair is carried by the simulated cloth, the body or the head bone; blinking |
| `horse5.py` | body of `opening_horse.py` and head of scene 2 melted in one distance field; hide, coat of hairs, mane and tail from the flying locks |
| `meadow.py` | the land: relief (level where hooves and feet of the near ones must meet it), turf, tufts with golden tips, rocks, bushes, groups of neem, khejri and date palms; `GRASS=n` tufts |
| `crowd.py` | riders, elephants with crew, spearmen of `opening_*.py` in our colours, without flags and dust; the faster walk of the elephants |

## Learned
- Key a bone picture by picture only with `make_compatible`: else Blender turns it the long way round between two pictures and the arm tears its sleeve (`seat.Keys`).
- Look at how much the forearm must twist (`PROBE=1 python ride1.py`) before a new movement of the arm: the palm has to turn with it.
- The figure must be finished in the very pose in which the clothes were kept (`hero.finish` sets the bones back).
- An elephant's hide drawn twice as fine costs 2 GB each; those of scene 5 stand 15 m away and go without.

## Sheets of the test clips
`docs/trailers/drum/sheets/scene5_440-463.jpg` (every picture, cut to the rider) and `scene4_376-406.jpg` (every second picture). They show the movement; both were drawn before the last changes (camera, tail, blade; in scene 4 also the new driver). The look is that of the stills.
`scene5_418-429_ground.jpg`: twelve pictures in a row with the new land and the final camera. With it a picture 1920 wide, 80 samples, took 371 s (scene 5) and 258 s (scene 4) here; Cycles holds 3.3 and 1.8 GB, Blender 12.6 GB with scene 5.
