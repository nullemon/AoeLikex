# Figures: notes for the builders (second figure session: Lachit Borphukan, Maharaja Marthanda Varma)

One line per finished figure: what its entry in `js/data.js` and the rest need. The figure artist changes no `js/` file.
A unit shows its own figure as soon as `assets/sprites/manifest.json` has an entry under its key; the `art` stand-in in `js/data.js` may stay (it still gives the pace of the walk, see PACE).
After a merge run `python3 tools/stamp.py` (the figure branch does not run it, so that `index.html` stays untouched here).
Heroes glow by the game itself (`js/glow.js`: every unit with `hero: true`, gold for the player, copper for the enemy): nothing of it is in the sheets, and nothing is needed but `hero: true`.
Busts for the bottom of the screen are not made here.
The other figure session writes its own `docs/figures/NOTES.md` on `claude/figures-1`: when both are merged the two files must be joined (this one has only the two campaigns below).

Make one again: `python3 tools/blender/footheroes.py <out> <key>:<0..7>` (riders: `heroes.py`; guns and the powder cart: `guns2.py`) for each direction, then `... <out> sheet:<key>`, then `python3 tools/figure_sheet.py <key>`.
Dress, sources, known and guessed: `tools/blender/assam.py` and `tools/blender/kerala.py` (their first lines).

**Sources.** Wikipedia was asked gently, one page at a time. It answered for "Hengdang", "Lachit Borphukan", "Ram Singh I", "Nair", "Marthanda Varma", "Ramayyan Dalawa" and "Battle of Alaboi", and refused (too many requests) before and after; it was not asked in another way. No picture from Wikimedia Commons was opened. Everything else about dress comes from what the story drawings of the two legends already say (`tools/blender/story_lachit.py`, `story_marthanda.py`) and from `docs/campaigns.md`.

## Lachit Borphukan's campaign (`tools/blender/assam.py`, guns `guns2.py`)

| Key | Who | Kind, pace of | Pictures | Known | Guessed |
|---|---|---|---|---|---|
| `lachit` | Lachit Borphukan, on foot | hero, as `swordsman` | idle, walk, attack, hurt (no fall: heroes are spared) | the hengdang: single-edged, long handle, gilt for high rank | coat, war cap, colours |
| `baghhazarika` | Bagh Hazarika, captain | hero, as `swordsman` | same | the dao and cane shield are common Ahom arms | everything about his look |
| `potbearer` | the man with the water pot | common, as `villager` | idle, walk, attack (a weak blow), hurt, die, rot | pots of water were poured into the guns in the story | his look |
| `basketman` | carrier of earth | common, as `villager` | idle, walk, `tip` (tips the basket; `attack` and `build` point at it), hurt, die, rot | earth was carried in baskets | his look |
| `beldar` | Mughal pioneer | common, as `swordsman` | idle, walk, attack, hurt, die, rot | beldars dug and cleared for Mughal armies | hoe as weapon, wicker shield |
| `ramsingh` | Raja Ram Singh of Amber, mounted | hero rider, as `rajput` | idle, walk, attack, hurt | a Kachwaha Rajput in Mughal service | white horse, red turban, all colours |
| `firuzkhan` | Firuz Khan, mounted | hero rider, as `savar` | same | Mughal officer | green coat, bay horse |
| `madanavati` | Madanavati, a rider in full armour (in battle the face is mailed), on a barded black horse | hero rider, as `ghuridlancer` | same | named in Assamese chronicles only, in armour at Alaboi | the whole look |
| `mirnawab` | Mir Nawab, mounted | hero rider, as `savar` | same | Mughal officer | red coat, helmet |
| `amberhorse` | horseman of Amber | common rider, as `rajput` | idle, walk, attack, hurt, die, rot | Rajput horse came with Ram Singh | dress and colours |
| `fortgun` | heavy iron gun of the Ahom forts | gun with three men, moved by hand on a rope, no animal | idle, walk, attack (two sheets), guard, hurt, die, rot | the Ahoms cast and used heavy guns | carriage, crew dress |

