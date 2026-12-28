# Openings: who renders, and what is ready

One thread renders at a time. Newest line at the bottom.

- 17:48 Teaser: opening 2 (the stone comes alive): still ready, `openings/2.jpg`, script `openings/opening_stone.py`; the film follows. Card free.
- 18:33 Rain clip: opening 5 (riders out of the mist): still ready, `openings/5.jpg`, script `openings/opening_mist.py`; the film follows when the card is free. Opening 6 (the city gate): scene built, its still is being drawn on the processor.
- 18:42 Teaser: opening 4 (the arrow): still ready, `openings/4.jpg`, script `openings/opening_arrow.py`. The film of opening 2 is rendering, about 60 pictures left.
- 18:52 Rain clip: opening 6 (the city gate): still ready, `openings/6.jpg`, script `openings/opening_pataliputra.py`. Both films follow, opening 5 first, when the card is free.
- 19:07 Teaser: opening 2 (the stone comes alive): film ready, `openings/2.mp4`, 7.0 s, 168 pictures, with sound (`openings/opening_join.py`). Known: between the turning head and the walk the head has more stone on it again than just before the cut. Card free for the film of opening 5; the film of opening 4 is ready to render.
- 19:51 Rain clip: opening 5: new still after the note (camera 1.5 m to the side and turned, longer lens, neck stretched, 23 riders close behind), `openings/5.jpg`. Its film is rendering, one process on the card.
- 20:33 Rain clip: opening 5 (riders out of the mist): film ready, `openings/5.mp4`, 6.6 s, 158 pictures, with sound (`openings/opening_sound56.py`). Card free for the film of opening 4; the film of opening 6 comes after it.
- 20:53 Teaser: opening 4 (the arrow): film ready, `openings/4.mp4`, 6.0 s, 144 pictures (the last 20 black), with sound (`openings/opening_join.py`). After the note on the still: front rows sharper. Card free for the film of opening 6.
- 21:19 Rain clip: opening 6 (the city gate): first film ready, `openings/6.mp4`, 6.5 s, 156 pictures, with sound. It still has a slow hand-held sway of the camera; a version without it follows. Order of the card: calm opening 5, then the calm 2 and 4 of Teaser, then opening 6 again.
- 21:23 Teaser: openings 2 and 4 are not drawn again (note 4dafc5e6); the films stay as they are. Ready but not rendered, only if the owner wants it: `openings/opening_stone_calm.py` (no camera movement by hand, no jolt; head nearly bare after the cut, more of the elephant in the last shot) and `openings/opening_arrow_calm.py` (no sway, hands and arrow do not tremble). Tested on single pictures only. About an hour for both. Card free.
- 21:45 Rain clip: city gate, part B: first stills of the stone wall and the royal gate, `openings/6_new_1.jpg` (shut, t = 0) and `6_new_2.jpg` (opening, t = 1.1 s; at 0.6 s the leaves have only just parted). The round shield is a plain stand-in: the golden elephant (`emblem.npz`) goes there. Scripts `gate6.py`, `opening_pataliputra.py`. Card free. The street follows when `houses6.py` and `things6.py` are there. No film before the owner's yes.

**City gate, Part A (thread "Teaser shots recording for AoeLikex"), 28 December, first stills:** `openings/6_palace.jpg` (from the canal) and `openings/6_palace_far.jpg` (last place of the camera, t = 6.4 s), 1920 wide, no people. Scripts `openings/palace6.py`, `openings/roofs6.py`. No film: waiting for the owner's yes.
- Known and used: the hall of 80 pillars at Kumhrar (8 rows of 10, 4.57 m apart, about 7 m seen, polished, open on all sides), stairway of seven timber stages to a canal, gilded pillars with golden vine and silver birds (Curtius 8.9), line of elephants on the arch (Lomas Rishi). Ours: the sun arch (gable about 42 m high), the wings, gardens, water, bridges, towers, how the canal lies, all colours. Written into the head of the file.
- Roofs: thatch, planks and red-brown tiles by turns (about 4 : 1 : 2), lattice of slanting bamboo instead of the straight grid. The reliefs used as guide are 150 to 300 years younger; no house of the city survives.
- In the far still the houses below the roofs, the street and the awnings are still the old ones (Parts B, C, D). The rays are added to the finished picture (`palace6.rays`). In the near still the sun stands higher (8 degrees) than in the far one (4.4).
- Outline tested as a black shape at 200 pixels: arch and wings can be told at once.
- Not good enough yet: the trees of the park are plain, the lawns are bare; not tested: the new sun at the beginning of the film (t = 0 and 1), nothing seen in motion.
- One thread at a time uses the card for big pictures; small tries of one process each run side by side.
