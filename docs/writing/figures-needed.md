# Who has to be modelled: the fourteen coming legends

Taken from `docs/writing/<legend>.json` and the descriptions in `docs/writing/pages/<id>.json`; the full sources stand there. Most important first.

- **"Guessed"** means our own design. A **source** may cover only the kind of dress, not the face. Many paintings were known to us only from the museum's description or a search result; the pages say which. Look at the picture before modelling.
- **Stand-in** is the key of a figure the game has now (list `PERSON` in `js/cries.js`). The stand-in is only near in type, not in dress.
- One figure can serve many chapters: see "Shared soldiers" at the end before making a soldier twice.

## Hammira (1291 to 1301)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Hammira | all four | foot; horse in the last sortie | About 30 to 40, strong, moustache. White cotton garment, red shawl, sword; for the last day saffron cloth and mail. | guessed | `prince` |
| Muhammad Shah, Mongol guest | `hinduvat`, `stone`, `lastgate` | horse | About 35. Long side-tied coat, helmet or felt hat with fur edge, bow and bow case. | dress: Jami al-tawarikh, about 1314; face guessed | `ghuridarcher` |
| Stone thrower with crew | `ranthambore`, `stone`, `lastgate` | machine on foot | Wooden frame, long beam, ropes, heap of round stones; men in short cotton coats. | machines: Barani and the Hammira Mahakavya; form guessed | `siegegun` |
| Virama, his brother | `hinduvat`, `stone`, `lastgate` | foot or horse | About 30, like Hammira without the red shawl. Sword, round shield, bow. | guessed | `amarsingh` |
| Nusrat Khan | `stone` | horse | About 45, short beard. Helmet with cloth wound round it, long coat with iron plates, riding whip. | guessed | `muizz` |
| Ulugh Khan | `hinduvat`, `stone` | horse | About 35, dark beard. Mail under a long coat, helmet with cloth. | guessed | `ghuridlancer` |
| Jaja | `lastgate` | foot | Older officer, grey hair. Mail or padded coat, straight sword, bunch of keys. | guessed | `bajiprabhu` |
| Alauddin Khalji | `lastgate` | foot, by his tent | About 35, dark beard. Thick quilted coat, small wound turban; no fighter in the chapter. | guessed | `shaistakhan` |

### Order: the four most needed figures of Hammira
The four chapters are in the game with stand-ins. In this order. The full links stand in `docs/writing/pages/<id>.json`. No picture of Hammira's own time is known to us, so everything marked "ours" is our design. The Persian pictures are known to us from their description only: look at them before modelling. The player's colour (pure magenta) goes where it says **colour**.

| | Figure | Key in `js/data.js` | Clothes | Weapons | Moves needed | What the source gives |
|---|---|---|---|---|---|---|
| 1 | **Hammira** | `hammira` | White cotton cloth, wound and tucked at the knee, bare or lightly padded chest, red shawl over one shoulder (**colour** as a sash), hair tied up, moustache, gold ring in the ear. Age 30 to 40. No crown. | Straight sword, round leather shield | On a horse: stand, ride, strike, fall. He rides in the game | Dress ours, after memorial stones and temple carvings of western India in general. Saffron on the last day: K. S. Lal, page 112, perhaps a later way of telling it; only for a story picture |
| 2 | **Muhammad Shah**, the Mongol guest, and with a plainer coat and no gold his men | `muhammadshah`, `mongolguest` | Long coat closed at the right side, belt, trousers in soft boots, felt hat with a fur edge or a round helmet. **Colour** on the saddle cloth. Age about 35 | Short curved bow, bow case and quiver at the belt, sabre | On a horse: stand, ride, shoot, fall | Coats, hats and bow cases: pictures of the Jami al-tawarikh, Iran, about 1314. Face ours |
| 3 | **Horseman of the Delhi sultans**, about 1300 | `delhihorse` | Long coat to the calf over mail or small iron plates, helmet with cloth wound round it, boots. **Colour** on coat edge and saddle cloth. Horse without armour | Lance with a small pennon, sabre, round shield | On a horse: stand, ride, thrust, fall. With other colours he serves as Lodi and Malwa rider in Rana Sanga | The riders in the same Persian pictures are the nearest in time; that Delhi looked alike is our guess |
| 4 | **Crew of the stone thrower**, four men; the machine itself is finished (`stonethrower`) | none yet | Bare chest or short cotton coat, cloth to the knee, headcloth (**colour**), bare feet | None. Two pull ropes, one lays the stone, one gives the sign | Stand; pull and let go, in time with the arm; no death of their own. Made for the same eight directions as the machine | Beams pulled down by ropes or a weight: the same pictures. Which kind stood at Ranthambore is not known. That both sides had them: Barani and the Hammira Mahakavya |

