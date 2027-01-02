# Order 33: trailer 8, "How many men does it take to build an empire?" (2 January 2027)

The owner's own script. Trailers 1 to 7 stay as they are. Read `docs/film-standard.md` and `docs/film-direction.md` first.
1920x1080, **24 pictures a second**, one beat = 12 pictures. The lead (branch `claude/festive-fermat-utoqjp`) cuts, makes voice, music and words. The helpers deliver clean clips.

## The film

| Time | Picture | Voice | From |
|---|---|---|---|
| 0:00 to 0:05 | Black, wind, one axe stroke. A villager cuts a tree, one carries stone, a farmer plants | How many men does it take to build an empire? | A |
| 0:05 to 0:10 | A small settlement at sunrise, a handful of soldiers. First war drum | You'll start with a handful. | A |
| 0:10 to 0:16 | The same place grows: fence, stone wall, city, towers | Give them a home. Give them a purpose. Give them something worth defending. | A |
| 0:16 to 0:21 | Silence. A scout on a hill; behind him thousands come out of the morning mist. A burning arrow flies to the settlement | Because sooner or later... someone will come to take it. | C |
| 0:21 to 0:24 | Black, words: 326 BCE - 1737 CE / OVER 2,000 YEARS OF INDIAN HISTORY | | lead |
| 0:24 to 0:42 | **The signature scene.** One camera that does not move, over one battlefield. Six drum strokes, each changes the century (see B) | Command the armies of ancient India. Raise fortresses that withstand centuries. Or bring them down in a single afternoon. | B |
| 0:42 to 0:49 | The camera rises from the field into the real game; then a fast montage of real play | Every village. Every soldier. Every decision. Yours. | B, A |
| 0:49 to 0:56 | Five rulers with their armies: Samrat Ashoka, Krishnadevaraya, Maharana Pratap, Chhatrapati Shivaji Maharaj, Peshwa Bajirao | These were the men who shaped India. | A |
| 0:56 to 1:01 | Two armies run at each other. Just before they meet: silence | But what would you have done differently? | C |
| 1:01 to 1:05 | They meet. Words: 16 LEGENDS / 69 HISTORICAL BATTLES | | C, lead |
| 1:05 to 1:12 | LEGENDS OF INDIA / A HISTORICAL REAL-TIME STRATEGY GAME / COMING SOON / WISHLIST NOW ON STEAM | Legends of India. | lead |

Changed against the script, because it must be true: the years (the game runs from 326 BCE to 1737 CE); Rajaraja Chola is not in the game, so Krishnadevaraya stands for the south.

## Rules for every picture
- No letters, no panel, no life bars, no rings, no pointer (one exception: A8). No flags on heroes, no holy building attacked, no fire on stone, whoever is hit falls, nobody slides, no blood.
- Warm gold for ours, cold blue-grey for the others. People near enough to see (`film-direction.md`).
- Look at your pictures at full size, first, middle and last, and be strict: would a stranger call it beautiful? Mend before you deliver. One weak clip less is better than one weak clip more.
- Each clip: H.264, crf 10, yuv420p, bt709, no sound, **12 pictures of handle before and after** the length given. Put it in `docs/trailers/drum/v8/<name>.mp4` with one contact sheet `<name>.jpg`; your scripts in `tools/film/drum/v8/`. Write names, lengths, and at which picture each stroke or hit falls into `docs/threads/trailer8-<letter>.md`.
- First a still of every shot (push them), then the clips. Push after each finished clip: the lead cuts while you work. Aim to have all within about two hours; if time runs short, deliver the first ones in the list.

