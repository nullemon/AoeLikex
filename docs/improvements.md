# Improvements to buy

What can be learned in the buildings of an open match, in which age, and on what it rests. The numbers live in `js/improve.js`, the button pictures are made by `tools/blender/gains.py`. The battles of the campaign have none of this: their balance stays.

Each is bought once, stands in the queue of its building like a soldier, can be taken back until it is finished, and then holds for the whole side, also for those who are already there. The rival buys them too (`improve` in `js/ai.js`, `wish` in `js/improve.js`): on Easy none before minute 20.

| Name | Building, age | Effect | Price | Time | What it rests on |
|---|---|---|---|---|---|
| Iron Ploughshare | Mill, Gram | Fields give 15% more food | 100 food, 75 wood | 30 s | Later Vedic texts know iron implements and ploughing ([History of agriculture in the Indian subcontinent](https://en.wikipedia.org/wiki/History_of_agriculture_in_the_Indian_subcontinent)). The Suttanipata compares something with a ploughshare "that has got hot during the day" and hisses in water ([History of metallurgy in the Indian subcontinent](https://en.wikipedia.org/wiki/History_of_metallurgy_in_the_Indian_subcontinent)). |
| Iron Axe | Storehouse, Gram | Wood is cut 15% faster | 100 food, 50 stone | 30 s | Axes are among the iron finds of 600 to 200 BCE (History of metallurgy in the Indian subcontinent). |
| Two-Ox Cart | Storehouse, Nagar | Villagers bring home 20% more | 150 food, 125 wood | 40 s | The bullock cart, "used especially for carrying goods", drawn by one or several oxen ([Bullock cart](https://en.wikipedia.org/wiki/Bullock_cart)). |
| Steel Chisels | Storehouse, Nagar | Stone and gold come 15% faster | 150 food, 100 wood | 40 s | Chisels are among the same finds of 600 to 200 BCE (History of metallurgy in the Indian subcontinent). |
| Wootz Blades | Barracks, Nagar | Foot soldiers strike 15% harder | 150 food, 125 gold | 45 s | Crucible steel, made in southern India since the middle of the first millennium BCE; its blades were known for their sharpness and toughness ([Wootz steel](https://en.wikipedia.org/wiki/Wootz_steel), [Crucible steel](https://en.wikipedia.org/wiki/Crucible_steel)). |
| Stronger Bow Strings | Archery Yard, Nagar | Arrows of soldiers hit 15% harder | 125 food, 125 wood | 45 s | The Indian foot soldier's bow was as long as the man who carried it, as Arrian tells ([Indian campaign of Alexander the Great](https://en.wikipedia.org/wiki/Indian_campaign_of_Alexander_the_Great)). Strings of old were twisted from hemp and other plant fibres or sinew ([Bowstring](https://en.wikipedia.org/wiki/Bowstring)). |
| Quilted Coats | Barracks, Kila | Foot soldiers and archers have 15% more health | 200 food, 100 wood | 50 s | Soldiers in quilted armour are carved on the stupa of Sanchi ([Indian armour](https://en.wikipedia.org/wiki/Indian_armour)); the quilted coat stayed in use into Mughal times ([Chiltah](https://en.wikipedia.org/wiki/Chiltah)). |
| Stirrups | Stable, Kila | Horsemen strike 15% harder | 200 food, 125 gold | 50 s | A loop for the toe is seen on reliefs of the last centuries BCE. Leather stirrups are carved at Khajuraho in the tenth century, and a poem of Someshvara III, about 1130, speaks of golden ones. Iron stirrups came with the Mughals ([Stirrup](https://en.wikipedia.org/wiki/Stirrup)); so the game says only "Stirrups". |
| Elephant Armour | Elephant Yard, Kila | Elephants have 15% more health | 250 food, 150 gold | 60 s | It protects the elephants. Rajendra Chola had an armoured elephant force ([War elephant](https://en.wikipedia.org/wiki/War_elephant)); an inscription of Mularaja II mentions mail on elephants (Indian armour). |
| Stronger Cannon Wheels | Siege Yard, Shahi | Cannon shoot 10% farther | 200 wood, 200 gold | 60 s | Akbar designed gun carriages himself to make his cannon more accurate ([Mughal artillery](https://en.wikipedia.org/wiki/Mughal_artillery)). |
| Great Capital | Royal Hall, Shahi | The kingdom can hold 250 people instead of 200 | 1500 food, 1000 wood, 800 stone, 400 gold | 120 s | A rule of the game (the owner's wish of 26 December): the last step of the people limit is bought. Megasthenes describes Pataliputra as a very large city with many gates and towers ([Pataliputra](https://en.wikipedia.org/wiki/Pataliputra)). |

A second kind of learning, the studies of the Vidyapitha, of which many run at the same time, is told in [vidyapitha.md](vidyapitha.md).

How much each one gives (10 to 20 percent) is a rule of the game, not a measured fact. "Farther" for the gun carriages stands for a better aim.

Left out: stone wedges for the quarry (no Indian source was found) and stores of stone in the towers (the text that should name them, the Arthashastra, book II, could not be opened from here). No animal is used up or harmed by any of these; the oxen of the cart are only drawn as its yoke.

## The Weapon Smithy (open matches; as soon as its pictures are there)

The smithy (150 wood, Nagar Age) trains nobody. It has five rows with one step in each age; a step waits for the one before it. Wootz Blades, Strong Bowstrings, Quilted Coats and Stirrups are bought there and no longer in the barracks, yard and stable. In the battles of the campaigns, and before the pictures of the smithy are there, they stay in their old houses. What somebody has learned in an older saved game stays learned. History: [smithy](buildings/smithy.md).

| Row | Nagar | Kila | Shahi |
|---|---|---|---|
| Blades | Wootz Blades, 15% | Hardened Edges, 8% | Watered Blades, 8% |
| Arrows | Strong Bowstrings, 15% | Steel Arrow Heads, 8% | Narrow Arrow Heads, 8% |
| On foot | Iron Helmets, 6% | Quilted Coats, 15% | Coats of Mail, 8% |
| Horses | Quilts for Horses, 6% | Stirrups, 15% | Mail for Horses, 8% |
| Archers | Arm Guards, 6% | Light Scale Coats, 6% | Coats with Plates, 8% |

On Medium the computer buys the later steps only from minute 25 on, on Easy from minute 40, and slowly.
