# Point 4: soldiers gather beside their house

**Done.** New soldiers, healers and machines go to open ground beside the house that trained them, as the player sees it, and a little farther off (`js/gathering.js`). Before, they went to the nearest open ground, and that was mostly the ground before the door.

- Never on the picture of the house, and not on the ground before its door (7 half tiles deep). Not on a field, not in a gate and not within three tiles of one, and not where carts go: the way of every cart that is on the road now, and the way from each market to its rest house or second market.
- Nobody has to walk through a gate to reach the ground. In a battle nobody is sent to ground within 15 tiles of an enemy.
- When the ground is full, the next men take the next ground. In a crowded town the ground is smaller; only when there is none at all beside the house, the men stand before it, and still not on its picture.
- The player's own gathering point counts as before, also when it stands right before the door.
- **Battles too.** Until now the men of a battle stayed standing at the front corner of the house. This walk is no order of the player and does not begin the battle.
- A saved game does not hold the ground. In an old one the men who stand there already keep their places, and only new ones go beside the house.

**Tests.** `tools/tests/gathering.mjs` (parts `open`, `crowded`, `flag`, `battle`, `old`): eight houses in five lands, four crowded towns with 60 men, a market with a caravan and a gate, 14 battles, an old saved game: all well. `tools/tests/gathering.cjs`: ten men are trained by real clicks at 1920x1080, then the picture of the Barracks is clicked in ten places: ten times the Barracks is chosen. `clicks.cjs`, `saves`, `rally`, `orders`, `houses`, `stuck`, `strike_back`: all well.

**Not sure.** Looking for the ground costs 15 to 30 milliseconds, at most once a minute for a house that trains. In the picture made by `gathering.cjs` the earth is black, because the test runs the page by hand; in the running game it is painted as always.