## A: the real game (branch `claude/loi-trailer8-a`)
Tool: `tools/film/gameplay2/` (`HOW.md`, `film.cjs`, `kit.js`, `shot1.js` to `shot8.js`), also `tools/film/features/`. Without `--gpu` it works here, 0.6 to 1.5 s a picture. It films at 60 a second: film at 24.
1. `a1_tree` 3 s: a villager cuts a tree, as near as the pictures stay sharp; the axe falls on a beat; the tree falls at the end if it can. `a2_stone` 2 s: one carries stone to the storehouse. `a3_farm` 2.5 s: a farmer in a young field. Early morning light in all three.
2. `a4_dawn` 5 s: two or three wooden houses, smoke, people at work, five soldiers on guard. Slow move nearer. Quiet.
3. `a5_grow` 7 s: **the camera of the end of a4, unmoved**; on the strokes at 0, 2 and 4 s the place is larger: fence and more houses; stone wall and town; towers, wonder or great hall, crowds. Not a hard cut: each building rises or the change runs outwards from the middle in half a second.
4. `a6_1` to `a6_8`, 1.5 s each, something happens in each: gathering; building; a new age or improvement running through a town; soldiers coming out of the barracks; riders who fall on a flank; elephants who break a line; a great gun that brings down a fort wall; a battle on the widest scale. Shots that exist may be filmed anew from another place.
5. `a7_ashoka` (Kalinga), `a7_krishna` (Raichur), `a7_pratap` (Haldighati), `a7_shivaji` (a hill fort), `a7_bajirao` (riders): 2.5 s each. The ruler's own figure near, at the head of the army, on the land of his battle. The name will stand in the lower third: keep it calm there.
6. `a8_play` 5 s: begins near on a fort wall full of smoke after a gun's shot and rises to the ordinary view of a player; in the last 2 s the real panel of the game slides in. The signature scene of B ends in smoke and goes over into this.
7. If time is left: `a9_haldighati` 4 s: three thousand against ten thousand, seen as a small army on one side and a very large one on the other.

## B: one field, two thousand years (branch `claude/loi-trailer8-b`)
Blender as a Python module (`bpy==5.3.1`, Python 3.13 or what it wants). Figures: `tools/film/drum/host.py` (foot, horses, elephants), `field.py` (air, grass, `Host`), `v6/ridge.py` (an army on a ridge, a good pattern), `fort.py`; weapons, chariots, guns and machines: `tools/blender/` (`siege*.py`, `gunpowder.py`, `story_kalinga.py`, `opening_*.py`). Set-up: `. tools/film/drum/v8/setup/setup.sh /some/work/folder`.
One camera, low behind and above a commander who stands on a rise at the edge of the picture and looks over a wide plain. **The camera, the hill line and the river never move for 18 s.** Strokes at 0, 3, 6, 9, 12 and 15 s. At each stroke a wave of dust and light runs over the field from the drum's side in half a second, and behind it stands the next century. The commander changes too (clothes, arms).
1. 326 BCE: foot with bows and long shields, chariots. 2. War elephants in a line. 3. Riders in mail charge through dust. 4. A great stone fortress has grown on the hill, siege machines before it, arrows darken the sky. 5. Rows of matchlock men fire, smoke. 6. Guns fire; the wall of the fortress breaks and falls. In the last 1.5 s the camera rises at last, steeply, and everything goes into smoke and dust (over into A8).
Light also passes: dawn, morning, noon, late afternoon, evening haze, sunset.
Save time: the land is drawn once per light as a still picture with depth, and only figures move; every second picture with interpolation between (`v6/film.py` `grass`); few samples and denoising. Push the set and one still per century first, and tell the lead: the lead can render a part on its own computer.

## C: they come (branch `claude/loi-trailer8-c`)
Same tools as B.
1. `c1_scout` 3.5 s: cold morning. A lone rider on a hill, dark against the mist, his horse moves its head. Then shapes in the mist behind him: ranks over ranks, banners without signs, elephants; the mist opens and there is no end to them. Camera: a slow push.
2. `c2_arrow` 2 s: a burning arrow flies, the camera flies with it, below lies a small wooden settlement in the dawn; it comes down towards us and the picture goes black at the hit.
3. `c3_charge` 5 s: two armies seen from the side and a little above, they run at each other, faster and faster; cuts nearer allowed (wide, feet and hooves, faces and spears). The last picture is the moment before they touch.
4. `c4_meet` 2.5 s: they meet; dust and light cover everything.

Finished scenes of the older trailers (elephant, riders, guns, wall, flag): branch `claude/wizardly-curie-rkbddg`, `docs/trailers/drum/kit/` with `READ-ME.md`. Look at them for the quality that is wanted (`git show origin/claude/wizardly-curie-rkbddg:docs/trailers/drum/kit/08m.mp4 > x.mp4`).