## Rana Sanga (1517 to 1527)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Rana Sanga | all five | horse | About 35 to 45, very strong, fair, large eyes, one eye closed for ever, scars. Saffron turban, padded coat, sword in the right hand. **From the end of `khatoli` on: no left arm (sleeve pinned) and one stiff leg.** | wounds and build: Sarda 1918 and Tod; dress guessed | `mewarhorse` |
| Babur | `khanwa` | horse | 44, slim, short dark beard. Long quilted coat, Central Asian turban, bow and sabre. | paintings for the Baburnama, about 1590 | `mughalbow` |
| Wagon line: chained carts, matchlock men, gunners | `khanwa` | on foot | Ox carts without oxen, tied with iron chains; between them men with matchlocks in short coats, and bronze cannon. | Babur's own report; form after paintings of about 1590 | `supplycart`, `matchlockman`, `cannon` |
| Mahmud Khalji of Malwa | `gagron` | horse | About 35, slim, black beard. Gold embroidered coat over mail, white turban with a small jewel. Must be taken alive. | dress: Nimatnama, Mandu, about 1500; face guessed | `rustamzaman` |
| Ibrahim Lodi | `khatoli` | horse | Young, short beard. Mail, helmet with wound turban, straight or slightly curved sword. | guessed | `hakimkhan` |
| Hasan Khan of Mewat | `bayana`, `khanwa` | horse | Strong man of middle age. Dark Afghan coat, wound turban, sword and round shield. | guessed | `hakimkhan` |
| Ajja of the Jhala clan | `khanwa` | elephant | About 50, grey moustache. Mail with red sash; sits under the royal umbrella. | the deed is tradition; look guessed | `jhala` |
| Mian Husain | `dholpur` | horse | Elderly Afghan officer, trimmed white beard. Turban over a mail collar, long dark blue coat. Stands and watches. | guessed | `savar` |

## Rani Durgavati (1555 to 1564)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Rani Durgavati | all three | elephant; on foot in stories | About 35 to 40. Dark red sari tucked up, coat of mail over it, pointed steel helmet, bow; roofed red and green seat. | armour, helmet, elephant: Akbarnama vol. 2; seat: Akbarnama painting, V&A IS.2:35-1896; face guessed | `warelephant`; on foot `naiki` |
| Sarman, her elephant | `narrai2` | elephant | Tall and fast; white cloth with spots, red and gold seat with a roof. Never shown hurt. | the same painting | `warelephant` |
| Gond archer | all three | foot | Short white or brown cotton cloth, plain cloth headband, bamboo bow; some with spear and round shield. No feathers, no paint. | guessed; no picture of the time found | `bhil` |
| Asaf Khan | `narrai`, `narrai2` | horse | Mughal governor of middle age. Long coat over mail, helmet or flat turban, sabre. | dress: Akbarnama paintings, about 1590; face guessed | `mansingh` |
| Bir Narayan, her son | `narrai`, `narrai2` | horse | About 18. Mail with a yellow sash, sword; in `bazbahadur` a boy of ten in a yellow coat, only in the story. | guessed | `amarsingh` |
| Baz Bahadur | `bazbahadur` | horse | About 25, slim, short dark beard. Fine green coat with gold edges, turban. | court dress: Akbarnama paintings, about 1590; face guessed | `rustamzaman` |
| Adhar, her minister | all three | foot; sits on her elephant in `narrai2` | Old, white beard. White coat and turban, no weapon. | guessed | `bhamashah` |

