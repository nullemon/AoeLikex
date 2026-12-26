# The River Behind Him: the Tungabhadra near Kampli, about 1003 to 1008

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/satyashraya.json`. Used by `satyashraya` (js/missions/rajaraja_river.js). Sketch plan with north, scale and tile numbers: [satyashraya.jpg](satyashraya.jpg) (left: the measured ground; right: the land of the game).

The land is turned so that the river runs from left to right across the lower part of the screen and the Cholas march up the screen, away from home: north points up and to the right (40 degrees). It is 9.0 by 10.4 km; one tile is about 82 m.

## Why here
**Where the Cholas crossed the Tungabhadra is not known, and no battle is recorded at this place.** The Wikipedia page on Emperor Rajaraja Chola says only that the Cholas went into the land of King Satyashraya and that he won back the land up to the Tungabhadra. We needed a real piece of that river with flat country north of it and one place to wade through. This stretch, where the river makes an S-bend at about 15.42 N, 76.59 E, has both. From memory, not from a page we read: the town of Kampli lies on the south bank here, and Hampi about 17 km to the south-west in a straight line (checked by the second reader on OpenStreetMap: Kampli at 15.406 N, 76.605 E, only 1.7 km south-east of the ford). The place of Kampli is on this land, but the town is left out; Hampi is outside it.

## Sources
- [Rajaraja I](https://en.wikipedia.org/wiki/Rajaraja_I): read in part (through a reader, on 26 December 2026). Chola inscriptions say Satyashraya fled; the Hottur inscription of Satyashraya speaks of an army of 900,000 (the number in the translation in Epigraphia Indica 16; the 955,000 of Wikipedia has no source that we found and is not used) that laid the country waste, and says that King Satyashraya drove the Cholas away and took their baggage carts. The stone accuses the Cholas of cruelty to people without weapons; the game says only that, soberly. Who led that army is not settled: the stone gives a row of titles (Rajaraja Nityavinoda Rajendra-vidyadhara, Nurmadi Chola), which the first translator took for Emperor Rajaraja Chola himself and Wikipedia takes for Prince Rajendra Chola. That the emperor was in this war himself is very likely: his inscription in the Thanjavur temple says he gave gold flowers “having returned from the conquest of Satyasraya”. Both sides claim the victory. King Satyashraya regained his land up to the Tungabhadra.
- Western Chalukya pages of Wikipedia: read in summary only. King Satyashraya ruled from 997 to 1008; places named for the Chola campaign are Donur, Banavasi, Unkal near Hubli, Kudalasangama and parts of the Raichur Doab. None of them is on this land.

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| The ford | 15.4180, 76.5944 | 74, 76 | guessed: put where the measured valley bends; whether men could wade here is not known |
| The river | see `river` in the recipe | | the line follows the measured valley floor |
| The camp of the Cholas, the three lines of the Chalukyas | north of the ford | | invented |
| The three empty villages | | | invented |
| The road | from the ford to the north | | invented |

## Real
The course of the Tungabhadra through the S-bend and the very flat country on both sides: the whole land lies between 372 and 431 m.

## Squeezed and smoothed
The river is 3 tiles wide everywhere, about 250 m; the real bed is wider in places and full of rocks and islands, which are left out. The small streams that run into it are left out. An army of thousands is 61 men; King Satyashraya's is about 100 and then more.

## Guessed
The ford. That the ground north of the river was fields and open scrub with small woods at the edges, as it is now.

## Free
Everything about the fight. That the Chalukya spearmen stood in closed ranks which swords and arrows could hardly hurt, opened them for an elephant that came alone and struck it from the side, and that an elephant with men on foot beside it broke a rank for a few moments: the story text says they had learnt to open their ranks, and the writing file says openly that this is invented. That King Satyashraya drew back when two thirds of his own line were down, gathered his men again and sent riders round to the ford. The three villages are empty and cannot be harmed; nobody unarmed is on the land. The carts at the ford are scenery.
In this battle everybody stands three and a half times as long as elsewhere in the game, so that a line can be seen to open and close.

## Left out
Kampli, Hampi and every holy place along the river; the canals, dams and bridges of today.

## Pictures that are needed
Stand-ins are used and marked in `js/data.js`:
- **King Satyashraya** (`satyashraya`; now the Rajput horseman): a Western Chalukya king of about 1005 on horseback, with a sword and a round shield. No likeness of him is known to us.
- **Chalukya Spearman** (`chalukyaspear`; now the ordinary spearman): a man on foot with a long spear and a tall shield. A second state would help the play much: the same man stepped aside with the shield down, for the moments when his rank is broken.
- **Loaded cart** (now the hay cart): an ox cart piled with sacks, jars and bundles, without oxen.
