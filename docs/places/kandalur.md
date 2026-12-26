# Kandalur Salai: the bay of Vizhinjam, about 988

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/kandalur.json`. Used by `kandalur` (js/missions/rajaraja.js). Sketch plan with north, scale and tile numbers: [kandalur.jpg](kandalur.jpg) (left: the measured ground; right: the land of the game).

The land is turned so that the sea lies along the bottom of the screen: north points up and to the left (315 degrees). It is 4.6 by 5.3 km; one tile is about 42 m.

## Why here
**Where Kandalur Salai lay is argued, and Vizhinjam is our choice.** Wikipedia's page [Battle of Kandalur Salai](https://en.wikipedia.org/wiki/Battle_of_Kandalur_Salai) says that the place is "generally identified" within the city of Thiruvananthapuram (Valiyasala), about 12 km north-north-west of Vizhinjam. A second opinion puts the salai near the Ay capital at Vizhinjam; a village called Kandalur also lies about 20 km east of Vizhinjam. We chose the bay of Vizhinjam because it is a real harbour of that time with a beach on which ships can lie, and because a Chola general took Vizhinjam, perhaps in the same campaign. The truth text of the battle says that this is the second opinion.

## Sources
- [Rajaraja I](https://en.wikipedia.org/wiki/Rajaraja_I): read in part. The Larger Leiden plates say that he "destroyed ships at Kandalur-Salai"; earliest inscriptions about 988; it is unclear whether Chera or Pandya warriors fought.
- [Battle of Kandalur Salai](https://en.wikipedia.org/wiki/Battle_of_Kandalur_Salai): read on 26 December 2026. About 988, the fourth year of the reign; the place "a subject of scholarly debate"; a salai read as a feeding house, a hall, a roadstead or a place of military training; the opponent the Chera king or the Pandyas; a stone found at Chengam in 2009 (reported in The Hindu, 27 November 2009) says that he split a ship of the Chera king in two and destroyed boats. We read the page, not the stone.
- [Vizhinjam](https://en.wikipedia.org/wiki/Vizhinjam): read. 8.37917 N, 76.99139 E; capital of the Ay kings from the 8th to the 11th century; a fort of the 8th or 9th century; "sacked by the Cholas".

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| Vizhinjam | 8.3792, 76.9914 | 56, 94 | Wikipedia |
| The three beaches with ships | see `BEACHES` in the mission | along the shore | invented |
| The fishermen's huts and boats | right end of the bay | | invented |
| The three watch fires | on the last rise before the sea | | invented |
| Where the Cholas begin | top of the land, the inland side | | guessed: they came over the mountains from the east |

## Real
The coast from the last rocks of Kovalam at the left edge to the bay of Vizhinjam and the shore south-east of it (the western beach of the game lies west of the bay, the middle and eastern beaches and the fishermen's huts south-east of it), and the rolling ground behind it up to 80 m.

## Squeezed and smoothed
The shore is the measured line where the land meets the sea, **smoothed**: the small rocky points and coves are gone, so that a row of ships can lie on the sand. In truth much of the western part is rock, not beach. A strip of bare sand is drawn along the whole shore. A fleet and an army of thousands are 14 hulls and about 60 men on each side.

## Guessed
Everything about the fight: that the ships lay on the beach, in three places; the huts of the crews; the watch fires; that the Cholas came by land (the Wikipedia page thinks of the navy or of both). Who held the place: the game says "the southern kings" and flies the Chera flag. The Chengam stone names a ship of the Chera king, so the guess is a fair one; in 865 the salai belonged to the Ay king, a vassal of the Pandya king. That the emperor was there himself is not known.

## Free
Crews that push their ships into the water and throw sand on a fire; ships that get away and bring their men back to fight on land (no ship sails in this battle: a hull that floats is simply gone); the fishermen on the right, whose huts and boats lose the battle for whoever harms them.

## Left out
The fort and the town of Vizhinjam, its rock-cut shrine and every other holy place; the harbour and breakwaters of today.

## Pictures that are needed
Stand-ins are used and marked in `js/data.js`:
- **Warship on the Sand** (`warship`, 2 by 2 tiles; now the picture of the covered trench): a sewn-plank warship of the 10th century drawn up on a beach, mast down, no crew; with building stages not needed, but two damaged states, collapse and a burnt ruin.
- **Fishing Boat** (`fishingboat`, 1 tile; now the fallen log): a dugout canoe with a net.
- **Fisherman's Hut** (`fisherhut`; now the house of the first age): palm-leaf hut, nets drying beside it.
- **Emperor Rajaraja Chola** (`rajaraja`; now the guardsman): on foot here, about forty years old; the bronze and the mural at Thanjavur are the nearest likenesses. Bare chest, jewellery, tall crown or knotted hair, sword.
- **Sailor of the Fleet** (`sailor`; now the spearman): a man in a waist cloth with a short blade, no armour.
