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
| Pratap wounded. A Jhala chief took some of the royal emblems, was taken for the Rana and killed | 3 | same |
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
- How the two cenotaphs look in detail: **our shape**. Ours have the usual form of such pavilions in Rajasthan (stepped base, slim pillars, sloping eave, ribbed dome). Somebody should compare them with a photograph.
- The word "rumour" is used for the emperor's arrival because the sources say it was not true.

## How to add a story
1. Texts: `writing/endings/<chapter>.json` → `python3 tools/story/take.py` copies them into `assets/story/` and renews `index.json`. A story before a chapter is called `before_<chapter>`.
2. Pictures: scenes in `tools/blender/story_<chapter>.py`; `story_box.py <out> <scene> carve` shows the drawing at once, without Blender. A page whose scene is missing keeps the scene before it.
3. Voice: `assets/voice/stories/<chapter>_<n>.mp3`, n from 1. Without it the page stands as long as reading takes.
4. Look at it alone: `tools/tests/story.html?id=<chapter>`; pictures of it: `tools/tests/story.cjs`.
