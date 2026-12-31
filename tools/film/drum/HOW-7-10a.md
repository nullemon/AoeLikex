ready

# Scene 7 (0:29 to 0:30.833) and scene 10a (0:40 to 0:41.5), the drummer by day

Python with `bpy==5.3.1 numpy pillow scipy`, and `ffmpeg` on the path. Commands from the root of the repository, all with one and the same `HERO_TMP` (work folder).

    python tools/film/drum/figure7/ranks.py                                   once: six spearmen, ranks.blend (112 MB) in HERO_TMP
    python tools/film/drum/figure7/scene7.py   684  751 1920 128 <folder>     44 pictures of the film, 696..739, and 12 more before and after
    python tools/film/drum/figure7/scene10a.py 948 1007 1920 128 <folder>     36 pictures of the film, 960..995, and 12 more before and after

- File number = picture + 1000 (picture 720 is 1720.png). A picture that exists is not drawn again: use an empty folder.
- Take the whole folder `tools/film/drum/figure7` and `tools/film/men/scripts/common.py` from this commit. The man is that of scene 1 as of a06e918e.
- `figure7` holds the newest man, fist, sticks and the one great drum of scene 1 for these two scenes alone. `figure` is left as it was, for `scene45`, `maker` and scene 11 load its files. Do not draw scene 1 from `figure7`: its `scene1.py` and `backdrop.py` only lend small functions, the army's file is not there. The old `figure/scene7.py` and `figure/scene10a.py` (two drums) are taken away.
- Fast pictures of scene 7 are made of up to 12 moments and joined by `moments.py` with ffmpeg; they take up to 12 times as long. The moments stay in `<folder>/moments` and may be deleted afterwards.
- Trial: `BLUR=1` draws one moment only, `PART=x0,x1,y0,y1` a part, `STRANDS=0` no hair.
- First draw 1712, 1720 and 1990 and compare: arms high with both fists closed; both sticks on the one skin; the hand lying on the skin.

## Measured here (2 processor cores, no card)
640 wide, 16 samples: 130 to 160 s for a picture of one moment, on a crowded machine. 1280 wide, 20 to 24 samples: 285 to 450 s. Not tried on a graphics card, nor at 1920 wide with 128 samples.

## What to look at in the finished clip
Every few pictures, above all 717..722 (the blow and its blur) and 970..984 (the hand lets go of the stick and lies down). The blow's blur was seen with 5 moments (719), not with the full 12. The rest was seen as plain clay figures or single pictures, never as a finished run.
