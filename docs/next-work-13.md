# Part 13 for the second account: the war elephant, the horse charge, the great machines

The owner saw a test of one cannon shot (`docs/moments/cannon-test.mp4`: today, then the test, then the test slowly) and said on 30 December: *"It's amazing, I think we should do this for all."* His two rules for every big moment:

1. **"Big moments should leave a mark in three places: the subject, the light, and the ground. First decide what this event leaves on the subject, the light, and the ground. Then build it."**
2. **"All animation must have 3 moments: anticipation, execution, recovery. All 3 steps must have a recognizable key pose."**

## Who does what
| | Main account (`claude/wizardly-curie-rkbddg`) | **You (`claude/vigilant-bell-0fwbxz`)** |
|---|---|---|
| Moments | cannon, walls and gates, falling buildings, light of a shot | **A war elephant, B horse charge, C stone throwers and wall breakers** |
| Files | `js/render.js`, `js/fx.js`, `js/fortworks.js`, new `js/marks.js`; in `js/bits.js`: `fired`, `ball`, `crumble`, `strike`; `walls.py`, `hurt.py`, `fallen.py`, `gunpowder.py`, `moves_gun.py` | new **`js/charge.js`** with everything of yours; in `js/bits.js` only `charge`, `stamp` and one line that calls you; `js/tallgrass.js`; `moves_elephant.py`, `moves_horse.py`, the machines' own scripts |

If you need a line in a file of the other side, make it one line and name it in your report. Never touch `index.html`, `css/`, sounds, voices, faces, symbols, trees, rain, the start screen.

## Begin
`git fetch origin claude/wizardly-curie-rkbddg`, merge it into your own branch (your part 10 is already in it: where the two disagree, take the main account's side), and push only to your own branch. Never a bare `git fetch`, no force-push, no pull request. Read `HANDOFF.md` ("The owner's rules"), `docs/movements.md` (the engine contract: a blow lands 0.32 s after it starts; do not change it) and `tools/BUILDERS.md`.

How the test was made: `tools/blender/moments/scene.py` (the Blender scene, with the lights, the flat grass, cracks and stones), `smoke.py` (smoke and dust over it), `today.js` with `tools/film/teaser2/rec2.cjs` (records the real game).

Commands: `python3 tools/blender/moments/scene.py /tmp/m cannon 43 44 1` (one picture, about a minute and a half), `python3 tools/blender/moments/smoke.py /tmp/m /tmp/m2 43`; recording: `AOI=$PWD NODE_PATH=$(npm root -g) node tools/film/teaser2/rec2.cjs /tmp/m3 tools/blender/moments/today.js cannon:0.6:6.6`.

## What to build, in this order. Finish and push one before you begin the next
**A. The war elephant** (`elephant`, `warelephant`; `naiki` and the others on that sheet follow). There are already good blows of 15 steps: look at them first and keep what is good.
- *Anticipation:* on the last steps before the enemy it raises head and trunk and spreads its ears. Only a picture: speed, reach and strength stay as they are.
- *Execution:* the whole weight goes into the blow, head down, a clear lowest pose.
- *Recovery:* it shakes its head, the ears fall, the mahout sits up again.
- *Marks.* Subject: men close by are pushed a little (picture only). Light: its big shadow and the dust in the sunlight, no glow. Ground: deep round footprints that stay for about a minute, grass pressed flat (`js/tallgrass.js` has `stamp()`; let it rise slowly), dust round the feet.

**B. The horse charge** (all riders). *Anticipation:* horses gather, lances come down. *Execution:* they burst in. *Recovery:* the horse steps short, throws its head, the rider lifts his arm. *Marks:* flying earth, a torn track through the grass, hoof prints that stay; splashes in shallow water.

**C. Stone throwers and wall breakers** (`mahashila` and the other `lob` machines, `ram`, `rathamusala`). *Anticipation:* the arm bends or the beam is drawn back, the crew leans. *Execution:* throw or blow. *Recovery:* the arm swings to rest, the frame rocks, the crew looks after the stone. *Marks:* a dent with thrown-out earth where a stone lands in a field, wheel ruts. The hole in the wall itself is made by the main account.

## Rules that count here most
- Everything modelled in Blender, reduced to our sharp 1990s pictures at the size, light and palette of today. No boxes or shapes drawn by code. Marks on the ground are small Blender pictures too.
- Cow, ox, buffalo, dog, peacock, langur, blackbuck and wild birds are never harmed, pushed or near a blow. No new blood. No screen shake, nothing trembles or flickers. No dust from trees. Never the word "ram" on screen.
- **Smoothness comes first.** Marks have a fixed upper number and are only drawn when seen; measure 200 people in one fight before and after and write down both numbers. A sheet may grow by a third at most, no side over 4096.
- Saves must open as before; the outcome of a fight must not change (`tools/tests/balance.mjs` before and after).
- Do not re-draw all heroes: first the plain units, then show.

## What to hand over, after each of A, B, C
1. A short film from the **real game** at 1920x1080: today, new, new slowly. Look at it yourself first: sliding feet, jumps between pictures, things that pop up.
2. `docs/writing/MOMENTS-2.md`: what changed, files, the numbers for smoothness and balance, what is not tested, what is still weak. No praise.
3. Push. **Nothing goes online.** The owner looks at the film first; after his yes the main account merges.