## Chand Bibi (1595 to 1600)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Chand Bibi | `ahmednagar`; tower scene in `sonpet` | foot | About 45. Long dark green robe, coat of mail over it, white veil below the eyes, drawn straight sword. | veil, armour, sword: Ferishta; colours and face guessed. The picture in New York (about 1700) is no portrait | `naiki` |
| Mason and digger, men and women | `ahmednagar` | foot | Short cotton cloth or sari, basket on the head, trowel, spade. | that all helped: Ferishta and a court writer; look guessed | `villager` |
| Suhail Khan | `sonpet` | horse; on foot by the guns | About 45, tall, African features, no beard. White cotton coat over mail, wide sash, sword. | eunuch: Ferishta; African family likely, not proved; dress guessed | `bijapurhorse` |
| Rahim, the Khan-i-Khanan | `ahmednagar`, `sonpet` | horse | About 40, slim, dark beard. Flat Mughal turban, long coat, sabre; white horse. | portrait by Hashim, Freer Gallery (seen only as a search result) | `mansingh` |
| Raja Ali Khan of Khandesh | `sonpet` | horse | About 55, short grey beard. Mail, helmet; brown horse, red saddle cloth. | guessed | `rustamzaman` |
| Prince Murad | `ahmednagar` | horse | Mid twenties, thin moustache. Fine Mughal coat, flat turban. Commands, does not fight. | dress of the time; face guessed | `mughalhorse` |

## Lachit Borphukan (1667 to 1671)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Lachit | all four | foot; boat in `saraighat` | Broad face, strong, middle age. Cloth round the hips, shoulder cloth, war cap, long straight-backed sword. In `saraighat` ill: pale, a blanket round him. | no picture of his time known; cloths: the Fathiyah, 1662 to 1663; the rest guessed | `guardsman` |
| Ahom war boat with rowers | `saraighat`, `itakhuli` | boat | Long, low and narrow, many rowers in hip cloths and head cloths, archers and gunners between them. | the Hastividyarnava of 1734 (not seen by us); first look at it | none; new model |
| Mughal gunboat | `saraighat`, `itakhuli` | boat | Large, high ends, guns in front, awning at the back for the officer. | Akbarnama paintings, for example V&A O9282 | none; new model |
| Ahom soldier: spear, bow, matchlock | all four | foot | Hip cloth, cloth for shoulder and head, bare feet. Three weapons on one body. | cloths: the Fathiyah; the rest guessed | `spearman`, `archer`, `matchlockman` |
| Raja Ram Singh of Amber | `earthwall`, `alaboi`, `saraighat` | horse; on foot in talks | Middle age, full moustache. White muslin coat, striped sash, small flat turban. | portrait, about 1680 to 1685, Cleveland Museum of Art (from its description) | `mansingh` |
| Bagh Hazarika | `itakhuli` | foot | Young, quick. Dark hip cloth, bare shoulders, water skin or bamboo pipe, short knife. | tradition; look guessed | `bhil` |
| Madanavati | `alaboi` | horse | Rider in a man's mail and helmet; the face hardly seen. Nobody knows whether it was a woman. | Assamese chronicles in Bhuyan; look guessed | `mughalhorse` |

## Bajirao (1728 to 1738)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Bajirao | all four | horse | 27 to 37, slim, moustache, no beard. Plain white cotton coat with sash, small orange or red turban, long spear or straight sword; dusty. | later pictures: Chitrashala print after an 18th-century painting | `marathahorse` |
| Nizam Asaf Jah | `palkhed`, `bhopal` | foot; elephant on the march | 56, grey beard, then 66, white beard. Green long coat (in 1737 with small red flowers), dark red cap turban, long sword. | portrait, about 1745, British Library Add Or 3848 | `shaistakhan` |
| Maratha light rider | all four | horse | Short coat, tight trousers, small turban; very long spear, grain bag at the saddle. | needs a picture of the time; we found none | `marathahorse` |
| Camel gun with rider | `bhopal` | camel | Small swivel gun on the saddle; rider in Mughal coat and turban. | camel guns: Bajirao's letters; form guessed | none; new model |
| Chhatrasal | `jaitpur` | foot or horse | Almost 80, upright, white beard, long moustache. Flat orange turban, white coat, small black round shield with brass studs. | later picture, Wikimedia Commons | `firangoji` |
| Muhammad Khan Bangash | `jaitpur` | horse | About 65, tall, thin, white beard. Brown coat over mail, plain turban, sabre. | guessed | `dilerkhan` |
| Malhar Rao Holkar and Ranoji Shinde | `palkhed`, `delhi`, `bhopal` | horse | Two Maratha captains of 30 to 45. Like the light rider, with a better coat and different turban colours. | guessed | `netaji` |
| Raja Shiv Singh | `delhi` | horse | Grey beard, Rajput officer of the emperor. Mail, saffron turban, sabre. | guessed | `rajput` |

