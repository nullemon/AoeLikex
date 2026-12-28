# Age of India: handoff

Everything needed to continue this game with another tool, another AI assistant or a person. Written 24 December 2026.
Give the new assistant this file first, then the repository.

## Where everything is
- Repository: `nullemon/AoeLikex` on GitHub. **Branch: `claude/wizardly-curie-rkbddg`** (all current work; the default branch does not have it).
- Get it: `git clone -b claude/wizardly-curie-rkbddg https://github.com/nullemon/AoeLikex.git`
- Play it: inside the folder run `python3 -m http.server 8123`, then open `http://localhost:8123`. No build step.
- `README.md`: file by file guide. `docs/eras.md`: ages, buildings, battles and historical sources. `docs/characters.md`: planned factions, heroes, units. `docs/movements.md`: rules for animations.

## What the game is
An original real-time strategy game on Indian history, in plain HTML, CSS and JavaScript on a canvas. Gather, build, train, advance through ages, fight. Playable now:
- Open match against the computer: Ages I (600 BCE), II (Mauryan) and III (regional powers); three difficulties; three land sizes; eight side colours.
- Three battles: The Hydaspes (326 BCE), Kalinga (about 261 BCE), First Tarain (1191 CE).
- Walls, gates, two wonders (hold one for 8 minutes to win), saving, zoom, fire and ruins, blood and decay.

## The owner's rules (always keep)
1. All in-game art is modelled in **Blender** and turned into pixelated 1990s-style sprites. Not smooth or realistic HD. No MakeHuman, no flat drawings stretched into 3D. Pictures from image generators only as story pictures or design references.
2. The interface is Indian and every piece (letters, boxes, buttons, icons) is made in Blender one by one, with maximum effort. No ready-made fonts, no boxes drawn by code. It must not look AI-made, nor like a copy of Age of Empires. **Carved stone** is the chosen style, one stone for each age. The wide-screen layout is liked: do not redesign it. The phone screen needs more room for the land.
3. Religious figures are never playable and never drawn, only mentioned in narration.
4. Original art and names only. Check history, starting with Wikipedia, and note sources in `docs/eras.md`.
5. Must run on most computers and phones. **Two versions will be published separately: mobile and Steam.** Keep one shared game with separate phone and desktop layouts.
6. Each age has its own Indian building set. The game should come to cover all major battles of Indian history.
7. Burnt buildings leave remains that show what they were. Bodies bleed, become skeletons, sink into the ground and disappear.
8. Houses must look big beside people and elephants. People well proportioned, not doll-like. Units easy to tell from the ground. Colours, light and shadows must fit the map.
9. Shadows must start right under the feet.
10. The land and its small map are a rectangle, not a tilted square.
11. Be self-critical: look for weak spots without being asked, and fix them.

