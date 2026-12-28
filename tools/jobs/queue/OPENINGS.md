# Six openings to choose from

The owner finds the first picture of the opening (a boat on a quiet river) too calm: it must take hold of the viewer at once. He wants to see **all six ideas below as short moving tests** and will choose one. Only the chosen one is finished later. **The approved film itself is not changed.**

## What is wanted of each
- One MP4, **5 to 7 seconds, 24 pictures a second, 1280 x 720** (cloud: 960 x 540 is enough), H.264, with sound, and one still of its best moment at 1920 x 1080 as JPEG.
- **The first second decides.** Something strong is seen or felt in picture 1 to 24, and it must work without sound.
- Quality before length: true light, dust, depth of field, blur of movement (`BLUR=1`). Look at single pictures as large as they are before the whole is rendered: hands, faces, feet on the ground, cloth through bodies, straight edges of the land. Be hard on your own work, and render again what looks cheap.
- Everything is modelled and rendered in Blender by scripts of ours (`tools/blender/opening_*.py`: elephant, horses, people, cloth, fort, gate, land, village). No bought or downloaded models, no pictures from an image generator, no drawn boxes, no words on the screen.
- Sound: from the music scripts in `tools/music/`, from `assets/music/` and from sounds of the game that are **not** made from the recordings 82801, 400997, 401041, 401126, 401198, 400113, 400115, 400116, 386007, 428103, 165532, 177045 (see `docs/sound-sources.md`), or worked out by a script.

## Rules of the owner that touch these films
Ancient and medieval India as it was; dress, arms and buildings checked against sources. No gods, no sacred signs, no temple, mosque or church as a target, no cross-like or hooked-cross-like shapes. No animal is hurt or falls. Nobody dies in the picture. No living or dead famous person is shown close up: soldiers without names. Faces near the camera in shade, turned away or cut by the frame (they do not hold in close view). No copies of scenes from films or other games.

## The six
1. **The elephant's foot** (cloud). Camera on the ground, a puddle in the dust. The water trembles, once, twice. Then the foot with its brass bells comes down close to the lens, dust flies. The camera rises along leg, tusk and painted trunk, and behind the bull stands a whole army with banners.
2. **The stone comes alive** (laptop, "Teaser shots recording"). Very near: an iron chisel strikes red sandstone, chips fly in low light. Cuts, faster with every blow: an ear, a tusk, an eye. Dust falls from the finished relief of a war elephant in a palace wall. The stone eye opens. The head turns out of the wall, stone breaks from the skin, and the living elephant walks out towards us.
3. **The night of lamps** (cloud). Black. One flame lights the hands and the cheek of a man who lifts a conch. He blows. A second lamp behind him, then ten, then hundreds along the walls, until a whole hill fort and the host below it glow.
4. **The arrow** (laptop, "Teaser shots recording"). A long bamboo bow is drawn, very near: fingers, string, creaking wood. Release. We fly beside the arrow, low over elephants, chariots, spears and banners, the sun behind, until it strikes a shield that fills the picture: black.
5. **Riders out of the mist** (laptop, "Age of India rain clip filming"). White morning mist, silence, one flag. The grass trembles. Then horsemen break out of the mist straight at the camera, and the first horse jumps over it: we see girth and hooves against the sun, then the whole charge.
6. **The city gate** (laptop, "Age of India rain clip filming"). We stand before two huge timber gates with iron spikes, light in the gap. They open, and the light falls on a great city of about 300 BCE with timber walls and galleries as Megasthenes tells of Pataliputra: elephants, a market street, smoke, banners, thousands of roofs. The camera goes in. (`opening_gate.py` and `city.py` are a good beginning; its gate is of a later time.)

## For the laptop
- Newest state of `claude/wizardly-curie-rkbddg` in a folder of its own. Blender as a Python module: `python -m pip install bpy` (the cloud uses 5.3.1 with Python 3.13; if it does not install, the ordinary Blender program with `--background --python` does as well). Turn the NVIDIA card on: Cycles, OptiX, denoising on the card; the scripts do not do that by themselves.
- `CAST` is a folder of ready figures. It is not in the project (143 MB). The scripts make most of it on first use (`opening_elephant.py`, `opening_horse.py`), the rest with `opening_cast.py` and `opening_places.py`. If something cannot be made, write what is missing in the report and use another figure meanwhile.
- One thread renders at a time: agree in `station/openings.md`. The owner must be able to use the laptop: keep two processors free, look at the free space first (at least 20 GB must stay free), keep pictures in one folder of your own.
- Results to the branch `claude/laptop-reports`: `openings/<number>.mp4`, `openings/<number>.jpg` (each under 20 MB), the new scripts as `openings/<name>.py`, and one line each in `station/openings.md`. Push nothing to other branches. The still first, as soon as it is good, then the film.

## Notes on the stills (main thread; look here before you render a film)
- **2, the stone comes alive (seen 09:50 UTC):** excellent, keep it as it is.
- **5, riders out of the mist (seen 10:35 UTC):** mist, light and flags are right. The jumping horse is seen from straight below its chest: the neck looks like a giraffe's, the head small, the bent forelegs like stumps. Move the camera 1 to 1.5 m to the side and turn it 30 to 40 degrees, so that head, arched neck and folded forelegs show their outline against the sun, stretch the neck forward for the jump, show the hooves and pasterns clearly, use a little longer lens. The jump goes past the edge of the picture, not over its middle. Nearer riders behind it, so that it is a charge and not three men.
- **2, the film (seen 19:07 on the laptop's clock):** very strong: chisel, eye, breaking stone. To mend only if the owner picks it: after the cut to the walk the head has more stone on it than before the cut (start the walk with a nearly bare head, stone still on shoulders, cloth and riders), and the last picture may show more of the whole elephant leaving the wall.
- **4, the arrow (still):** very good, the size of the army above all. The front rows a little sharper, so that the men do not look like blocks.
- **6, the city gate (still):** very good, keep it.
- **5, the film: THE OWNER SAYS IT IS FAR TOO SHAKY, CAMERA AND GRASS.** Draw it again (a film already running may finish first). Use the corrected script `tools/film/openings/opening_mist.py` of this branch in place of yours: the lens has no shake at all, the look upwards at the leap is slower and softer, and the grass no longer trembles, it only sways in the wind. Check before the film: eight pictures in a row at 1.5 s and at 4.5 s, small; blades of grass, flag pole and horizon may move only a little and always smoothly from one picture to the next. If the wind still makes the blades flicker, halve the wind. In the last two seconds 6 to 8 more riders from the mist, so that the charge does not thin out. Same sound. Push as `openings/5.mp4`.
- **All six: no camera shake and nothing that trembles or flickers.** Grass, cloth and water move slowly and smoothly.
- **6, the film (seen 21:19 on the laptop's clock):** the camera is calm enough already (under one pixel of jolt, measured), a slow sway may stay. Do not draw it again. The same for 4 (the arrow): do not draw it again unless the owner asks. Only opening 5 has to be drawn anew. Then stop and wait for the owner's choice.
- **The end of every opening:** the owner chose our signature tune, "the horns" (`tools/music/signature.py`, number 1); its last great note falls on the big moment and the title appears there. That is added here, not on the laptop.

## THE OWNER HAS CHOSEN (28 December, 13:30 UTC): only number 6, the city gate, and number 3, the night of lamps, go on
- **Openings 1, 2, 4 and 5: stop, also the new drawing of 5.** Keep all files.
- Number 3 is made in the cloud. **Number 6 gets finer details**: wait for the list `tools/film/openings/CITY.md`, it comes next.