## Marthanda Varma (1739 to 1747)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Marthanda Varma | all three | foot | 33 to 41. White hip cloth with gold edge, bare chest or shoulder cloth, hair in a knot, little jewellery, straight sword. | guessed from the general dress of the Nairs; look for a picture first | `prince` |
| Nair soldier: sword, bow, matchlock | all three | foot | Bare to the waist, white hip cloth, hair in a knot; round shield painted in rings, or bow, or long matchlock. | Canter Visscher, Letters from Malabar, about 1717 to 1723 | `mavala`, `archer`, `matchlockman` |
| Dutch soldier | `varkala`, `colachel` | foot | Dark blue coat, white crossbelt, black three-cornered hat, flintlock with bayonet. | general dress of the Company's troops; no picture from Colachel | `matchlockman` |
| Eustache de Lannoy | `colachel`, `kayamkulam` | foot | 25 to 32, brown hair tied back. Worn blue coat; as drill master a plain blue coat and a cane. | born 1715; no portrait from his life; look guessed | `matchlockman` |
| Drilled guard of Travancore | `kayamkulam` | foot | Short red coat, white cloth to the knee, bare feet, worn straw hat, flintlock. | dressed and armed like Europeans, later in red uniforms; many were small farmers, not Nairs (M. de Lannoy); that the coats were red in 1742 is guessed. Not bare-chested | `matchlockman` |
| Achyuta Variyar | `kayamkulam` | foot | Old, thin, white hair in a knot. White cloth, straight sword, round shield in red, black and yellow rings. | guessed | `bajiprabhu` |
| Fisher and fishing boat | `colachel` | foot and boat | Men and women in short checked or white cloths; long planked boat, nets. | guessed after the coast of today | `villager`; boat: new model |
| Commander Rijtel | `colachel` | foot | Officer of middle age, tired. Blue coat with a sash, hat, short sword. | name and death from Dutch papers; look guessed | `matchlockman` |

# The seven newest legends: texts only so far
There are no picture pages for them yet, so nearly every look here is our own design. Before modelling look at the pictures named.

## Krishnadevaraya (1509 to 1520)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Krishnadevaraya | all four | horse; on foot in stories | About 40 to 50, strong, moustache. Tall pointed cloth cap, white cotton garment with gold edge, sash; coat of mail or padded coat in battle, straight sword. | bronze figure at Tirumala that bears his name (cap and dress, from memory); battle dress guessed | `prince` |
| Timmarasu, his minister | `diwani`, `kondavidu` | foot | Old, white moustache. Plain white cloth and shawl, tall cap, a purse and no weapon. | guessed | `bhamashah` |
| Soldier of Vijayanagara: spear, bow, sword | all four | foot | Hip cloth or short trousers, padded coat or bare chest, small turban, round shield. | reliefs at Hampi show such soldiers (from memory); details guessed | `spearman`, `archer` |
| Gunner of Bijapur with cannon | `raichur` | on foot | Long cotton coat, turban; bronze cannon behind an earth bank. | the guns: Nuniz; look guessed | `cannon` |
| Portuguese with matchlock | `raichur` | foot | Short jacket, breeches, flat cap or steel helmet, matchlock. | Portuguese in India on tapestries for João de Castro, 16th century; details guessed | `matchlockman` |
| Ismail Adil Shah | `raichur` | elephant or horse | Young, short beard. Long coat, turban with a tall cap inside, mail. Stays behind his army. | guessed | `rustamzaman` |

## Rajendra Chola (about 1021 to 1025)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Rajendra | `maski`; camp scene in `ganges` | foot or elephant | About 50 or older, strong. Bare chest, white hip cloth with gold edge, hair tied up high, few jewels, sword. | relief at Gangaikonda Cholapuram often taken for him (from memory); face guessed | `prince` |
| Chola sea ship | `srivijaya` | ship | Broad wooden sailing ship, planks sewn or nailed, two masts, soldiers on deck. | nobody knows how they looked; guessed | none; new model |
| Chola soldier: spear, sword, bow | all three | foot | Bare chest, short hip cloth, hair in a knot, round or long shield. | the game's Chola guard; details guessed | `cholaguard` |
| Araiyan Rajarajan, the general | `maski`, `ganges` | horse or elephant | About 45, moustache. As the soldiers, with a gold band on the arm and a shoulder cloth. | guessed | `guardsman` |
| Carrier with the water jar | `ganges` | foot | Young man, hip cloth, round metal jar carried on the head. | jars of water: the Thiruvalangadu plates; look guessed | `villager` |
| King Sangrama and his palace guard | `srivijaya` | foot | Patterned wrapped cloth to the ankle, bare chest, gold crown; guards with spears. | guessed; look first at sculpture from Sumatra and Java | `prince`, `spearman` |

