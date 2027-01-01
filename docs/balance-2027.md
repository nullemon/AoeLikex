# Win table of the 69 battles (1 January 2027)

**Practised player: 56 won, 0 lost, 13 open. Idle player: 0 won, 22 lost, 47 open.**

How it was played: Medium, seed 1, state b96814f1, each game stopped at 60 game minutes (`node tools/tests/slowhand.mjs <file> <good|idle> 1 standard <battle>`, LIMIT=3600). Both players are computer players, not people. "Practised" builds and trains by the good plan and starts the battle itself; "idle" gives no order at all.

How to read it: numbers are game minutes. "open 60" means undecided at the cap, neither won nor lost. "First battle" is the historic battle; after it comes the war for the enemy's camps, and the whole round counts only when that is over. One seed each is a look at every battle, not a win rate: a few minutes or one camp more or less means nothing.

## Mended

- Three Kings (threekings): a king who was carried off on the road left his army standing there, the storm on the city never came and the first battle had no end (idle, seed 1: still none at minute 100). Now his men count as arrived, and the city is stormed. Afterwards on seeds 1 to 3: idle setback in the first battle 3 of 3, practised won 3 of 3. The table shows the mended state.
- Umrani (umrani): the army starts beside the water, and without any order it sometimes held until evening with 8 to 13 men left; it then got a fresh army for Nesari and won the first battle (Medium 2 of 8 seeds, Easy 2 of 4). Now the lake is lost with fewer than 15 men on Easy and Medium (before 7; Hard stays at 7). Afterwards idle has a setback on 12 of 12; whoever gives orders, even the slow hand, still has 40 or more men there and wins as before. The table shows the mended state.
- The same fault as at the Three Kings in two more battles, found by reading the code and with a probe that has the leaders of the other side carried off early: Kanchi (kanchi), where a king who was kept could never be freed by his people, and Puri (puri), where the clock until the lord sails away stood still. Both could still be won or lost before. With the leaders carried off 8, 60 and 180 seconds after they appear (all 69 battles, Medium, seed 1), no first battle hangs any more.

## The 13 rounds still open at 60: long, not stuck

Played again with a cap of 120 minutes, Easy and Medium, seeds 1 and 2: **all 52 games were won**, the slowest at 86.5 minutes. No goal failed to fire, and the enemy does not rebuild without end: about half an hour into the war he runs short of men, and in the end he gives up his camps by himself.

| battle | Easy, seeds 1 / 2 | Medium, seeds 1 / 2 | Medium, seed 1, more patient player | longest time without a camp falling (Medium) | target length | over 45 minutes for a human? |
|---|---|---|---|---|---|---|
| gudapura | 47.1 / 44.5 | 65.8 / 50.4 | 49.8 | 34 | 40 | yes |
| lastgate | 49.9 / 46 | 68.1 / 78.3 | 71.8 | 43 | 45 | yes, much |
| udayagiri | 82.4 / 47.4 | 83.1 / 51.2 | 74.6 | 39 | 50 | yes; on Easy too |
| khatoli | 44.1 / 43.8 | 68.4 / 47.7 | 67.1 | 38 | 45 | yes |
| kumbhalgarh | 51.6 / 51.5 | 74.5 / 71.4 | 68.3 | 47 | 45 | yes, much |
| purandar | 62.5 / 82.1 | 80 / 79.2 | 84 | 63 | 45 | yes, much; on Easy too |
| pratapgad | 51.3 / 75.6 | 63.6 / 78 | 50.6 | 60 | 45 | yes, much; on Easy too |
| panhala | 45.1 / 52.2 | 81.5 / 77.7 | 81.5 | 60 | 45 | yes, much |
| pavankhind | 48.4 / 47.5 | 70.8 / 64 | 70.6 | 44 | 50 | yes |
| chakan | 50.4 / 71.2 | 80.9 / 75.3 | 83.3 | 44 | 45 | yes, much; on Easy too |
| purandar1665 | 84.9 / 84.1 | 81.9 / 82.6 | 81.9 | 39 | 45 | yes, much; on Easy too |
| vellore | 44.3 / 49.2 | 86.5 / 76.5 | 86.5 | 65 | 50 | yes, much |
| ahmednagar | 44 / 45.2 | 75.2 / 45.1 | 66.1 | 38 | 45 | yes |

Numbers are minutes. The target is a proposal: the end of the historic battle and about 32 minutes of war, as in the rounds that go well. Nothing was changed for it.

