# A look at every battle

Every playable battle of the campaign map was played to its end in the real page (Chromium, 1920 x 1080, Standard, seed 1), by the practice player of `tools/tests/`,
with time run forward. Looked at: five seconds after the start, the first blow, the thick of the fight, one second after a building fell, and the end page.
While it played, a second eye counted men inside houses, walls or water, men who walked backwards and men who slid without a step.
Game state: 351226df at first, 30acec9a for the last nine battles and the matches. All battles were won; no page error, no missing picture.
The mends are cut on b035dfdf, the newest state, and were tested there together. On 0eccc5b2 all but `look2_names` and `look2_embers` fit as well.

## Mends (in `tools/jobs/mends/`, each with its test)

| Patch | What was wrong | Where seen | Test |
|---|---|---|---|
| `look_names.patch` (joined; only the three words for carts and loads are new: `look2_names.patch`) | Names of three words were cut off at the bottom of the lords' buttons (19 of 138 names at 1920 x 1080): Hakim Khan Sur, The Jhala Chief, Prince Amar Singh, Hammir Dev Chauhan, Rani Naiki Devi, Kelhana of Nadol, Son of King Porus. The litters said "Kashid" and "Maharaj": now Shiva Kashid and Shivaji Maharaj. "Jinji" and "Jalna" stood under a cart and a pack horse: now Cart and Loads. Two buttons beside each other were both called "Archer": now Bhil and Gond, and Dandpatta. | everywhere (`look/names.jpg`: before, after) | `PORT=8123 node tools/tests/names.cjs` |
| `look_places.patch` (joined) | 1. Whoever had been told to stand and wait stayed where a building was begun, and at last stood inside it (Hammir Dev Chauhan in the archery yard, a whole troop at Chakan). They now walk off, and wait on. 2. Sinhagad: eight guards stood in the water tank; the tank has moved. 3. Sinhagad: a fire basket behind a house looked like a burning roof. 4. The gold of a new village lay straight behind the hall and looked like a heap on its roof. | The Stone, Chakan, Sinhagad, Dewair, Salher and nine others (`look/sinhagad.jpg`, `look/gold.jpg`: before, after) | `node tools/tests/aside.mjs` (all battles) |
| `look2_opening.patch` | Kalinga opened on a black picture: it leant towards the enemy's gate far off in unknown country, and the own town lay in the corner (21 % of the picture was land; every other battle has at least 60 %). A goal in unknown land no longer draws the picture; then the town is seen with the army. | Kalinga (`look/opening_shelter.jpg`, above) | `PORT=8123 node tools/tests/opening.cjs` |
| `look2_shelter.patch` + `assets/sprites/pavilion_g.png` (needs its line in the manifest, on this branch) | The small stone shelter in the fort of Ranthambore was the one made for the platform of the river steps: it stood askew to all houses and its shadow was a hard square, cut off at the lower edge. A second picture stands on flat ground, in line with the houses, with its whole shadow. Soldiers walked through it; it now stands in the way like a well. | The First Siege, The Stone, The Last Gate, Ranthambore of Padshah Akbar (`look/opening_shelter.jpg`, below) | `PORT=8123 node tools/tests/opening.cjs`, `village.mjs` on the four battles: won |
| `look2_ends.patch` | The end page counted the dead from the men of the first hour; whoever trained more read "-3 of the riders were dead". | Panipat: The Vanguard (`look/minus.jpg`) | `node tools/tests/ends.mjs` (the end page of every battle but Pune), village.mjs panipat_vanguard |
| `look2_sights.patch` | Six wells, carts and haystacks stood in a house or in the water (Pune: a well half in a storehouse and half in the stream). At Vellore the stone lay in lines one above the other and looked like three pillars; it is one heap now. | Pune, Vellore, The Hot Dish, The Eastern Gate, Chittor, Diwani, Udayagiri (`look/sights.jpg`: before, after) | `node tools/tests/sights.mjs` (all battles, 1802 things) |
| `look2_tanks.patch` | Where a stepped tank was set over an old pool, a dark rim of painted water showed behind its stones (all nine tanks). | the same four battles (`look/tank.jpg`: before, after) | `node tools/tests/tanks.mjs` |
| `assets/sprites/pattabaz.png`, `tools/blender/soldiers.py` (on this branch, no patch) | The Dandpatta swordsman wore a fixed dark blue coat, and in Purandar he fights an enemy whose colour is blue. His coat now has the colour of his player. Only the palette is changed, not one pixel of the drawing; the Blender source says the same. | Purandar (`look/purandar_coats.jpg`: the men with yellow turbans are ours) | looked at on the sheet in eight directions |
| `look2_alive.patch` | "More than half must live: 96 of 87" is now "Alive: 96. At least 87 must live"; the bar shows the part that lives. | Baz Bahadur | village.mjs |
| `look2_embers.patch` | 1. Men without an order walk out of the heap of a house that has just fallen (for its first 20 seconds, to the nearest free ground; nobody is shut in, and an order leads into it as before). 2. Guns and grain carts that stand were pushed along by the crowd, up to 2 tiles; they stay now. | every battle with a siege; guns: Narrai, carts: Gogunda | `node tools/tests/embers.mjs` |
| `look2_mapbuilder.patch` | Build a Map: the flag of kingdom 3 was red instead of yellow, that of kingdom 4 nearly black instead of green; and kingdoms 1 and 2 took the colours of the last match, while the text says red and blue. The names "Kingdom 1" to "Kingdom 4" and "Cow and calf" ran over their buttons: now Red, Blue, Yellow, Green and "Cow, calf" (the full name stands in the hint). | Build a Map (`look/mapbuilder.jpg`: before, after) | `node tools/tests/mapcolours.cjs <port>` |
| `look2_fishword.patch` | "The fishermen have no Boat Yard to bring their catch to" came every 25 seconds, for 13 minutes in one match. The same word of the fishermen now comes at most every four minutes. | Single Player | `node tools/tests/fishword.mjs` |
| `end_sides.patch` | With three or four sides the end page puts two rows of "Strength of the armies" on the upper palm leaf and the others on the lower one, names too. The page with two sides is the same to the pixel (1920x1080 and 1366x768). | every match with 3 or 4 sides | `docs/figures/look/end_sides.jpg` |
| `burning_tower.patch` | Below a third of its strength an Archer Tower is given up: its archers come down one by one and it shoots no more; whoever was sent in comes out. Above half of its strength they go up again. The player's own order to go in counts: those men stay and shoot. The word about it comes at most every 150 seconds. Gates and walls carry nobody, so nothing changes there. | every battle and match with Archer Towers | `node tools/tests/burning_tower.mjs`, `docs/figures/look/burning_tower.jpg` |