## Rudrama Devi (about 1262 to 1289)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Rudrama Devi | all three | horse or elephant; on foot in stories | About 50 in the first two chapters, very old in the last. Man's royal dress: hip cloth, short coat, sash, dagger, sword and round shield; in the last chapter white hair and a shawl. | two sculptures at Bollikunta said to show her (from memory); age and colours guessed | `naiki` |
| Mallikarjuna, her general | `chandupatla` | foot | Older man, strong, grey moustache. Padded coat, sword and shield. | guessed | `bajiprabhu` |
| Kakatiya soldier: spear and bow | all three | foot | Hip cloth, bare chest or padded coat, small head cloth, round shield. | reliefs of the Kakatiya time (from memory); details guessed | `spearman`, `archer` |
| Lord with riders | `orugallu` | horse | Four lords with one body and different colours: moustache, turban, shawl, sword. | guessed | `horseman` |
| Mahadeva of Devagiri | `warangal` | elephant | Middle age, moustache. Crown or high cap, gold edged cloth, umbrella over the seat. | guessed | `elephant` |
| Ambadeva | `chandupatla` | horse | About 45, hard face, black moustache. Padded coat, turban, spear. | guessed | `rajput` |

## Rajaraja Chola (about 988 to 1008)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Rajaraja | all three | foot or elephant | About 40 to 55. Like Rajendra: bare chest, white hip cloth with gold edge, hair tied up high, sword. One model may serve both, with another face. | painting in the great temple at Thanjavur often taken for him (from memory); face guessed | `prince` |
| Warship on the beach | `kandalur` | stands; two go to sea | Long wooden boat with mast and oars, lying on sand; must be able to burn. | guessed | none; new model |
| Saktivarman | `saktivarman` | horse | About 35, slim, friendly. White cloth, shawl, small crown only at the end. | guessed | `amarsingh` |
| Jata Choda Bhima | `saktivarman` | elephant | About 50, broad, black beard. Mail or padded coat, spear. | guessed | `warelephant` |
| Chalukya spearman | `satyashraya` | foot | Hip cloth, padded coat, long spear, large round shield. | guessed | `spearman` |
| Satyashraya | `satyashraya` | horse | About 45, moustache. Gold edged cloth over a padded coat, high cap, sword. | guessed | `pulakeshin` |

## Chandragupta Maurya (about 322 to 303 BCE)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Chandragupta | all three | foot, horse; elephant in `seleucus` | About 20, later 40. White hip cloth and shoulder cloth, turban with a knot in front, large earrings, bow and broad sword. | no picture of his time; dress after figures of the 2nd and 1st centuries BCE (from memory) | `prince` |
| Chanakya | `hotdish`, `pataliputra` | foot | Older, thin, shaved head with one lock of hair, plain cloth, no weapon. | legend; look guessed | `bhamashah` |
| Nanda and Maurya soldier, chariot and elephant | all three | foot, chariot, elephant | Archer with a bow as long as a man, spearman with a tall shield of hide, chariot with two horses. | Greek writers on Alexander's war (from memory) | `archer`, `chariot`, `warelephant` |
| Soldier of Seleucus with long pike | `seleucus` | foot | Greek helmet, linen or bronze armour, very long pike, small round shield. | Alexander's soldiers, already in the game | `phalangite` |
| Seleucus | `seleucus` | horse | About 53, broad, clean shaven, headband. Bronze armour, purple cloak. | coins and a bronze head said to be his (from memory) | `alexander` |
| Bhaddasala | `pataliputra` | elephant | About 50, black moustache, turban, broad belt. | name only, in the Milindapanha; look guessed | `warelephant` |

