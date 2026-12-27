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

### Hedges (helper)

Script: `tools/blender/works2.py`, styles 11 and 12. Proofs: `docs/figures/wall_a11.png`, `docs/figures/wall_a12.png` (large, and at the size of the game on the right). No `js/` file was changed.

| What | Manifest keys | How the game takes it |
|---|---|---|
| Bound hedge of a fortress (Mysore, 1790 to 1792) | `buildings` `wall_a11`, `wall_end_a11`; `hurts` and `falls` `wall_a11` | a wall with `e.style = 11` |
| Field hedge (Coimbatore country) | `buildings` `wall_a12`, `wall_end_a12`; `hurts` and `falls` `wall_a12` | a wall with `e.style = 12` |

Same pictures and order as styles 8 and 9: 16 whole, 12 ends (`per: 3`), 32 hurt (`per: 2`), 6 of the fall. There is no `_b` and no `_c` in the manifest: the script can draw them (`wall_a11_b_fall`, `wall_a11_b_hurt` and so on), they were not made. If the rule for `wall_a10` (three ways of being hurt) is built into `js/sprites.js`, it must test for `wall_a10` alone.

**For the builder**
- `js/wallshade.js` line 7: `HIGH 11: 1.55, 12: 0.6`, `THICK 11: 0.44, 12: 0.17`. Without a value a wall throws no shadow. (Read off the model, not tried in the game.)
- No gate was made for either: leave a gap in the row (the two sides of the gap take the end pieces), or the game falls back to another style's gate.
- Names for the panel, if wanted (`js/data.js`, `names` of `wall`): "Bound Hedge", "Field Hedge".
- The last picture of the fall is flat brushwood with stumps. Cut down, it need not smoulder; a dry piece set alight by rockets may: then the embers of `drawEmbers` suit it. There is no burnt picture (no `burns`).
- The pieces are lit as if the hedge went on beside them, so there is no bright joint; for the same reason the cut side of a single picture looks black. In a row it is never seen.
- No `rises`, no wet sheet.

**Known and guessed.** Known: accounts of the war of 1790 to 1792 speak of a thick "bound hedge" round Seringapatam and round other forts of the south, of thorn, bamboo and prickly plants; hedges round the fields of Coimbatore are spoken of too. Guessed: the height, the depth of one tile, the mixture of plants, all colours, the low ridge of earth under the field hedge. No outside site was asked.

**What I do not like.** The prickly pear and the spiked rosettes at the foot of the bound hedge are nearly buried in leaves and can hardly be told apart at game size; it reads as thorn and bamboo. In a long straight row the same bamboo tip comes back with every tile, seen if one looks for it. Every hurt piece of a straight run has the same gap in the same place, as with styles 8 and 9; the broken field hedge looks like a row of round bushes for that. The broken bound hedge is still so dense at game size that battered and whole are not far apart. The fall goes quickly from half standing to flat; the brushwood does not tumble, it is simply there.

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

### Haidar Ali (helper)

`haidarali` (`tools/blender/heroes.py`), Nawab Haidar Ali of Mysore about 1780, on his riding elephant. Hero (`hero: true`), kin and pace of `warelephant`. Proof: `docs/figures/haidarali.png`.
- **Pictures:** idle, walk, attack, attack2, guard, hurt. No `die` or `rot`: neither he nor the elephant is ever shown fallen; the manifest's `die` points at `hurt`, should the game ever ask for it. He carries no weapon: in attack he raises his arm and points, and the elephant thrusts.
- **Owner's colour:** the hanging edge of the sunshade, the elephant's forehead cloth, the band along the foot of its body cloth, the men's waist cloths.
- **Known** (from memory of common accounts, no picture was consulted): about sixty in 1780; tall and heavy, dark, clean-shaven, plainly dressed in white with a red or scarlet turban; he and his son rode elephants at Pollilur.
- **Guessed, ours:** his face, the grey moustache, the shape of the turban, the cut of the coat, the wooden seat, the white and red sunshade, the red cloth with a gold edge, the driver and the man with the sunshade.
- No writing, no crescent, no sign of any faith; the seat has closed boards between four posts, no crossed rails.
- **What I do not like:** sitting, the long coat reads as a white shirt over white trousers. From behind the man with the sunshade hides half of him. The elephant keeps the gilt tusk sockets, bells and anklets of the war elephant, richer than "plain". The sunshade's red panels do not change with the owner, only its hanging edge does.

