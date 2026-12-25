# The regions of the open match

Eight real pieces of India on which an open match is played. Recipe: `tools/geo/regions.json`, cut by `tools/geo/regions.py` into `js/lands/regions.js`; laid out by `js/regions.js`; the towns by `js/towns.js` ([towns.md](towns.md)). Built 25 December 2026.
**(x)** = read only as an extract in a search result, or remembered. Plans: `plan-regions.png`.

**What the match is.** The land and the two powers of each age are real. The match on it is **not history**, and the set-up sheet says "a match on the land of ...".

## How a region becomes a field
- Heights: Terrain Tiles on AWS (SRTM and others), about 30 m wide, seen from today's satellites. North is up. One scale in both directions, except on the Narmada (below).
- One region serves all three sizes of field. Since 25 December the fields are 100, 128 and 152 tiles (before: 72, 100 and 128; saved games of those sizes still open). The small field shows the same country with fewer, larger tiles: 1 tile is 139 to 364 m on the small, 109 to 286 m on the middle and 92 to 241 m on the large one.
- Rivers are kept as lines and drawn at least 2.6 tiles wide. On every region they are therefore **far wider than real**. Their places follow the measured valley.
- Too steep to walk: measured slope. The level ground round each hall (11.5 tiles; 7.5 by the Kaveri) is cleared of rock, and within 16 tiles more rock is levelled at the hall that has less room, until both can build on nearly equal ground. That is **not** the measured land.
- Which region is played is left to chance, never the same twice running. For tests: `?land=mewar` (any key of `js/regions.js`), `?land=old` for the invented plain of earlier versions, `?seed=7`.
- **Free, by the rules of the game:** fruit, stone, iron, herds and most woods. Each side gets the same, at the same distance on foot from its hall; the wood within 12 and 16 tiles of the halls differs by at most 6 %.
- **Guessed everywhere:** the roads, the fords (many were ferries), where the woods stood, and how small streams ran. Rivers of the plain move, and no survey tells us their beds of 2,000 years ago.
- **Never drawn:** temples, shrines, holy tanks and holy hills. They are not in the game, not a mark on the map and not a target.
- Trees use the pictures the game has. Dhok, khejri, babul and shisham have none, so neem, palash and date stand in for them.

| Region | Centre | Real size (km) | You | Other side |
|---|---|---|---|---|
| Ganges at Pataliputra | 25.650 N, 85.150 E | 34 x 39.7 | south bank | north, on the road to Vaishali |
| Aravalli hills at Ahar | 24.632 N, 73.703 E | 16 x 18.7 | Ahar | north end of the valley |
| Kaveri at Uraiyur | 10.867 N, 78.704 E | 17 x 19.8 | south bank | north of both arms |
| Punjab at Sagala | 32.615 N, 74.465 E | 34 x 39.7 | by Sialkot | beyond the Chenab |
| Narmada in Nimar | 22.185 N, 75.605 E | 18 x 27 | north bank | south bank |
| Godavari at Paithan | 19.455 N, 75.417 E | 16 x 18.7 | north bank | south bank |
| Coast of Kalinga | 19.445 N, 85.045 E | 20 x 23.3 | south of the Rushikulya | north, behind the hills |
| Rocks of the Tungabhadra | 15.337 N, 76.468 E | 13 x 15.2 | south bank | north bank, by Anegundi |

