# Figures: notes for the builders

One line per finished figure: what its entry in `js/data.js` and the rest need. The figure artist changes no `js/` file.
A unit shows its own figure as soon as `assets/sprites/manifest.json` has an entry under its key; the `art` stand-in in `js/data.js` may stay (it still gives the pace of the walk, see PACE).
After a merge run `python3 tools/stamp.py` (the figure branch does not run it, so that `index.html` stays untouched here).
Pictures at the bottom of the screen (busts, `BUSTS` in `js/sprites.js`, `tools/blender/busts.py`) are not made here; until one exists the game shows what it shows for any unit without a bust.

Make one again: `python3 tools/blender/heroes.py <out> <key>:<0..7>` for each direction (foot: `footheroes.py`), then `... <out> sheet:<key>`, then `python3 tools/figure_sheet.py <key>`.

## Rani Rudrama Devi's first battle (Warangal, about 1262). Dress: `tools/blender/kakatiya.py`

| key | who | sheet | size in the sheet | PACE | needs |
|---|---|---|---|---|---|
| `rudrama` | Rani Rudrama Devi, mounted, sword in the right hand, no shield; a man on a plain dun horse rides half a length behind her left flank and holds the white royal umbrella over her | `rudrama.png`, `rudrama_2.png` | rider .78 (as other heroes); the whole picture is about 190 px wide and 190 px high in the sheet because of the second horse and the umbrella (drawn at half of that) | 3.9 (that of `rajput`; `art: 'rajput'` gives it) | nothing new. Animations as `rajput`: idle, walk (gallop), attack, attack2, guard, hurt; `die` shows `hurt` (she is led away, never struck down). `radius`/`space` may stay .36/.62 if the bearer may overlap others: his horse stands outside her circle, about .9 tile behind and .7 to her left; for him to have room, `space` about 1.0 |
| `prasaditya` | Recherla Prasaditya, mounted, sword and shield: green cloth, yellow turban, full grey beard, dark grey horse | `prasaditya.png` | rider .77 | 3.9 (`art: 'rajput'`) | nothing new; animations as `rajput`, `die` shows `hurt` |
| `gundayanayaka` | Gundaya Nayaka, mounted, lance with a small flag, shield on the back: blue cloth, white turban, stout, black horse | `gundayanayaka.png`, `gundayanayaka_2.png` | rider .77 | 3.9 | nothing new; the movements are those of a lancer (`ghuridlancer`): idle, walk, attack, attack2, guard, hurt. `art: 'rajput'` may stay |
| `jannigadeva` | Jannigadeva, mounted, sword and shield: rust-red cloth, night-blue turban, short grey beard, dark brown horse | `jannigadeva.png` | rider .77 | 3.9 | nothing new |
| `mallikarjuna` | Mallikarjuna Nayaka, mounted, lance with flag: orange cloth, sea-green turban, chestnut horse | `mallikarjuna.png` | rider .77 | 3.9 | nothing new; lancer's movements |
| `ambadeva` | Ambadeva, young, mounted, lance with flag: no moustache, hair in a knot with a red cloth, sea-green waist cloth, white horse | `ambadeva.png`, `ambadeva_2.png` | rider .77 | 3.9; his `art` is `horseman` (PACE 3.9 too) | nothing new; lancer's movements |
| `kannaranayaka` | Kannara Nayaka, old minister on foot with a long staff: white cloth with green edge, white turban, full white beard | `kannaranayaka.png` | .75 | foot default 5.7 (`art: 'guardsman'`) | he does not fight: the sheet has only idle, walk and hurt (`die` shows `hurt`; `attack` is one standing picture so that nothing breaks). The builder should give him no attack (`atk: 0` or keep him out of fights); if he is made to strike he simply stands |
| `machayanayaka` | Machaya Nayaka, old minister on foot with a long staff: ochre cloth with brick edge, bare grey head with a knot, stout | `machayanayaka.png` | .75 | 5.7 | as `kannaranayaka` |
| `oldrani` | Rani Rudrama Devi in old age (Chandupatla, 1289): white hair, the same king's dress, upright in an open chair on two poles carried by four men, the white royal umbrella fixed behind her | `oldrani.png` | .76; a picture is about 180 px wide in the sheet (the poles), drawn at half | that of `litter` (`art: 'litter'`), 8 walk pictures | only `idle` (1 picture) and `walk` (8); `attack` and `die` show the standing picture, as for `litter`. She never fights and nobody strikes her. `radius` .34 is far smaller than the chair with its bearers (about 1.2 tiles long, .5 wide): `space` about 1.2 if others must not walk through the bearers |
| `ranimessenger` | Messenger to Warangal: a light rider, bare breast, pale waist cloth, head cloth in the owner's colour, the letter in a bamboo tube on his back, no weapon | `ranimessenger.png` | rider .75 | 3.9 (`art: 'horseman'`) | nothing new; animations as `rajput` (idle, walk, attack, attack2, guard, hurt; `die` shows `hurt`), but he has no weapon: in `attack` he only throws up an arm |
| `mahadeva` | King Mahadeva of Devagiri on an elephant with his driver: yellow cloth and yellow sunshade, dark red cloak, long spear | `mahadeva.png`, `_2`, `_3`, `_4` | .87 | that of `elephant` | nothing new; animations as the hero elephants |