## The Cart from Jinji (`jinjicart`, `tools/blender/carts2.py`), for the siege of Vellore, 1677 to 1678

Two men pull and two push; no ox, no arms. Load: rice in sacks, dressed stone, round wood, as the text of the game says, and a rolled blanket in the owner's colour. Animations as `jarcart` and `supplycart`: idle, walk (8), and `left` = `die` = the cart standing alone, whole, nobody hurt; no `rot`, since the mission takes the cart away and nobody dies.
All of its looks are our own guess. For the builder: in `js/data.js` the unit `jinjicart` takes `art: 'jinjicart'` in place of `'supplycart'`; `js/sprites.js` needs a line for it in the table where `supplycart: [0, 0, 74, 100]` stands. The wheel turns 0.75 of a tile's length in one round of `walk`, as with `jarcart`.
Not so good: seen from straight ahead the load hides the men behind it up to the chest.

## Tipu Sultan's campaign, 1780 to 1792 (group D)

What is done and what is open: `STATE-2.md`. Source: `docs/writing/tipu/figures.md` (text only; no picture was opened). Dress: `tools/blender/mysore.py`.

- Known: Tipu Sultan was rather stout, short in the neck, with a small moustache and no beard; a green turban in his later years; the tiger stripe (babri) was his mark. The rocket was an iron tube tied to a bamboo of about 1.2 m, carried with a pennon. The Mysore foot wore a short jacket with lighter stripes, short drawers and a turban.
- Ours: every face, every exact colour, the forked stick, the kneeling and the turned face of the rocket man, the cap of the sepoy, the horses. The stripe is only a narrow border on Tipu Sultan and the weave of the jackets.
- One belt over the shoulder and never two: two would read as a cross.
- The riders of the Company have plain leather tack and a small saddle cloth (`PLAIN` in `mysore.py`, used by `horse.py`), so that the two sides differ in shape and not only in colour.

### Mysore things (helper)

Stores, field works and the rocket for Tipu Sultan's campaign, 1780 to 1792 (`tools/blender/mysore2.py`; its head says how each is made again). The campaign pauses: `basketboat` and `raft` are **open**, see below. Proofs: `docs/figures/<key>.png` (`rocket.png` shows both rockets).

| Key | Plot | Group | Sheet cell (two pixels to one of the map) | States in the manifest |
|---|---|---|---|---|
| `rocketstore` | 1 x 1 | buildings | 227 x 171 | hurts (2, with `burns`), falls (5). No rises, no grows: it is pitched, not built |
| `redoubt` | 4 x 4 | buildings | 510 x 344 | hurts (2, with `burns`), falls (5). No rises, no grows: thrown-up earth |
| `battery`, `battery_y` | 2 x 1, 1 x 2 | buildings | 272 x 147, 214 x 147 | hurts (2, with `burns`), falls (5). No gun is in the picture |
| `rainhut` | 2 x 2 | buildings | 354 x 205 | hurts (2, with `burns`), falls (5), rises (4), grows (4) |
| `powdercart` | 1 x 1 | buildings | 140 x 168 | falls (5) only: it is whole, and then it blows up. Stands unyoked on its prop |
| `rocket` | - | effects | 256 x 136, 4 across, 32 pictures | 8 ways x 4 pictures, a loop |
| `rocket_bound` | - | effects | 176 x 120, 4 across, 32 pictures | 8 ways x 4 pictures: strikes, leaps, level, comes down; a loop |
| `rocket_shadow` | - | effects | 256 x 136, 8 across, 8 pictures | one for each way |

