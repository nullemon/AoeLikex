# Opening film, two places mended: good, but not final yet

## The owner's word, 1 January 2027, evening
- "The new gate scene is good yes but yeah clouds could be improved a bit."
- On putting the new film into the game: "new is good but this one still need work as we are changing some more areas too, ask main thread". **So `assets/film/intro.mp4` stays as it is.**

## Going on now in this thread
- **The owner on the stills of the new clouds: "yes they good".** They go into the whole flight, with finer heads and a smaller left cloud as the main thread asked.
- **Better clouds for the gate**: one sky for the whole flight, great heads lit from the left like the houses, flat bottoms, more blue. Only the sky in the finished pictures is exchanged (`join/newsky.py`); in two trial pictures the edges at roofs, palms, birds and towers are clean. **Stills to look at, old above new: `clouds-0-doors-2.45s.jpg`, `clouds-1-street-3.25s.jpg`, `clouds-2-climb-5.6s.jpg`, `clouds-3-palace-7.5s.jpg`.** The masks for the whole flight are being drawn (about an hour); then all pictures, looked at in motion, and only then into `intro-new.mp4`.
- **`intro-new.mp4`, third version:** new gate without the flash at 2.6 s, storm flag, **new gallop (17.25 to 21.25 s, all 96 pictures)**, new war elephant (21.25 to 25.25 s). **Still old in it:** only the festive elephant (7.25 to 11.25 s). The clouds of the gate are the present ones. `tools/film/citygate/join/build.py` puts in each scene when it is whole.
- **Checked:** 937 pictures, same sound track bit for bit, no step in light at a melt; the new check `join/odd.py` takes the movement out and then looks for light that flashes in one picture. It finds the old flash at picture 63, and in this version only running legs, fluttering cloth and lightning.
- **From the main thread:** nothing else of the intro is changing; still to come is the festive elephant.

**The whole film: `intro-new.mp4`** (39 s, 1920 x 1080, 56 MB). `assets/film/intro.mp4` is untouched. The new film goes there only when the owner says so.

## What is new
1. **The gate, 0 to 8.5 s: drawn wholly anew, 204 pictures.** Paved street, grass and trees, great clouds under a blue sky, real fire in the bowls, far hills. No burnt-out white, no line, no people (the owner's wish). Old beside new: `gate-2.45s.jpg`, `gate-4.5s.jpg`, `gate-7.0s.jpg`; new alone: `gate-*-new.jpg`.
   - Why there was a line: the cone of one strong lamp ended straight across the street, and the haze was a box of air 2.2 m high. Both are gone.
2. **The flags, 15.0 to 21.25 s.** Gallop: both flags sewn to their leaning poles (`flag-20.3s-full.jpg`, `flag-20.3s-near.jpg`). Storm rider: the flag streams to one side, as rain and torches do; about 15.5 s a gust folds it in once. Clip: `clip-flags-16.3-21.2.mp4`. Small flags behind the elephant: were right, left as they are.
3. **For the trailer:** `trailer-13.25s-72.mp4`, `trailer-17.25s-72.mp4`, 72 pictures each, almost without loss, with sound.

## Proof, picture by picture
- 937 pictures as before. 430 of them and the whole sound are bit for bit the old ones (10.0 to 14.08 s and 25.25 s to the end).
- 0.04 to 10.0 s and 14.08 to 25.25 s are written anew. In the seconds 8.5 to 10 nothing is changed; they are only compressed once more.
- Gate pictures 0-35 come from this thread, the others from other machines. Two pictures (60, 61) were drawn on two machines: they differ by about 1 of 255, no more than one picture differs from itself after compression.
- `check_film.py`: loudness -15.5 LUFS, no silence, no jump of sound. All 8 sheets were looked at.

## Still weak, honestly
- I saw the film as single pictures and as measured steps from picture to picture, never running. Please watch it once as a film, above all the clouds at 5 to 6.5 s: there the sky of the street melts into the sky of the climb.
- About 5.0 to 5.6 s the foot of the clouds shows faint upright streaks.
- At the end of the climb the great cloud at the left is large and a little grey, and enlarged one still finds a faint edge where the land ends.
- From 5.5 s the town lies rather dark under its brown roofs.
- The film is larger than the old one (56 against 26 MB), because the new gate has much more fine detail. It can be made smaller if the game needs it.
- Not touched, as in the old film: black from 28.7 to 30.4 s.

## Scripts
`tools/film/citygate/` (gate; joining in `join/`), `tools/film/introflag/` (flags). The single gate parts are in `parts/`.
