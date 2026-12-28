# How to play

You lead a kingdom in old India. Begin with a few villagers, build a town, train soldiers and beat your neighbour.

**1. Gather.** Choose a villager, then choose what to gather.

- **Food:** fruit groves, rice fields, deer and sheep.
- **Wood:** trees.
- **Stone and gold:** the rocks they lie in.

Beside your hall stands a **Mill**: villagers bring food there. Build a Storehouse close to trees and rocks, and another Mill close to fields that lie far off, so that nobody has to walk far.

**Rice fields** give food when the fruit near your hall is eaten. A field costs 60 wood. One villager works each field, so build one field for every villager who is to farm. When a field is harvested it is sown again by itself for another 60 wood: with wood in the stores your fields never run out.

**2. Build houses.** The top bar shows your people and the room you have for them, for example 18/25. Each house gives room for more people. When there is no room left, nobody new is trained: build houses.

Build together: two villagers need half the time, and four villagers are four times as fast. Select the building site to read how long it still takes.

**3. Go up the ages.** There are four: **Gram** (village), **Nagar** (city), **Kila** (fort) and **Shahi** (royal). Save enough, then choose the next age at the Royal Hall. Each age brings stronger buildings, new soldiers and a higher limit of people:

| Age | Most people |
|---|---|
| Gram | 100 |
| Nagar | 125 |
| Kila | 150 |
| Shahi | 200 |
| Shahi, with the **Great Capital** | 250 |

The Great Capital is the last improvement at the Royal Hall. You still need enough houses for everybody. A campaign battle has its own limit.

**4. Train soldiers.** The Barracks trains foot soldiers, the Archery Yard archers, and the Stable horsemen. From the Nagar Age on the Siege Yard builds engines that break walls. From the Kila Age on the Elephant Yard has war elephants, which break them too. What belongs to a later age stands dark in the menu, with the name of that age. Mix your soldiers, and keep some at home as guards.

**5. Guard your town.** There are two towers, and they do different work.

- **Watchtower:** cheap and quickly built. It sees far and blows a horn when enemy soldiers come near. It never shoots, and it breaks easily.
- **Archer Tower:** costs stone and takes longer. It shoots arrows at every enemy who comes close.

Put a Watchtower far out, where the enemy may come from, and an Archer Tower beside what you want to protect.

**Go inside.** Villagers and foot soldiers can hide: 20 in the Royal Hall, 5 in an Archer Tower, 5 in a House. Right click on the building. The bell of the hall calls all villagers inside. When the building falls, they all come out unhurt.

**When your hall falls,** the match is not lost. While any of your people live, you play on. Villagers can build a new Royal Hall in any age, for 200 wood and 100 stone. With no building left, they pile up what they gather, and it counts.

**6. Win.** Destroy all the buildings of your neighbour; fields, walls and Watchtowers do not count. Or, from the Kila Age on, build the great monument of your age and keep it standing for eight minutes.

**Easy, Medium, Hard.** You choose one before an open match.

- **Easy:** you begin with more goods (400 food, 400 wood, 250 stone, 150 gold) and nine villagers. The fruit, stone and gold near your hall hold half as much again, one more rock of gold and one of stone stand in sight of your hall, deer graze close by, and your fields hold a quarter more. Your rival is gentle: he builds slowly and comes late, with a few men.
- **Medium:** the usual start (250 food, 250 wood, 150 stone, seven villagers). Your rival grows as you do. He visits twice with a small troop before his armies come.
- **Hard:** the same start as on Medium. Your rival builds fast, walls his town and comes early with a large army.

On every level your rival plays by your rules: the same prices, the same times, the same start, and no goods as a gift. He knows where your town lies, as you know where his lies. With good play every level can be won.

In a campaign battle the three levels only change how strong the enemy is.

**Campaigns.** Here you fight famous battles of India beside great leaders. Read the story first. Then follow the goals on the screen, because each battle has its own rules. A leader who is badly wounded is carried home and comes back: a battle is lost only when the Royal Hall has fallen and the leader is badly wounded too, or when nobody is left. At the end you read what really happened, and what is only told.

**Sacred animals and trees.** Cows, oxen, buffaloes, peacocks, langurs and blackbuck are never harmed. Pipal, banyan and khejri trees are never cut. The game does not let anybody do it, so you cannot do it by mistake.

**Saving.** The game saves by itself every minute, and when you leave. A battle that you left waits on its page on the map: press Continue. The game keeps twelve matches in this way; when a thirteenth begins, the oldest goes, and the game tells you. Five more places in the menu are yours.

**Weather.** Rain, wind and clouds are only to look at. They do not change the fight, and you can turn them off in the menu.

---

Notes for whoever builds this in (not for the player):

- **On the screen** (26 December): How to Play in the game is the short form of this page, two pages in `index.html` (`#help`, js/howto.js): “Your first match” and “All keys”. Whoever changes a rule here looks there too.

- **Levels and fields** (26 December): what each level gives is `GIFT` in `js/levels.js`, how the rival plays is `LEVELS` in `js/ai.js`; `tools/tests/levels.mjs` checks the numbers of this page.
- **Checked against** commit `5d1381d` on `claude/wizardly-curie-rkbddg` (`js/data.js`, `js/game.js`, `js/improve.js`): limits of people, both towers, build times, the word Gold.
- **Gold** is now the word in the game too. Only its key in the code is still `iron`.
- **The horn** sounds once, and again only after 40 seconds without an enemy in sight. Villagers and animals do not set it off.
- **Deer and sheep** do give food in the game, and ordinary trees give wood. So the page names the animals and trees that are safe, and does not say “no animal is harmed”.
- **The limit of people** in the table holds for open matches. A battle has 60 unless it names another number.
