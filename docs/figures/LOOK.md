# A look at every battle

Every playable battle of the campaign map was played to its end in the real page (Chromium, 1920 x 1080, Standard, seed 1), by the practice player of `tools/tests/`,
with time run forward. Looked at: five seconds after the start, the first blow, the thick of the fight, one second after a building fell, and the end page.
While it played, a second eye counted men inside houses, walls or water, men who walked backwards and men who slid without a step.
Game state: 351226df; the mends are cut and tested on bf23d16c. All battles were won; no page error, no missing picture.

## Mends (in `tools/jobs/mends/`, each with its test)

| Patch | What was wrong | Where seen | Test |
|---|---|---|---|
| `look_names.patch` | Names of three words were cut off at the bottom of the lords' buttons (19 of 138 names at 1920 x 1080): Hakim Khan Sur, The Jhala Chief, Prince Amar Singh, Hammir Dev Chauhan, Rani Naiki Devi, Kelhana of Nadol, Son of King Porus. The litters said "Kashid" and "Maharaj": now Shiva Kashid and Shivaji Maharaj. Two buttons beside each other were both called "Archer": now Bhil and Gond, and Dandpatta. | everywhere (`look/names.jpg`: before, after) | `PORT=8123 node tools/tests/names.cjs` |
| `look_places.patch` | 1. Whoever had been told to stand and wait stayed where a building was begun, and at last stood inside it (Hammir Dev Chauhan in the archery yard, a whole troop at Chakan). They now walk off, and wait on. 2. Sinhagad: eight guards stood in the water tank; the tank has moved. 3. Sinhagad: a fire basket behind a house looked like a burning roof. 4. The gold of a new village lay straight behind the hall and looked like a heap on its roof. | The Stone, Chakan, Sinhagad, Dewair, Salher and nine others (`look/sinhagad.jpg`, `look/gold.jpg`: before, after) | `node tools/tests/aside.mjs` (all battles) |
| `assets/sprites/pattabaz.png`, `tools/blender/soldiers.py` (on this branch, no patch) | The Dandpatta swordsman wore a fixed dark blue coat, and in Purandar he fights an enemy whose colour is blue. His coat now has the colour of his player. Only the palette is changed, not one pixel of the drawing; the Blender source says the same. | Purandar (`look/purandar_coats.jpg`: the men with yellow turbans are ours) | looked at on the sheet in eight directions |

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

## Doubts: a fault or a look? Not changed

1. Soldiers walk and stand in the burning heap of a house that has just fallen.
2. "Shivaji Maharaj" up to the coronation of 1674, "Chhatrapati Shivaji Maharaj" after it in the panel; the button always has the short form.
3. The Uncle: a stronger difference between the two Chalukya armies would help.
4. Baz Bahadur: the count is "living of all"; the reader takes it for "of how many are needed". When villagers' men join, it says 96 of 87.
5. In a standing crowd men are pushed aside and slide up to 0.4 tiles a second with still feet, in every large battle. It is built in on purpose ("gives way evenly"). A few steps of the walk while they are pushed would hide it.
6. End pages: the truth texts name some people without a title (Man Singh, Asaf Khan, Muhammad of Ghor). They are recorded by the narrator, so nothing was touched. "Nusrat Khan was dead" stands in the won line of The Stone.
7. One of the three boulders (`stone2`) has a flat, level top edge. Two side by side look like a cut through the picture. It is modelled so.
8. The ground, and the puddles in the rain, are coarse or have a straight edge for about a second when the picture jumps far. They are pieces that are still being painted; after that they are clean.