## Battle by battle

| Battle | What was seen | Mended |
|---|---|---|
| Haldighati | two names cut | yes |
| Dewair | gold on the roof; a name cut. Soldiers stand in the middle of a burning heap just after a house fell | yes; the heap: doubt 1 |
| Sinhagad | guards in the tank; fire on the roof | yes |
| Pratapgad | nothing | |
| Purandar | our swordsmen in the enemy's colour | yes |
| Salher | gold on the roof | yes |
| Ponda | nothing. Panel: "Chhatrapati Shivaji Maharaj", button: "Shivaji Maharaj" | doubt 2 |
| Out of Panhala | "Kashid" without his full name | yes |
| The Stone | Hammir Dev Chauhan inside the archery yard; name cut | yes |
| Ring Around the Ring | nothing | |
| The Uncle | nothing. Both armies are Chalukya and dressed alike; the blue turbans, cloths and bars tell them apart, in the crowd only just | doubt 3 |
| Kanchi | nothing | |
| Five Hundred Elephants | nothing. The practice player wins without one blow, so there is no picture of a fight | |
| The Hot Dish | nothing | |
| Second Tarain | nothing | |
| Baz Bahadur | the line "More than half must live: 96 of 87" reads oddly | doubt 4 |
| Narrai | nothing | |
| The Second Day | nothing | |
| Kasahrada | names cut; two buttons called "Archer" | yes |
| The Hydaspes | names cut | yes |
| From the Edge (Pataliputra) | a message lies for a moment over the label of a place | |
| Kalinga | opens on black ground | yes |
| Three Kings | nothing | |
| Kings of the Forest | a name cut | yes |
| Puri of the Western Sea | nothing | |
| The Narmada | "Harsha comes in ..." without his title: mended meanwhile in the game itself | |
| The Cousin (Gudapura) | the shadow of a tower's head lies apart from the foot of the tower | doubt 9 |
| First Tarain | nothing | |
| The First Siege (Ranthambore) | square shadow of the shelter; dark rim round the tanks; name cut | yes |
| The Guests (Hinduvat) | the flag of Ulugh Khan | doubt 10 |
| The Last Gate | dark rim round the tanks; name cut; "0 of / 3" broken over two lines | yes; the line: doubt 11 |
| The Eastern Gate | nothing | |
| Raichur | nothing | |
| Khatoli | "Ibrahim Lodi" without his title: mended meanwhile in the game itself | |
| Dholpur | nothing | |
| Gagron | "Mahmud Khalji" without his title: mended meanwhile in the game itself | |
| Bayana | "comes in / 6:27" broken over two lines | doubt 11 |
| Khanwa | "Ajja of the Jhalas" cut | yes |
| Chittor | nothing | |
| Gogunda | nothing | |
| Kumbhalgarh | nothing | |
| The Last Hunt | "Prince Amar Singh" cut | yes |
| Chakan | nothing more (the men in the archery yard: mended before) | |
| Umberkhind | nothing | |
| A Night in Pune | well in the storehouse and the stream | yes |
| Purandar Again | nothing | |
| The Road from Surat | nothing | |
| Sixty Men | nothing | |
| Vellore | stone in pillars; a button called "Jinji" | yes ("Cart") |
| The Last Ride | a button called "Jalna" | yes ("Loads") |
| Before Delhi | "Malhar Rao Holkar" cut | yes |
| Bhopal | "Malhar Rao Holkar" cut | yes |
| The Gap in the Wall | "Sultana Chand Bibi" cut | yes |
| Sonpet | nothing | |
| Panipat: The Vanguard | "-3 of the riders were dead"; "Ali Quli Khan Shaibani" cut | yes |
| Ranthambore: The Guns of Ran | nothing (the oxen are led away before the riders come) | |
| The Ride to Gujarat | nothing | |
| Haldighati: Raja Man Singh | "Raja Man Singh of Amber" cut | yes |
| Gogunda: The Hungry Winner | the same | yes |
| Ahmadnagar: Prince Murad | nothing | |
| The First Year | nothing | |
| The Lake and the Seven | nothing | |
| Vatapi | "Pulakeshin II" without a title | doubt 14 |
| Mahoba | nothing | |
| Palkhed | nothing | |
| The Road Up the Rock | nothing (the cart in the house: mended, see above) | |
| The Pass | "3:00 to / go" broken over two lines | doubt 11 |
| Mohi | nothing | |
| Kolhapur | nothing | |

