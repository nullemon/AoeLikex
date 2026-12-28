# Point 5: the Hydaspes, a camp under attack gets weaker

**Done** (`js/missions/worn_camp.js`; small hooks in `foecamp.js`, `goon.js` and one line of goals in `village.js`). It is asked for by the battle itself with `village: { camp: { weakens: 1 } }`; only the Hydaspes does so.

What was wrong: when a main house was struck, the camp "called for help" and new men came out of nothing. Its attacks on the village also began in the camp one was fighting in, and in the first battle four full troops came back.

Now, as soon as six soldiers fight in a camp:

- Nobody is trained there until 45 seconds after the last blow. The most men it can have goes down with everyone who falls. Left alone it gets one place back every 100, 75 or 60 seconds (Easy, Medium, Hard).
- Help comes out of the guard of another camp, at most half of it, and is missing there. The message says so.
- In the first battle the troops that come back get smaller: 1.2, 0.95, 0.65 and 0.4 of the usual number (before, four times the full one).
- The next attack on the village does not begin in a camp under attack.

**One sees it:** the goals say "The near camp under attack: main house 62%, 8 of 14 men left". The news tells when a third of the guard has fallen and when nobody is left. Each time a tent of the camp burns.

**Numbers of `village:`** Only `camp: { weakens: 1 }` was added to the Hydaspes. No figure of the war, the time or the goods was changed, for this or any other battle.

**Tests.** `tools/tests/worn_camp.mjs`: all well on three levels, also a saved game, and Umrani keeps the old rule. Practice player on the Hydaspes:

| Level, way | Before | Now |
|---|---|---|
| Medium, slow hand, seed 1 | won, 56 minutes, lost 257 men | won, 60 minutes, lost 255 |
| Medium, slow hand, seed 2 | not played | won, 51 minutes, lost 232 |
| Hard, good plan, seed 1 | not played | won, 54 minutes, lost 186 |
| Easy, doing nothing | not played | lost |
| Medium, doing nothing | not played | lost |
| Medium, straight at the camp in the first battle, seed 1 | lost, 56 minutes | lost, 59 minutes, the main house fell at the same second |

`single_course.mjs` against the untouched copy, seven minutes without an order: Umrani, Khatoli, Umberkhind, Diwani, Mahoba, Palkhed and Kalinga run exactly as before. The other battles go through the same switch, but were not compared one by one.

**Not sure.** The comparison is made with one or two games for each line. No person has played it.
