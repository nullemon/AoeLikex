# How a campaign battle begins: the village opening

The owner's rule (26 December 2026): every campaign battle starts with some resources and some villagers, not with a big army. The player gathers, builds and trains,
then marches to the goal. Villagers found on the map join. Where the story needs it a small army stands at the start, but building and gathering still matter.
The reason: six battles could be won without one order. **Doing nothing must never win, on any level.**

**27 December, the owner's newer rules.** Every battle begins with a village, the king and his guard. There are 15 to 40 minutes to build (15 on Hard, 20 on Medium, 28 on Easy), and the
time left stands at the top of the screen; the button begins the battle earlier. The enemy has a home too: a main house, houses, eight workers and a guard (`js/missions/foecamp.js`, entry
`village.camp`). A battle is won as it is written, or when the leader of the enemy is badly wounded, or when the main house has fallen and its guard is beaten: then the enemy gives up.
Halfway through the time of building the scouts find that camp. The rain of a battle never begins with the first minute. Every map has at least 52,000 tiles.

## One mechanism: `village: { ... }` on the battle

A battle keeps its own file as it is and gets one more entry. `js/missions/village.js` (`settle`, asked by `js/game.js` for every battle) does the rest:

| Part of the start kit | Entry | Default |
|---|---|---|
| Place | the land's own `base: [x, y]` (24 by 24 level tiles; or `base2`, whichever is nearer; not further than 90 tiles from the army), else `at: [x, y]`, else the kit looks for open ground with trees behind the army | the land |
| Hall | `hall: 'town'`, `'camp'` (an army far from home), `'own'` (the hall that stands in the fort or town of the battle comes to life, with its houses), `false` (the battle has a village of its own) | `'town'` and houses (`yards`) |
| Villagers | `villagers`. They are at work when the battle opens | 8, on Easy 2 more |
| Goods | `res` (Medium) | food 800, wood 500 (1,000 where no trees are near), stone 100, gold 200 |
| Small guard | `guard`: share of the soldiers of `setup()` that stays, each kind for itself; leaders always; `keep`: kinds left whole | 0.5 |
| Later help of the battle's own | `gift`: the same share for men its script brings. 1 where a second army takes over (Umrani) | 0.7 |
| Villagers who join | `folk: [[x, y, n]]`: nobody can harm or choose them; they join when the player's people come within 6 tiles | three and two, behind the army |
| Food, stone, gold beside the hall | `nodes` | 16 fruit groves, 4 gold, 3 stone; none where the land has a `base`. Trees are never added |
| Time of grace | `grace` (Medium), seconds until the battle begins by itself; less than the default is not taken. The walk from the town to the field is added by itself (`field: [x, y]`, else the middle of the guard) | 1200 |
| Enemy | `foes`: times the soldiers the battle was written with; leaders come once | 1 |
| What is trained | `raises: { barracks: [...], stable: [...] }` | what the age trains |
| Room | `most`; room for 20 more than stand there at first, then houses are needed | 100 |
| Leader in the thick of it | `lead`: 1.5 makes him so much hardier again on Easy and Medium | 1 |
| One level only | `easy: {...}`, `hard: {...}` with any of these; `hard: { foes: 1.08 }` replaces the rule | none |
| Last touch | `then(g)`: numbers the battle counted from its full army are set anew | `task.all` and `task.n` are set by the kit |

**Levels.** One rule for all: `RULES` in js/levels.js. Easy: goods x1.5, time x1.4, two hands more. Hard: goods x0.8, time x0.75, enemy x1.2 on top of the battle's own figures for Hard. The kit never makes an enemy smaller.
**Time and distance** stand in one place of js/missions/village.js: `QUIET` (seconds), `PACE` (tiles a second), `MOST`, `ROOM`, `TOWN` (the plan of the town on a land with a `base`).
**The way to the army.** Where the town stands on the land's `base`, a new barracks, range or stable sends its men to the army's first place by itself; the player can set another flag as always.
**Leaders** of the player bear 1.8 times as much on Easy, 1.5 times on Medium and 1.15 times on Hard. Men who are trained are as hardy as those the battle was written with.
**Peace.** While the village is built, posts in sight of each other keep still. An order to attack begins the battle.

While the village is built the battle's own clock stands at 0 and its `judge` is not asked: no wave comes, no timer runs. The panel shows "Gather, build and train
soldiers", the countdown, the number of soldiers, and a button **The army is ready** that begins the battle at once. It also begins when soldiers come to blows.
From then on every function of the battle sees `g.time` counted from its own beginning (and `lastHit` the same way), so the written battle needs no change.
A saved game from before the change has no village and plays on as it was.

Two small changes in the rules (`js/game.js`): `settle()` in the constructor, and `raises` in `trains()` and `cmdTrain()`. One new figure in `js/data.js`:
`countryfolk` (picture of the villager).

Practice players: `tools/tests/village_play.mjs` gives `withVillage(oldPlan, { build, train, villagers, hold, ready })`: it gathers, builds, trains, sends new men to the
place of muster and then lets the old plan lead the soldiers. `node tools/tests/village.mjs <battle> [level] [good|idle|mode] [seeds]` plays and counts.