## Single Player and an own map

| Match | What was seen | Mended |
|---|---|---|
| The Narmada, 3 opponents, Shahi, 300 people, rich, Medium, 45 minutes | nothing in the pictures. Both the player's side and the rivals were led by the computer at Medium, whose number of people follows the player's: all four stayed at 26, so this match had only small fights | |
| The Ganges at Patna, 3 opponents, Shahi, 300 people, Hard: once with an ally (lost after 39 minutes), once each alone (40 minutes) | the word of the fishermen again and again. Up to 197 people in one kingdom; no man in water or in a house | yes |
| Own map, ready land of the Godavari with three starts, 2 opponents, Shahi, 300 people, Medium | won after 29:41. Nothing in the match; the flags and names in the builder itself | yes |

The matches of 40 and 45 minutes were ended by hand to see the end page. Medium with a player who grows large: see below.

### Medium with more than 100 people on both sides

The Narmada, Shahi, rich, limit 300, two opponents, 50 minutes, in the browser at 1920x1080. The player was led by the good practice player. Pictures: `docs/figures/look/big_medium.jpg`.

It does not come about by itself. Two matches with this player attacking as usual: the rivals stood at about 30 people in the one and at 46 to 67 in the other, and against a single rival the player had won after 17.5 minutes. So here the player was held back from attacking until 35:50.

| Time | Player | Khandesh | Berar |
|---|---|---|---|
| 20:00 | 197 | 42 | 34 |
| 30:00 | 200 | 46 | 51 |
| 35:00 | 200 | 81 | 104 |
| 38:00 | 200 | 14 | 110 |
| 47:00 | 199 | beaten | 124 |

- **Crowding:** looked at every second of the game: nobody stood in the water or in a house. In one of two runs a single ship of a rival sailed on the spot for 15 seconds. The waiting army of 120 stands in ranks with its engines between the houses.
- **Gates:** the army of 120 left by the one gate and over the ford without a jam.
- **Speed**, middle value and in brackets the slowest twentieth, in ms:

| Moment | People in the picture | One step of the game | Drawing one picture |
|---|---|---|---|
| start | 12 | 0.9 (2.2) | 8 (15) |
| home, 20:00 | 157 | 2.0 (3.3) | 40 (57) |
| home, 35:00 | 149 | 3.3 (5.5) | 32 (48) |
| the army leaves, 36:00 | 121 | 3.3 (5.4) | 40 (74) |
| the fight, 37:00 | 117 | 3.8 (6.4) | 49 (80) |