## How the code is laid out
- **COMPUTER FIRST (the owner, 25 December: "We can do phone version after but for now computer is main").** All effort goes into the computer version: mouse and keyboard, 1280x720 to 2560x1440. No work, drawing or long tests only for phones now; just do not break what already works there.
- **NARRATOR VOICE LOCKED (the owner, 25 December: "the naration voice is perfect!").** The voice of myvoice_first (own blend, recipe in tools/voice/tell.py) speaks every story. Its sound never changes; only the saying of names may be corrected.
- **FACES FROM REAL PICTURES (the owner, 25 December: "grab actual photo and then make 1:1 in blender high quality").** Every legend's portrait is modelled closely after the best real likeness: a painting of the own time first, else a famous old one; places after real photographs. Only references that are free to use (public domain); note each source in docs. No modern artist's work is copied.
- **STORY PAGE DECIDED (the owner, 25 December, latest word).** Our own designed page, built once in Blender: a sheet of handmade paper among Indian objects by lamplight, unlike any other game's; on it left a black ink drawing (made from our Blender scenes), right the text, written and spoken. Plain buttons below: Back, Previous, Next, Skip. Any key or click jumps to the next sentence. The style of the page and drawing the owner showed is loved ("style has to be like this"): sheet upright in the middle, large objects beside it, warm painterly light, fine black ink figures with free edges; but every object our own and Indian. The drawings are BRUSH AND INK WASH (the owner: "sumi ink style"): few strong living strokes, grey washes, much empty paper, fine lines only for face and hands; Indian subjects, no foreign signs or seals. The text writes itself in time with the voice; every paragraph has its own drawing. For every story only drawings and texts are set in. First drawing of Haldighati: Maharana Pratap on Chetak from the front, his riders behind him.
- **HEROES (the owner, 25 December).** The main characters of the campaigns glow a little (soft gold; enemy leaders dim copper). Every legend has an own, unmistakable, strong figure in the game, never a borrowed soldier's picture.
- **NO ULTRA-SHARP HEROES (the owner, 25 December: "no close up of any heroes in story, all pixelated heroes").** In the game heroes are pixelated figures; the picture at the bottom when one is selected is a pixelated bust in the same style; story pictures are black ink drawings made from our Blender models. No photo-real portraits or close-ups anywhere.
- **NOBODY "IS" A LEGEND (the owner, 26 December: "You're not becoming them, you're only playing as them. And some people might find it offensive").** No text says "You are Shivaji Maharaj", "your father", "your sword". Stories are told about the person, in the third person and past tense ("Shivaji Maharaj was about eighteen, and he held forts that belonged to the Sultan of Bijapur"). The player leads the men: short orders and "your men" are fine.
- **RESPECT IN EVERY NAME (the owner, 25 December: "not rana pratap, it should be MAHARANA PRATAP, so get the names right ... The respect they have, that we should have").** Never a bare name or a wrong title for a legend, in texts, menu, goals, unit names, voices or docs for players: Maharana Pratap, Maharana Sanga (Sangram Singh), Chhatrapati Shivaji Maharaj (before 1674 "Shivaji Maharaj"), Samrat Ashoka, Samrat Samudragupta, King Porus, Pulakeshin II, Rani Naiki Devi, Prithviraj Chauhan, Hammir Dev Chauhan, Rani Durgavati, Peshwa Bajirao, Lachit Borphukan, Rani Rudrama Devi, and so on. First mention in full, afterwards "the Maharana", "the Maharaj", "he" or "she". Opponents are named with courtesy too (the emperor Akbar, Man Singh of Amber).
- **STORIES AFTER A BATTLE: SINGLE GREAT STILL PICTURES (the owner, 25 December, after seeing the Haldighati film; replaces everything about the painted box).** No moving story, no box, no doors. Really high-quality pictures, realistic and cinematic, modelled in Blender: each comes up from dark to normal brightness and zooms out very slowly while the narrator speaks; then the next. "Simple, better, easier." No picture generators. The narrator speaks with the voice of the owner, made from their own sample at their order (the sample itself is private and not in this repository).
- **THE NARRATOR HAS NO INDIAN ACCENT (the owner, 25 December).** Calm, warm storyteller's English; the names are still said exactly right (`docs/pronunciation.md`).
- **"Leave trees as they are"** (said on 24 and again on 25 December). The tree pictures (`assets/sprites/tree*.png` and their entries in `manifest.json`) are final: no new drawing, colour, shadow, moss or foot. Do not run `tools/blender/rooted.py` or `scenery.py` on trees. The mix and places of trees in the present lands stay too.
- `js/game.js`, `map.js`, `ai.js`, `missions/`, `save.js`, `data.js`: the rules. No browser code in them, so they run in Node for tests.
- `js/render.js`, `sprites.js`, `ground.js`, `water.js`, `flora.js`, `bits.js`, `fx.js`: drawing. `ui.js`, `input.js`, `audio.js`, `title.js`, `main.js`: interface, sound, start.
- `assets/sprites/manifest.json`: where each frame lies. Magenta parts take the player's colour.
- `tools/blender/`: models and render scripts (Python: `bpy`, `pillow`, `numpy`). `core.py` base, `people.py` foot, `horse.py`/`mounted.py` riders, `elephant.py`, `kit.py` buildings, `ruin.py` collapse, `pixel_art.py` makes unit sheets, `hall.py` the stone interface, `letters.py`/`glyphs*.py` the letters.
- Make one unit: `python3 tools/blender/pixel_art.py <folder> spearman:0` for each direction 0 to 7, then `python3 tools/blender/pixel_art.py <folder> sheet:spearman`.
- The land (`js/map.js`, `shape()`): a rectangle W tiles to each side and H up and down, lying slantwise in a square grid. Battle positions are written for an old 72-tile square and moved by `O` in `missions/`. Always add `O` to a fixed position.

## Tests
From the project folder:
- `node tools/tests/open_match.mjs 100 3 900` (land size, seed, seconds): computer against computer, also checks saving.
- `node tools/tests/tarain.mjs standard hold 1 2 3` (also `wings`, `charge`), `node tools/tests/hydaspes.mjs standard 1`, `node tools/tests/kalinga.mjs standard 1`: a simple practice player fights the battles.
- `SHOTS=./ node tools/tests/screenshot.cjs all 1440 810 "app.size=100"`: a picture of the running game; needs Playwright and the server on port 8123.
- Results on 24 December: Hydaspes Easy 2 of 2 won, Standard 1 of 4, Hard 1 of 3. Kalinga Standard 8 of 9, Hard 1 of 3. Tarain, after the fix (a rush off your ground brings the whole Ghurid army on you before the clans arrive): Standard charge 0 of 6, hold 3 of 6, hold and then ride round them with the wings 5 of 6; Easy wings 6 of 6; Hard wings 3 of 6. The practice player is simple, and these are small samples.