## Samrat Samudragupta (about 345 to 350) and Pulakeshin II at Puri (about 615)
| Name (type in js/data.js) | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Four kings of the forest (`forestking`) | `forestkings` | foot | About 40, strong, proud. Hip cloth and leather belt, long bow, broad necklace of beads, one feather or flower in the tied hair. A king, not a wild man. | no names, no picture known; guessed | `archer` |
| King of the Long Valley (`valleyking`) | `forestkings` | elephant | About 65, white moustache, calm. The same dress in richer cloth, bow, elephant without a big seat. | guessed | `warelephant` |
| King Ugrasena of Palakka (`ugrasena`) | `kanchi` | horse | About 45. Hip cloth, broad gold belt, turban, sword. | name on the pillar; look guessed | `horseman` |
| King Nilaraja of Avamukta (`nilaraja`) | `kanchi` | chariot | About 30, bow, thin gold band in the hair. | name on the pillar; look guessed | `chariot` |
| King Hastivarman of Vengi (`hastivarman`) | `kanchi` | elephant | About 50, heavy, armlets, spear. | name on the pillar; look guessed | `elephant` |
| Prince Vishnugopa of Kanchi (`vishnugopa`) | `kanchi` | elephant | About 35, slim, tall narrow crown of a Pallava prince, bow. | name on the pillar; crown after later Pallava carvings (from memory) | `warelephant` |
| Lord of Puri (`puriking`) | `puri` | foot | About 50, sun-browned, hip cloth and shoulder cloth, pearls, straight sword and round shield. | no name, no picture known; guessed | `swordsman` |

Samrat Samudragupta and Pulakeshin II still ride as `horseman`. None of these figures needs a picture of dying: they give themselves up.

## Skandagupta (about 455 to 457)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Skandagupta | both | foot, horse | About 30, slim. Short belted coat and trousers for the ride, long hair, large earrings, bow; in `bareearth` earth on his clothes and no crown. | bow and dress: gold coins of the Gupta kings (from memory); face guessed | `samudragupta` |
| Huna horse archer | both | horse | Long belted coat, trousers in soft boots, short hair with a headband, bow, long straight sword. | portrait coins of Huna kings (from memory); the rest guessed | `ghuridarcher` |
| Gupta archer and spearman | both | foot | Hip cloth, bare or lightly padded chest, thick loose hair, bow as tall as the man or tall shield. | paintings of Ajanta and carvings of the time (from memory) | `archer`, `spearman` |

In `bareearth` nobody knows who the enemy was. Use Gupta soldiers in the other colour, not Hunas. The riders serve in `granaries`, `risthal` and `sondani`.

## Yashodharman (about 515 to 528)
| Name | Chapters | Moves | Look | Source or guessed | Stand-in |
|---|---|---|---|---|---|
| Prakashadharma | `risthal` | foot | About 45, broad, calm. White hip cloth, broad belt, turban, spear. | no picture known to us; guessed | `kelhana` |
| Yashodharman | `sondani` | elephant or horse | About 30, moustache, long hair under a narrow gold band, bow. | no picture known to us; guessed | `samudragupta` |
| Toramana | `risthal` | horse | About 55, lean, beard short, long coat, headband with a small crescent. | coins that bear his name (from memory); the rest guessed | `muizz` |
| Mihirakula | `sondani` | horse | About 30, his father’s coat and headband in richer cloth, straight back. Proud, not cruel in the face. | coins that bear his name (from memory); the rest guessed | `ghuridlancer` |

## Shared soldiers: make once, use often
| Figure | Serves |
|---|---|
| Rajput foot and rider, 13th to 16th century | Hammira, Rana Sanga |
| Horseman of the Delhi sultans, about 1300; with other colours Lodi and Malwa horse | Hammira, Rana Sanga, `bazbahadur` |
| Mughal rider, matchlock man and gunner | `khanwa` (older dress), Durgavati, Chand Bibi, Lachit, Bajirao |
| Soldier and rider of the Deccan | Chand Bibi, `palkhed` |
| Maratha rider | Shivaji's chapters, Bajirao |
| Chola soldier, foot | Rajaraja, Rajendra |
| Rider and foot of the Deccan sultans | `diwani`, `raichur`, with those of Chand Bibi |
| Soldiers of Alexander | `seleucus`, with the chapter of Porus |

**New models with no stand-in at all:** Ahom war boat, Mughal gunboat, fishing boat, camel gun, Chola sea ship, warship on the beach (one ship may serve both). The stone thrower is finished (without its crew).