The game itself is light: 30 steps a second take about a tenth of the time. Single steps took up to 116 ms while time was run fast; what they are was not traced. The drawing was measured on a machine without a graphics card, so it says how much more a full picture costs than an empty one (five to six times), not how fast it is for a player. **It should be tried once on an ordinary computer.**

### The burning towers in the battles

With `burning_tower.patch`, Medium. The good plan, one run each: 68 of 69 battles won; Kalinga ran out of the 30 minutes of this test, and its own test is won. In only four battles does a tower burn that badly, so two with many towers were added for the slow hand, seeds 1 to 3:

| Battle | Slow hand | Without the patch |
|---|---|---|
| Mahoba | 3 of 3 (835, 1229, 936 s) | 3 of 3 (794, 1270, 952 s) |
| Ranthambore | 3 of 3 (611, 671, 641 s) | 3 of 3 (649, 671, 641 s) |
| Chittor, The Last Gate, `stone` | 3 of 3 each | the same to the second |
| **Kumbhalgarh** | **0 of 3** (284, 247, 381 s) | **0 of 3**, the same to the second |

Kumbhalgarh is lost by the slow hand with or without the patch, and no tower burns there in those runs. **Corrected:** this says nothing about how hard it is. The slow hand plays a plain attack, but the battle is about holding the wall and leaving by night; both right plans win 6 of 6. A newcomer lost it because the words were unclear, and won it at the first try when they were mended (`docs/writing/PLAY-NOVILLAGE.md`). It was not made easier.

## Doubts: a fault or a look? Not changed

1. Soldiers walk and stand in the burning heap of a house that has just fallen. **Mended** for men who stand idle; whoever fights or has an order still goes through.
2. "Shivaji Maharaj" up to the coronation of 1674, "Chhatrapati Shivaji Maharaj" after it in the panel; the button always has the short form.
3. The Uncle: a stronger difference between the two Chalukya armies would help.
4. Baz Bahadur: the count is "living of all"; the reader takes it for "of how many are needed". When villagers' men join, it says 96 of 87. **Mended.**
5. In a standing crowd men are pushed aside and slide up to 0.4 tiles a second with still feet, in every large battle. It is built in on purpose ("gives way evenly"). A few steps of the walk while they are pushed would hide it. **Looked at again** after `js/room.js`, over some 45 battles: men no longer slide. What was left is a push of 0.15 to 0.5 tiles when an enemy presses in; small steps are not needed. Guns and carts: mended.
6. End pages: the truth texts name some people without a title (Man Singh, Asaf Khan, Muhammad of Ghor). They are recorded by the narrator, so nothing was touched. "Nusrat Khan was dead" stands in the won line of The Stone.
7. One of the three boulders (`stone2`) has a flat, level top edge. Two side by side look like a cut through the picture. It is modelled so.
8. The ground, and the puddles in the rain, are coarse or have a straight edge for about a second when the picture jumps far. They are pieces that are still being painted; after that they are clean.

9. Towers: the shadow of the broad head is a dark ellipse some way off, and the thin shadow of the shaft between the two is hardly seen, so that it looks like a hole in the ground (clearest at The Cousin).
10. The flag of the Khaljis carries two crossed swords (also Bundela and Sivaganga). It is an approved flag of `docs/flags.md`; is it too near to a cross?
11. The panel at the upper left breaks "0 of 3" or "in 6:27" so that a single number stands alone on the next line. A space that does not break would keep them together.
12. The small face at the upper right is a whole little figure instead of a face for Narahari Rudra (Vellore) and Chhatrapati Shivaji Maharaj (The Last Ride). Every other lord has a face.
13. Haldighati: Raja Man Singh: Rajputs ride on both sides in nearly the same dress, and in the thick of the fight only the blue and red saddle cloths tell them apart. Badayuni writes that it was so on the day; for a player it is hard.
14. Vatapi: "Pulakeshin II" stands without a title. Which one is right is for the owner to say. **Stays: the owner chose the name.**
15. End page of a match with three or four sides: its four pigments are fixed (red, blue, green, yellow ochre), so the third side, yellow in the match, is green there, and the fourth, green in the match, is yellow. The statistics page is approved, so nothing was touched. **Mended** by the main session.
16. The same page: with three or four sides the rows of "Strength of the armies" lie across the gap between two palm leaves, and a name stands on the edge. **Mended** (`end_sides.patch`).
17. Archers stay on a tower that burns from top to bottom until it falls. **Mended** (`burning_tower.patch`).
