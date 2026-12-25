# The story box: scenes between the chapters

After a chapter, won or lost, a painted wooden box opens and tells what really happened. Code: `js/story.js`, `css/story.css`. Models: `tools/blender/story_*.py`.

## Why a box
In Bassi near Chittor, in Mewar itself, carpenters make the *kaavad*: a painted wooden box with many hinged doors. A storyteller carries it from house to house and opens door after door as the tale goes on. How old the custom is, nobody knows for certain; "400" and "500 years" are said without proof. Our box takes over the idea of the doors and the strong colours. It is no copy of a particular box. The real ones are portable shrines with gods and saints on them; ours shows none, only soldiers, elephants, trees and flowers.
Sources: [Sahapedia, The evolving storyline of Rajasthan's Kaavad](https://www.sahapedia.org/evolving-storyline-rajasthans-kaavad), [Kavad Art: Bassi and Beyond](https://artsandculture.google.com/story/vQURJaBq1nucIQ), [Live History India](https://www.livehistoryindia.com/story/living-culture/kavad-art) (all three seen only as extracts in a web search).

Everything on the stage is a carved and painted board or a figure in half relief, and every board stands at its own depth. Rocks, trees and clouds follow the way painters of Rajasthan drew them (shoulders of stone one before the other, trees in which each leaf is told, clouds in scrolls). No painting is copied.

## Haldighati, 18 June 1576

### Known
| What | Used in the scene | Source |
|---|---|---|
| Three hours after sunrise, 18 June; an eyewitness, Badayuni, gives 21 June | 1: morning sun | [Battle of Haldighati](https://en.wikipedia.org/wiki/Battle_of_Haldighati) |
| A narrow pass; the rock, crushed, gives bright yellow sand like turmeric | 1, 3: yellow rock | same |
| Hot dry June, before the rains: dry grass, trees in full leaf | 1 to 3 | season; no source describes the day's plants |
| Van: Hakim Khan Sur with his Afghans. Right: Ramshah Tomar. Left: the Jhala chief. Centre: Pratap on his horse. Bhil bowmen in the rear | 1 | same |
| Four embassies | 1, text | same |
| Elephants on both sides; muskets but no wheeled guns with Man Singh; no firearms with Pratap | 2 | same |
| Both Mughal wings broke; Mihtar Khan's rear guard came with kettledrums and the rumour that the emperor had arrived | 2 | same |
| Pratap wounded. A Jhala chief took some of the royal emblems, was taken for the Rana and killed: tradition of Mewar, not told by the eyewitness Badayuni | 3 | same |
| Man Singh did not pursue and was kept from court for a time | 4, text | same |
| About 500 dead by Badayuni, who fought there; Abul Fazl: 150 and 500; Mewar side: 1,600 dead or wounded | 4, text | same |
| Two cenotaphs at Khamnor for Ramshah Tomar and his sons | 4 | Archaeological Survey of India, page on Rakta Talai, Khamnor (extract in a web search; the site cannot be reached from here) |
| Dress of a man of rank at the court of Mewar in exile: red turban, white four-pointed coat | the Rana's red turban and white skirts | [Shri Raga, Chawand Ragamala, dated 1605, Freer Gallery](https://asia.si.edu/explore-art-culture/collections/search/edanmdm:fsg_F1991.1) (extract). Thirty years later than the battle |
| Crimson three-cornered flag with a golden sun for Mewar; green for the emperor's army | 1 to 3 | `docs/flags.md`, where the doubts are told |

### The real land (`tools/story_skyline.py`, measured heights; map: `js/lands/haldighati.js`)
| Scene | Where the eye stands, which way it looks | Real | Changed or ours |
|---|---|---|---|
| 1 | Northern mouth of the pass, north-east (35 degrees) | Low, almost flat horizon; the Banas from the left with its bend to the north; Khamnor on this side of it; Molela beyond | The hills three times as high as measured. The yellow rocks on both sides are arranged by us. Houses of Khamnor and the tents beyond the river: ours; that the camp lay towards Molela is told on the spot, we found no source from the time |
| 2 | Rakt Talai, north-west (315 degrees) | The main chain of the Aravalli behind the Banas, higher on the left. Mewar comes from the south-west, on the left; Man Singh's men from the north-east, on the right | Hills three times as high; the river nearer |
| 3 | Mouth of the pass, 300 degrees | Line of the hills, steep on the left, where the way back leads into the pass | Hills three times as high; the rolling rocks repeat |
| 4 | Khamnor, south (195 degrees) | The hills of the pass, about 2 km away | Hills three times as high; the place of the pavilions among the trees |

The river is drawn where it runs today. Whether its bed lay elsewhere in 1576 is not known. The sun of scene 2 is a sign, not its true place: at noon in June it stands almost overhead.

### Not known, or ours
- What Pratap looked like, what he wore that day and the colour of his horse. No picture made in his lifetime is certain. The grey horse follows the later poems.
- The name of the horse: Chetak comes from later poems, and the text says so. The horse is never shown dying.
- Which emblems the Jhala chief took. That the umbrella was one of them is tradition. His name differs (Bida, Man).
- Man Singh's camp in scene 1: the tents, their number and colours are ours.
- The red sky of scene 3 is the painter's way of telling danger, not the weather.
- How the two cenotaphs look in detail: **our shape**. Ours have the usual form of such pavilions in Rajasthan (stepped base, slim pillars, sloping eave, ribbed dome). Wikipedia says that Karan Singh, Pratap's grandson, had the two built, for Ramshah and his son Shalivahan; no year is given ([Ramshah Tomar](https://en.wikipedia.org/wiki/Ramshah_Tomar)); nothing found describes them. Somebody should compare them with a photograph.
- The word "rumour" is used for the emperor's arrival because the sources say it was not true.

## Chittor, 23 October 1567 to 23 February 1568

Sources: [Siege of Chittorgarh](https://en.wikipedia.org/wiki/Siege_of_Chittorgarh_(1567%E2%80%931568)), [Jaimal Rathore](https://en.wikipedia.org/wiki/Jaimal_Rathore); the land: [docs/places/chittor.md](places/chittor.md). Only named in extracts of a search engine, not read by us: the V&A's pages from the Akbarnama, about 1590 to 1595, among them one of the mine that went off in the path of the storming party and one of Akbar shooting Jaimal ([IS.2:68-1896](https://collections.vam.ac.uk/item/O9616/akbar-and-jaimal-painting)). Somebody should compare our pictures with them.

| Picture | Known | Ours, or not known |
|---|---|---|
| 1. The long hill | The siege began on 23 October 1567; heavy guns; the camp in the north-east. The outline of the hill is measured from the plain 2.6 km east of it, looking due west: Suraj Pol in the middle, the hill about 3 degrees high, carved three times as high. | That Akbar rode past just here, his white horse and clothes, the number of tents, how the wall looked in 1567. The wall is drawn far too large, or nobody would see it. The palace of Rana Kumbha existed; its outline is ours. |
| 2. The covered way | About 5,000 builders, masons and carpenters; two mines and at least one covered way (sabat); after 58 days they were at the wall; about 200 of the storming party died; the gap was closed again. | The way is cut open so that one sees the work inside. Its measures and its roof of beams, brushwood and earth are our reading of "covered way". Women among the carriers: likely on a building site of the time, not told by a source we read. |
| 3. The night of 22 February | Jaimal directed the repairs near the Lakhota gate. Akbar's chronicle speaks of a man in a cuirass called "a thousand nails" (hazar mikhi) and of Akbar's musket Sangram. The next day was the feast of Holi, which falls on a full moon: so the moon was nearly full. He was about sixty, hence the grey beard. | Akbar stood in a trench; he stands closer here than he can have stood. The colour of the coat, the torch bearer, the masons. Whether Jaimal died at once (the court) or next morning, carried on a kinsman's shoulders (songs of Rajasthan), is open; the text gives both. |
| 4. The morning after | The hill measured from the west, beyond the Gambhiri. The women's death by fire, the last sortie, about 30,000 killed, mostly not soldiers. Statues of the two captains at Agra are told of later; Wikipedia's page on Akbar now calls it a legend. | We do not show the deaths. The three people who go away are ours: that some escaped is likely, who they were is not known. The course of the road up to Ram Pol is guessed. |

Left out on purpose: the two great towers and all temples (they stood, but they are sacred places or stand beside them). Where Prince Pratap was during the siege, no source we read tells.

## Kumbhalgarh, October 1577 to April 1578

Sources: [Kumbhalgarh](https://en.wikipedia.org/wiki/Kumbhalgarh), [Bhamashah](https://en.wikipedia.org/wiki/Bhamashah), [Maharana Pratap](https://en.wikipedia.org/wiki/Maharana_Pratap); shortage of water: [ancient-history-sites](https://www.ancient-history-sites.com/sites/kumbhalgarh/) only; the land: [places/kumbhalgarh.md](places/kumbhalgarh.md).

| Picture | Known | Ours, or not known |
|---|---|---|
| 1. The ridge | The fort on its ridge, very long walls, siege from October 1577 to April 1578 under Shahbaz Khan. The outline is measured from the lower ground 2.6 km east, looking west, carved three times as high. | The rider, his clothes and flag, the tents, the course and size of the wall, the palace. The great round bastions are the ones that stand there today. |
| 2. The tank | One source says that the water ran short. The gun that burst inside the fort: Akbarnama, vol. 3, page 340. | Which tank, its steps, the people. The dark lower steps show where the water once stood. |
| 3. The night | He was gone when the fort fell. | Everything else: the way, the companions, the lamp. A later book, the Maasir, says that he went in the dress of a holy man; its translator doubts it, and the picture does not show it. The fires on the wall are the ones of our chapter. The hills are measured from the forest 2 km west. |
| 4. The chest | Bhamashah gave money for the war; Wikipedia puts it after Haldighati, without a year. | The place, the tree, the huts, the chest. That it was after Kumbhalgarh is our order, and the text says "at some time in these years". |

Left out: the temples inside the fort. Palaces are shown with flat roofs, because a dome would be read as a temple or a tomb.

## Dewair, autumn 1582 (some say 1583)

Sources: [Battle of Dewair (1582)](https://en.wikipedia.org/wiki/Battle_of_Dewair_(1582)), [Battle of Dewair (1606)](https://en.wikipedia.org/wiki/Battle_of_Dewair_(1606)), [Maharana Pratap](https://en.wikipedia.org/wiki/Maharana_Pratap); the land: [places/dewair.md](places/dewair.md).

| Picture | Known | Ours, or not known |
|---|---|---|
| 1. The valley | A long valley between two walls of hills with the post of Dewair at its upper end. The hills are measured from its lower end, looking north; they are drawn a little higher than they are. | The small fort, the beacon on it, who rode with him. |
| 2. The storm | The post was stormed. | How. The rider with the lance is Prince Amar Singh as the story has him; the text says that the same story is told of 1606. |
| 3. The garrison goes home | Other posts were given up; thirty-six by one count. | That these men laid down their arms and were let go in peace. The hills are measured from Dewair, looking south-west. |
| 4. The plough | Most of Mewar was his again before he died in January 1597, but not Mandalgarh and not Chittor. | The village and its people. The hill far off has the measured outline of Chittor, but from this field one could not see it: it is there because the text speaks of it. |

## Gudapura, about 1180

Sources: [Prithviraj Chauhan](https://en.wikipedia.org/wiki/Prithviraj_Chauhan); the land: [places/gudapura.md](places/gudapura.md). Nearly all of it goes back to one poem of his own court.

| Picture | Known | Ours, or not known |
|---|---|---|
| 1. The boy on the throne | King in 1177 as a boy, his mother Karpuradevi ruled for him, ministers advised her. The hill is Taragarh, measured from the town. | The hall, the throne, every face and all clothes. The wall on the hill: when the first one was built is not certain. |
| 2. The camp | He came with foot soldiers, horsemen, camels and elephants. | Where Gudapura was, and what it looked like. The fort of mud is a guess. |
| 3. The open gate | Nagarjuna's wife, his mother and followers were taken. | How they walked out, hand in hand. That the soldiers look down. |
| 4. The gate of Ajmer | The poem speaks of a garland of heads at the gate. | The picture shows a garland of flowers and no heads. That the boy stood there alone. |

## Mahoba, about 1182

Sources: [Chandelas of Jejakabhukti](https://en.wikipedia.org/wiki/Chandelas_of_Jejakabhukti); the land: [places/mahoba.md](places/mahoba.md).

| Picture | Known | Ours, or not known |
|---|---|---|
| 1. The lake | Lakes with dams of granite steps, older than the war. The hills are measured from the gap above Madan Sagar. | How far the water reached; people and buffaloes. The temple in Madan Sagar is not shown. |
| 2. The empty village | The country was raided (inscriptions of 1182 at Madanpur). | The village and what lies in it. |
| 3. The singer | The song of Alha and Udal is still sung in the rains. | This singer, his drum, the tree. |
| 4. The king on his roof | Paramardi stayed king for years after Prithviraj was dead. | The house. He looks to the north-west, measured from the ridge. |

## Tarain, 1191

Sources: [First Battle of Tarain](https://en.wikipedia.org/wiki/First_Battle_of_Tarain); the land: [places/tarain.md](places/tarain.md).

| Picture | Known | Ours, or not known |
|---|---|---|
| 1. He turns round | Muizz ad-Din was about to leave when he heard that Prithviraj was coming. A flat plain (measured). | The morning, the scout, his armour. The fort of brick is a guess. |
| 2. The javelin | Minhaj: his lance broke two teeth of Govind Rai, who sat on an elephant; a javelin went into his arm. | Faces, dust, the lines behind them. |
| 3. Two on one horse | A young soldier saved him. That he **jumped up behind him** and held him is in a translation on [ibiblio](https://ibiblio.org/britishraj/Jackson5/chapter03.html). **We read this only as a search extract; the page itself could not be opened.** | The light, the riders around them. |
| 4. Before the fort | The siege lasted thirteen months. | Camp, fire, the shape of the fort. |

## Tarain, 1192

Sources: [Second Battle of Tarain](https://en.wikipedia.org/wiki/Second_Battle_of_Tarain), [Prithviraj Chauhan](https://en.wikipedia.org/wiki/Prithviraj_Chauhan); the coins: [Numista](https://en.numista.com/371218) (search extract); the land: [places/tarain.md](places/tarain.md).

| Picture | Known | Ours, or not known |
|---|---|---|
| 1. Fires, and nobody there | One writer, Aufi: the fires were left burning in the camp. | The tents, the pot, the mats. |
| 2. The archers | Four bodies of mounted archers who shot and turned away; they came before sunrise. | That they shoot backwards over the horse is how such riders fought; no source we read says it of this day. |
| 3. The elephant | Prithviraj got down from his elephant and fled on a horse. | The things on the ground. No fallen people are shown. |
| 4. The coin | Small coins of Delhi with the name of Muhammad bin Sam on one side and of Prithviraja on the other: a bull on one, a horseman on the other. | The coin is drawn many times too large (related ones measure about 15 mm) and its letters are left out. Street, stalls and wall are ours. |

## The Hydaspes, 326 BCE

Sources: [Battle of the Hydaspes](https://en.wikipedia.org/wiki/Battle_of_the_Hydaspes), [Porus](https://en.wikipedia.org/wiki/Porus); the land, and why the place is disputed: [places/hydaspes.md](places/hydaspes.md). **(x)** = remembered from Arrian (book 5) and Curtius (book 8); their texts could not be opened, so check before relying on it.

| Picture | Known | Ours, or not known |
|---|---|---|
| 1. Fires on both banks | Fires, camps, elephants on the far bank. The land there is flat (measured). | Tent and clothes. The elephants are drawn larger than they could be seen. |
| 2. The storm | A night of thunder, a wooded island, chariots that stuck in the mud. The hills are measured from the south bank, looking north-west. | The chariot is the one of our game, with two horses and two men; a Roman writer gives them four horses and six men (x). They crossed on boats and floats and waded the last arm of the river (x); we show only the wading. |
| 3. Porus stays | He fought on from his elephant until he was wounded. | The ring of spears stands for his being alone. |
| 4. The bowl of water | A friend was sent, Porus was thirsty and drank. The friend's name, Meroes, and the wound in the right shoulder (x). | The stone, the bowl, that Alexander was in sight. |

## Kalinga, about 261 BCE

Sources: [Kalinga War](https://en.wikipedia.org/wiki/Kalinga_War), [Dhauli](https://en.wikipedia.org/wiki/Dhauli), [Sisupalgarh](https://en.wikipedia.org/wiki/Sisupalgarh); the land: [places/kalinga.md](places/kalinga.md).

| Picture | Known | Ours, or not known |
|---|---|---|
| 1. The river and the city | A walled city with two gates in each side; flat land; the Daya. | That it stood there in 261 is disputed. The wall, its towers of wood and the roofs of thatch are our reading. |
| 2. The empty field | Nothing is told of the battle itself. | Everything. No fallen people are shown. |
| 3. The mason | The words were cut in stone, with his remorse, in other parts of the empire. | That Ashoka stood by. The signs are real: "devanampiye piyadasi laja hevam" (the king Piyadasi, Beloved-of-the-Gods, thus...), the way his edicts open, in the script of the time (Brahmi). Drawn by us after the Unicode chart; the spelling is the one of the eastern inscriptions as remembered, to be checked by somebody who reads it. |
| 4. The elephant of Dhauli | The front of the rock is shaped as an elephant. That the inscription is below it (x). | Its shape is simplified after the elephant of the game; the huts are ours. |

## How to add a story
1. Texts: `writing/endings/<chapter>.json` → `python3 tools/story/take.py` copies them into `assets/story/` and renews `index.json`. A story before a chapter is called `before_<chapter>`.
2. Pictures: scenes in `tools/blender/story_<chapter>.py`; `story_box.py <out> <scene> carve` shows the drawing at once, without Blender. A page whose scene is missing keeps the scene before it.
3. Voice: `assets/voice/stories/<chapter>_<n>.mp3`, n from 1. Without it the page stands as long as reading takes.
4. Look at it alone: `tools/tests/story.html?id=<chapter>`; pictures of it: `tools/tests/story.cjs`.