What I do not like: Lachit's white waist cloth hardly shows under the coat. The carriers and the man with the pot fall and bleed like soldiers if struck; keep them out of harm. Mir Nawab and Firuz Khan differ mostly by colour (red with helmet, green with turban). Nobody on foot attends a rider.

## Maharaja Marthanda Varma's campaign (`tools/blender/kerala.py`, guns and powder cart `guns2.py`)

| Key | Who | Kind, pace of | Pictures | Known | Guessed |
|---|---|---|---|---|---|
| `marthanda` | Maharaja Marthanda Varma, on foot | hero, as `swordsman` | idle, walk, attack, hurt | a Nair-country king of the 1730s-50s; bare chest, white cloth worn low, hair knot at the front are the dress of the land | red shield, gold, the upper cloth |
| `ramayyan` | Ramayyan Dalawa, his minister | hero, as `swordsman` | same | born 1713, so a young man here | white head cloth and all else |
| `nair` | Nair swordsman | common, as `swordsman` | full set with die, rot | sword and round shield, bare chest, white cloth | colours, brown shield |
| `nairarcher` | Nair archer | common, as `archer` | full set | Nairs also fought with the bow | his look |
| `kollamnair` | Nair of Kollam (the other side) | common, as `swordsman` | full set | nothing sets them apart in the sources | the ochre cloth, only to tell the sides apart |
| `wallarcher` | archer on the wall of Kayamkulam | common, as `archer` | full set | nothing | ochre cloth as `kollamnair` |
| `guardmusket` | Nair of the guard with a flintlock | common, as `matchlockman` | full set | Travancore armed and drilled Nairs with firelocks after 1741 | one white belt and a broad red sash (never two belts) |
| `maravar` | Maravar horseman, hired | common rider, as `horseman` | full set with die, rot | Maravar horse was hired from the Tamil country | yellow turban, spear, the rich horse cloth |
| `carnatichorse` | horse of the Carnatic | common rider, as `savar` | full set | Mughal-style cavalry of the Nawab's country | green coat, dun horse |
| `hackert` | Captain Hackert of the Dutch company | hero, as `swordsman` | idle, walk, attack, hurt | a Dutch company officer about 1740: long coat, cocked hat | blue coat, orange sash |
| `delannoy` | Eustachius De Lannoy | hero, as `swordsman` | same | a European officer of 1741 in coat and hat | the white coat, to tell him from Hackert |
| `dutchmusket` | Dutch musketeer | common, as `matchlockman` | full set | blue coat, cocked hat, musket with bayonet are of the time | details; one belt only |
| `dutchgrenadier` | Dutch grenadier | common, as `matchlockman` (throws) | full set | grenadiers wore a tall cap and threw grenades | red cap, the throw |
| `dutchsailor` | sailor carrying a chest, unarmed | as `villager` | idle, walk, hurt only | sailors landed the stores | striped shirt, red cap |
| `fisherman` | Mukkuvar fisherman with an oar, unarmed, never struck | as `villager` | idle, walk, hurt only | the fishers of that coast | his look |
| `achyutavariyar` | Achyuta Variyar, captain of Kollam (NOT `achyuta`: that key is King Achyuta of Ahichchhatra and has its own sheet; `js/data.js` on the Lachit builder branch has the key `achyuta` twice, so the second wipes out the first) | hero, as `swordsman` | idle, walk, attack, hurt | a name in the story | ochre cloth, dark shield, upper cloth |
| `kayamraja` | the Raja of Kayamkulam on foot, an attendant on foot holding the umbrella behind him | hero, as `swordsman`; a tall sheet (the umbrella) | idle, walk, attack, hurt | a state umbrella is the mark of a raja of the coast | white umbrella with bands in the owner's colour, yellow cloth |
| `fortgun`, `stockadegun`, `dutchgun`, `travgun` | guns moved by their crews on ropes, no animal | layout exactly as `cannon` (idle 8, walk 8, guard 2, attack 48, attack2 48, hurt 2, die 8, rot 5) | two sheets each | see `guns2.py` | carriages and crews |
| `powderload` | kegs on a hand-cart, one man pulls, one pushes | | idle, walk, `left` and `die` = the cart alone | nothing | all |

