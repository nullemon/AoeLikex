# Colours for people who see red and green alike

About one man in twelve sees red and green alike. The button "Colours" in the menu puts blue in the place of green and bright orange in the place of red: health bars, rings, the plot of a new building, prices that are missing, warnings. A missing price is underlined as well.

How far two colours lie apart for red-blind and green-blind eyes (the smaller of the two, CIE76, simulated with the matrices of [Machado, Oliveira and Fernandes 2009](https://www.inf.ufrgs.br/~oliveira/pubs_files/CVD_Simulation/CVD_Simulation.html)); below about 20 they are easily taken for each other:

| pair | normal | clear |
|---|---|---|
| "it can stand here" and "it cannot" | 27 to 28 | 99 |
| Vermilion and Leaf (first and fourth side) | 9 | not worn together |
| the four sides, the nearest two | 9 | 39 |

The sides wear, beside the player's own colour, what js/eyes.js `SIDES` says; the player's own colour never changes.

Colour is never alone. With the clear colours chosen

- each side has its own shape on the small map as well: the player's own men are dots and houses squares, as always; the first enemy is a triangle, the second a flat bar, the third a cross; the walls of others are broken lines;
- every enemy soldier in the field stands in a ring;
- the choice is remembered by the browser for the next time (`tools/tests/eyes.mjs`).

The flags of the kingdoms were thought of for the small map, but at that size (four to eight pixels) nothing but their colour is left, and many kingdoms share one flag.
