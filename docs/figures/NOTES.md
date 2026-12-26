# Figures: notes for the builders

One line per finished figure: what its entry in `js/data.js` and the rest need. The figure artist changes no `js/` file.
A unit shows its own figure as soon as `assets/sprites/manifest.json` has an entry under its key; the `art` stand-in in `js/data.js` may stay (it still gives the pace of the walk, see PACE).
After a merge run `python3 tools/stamp.py` (the figure branch does not run it, so that `index.html` stays untouched here).
Pictures at the bottom of the screen (busts, `BUSTS` in `js/sprites.js`, `tools/blender/busts.py`) are not made here; until one exists the game shows what it shows for any unit without a bust.

Make one again: `python3 tools/blender/heroes.py <out> <key>:<0..7>` for each direction (foot: `footheroes.py`), then `... <out> sheet:<key>`, then `python3 tools/figure_sheet.py <key>`.

## Rani Rudrama Devi's first battle (Warangal, about 1262). Dress: `tools/blender/kakatiya.py`

| key | who | sheet | size in the sheet | PACE | needs |
|---|---|---|---|---|---|
| `rudrama` | Rani Rudrama Devi, mounted, a man with the white royal umbrella running at her horse's left flank | `rudrama.png`, `rudrama_2.png` | rider .78 (as other heroes); the whole picture is about 105 px wide and 200 px high in the sheet because of the umbrella (drawn at half of that) | 3.9 (that of `rajput`; `art: 'rajput'` gives it) | nothing new. Animations as `rajput`: idle, walk (gallop), attack, attack2, guard, hurt; `die` shows `hurt` (she is led away, never struck down). `radius`/`space` may stay .36/.62: the bearer stands outside the circle, about .6 tile to her left and a little behind. |
| `prasaditya` | Recherla Prasaditya, mounted, sword and shield: green cloth, yellow turban, full grey beard, dark grey horse | `prasaditya.png` | rider .77 | 3.9 (`art: 'rajput'`) | nothing new; animations as `rajput`, `die` shows `hurt` |
| `gundayanayaka` | Gundaya Nayaka, mounted, lance with a small flag, shield on the back: blue cloth, white turban, stout, black horse | `gundayanayaka.png`, `gundayanayaka_2.png` | rider .77 | 3.9 | nothing new; the movements are those of a lancer (`ghuridlancer`): idle, walk, attack, attack2, guard, hurt. `art: 'rajput'` may stay |
| `jannigadeva` | Jannigadeva, mounted, sword and shield: rust-red cloth, night-blue turban, short grey beard, dark brown horse | `jannigadeva.png` | rider .77 | 3.9 | nothing new |
| `mallikarjuna` | Mallikarjuna Nayaka, mounted, lance with flag: orange cloth, sea-green turban, chestnut horse | `mallikarjuna.png`, `mallikarjuna_2.png` | rider .77 | 3.9 | nothing new; lancer's movements |
| `ambadeva` | Ambadeva, young, mounted, lance with flag: no moustache, hair in a knot with a red cloth, sea-green waist cloth, white horse | `ambadeva.png`, `ambadeva_2.png` | rider .77 | 3.9; his `art` is `horseman` (PACE 3.9 too) | nothing new; lancer's movements |
| `kannaranayaka` | Kannara Nayaka, old minister on foot with a long staff: white cloth with green edge, white turban, full white beard | `kannaranayaka.png` | .75 | foot default 5.7 (`art: 'guardsman'`) | nothing new. Animations as a swordsman hero: idle, walk, attack, attack2, guard, hurt; `die` shows `hurt`. The staff stands on the ground when he stands or walks; he strikes with it |
| `machayanayaka` | Machaya Nayaka, old minister on foot with a long staff: ochre cloth with brick edge, bare grey head with a knot, stout | `machayanayaka.png` | .75 | 5.7 | as `kannaranayaka` |

Known: she ruled under a king's name and in a man's dress; a carved stone at Bollikunta shows her on a horse, reins in the left hand, sword in the right, the royal umbrella over her (Wikipedia, "Rudrama Devi").
Guessed (ours): the white coat with gold, the crimson waist cloth, the gold band round her hair in place of a crown (no crown of hers is known), her face, the dark horse and its trappings, that the umbrella is white and carried by a man on foot, his dress.
Not liked by the artist: in two pictures of the blow the sword passes close under the rim of the umbrella; from straight behind her head is half hidden by the pole's shadow side; the bearer runs as fast as a galloping horse (one long stride for each of the horse's), which is quick for a man.

