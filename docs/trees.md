# Trees of India: how they are made and what they follow

Every tree is modelled in Blender by our own scripts and turned into a pixel sprite. No picture was copied; only descriptions were read.

- `tools/blender/trees.py`: broad-leaved trees. `tools/blender/palms.py`: palms, bamboo, conifers, low plants, dead wood.
- `tools/blender/stages.py <folder> <name>`: how a tree is felled. The fall itself is not drawn: `js/using.js` tips the picture over.
- `tools/blender/trees.py <folder> install`: gives every kind its own green (`LEAF`), makes the pictures a sixth smaller and puts them and the felling sheets into the game. `palms.py <folder> install` does the same for its plants.
- `js/trees.js`: the list of names, written by `tools/trees_list.py`; a kind is listed only when all its pictures are there. `js/grove.js`: which tree stands where.

**Size.** Heights are shortened: a real sal of 25 m would be 15 times as tall as a man; ours is about 3 times (drawn at 3.6, then made smaller by a sixth, because the crowns hid riders). The order is true: silk-cotton, sal and arjuna are the highest, then teak and the figs, then mango and ashoka, then babul and khejri.

**Colour.** Judge it in a match, never on a lawn picture: the ground of the game is brown and dull. Mango stays dark with quiet bronze leaves, otherwise it looks like a fruit grove, which is food.

**View.** At the start of a match no broad crown stands up to three tiles before anybody (`clearView` in `js/grove.js`).

**Never cut.** Pipal, banyan and khejri are holy to many, so they are never wood in the game. They stand alone by wells, villages, roads and fields (`sacred` in `js/flora.js`); nobody can choose, cut or burn them, or build over them. The amount of wood on a map is the same. Never put these three into the wood lists of `js/grove.js`.

**Respect.** No thread, red mark, lamp or sign is put on any tree. One peepal has the plain brick seat that villages build.

## What each kind follows

| Kind | Taken from the living tree | Read in |
|---|---|---|
| Sal, *Shorea robusta* | Long straight bole without branches, dark furrowed bark, spreading crown; cream flowers are not shown | ICRAF tree database |
| Teak, *Tectona grandis* | Grey-brown bark, fluted foot, very large leaves, big white flower heads at the top | ICRAF, PROSEA |
| Banyan, *Ficus benghalensis* | Roots from the branches become trunks; crown wider than the tree is high | ICRAF, Wikipedia |
| Peepal, *Ficus religiosa* | Heart leaves with a tip of 2 to 5 cm, no hanging roots. The fluted trunk is ours: one source calls the trunk regular, with low buttresses | ICRAF |
| Neem, *Azadirachta indica* | Dense round crown as wide as the tree is high, leaflets in rows | Wikipedia |
| Kadamba, *Neolamarckia cadamba* | Straight bole, level branches, flowers in round heads | Uttarakhand state (UCOST), Wikipedia |
| Arjuna, *Terminalia arjuna* | Buttressed trunk, smooth pinkish grey bark that peels in thin sheets, branches hanging down, on river banks | ICRAF, Wikipedia |
| Silk-cotton (semal), *Bombax ceiba* | Buttresses, cone-shaped thorns on the young trunk, branches in level whorls, red cups at the twig ends before the leaves come | Wikipedia, FAO Ecocrop |
| Palash, *Butea monosperma* | Small, three leaflets on a stalk. Crooked trunk and orange flowers on bare wood: general knowledge | Wikipedia |
| Khejri, *Prosopis cineraria* | Crooked trunk, thin open crown, thorns, lopped for fodder, deep root, so no roots are seen | FAO Ecocrop, ICRAF |
| Coconut, *Cocos nucifera* | Smooth ringed stem, many thin roots at the foot, long feathers | Wikipedia |
| Ashoka, *Saraca asoca* | Small tree; hanging leaves and orange flower heads: general knowledge | Wikipedia |

From general knowledge only, not looked up: mango, tamarind, jackfruit, jamun, shisham, amaltas, babul. In December 2025 Wikipedia refused most of our requests, so the articles themselves were read for neem, coconut and ashoka only; the others were read as search summaries.

Not true to one season: silk-cotton and palash (spring), amaltas (early summer) and mango fruit (summer) can stand on the same map.
