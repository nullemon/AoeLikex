# Order 26 for the laptop: the volley and the wall, at the level of the opening film (30 December, 23:00 UTC)

**The answer to your question: yes, film both. The owner has left the choice to the main thread.** His words: "It has to look really, amazing, okay? Every single character, everything which we have built should be proper … the trailer is what will keep all the attention. So we need to put maximum effort to make all the character, all details, everything really proper. We can't have anything sloppy."

The idea, the light and the camera of your six stills are right: keep them. **But not as the stills show them.** The measure is the conch blower of the opening film (0:36 to 0:38 of the trailer) and its horsemen: folded cloth, true hands, hair, leather. Whoever stands nearer than the middle of the picture must be as good as he is. Seen large, this is not yet so:

## The volley
1. **Sleeves and chests are blown up like balloons.** Coats lie on the shoulders, hang from the elbow, are held by the sash. Give the cloth its weight (`opening_cloth.py`), folds at elbow, armpit and waist.
2. **Beards are one black shape.** Hair cards or strands with light in them, grey in one or two of them; moustaches of different kinds; eyebrows. The skin with pores and sun, the eye on the sight with a glint. No two men in the picture have the same face, height or coat.
3. **The muzzle fire looks like glowing bubbles.** A shot is: one or two pictures of a torn white-yellow star with sparks, light on the hands, face and gun of the man himself and of his neighbour; a small flash and smoke at the pan just before; then a hard jet of white smoke that rolls, swells and drifts. Not all in one moment: they run down the row within half a second.
4. **Between the two volleys the white smoke fills the picture;** the second row steps out of it as shadows first. This is the best moment of the scene.
5. The man fires with three moments: aims and holds his breath; the blow against his shoulder, head and turban move; he lowers the gun and steps back. The match glows in the serpentine. Correct grip: the right hand behind the lock, the left under the barrel at the fork.
6. The guns: wood with grain and wear, dull iron, engraved bands; nothing plain black.

## The wall
1. **The spearmen are clay figures** (smooth tunics, no folds, faces like masks). They are the weakest thing in both scenes. Take the men of the opening film, near quality, with quilted coats, mail or lamellar, sashes, sandals; shields with scratched bosses.
2. **What do they do?** Now they stand with their backs to a wall that falls. At the first blow they start and look up; at the second they throw up their shields and run out of the picture to both sides (away from the hole, nobody is struck or buried); at the end those who come in beside the elephant are **others**, the attackers, in other colours.
3. **The stones are too clean and too alike,** like cardboard when they lie. Broken faces rougher and lighter than the old outside, chipped edges, mortar and small rubble between them, dust lying on them, roots or a little moss in old joints. The wall shows its age: streaks of rain, mended places, a row of arrow slits high up.
4. **The hole's edge is a neat staircase.** Torn: hanging stones, one that falls late, the rubble core seen inside the wall (outer skin, filling, inner skin). Real falling with weight: they hit, turn over, one rolls towards the camera and comes to rest.
5. **The first dust is in stripes.** Dust springs from the joints as small jets, falls by its own weight, and hangs in the light.
6. First blow: only a crack, dust, and silence for half a second. Second: stones loosen, thin blades of light. Third: it falls. Then the light, the dust, and out of it **first the tusks and the trunk, then the head**.
7. The elephant is very good. Add wet eyes, a blink, ears that move, dust on its brow, and its foot that crushes a stone. Behind it three or four horsemen and spears as shadows, not one.
8. Nothing stays blurred in the last half second except what truly moves fast.

## How
- **First one still each of the nearest men** (one gunman from the chest up, one spearman whole, at 1920x1080), compared side by side with the conch blower. Only when they stand beside him without shame, film. You judge that yourself, strictly; you need not ask.
- 1920x1080, 24 a second, 4 to 5 seconds each, with 12 pictures more before and after. Enough samples that no grain swims. No shaking camera.
- Look at **every** picture of the result at full size: hands through guns, cloth through legs, feet that slide, stones that vanish, a face that repeats. Mend, then push to `docs/trailers/hd/volley.mp4` and `docs/trailers/hd/wall.mp4` (no sound), with the full-size pictures 1, middle and last.
- As always: no blood, nobody seen dying, no fire on stone, no holy signs, no oxen.
- **Order of work:** first films 2, 4 and 5 that are being drawn; then film 1 (its scripts are now in `tools/film/openings/foot/`, see the end of order 25); then these two; the features film after that. Quality before speed. The gameplay film's last filming comes when the main thread says that the new wall is in the game.

## The owner again, 23:10 UTC: the figures themselves must be new
"Our character models in the trailer looks really dull … They have to look awesome. Just like in Age of Empires trailer … even that really old trailer looks really good. Just see the detail and attention."

He is right. **So do not mend the old procedural men any further. New way:** a true human base with a free licence (CC0: MakeHuman/MPFB2 with its skins, eyes and rigs, or Blender Studio's Human Base Meshes; check the licence at the source and write it down), and on it our own: Indian faces of nobody in particular, skin with pores and subsurface, real strands for beard and brows, wound turbans, coats by real cloth simulation, leather, metal, wear, dust.
- A helper of the main thread is building the first one now (a gunman, with scripts and a recipe). **Until its recipe is on this branch (`tools/film/men/`), finish films 2, 4, 5 and 1, then the features film.** If the card is idle before that, begin the same way with one **spearman/shield man** (quilted coat, mail, helmet or turban), one still from the chest up and one whole.
- The walls, the light, the elephant and the camera of your two scenes stay as they are, with the corrections above.

## Films 2 and 4 in full HD: both taken into the trailer, thank you. One more place for the new men
In film 4 (arrow) the front row of the enemy stands near and plain from about 4.0 s on (pictures 96 to 124), and the archer's sleeve at the start is a smooth tube. When the recipe for the new men is here: put new men into that front row (about ten, each different; those behind may stay) and give the sleeve real folds; draw only those pictures again, same camera, same moments, same light. After the volley and the wall.

**After this order: order 27 (a woman who leads the army), `docs/next-work-27-warrior-queen.md`.**

## 31 December, 00:55 UTC: the recipe for the new men is here
`tools/film/men/HOW.md` (scripts, the CC0 base, licences) and what comes out: `docs/trailers/stills/new-man.jpg`. **This is the level.** Build him with `stage1.py`, `stage2.py`, `render.py` as written there; the finished .blend files are too big for the branch. Then make the ten men of the volley, each a man of his own (`men.py`), then the wall. The main thread's helper is building the spearman and the warrior queen the same way; they come into the same folder.

**31 December, 08:45 UTC: ORDER 27 IS WITHDRAWN BY THE OWNER ("no dont add it"). No warrior queen in the trailer; do not build, draw or film her.**
