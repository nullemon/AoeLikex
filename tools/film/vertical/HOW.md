# The five tall films (1080x1920, 30 pictures a second) in docs/promo/vertical
The running game, staged and filmed for the tall picture, without panel and bars. No game file is changed.
1. `node film.cjs 1_elephants --at 0,5,9 --out O` pictures; `--quick` a small clip; `./shoot.sh 1_elephants 13.4 3 O` the film in three parts at the same time (not for rain); `--events e1.json` when something is heard.
2. `python letters.py O/words name "LEGENDS|OF INDIA" 16 .84` words in the golden letters (Blender: `pip install bpy`).
3. `python sound1.py O/e1.json O/1.wav` the sound (`noise.py` holds the tools). 4. `python cut1.py O out.mp4` joins all (`join.py`).
`kit2.js`: drawn ways for everybody (nobody pushes or slides), trees that shiver and fall, ground that shakes, birds.
