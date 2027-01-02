# Trailer 8, part C: the scout, the arrow, the charge, the meeting

Scripts: `tools/film/drum/v8/c/`. Pictures and clips: `docs/trailers/drum/v8/`. All clips: 1920x1080, 24 pictures a second, H.264 crf 10, yuv420p, bt709, no sound, **12 pictures of handle before and after** (clip picture 12 = first picture of the cut).

| clip | length in the cut | pictures in the file | hits (picture of the file, from 0) |
|---|---|---|---|
| `c1_scout` | 3.5 s = 84 | 108 | the mist opens from about picture 30, the hills are free at about 84; no hard hit |
| `c3_charge` | 5 s = 120 | 144 | cuts at 48, 72, 90, 108 (film 36, 60, 78, 96); **they touch at 132** = the first picture of the handle after |
| `c4_meet` | 2.5 s = 60 | 84 | **the touch is picture 12** = first picture of the cut; flash at 14; nothing but dust from about 40 |
| `c2_arrow` | 2 s = 48 | 72 | cut from the air to the ground at 42; **hit and black at 59** = last beat of the cut |

c3 and c4 are one camera and one world: the last shot of c3 runs on into c4 without a jump.

## Stills
`c1_still.jpg`, `c3_still_wide.jpg`, `c3_still_near.jpg`, `c3_still_theirs.jpg`, `c4_still.jpg`, `c2_still.jpg`.

## How it is made
- `cast.py` works out the moving crowd once (loops of one stride; the phase is the way he has gone, so no foot slides). `near.py bake` works out the dressed riders of the near pictures.
- `c1_scout.py`, `wide.py`, `near.py`, `c2_arrow.py` draw with Cycles on the processor, without mist or dust, into EXR layers (colour, distance, height).
- `air.py` lays mist, dust, sky, flames, light and grade into them (curtains that stand in the land, each at its own distance). `tween.py`: every second picture of c1 from its two neighbours, before the mist is laid in. `clip.sh` makes clip and sheet.

## House rules
No letters, panel, bars, rings or pointer. Banners in c1 are plain cloth, no sign on them, none on a hero. No holy building, no stone burns. No blood. In the meeting only the riders fall; no horse does.
