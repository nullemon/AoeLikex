
## Scene 2c, the commander of the other side (0:08 to 0:10)
Once: `python commander_coat.py` (his coat falls on him, a minute and a half). Then `python scene2c.py 180 251 1920 <samples> <folder>`; file number = picture + 1000. He looks over his land, the stroke at 8.0 s reaches him, the eyes go first, then the head; the camera goes in all the time.
Learned: the sky must not be seen by mirrors (`cycles_visibility.glossy`), or the eyes look milky; the moustache grows only on the lip (`onlip` in hair.py), never on the nose; `part=False` in the beard: no parting in the middle; battlements narrow and in a row, or they look like tents.
After every few pictures: play them as a clip, look at the face large, mend before drawing on (the owner's wish, 31 December).

## Scene 7 (0:29 to 0:30.833) and scene 10a (0:40 to 0:41.5), the drummer by day
    python ranks.py                                    once, before scene 7: six spearmen, ranks.blend (112 MB) in HERO_TMP
    python scene7.py   684 751  1920 128 <folder>      44 pictures of the film, 696..739, and 12 more before and after; stroke at 720
    python scene10a.py 948 1007 1920 128 <folder>      36 pictures of the film, 960..995, and 12 more before and after; hand touches at 984, is still at 989
- File number = picture + 1000, same command line as scene 1; PART, BLUR (most moments in one picture; 1 = off) and STRANDS as there. The same `waist1.npz` in HERO_TMP as for scene 1; if there is none, draw picture 684 alone first.
- `day.py`: sky, sun, the army's spears in the haze, sweat, dust on the skins, for both. `rest_hand.npz`: how the open hand lies on the skin, solved so that the finger tips touch and do not go through.
- The drums stand level here (in scene 1 they lean a little towards him), so that the low camera sees the skin jump. `elbow_r.npz` is only for scene 1; here the elbow is led by a direction that never lies along the arm, and cannot flip.
- Pictures with the fast stick (712..721) are made of up to 24 moments and take correspondingly longer.
- Learned: the bowl has a lid just under the skin, copper shows when the blow pushes the skin in (`open_bowl`); with arms high the skin of his sides stood out like wings (`flanks`); a bright sky mirrored in the eye looks milky (`eyes`).
- `grip.py` (once: `python grip.py`, result `grip.npz` is there): a closed fist, solved so that no finger goes through the stick. Only scenes 7 and 10a use it; scene 1 still has the older grip of `d_pose.py`.
- By day the grey of the beard runs softly into the dark, and the moustache lies close (`day.beard`). Scene 1 is unchanged; the same two switches (`soft`, `close` in hair.py) would do it there.
- Scene 7: `strong.py` makes his arms, shoulders, neck and waist fuller (scene 7 only); `ranks.py` puts the rows of men behind him; `waist7.npz` is the place of his waist cloth (it is there).