Known: she ruled under a king's name and in a man's dress; a carved stone at Bollikunta shows her on a horse, reins in the left hand, sword in the right, the royal umbrella over her (Wikipedia, "Rudrama Devi").
Guessed (ours): the white coat with gold, the crimson waist cloth, the gold band round her hair in place of a crown (no crown of hers is known), her face, the dark horse and its trappings, that the umbrella is white and held by a rider beside her, his dress and horse.
Not liked by the artist: seen from her left the bearer's horse covers the hind half of hers; while she strikes he sits still and only draws the umbrella back a little.

The lords and ministers: only their names are known to us; nothing is told of how any of them looked. All of it is ours: bare breast with a cloth over the shoulder, waist cloth, turban, gold at arm and neck, round hide shield,
straight sword or lance, saddle and stirrups as on all riders of the game. They are told apart by the colour of cloth and turban and by the horse (see the table).
Not liked by the artist: the five lords share one build and two sets of movements, so at the size of the game only colour tells them apart; Gundaya Nayaka's stoutness hardly shows on horseback;
Machaya Nayaka's ochre comes out rather yellow; struck, the ministers lift the staff like a sword for two pictures.
Each lord has one sign besides his colours: Prasaditya a tall white plume, Gundaya Nayaka alone the round shield on his back, Jannigadeva bow and quiver on his back, Ambadeva bare-headed with a top-knot, Mallikarjuna a broad pale sash and a shorter, stockier horse.
The old Rani's chair, its bearers, King Mahadeva's colours and the messenger's looks are ours; known is only that she died in 1289, about eighty years old.

## Emperor Rajaraja Chola's battles in the Telugu country and against the Western Chalukyas (about 999 to 1007). Dress: `tools/blender/vengi.py`