## Being worked on when this was written (not finished)
Parts of this may already be in the branch: look at the latest commits first.
| Work | Aim | Main files |
|---|---|---|
| Foot soldiers | Two different attacks each, fighting stance, reaction when hit, living idle | `people.py`, `moves_foot.py` |
| Villager | Separate chopping, digging, hoeing, reaping, building, carrying | `moves_villager.py` |
| Horsemen | True gallop, two attacks, heavy falls | `horse.py`, `mounted.py`, `moves_horse.py` |
| Elephants and chariots | Tusk and trunk attacks, heavy walk, turning wheels | `elephant.py`, `moves_elephant.py` |
| Moss and age on walls and houses | Grows by the minute, slower in dry land, a little faster in rain; mending or a new age makes clean; old forts begin aged (`AGED` in `js/weathering.js`). A building modelled anew needs its sheet again, else its moss stays away | `grow.py` |
| Resources used up | Trees fall and leave stumps; stone, iron and fruit shrink; crops grow and are reaped | `stages.py`, `scenery.py` |
| Buildings rising | True stages with bamboo scaffolding instead of a cut-off picture | `rise.py` |
| Effects and sounds | Sparks, blood by weapon, chips, dust behind horses, a sound for each weapon and tool | `bits.py`, `js/bits.js`, `js/audio.js` |
| Interface | More land visible on phones, small build buttons with a tooltip, rectangular carved map frame, buttons for land size and colour on the title | `hall.py`, `css/game.css`, `index.html`, `js/ui.js` |
| Music | Ancient Indian instruments; changes for title, start, mid game, tension, battle, near the end, victory, defeat | `js/music.js`, `assets/music/`, `tools/music/` |

Notes for finishing these:
- The new shadows and smaller sizes are in `pixel_art.py`, but show in the game only for sheets rendered again after 24 December 14:45 UTC. **Every unit must be rendered again.**
- After that, raise `PACE` in `js/sprites.js` so feet do not slide: default 5.7 to 6.6, horses 4.8 to 5.6, elephants 6.3 to 7.9.
- The game already accepts the new animation names (`guard`, `attack2`, `hurt`, `hoe`, `fight`, longer `idle`); a missing one falls back to the old picture.
- The title buttons need `data-size` = 100, 128 or 152 and `data-colour` = 0 to 7; `js/main.js` already listens for them.
- The owner asked to be shown moving pictures (GIF) of the new attacks when ready, and to hear the music.