Why they are long: the time goes before one main house. In the two games followed step by step (purandar on Medium, seed 2; udayagiri on Easy, seed 1) the practised player sends 12 to 20 men, one band after another, at a house with two to four towers as soon as its guard is beaten, loses them, and has no food left for a real army. That is a fault of the computer player. But it is not the whole reason: with a player who waits for 7 men more for each tower (column "more patient"), four rounds became 8 to 16 minutes shorter (gudapura, pratapgad, ahmednagar, udayagiri) and nine stayed about as long. So the camps themselves may also be hard for a human; only a game by a person can say that. The practice player uses no siege engines there.

## porus

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| hydaspes | won 43.6 | won 17.3 | 8/8 | open 60 | setback 26.7 |  |

## chandragupta

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| hotdish | won 44.7 | won 12.4 | 6/6 | lost 41.5 | setback 22.5 |  |
| pataliputra | won 50 | won 19.1 | 8/8 | lost 48.3 | setback 25.8 |  |
| seleucus | won 46.4 | won 20.4 | 8/8 | open 60 | setback 24.5 |  |

## ashoka

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| kalinga | won 49.2 | won 13.5 | 10/10 | open 60 | setback 48.4 |  |

## samudragupta

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| threekings | won 47.8 | won 11.2 | 10/10 | open 60 | setback 26.0 | mended, see above |
| forestkings | won 50.3 | won 12.1 | 10/10 | open 60 | setback 25.6 |  |
| kanchi | won 45.5 | won 11.8 | 10/10 | open 60 | setback 29.4 | practised lost 1 hall |

## pulakeshin

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| uncle | won 53.3 | won 12.6 | 3/3 | open 60 | setback 27.2 |  |
| puri | won 51 | won 12.0 | 10/10 | open 60 | setback 32.2 |  |
| narmada | won 46.3 | won 13.1 | 8/8 | open 60 | setback 24.7 |  |
| vatapi | won 58 | won 14.0 | 3/3 | lost 59.1 | setback 25.4 |  |

## naiki

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| kasahrada | won 52.7 | won 14.4 | 8/8 | open 60 | setback 25.9 |  |

## prithviraj

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| gudapura | open 60 | won 10.3 | 1/3 | open 60 | setback 33.4 | practised: 1/3 camps at the cap |
| mahoba | won 52.3 | won 15.8 | 3/3 | open 60 | setback 32.3 |  |
| tarain | won 59.4 | won 13.7 | 7/7 | open 60 | setback 23.7 |  |
| tarain2 | won 44.7 | won 13.5 | 8/8 | open 60 | setback 25.2 |  |

## hammir

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| ranthambore | won 44.7 | won 11.0 | 4/4 | open 60 | setback 25.1 |  |
| hinduvat | won 53.5 | won 14.3 | 8/8 | open 60 | setback 36.6 |  |
| stone | won 48.6 | won 15.6 | 8/8 | open 60 | setback 28.3 |  |
| lastgate | open 60 | won 13.5 | 2/3 | open 60 | setback 28.0 | practised: 2/3 camps at the cap |

## krishnadevaraya

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| diwani | won 46.3 | won 15.2 | 4/4 | lost 55 | setback 25.7 |  |
| udayagiri | open 60 | won 16.4 | 6/7 | open 60 | setback 24.4 | practised: 6/7 camps at the cap |
| kondavidu | won 50.2 | won 13.9 | 4/4 | lost 45.6 | setback 25.9 |  |
| raichur | won 46.7 | won 11.9 | 10/10 | lost 42.6 | setback 24.0 |  |

## sanga

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| khatoli | open 60 | won 15.2 | 5/7 | open 60 | setback 27.4 | practised: 5/7 camps at the cap |
| dholpur | won 53 | won 12.1 | 4/4 | open 60 | setback 24.2 |  |
| gagron | won 49.6 | setback 9.5 | 10/10 | open 60 | setback 25.3 | practised: first battle a setback |
| bayana | won 44.5 | won 14.1 | 4/4 | lost 46.9 | setback 24.3 |  |
| khanwa | won 53.3 | won 11.9 | 9/9 | lost 34.5 | setback 27.3 |  |

## durgavati

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| bazbahadur | won 44.8 | won 15.1 | 10/10 | open 60 | setback 25.2 |  |
| narrai | won 46.6 | won 10.4 | 10/10 | open 60 | setback 24.0 |  |
| narrai2 | won 51.7 | won 14.3 | 8/8 | open 60 | setback 27.2 |  |

