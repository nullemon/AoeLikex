# Share B, played by the slow hand

Base: main + `04_mend4_2.patch` + the seven wide patches. Standard. Real mouse events on the real page, one click in 1.5 seconds of battle time (`tools/tests/slow_hand.cjs`).
All 23 battles: three tries with one plan and one try doing nothing. Doing nothing lost in all 23.
"After" is played with the mend; there it says how many games. "In work" = given to another session: reported here, not changed.

**How far to trust it.** The hand carries out the plan of our practice players (`*_play.mjs`), so "won" means: the battle can be won at this pace. Whether the screen tells a newcomer the plan was judged from the texts and pictures of the first two minutes.
Four battles were played with a simpler plan of my own (`hand_plans.mjs`), because the practice plan moves man by man, which no slow hand can do. There the better result comes from the plan and the mend together: panipat_vanguard, stone, udayagiri, gagron; in diwani only the order to leave the wounded Sultan is simpler.

## For all battles
- **Black wedge.** Steep ground inside the old field stayed unknown while all the new country is known: a hard black patch in the picture and on the small map. Mended for every battle that uses `know()`: `mends/_know.patch`.
- **Too short.** 18 of the 23 are won in less than 7 minutes, most in 2 to 6 (The Stone too, now that it can be won); the goal is 8 to 25. Not changed here, because the village starts are in work.
- **A fault on the page, `js/input.js` line 263 (in work, not changed):** a fighting order at an enemy far away, with a unit chosen that cannot walk (stone thrower), stops with "Cannot set properties of null (setting 'then')", and nobody attacks. Seen twice in The Stone. Mend: `for (const u of far) if (u.order) u.order.then = ...`. No other fault on the page in any game.
- The job says the left button gives orders too. On this base only the right button does.
- "Your people are under attack" (interface, not changed) still speaks to the player as "you".

## Battle by battle, worst first
| battle | before | time | doing nothing | what was wrong | mend | after |
|---|---|---|---|---|---|---|
| kondavidu (in work) | 0 of 3 | 5:51-8:50 | lost 3:30 | lost in three ways: too few men through the western gate, too few men left, no pay in the camp. The wall of the fort is a short stump beside the hill | none | - |
| udayagiri | 0 of 3 | 7:26-8:08 | lost 3:45 | the stonecutters had a button, their shields had not; after each rock the shields came too late | a button "Shields to rock N" | 4 of 6, 8:01-8:03 (first plan 2 of 3: the emperor was left in the fight; second plan 2 of 3: too much grain came through) |
| stone | 0 of 3 | 9:26-9:31 | lost 6:50 | Nusrat Khan stood at the turning point for 2 seconds; a stone flies for 3 | he stops for 6 seconds (easy 8, hard as before); the text says where, and which thrower reaches it | 3 of 3, 3:27-4:04 |
| panipat_vanguard | 0 of 3; with the simple plan 3 of 3, and 1 of 3 in a second round | 2:14-4:31 | lost 3:48 | "Do not stand before them!" did not say what to do instead; too few riders were left for the last ride | the text says it; the riders are tougher on Standard | 6 of 6, 4:20-4:41; doing nothing lost 4:40 |
| ranthambore_akbar | 1 of 3 | 5:30-5:32 | lost 4:12 | the great heat came just after all the guns stood | 420 s instead of 330 (easy 450, hard as before) | 3 of 3, 5:50-6:47 |
| diwani | 1 of 3 | 8:20-9:07 | lost 3:44 | the wounded Sultan was dead before a slow hand could call the men back; one letter brought 18 men | his guards cover him for a while (not on hard); 12 men; the texts say how to stop a rider and when to strike | 3 of 3, 9:18-9:26 |
| bayana | 2 of 3 | 5:16-7:05 | lost 4:43 | the opening did not say what to do. Still a close thing: won with 6 men left. The hill beside the fort has a foot as straight as a ruler | texts | 2 of 3, 5:01-5:45 |
| ahmednagar_murad | 2 of 3 | 4:55-5:21 | lost 2:15 | "More and more of them come. Go back!" every 10 seconds, but it is fair | none | - |
| gagron | 2 of 3 | 2:27-3:02 | lost 5:31 | the opening did not say what to do; the Sultan was struck down while the men were still leaving the ring | texts; for 25 seconds he cannot sink below 45% (not on hard) | 3 of 3, 1:47-2:10 |
| haldighati_amber | 2 of 3 | 3:13-5:50 | lost 4:10 | lost one second after the hint to beat the drums, which would have called the wounded back | the army breaks only after 25 seconds with too few men | 3 of 3, 4:41-4:46 |
| hinduvat | 2 of 3 | 3:52-5:10 | lost 6:24 | fresh riders came without warning | the goal shows the time that is left | 3 of 3, 3:44-4:08 |
| khanwa (in work) | 3 of 3 | 1:50-2:11 | lost 4:09 | much too short; the opening does not say what to do | none | - |
| tarain (in work) | 3 of 3 | 2:15-2:51 | lost 7:00 | much too short. It has no `know()`: 99% of the wide land is black. Mend: `know(g, () => 0)` in setup | none | - |
| dholpur | 3 of 3 | 2:35-2:44 | lost 3:47 | much too short; the opening did not say what to do | texts | 1 of 1, 2:32 |
| khatoli (in work) | 3 of 3 | 3:34-3:44 | lost 3:48 | short; "Keep the line together, and then charge" is all it says | none | - |
| ahmedabad_akbar | 3 of 3 | 3:56-4:11 | lost 2:25 | short; on the wide land the city wall ended in open country on the west | the wall goes all round | 1 of 1, 4:18 |
| gogunda_amber | 3 of 3 | 4:24-4:48 | lost 3:12 | short | one text without "your" | not played again |
| ranthambore (Hammir) | 3 of 3 | 4:38-4:45 | lost 4:21 | short | none | - |
| raichur (in work) | 3 of 3 | 4:24-5:45 | lost 3:10 | short | none | - |
| lastgate | 3 of 3 | 5:37 | lost 4:25 | "Your people are under attack" in the first seconds, before anything can be seen | two texts without "your" | 1 of 1, 5:37 |
| gudapura (in work) | 3 of 3 | 6:11-6:44 | lost 14:36 | nothing | none | - |
| mahoba (in work) | 3 of 3 | 8:44-9:36 | lost 20:33 | the wall stands only on the southern side; many texts with "your" | none | - |
| tarain2 | 3 of 3 | 8:11-8:19 | lost 7:46 | nothing | texts without "your" | 1 of 1, 8:18 |

## The mends
`tools/jobs/mends/<battle>.patch`, each against the base above. Each applies alone, and all of them in the order `_know`, then by name. With all of them: texts, quiet and campaign tests pass.
Checked by the fast player, one game each: diwani easy and hard, udayagiri hard, ranthambore_akbar hard and stone hard are still won. Easy and hard of the other mended battles were not played.
Some messages now differ from `docs/writing/*.json` (the texts test counts 299 loose lines, 296 before; no fault).

The whole wide land of all 23 battles was looked at in one picture each: villages, woods, roads and rivers go on into the new country, apart from what is said above.
