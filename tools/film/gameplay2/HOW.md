# Filming the eight shots of the gameplay trailer

**Every daylight river has one look:** write `river: 'deep'` beside `battle` in the shot (deep green-blue, stony at the edges, current, glints, rings round the legs; `river.js`); `wade: false` if the shot paints its own waders. No other water patches in a shot; shots 5 (flood) and 7 (night) keep their own.

The scenes are `shot1.js` to `shot8.js`, the tools they share are `kit.js`, the camera is `film.cjs`. Nothing of the game is changed: the film's own server hands the browser a slightly different copy (no blood, no light round heroes, more and longer rain in shot 5, sails stay set: the list `FILM` in `film.cjs`), and the panel, bars, rings, names, messages, pointer and hints are switched off in the page.

## Once, on the laptop (Windows, git bash)
Node 18 or newer, `ffmpeg` in the PATH (`ffmpeg -version` must answer), Chrome or Edge installed.
```bash
cd /c/path/to/AoeLikex
npm install --no-save playwright          # node_modules is not committed
npx playwright install chromium           # only needed without --gpu
```

## Look first
```bash
cd tools/film/gameplay2
node film.cjs shot1 --stills --gpu        # out/stills/shot1_first.jpg and shot1_last.jpg
node film.cjs shot1 --quick --gpu         # out/quick/shot1.mp4, 480x270, 12 pictures a second
node film.cjs shot1 --at 1.2,2.5 --gpu    # any moments
```
The program must say `graphics card: chrome` (or `msedge`). If it says that neither is there, it goes on without the card, slower but with the same scene.

## Film
1920x1080, 60 pictures a second, H.264 crf 8, and the game's own sounds beside it as `.wav`:
```bash
node film.cjs shot1 --gpu     # 5.2 s: the first 1.2 s stand behind the tearing cloth of the opening
node film.cjs shot2 --gpu     # 4 s
node film.cjs shot3 --gpu     # 4 s
node film.cjs shot4 --gpu     # 4 s
node film.cjs shot5 --gpu     # 4 s
node film.cjs shot6 --gpu     # 4 s
node film.cjs shot7 --gpu     # 4.5 s
node film.cjs shot8 --gpu     # 7.5 s, two cuts within it at 1.18 and 3.5 s
```
All in one go: `for n in 1 2 3 4 5 6 7 8; do node film.cjs shot$n --gpu || break; done`

- `--png` writes pictures (`out/shot1/00000.png` ...) instead of a film; about 3 to 5 MB each.
- `--from 1 --to 2.5` films a part. The scene is still played from its beginning. A part has no sound.
- `--crf 0` is quite without loss, `--out D:/film` another folder, `--nosound` no `.wav`.
- Chance has a fixed seed, but do not mix parts from two different machines or browsers in one shot.
- `out/` is not for the repository.

## Time
Measured on the cloud machine WITHOUT a graphics card, four shared cores: 40 to 130 s until the first picture, then 0.63 s a picture (shot 1, whole) and 1.55 s a picture (shot 5 with its rain, while two other scenes were running). At that pace all eight shots, 2232 pictures, take 25 to 60 minutes. On the laptop it has not been measured; the program prints its own seconds a picture every 60 pictures.
Shot 1 (4 s) was 125 MB at crf 8: reckon with about 1.2 GB for all.

## The word cards
`node tools/film/gameplay2/count.mjs` (from the root) lays out every battle and counts: 69 battles, 16 legends that can be played now.

