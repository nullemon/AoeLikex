# Order 31 (31 December 2026): the new gameplay trailer, filmed on the laptop after scene 2 of The Drum

The owner about the Age of Empires gameplay trailer: *"You can see how good their gameplay trailer is compared to ours. We need to set a better standard for this."* And to the laptop's chat: film it without asking. **Copy nothing of theirs. Nothing goes to Steam before the owner's yes.** Read first: `docs/film-standard.md`, `docs/film-direction.md`.

**In one sentence:** fifty seconds, eight lands, each full to its corners and each with one thing that happens, on one piece of drum music; between them a few words.

## Rules for every picture
1. **Only the land.** No panel, no top bar, no life bars, no rings, no pointer, no names, no messages, no hint line, no numbers. A switch in the film script only; the game itself is not changed.
2. **Full to every corner.** Stop the first picture of each shot and look at the four corners: grass and nothing else for more than a sixth of the picture means: put something there (houses, fields, trees, rocks, tents, wrecks, water, people at work), or go nearer.
3. **Near enough that one sees people** (the owner, 30 December: *"zoomed out in random places, like you can't actually see character"*). Every shot ends nearer than it begins. At its end a man is at least 1/9 of the height, an elephant a quarter. A wide beginning is allowed in shots 1, 3 and 7, one second at most, then the camera goes in without a jump.
4. **Two colours one tells apart at once:** ours red and gold on the left, the others blue. Never red against red.
5. **At least 150 men in each battle shot**, both sides in order when it begins, and something is already happening in the first picture.
6. Whoever is hit falls. No caravans or oxen near a fight. No dust under feet. No flags on people, boats, animals. No holy building is attacked. No fire on stone.
7. Set the people by hand before the shot, let the game's own rules play it, film with the game's clock (`film.cjs`: every picture exactly 1/60 of a second later). 1920x1080, 60 pictures a second.

## The film: 50 seconds. One beat = half a second, cuts on strokes
| | time | what | land and hour |
|---|---|---|---|
| 1 | 0:00 to 0:04 | **Straight in.** A long line of war elephants strikes the enemy's line; men are thrown down, a gap opens. | open field, golden morning |
| words | 0:04 to 0:05.5 | LEGENDS OF INDIA, small | dark stone, one stroke |
| 2 | 0:05.5 to 0:09.5 | A great town at work: fields, wells, market, smithy, a wonder going up, fifty people who all do something. The new age runs outwards from the hall. | river land, noon |
| 3 | 0:09.5 to 0:13.5 | A fort on its hill; the army climbs the path to the gate from two sides, archers on the wall. | the hills of the Sahyadri, late light |
| words | 0:13.5 to 0:15 | the number of battles, **counted in the game before it is written** | |
| 4 | 0:15 to 0:19 | A row of gunmen fires, the front line goes down; the second row steps through the smoke. | plain, haze |
| 5 | 0:19 to 0:23 | The monsoon: rain, lightning, two armies meet in a narrow pass. | mountain pass, storm |
| words | 0:23 to 0:24.5 | FIGHT THROUGH THE MONSOON | |
| 6 | 0:24.5 to 0:28.5 | Boats: a line of them strikes the enemy's, one breaks. | broad river or coast, turquoise |
| 7 | 0:28.5 to 0:33 | Night: lanterns, torches, a camp; riders fall upon it. | night |
| words | 0:33 to 0:34.5 | the number of legends that can be played now (not those marked "Coming soon") | |
| 8 | 0:34.5 to 0:42 | **The great one.** The gun fires; the wall bulges, cracks, falls; through the gap elephants, riders, foot, a hero before them; at the end the hall falls. Three nears: gun, wall, gap. | great fort, sunset |
| end | 0:42 to 0:50 | The name on the great fort as in The Drum's last scene (until that is drawn: the present end picture) | |

Three heroes, truly different, are seen leading: in 1, 5 and 8. No name is written; the player never is the legend.

## Words
Our own letters made in Blender, gold on dark stone, as on the start screen. Large, in the middle, never over the game. At most four words a card.

## Sound
One piece from the first to the last second, made by the cloud thread to the final cut times (`tools/film/drum/gameplay_score.py`, comes when the cut stands; the drum of the trailer, faster). The game's own sounds under it, 10 dB lower, each to its own end. No voices, no shouts, no conch.

## Way
1. Build each shot as a scene script with its people, look at one full-size picture of its first and its last moment. Send me these 16 pictures: `docs/trailers/gameplay2/stills/`.
2. I write back per shot. Then film, one after the other; push each.
3. I cut, put the music under it, and check with `check_film.py`; then the owner sees the finished film. No rough cut to the owner.
4. The films `gameplay.mp4` and `features.mp4` stay where they are.
