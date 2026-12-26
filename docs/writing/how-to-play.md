# How to play

You lead a kingdom in old India. Begin with a few villagers, build a town, train soldiers and beat your neighbour.

**1. Gather.** Choose a villager, then choose what to gather.

- **Food:** fruit groves, rice fields, deer and sheep.
- **Wood:** trees.
- **Stone and gold:** the rocks they lie in.

Build a Storehouse close by, so that nobody has to walk far.

**2. Build houses.** Each house gives room for more people. When there is no room left, you cannot train anybody.

Build together: two villagers need half the time, and four villagers are four times as fast.

**3. Go up the ages.** There are four: **Gram** (village), **Nagar** (city), **Kila** (fort) and **Shahi** (royal). Save enough, then choose the next age at the Royal Hall. Each age brings stronger buildings, new soldiers and a higher limit of people:

| Age | Most people |
|---|---|
| Gram | 100 |
| Nagar | 125 |
| Kila | 150 |
| Shahi | 200 |
| Shahi, with the **Great Capital** | 250 |

The Great Capital is the last improvement at the Royal Hall. You still need enough houses for everybody. A campaign battle has its own limit.

**4. Train soldiers.** The Barracks trains foot soldiers, the Archery Yard archers, and the Stable horsemen. The Elephant Yard has war elephants and engines that break walls. Mix them, and keep some at home as guards.

**5. Guard your town.** There are two towers, and they do different work.

- **Watchtower:** cheap and quickly built. It sees far and blows a horn when enemy soldiers come near. It never shoots, and it breaks easily.
- **Archer Tower:** costs stone and takes longer. It shoots arrows at every enemy who comes close.

Put a Watchtower far out, where the enemy may come from, and an Archer Tower beside what you want to protect.

**6. Win.** Pull down all the buildings of your neighbour; fields, walls and Watchtowers do not count. Or, from the Nagar Age on, build the great monument of your age and keep it standing for eight minutes.

**Campaigns.** Here you fight famous battles of India beside great leaders. Read the story first. Then follow the goals on the screen, because each battle has its own rules. At the end you read what really happened, and what is only told.

**Sacred animals and trees.** Cows, oxen, buffaloes, peacocks, langurs and blackbuck are never harmed. Pipal, banyan and khejri trees are never cut. The game does not let anybody do it, so you cannot do it by mistake.

**Weather.** Rain, wind and clouds are only to look at. They do not change the fight, and you can turn them off in the menu.

---

Notes for whoever builds this in (not for the player):

- **Checked against** commit `5d1381d` on `claude/wizardly-curie-rkbddg` (`js/data.js`, `js/game.js`, `js/improve.js`): limits of people, both towers, build times, the word Gold.
- **Gold** is now the word in the game too. Only its key in the code is still `iron`.
- **The horn** sounds once, and again only after 40 seconds without an enemy in sight. Villagers and animals do not set it off.
- **Deer and sheep** do give food in the game, and ordinary trees give wood. So the page names the animals and trees that are safe, and does not say “no animal is harmed”.
- **The limit of people** in the table holds for open matches. A battle has 60 unless it names another number.