## pratap

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| chittor | won 50.7 | won 16.5 | 4/4 | lost 56.9 | setback 27.4 |  |
| haldighati | won 53.1 | won 13.7 | 7/7 | open 60 | setback 31.9 |  |
| gogunda | won 49.2 | won 14.7 | 4/4 | open 60 | setback 28.5 |  |
| mohi | won 48.4 | won 12.6 | 4/4 | open 60 | setback 33.0 |  |
| kumbhalgarh | open 60 | won 13.3 | 1/3 | lost 57 | setback 22.9 | practised: 1/3 camps at the cap |
| dewair | won 53.4 | won 14.0 | 8/8 | open 60 | setback 35.4 |  |
| lasthunt | won 44.7 | won 13.6 | 4/4 | lost 28.4 | none | practised lost 3 halls; idle lost in the first battle itself |

## shivaji

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| purandar | open 60 | won 13.3 | 4/5 | open 60 | setback 24.0 | practised: 4/5 camps at the cap |
| pratapgad | open 60 | won 13.0 | 3/4 | open 60 | setback 25.8 | practised: 3/4 camps at the cap |
| kolhapur | won 46.5 | won 10.1 | 6/6 | lost 41.4 | setback 22.8 |  |
| panhala | open 60 | won 14.8 | 4/5 | open 60 | setback 29.1 | practised: 4/5 camps at the cap |
| pavankhind | open 60 | won 17.3 | 1/3 | open 60 | setback 22.5 | practised: 1/3 camps at the cap |
| chakan | open 60 | won 14.2 | 2/3 | open 60 | setback 24.6 | practised: 2/3 camps at the cap |
| umberkhind | won 43.5 | won 12.3 | 4/4 | open 60 | setback 22.4 |  |
| pune | won 50.3 | setback 8.1 | 4/4 | open 60 | setback 30.5 | practised: first battle a setback |
| purandar1665 | open 60 | won 15.2 | 2/3 | open 60 | setback 27.8 | practised: 2/3 camps at the cap |
| sinhagad | won 52.1 | won 11.4 | 4/4 | open 60 | setback 41.1 |  |
| dindori | won 49.3 | won 15.5 | 7/7 | open 60 | setback 23.4 |  |
| salher | won 47.9 | won 13.2 | 6/6 | open 60 | setback 31.5 |  |
| panhala1673 | won 53.8 | setback 18.2 | 3/3 | open 60 | setback 32.0 | practised: first battle a setback |
| umrani | won 50.4 | won 18.2 | 6/6 | open 60 | setback 23.9 | mended, see above |
| ponda | won 53 | won 13.4 | 7/7 | lost 59.1 | setback 25.6 |  |
| vellore | open 60 | won 15.8 | 1/3 | open 60 | setback 35.5 | practised: 1/3 camps at the cap |
| lastride | won 48.5 | won 13.1 | 10/10 | lost 59.1 | setback 26.7 |  |

## bajirao

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| palkhed | won 44.3 | won 10.6 | 6/6 | lost 30.8 | setback 21.6 |  |
| jaitpur | won 53 | won 10.6 | 4/4 | open 60 | setback 23.1 |  |
| delhi | won 48.7 | won 12.5 | 8/8 | lost 33.1 | setback 24.5 |  |
| bhopal | won 47.1 | won 10.4 | 8/8 | lost 48.3 | setback 25.5 |  |

## chandbibi

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| ahmednagar | open 60 | won 14.1 | 6/7 | open 60 | setback 27.4 | practised: 6/7 camps at the cap |
| sonpet | won 44.3 | won 13.5 | 8/8 | lost 39.4 | setback 27.3 |  |

## akbar

| battle | practised | first battle | camps | idle | first battle | remark |
|---|---|---|---|---|---|---|
| panipat_vanguard | won 40.5 | won 10.8 | 11/11 | lost 32.9 | setback 24.3 |  |
| ranthambore_akbar | won 48.8 | won 13.4 | 10/10 | open 60 | setback 23.7 |  |
| ahmedabad_akbar | won 44.4 | won 13.3 | 10/10 | lost 31.1 | setback 23.0 |  |
| haldighati_amber | won 40.3 | won 10.1 | 11/11 | lost 36 | setback 24.5 |  |
| gogunda_amber | won 48.4 | won 14.3 | 10/10 | open 60 | setback 24.1 |  |
| ahmednagar_murad | won 42.3 | won 10.9 | 11/11 | lost 31.4 | setback 22.5 |  |