| key | who | sheet | size in the sheet | PACE | needs |
|---|---|---|---|---|---|
| `saktivarman` | Prince Saktivarman of Vengi, mounted, sword and shield: slim, bare breast with a white shawl, white waist cloth, hair in a knot with a plain gold band (no crown), bay horse | `saktivarman.png` | rider .77 | 3.9 (`art: 'horseman'` gives the same) | nothing new; animations as `rajput`: idle, walk, attack, attack2, guard, hurt; `die` shows `hurt` |
| `satyashraya` | King Satyashraya of the Western Chalukyas, mounted, sword and shield: dark red padded coat, pale cloth over the shoulder, high gold-yellow cap, moustache, black horse | `satyashraya.png`, `satyashraya_2.png` | rider .79 | 3.9 (`art: 'rajput'`) | nothing new; as above |
| `bhima` | Jata Choda Bhima on an elephant with his driver: broad, black beard, coat of mail, long spear | `bhima.png`, `bhima_2.png`, `bhima_3.png` | .87 (as the other kings on elephants) | that of `elephant` (`art: 'elephant'`) | nothing new; animations as the hero elephants (idle, walk, attack, hurt; `die` shows `hurt`). |
| `chalukyaspear` | Chalukya Spearman on foot: padded coat, hip cloth and head cloth in the owner's colour, long spear, large round shield | `chalukyaspear.png` | .74 | foot default 5.7 (`art: 'spearman'`) | nothing new. Animations: idle, walk, attack, attack2, guard, hurt, die, rot (he can fall, unlike the heroes) |
| `chalukyaspearbroken` | the same man with his rank broken: shield hanging at the hip, back bent, spear slanting, in every animation but `die` and `rot` | `chalukyaspearbroken.png` | .74 | 5.7 | this is a second sheet, not a unit of its own in `js/data.js`: the mission that breaks the rank (it swaps `u.def` today) must also make the unit draw with the sheet `chalukyaspearbroken`, by whatever field the drawing code reads the sheet key from. Same frame counts and animation names as `chalukyaspear`, so the swap can happen in the middle of a movement |
| `jayasimha` | King Jayasimha II of the Western Chalukyas (Maski, about 1021), mounted, sword and shield: dark green padded coat, yellow cloth over the shoulder, high white cap with green bands, short beard, grey horse | `jayasimha.png`, `jayasimha_2.png` | rider .78 | 3.9 (`art: 'horseman'`) | nothing new; animations as `rajput` |
| `vijayaditya` | Prince Vijayaditya of Vengi on foot, sword and shield: green waist cloth and green turban, pale shoulder cloth, short beard | `vijayaditya.png` | .76 | foot default 5.7 (`art: 'guardsman'`) | nothing new; animations as a swordsman hero (idle, walk, attack, attack2, guard, hurt; `die` shows `hurt`) |
| `rajarajanarendra` | Prince Rajaraja Narendra on foot, young, slim sword and shield: white waist cloth and shawl with a sea-green edge like his father Saktivarman's house, hair in a knot with a gold band, no moustache | `rajarajanarendra.png` | .73 (smaller: he is young) | 5.7 (`art: 'swordsman'`) | nothing new; as above |

Known: only the names, the houses and the outcome of the wars (Wikipedia: "Saktivarman I", "Jata Choda Bhima", "Satyashraya"). Guessed (ours): every face, dress, colour, horse and weapon; they follow the wishes in `docs/writing/figures-needed.md`.
Satyashraya's high cap is ours (the story asks for a high cap; no likeness of him is known). Stirrups as on every rider of the game, though they are doubtful for the year 1000.
Not liked by the artist: on the elephant the king's black beard and mail hardly show at the size of the game, the red head cloths and the elephant's cloth carry him; Saktivarman's small crown at the end of the story is not made (he has the gold band throughout);
the broken spearman still thrusts as hard as the whole one, only his shield hangs and his back is bent; the long spear makes the spearmen's pictures wide (their sheet is larger than that of `spearman`).

## Samrat Skandagupta and Yashodharman against the Hunas (about 455 and 528). Dress: `tools/blender/gupta.py`

| key | who | sheet | size in the sheet | PACE | needs |
|---|---|---|---|---|---|
| `skandaprince` | Prince Skandagupta, mounted, young, plain war dress: pale padded coat, hair in a knot with a gold band, no moustache, sword and shield, bay horse | `skandaprince.png` | rider .76 | 3.9 (`art: 'samudragupta'` rides at the same pace) | nothing new; animations as `rajput` (idle, walk, attack, attack2, guard, hurt; `die` shows `hurt`) |
| `skandagupta` | Samrat Skandagupta, mounted: the dress of Emperor Samudragupta in this game (close coat, cap set with pearls, curls), a red cloak, a white parasol set behind his saddle as the sign of rule, white horse | `skandagupta.png`, `skandagupta_2.png` | rider .81 | 3.9 | nothing new; as above |
| `enemychief` | Commander of the Enemies, mounted, no people shown: dark mail and dark cloth, plain steel helmet, dark shield, black horse | `enemychief.png` | rider .78 | 3.9 (`art: 'horseman'`) | nothing new; as above. His cloak is in the owner's colour, not dark: the cloak always takes it |
| `hunachief` | Leader of the Hunas, mounted, sword: pale belted coat with rust dots and gold edges, gold brow band with two ribbons, moustache, dark horse | `hunachief.png`, `hunachief_2.png` | rider .79 | 3.9; his `art` is `ghuridlancer` but the figure strikes with a sword (movements of `rajput`): `range`/`cooldown` may stay | `die` shows `hurt` |
| `hunaarcher` | Huna Horse Archer: coat of pale felt with edges in the owner's colour, quiver, bow of horn, bare bound head with a brow band, dun horse | `hunaarcher.png`, `hunaarcher_2.png` | rider .75 | that of `ghuridarcher` | nothing new; animations as `ghuridarcher` with `die` (8) and `rot` (5): a common rider, he falls |
| `hunalancer` | Huna Lancer: rust coat, lance with a small flag in the owner's colour, bay horse | `hunalancer.png`, `hunalancer_2.png` | rider .76 | that of `ghuridlancer` | nothing new; `die` and `rot` are there |
| `hunaroyal` | Royal rider of the Huna kings' guard: plates of dark bronze over a wine-red coat, cloak, gold brow band with ribbons, dark shield on the back, lance with flag, black horse | `hunaroyal.png`, `hunaroyal_2.png` | rider .78 | that of `ghuridlancer` | nothing new; `die` and `rot` are there |