All six standing things carry the colour of their side on a flag; the rocket carries none.

**To do for the builder**
- `js/data.js`: new building keys `rocketstore` (size 1), `redoubt` (size 4), `battery` / `battery_y` (2 x 1 and 1 x 2, as the ditch pieces have two ways), `rainhut` (size 2), `powdercart` (size 1, no damaged picture). Nothing in `js/` was changed.
- `rocket` and `rocket_bound` lie in the manifest group `effects`, which `js/fx.js` loads by itself, but nothing draws them yet: add a drawing function there beside `dust`. Cell = `way * 4 + picture`, way = the game's own `dir` (0 = +x, lower right; 1 = straight down; 3 = left; 7 = right). About 12 pictures a second looks right by eye on the sheet; it was not tried in the game.
- Anchor (`ax`, `ay`) = a point on the bamboo, a little before its middle. The nose is about 20 map pixels before it when flying left or right, 15 aslant, 10 up or down; the smoke reaches up to 62 behind.
- `rocket`: draw at the ground point, lifted by its height (a man is about 36 map pixels). `rocket_shadow`, cell = way, same anchor, at the ground point itself, before the figures. It is flat dark at 44 percent: draw it as it is.
- `rocket_bound`: draw at the ground point, NOT lifted: the leap is in the pictures. Move it on by about one tile in a loop. Its own shadow is not in the sheet; `rocket_shadow` under it will do.
- The white smoke and ring of sparks when `powdercart` blows up are not in its sheet: use `burst` / `plume`.
- `redoubt` taken: only the owner changes, the flag follows. On the screen the gun openings look down left and down right, and the way in is at the upper right. `battery` faces down left, `battery_y` down right; no picture faces away from us.

**Known** (from the design brief, which read Wikipedia; no outside site was asked here): an iron tube of about 20 cm on a bamboo of about 1.2 m; great stores of rockets found in 1799; six redoubts before Srirangapatna; ammunition carts blown up at Pollilur; the army lay before Mangalore through a monsoon; round boats of bamboo and hide on the southern rivers.
**Guessed, ours:** how each of these looked: the awning and racks, the plan of the redoubt with its baskets and two openings, the battery, the hut, the covered cart, the red earth, all colours. That a rocket skips in just this way.

**What I do not like**
- `redoubt`: four faint pale patches in the ditch, where a second light comes through the openings. In the first damaged picture the front corner of the outer rim is broken off and a sliver of it lies loose. It throws hardly any shadow outside its plot, because it fills it.
- `redoubt` and `battery`: the wreckage has more timber in it than an earth work would; the rules of `hurt.py` know no better.
- `rocketstore`: the last heap is taller and more bristly than one awning would leave.
- `rocket`: the smoke is made of solid puffs, not of thin haze, and looks a little beaded when enlarged. Flying straight up or down the bamboo is almost hidden. The dust of `rocket_bound` is grainy.
- `rainhut`: in `rises` and `hurts` scaffold and battens are lashed over one another, as with every house of the game.