## The sound
`python tools/film/gameplay2/sound.py out.wav [folder]` makes the whole track in half a minute (numpy, scipy, ffmpeg): blows built for the very picture, details where the game says they happen, one recurring line of music that steps back under every blow, three breaths of near silence. `cut.py` calls it by itself and keeps the result as `<out>_parts/sound.wav`: delete that file to make it anew.
- **A shot filmed anew needs two things.** `node film.cjs shotN --events heard/shotN.json` writes again what is heard in it and when (20 s, no film; the numbers in `sound.py` were read with alarm, frogs, doves and cries left out, and it skips them anyway). And look in the new film at the moments in `SEEN` at the top of `sound.py`: the game calls a wall fallen when it only begins to crack, so these are read off the pictures.
- `python sound.py pictures.mp4 <shots folder> out.wav` first looks whether the film is cut where the sound expects it and whether a shot is a newer film than the one it was made for (`heard/films.json`, sha1), says so, and makes the track. After such a new shot write its new sha1 there.
- The shadow theatre needs nothing: feet, arrows and panels follow the same formulas as `shadow/opening.py`. If its times change, change them in `sound.py` too.
- `python tools/film/gameplay2/sound_check.py out.wav folder <older film or -> report.md curve.jpg` measures: sync of every blow, spectrum, small speakers, music under effects, breaths, peaks, clicks. The last result: `docs/trailers/gameplay2/look/sound_measured.md`.

## The cut
`python tools/film/gameplay2/cut.py <theatre> <shots> out.mp4 [width]` joins everything: 63.0 s, 60 pictures a second, with the track of `sound.py`. It names what is missing before it begins. Tried on 31 December with still pictures in place of the shots, 480 wide; nobody has heard the sound yet.

**One scene at a time on one machine.** Two at once can give another land (shot 5: the count at the start must say 16 v 15).

Shot 5 brings changes of its own to the copy of the game that the browser gets (`film` in `shot5.js`: brown water, wet planks, a bridge three tiles broad, trees bent by the wind, riders who sink into the river). They hold for that shot alone.

## The gate that falls (shot 3, `fall3/`)
The gate of the game (`tools/blender/basalt_gate.py`) taken to pieces: 1,500 stones, rubble, planks, splinters, each a rigid body in Blender's Bullet. In a venv: `pip install bpy numpy pillow scipy`; then
```bash
export FALL3=/some/folder                       # not in the repository
python fall3/sim.py                             # the fall, 20 s: sim.npz
for o in 0 1 2 3; do PICS=0-155/4+$o python fall3/draw.py & done; wait     # 156 pictures, half an hour on four cores; SS=1 SAMPLES=6 and PICS=0-155/16+0 for a quick look
python fall3/sheet.py look.jpg .5 5             # look at them
python fall3/pack.py                            # into fall3/pics, 12 MB, kept in the repository
```
`play.js` lays them on the land from the moment the ram's head meets the gate (`BLOW` in `shot3.js`, 1.4 s), cut by how near each point lies, so that men stand before and behind stones; it also lets cloth and staff fall with their stones, lifts the feet of those who run over the heap, and raises the dust. When stones let go and how far the tower leans: `falls()` and `LEAN` in `sim.py`; where the ruin stays: `stump()` in `parts.py`.
Filmed on the game of `4d2891a5`, with which the old shot 3 was filmed (same picture before the blow as with `ca4ebdc0`): `git worktree add`, our `shot3.js` and `fall3/` laid on top.

## A new shot into the finished film
`python sound.py new.wav`, `python sound_splice.py old.wav new.wav out.wav 23.66-27.2` (only these seconds are new), then `python swap.py gameplay.mp4 out.mp4 out.wav 3=shot3.mp4`: all pictures outside the shot stay the same to the bit, and it says so.

**To the thread of shot 8:** the brick wall (49.6 to 50.4 s) was looked at and left as it is: its stones already have thickness and the right colour; only the cracks come at once. `fall3/` is made for the one gate; for the wall it would be a second large job.

**`gameplay-falls.mp4`** is `gameplay.mp4` with the new shot 3 (`parts/shot3new.mp4`) and the new shot 8 (`parts/shot8new/`), made with `RATE=11500k`; its sound is the old track with 23.66-27.2 and 50.8-54.74 s new.
