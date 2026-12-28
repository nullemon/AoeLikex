# The second teaser (70.5 s): how to make it again
Needs the game folder with its sources (`AOI`, default `../../next76`), the 24-picture master of the intro film (`INTRO`, default `../../opening/live-now.mp4`), node with playwright, ffmpeg, python with numpy, Pillow and fonttools. One browser or encoder at a time; about 600 MB while it works.

1. `python3 score.py ../score.f32` writes the music (own score, played by the game's composing file).
2. `./record.sh` films the parts in the game into `../rec` (about 25 minutes). One part: `./record.sh night`. The scenes are in `home.js`, the recorder is `rec2.cjs`, the cameras are in `record.sh`.
3. `python3 cut.py` cuts and colours the shots into `../seg` (only the missing ones; `python3 cut.py night` makes one again). A graded shot no longer needs its `.mp4` in `rec`, only its `.f32`.
4. `python3 cut.py join` makes the sound, `teaser2.mp4`, `teaser2-small.mp4` (`small`: only that one), `sheet.jpg` and `look/cuts.jpg` (the pictures on both sides of every cut).

`look.sh VAR "second@zoom,x,y ..."` makes stills of a scene. The list of shots, words, colours and sentences is the table `CUT` and the function `sound` in `cut.py`; a beat is 0.5 s.