Known: Gupta gold coins show the kings' dress; the coins of the Hunas of India show heads bound long, a moustache and no beard, a band with ribbons (Wikipedia: Gupta Empire, Skandagupta, Alchon Huns). Guessed (ours): all colours and faces, the horses, the belted coats and boots of the Hunas after the usual drawings, the commander without a people, the parasol behind Skandagupta's saddle; stirrups, which neither side had.
Not liked by the artist: the long heads hardly show at the size of the game, the Hunas are told by coat, bare head and horse cloth; the Huna horses wear the same harness with bells and tassels as Indian horses, which is too rich for them; in the red owner's colour the rust lancer is nearly all red.
`hunarider` and `hunaelephant` have their dress in `gupta.py` but are not rendered (the campaign rests); `skanda` is an older figure.

## Emperor Rajendra Chola's march to the Ganges (about 1022) and raid on Srivijaya (about 1025). Dress: `tools/blender/rajendra.py`

| key | who | sheet | size | PACE | needs |
|---|---|---|---|---|---|
| `araiyan` | General Araiyan Rajarajan on foot: long spear, round red and white shield, white cloth, red hip cloth, hair in a knot, gold arm rings | `araiyan.png` | .77 | foot default 5.7 | he fights with a spear, not a sword; `die` shows `hurt` |
| `fleetcommander` | Commander of the Chola fleet on foot (name not recorded): sea-green cloth, white turban, short beard, sword and shield | `fleetcommander.png` | .76 | 5.7 | `die` shows `hurt` |
| `sangrama` | King Sangrama Vijayottunggavarman on foot: patterned cloth to the ankle, bare breast, plain pointed gold crown in tiers, sword and shield | `sangrama.png` | .76 | 5.7 | `die` shows `hurt` |
| `srivijayasoldier` | Srivijayan soldier: spear, long shield, short striped cloth and head cloth in the owner's colour | `srivijayasoldier.png` | .73 | 5.7 | a common soldier with `die` and `rot`; the key is not in data.js yet |
| `forestbowman` | Bowman of the forest: green hip cloth, hair in a knot, quiver, long bow | `forestbowman.png` | .73 | that of the foot archer | has `die` and `rot` |
| `mahipala` | King Mahipala, mounted: low crown of gold leaves, orange shoulder cloth, white cloth, sword and shield, white horse | `mahipala.png`, `_2` | rider .79 | 3.9 | `die` shows `hurt` |
| `indraratha` | King Indraratha on an elephant with a tower: bow, guard and driver in green, green and white sunshade | `indraratha.png`, `_2`, `_3` | .87 | that of `warelephant` | he shoots from the tower; `die` shows `hurt` |

Known: only the names and the wars. Guessed (ours): all dress, colours, faces and arms. King Sangrama's cloth and crown follow the usual descriptions of Javanese and Sumatran sculpture from memory; no source was looked up for them.
Not liked by the artist: King Mahipala's crown is small at the size of the game; King Indraratha's cloak and turban are in the owner's colour, so green shows only on his men and the sunshade; the forest bowman is dark and his bow is hard to see when he walks.