## 1. The Ganges at Pataliputra
**Why:** one very wide river, two lesser ones, open plain. Crossings decide the match.
- **Heights** 43 to 61 m: nearly flat.
- **Rivers:** the **Son** once joined the Ganges here and not 40 km farther west as today. An old bed was followed by Beglar for the Archaeological Survey, vol. 8 (x); Pataliputra lay on the tongue between both ([Son River](https://en.wikipedia.org/wiki/Son_River), [Pleiades](https://pleiades.stoa.org/places/59808) (x)). Our line follows that description only roughly. That "Erannoboas" of the Greeks is the Son is likely, not certain. The **Ganges** stands in about its present bed, with sandbanks: no surveyed older bed was found. Faxian, about 400 CE, puts the city a yojana south of the river (x), so it did move. The **Gandak** has its bed of today.
- **Width:** 9 tiles on the field of 128, some 2.5 km. The real river is 1 to 3 km (remembered).
- **Country:** summer rain; rice in the wet parts, barley and wheat in the dry ([Pokharia and others 2020](https://jpsonline.co.in/index.php/jop/article/download/27/24/38) (x)). Mango, bamboo, palmyra, neem and banyan are the common trees today. Their share in the past is not known to us.
- **Gram, 480 BCE:** Pataligama, a village at the crossing, being fortified by Magadha against the Vajji (Pali texts (x)).
- **Nagar, 250 BCE:** the Mauryan capital. Megasthenes: 80 by 15 stadia, wall of timber, 64 gates, 570 towers, a ditch. Timber was dug up at Bulandi Bagh, a pillared hall at Kumhrar ([Pataliputra](https://en.wikipedia.org/wiki/Pataliputra)).
- **Kila, 1100:** a much smaller town. Magadha was Pala land, Tirabhukti (Tirhut) a country of its own (x).
- **Shahi, 1550:** Patna, with the fort of Sher Shah of about 1541 (x).
- **Moved:** the halls stand about 7 km south of the old city and 10 km north of Hajipur, so that each has room.

## 2. The Aravalli hills at Ahar
**Why:** hills all round; narrow ways; fighting along one valley.
- **Heights** 548 to 911 m; 28 % too steep.
- **River:** the Ahar (Ayad), a small stream. Drawn far too wide, with nine fords.
- **Lake Pichola** was dammed in 1362 (x), so it is there only in a match that begins in the Shahi age. The later lakes (Fateh Sagar and others) are left out.
- **Country:** 525 to 675 mm of rain in most of the Aravalli ([WII report](https://digitalrepository.wii.gov.in/bitstreams/6a7ebe2c-0629-40a1-8c4f-b3df2990c776/download) (x)). Dry forest led by dhok, with thorn scrub on the worst ground ([WWF](https://www.worldwildlife.org/ecoregions/im0206) (x)).
- **Gram, 500 BCE / Nagar, 100 CE:** the mound of Ahar, known for copper-working since about 3000 BCE (x). What it was called and who ruled is unknown: "Ahar" and "Nagda" are names of places, not of known kingdoms of that time.
- **Kila, 970:** Aghata, capital of the Guhilas from about 948; raided by a Paramara king of Malwa ([Guhila dynasty](https://en.wikipedia.org/wiki/Guhila_dynasty), [Ahar](https://en.wikipedia.org/wiki/Ahar,_Rajasthan)).
- **Shahi, 1560:** Udaipur, founded about 1559, some say 1553 ([History of Udaipur](https://en.wikipedia.org/wiki/History_of_Udaipur)).

## 3. The Kaveri at Uraiyur
**Why:** two rivers side by side with an island of fields between; two crossings, one after the other.
- **Heights** 60 to 109 m. The great rock of Tiruchirappalli stands as bare rock, nothing on it.
- **Rivers:** the Kaveri parts above this field into Kaveri (south) and Kollidam (north) ([Upper Anaicut](https://en.wikipedia.org/wiki/Upper_Anaicut)). Beds of today. Uraiyur is said to have been lost to a flood ([Uraiyur](https://en.wikipedia.org/wiki/Uraiyur)).
- **The island** is drawn as fields only. Its famous temple town is left out on purpose.
- **Country:** about 818 mm of rain, mostly from October on ([district](https://tiruchirappalli.nic.in/?p=22648) (x)). Rice; coconut, banana and bamboo in the delta ([TNAU](https://agritech.tnau.ac.in/agriculture/agri_agrometeorology_croppingpattern_cauvery.html) (x)). Palmyra: remembered.
- **Gram, 300 BCE:** villages of the iron age. **Nagar, 100 CE:** Uraiyur, early Chola capital. That the old capital lay at today's Uraiyur, a quarter of Tiruchirappalli, is the **assumption of scholars**, from the name, the poems and small digs (x). No plan of the town is known. **Kila, 880:** the Cholas rise again against the Pallavas. **Shahi, 1620:** the walled town of the Madurai Nayaks below the rock ([Rock Fort](https://en.wikipedia.org/wiki/Tiruchirappalli_Rock_Fort)). Mysore did press the Nayaks later in that century (x); nobody then sat on the north bank as in the game.
- **Moved:** your hall stands about 1.5 km south of Uraiyur.

## 4. The Punjab at Sagala
**Why:** the widest open plain; good for horsemen.
- **Heights** 230 to 290 m, no steep ground.
- **Rivers:** Chenab with sandbanks, Tawi joining it. The Aik by Sialkot is drawn as a dry bed. The Chenab has wandered over this plain; its line is today's.
- **Country:** dry, wheat land (remembered). Shisham and acacia have no picture.
- **Gram:** the Madra people, whose town was Sagala. **Nagar, 150 BCE:** Sagala of King Menander; the Milindapanha praises its towers, ramparts, gates and the royal citadel in the middle ([Sagala](https://en.wikipedia.org/wiki/Sagala)). That Sagala is Sialkot is an **assumption of scholars**, widely shared but not proved: no inscription found there names it (x). **Kila, 1000** and **Shahi, 1580:** Sialkot, later known for paper and steel ([History of Sialkot](https://en.wikipedia.org/wiki/History_of_Sialkot) (x)).
- **Guessed:** Abhisara lay in the hills to the north; that it stood at this spot is ours. The modern barrage at Marala is left out.

## 5. The Narmada in Nimar
**Why:** one straight deep river between two banks that rise on both sides.
- **Heights** 135 to 270 m. **Squeezed:** 27 km north to south are drawn as if they were 21.
- **River:** the Narmada in its bed of today, the Karam from the north-west.
- **Country:** black cotton soil, teak and dry forest (remembered).
- **Ages:** Navdatoli on the south bank, houses of wattle and clay, round and square, older than our first age ([Navdatoli](https://en.wikipedia.org/wiki/Navdatoli)). Maheshwar on the north bank is one of two places claimed for old Mahishmati ([Mahishmati](https://en.wikipedia.org/wiki/Mahishmati)); the game therefore says "the Narmada in Nimar". Avanti; the Satavahanas from the south; the Paramaras of Malwa; the sultanates of Malwa and Khandesh.
- **Left out:** the ghats and palace of Maheshwar, which are of the 18th century.

## 6. The Godavari at Paithan
**Why:** a river with a great loop. The short way crosses once, the long way round is open to raiders.
- **Heights** 432 to 485 m.
- **River:** today a reservoir (1976) covers the upper part. It is levelled away, and the old bed under it is **guessed**.
- **Country:** dry Deccan, black soil, cotton and millet (remembered).
- **Ages:** Pratishthana, named as the start of the southern road; Satavahana capital, dug in 1937, 1965 and 1996 to 1999 ([Kennet and Rao](https://library.oapen.org/bitstream/20.500.12657/40133/1/9783110653540.pdf) (x)). The Western Satraps did fight the Satavahanas, but no battle here is known. Yadavas of Devagiri; Ahmadnagar.

## 7. The coast of Kalinga
**Why:** sea on one side, wooded hills on the other, the road between.
- **Heights** 0 to 262 m; 11 % steep, 9 % sea.
- **Shore:** drawn as today. It has moved, and we found no dated line. The mouth of the Rushikulya wanders.
- **Country:** wet and warm, rice, palmyra and coconut (remembered).
- **Ages:** Jaugada (Samapa), a walled town with an edict of Ashoka, lies up this river, outside the field ([Jaugada](https://en.wikipedia.org/wiki/Jaugada)). Palur in the east is thought to be Ptolemy's port Paloura (x). Eastern Gangas; Odisha before the fall of 1568 and Golconda after it.
- **Guessed:** that a town stood at either hall.

## 8. The rocks of the Tungabhadra
**Why:** granite hills scattered all over; many small ways and hiding places.
- **Heights** 402 to 647 m; 13 % too steep. The hills of piled boulders are smaller than the measured points, so many are missing.
- **River:** its bed of today, held by rock and therefore likely old.
- **Country:** very dry; fields only by canals (remembered).
- **Ages:** stone chambers of the iron age at Hire Benakal near by, 800 to 200 BCE (x). Who ruled in the first two ages is unknown to us: "Kuntala" is a later name of the country. Kampili and Anegundi, about 1320; Vijayanagara, about 1530, whose fields lay between the parts of the city ([Penn Museum survey](https://www.penn.museum/sites/VRP/html/Urbanform.html) (x)).
- **Left out:** the holy quarter by the river and all temples.
- **Moved:** your hall stands about 1 km south of the royal centre.

## The land without a name
An open match can also be played on land made by chance, with a river across it. Its two realms are in `REALMS` in `js/data.js`. Each pair were neighbours and did fight; that they met on such a field is **ours**.
- **Gram, 600 BCE: Magadha and Kosala.** Ajatashatru of Magadha defeated King Vidudabha, and Kosala became part of Magadha ([Kosala](https://en.wikipedia.org/wiki/Kosala)). That was in the 5th century BCE, so about a century or more after the date shown.
- **Nagar, 261 BCE: Maurya and Kalinga.** The war of Ashoka's eighth year ([Kalinga War](https://en.wikipedia.org/wiki/Kalinga_War)). For about 250 BCE itself we took no pair: Kalinga was Maurya land by then.
- **Kila, 1007 CE: Chola and Chalukya.** The wars ran from 992 to 1120; a battle at Donur is listed for 1007 ([Chola–Chalukya Wars](https://en.wikipedia.org/wiki/Chola%E2%80%93Chalukya_Wars)). These are the Chalukyas of the west, not the house of Pulakeshin II.
- **Shahi, about 1600: Mewar and Amber.** After 1597 Raja Man Singh of Amber led Akbar's army against Maharana Amar Singh, until he was called to Bengal ([Amar Singh I](https://en.wikipedia.org/wiki/Amar_Singh_I)). Amber fought for the emperor, not for itself; we name the neighbour and not the empire. Peace came in 1615.

## Open
- A surveyed line of the old Son and of the Ganges at Pataliputra.
- Old shore of Odisha; bed of the Godavari above Paithan before the dam (a map from before 1970 would show it).
- Trees, crops and rain of the regions marked "remembered".