The lords and ministers: only their names are known to us; nothing is told of how any of them looked. All of it is ours: bare breast with a cloth over the shoulder, waist cloth, turban, gold at arm and neck, round hide shield,
straight sword or lance, saddle and stirrups as on all riders of the game. They are told apart by the colour of cloth and turban and by the horse (see the table).
Not liked by the artist: the five lords share one build and two sets of movements, so at the size of the game only colour tells them apart; Gundaya Nayaka's stoutness hardly shows on horseback;
the ministers strike with the staff as with a sword (the swordsman's movements), which is brisk for old men; Machaya Nayaka's ochre comes out rather yellow.

## Emperor Rajaraja Chola's battles in the Telugu country and against the Western Chalukyas (about 999 to 1007). Dress: `tools/blender/vengi.py`

| key | who | sheet | size in the sheet | PACE | needs |
|---|---|---|---|---|---|
| `saktivarman` | Prince Saktivarman of Vengi, mounted, sword and shield: slim, bare breast with a white shawl, white waist cloth, hair in a knot with a plain gold band (no crown), bay horse | `saktivarman.png` | rider .77 | 3.9 (`art: 'horseman'` gives the same) | nothing new; animations as `rajput`: idle, walk, attack, attack2, guard, hurt; `die` shows `hurt` |
| `satyashraya` | King Satyashraya of the Western Chalukyas, mounted, sword and shield: dark red padded coat, pale cloth over the shoulder, high gold-yellow cap, moustache, black horse | `satyashraya.png`, `satyashraya_2.png` | rider .79 | 3.9 (`art: 'rajput'`) | nothing new; as above |
| `jatachodabhima` | Jata Choda Bhima on an elephant with his driver: broad, black beard, coat of mail, long spear | `jatachodabhima.png`, `_2.png`, `_3.png` | .87 (as the other kings on elephants) | that of `elephant` (`art: 'elephant'`) | nothing new; animations as the hero elephants (idle, walk, attack, hurt; `die` shows `hurt`). The key follows `js/data.js` on the builders' branch; if it must be `bhima`, say so and the sheet is packed again under that key |
| `chalukyaspear` | Chalukya Spearman on foot: padded coat, hip cloth and head cloth in the owner's colour, long spear, large round shield | `chalukyaspear.png` | .74 | foot default 5.7 (`art: 'spearman'`) | nothing new. Animations: idle, walk, attack, attack2, guard, hurt, die, rot (he can fall, unlike the heroes) |
| `chalukyaspearbroken` | the same man with his rank broken: shield hanging at the hip, back bent, spear slanting, when he stands, walks and thrusts (attack); in `guard`, `attack2`, `hurt`, `die` he is as the whole man: struck, he still lifts the shield | `chalukyaspearbroken.png` | .74 | 5.7 | this is a second sheet, not a unit of its own in `js/data.js`: the mission that breaks the rank (it swaps `u.def` today) must also make the unit draw with the sheet `chalukyaspearbroken`, by whatever field the drawing code reads the sheet key from. Same frame counts and animation names as `chalukyaspear`, so the swap can happen in the middle of a movement |

Known: only the names, the houses and the outcome of the wars (Wikipedia: "Saktivarman I", "Jata Choda Bhima", "Satyashraya"). Guessed (ours): every face, dress, colour, horse and weapon; they follow the wishes in `docs/writing/figures-needed.md`.
Satyashraya's high cap is ours (the story asks for a high cap; no likeness of him is known). Stirrups as on every rider of the game, though they are doubtful for the year 1000.
Not liked by the artist: on the elephant the king's black beard and mail hardly show at the size of the game, the red head cloths and the elephant's cloth carry him; Saktivarman's small crown at the end of the story is not made (he has the gold band throughout);
the broken spearman still thrusts as hard as the whole one, only his shield hangs; the long spear makes the spearmen's pictures wide (their sheet is larger than that of `spearman`).
