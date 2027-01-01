# The five tall films (1080x1920, 30 pictures a second) in docs/promo/vertical
The running game, staged and filmed for the tall picture, without panel and bars. No game file is changed.
1. `node film.cjs 1_charge --at 0,2.4,5 --out O` pictures; `--quick` a small clip; `./shoot.sh 1_charge 8.4 2 O/out` the film in three parts at the same time (not for rain); `--events e1.json` when something is heard.
2. `python letters.py O/words name "LEGENDS|OF INDIA" 16 .84` words in the golden letters (Blender: `pip install bpy`).
3. `python soundN.py ...` the sound (see below) (`noise.py` holds the tools). 4. `python cut1.py O out.mp4` joins all (`join.py`).
`kit2.js`: drawn ways for everybody (nobody pushes or slides), trees that shiver and fall, ground that shakes, birds.

## All words
name "LEGENDS|OF INDIA" 16 .84 · hold "HOLD|THE LINE" 1 .8 · one "ONE SHOT" 1 .8 · gram "GRAM AGE" 1 .7 · nagar "NAGAR AGE" 1 .78 · kila "KILA AGE" 1 .66 · shahi "SHAHI AGE" 1 .74 · s1 "ABOUT 300 MEN|CLIMBED THIS FORT|BY NIGHT" 1 .84 · s2 "SUBHEDAR|TANAJI MALUSARE|LED THEM, AND FELL" 1 .88 · s3 "THEN THE GATE|WAS OPENED" 1 .8

## Lengths for filming
1_burst 1.6, 1_shields 2.5, 1_charge 8.4 (one stage, three moments) · 2_wall_a 1.44 and 2_wall_c 9.6 (with `ALL=1` before the command: 60 pictures a second, for the slow fall) · 3_ages 14.4 · 4_monsoon 0 to 8 and 4_near 8 to 16.4 (whole, rain: `node film.cjs 4_monsoon --from 0 --to 8 --nosound --out O/out`, `node film.cjs 4_near --from 8 --to 16.4 --nosound --out O/out`) · 5_climb 7.4, and the gate from 6.4 s on: `./shoot2.sh 5_story 6.4 15 O/out`. The clips lie in O/out, the words in O/words. Sounds: `sound1.py marks_e1a.json marks_e1c.json O/1.wav` (burst and charge; the marks of the published film are kept here), `sound4.py O/4.wav O/e4.json` (both need `--events`), the others `soundN.py O/N.wav`.
The end of each film melts into its first picture. Where the cut asks for a little more than was filmed, the last picture stands still, hidden in that melting.

## Where the words of film 5 come from
`truth` in js/missions/shivaji_sinha.js, checked in docs/writing/FACTS.md (Sinhagad T1, T2, T3). In the film the men with torches before the gate are ours, as in the game.

## Measured (nobody has heard it)
`python sync.py film.mp4 second ...`: where the sound rises against the picture. 31 December to 1 January: drum strokes, shot, gate and name within one picture; -14.0 LUFS (4: -14.5), peak -1.6 to -1.8 dB.

**No trumpet.** The game's `elephant_trumpet` is calculated and whistles like a siren (the owner, 1 January 2027): taken out of films 1 and 2, only the sound was joined anew (`-map 0:v -map 1:a -c:v copy`). The elephants come with steps, falling trees, drums and the music.
