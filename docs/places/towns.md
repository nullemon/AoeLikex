# How towns were laid out, and how the game lays them out

For the village an open match begins with and for all the computer builds (`js/towns.js`). **(x)** = read only as an extract in a search result, or remembered. Plans: `plan-regions.png`.

## What is known
### Gram: villages, about 600 to 300 BCE
- After the Pali texts: houses close together, parted by narrow lanes; a grove beside the village; beyond it the rice fields without fences, one big stretch; then common grazing and wild wood ([Rhys Davids, Buddhist India, ch. 3](https://ibiblio.org/britishraj/RhysDavids/chapter03.html)). This is a picture drawn from texts, not a dug-up plan.
- Whole villages of one craft (potters, smiths, carpenters), and villages at the gates of towns ([ch. 2](https://ibiblio.org/britishraj/RhysDavids/chapter02.html); [essay](https://www.wisdomlib.org/history/essay/settlement-in-early-historic-ganga-plain/d/doc370527.html) (x)).
- Navdatoli, older: round and square houses of wattle and clay ([Navdatoli](https://en.wikipedia.org/wiki/Navdatoli)).

### Nagar: towns, about 500 BCE to 500 CE
- **Sisupalgarh:** square, about 1.1 km a side, two gates in each. Streets from the gates make a grid of nine squares; houses about 7.5 by 10 m with tiled roofs; stone-lined tanks and a pillared building in the middle ([Sisupalgarh](https://en.wikipedia.org/wiki/Sisupalgarh); [Smith and Mohanty](https://anthro.ucla.edu/wp-content/uploads/2025/11/2012_smith_and_mohanty_backdirt_sisupalgarh.pdf) (x)).
- **Bhir Mound** at Taxila: no plan at all. Crooked streets, narrow lanes, houses round a court, shops on the street, soak-wells ([Bhir Mound](https://en.wikipedia.org/wiki/Bhir_Mound)).
- **Kaushambi:** earth rampart about 4 miles round, moat, gates between bastions. **Ujjain:** rampart and moat early. **Rajagriha:** stone walls over five hills ([essays](https://books.openedition.org/ifp/4014) (x)).
- **Arthashastra** (how a town *ought* to be, not proof that one was): three royal roads each way, twelve gates, moats; the king's house in the best part; dealers and fine crafts to the east, weavers and armourers to the west; burial grounds outside ([Shamasastry's translation](https://www.wisdomlib.org/hinduism/book/kautilya-arthashastra/d/doc365604.html) (x)).
- So both existed: the ruled town and the grown one. The game takes the ruled one for Nagar.

### Kila: forts, about 700 to 1300
- **Devagiri / Daulatabad:** rings one inside the other: town, great fort, royal fort, rock. Moats; crooked gateways with horn works ([Daulatabad Fort](https://en.wikipedia.org/wiki/Daulatabad_Fort)).
- **Chittor:** seven gates, one after the other, on the way up; dozens of tanks on the hill, 85 water works counted in all ([UNESCO file](https://whc.unesco.org/document/153036) (x)). People lived inside, and still do.
- **Kumbhalgarh** (15th century): seven gates, very long wall, palace on the highest point (x).

### Shahi: about 1300 to 1700
- **Fatehpur Sikri:** palaces on the ridge, wall on three sides, a lake on the fourth. From the Agra Gate a street of stone shops leads to a crossing of four markets and on to the drum house; mint, treasury and workshops lie by it ([Fatehpur Sikri](https://en.wikipedia.org/wiki/Fatehpur_Sikri); [Archnet](https://www.archnet.org/sites/2635) (x)).
- **Vijayanagara:** the royal centre, the crowded town and fields with canals between them ([Penn Museum](https://www.penn.museum/sites/VRP/html/Urbanform.html) (x)).
- **Jaipur** (1727) with its perfect grid is later than our age and was not used.

## What the game does with it
Everything is counted from the hall. "Front" is where the road leaves for the other town.

| | Gram | Nagar | Kila | Shahi |
|---|---|---|---|---|
| Hall | on an open place, 3 tiles kept free all round, and a square of 10 by 10 before it | same | same | same |
| Streets | the road, and one crooked lane | road and two cross streets | same | same, the front one is the bazaar |
| Houses | close to one another, not in rows | in rows along the streets, front half | same | same |
| Market | (none yet) | on the main street, 7 tiles out | same | same |
| Soldiers' yards | round the drill ground, which begins 13 tiles out: 8 tiles deep, 16 wide, bare earth | same | same | same |
| Towers | first by the way out | same, then all round | ring at 10.5 tiles | same |
| Fields | behind the hall, outside the houses | same | same | same |
| At the start | hall, 2 houses | hall, 3 houses, market | and a tower | hall, 4 houses, market, tower |

- The main street is 4 tiles wide, lanes are 2, and nothing is ever built on the street, the square or the drill ground. (Since 25 December. Matches saved before keep their old, narrower town: `old` in `js/towns.js`.)
- Trained soldiers take the next free place in rows on the drill ground. Where a player's barracks stands elsewhere, on open ground near it. A flag set by the player goes before both. About 80 men have room.
- A well by the open place, a tank 10 tiles aside and hay by the fields, where there is room.
- If the plan has no room left, the computer builds as it did before: anywhere near. Storehouses always stand by what is dug or cut, for the sake of play.
- The player is free to build as they like.

## Real, squeezed, guessed, free
- **Real in kind:** open place, main street with the market, rows or huddle by age, tank, fields outside.
- **Squeezed:** a town of a kilometre is 20 to 25 tiles across; six houses stand for hundreds.
- **Guessed:** which way each town faced; where the soldiers' yards stood; one plan for all regions (a town of the south was not one of the Punjab).
- **Left out:** temples and shrines, which stood in or by nearly every such town. Tanners, who lived at the edge: the game shows no hides and no cattle for sale. Quarters by caste: the texts give them, the game does not show them.

## Open
- Potters and dyers at the lee edge are known from texts but have no picture yet.
- Wells per house, drains and the layout of southern villages (Uttaramerur) were not checked.
