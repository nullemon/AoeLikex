# The pieces of the trailer "The Drum", for making other versions

All pictures are final and loved by the owner: cut them, order them, shorten them, put letters, voice and sound on them. Draw nothing anew, change no scene.
Everything is 1920x1080, 24 pictures a second, no sound. One beat of the music = 12 pictures (half a second).

| file | what | pictures | place in version 1 (s) |
|---|---|---|---|
| 01.mp4 | sand drum with the name KANG WAY GAMES (0 to 4 s), then the drummer at night | 262 | 0 |
| ../../../film/intro-mend/gate-whole-clouds.mp4 | the great gate opens, the sunlit city | 204 | 10.9 |
| E.mp4 | the festive elephant before the courtyard | 96 | 18.4 |
| ../../../film/intro-mend/intro-new.mp4, pictures 720 to 845 | the conch at night, the fort lights up | 126 | 21.7 |
| ../../../film/intro-mend/intro-new.mp4, pictures 290 to 413 | riders on the bridge in the storm | 124 | 26.9 |
| 03m.mp4 | sunrise, the army marches | 104 | 30.9 |
| 04w.mp4 | war elephant | 48 | 34.9 |
| 05w.mp4 | gallop | 72 | 36.9 |
| 06.mp4 | the guns, from the side (they fire at picture 26) | 96 | 39.9 |
| 07n.mp4 | the guns, from behind (they fire at picture 12), the enemy runs at us | 72 | 43.9 |
| 08m.mp4 | drum in the sun | 44 | 46.9 |
| 09.mp4 | the siege elephant breaks the wall (blows at pictures 20, 42, 64) | 120 | 48.75 |
| 12.mp4 | the flag on the wall | 36 | 53.9 |
| 11m.mp4 | the last stroke of the drum (the stroke falls on its first picture) | 36 | 55.4 |
| 13.mp4 | the land, the name LEGENDS OF INDIA (its letters come from picture 36 on) | 168 | 56.9 |
| 13-without-letters.mp4 | the same land without any letters, for another title | 168 | |
| between/T1 to T12.mp4 | the changes between the scenes of version 1 (places: `TR` in tools/film/drum/trans.py) | | |
| sound-version1.m4a | music and sounds of version 1, 63.9 s | | |

`tools/film/drum/joint.py` joins version 1 from these. `tools/film/drum/trans.py` makes the changes between scenes (sand, petals, torch, sunrise, camera turn, smoke); use its functions for new cuts.
`tools/film/drum/score_long.py` is the music, written note by note: change it there for another length. Single sounds: assets/sound (never elephant_trumpet: it whistles like a siren).
Colour of every encoding: bt709, tv range. Check with `python3 tools/film/check_film.py film.mp4 folder` and look at every sheet.

What the owner has judged so far (2 January 2027):
- Never two flags one after the other, and no camera trick from one flag to the other: it looked unnatural three times. The order is now wall breaks, flag on the wall, last stroke of the drum, land and name, with plain cuts on the drum.
- Behind the night drummer stands the great fort of the conch scene (`tools/film/drum/nightfort.py`); it is already in 01.mp4.
- The game covers "over 2,000 years" (326 BCE to 1737 CE). Never write 3,000.
- Every hit of the music stands exactly on its cut: measure it in the finished film.
