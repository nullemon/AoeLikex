# Opening film, two places mended: where it stands

`assets/film/intro.mp4` is untouched. Look at the pictures in this folder first.

## GATE READY TO SHARE: pictures 0 to 203
## CLIMB READY: 120 to 203
- **Fetch the newest state of this branch before drawing 120 to 203.** The climb has its own sky (`heaven_climb.exr`), blended in from picture 120 to 156: flat cloud bottoms, warm haze, far hills. See `gate-sky-7.9s-check.jpg` and `gate-climb-24-pictures.jpg`.
- **Pictures 0 to 119 stay valid.** Drawn again with the new sky in place: 59 and 119 are the same in every point, 108 differs by at most 1 of 255.
- **Left as it is:** about 120 to 135 the foot of the clouds still shows faint upright streaks. They belong to the first sky, which 0 to 119 show too.
- **Time:** 3.5 to 6 minutes for one picture (1920 x 1080, 32 samples, 3 processor threads, no graphics card), and about 2 minutes to build the scene for each start.
- **Memory:** 10 to 13 GB. Use a machine with 16 GB and run nothing else big beside it.
- **One command:** `bash tools/film/citygate/run.sh <first> <last> <folder>`, then `bash tools/film/citygate/part.sh <first> <last> <folder>`. All about it: `tools/film/citygate/HOW.md`.
- **Sharing out:** this thread draws 0 to 35. Others take 36 to 119 and 120 to 203, in parts of 12. Look at every picture, then push only `docs/film/intro-mend/parts/gate_<first>-<last>.mp4`.
- **Two machines, one scene:** the parts of the other machines show the same scene as mine. Brightness and movement do not jump at any seam between the parts that are here.
- **Still missing, 1 January 18:50:** 60-71 and 156-167. I saw nobody name them as taken, so this thread draws 60-71 now and 156-167 after it, and stops as soon as somebody else's part is here.

## 1. The gate (about 1.3 to 8.5 s)
- **Look at:** `gate-2.45s.jpg`, `gate-4.5s.jpg` (old beside new), `gate-*-new.jpg` (new alone).
- **New in them:** street of large hand-cut slabs with gutter and kerb, grass and weeds, trees, large clouds as true volumes under a blue sky, soft light. Nothing is burnt out; no line.
- **Why there was a line:** the cone of one strong lamp ended on the ground straight across the street, and the haze was a box of air 2.2 m high. Both are gone. The haze now grows evenly with the distance.
- **The owner, 1 January 2027: the gate is good, and no people in it.** So the street stays empty of people; only pigeons, goods, flags and smoke.
- **Since these stills:** higher clouds, a green strip along both kerbs, smaller near trees at 4.5 s. New stills follow.
- **Fire:** the two bowls now hold a burning volume, yellow to orange. It held in my check pictures (960 wide).
- **Small moving test:** all 204 pictures at 480 wide, with an earlier sky: no popping and no flicker that I could see. The climb at the end was too grey; sky and light were changed after that, and checked only in single pictures.
- **The sky is settled:** `gate-sky-2.45s-check.jpg`, `gate-sky-4.5s-check.jpg`, `gate-sky-7.9s-check.jpg` (960 wide, few samples). The great cloud stands in the opening, blue is left above the palace.
- **Time:** one picture of 1920 x 1080 with 32 samples took 3.5 and 6 minutes on 3 processor threads here, and the scene needs about 2 minutes to build. The whole flight is about 204 pictures (to the end of the melt into the elephant), so about 12 to 20 hours here. Any part can be drawn with one command, see `tools/film/citygate/HOW.md`.
- **Scripts:** `tools/film/citygate/`.

## 2. The riders' flag (17.25 to 21.25 s)
- **Look at:** `flag-20.3s-full.jpg`, `flag-20.3s-near.jpg`.
- **Why it looked wrong:** the old cloth hung straight down while the pole leans, so the pole ran across it. The new cloth is calculated on the true, leaning, galloping pole. The pole is 0.66 m shorter at the top, so that the flag is never cut off.
- All 96 pictures are drawn and were looked at one by one: the cloth never leaves or touches through its pole, covers no helmet, and leaves no trace in the sky.
- The second flag at the right edge is new too.
- **Storm rider (15.0 to 17.2 s):** had the same fault, the cloth hung beside its pole. All 54 pictures are new. The flag now streams to one side in a steady side wind, the same way as rain and torches; once, about 15.5 s, a gust folds it in for a moment. Clip and trailer parts are made anew with it.
- **Clip:** `clip-flags-16.3-21.2.mp4`. **For the trailer:** `trailer-13.25s-72.mp4` and `trailer-17.25s-72.mp4`, 72 pictures each, almost without loss (crf 8), with sound.
- **Proof:** in a film with only the flags mended, 765 of 937 pictures and the sound are bit for bit the old ones. In the other 172 (14.08 to 21.25 s, written anew) the untouched points differ by about 1 of 255.
- **Small flags behind the elephant:** joined properly on upright poles. Left as they are.

## Still to come
The two missing parts of the gate, then the whole film `intro-new.mp4` with the picture by picture comparison. Fade-in, melt into the elephant and both flags are already joined and tried.
