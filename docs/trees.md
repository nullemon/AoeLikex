# Trees of India: how they are made and what they follow

Every tree is modelled in Blender by our own scripts and turned into a pixel sprite. No picture was copied; only descriptions were read.

- `tools/blender/trees.py`: broad-leaved trees. `tools/blender/palms.py`: palms, bamboo, conifers, low plants, dead wood.
- `tools/blender/stages.py <folder> <name>`: how a tree is felled. The fall itself is not drawn: `js/using.js` tips the picture over.
- `tools/blender/trees.py <folder> install`: freshens the leaves and copies pictures and felling sheets into the game.
- `js/trees.js`: the list of names. `js/grove.js`: which tree stands where.

**Size.** Heights are shortened: a real sal of 25 m would be 15 times as tall as a man; ours is 3.6 times. The order is true: silk-cotton, sal and arjuna are the highest, then teak and the figs, then mango and ashoka, then babul and khejri.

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
