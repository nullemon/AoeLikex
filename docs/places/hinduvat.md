# The pass of Hinduvat, about 1300

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/hinduvat.json`. Sketch plan with north, scale and tile numbers: [hinduvat.jpg](hinduvat.jpg) (left: the measured ground; right: the land of the game).

**Nobody knows today where this pass was.** This is a real pass of the same hills, on a likely way to the fort. North is up on the screen. One tile is about 60 m.

## Sources
- Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/). Paths and villages of today: open map (OpenStreetMap), looked at only.
- [Hammira Mahakavya, summary by N. J. Kirtane](https://archive.org/download/hammira-mahakavya/hammira-mahakavya_djvu.txt), pages 29 to 38: read, in a badly scanned text. The name is written Hindavat there.
- [Dasharatha Sharma, Early Chauhan Dynasties](https://archive.org/download/early-chauhan-dynasties-dashrath-sharma/Early%20Chauhan%20Dynasties%20%28Dashrath%20Sharma%29_djvu.txt), pages 125 to 128 and 134 to 135: read.
- [Alauddin Khalji’s conquest of Ranthambore](https://en.wikipedia.org/wiki/Alauddin_Khalji%27s_conquest_of_Ranthambore): read. Searches for the name on maps (Nominatim) and in the web, also in Hindi, found nothing.

## What the sources say about the place
- The army of Delhi lay on the river Banas (“Varnanasa”). Bhimasimha beat it there, went home towards Ranthambore, and was caught “in the middle of the Hindavat pass”. So the pass lies between the Banas and the fort.
- The next army “reached Hindavat” and had its fortified camp there, with ditch and wooden fence.
- The year after, two armies crossed “the dangerous pass” before they took Jhain and came to the fort.

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| Pass | 26.0965, 76.5075 | 62, 53 | measured saddle; that it is Hinduvat is a guess |
| North height | 26.1010, 76.5125 | 62, 41 | measured shoulder, made level |
| South height | 26.0925, 76.5010 | 60, 66 | measured shoulder, made level |
| Delhi camp | 26.1195, 76.4855 | 6, 49 | guessed: the valley by which one comes from Jhain |
| Foot | 26.1040, 76.4985 | 42, 54 | measured: mouth of the side valley |
| Inner valley | 26.0895, 76.5105 | 75, 58 | measured |
| To the fort | 26.0720, 76.4870 | 70, 109 | the long valley, about 6 km farther to Ranthambore |
| To the Banas | 26.1290, 76.5000 | 11, 19 | direction; the river lies about 7 km farther north |
| Hill path | 26.0965, 76.4915 | 43, 72 | our invention |

## Real
The ridge of sandstone with a wide saddle through it at 26.097, 76.508, between the plain in the north-west and the long inner valley that runs straight towards Ranthambore, about 10 km away. From the plain one rises about 60 m to the saddle. A track still goes behind it. The Banas is about 10 km north of the saddle.

## Squeezed
The road up is about 6 tiles wide. The two shoulders above the pass are made level for soldiers.

## Guessed
- **That this is Hinduvat.** Other gaps in the same ridge, such as the one at 26.047, 76.437 by today’s park road, are as possible.
- The place of the camp, with ditch and fence, in the plain before the pass. The paths over the two heights, which let the player come down from several sides.
- Fields and villages.

## Where sources differ
Sharma, in a note on page 125, thinks that the poem has moved the death of Bhimasimha from the time of Jalaluddin (1291) to that of Alauddin; on page 126 he tells it under about 1300. We follow the poem. The poem tells of a victory over a camp; the holding of the pass before it is ours.

## In the game
No wall and no town: 24 tents and carts of Ulugh Khan in the plain (12 camps), the village of 6 houses, two camps of the defenders behind the saddle. The village is never a target. That the enemy hides fresh riders in the two side valleys is our use of the ground; the poem only says that Bhimasimha was cut off below. Each of the three attacks has two lines. At the end the men before the tents have to be beaten, then the last guard of Ulugh Khan, and only then can he be driven off; the poem tells of the attack on the camp from eight sides, the numbers and the order are ours.

## Left out
Roads, reservoirs, park tracks and villages of today.

## Free
Trees, rocks, fields. Before the harvest, as Bhoja is said to have advised: the winter crop stands green or yellow in the plain.

## To build
| What | Tile | How |
|---|---|---|
| Hammira’s post | 63, 52 | 6 huts of branches, a low wall of loose stone across the saddle, 2 watch fires |
| Watch on the heights | 63, 41 and 60, 65 | a small stone breastwork each |
| Camp of Ulugh Khan | 6, 49 | 20 tents in rows, 14 by 12 tiles; ditch and wooden fence round it, gates to the road; baggage in the middle, horse lines in the east |
| Dead ground | 34, 51 to 50, 46 | where the enemy pretends to run |
| Village in the plain | -2, 61 | 6 mud houses, a well; people have gone into the hills |
| Fields | the plots in the land file | millet and wheat |

No town, no fort. The number of tents and houses is ours.

## What may be fought over, and what not
The post, the breastworks, the camp with its fence, tents and baggage may be fought over. The village, its well and its people are not a target. No temple or shrine is known here, and none is shown. The women in the camp are not shown; the text tells what the poem says of them.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 12.9 by 14.9 km at the scale of the field. Cut by `python3 tools/geo/bigland.py hinduvat`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 130, 20; 80 tiles to walk from where the player begins, 137 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 190, 62; 86 steps on foot from the player's hall, 152 from where he begins.