## The 69 battles

**A. Have a village already; only the army is cut to a guard (6).** hydaspes, kalinga, chittor (hall, masons, stores inside the fort), lasthunt (camp, food, men
are raised), vellore (camp, farms, gun forts), kondavidu (camp and gold).

All battles of B and C and, of A, hydaspes and chittor are built; kalinga and lasthunt keep their old opening. The numbers stand in the `village:` line of each battle, not here.

**B. Village opening fits (40).** An army in its own country, or a camp that stood for days or weeks. The guard is the leader's household; the rest is trained.
khatoli, narmada, narrai2, kolhapur; pataliputra, seleucus, threekings, forestkings, kanchi, uncle, puri, vatapi, kasahrada, gudapura, tarain, tarain2, hinduvat,
diwani, udayagiri, raichur, dholpur, gagron, bayana, khanwa, bazbahadur, narrai, haldighati, gogunda, mohi, dewair, purandar, pratapgad, umberkhind, salher, umrani,
ponda, palkhed, jaitpur, bhopal, sonpet. In those with a plan in the story before the fight (pratapgad: hidden bands; umberkhind: the gorge; mohi: hidden) the
village lies behind the hiding places and the time of grace is the time before the enemy's column arrives.

**C. Small army and village (12).** History puts a garrison or a besieger's army on the spot; a third to a half stands, the village is inside the walls or is the siege camp.
ranthambore, stone, lastgate, chakan, purandar1665, ahmednagar (defenders: the town inside the fort, masons already there); ranthambore_akbar, ahmednagar_murad,
panipat_vanguard, haldighati_amber, gogunda_amber (the imperial camp: `guard` 0.5, and the camp trains); mahoba (a camp at the lake, far from home: `guard` 0.5).

**Since Version 79 the owner's rule holds for all: the six raids have a village too** (hotdish, panhala, pavankhind, pune, sinhagad, lastride; `village: {...}` in
their files, `final` and `after` in js/missions/village.js). In panhala1673 (sixty men and trumpets) the enemy has no camp before the fort has fallen; afterwards he holds camps in the plain like everywhere. What follows is what was thought before that.

**D. No village makes sense (11).** A flight, a raid or a ride that lives from having no camp:
- hotdish (a retreat by three roads after the attack on the city failed), kumbhalgarh (slipping out of the fort by night), panhala (the escape with two palanquins),
  lastride (a night flight with loads), dindori (a pack train on the road): the men are on the move from the first second.
- pune (a wedding party in disguise), sinhagad (a climb on ropes), panhala1673 (sixty men and trumpets): a village beside a night raid would be absurd.
- ahmedabad_akbar (a ride of eleven days that strikes before the camps wake), delhi (in and out before the armies return).
- pavankhind (a rearguard in a gorge).
For these the smallest change that makes orders necessary is the one made at the Pass: the men do not stand on the winning spot at the start. They have halted
behind it, in the stance "hold their ground" (they run after nobody), and the pass may stand open 80 seconds in all. In the measurement (docs/writing/LEVELS-all.md)
the other ten already lose without orders on every level; they get a check in `tools/tests/played.mjs` when their turn comes, and the same remedy if it fails.

## What the player must be able to do

Medium is for a newcomer with a slow hand. Two practice players: `good` gives orders every 1.5 seconds; `slow` (`slowly` in tools/tests/village_play.mjs) gives one order every 4 to 5 seconds,
its villagers stand idle until their turn comes. Both must win Medium. Doing nothing must lose on every level. `node tools/tests/village.mjs <battle> [level] [good|slow|idle] [seeds]`.

## Texts

Only the hint changes (it is not spoken): one sentence about gathering and training in front of the old one. Stories and "what really happened" are spoken and stay.
A sentence that no longer fits and has a recording is listed in `village_spoken.json` (key, old, new) for the narrator.

## Known limits

- The battle's clock is held, not the world: a storm or a night of the first second lasts through the building (`dusk` caps the dark).
- Where a script counts its own men under another name than `all` or `n`, or the parties of the enemy, `then(g)` sets the number anew (Haldighati). Each battle must be read for this.
- Wood comes only from the trees the land has. A village is placed where at least a dozen stand within 12 tiles, or the kit gives more wood.
- On Kolhapur the least number of riders was 14 of 53 and is 9 now: new riders come out of the stable all the time.

The slow hand in tests/village.mjs plays the first good plan; `SLOW` in a *_play.mjs names another one for it, and `folk: false` in withVillage() is for a fort where nobody gathers (chittor).

## The stores of the enemy, scouts (27 December, later)
- The enemy's camp has goods in store: 3, 6 or 10 new guards (Easy, Medium, Hard). Its workers bring in more. When the workers are gone he trains on until the store is empty.
- The camp is beaten when its main house has fallen AND nobody of the camp is left, neither guard nor worker. His king carried away, or the battle's own goal, ends the battle as before.
- Every stable of the player trains scouts, also in campaigns (js/scout.js). Button Auto (key R): he explores by himself and comes home.
- Music: calm while the village is built, the enemy's drums in the last minute, strong music for the first 75 seconds of the battle.