## The siege of Vellore (1677-78) and the last ride of Chhatrapati Shivaji Maharaj (November 1679). Dress: `tools/blender/vellore.py`

| key | who | sheet | needs |
|---|---|---|---|
| `narahari` | Narahari Rudra on foot: blue quilted coat, orange turban, sword and shield | `narahari.png` | foot default; `die` shows `hurt` |
| `abdullahkhan` | Abdullah Khan on foot, stout, tall white wound turban with a red point, full beard: plate coat over green cloth, sword and shield | `abdullahkhan.png` | foot default; `die` shows `hurt` |
| `grainbearer` | Bearer with a sack of rice on his shoulder: bare breast, earth-coloured cloth, head cloth in the owner's colour | `grainbearer.png` | no attack; stands, walks, is struck; `die` shows `hurt` (no lying picture) |
| `bahirji` | Bahirji Naik, mounted: brown coat, dark cloak, green turban, short beard | `bahirji.png` | PACE 3.9; `die` shows `hurt` |
| `sidhoji` | Sidhoji Nimbalkar, mounted: mail over saffron, white turban | `sidhoji.png` | PACE 3.9; `die` shows `hurt`: he falls in the story, but a legend gets no picture of it |
| `ranmastkhan` | Ranmast Khan, mounted: mail with gold, spired helmet, dark red cloth, full beard | `ranmastkhan.png` | PACE 3.9; `die` shows `hurt` |
| `tiredrider` | Tired Maratha rider: worn pale coat, turban in the owner's colour | `tiredrider.png` | PACE 3.9; has `die` and `rot` |
| `jalnaload` | The load from Jalna on a pack horse, a man leading it | `jalnaload.png` | `attack` shows it standing; state `left`: the horse stands alone with its load, unharmed; `die` shows this |

Known: the names and what they did (`docs/places/vellore.md`, `lastride.md`). Guessed (ours): every face, dress and colour. No ox is used.
Not liked by the artist: the dark skins of Abdullah Khan and Bahirji Naik leave little of the face at the size of the game; Bahirji's cloak hides his coat from behind.

## Leaders who were played by an ordinary soldier's picture. Dress: `tools/blender/standins.py`; list and places: `tools/jobs/mends/standins.md`

| key | who | sheet | needs |
|---|---|---|---|
| `husainmirza` | Muhammad Husain Mirza, mounted: gold plates, gold helmet, pale horse | `husainmirza.png` | own unit in `standins.patch`; `die` shows `hurt` |
| `chhatrasal` | Maharaja Chhatrasal on foot, 78 years old: long white coat, flat orange turban, white beard, sword, dark shield with brass knobs | `chhatrasal.png` | the unit was there already; `die` shows `hurt` |
| `ikhtiyar` | Ikhtiyar-ul-Mulk, mounted | `ikhtiyar.png` | as `husainmirza` |
| `shahbazkhan` | Shahbaz Khan, mounted: green coat, white turban with a dark plume, full beard, brown horse | `shahbazkhan.png` | as `husainmirza` |
| `jalaluddin` | Sultan Jalaluddin Khalji, mounted, about 70: dark blue coat, brown cloak, white turban and beard, white horse | `jalaluddin.png` | as `husainmirza` |
| `ramya` | Ramya, mounted: orange turban, steel breastplate, sword | `ramya.png` | as `husainmirza` |
| `shadikhan` | Shadi Khan Kakar, mounted: green clothes, cream turban, lance | `shadikhan.png`, `_2` | as `husainmirza` |
| `azizkoka` | Mirza Aziz Koka, mounted: pale blue coat, dark plume, lance, dappled grey horse | `azizkoka.png`, `_2` | as `husainmirza` |
| `dewaircommander` | Commander of the Post at Dewair, mounted: blue coat, mail, helmet in an orange turban, lance, dark horse | `dewaircommander.png`, `_2` | as `husainmirza`; `standins_dewair.patch` |

Known: the names and where they fought. Guessed (ours): every face, dress and colour. No picture from their lifetime was seen. Portraits: `tools/blender/busts.py`.