## Opening, start screen, credits (owner, 24 December)
The owner wants an intro, a start screen and credits "in Blender to max quality", in the class of the great strategy games, but Indian and our own. Only here pictures are full-resolution renders; inside a match everything stays pixel sprites. This replaces the earlier wish to leave the start screen as it is; the set-up panel keeps its layout and buttons stay plain. Work goes scene by scene: drafts first, finals after they are approved. The credits name the maker as "Juke" (the owner's choice) and no other person.

## Campaigns (owner, 24 December)
- **You always fight as Indians.** Against a force from outside, you are the Indian side. When both sides are Indian, you are the legend whose campaign it is. Owner, 25 December 2026: in time every Indian kingdom gets its own campaign, **the Mughals included**; the sides of battles we already have change for that (`docs/campaigns.md`, 4a).
- **One campaign per legend, from his or her first battle to the last**, chapter after chapter: Maharana Pratap, Shivaji and all the others, from ancient India to the 18th century.
- **You fight to win.** You can win a battle that was lost in history. Afterwards the game always tells what really happened: who won, who fell, what followed, and what is doubtful.
- Every royal house and every enemy has its own flag. Where no flag is known for certain, ours is a design made from the coins, seals or emblems of that house, and the notes say so.
- Nobody is written as simply the villain. Religious teachers are never playable or drawn.
- The plan of all campaigns: `docs/campaigns.md`.
- **Every battle opens with a village (owner, 26 December 2026).** "We will start with some resources and some villagers … we don't exactly have a very big army from the start. We need to build one." A battle gets `village: { at, guard, folk, … }` and `js/missions/village.js` lays out hall, villagers, goods and a small guard, holds the battle's own clock until the time of grace is over or the player presses "The army is ready", and lets villagers of the country join. Doing nothing must never win, on any level. Plan, the list of all 69 battles and what is done: `docs/campaign-start.md`. Counting: `node tools/tests/village.mjs <battle> all good 1 2 3 4 5 6` and `... all idle 1 2`.

**How to add a chapter.** The list for the menu is `js/campaigns.js`; the battles of a legend are in `js/missions/<legend>.js`, fetched only when he or she is chosen.
1. In `js/campaigns.js`, add `{ id, title, place, year }` to the legend's `chapters`, in the order of the life. Never change an `id` later: saved games and progress use it. For a new legend add an entry (`id` is the file name, `legend` the short name, `age`, `flag`, `face`). List only what can be played: whatever is listed is shown. A chapter can later be put in front of others: whoever has won those keeps them open. Where a legend has several campaigns, give the first chapter of each `part: '<name>'`.
2. In the legend's file, `export const <id> = { names, flags, land, story, hint, setup(g), judge(g), tasks(g), truth, ending(g) }`. `story` is told before the battle; `truth`, what really happened, after it, won or lost; `ending` gives the heading and a sentence. Side 0 is the player, always the Indian side.
3. Build it from `js/missions/kit.js`: `put`, `raise`, `clear` for the field, `waves`, `ambush`, `hunt`, `station` and `guard` for the enemy, `hold`, `escort`, `fort` and `taken`, `retreat`, `hero` for the goals, and `night(g)` or `storm(g)` for the sky. Everything that changes lives in `g.task`, so it is saved. Add `O` to every fixed position.
4. Run `node tools/tests/campaign.mjs` (list, progress, saving, blocks) and `SHOTS=./ node tools/tests/campaign_screens.cjs` (the pages at four sizes). For a battle test, `await summon('<id>')` before `new Game({ mission: '<id>' })`.
5. The Prithviraj chapters show four more tools: `notrain: true` (nobody can be trained), `rings(g)` (a circle of flowers round a point, `[{ x, y, r }]`), `land.sights` (wells, carts, animals at chosen places) and `breath` on a unit (a second bar over the men, Second Tarain). Practice players that win and lose: `node tools/tests/prithviraj.mjs <chapter> <level> <good|bad> <seed>` (it also saves and loads in the middle), pictures: `tools/tests/prithviraj_screens.cjs`.

## The four ages (owner, 24 December)
A match climbs through four ages, as in the great strategy games. The owner chose short names that everyone can say:

| Age | Name | Meaning | Look | Files |
|---|---|---|---|---|
| I | Gram Age | village | mud, bamboo, thatch (c. 600-320 BCE) | no ending |
| II | Nagar Age | city | timber, brick, tile (320 BCE-550 CE) | `_a2` |
| III | Kila Age | fort | carved stone (550-1200) | `_a3` |
| IV | Shahi Age | royal | red sandstone, white marble (1200-1707) | `_a4` |

- Every building needs, in every age: its own look, building stages (`rise.py`), two damaged states (`hurt.py`), collapse and ruin (`ruin.py`).
- Age IV is in the rules, but closed until its buildings are ready: then set `AGE_MAX = 4` in `js/data.js` and add its picture to the start screen.
- *Kila* and *Shahi* came into Indian languages through Persian, so *Kila* is younger than the start of its age. It is a name, not a claim about the time.

## Music (owner, 24 December)
- The owner wants a nostalgic opening, heard before a match begins, that sounds like **ancient India**: one tune over a drone, slides, drum cycles, no chords and no film-score harmony.
- `OPENINGS` in `js/music.js`: `banners` (the owner's favourite) starts every time the menu is reached; whoever stays hears `tuskers`, `court`, `ganga`, `evening`, `ages` after it.
- The tune of `ganga` (`TUNE` and `REPLY`) returns in `start` and `victory`.
- The owner found the first strong versions too heavy on drums: `Song.drum` holds the skins down, quiet passages have none, and the tune always stands in front.
- Try a piece without touching the game: `MUSIC_OUT=<folder> python3 tools/music/compose.py evening`.

- **Villagers' sheets:** never run `pixel_art.py ... sheet:villager` or `sheet:villagerw` again: it would drop the hunting movements. Use `moves_villager.py <folder r> add:<who>:<folder with the bow frames>`.

- **Towers and halls** (`reach`, `volley` in `js/data.js`): range from the walls 7, 7.5, 8, 9 tiles for a tower by age, arrows 1, 2, 2, 3. The ring of marigolds (`reach()` in `js/bits.js`) shows it when a tower is chosen or about to be placed.
- **Battles of a campaign** (as in `js/missions/pratap.js`): land options `grow, earth, keep, starts, roads, soil, woods`; tasks `{text, bar, bad}`; buttons through `acts`/`act`; `hunt(want, within)` and `leave` in `js/missions/kit.js`; `flees` as a number, `unarmed`, and `sight` for stand-in pictures. Tests `tools/tests/pratap*.`

- **Owner's wish, 24 December:** the town ages. Algae and moss grow on walls minute by minute, a little on houses too (`js/weathering.js`); weather with rain and storm (`js/weather.js`): water runs off roofs, small puddles one can walk through, seen on land and buildings but never hiding the people. Only looks, no influence on play.

- **Weather** (`js/weather.js`): the course is worked out from the seed and the clock alone (`Sky`), so nothing about it is saved. Open matches: dry 12 to 28 minutes, rain 16 to 30, the first after 6 to 13. A battle says `weather: 'fair' | 'hot' | 'haze' | 'monsoon'` in its data (none: fair), or gives `storm(g)` as the Hydaspes does. Others read `app.weather.rain, wind, storm, wet, pool, run, cloud`. `app.weather.forced = [cloud, wind, rain, storm]` and `soaked = {wet, pool, run}` set it by hand for a picture. Switch: "Weather" in the pause menu. No flash and little movement where the system asks for reduced motion.
- **Puddles** (`js/puddles.js`): cut per pixel from `survey()` in `js/ground.js`, in pieces of 256 map pixels, about 2.5 ms of work in a frame. The sky in them is `weather_mirror.png`. Its sun is one value for all pieces (`this.sun`); a piece mirrored under another sun is done again at once, or a straight seam shows.
- **Improvements to buy** (`js/improve.js`, basis and prices in `docs/improvements.md`, pictures `tools/blender/gains.py`, test `tools/tests/improve.mjs`): ten, open matches only. They stand in a building's queue like a soldier; what a side has is in `player.known`. Use `range()`, `health()`, `force()`, `load()`, `pace()` from there instead of the bare numbers. The rival buys by `gains`, `gainRest`, `gainMen` in `js/ai.js`; on Easy none before 20:30.
- **People, houses, watchtower, build times** (26 December, test `tools/tests/people.mjs`, and `people.mjs ai`): an open match holds 100, 125, 150, 200 people by age (`POP_AGE` in `js/data.js`), 250 after the improvement Great Capital (`capital` in `js/improve.js`, Royal Hall, Shahi Age); `popMostOf()` in `js/game.js` is the one place that says so, and battles keep `mission.most`. Room still comes from houses and the hall. `time` of a building is what ONE worker needs; n workers are n times as fast (also mending and walls), and the panel says "Built in 0:42, 3 workers" (`timeLeft()`). Battles keep the old, shorter times (`BATTLE_TIME`), so that no battle changes. One-worker times are the old build times (house 16 s, storehouse 22, field 14, barracks 35, Archer Tower 35, hall 90; new: Watchtower 10), and the computer sends one builder (four to a wonder: `build()` in `js/ai.js`), because larger crews cost more in walking than they saved. So the open match gathers as before; what is new is only that more workers build faster. The Watchtower (`lookout`, one tile, `watch: true`, `lowly: true`) only sees: `lookouts()` in `js/game.js` gives a `sighted` event when soldiers come into its sight after 40 calm seconds; `js/main.js` shows a notice, a mark on the small map and plays the soft horn (`lookout` in `js/audio.js`, never the conch). `lowly` buildings are attacked last, do not count for victory and do not stretch the computer's wall. The tower that shoots is called Archer Tower for players (its id stays `tower`). Its man on top is drawn by `lookout()` in `js/towermen.js` from the archers' pictures; `WATCH` there and `STAND` in `tools/blender/lookout.py` must agree.
- **Nobody is pushed by his own** (26 December, the owner: "like it's a spring. Shouldn't happen"; `js/room.js`, test `tools/tests/press.mjs`): who walks steers past the others and slows down behind them, who stands keeps his place, who arrives or begins to work takes free ground beside the others, and of two on one point the later one takes a step. Only enemies still press each other apart (`separate()` in `js/game.js`).
- **Wet buildings:** `S/light.sh python3 tools/blender/soak.py <out> <building>` for each new or changed building, then `soak.py <out> pack`; it makes `wet_<building>.png` and the places where water runs off (`wet.json`). A building without one is darkened by code and sheds no water. Wet stone, tile and plaster get darker, with a few small dull glints, never paler than dry (it looked like frost); only the thatch of Age 1 takes a pale shine. From the eaves fall single small grey drops, half seen, with gaps, and a thin broken thread at one or two places in heavy rain; never a line from roof to ground (the owner saw chains). Only these places again: `soak.py <out> <building> eaves`. Drops, splashes, beads, sky: `tools/blender/weather.py`.

## Sounds (recorded, December 2026)
- `python3 tools/sound/install.py <folder with effects/ and music/>` puts recorded takes into `assets/sound` and pieces into `assets/music`, measures them and writes `js/takes.js` and `pieces.json`. Sources and licences: `docs/sound-sources.md`. Only public domain or CC0.
- `js/audio.js`: `LEVEL` says how loud each sound is in the game, whatever the file's own loudness; `BEDS` the soft backgrounds, which come and go. The sounds made in code stand in until a file is there; `death`, `ballhit`, `egret` and `kite` are always made in code.
- `js/around.js`: what is heard around the things in view (village, market, fire, rain, thunder, horses, elephants, gates). `js/life.js`: wind, river, crickets, wild animals.
- Rain and thunder are made by `tools/sound/rain.py` (called by `install.py`): four soft layers of 43, 31, 37 and 29 s, each played twice at slightly different speeds, so a rain of half an hour does not come round. They follow `app.weather` (rain, wind, run); `onThunder(far, delay)` brings the thunder, duller and softer the farther. Rain: the first version, the owner's choice, not to be changed any more. The same holds for the thunder and the gurgling (`rain_drops`), their levels and their way through the mixer.
- Effects are fetched when a match begins, animals when the first of their kind calls. Nothing of it on the start screen but the first piece of music.
- Music (`js/music.js`): calm pieces by the age of the realm, in a campaign with the tune of its legend first (`TUNE`: a new campaign needs a line there, or its house); battle pieces take turns; `sign('age_kila')` plays a short signal over the music; after a chapter `chapter_won` or `chapter_lost`, then `story_calm` or `story_sad` (`SAD`).
- **For the opening film and the credits:** `await app.music.film('intro', 'title')` plays the piece once and gives back the moment it begins on the clock `app.audio.ctx.currentTime` (null if sound or music is off); `'title'` is what follows. `app.music.film(null)` ends it and goes to the menu's music.
- The owner has judged rain, thunder and gurgling by ear; all other levels were set by measuring only. New sounds must not ring like glass or metal unless they are metal.
- Voices: `LOUD` in `js/cries.js` (answer, cry, roar, far), and 3 dB more at `out` in `js/audio.js`. Measured with rain, music and a fight of 54 against 54: an answer lifts the whole mix by 9 dB over rain and a calm piece, shouts stand about 3 dB over fight and music.
- Attack alarm (`alarm`): a single conch call, calculated by our own `tools/sound/conch.py` since 27 December ("Our new one is fine its good!"; it replaced the recording of 25 December together with the page Licences). Its sound must not be changed; how loud it is: `alarm` in `js/audio.js` and the bar in the menu. It is played for attacks only. The recording is CC BY 2.5: the page Menu, Licences (`js/licences.js`) must stay.
- Memory: unpacked sound is ten times its file, so it is kept under 120 MB (phones 70); usual in a match is about 45. `ROOM` in `js/audio.js` is the budget: the take heard longest ago is put away first, those under 0.1 MB and one take of every kind stay, the files stay and a take is back within some milliseconds; `js/cries.js` does the same for the words. Music (`js/tune.js`) is never unpacked as a whole: the MP3 is cut at its frames into bodies of 6 s that overlap by 5 ms, the same to the sample as the whole piece. A new piece needs nothing but its LAME/Lavc header; what cannot be cut is unpacked as a whole. Anything else that holds sound should push a function giving its bytes into `app.audio.others`.
- Check: `node tools/tests/sound.cjs` (or `sound.cjs phone`) with the server running: also how many MB are held. `node tools/tests/tune.cjs [48000|44100] [pieces]`: is the music in bodies the same as the whole piece?

- **Owner's verdict on the drafts, 24 December.** Start screen: composition good, but the graphics must be a lot better, "many aspects look very AI". Credits: no words about tools, sources or technique, only "A game by Juke"; the night city must be as realistic as Blender allows. Intro: no slideshow of moving layers; true animation frame by frame, simulated flags, animals that walk with weight. One scene at a time, each shown and approved before the next. Licence notes go into `docs/licences.md`, not on the screen.

- **Trees:** the owner decided on 24 December that peepal and banyan can be cut like all other trees. Do not protect them.

- **Wishes of 24 December, evening:** rain lasts 15 to 30 minutes, puddles reflect the cloudy sky, soft rain sound, gentle lightning about every 1 to 2 minutes in storms with thunder after it. Everything pixelated but sharp, not blurry (carvings: `tools/blender/crisp.py`, originals in git before 129fb8a). After every chapter an illustrated story with a narrator, pictures made in Blender, historically accurate. The owner's other account writes the texts (two work packs: `writing/*.json`, `writing/endings/*.json`); do not write those here.

## Pictures in memory, and updates
- A sprite sheet is never unpacked by the browser: `js/sheets.js` keeps it as it is in the file, one byte a point with its list of colours. Only single frames become pictures. `Sprites.attend(game)` looks round once a second: who is in the match or in training has his sheets at hand; what nobody needs for 45 seconds (`REST`) is put away; all single frames together stay under 56 MB (`ROOM`). So a new unit or building needs nothing but its line in the manifest. Sheets must stay PNG with at most 256 colours (others work, but take four times the room).
- Sheets are unpacked on a second thread (`js/unfold.js`), here only when there is none. Those of an enemy's great machine are kept only while it is seen or something of the player's is near, and three minutes longer (`js/nearby.js`). Whoever appears before his sheets are there stands as in his portrait until they are (`meanwhile`). Check: `node tools/tests/greatsheets.cjs`.
- Cloths of buildings in the player's colour are a layer of their own (`js/cloths.js`, `docs/cloths.md`); there is none yet.
- To draw a frame ask `sprites.tintFrame`, `sprites.plain` or `sprites.sheet(file)`; each gives null while the sheet is on its way. `sprites.raw` holds only land, trees and sights.
- **Before each release (each push) run `python3 tools/stamp.py`** and commit what it writes (`index.html`, sometimes `css/`). It gives every file a version mark (`?v=...`) made from its content, so after an update a browser gets the whole new game and nothing that stayed the same twice. Folders in `assets/` have one mark each, scripts and the files in `assets/sprites` one of their own. Forgetting it breaks nothing at home (there every script is asked for anew), but players could keep an old file for some minutes. `python3 tools/stamp.py --check` says whether it is needed. The page asks the server only whether it is itself still the newest and loads itself once more if not.
- Whatever a script loads from `assets/` must go through `js/fresh.js`: `freshJson`, `freshImage`, `fresh`, or `stamped(address)` for `new Image()`, `<img>` and a plain `fetch`.
- Phones and small computers (`LEAN` in `js/sheets.js`: a finger as pointer, or 4 GB at most) keep less: pictures made from sheets go after 20 s instead of 45, sheets of animals that the land does not have go too, fewer pieces of painted ground wait outside the view. Everywhere: the wet films of houses go when they were dry for a minute, the stone of an age gone by goes, the raw pictures of the ground go once `js/ground.js` has read them. Trees are never let go.
- A saved game that cannot be opened is put aside, not deleted (`aside` in `js/save.js`).
- Places to save: five for the player (`PLACES` in `js/save.js`, packed, about 20 000 letters each) and two that the game writes itself (`storeAuto`): `auto`, every minute, as plain text, and `before`, the last game of the match before that one; every save carries the mark of its match (`match`). The list is `savesPanel` in `js/ui.js`. Plain text is still read in every place, so tests may put a saved game there as it is.
- Check: `node tools/tests/memory.cjs`.

## Known weak spots
- The computer walls its town on Standard and Hard (`js/rampart.js`), builds wonders and marches on the player's. In about a quarter of computer-against-computer matches one side is still wiped out before 1300 s. Easy sends bigger waves than before: somebody should feel whether it is still easy.
- People walk through cattle in the rules; only the drawing steps round them. Gates of the first three ages have no shadow on the ground.
- The Chola guard's spear vanishes in 3 frames seen head-on.
- On phones the build row must be scrolled.
- Never tried in Safari, Firefox or on a real phone.
- Saves made before the rectangular land do not load.

## Next, after the table above
1. More Age III battles.
2. Age IV (sultanates, Vijayanagara, Mughals), then Age V (Marathas, Sikhs, British period), each with buildings, soldiers and battles. Check dates and facts before building.
3. A market, and factions with their own bonuses.
4. The separate mobile and Steam versions.

## Look (owner, 24 December)
- "Some stuff often looks better when it's simple": ornament belongs to the great frames (beam, pillars, procession). Everything that is pressed is a plain stone rim round a dark slab, gold when chosen (`frame()` in `hall.py`).
- The first screen and Age II are light sandstone. Words stand on dark slabs, never on the light stone.
- Headings and buttons use our stone-cut capitals (`glyphs_title.py`); the name of the game and the banners are solid ridged gold (`letters.py`), centred by eye, with a cast shadow.

## Animals (owner, 24 December)
- **Quality (owner, 24 December): "they look fake, their legs look weird when they run".** The first animals (tubes and eggs, invented running poses) are rejected. Each is rebuilt one by one like the horse: a real skeleton, muscles fused into one skin that bends at the joints, footfalls from real gaits. An animal goes into the game only after its walk and run have been watched as a moving picture.
- **The new chital stag is approved (owner: "Stag is good")** and is the model for all others: `tools/blender/beasts.py`, `moves_beasts.py`, `beasts_look.py`. One by one, each shown as a moving picture before the next is begun. Order: cow and ox, hind, buffalo, goat, sheep, dog, langur, blackbuck, birds.
- **Sacred animals are never harmed**: cow, ox, bull, buffalo, peacock and peahen, langur; and, to be on the safe side, blackbuck, dog and the wild birds. Nobody can select, attack, hunt or eat them, neither the player nor the computer. No beef, no cattle or cowhide for sale, no dead cow or peacock anywhere. They run from a fight and are never hit.
- **Other animals may be food**, as the owner said: deer (chital, the spotted deer, not the blackbuck), sheep, goats, hens.
- Oxen that draw a cannon or cart are never killed: they are led or run away. Horses and elephants of an army are soldiers and can fall in battle.
- `tools/blender/life.py` makes the pictures (`assets/sprites/life.json`, `life_*.png`), `js/life.js` lets them graze, walk, fly and scatter. They are only for the eye and ear: rules and saves know nothing of them. An animal without pictures simply stays away.
- Their calls are in `js/audio.js`: soft, only near the view, silent in a fight, quieter than voices.

## Voices (added)
- Half of the villagers are women (`woman()` in `js/data.js`: odd id). They have their own sheet, `villagerw`, and their own voices: files are named `<word>_<person><take>.mp3`, and the women are `girl`, `wife` and `granny`. A voice must always fit the person who is seen.

- `js/cries.js`, `tools/voice/shout.py`, `assets/voice`: shouts in battle and answers to orders, in Sanskrit, Hindavi, Tamil, Persian or Greek. The Hindavi lines were heard and approved by the owner (25 December): a village man says *jaata hoon*, a woman *jaati hoon*; kings and nobles never say *jo hukum*. Sources in `docs/eras.md`.
- The owner's wishes: no words on the screen; one unit clicked alone says nothing; of a chosen group one speaks; of units sent, one speaks: the highest in rank (kings first, then the strongest).
- `tools/tests/tarain.mjs` plays nothing unless it is told how: `standard hold 1 2`.

## Real places (owner, 25 December)
Every map follows the real place: geography, rivers, hills, roads, and the plan of the towns and forts as they were at that time. Gold, stone and the like may be placed freely. The land comes from measured heights (`tools/geo/`), the sources and the honest list "real / squeezed / guessed / free" are in `docs/places/<battle>.md`. Rain: the first version, the owner's choice, not to be changed any more. The new voices are kept (owner, 25 December).

## SPACE (the owner, 25 December, about the picture of Three Kings: "a little too crowded")
"Keep the maps really large, not super large so that it is hard to go here and there, just large. Including the city: properly sized, not too crowded. If we train soldiers there must be space to see them. And we can select up to 60 or 80 soldiers in one go."
- A battle land is `"size": [78, 90]` in the recipe (110 by 127 tiles), not the old [60, 70]. A walk from one's own town to the first enemy stays under about 60 to 75 seconds for foot soldiers; if more, start the armies nearer, do not shrink the land.
- In every town and fort: main streets at least 4 tiles wide, lanes at least 2, one open square of at least 10 by 10 tiles, 5 free tiles before every gate on both sides, a free drill ground of at least 8 by 8 tiles beside the barracks, archery yard, stable and stockade. No roof hides a street where soldiers walk or fight.
- When a town looks too full: make the walls longer first, then take houses out. Fewer houses with room are better than many without.
- 80 soldiers must stand inside the walls and be seen one by one, and 80 against 80 must find room on every field.
- Test: put 80 soldiers in the town square and before the gate, take a picture on computer and phone, look at it honestly.
- Trees stay as they are (the usual rule): more land gets more of the present woods in the same mix, no tree picture changes.

## Owner, 26 December 2026: the true story tells the truth
In a battle a named person is wounded and carried away, never killed; the true story afterwards says plainly who died, and names the different opinions of historians. The Old Queen (Chandupatla) keeps its text. Looked through on that day: the 65 true stories of the game as it is online follow this already.

The rules of 27 December for battles, houses, ages and the mouse stand at the end of `tools/BUILDERS.md`.
