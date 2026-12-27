# Umberkhind, early February 1661

Cut by `tools/geo/places/umberkhind.json`; the bands, the barrier and the column are set in `js/missions/shivaji_umber.js`. North is up on the screen. One tile is about 45 m; the land is 110 by 127 tiles.

## Sources
- [Rai Bagan](https://en.wikipedia.org/wiki/Rai_Bagan): Shaista Khan sent Kartalab Khan and Rai Bagan against the Konkan; they chose the path of the Kurvanda Ghat; Shivaji waited in the forest near Umberkhind with archers and swordsmen; she advised Kartalab Khan to ask for a truce. It quotes the Shiv Bharat, a poem of Shivaji's court, chapter 29.
- [maayboli](https://www.maayboli.com/arch/1/shivaji/umberkhind.shtml), [durgbharari](https://durgbharari.in/umbrkhind/), [sadashree](https://sadashree.substack.com/p/battle-of-umberkhind): popular accounts, read when the texts in `docs/writing/shivaji.json` were written; numbers and dates differ.
- Heights: [Terrain Tiles on AWS](https://registry.opendata.aws/terrain-tiles/).

## Real
The edge of the plateau near Kurvande at about 600 m, the wall of rock below it, the gorge that runs down to the south and then bends to the west, the ridge south of it, and the open valley at its lower end. All from measured heights.

## Squeezed
The column: tens of thousands in the accounts, about sixty men here, in five parts eight tiles apart.

## Guessed
Where in the gorge the fight was. We took the main gorge below the Kurvanda pass; the memorial of today near Chavani was not checked against a map. The line of the old path (the easiest way over the measured ground). That the stream was dry: one popular account says so for February.

## Free
The barrier of logs, the one pool, the drums, the carts, the five parts of the column, and that three places decide the day.

## Left out
Villages and roads of today.

## The wide country
Since 26 December the field of the battle lies, unchanged, inside a huge land of 52,896 tiles, about 9.7 by 11.2 km at the scale of the field. Cut by `python3 tools/geo/bigland.py umberkhind`; how it works: [bigland.md](bigland.md).
- **Measured:** the heights, and from them the hills and where the ground is closed. Heights are of today: dams, quarries and reservoirs of our time are in them.
- **Guessed:** The roads outside the field: they take the easiest way to the edge.
- **Ours:** woods, fields, wells, stone, gold, fruit, and the 7 small villages, which have no names because they are invented.
- **Room for a base:** 25 by 25 tiles round 39, 143; 76 tiles to walk from where the player begins, 131 from the enemy.
- **Room for the enemy's camp:** 25 by 25 tiles round -34, 69; 115 steps on foot from the player's hall, 153 from where he begins.
