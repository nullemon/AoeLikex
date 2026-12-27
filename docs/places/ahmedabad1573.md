# Ahmedabad, 2 September 1573

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/ahmedabad1573.json`. Used by `ahmedabad_akbar` (js/missions/akbar.js). Sketch plan with north, scale and tile numbers: [ahmedabad1573.jpg](ahmedabad1573.jpg) (left: the measured ground; right: the land of the game).

**West is up on the screen**, north is on the right. One tile is about 60 m. Akbar comes from the upper right, on the road from Patan. The Sabarmati crosses the picture from right to left, the city lies at the lower left.

## Sources
- [Gujarat under Akbar](https://en.wikipedia.org/wiki/Gujarat_under_Akbar): read. The siege of about two months, 600 miles in nine days, Muhammad Husain Mirza and Ikhtiyar-ul-Mulk killed, Saif Khan, the bones of the sheep, the horse that lay down and the word of Bhagwan Das (from the *Mirat-i-Ahmadi*).
- [Akbar](https://en.wikipedia.org/wiki/Akbar): read in part. Eleven days instead of six weeks, outnumbered, 2 September 1573, the tower of heads.
- [Mughal conquest of Gujarat](https://en.wikipedia.org/wiki/Mughal_conquest_of_Gujarat): read. The winter before: the fight with 200 men after the crossing of the Mahi (Sarnal).
- [Muhammad Husain Mirza](https://en.wikipedia.org/wiki/Muhammad_Husain_Mirza): read. It says that he was handed over by the ruler of Khandesh; a caption on the same page has him captured on 2 September. We follow the other pages.
- The *Akbarnama* itself was not opened.

## Coordinates and tiles
| Mark | Lat, lon | Tile | How we know |
|---|---|---|---|
| Sabarmati | 23.0900, 72.6010 to 23.0080, 72.5745 | | the bed is clear in the heights; measured. The river of 1573 may have run a little differently |
| Ford | 23.0570, 72.5805 | 67, 44 | that he crossed is certain from the lie of the land; **the place is guessed** |
| DelhiGate, Shahpur, Khanpur, Dariapur, Prem, Kalupur | about 23.0275 to 23.0375, 72.5775 to 72.6015 | 51, 79; 40, 70; 27, 77; 57, 91; 59, 101; 54, 108 | gates of the old city wall, from memory, a few hundred metres uncertain |
| Arrival | 23.0650, 72.5590 | 52, 8 | road from Patan. Guessed |
| CampNorth, Mirza, CampEast, Ikhtiyar | see the recipe | 62, 67; 78, 71; 75, 102; 66, 121 | the besiegers. Only "around the city" is known; all four places guessed |

## Real
The course of the river, the city on its eastern bank, the flat land. The wall stood in 1573.

## Squeezed
The wall is drawn in steps along the tiles. Only its northern half is on the land.

## Guessed
The camps, both fords, the fields, the streets behind the wall, the order in which the four troops come.

## In the game
Wall, one working gate (Delhi Gate), fourteen houses. The city cannot be attacked; only its bread runs out. No mosque and no temple is shown.

## Left out
The Bhadra fort and the great mosques of the city. The tower of heads is told in the afterword and not shown.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 12.9 by 14.9 km at the scale of the field. Cut by `python3 tools/geo/bigland.py ahmedabad1573`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** the course of Sabarmati outside the field: it follows the lowest ground of the measured heights, not a map of the river; its width is that of the field. The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 80, -20; 39 tiles to walk from where the player begins, 99 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round 133, 8; 65 steps on foot from the player's hall, 81 from where he begins.
