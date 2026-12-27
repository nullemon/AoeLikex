film ready (one question: the three voices are louder than "soft", see below)

# rain, part 2 (27 December)

**The finished 4K film, on the laptop only:** `C:\Users\Admin\Downloads\Age of India\rain\film\rain\rain-4k.mp4`

- 3840x2160, 60 pictures a second, 58.2 seconds, 440 MB, about 60 Mbit a second. The eight lossless shots (12 GB) lie in the same folder. All stays until the owner says it may go.
- Here in station/rain: rain.mp4 (1920x1080, 60 a second, 90.7 MB), rain-small.mp4 (1280x720, 22.1 MB), rain-sheet.jpg, shots.txt. All three films decode without an error.
- Commit: c8459137, nothing in the game or in the film scripts changed. NVIDIA card, Chrome hidden and muted, as in part 1.
- Filmed in three and then four lanes side by side (0.8 to 2.2 s a picture in each).
- clear and pud3 were held from 08:18 to 16:10 because the battery was nearly empty (the laptop slept in between), and then went on. The pictures before and after that point were compared: no jump, nothing missing. The long times in shots.txt come from this.

## Looked at

Every picture of every shot was compared with the one before it by a program, and pictures from every shot, all dissolves and the title were looked at. Nobody has watched the film running.

- No jump inside a shot was measured. The larger steps in heavy are the lightning. In the pud shots the light changes by one brightness level now and then: not visible.
- pud4 is still for two seconds, then comes nearer softly. At 2.2 the water looks better than at 2.8 in the still.
- clear grows lighter: mean brightness 82 at 3 s, 94 at the end (the dry beginning: about 89 in the still).
- In the pictures looked at, no one walks through a house.

## Seen, not mended

- Felled tree: in drops a tree is gone at about 0.8 s of the shot (10.4 s in the film), inside the dissolve. Dust of felled trees at about 11.5 s.
- The first picture of most shots shows ripe fields, afterwards they are green; in clear the roofs are bright and grow wet within 0.4 s. Both lie at the very start of a dissolve and hardly show.
- Fields change from bare to green within wide.

## Sound

- Whole film: -20.1 LUFS, true peak -3.6 dB. Both as wanted.
- **The voices are not soft by measure.** The three calls at 13, 21 and 52 s reach -11 to -12 LUFS (momentary); the sound around them lies at about -18 to -30. The one at 21 s stands out most. They are the loudest moments of the film, louder than the thunder. If that is not wanted: lower the voices in rain_scene.js (`vol.cries`, now x .4), make only the sound of drops, pud1 and clear again (SOUND=1, no filming), and cut again (AGAIN=1).
- The thunder has no shock by measure (about -18 LUFS at the most in heavy). No click was seen in the sample steps.
- Nobody has listened.

---

Part 1 said: stills ready

# rain, part 1 (27 December)

- Commit: cfe3b492 (claude/wizardly-curie-rkbddg), nothing in it changed. The md5 in the queue (65bb71e5...) is not that of the rain.cjs on the branch (d4ca8cdc... with LF line ends); the one on the branch (19529152) was used.
- Stills: station/rain/*.jpg, nine, 3840x2160, as the script wrote them.
- Time: **1.41 s a picture** (heavy, 10 of 12 pictures). 4140 pictures = about 1 hour 40 minutes, plus the start of each shot.
- Size: 33 MB for 12 pictures, so about 11 GB for the whole film.
- Free disk: 72 GB.
- Card: NVIDIA GeForce RTX 4060 Laptop (Chrome 159, D3D11), read from WebGL in the same browser. Left alone, Chrome takes the Intel card; a small file outside the script (node -r) adds the start flag for the NVIDIA card and mutes the browser. Hidden the whole time.

## Looked at, all nine in full size

- Royal Hall with open court: yes. No house in water, on a well, a tree or another house. Nobody on a roof. No interface, no pointer, no fighting, no animal hurt.
- wide: dry. drops: first rain, thin. pud1, pud2, pud3: same place, camera not moved, puddles larger each time (pud1 has none yet).
- pud4_.95: nearer; wet ground, rings of the drops and rings at the feet of the carriers can be seen.
- clear_.95: rain over, light warmer, roofs redder, puddles bright.

## To decide before "rain: go"

1. clear_.95 is brighter than clear_.5, but only a little. Mean brightness (0 to 255): wide 89, heavy 73, clear_.5 81, clear_.95 87. "Clearly brighter" is true against heavy, hardly against clear_.5; the end is not brighter than the dry beginning.
2. pud4_.95 at zoom 2.8: the sheets are enlarged, so pixels show: stepped puddle edges and a dot pattern in the water, hard outlines on people. Less zoom at the end would soften this.

## Seen, not mended

- Many splash rings on dry ground, roofs and banners look turned on their side, with small dots beside them (pud2, pud3, pud4, heavy). In the river and in the puddles they lie flat as they should.
- In heavy, reflections of houses lie on ground that hardly looks like water (below the two houses at the river, left of the white house).
- People behind houses can look at first as if they stood on the roof: heavy (man behind the left market), clear_.95 (two behind the small house in the middle). They stand behind.
- The peepal with its round platform stands directly behind a house and seems to grow out of its roof (wide, clear). It does not touch it.
- Fields: ripe in wide, bare in all later stills.
- clear_.5 to clear_.95: a tree in front of the small house in the middle is gone, probably felled by the woodcutters. It may be seen to vanish in the film.

Not known from stills: movement, evenness of the rain, sound. Not filmed; waiting for "rain: go".
