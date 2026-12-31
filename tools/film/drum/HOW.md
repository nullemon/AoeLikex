# Drawing scene 1 of The Drum
    set HERO_TMP=<a work folder>
    python tools/film/drum/figure/scene1.py 116 116 1920 128 <folder>        one picture; first a test
    python tools/film/drum/figure/scene1.py -12 131 1920 128 <folder>        all 144; a picture that exists is left alone
- Needs the men's scripts (`tools/film/men/scripts`, `base`) beside it. `hair.py` and `men.py` in `figure/` are newer than those there and win: hair now takes its places from the unposed skin, so the same hairs grow in every picture.
- **First draw picture -12 alone.** It writes `waist1.npz` into the work folder; the cloth round his hips keeps that place in all others.
- Pictures with the fast stick (about 8) are made of five moments, for real blur; they take about three times as long. BLUR=1 turns that off. STRANDS=0.15 thins the hair for tests.
- To look at first: 22 (waiting), 47, 50 (stroke, dust), 88 (arm high), 97, 118 (his eyes).
- Weak and to be watched: fingers round the stick near, the corner of the eye when he looks down, flicker of the noise filter in the dark sky.