**Open: `basketboat` and `raft`.** Both are modelled and were test-rendered in direction 0 only (basket boat three pictures, raft one); nothing is in the sheets or the manifest. Layout meant for them, as the river ferry in `boats.py`: units, 8 directions, idle 4, walk 8. To finish: `python3 tools/blender/mysore2.py <out> basketboat:<0..7>`, then `sheet:basketboat`, then `proof:basketboat`; the same with `raft`. On a busy machine about 45 minutes for the basket boat and 80 for the raft, one process. Look first at: the raft in the other directions (the pole of the front man passes before the gun's muzzle in direction 0 and must not read as crossed with it), and its men when it moves (only the picture at rest was seen since they were moved).

## The page of battle statistics: stone figures and signs. Script: `tools/blender/account_signs.py`

In `assets/account/`, clear ground, light from the upper left; all of it is seen on `account-signs-draft.png`.

- `man_a`, `horse_a`, `elephant_a` (red ochre) and `man_b`, `horse_b`, `elephant_b` (lapis blue): the foot soldier with the long shield, the swordsman on horseback and the war elephant of `frieze.py`, after the railing of Bharhut and the gateways of Sanchi, raised from the stone. They look to the right; the lower edge of each picture is the foot line. One scale for all: elephant 160 high, rider 134, man 136 to the tip of his spear. As on those reliefs the men are large beside the beasts.
- `sign_food`, `wood`, `stone`, `gold`, `people`, `army`, `trained`, `lost`, `beat`, `raised`, `gone`, `razed`, `learned`, `age`, 104 x 104: sunk into the ground, the colour lies in the hollow, a thin lip of light stone runs round it, so they stand on stone and on leaf.
- Known: dress, long shield, turbans and the elephant with archer and driver stand on the reliefs named. Ours: the signs, the colours rubbed in (the pigments are those of Ajanta: ochres, green earth, lapis, lime, umber) and that each army has one colour.

- `leaf.webp` (1760 x 104), `leaf_low.webp` (1760 x 84, paler), `leaf_button.webp`, `leaf_button_hover.webp`, `leaf_button_down.webp` (560 x 112; pressed: darker and 2 lower): dry leaves of the talipot palm as they were used for books, seen on `account-leaves.png`. Clear ground, no shadow in the picture. The cord hole is a true hole, its middle 60 from the left end and half way up; writing is free from about 100 on. On the button the red lines stand 68 and 74 from each end; the writing goes between them, from about 84 to 476.
- Known: palm leaves with a cord hole and a pen were the books of the time; a post for sword practice is ours.

What I do not like: the soldier of `trained` is small at 26 px; the first man in `people` is half hidden by the woman's hair.

## The climbing rope of Sinhagad (`tools/blender/climbrope.py`, `tools/blender/climber.py`)

Proof: `climbrope.png` (in the running game, once by day and once at the light of the battle).

| key | group | what |
|---|---|---|
| `climbrope` | decor | knotted rope from a stake on the plateau, down three steps of rock, to a coil at the foot |
| `climbrope_broken` | decor | the same after it has torn: a frayed end at the first edge, the rest slid down in a heap |
| `ropeclimber` | units | a Mavala climbing: shield on his back, hand over hand; `walk` 8, `idle` 1; no other movements |

- Made for this one place: the foot of the stake belongs at [44.1, 67.9] in the numbers of the mission (without O), so `['climbrope', 44.1, 67.9]` in `land.sights` is enough. The coil then lies at about [45.6, 76.2]. Stake and coil stand on open ground.
- The bends, in map pixels from the stake (right, down): 0,0; -58,9; -98,14; -115,20; -134,56; -160,75; -181,95; -195,113; -206,132; -217,155. A man who follows them stays on the rope; the straight line from FOOT to TOP does not touch it everywhere.
- `render.js` leaves out a sight whose anchor is more than 90 to the side or 20 above the window. The rope reaches 260 to the left and 165 down, so it would vanish while its lower part is still seen: it needs a wider margin or a place among the pictures painted on the ground.
- The climber is shown through `def.face = 'ropeclimber'` while `u.climb` is set (`art` is not read); direction 6.
- Known: the fort was scaled at night with ropes or rope ladders. Ours: the knots, the stake, the place, the shield on the back.

What I do not like: the climber's sword is not seen while he climbs.

## Emperor Rajaraja Chola (`rajaraja`, `tools/blender/footheroes.py`)

A king on foot, as the missions have him: tall gilded crown, necklaces, arm rings, red and white silk to the ankle, a shawl, a broad straight sword and a round shield. Size .77. The game draws the umbrella over him. Proof: `rajaraja.png`.

- Known: no portrait or statue of him from his own time is preserved (Wikipedia, "Rajaraja I"). Paintings of his time were found in 1931 in a passage of the great temple of Thanjavur; bronzes and paintings of the period show tall crowns, much jewellery, a bare chest and patterned silk below.
- Ours: the face, the crown's exact shape, the colours, the shawl, the sword and shield. The crown is a plain stepped cone with bands and stones: nothing on it or on the dress is a sign of any faith.
- He is never shown dead: `die` plays the pictures of `hurt`, on his feet behind his shield.

## Emperor Rajendra Chola (`rajendra`, `tools/blender/footheroes.py`)

The son, to be told from his father at a glance: wine-red silk with gold lines, a lower crown with dark bands, a broad gilded collar and no shawl. Everything else, and what is known and what is ours, as for `rajaraja`. Never shown dead. Proof: `rajendra.png`.

## The palace of King Sangrama (`islandpalace`, `tools/blender/chola2.py`)

4 by 4, for the place in Palembang where `town` stands in: a brick terrace, on it a hall of red planks on posts, two saddle roofs of dark palm fibre one above the other, an open porch, gilded ridges. With `_hurt` and `_fall`; it is not built in the game, so it has no rising pictures. Proof: `islandpalace.png`.

- Known: houses on posts under saddle roofs are carved at Borobudur, on Java, some two centuries before. Chinese writers tell of a walled town and of people living on rafts on the river. Of the palace itself nothing is left.
- Ours: all of the building. No sign of any faith on it; the curls on the ridge ends are plain.

What I do not like: when all has come down one flag pole still leans at the right edge of the terrace.

## Sailor of the Fleet (`cholasailor`, `tools/blender/footheroes.py`)

A seaman of the Chola fleet: red head cloth, short blue and white cloth, sword and round shield, a coil of coir rope over one shoulder. Size .73, with `die` and `rot`. Proof: `cholasailor.png`.

- Known: the Cholas sent a fleet to Srivijaya about 1025 (inscription at Thanjavur). Of the dress of its seamen no picture is known.
- Ours: all of the dress; it follows what men of the coast wear in later pictures: a short cloth, a bare chest, a cloth round the head.

## Grain cart (`graincart`, `tools/blender/carts2.py`)

A two-wheeled cart with a woven basket heaped with unhusked rice, a measure on top. Two men draw it and two push: no ox anywhere. When it is struck down the cart alone is left standing. A cloth in the colour of its side lies over the front. Proof: `graincart.png`.

- Known: rice was the tax and the food of the Chola country and was measured with standard measures (inscriptions). Ours: the cart, its basket, and that men draw it.

## Boat Yard (`dock`, `dock_a2`, `dock_a3`, `dock_a4`; `tools/blender/dock.py`), draft

A yard on the bank, 4 x 4 tiles: two rows on land, two over the water. Water is never drawn: there the picture is clear, posts and steps end at its level. `dock` has the water to the lower right, `_l` to the lower left, `_u` upper left, `_r` upper right (`dock_a2_l` and so on). Gram: a dugout under thatch and bamboo. Nagar: brick quay, tiled shed, sewn hull. Kila: stone steps, crane beam, a larger sewn hull. Shahi: stone quay, guard house, a galbat with nailed planks. Draft: `dock-draft.png` (the blue there is only a stand-in for the game's water).

- Known, read on Wikipedia on 26 December 2026: the basin of baked brick at Lothal, thought by many to have been a dock, though this is disputed ([Lothal](https://en.wikipedia.org/wiki/Lothal)); the large wooden ships built at Beypore ([Uru (boat)](https://en.wikipedia.org/wiki/Uru_(boat))); the galbat of the western coast ([Gallivat](https://en.wikipedia.org/wiki/Gallivat)).
- Not looked up here: planks sewn with coir (taken from docs/boats.md, which read [Sewn boat](https://en.wikipedia.org/wiki/Sewn_boat)); the high ends of the ships painted at Ajanta (general knowledge, no page read).
- Ours: the yards themselves, their sheds, the crane, how the hulls are propped. We know no picture of an Indian boat yard of these times.

States (`tools/blender/dockstate.py`, lines in `patches/dock-lines.txt`, proof `dock-states-draft.png`): rising in 4 stages (posts in the water first, then slip and keel, ribs, roof), two damaged ones, fall and burnt ruin, wet; all for each of the four sides. What falls into the water is gone, only some wood floats. No overgrown version.

The back views (`_u`, `_r`) have stones of their own along the land edge of the slip and, in Kila, in the gable; they are built only when the water lies behind, so the front views do not change.

## Fishing Boat (`fisher`, `fisher_laden`, `fisher_hurt`) and shoal (`shoal`, `shoal_low`), draft; `tools/blender/fisher.py`

A small plank boat of the rivers with two men: the older one paddles aft and holds her still, the younger one throws the round net over the bow. `fisher`: idle 4 (he mends the net), walk 8, cast 8, haul 6, die 8 (she fills and sinks, nobody is in her). `fisher_laden`: idle, walk, with the catch amidships. `fisher_hurt`: idle, walk, planks stove in, water in the boat, one man bales. The net falls 2.75 tiles of the model before the middle of the boat, so the boat lies with its bow to the shoal. `shoal`, `shoal_low`: effects, eight pictures that go round, half transparent. Draft: `fisher-draft.png`, below at game size beside the War Boat and a villager.

- Known: dugouts are among the most used traditional fishing boats of India ([Dugout canoe](https://en.wikipedia.org/wiki/Dugout_canoe), read 26 December 2026).
- Not looked up (the page on cast nets could not be opened): that a round net with weights on its rim is thrown by hand; this is general knowledge.
- Ours: the boat, its faded blue-green strake, basket, trap, the men and their dress. No eye and no sign on the bow.

## The river ghurab of the Mughals (`rivghurab`, `tools/blender/boats.py`, class `Nawab`)

The unit was in `js/boats.js` and in the table of `js/sprites.js` but had no sheet: the game fell back on another boat. Now in `units`: 8 directions, idle 2, walk 4, attack 6, die 8. Proof: `rivghurab.png`.

- Known (docs/boats.md, from [Grab (ship)](https://en.wikipedia.org/wiki/Grab_(ship)) and [Battle of Saraighat](https://en.wikipedia.org/wiki/Battle_of_Saraighat)): two or three masts, a low pointed prow, two guns firing forward over it and others from the sides; the Mughal river fleet of 1671 had large boats with up to 16 guns. The description of the ghurab is of 1750.
- Ours: that the river ships of 1671 looked like it, the awning aft, the colours, the men.

## The damaged boats (`bachari_hurt`, `galbat_hurt`, `rivghurab_hurt`; `tools/blender/boathurt.py`), draft

Shown under half health, lying and under way only, 8 directions; lines in `patches/boathurt-lines.txt`, proof `boathurt-draft.png`. Made from the whole boat: planks stove in on both sides, soot, a splintered rail, she lies deeper and leans. The War Boat and the Galbat have water in them; two pairs of paddlers and one pair of oars are missing there. Sails are shot through and scorched. All ours, no source; nobody aboard is shown wounded.

## Button pictures of the boats and the shoal (`boat-icons-draft.png`: above as they are, below as proposed)

The yards read well as the game cuts them. The boats seen from the side are thin strips on olive ground; seen slanting and on blue they fill the square. Proposed for `CROPS` in `js/sprites.js`: bachari [2, -2, 96, 155], galbat [2, 3, 138, 210], rivghurab [2, -6, 225, 285], fisher [2, 5, 78, 112]; colours of the ground for boats rgba(132,178,186,.94), rgba(62,112,126,.92), rgba(16,38,50,.95). `assets/ui/i_shoal.png` (`tools/blender/shoalicon.py`): five plain river fish, of no certain kind; shape and colours are ours.
