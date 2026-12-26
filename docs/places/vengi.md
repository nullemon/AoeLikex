# Vengi: from the Krishna at Bezawada to the hall of Vengi, about 1000

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/vengi.json`. Used by `saktivarman` (js/missions/rajaraja_guest.js). Sketch plan with north, scale and tile numbers: [vengi.jpg](vengi.jpg) (left: the measured ground; right: the land of the game).

North is up. The land is 66 by 76 km; one tile is about 600 m. It is the flat country between the rivers Krishna and Godavari, with the last low hills of the Eastern Ghats in the north-west and the lake Kolleru in the east.

## Why here
Vengi was the land between the two rivers, and its old capital, also called Vengi, is held to be Pedavegi near Eluru. An army from the Chola country comes from the south-west and crosses the Krishna at Bezawada (Vijayawada), where the river leaves the hills. From there to Pedavegi it is about 60 km: one land holds the whole road. **That the campaign went this way is our guess.** Wikipedia's page on Emperor Rajaraja Chola, the only one we read, says only that he beat Jata Choda Bhima and set Saktivarman on the throne; it names no battlefield. There is no Wikipedia page for Saktivarman or for Jata Choda Bhima (asked on 26 December 2026: not found); the pages Vengi and Eastern Chalukyas name both, as a second reader found.

## Sources
- [Rajaraja I](https://en.wikipedia.org/wiki/Rajaraja_I): read in part. Vengi, Saktivarman, Bhima's return and his taking of Kanchi, the marriage of Kundavai.
- Where Vengi, Bezawada and the villages lie: from memory and from the measured map, not from a page we read.

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| Where the Cholas begin, north-east of Bezawada (Vijayawada) | 16.545, 80.635 | 39, 99 | our mark, 4 km north-east of the town, which lies at 16.514, 80.619 (Wikipedia) |
| The ford of the Krishna at Bezawada | 16.515, 80.615 | see the recipe | from memory; close to today's barrage |
| Gannavaram | 16.545, 80.80 | 59, 78 | real place; that it was a village then is a guess |
| Agiripalli | 16.68, 80.78 | 39, 63 | real place, at the foot of a hill; guess as above |
| Gudivada | 16.435, 80.995 | 98, 68 | real and old place |
| Helapuri (Eluru) | 16.71, 81.085 | 74, 21 | real; Helapuri is the old name of Eluru |
| Vengi (Pedavegi), the hall | 16.81, 81.10 | 62, 6 | from memory |
| Bhima's camp | 16.755, 80.985 | 55, 27 | invented |

## Real
The plain, the hills in the north-west, the line of the Krishna, the places named above.

## Squeezed and smoothed
The Krishna is drawn as one line with one ford at Bezawada; its many arms and islands are gone. Of the lake Kolleru only a western bay is drawn, and its shore is guessed: the lake has changed much in a thousand years. Four villages stand for a whole country. Two armies of many thousands are about 55 Cholas and about 65 men of Bhima.

## Guessed
That the hall of the kings still stood at Pedavegi about 1000: the capital later moved to Rajamahendravaram, and it is not certain when. The road of the army; the three ways between the villages; where Bhima camped; that Bhima's men held Agiripalli and Helapuri; the flag of Bhima (the game flies the Chalukya flag for him, for want of his own: he was a Telugu Choda, and this should be changed when a flag is made).

## Free
Everything about how the battle is played: that a village is won when it has seen Saktivarman for half a minute in peace; that its men then join the Cholas, and the men of villages that never saw him march with Bhima; the grain that may be taken and the villages that shut their doors; the riders sent after the guest; that Saktivarman rides at the enemy against his orders; Bhima's household in the hall. The old woman who knew his father is invented. Emperor Rajaraja Chola himself is not on this field: the texts do not say that he led the army in person, and so the game does not show him.

## Left out
Every temple and holy place of the country, among them the hill shrines of Bezawada and Agiripalli and the Buddhist remains near Pedavegi. The town of Bezawada. The second war of 1001 to 1003, in which Bhima came back and was killed: it is told in the truth text only.

## Pictures that are needed
Stand-ins are used and marked in `js/data.js`:
- **Saktivarman** (`saktivarman`; now the horseman): a prince of about thirty on a horse, an Eastern Chalukya; well dressed but not in Chola fashion, a guest's plain armour, a royal umbrella over him (the umbrella is already drawn by the game).
- **Jata Choda Bhima** (`bhima`; now the war elephant): an older, hard commander on a war elephant with a howdah; a Telugu Choda lord. He flees when badly hurt and is never shown killed.
- A **flag for Jata Choda Bhima** (now the Chalukya flag).
