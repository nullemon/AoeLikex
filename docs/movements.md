# Movement and work animations: rules and engine contract

Goal in the user's words: "see how attack animations look when two are fighting, everything different; how when a worker is building, cutting trees, digging the stone, how stones will decrease and disappear, or farming... use Blender to make it better, every single thing individually, one by one."
READ FIRST: the docstrings of tools/blender/pixel_art.py, people.py, core.py; js/sprites.js unitFrame/node/building; js/bits.js.
## Style (lasting rules of the user)
Modelled and posed in Blender, reduced to pixelated 1990s sprites (the existing pipeline), NOT smooth HD. Same scale, light, palette and colours as now. Units must stay easy to tell from the ground. No MakeHuman, no flat drawings, no copied art or names. Religious figures are never drawn or playable. History checked on Wikipedia first (report the links). Be very self-critical: feet planted (no sliding), weight shifting from hips, clear anticipation -> blow -> follow-through -> recovery, silhouettes readable at real size, both hands really on two-handed tools, no limb through body or weapon through ground, no popping between the last frame of one movement and the first of the next. Each unit type gets its OWN movements, not one shared swing.
## Engine contract (done by the lead, in place already)
A unit sheet has `anims` {name: [start, count]} and may have `times` {name: seconds} (set TIMES[kind] in people.py or your module). Directions 0-7.
- idle: several frames allowed, loops in 2.8 s (breathing, shifting weight, looking round; calm)
- walk: as now (feet pace tied to 8 frames; if you change the count update PACE in js/sprites.js in proportion)
- attack, attack2: two really different blows, played in turn. The blow must LAND at 0.32 s after the start (game rule, do not change); total length free from 0.55 to 0.95 s (`times`)
- guard: fighting stance between blows, loops in 1.2 s; attack must end in it and start from it
- hurt: 2-3 frames, 0.35 s: struck while on guard; shield bearers catch the blow on the shield, others flinch
- die, rot: as now (die may be improved; its last frame must match rot 0)
- villager work loops chop, mine, forage, build, hoe: 1.1 s loop, tool lands at 0.63 (chop, mine, hoe), 0.68 (build), 0.40 (forage) of it. `attack` in the villager's sheet is the axe chop used for wood; `fight` is his defence with the tool in hand.
Missing names fall back safely, so sheets can go live one at a time.
Memory: phones. A unit's sheet(s) may grow at most about 60 % in pixels; no side over 4096 (sheets.py splits). Both a mobile and a Steam version will be published, so no waste.
## Shadows and sizes (apply to every figure)
1. SHADOWS: "they don't have a shadow right under their leg, the shadow is far, it looks like the soldiers are placed out of nowhere". Fixed in pixel_art.py (touch(), render_dir, settle) and core.sprite(): contact shadow under feet/hooves/wheels, full leg shadows, soft edge. Directions rendered before this (npz files older than 24 December 2026, 14:45 UTC) MUST be rendered again before they are assembled. Every figure must use it.
2. SIZES: elephants and people were too big next to houses. SIZE in pixel_art.py is now about 14 % smaller for all people and riders, 20 % for elephants. Do not change it. Walking frames per tile (PACE in js/sprites.js) must grow in the same proportion so that feet do not slide (default 5.7 -> 6.6, horses 4.8 -> 5.6, elephants 6.3 -> 7.9): the lead changes PACE once all sheets are in; you only report if your walk's frame count changed. Loads, dropped weapons, tools and effects drawn beside people must match the new size.
3. Dust: horses, elephants and chariots should visibly raise dust when they run (natural, low, behind the hooves; more on bare earth, little on grass, splashes in the ford).
4. While at your part, look for other things that look placed, stiff, repeated or unnatural and fix them.
