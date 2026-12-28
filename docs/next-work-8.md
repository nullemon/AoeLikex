# Next work, part 8: more buildings, more life (29 December 2026)

The owner compared our game with a full list of what a great strategy game of this kind has. This is what we have, what is missing, and who does what.
We copy nothing: no names, pictures, texts or sounds of other games. Everything new is Indian, checked in history, and drawn by us.

## What we have already (do not build it again)
Villagers and four goods (food, wood, stone, gold); storehouse, mill, rice fields that are sown again; houses and a limit of people; four ages; hall, barracks, archery yard, stable,
elephant yard, siege yard, market with moving prices, Vidyapitha with 21 studies, 13 improvements in the workshops, towers, watchtowers, walls, gates that lift and lock, the Great Stupa with its countdown.
People go inside buildings, archers inside add arrows, the bell of the hall, meeting points, rows of training, repair, buildings damaged by degrees, ruins. Formations, guard, patrol, stand or follow, attack on the way,
groups 1 to 9, idle villagers, letters on the buttons, alarms with a place to jump to, fog, small map, map builder, statistics at the end, three levels, own soldiers for many kingdoms.

## Who does what
- **Laptop** (its graphics card draws much faster): all DRAWING of parts A and B except the fort. "City market" draws the buildings: smithy, house of healing, rest house, bamboo fence with gate. "City houses" draws the people and carts: javelin thrower, Vaidya, battering ram, caravan cart with its oxen. It begins when the film of the city gate is finished, so that two jobs never share the card.
- **Second account:** the RULES of parts A and B, the computer opponent, the tests, and the whole of part C. It draws nothing. Until a picture is there it works with the picture of a like thing (smithy: siege yard; javelin thrower: spearman) and never lets such a stand-in go online.
- **First account:** the fort, part D, putting everything together, and every release.

Where the laptop puts its pictures: branch `claude/laptop-reports`, folder `new/<name>/`, named as the files in `assets/sprites` (every age, states, wet, evening light, button picture), with `NOTES.md`: size, place of the feet, entries for the json files. First ONE picture, `new/<name>/look.jpg`: the new thing beside three old ones at the size of the game. The first account looks at it and answers in `docs/answers-new.md`; the states are drawn only after its yes.

## What is missing, in the order of its worth
Mark a line `[x]` when it is in, and write the commit beside it.

### A. New buildings
- [ ] **A1 Fort** (`fort`, 5x5, from the Kila Age). WE DO THIS ONE; art is being drawn. The strongest building: 650 stone; 4000 health; 5 arrows alone, up to 15 with people inside (each archer 1, every three others 1); range 8; room for 20; 20 more people for the kingdom; heals those inside; trains the kingdom's own soldiers; only stone throwers, cannon and elephants break it well. At most 3 for each side.
- [x] (rules; waits for the pictures) **A2 Weapon Smithy** (`smithy`, 3x3, Nagar Age, wood 150). Trains nobody. Five rows with a step in each age: blades, arrow heads, armour on foot, horse armour, archers' coats. The improvements `wootz`, `coat`, `strings`, `stirrups` move here from the barracks, yard and stable (old saved games must still open).
- [x] (rules; waits for the pictures) **A3 House of Healing** (`arogya`, 3x3, Kila Age, wood 175). Trains the **Vaidya**, a physician who walks with the army and makes the wounded well. No attack. Not a religious figure: a doctor with a bag of herbs. Nobody converts anybody. Source to check: Ashoka's second rock edict on medical care, and Faxian's report of the free hospitals of Pataliputra.
- [x] (rules; waits for the pictures) **A4 Caravan** from the market. A cart goes to another market or to a rest house (`sarai`) and brings gold; the longer the way, the more gold. Oxen are never hurt: when robbers strike, they are unhitched and run off, as in our battles. This keeps long games alive when the gold mines are empty.
- [x] (rules; waits for the pictures) **A5 Rest houses in the middle of the map** (`sarai`, stands there from the start, belongs to nobody). Whoever keeps soldiers beside it alone gets a little gold every minute. A reason to fight for the middle.
- [x] (rules; waits for the pictures) **A6 Bamboo fence** (from the first age, only wood, weak) with a small gate, drawn by pulling a line as the wall is.

### B. New soldiers and rules
- [x] (rules; waits for the pictures) **B1 Javelin thrower**: cheap, food and wood, no gold; strong against archers, weak against everybody else.
- [x] (rules; waits for the pictures) **B2 Battering ram** under a roof of hides: arrows hardly hurt it, men on foot do.
- [x] **B3 Shortest distance**: stone throwers and cannon cannot hit what stands close to them. The computer must know it too. (three steps, in open matches; test `near.mjs`)
- [x] **B4 Higher ground**: from a hill an arrow hits a quarter harder, uphill a quarter weaker. Only where the picture shows the height. (`js/highground.js`, test `highground.mjs`; only at the foot of the big hills of Mewar, Narmada, Odisha and Tungabhadra, the only places where men stand beside a hill that is plainly painted. If D paints walkable slopes, `slopes()` there is the one place to widen)
- [x] **B5 Cancelling an unfinished building** gives back the part that is not built yet. (test `giveup.mjs`)

### C. The screen
- [x] **C1 Row of everything in training or study**, small pictures at the left edge; a click goes there. It can be hidden like the goals. (`js/works.js`, test `works.mjs`)
- [x] **C2 Page "All buildings, soldiers and studies"** of the kingdom, from the menu, with what each is strong and weak against. (button "Your kingdom"; `js/almanac.js`, test `almanac.mjs`)
- [x] **C3 Game speed** in the menu (slower, normal, faster) and remembered. (slower, normal, faster, very fast)
- [x] **C4 Colours for people who see red and green alike.** (button "Colours" in the menu; `js/eyes.js`, `docs/colours.md`, test `eyes.mjs`)
- [x] **C5 A button says why it is dark** ("Needs the Kila Age", "Needs a barracks") everywhere, and the price that is missing is red.

### D. The land (WE DO THESE; the owner said yes to all five)
- [ ] D1 New colours: lighter land, clear blue water (approved, in Version 92).
- [ ] D2 Shores: wider sand, rocks, reeds, lilies.
- [ ] D3 Towns: paving, small gardens, carts and market goods between the houses. Soldiers and villagers must still get through.
- [ ] D4 Clearer colours of the sides on roofs, cloths and elephants.
- [ ] D5 Forests thicker and more mixed. The approved trees stay exactly as they are; nothing in them moves.
- [ ] D6 Bridges that armies can cross, first in open matches.

### Later, not now
Boats that fight and sea maps in open matches, playing over the internet, the eight legends marked "Coming soon", the phone, new spoken lines (the narrator is locked).

## How each piece is built
1. History first (Wikipedia, then better sources), five lines with links in `docs/buildings/<name>.md`.
2. The model in Blender, made as the siege yard is (`tools/blender/bld_military.py`, `age2.py`, `age3.py`, `age4.py`): every age in which it stands, growing, damaged, falling, the ruin, wet, evening light, button picture. Look at it beside its neighbours at the size of the game, and mend it until it is as good as they are.
3. Rules in `js/data.js` and `js/game.js`; the computer opponent must build and use it too (`js/ai.js`).
4. Tests: a new one for the piece, then the old ones in `tools/tests`. Old saved games must open. An open match on Medium must still last 50 to 60 minutes and be won by a careful newcomer.
5. The battles of the campaigns must not change by it, unless we say so.
6. Push after every finished piece, tick it off here, and write two or three plain sentences for the owner.