Ground covered in one walk loop, in tiles (for PACE, so feet and wheels do not slide): `fortgun` 0.576, `travgun` 0.576, `dutchgun` 0.524, `stockadegun` 0.867, `powderload` 0.754. The ox-drawn `cannon` has 1.047.
`jarcart` and `wargate_rollers` (`tools/blender/carts2.py`) have idle, walk, `left`, `die` like `powderload`. The builder's `wargateload` needs `art: 'wargate_rollers'`.

What I do not like: the sides of Kollam and Kayamkulam are told from Travancore by the ochre cloth alone. Achyuta is close to his own men (upper cloth and dark shield; the game's glow must do the rest). The Raja's umbrella throws its shadow far to the side, as its height demands; in attack the attendant stands still. The fisherman's oar crosses his chest from the front. The Maravar's horse cloth is rich for a hired rider. The sailor and the fisherman have no attack and no fall.

## Field works (`tools/blender/works2.py`): bamboo fence, palm stockade with its gate, open ditch with stakes

Pictures are in the manifest; no `js/` file was changed. Proofs: `docs/figures/wall_a8.png`, `wall_a9.png`, `wall_a10.png`, `ditch_x.png`.

| What | Manifest keys | How the game takes it |
|---|---|---|
| Bamboo fence on an earth bank (Saraighat) | `wall_a8`, `wall_end_a8`; hurts and falls `wall_a8` | a wall with `e.style = 8` (as 5 is basalt and 7 the felled trees: `looks()` in `js/sprites.js`) |
| Stockade of palm trunks (Travancore) | `wall_a9`, `wall_end_a9`; hurts and falls `wall_a9` | a wall with `e.style = 9` |
| Its gate | `gate_x_a9`, `gate_x_open_a9`, `gate_y_a9`, `gate_y_open_a9`; hurts and falls `gate_x_a9`, `gate_y_a9` | a `gate_x` / `gate_y` with `e.style = 9` |
| Rampart of rammed earth (the Chola wars in the Deccan and Andhra, about 1020) | `wall_a10`, `wall_end_a10`; hurts and falls `wall_a10` | a wall with `e.style = 10`. Its outline is not darkened as on the other walls, so the pieces run on without a seam |
| Its gate: a timber-lined way through the bank, earth over it | `gate_x_a10`, `gate_x_open_a10`, `gate_y_a10`, `gate_y_open_a10`; hurts and falls `gate_x_a10`, `gate_y_a10` | a `gate_x` / `gate_y` with `e.style = 10` |
| Open ditch with bamboo stakes, two tiles | `ditch_x`, `ditch_y` with hurts and falls | a building type `ditch_x` / `ditch_y` (or `sight`/art `'ditch_x'`). **Not** `trench_x`: that key is the covered trench of Chittor and was left alone |

Second making of 8 and 9 (same keys, pictures replaced): the fence is now a close mesh of thin canes plaited aslant, leaves left on some tops; the stockade has slender dark trunks of uneven height hewn to points, lashed to two rails; its gate has the same trunks as posts and is a little higher.

**Three ways the rampart is hurt and lies fallen.** Beside `wall_a10` the groups `hurts` and `falls` (and only these) hold `wall_a10_b` and `wall_a10_c`: the same 32 pictures (`per: 2`) and the same 6, with the slump in another place and the mound of another height. At the edge of the tile all three are alike, so any may stand beside any. The game cannot choose among them as it is: `looks()` (`js/sprites.js` ~377) knows only `wall`, `wall2`, `wall3`, `wall4` in `buildings`, and `hurt()` (~410) and `ruin()` (~400) take the key by the look, which for a wall is the way its neighbours stand, so a straight run would get one and the same. What the builder must add (nothing else changes; whole walls and ends stay `wall_a10`):
- in `hurt(e, variant, bad, open)`, after `key` is found: `if (key === 'wall_a10') key += ['', '_b', '_c'][(e.x * 7 + e.y * 13) % 3];` (the end pieces are taken before this line and stay as they are); `hurtSheet(key)` then loads `hurts[key]`. `key` is a `const` there now and must become `let`;
- in `ruin(r)`: take the name first, `let k = looks[r.look % looks.length]; if (k === 'wall_a10') k += ['', '_b', '_c'][(r.x * 7 + r.y * 13) % 3];` and use `k` for `falls[k]` and for the test of `hurts[k]` in the next line;
- in `fall(e)` (line 181) and where the sheets of the wounded are loaded ahead (line 200) the same name, or the first picture of a fall comes a moment late;
- `fires(e, variant)` may stay: no rampart piece has `burns`.
`e.x`, `e.y` are whole tiles for walls; if a ruin keeps halves, round down first.

Still to do in `js/` (by the builder):
- `js/wallshade.js` line 7: the tables `HIGH`, `THICK`, `GATE` have no entry for 8 and 9, so these walls and the gate throw no shadow yet. Fitting values: `HIGH 8: 1.3, 9: 1.65, 10: 1.2`, `THICK 8: 0.05, 9: 0.08, 10: 0.5`, `GATE 9: 2.4, 10: 1.85` (the stockade is taller and thinner since its second making, the fence a thin mesh: its shadow should be faint or left out). The same holds for 10.
- `js/data.js` line 1263: `names` of `wall` / `gate_x` for 8, 9 and 10, if the panel shall say "Bamboo Fence", "Palm Stockade", "Stockade Gate", "Earth Rampart", "Rampart Gate".
- `js/render.js` line 701: `/^(bags|trench)/` keeps embers off a ruin; add `ditch`, or the trodden ditch smoulders.
- A gate in a wall of style 8 has no picture of its own: `looks('gate_x', 8)` falls to the basalt gate (`_a5`). Give such a gate `style = 1` (the bamboo gate) or 9.
- `js/sprites.js`, `siteSheets`: the pattern `/_a(\d)$/` reads one digit only, so it does not see `_a10`. Harmless as long as style 10 has no `rises`; widen it to `\d+` if stages are ever made.
- The fallen rampart is a low green mound and the fallen ditch a flat scar: both should stay free of embers and smoke, earth does not burn. `drawEmbers` (`js/render.js` line 701) tests the type only (`bags`, `trench`); for the rampart it would have to know the style of the wall that fell (10).
- No building stages (`rises`), no moss (`grows`, `wilds`), no wet sheet (`soak.py`): a piece under construction grows out of the ground as other walls without stages do.
- The ditch joins only in a straight row (`ditch_x` along one side of the map, `ditch_y` along the other); there is no corner piece. The enemy side is -Y for `ditch_x` and +X for `ditch_y` (the two sides nearest the eye); the spoil lies behind.

## Buildings for the Chola campaigns, 1020 to 1025 (`tools/blender/chola2.py`)

Pictures are in the manifest; no `js/` file was changed. Proofs: `docs/figures/<key>.png` (the picture on its plot, its states, and at game size between two buildings the game has already). Made as `coast2.py` makes its houses; `chola2.py` borrows small parts from it (plinth, door, window, steps, palm-leaf roof), so `coast2.py` must stay beside it.

| Key | Plot | Group | Colour of a side | States in the manifest |
|---|---|---|---|---|
| `vengihall` | 4 x 4 | buildings | three banners, a flag | hurts (with `burns`), falls, rises, grows |
| `cholacamp` | 3 x 3 | buildings | hem of the tent, shield rims, a flag | hurts (with `burns`), falls. No rises, no grows: a camp is pitched, not built (`rise.py` puts a scaffold round the tent) |
| `stilthouse` | 2 x 2 | buildings | a flag | hurts (with `burns`), falls, rises, grows |
| `wargate`, `wargate_open`, `wargate_y`, `wargate_y_open` | 4 x 1 (`_y`: 1 x 4), as `gate_x` / `gate_y`: the two tiles in the middle are the way through, no floor is drawn there | buildings | a banner on each pier | **none, on purpose**: it is taken down, not broken |
| `monastery_sumatra` | 6 x 6 | buildings | **none** | **none, on purpose**: it is never a target. `chola2.py` refuses `_hurt`, `_fall`, `_rise`, `_grow` for it |
| `roadend` | 1 x 1 | decor (use it as `sight`, like `stoneheap`) | none | none |

For the builder:
- `wargate` is not `gate_x` with a style: it has its own keys, and no `hurts`/`falls`, so a `wargate` that loses health shows nothing and one that is destroyed has no ruin of its own. Take it away by the mission (it is "taken down"), or make it `passive`/unhittable. Unlike the city gates it throws a shadow (it stands free); if it is ever set into a wall the shadow of `wargate_y` falls over the ground before it.
- The monastery and the road's end carry no magenta at all. The monastery has no flag place.
- `rises` of hall and house were made by the general rules of `rise.py` (pegs and cords, heaps of material, bamboo scaffolds, ladders); `hurts` by `hurt.py` (a roof stripped to its battens, charred rafters). Lashed scaffolds and battens are bars laid over one another. That is how every building of the game is built and broken; nothing in the finished pictures is made so. If the owner's rule about crossed bars reaches the stages too, these `rises` and `hurts` are simply left out of the manifest.
- No wet sheet (`soak.py`) was made.

**Known and guessed** (from memory of the common accounts; no outside site was asked for these):
- *Hall of Vengi.* Known: the Eastern Chalukyas ruled Vengi on the Andhra coast; in these years the Cholas fought there for Rajaraja Narendra. No palace or hall of theirs stands or is described. What stands of their time is temples of stone (Bikkavolu, Draksharama, Samalkot); the plinth of level courses, the eight-sided pillars with square foot and plain bracket, the flat roof of slabs with a sloping eave are taken from the open halls of such buildings, kept plain. The storey of timber and the hipped roof of tiles are ours, to say "the king lives here": no tower, no pot finial, no image, no carving.
- *Chola camp.* Nothing is known of how a Chola army camped. Cloth over a pole, a lean-to of plaited palm leaves, a rice pot on three stones, spears, hide shields: all ours.
- *Road's end.* Ours.
- *War gate.* Known: the Thanjavur inscription of Rajendra Chola I names, among what was taken at Srivijaya in 1025, the arch called Vidyadhara-torana at the "war gate" of the great city, a "jewelled wicket gate" and a "gate of large jewels". Nothing at all is known of their look. Brick piers, red timber, tiled roofs, gilded bands with red, green and blue stones, upright gilded leaves: ours. The ornament is lozenges, bands and leaves only.
- *Stilt house.* Known: houses on posts with a saddle roof whose ridge is longer than the eaves, over gables that lean out, are carved on Borobudur in Java (9th century) and were built in Sumatra until our days. That the houses of Srivijaya's port in 1025 looked so is a fair guess, no more. Planks, thatch, ladder, jars: ours.
- *Monastery.* Known: Srivijaya was a famous seat of Buddhist learning (Yijing in the 7th century; Atisha studied there in just these years); brick remains of that world stand at Muara Jambi and Muara Takus in Sumatra, walls and platforms of brick. The court with cells along its sides is the plan of monasteries in India (Nalanda); that the Sumatran ones had it is a guess, and so are the tiled roofs, the hall, the gate, the stepped tank, the old whitewash on the outer wall, the stone paving. Nothing in the picture has a sacred form: the court holds only the tank, a few pots, a bench and one coconut palm that grows straight out of the paving (no platform, no cloth, and not a fig). The roofs use darker, weathered tiles (age2's tile colours are swapped while it is built and put back).

Remaking `achyutavariyar`: in `kerala.py` and `footheroes.py` he is still called `achyuta`; render to a scratch folder, pack, then rename the sheet and the manifest entry by hand, and restore the old `achyuta` (King Achyuta) from git.
