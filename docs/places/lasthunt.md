# The Last Hunt, 1584 to 1586

Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/), cut by `tools/geo/places/lasthunt.json`. Sketch plan with north, scale and tile numbers: [lasthunt.jpg](lasthunt.jpg) (left: the measured ground; right: the land of the game).

A whole country: about 60 km from Gogunda to Chavand. North is up on the screen. One tile is about 800 m, so men, tents and houses are far too large for the hills, as on an old picture map.

## Sources
- [Maharana Pratap](https://en.wikipedia.org/wiki/Maharana_Pratap) and [Chavand](https://en.wikipedia.org/wiki/Chavand) (Wikipedia): Jagannath Kachhwaha's campaign, the towns taken back (Udaipur and Gogunda among them), Chavand as capital from 1585.
- [Life of Maharana Pratap](https://www.esamskriti.com/essays/pdf/17%20F%20Life%20story%20of%20Maharana%20PratapCalendar_2016_translation.pdf), read only in extracts through a search engine: Awargarh and Kolyari in the hills of Jhadol as refuges.

## Coordinates and tiles
| Place | Lat, lon | Tile |
|---|---|---|
| Udaipur | 24.5854, 73.7125 | 30, 21 |
| Gogunda | 24.7500, 73.5330 | -2, 21 |
| Chavand | 24.1830, 73.8080 | 78, 52 |
| Zawar, where the paths meet | 24.3560, 73.7100 | 53, 44 |
| Awargarh | 24.36, 73.50 (guessed) | 34, 62 |
| Ubeshwar | 24.60, 73.50 (guessed) | 10, 39 |
| Girwa, the valley south of Udaipur | 24.47, 73.72 | 42, 32 |
| Dhebar | 24.33, 73.90 | 72, 29 |
| Parsad | 24.195, 73.585 (guessed) | 57, 71 |

## Real
How Udaipur, Gogunda, Zawar and Chavand lie to each other; the long ranges in the west; the plain of Mewar in the north-east, whence the columns come; the ways between the camps follow the valleys.

## Squeezed
Everything: this is a country, not a field.

## Guessed
That the camp stood in just these six places in those years. Chavand and Awargarh are named as Pratap's places, the other four are ours. We found no account of how the search went. The ways are the easiest walking, not known old roads; the one from Ubeshwar to Girwa is drawn by us, south of the hills behind Udaipur, so that nobody has to pass the garrison.

## Changed
The two posts to take back were Mohi and Gogunda. They are now Udaipur and Gogunda: both are named among the places regained, and Mohi lies outside this country.

## Left out, because later
The lake of Jaisamand at Dhebar (from 1685), the lakes of Udaipur in their present size.

## Free
Fruit, trees, the houses at the two posts.

## The last fight (27 December)
Told: Mohi, Mandal and dozens of small posts were taken back. Ours: that their soldiers gathered once more before Udaipur, and the men of Udaipur who join.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 172 by 197 km at the scale of the field. Cut by `python3 tools/geo/bigland.py lasthunt`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 10 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 47, -14; 93 tiles to walk from where the player begins, 69 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round -8, -31; 62 steps on foot from the player's hall, 122 from where he begins.
