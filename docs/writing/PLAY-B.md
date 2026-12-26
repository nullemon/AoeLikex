# Share B, played by the slow hand

Base: main + `04_mend4_2.patch` + the seven wide patches. Standard. Real mouse events on the real page, one click in 1.5 seconds of battle time (`tools/tests/slow_hand.cjs`).
Three tries with one plan, one try doing nothing. The hand carries out the plan of our practice players, so it knows what to do; whether the screen says it was judged from the texts and pictures of the first two minutes.
"After" is played with the mend. "In work" = given to another session: reported here, not changed. A line marked *open* is not finished.

## For all battles
- **Black wedge.** Steep ground inside the old field stays unknown while all the new country is known: a hard black patch in the picture and on the small map. Mended for every battle that uses `know()`: `mends/_know.patch`. Tarain has its own rule and still has dark ground near the army (*open*).
- **Too short.** Most battles last 2 to 6 minutes; the goal is 8 to 25. Not changed here, because the village starts are in work.
- **A fault on the page, `js/input.js` line 263 (in work, not changed):** a fighting order at an enemy far away, with a unit chosen that cannot walk (stone thrower), stops with "Cannot set properties of null (setting 'then')", and nobody attacks. Seen twice in The Stone. Mend: `for (const u of far) if (u.order) u.order.then = ...`.
- The job says the left button gives orders too. On this base only the right button does.

## Battle by battle, worst first
| battle | won before | time | doing nothing | what was wrong | mend | after |
|---|---|---|---|---|---|---|
| udayagiri | 0 of 3 | 7:26-8:08 | lost 3:45 | the stonecutters have a button, their shields have not; after each rock the shields must be led on by hand, and too late | a button "Shields to rock N" | *open* |
| kondavidu (in work) | 0 of 3 | 5:51-8:50 | lost 3:30 | lost in three ways: the gate, too few men, the camp | none | - |
| stone | 0 of 3 | 9:26-9:31 | lost 6:50 | Nusrat Khan stood at the turning point for 2 seconds; a stone flies for 3 | he stops for 6 seconds, and the text says where and which thrower reaches it | 3 of 3, 3:27-4:04 |
| panipat_vanguard | 0 of 3 with the practice plan, 3 of 3 with a simple one | 4:27-4:31 | lost 3:48 | "Do not stand before them!" did not say what to do instead | the text says it | *open* |
| diwani | 1 of 3 | 8:20-9:07 | lost 3:44 | the wounded Sultan was dead before a slow hand could call the men back; one letter brought 18 men | his guards cover him for a while; 12 men; clearer texts | *open* |
| ranthambore_akbar | 1 of 3 | 5:30-5:32 | lost 4:12 | the great heat came just after all the guns stood | 420 s instead of 330 (easy 450, hard as before) | 2 of 2, third *open* |
| haldighati_amber | 2 of 3 | 3:13-5:50 | lost 4:10 | lost one second after the hint to beat the drums | 20 seconds to beat them | *open* |
| hinduvat | 2 of 3 | 3:52-5:10 | lost 6:24 | fresh riders came without warning | a clock in the goal | *open* |
| ahmednagar_murad | 2 of 3 | 4:55-5:21 | lost 2:15 | "Go back!" every 10 seconds | none | - |
| gagron | 2 of 3 | 2:27-3:02 | lost | the opening did not say what to do | texts | *open* |
| bayana | 2 of 3 | 5:16-7:05 | lost | the opening did not say what to do | texts | *open* |
| dholpur | 3 of 3 | 2:35-2:44 | lost | the opening did not say what to do; much too short | texts | *open* |
| khanwa (in work) | 3 of 3 | 1:50-2:11 | lost | much too short; the opening does not say what to do | none | - |
| khatoli (in work) | 3 of 3 | 3:34-3:44 | lost | short; "Keep the line together, and then charge" is all it says | none | - |
| ahmedabad_akbar | 3 of 3 | 3:56-4:11 | lost 2:25 | short | none | - |
| gogunda_amber | 3 of 3 | 4:24-4:48 | lost 3:12 | short | one text | - |
| ranthambore (Hammir) | 3 of 3 | 4:38-4:45 | lost 4:21 | short | none | - |
| lastgate | 3 of 3 | 5:37 | lost 4:25 | "Your people are under attack" in the first seconds, without reason | two texts | - |
| gudapura (in work) | 3 of 3 | 6:11-6:44 | lost | nothing | none | - |
| tarain2 | 3 of 3 | 8:11-8:19 | lost 7:46 | nothing | texts without "your" | - |
| mahoba (in work) | 3 of 3 | 8:44-9:36 | lost | dark ground (see above); texts with "your" | none | - |
| raichur (in work), tarain (in work) | *open* | | | | | |

No other fault on the page. The whole wide land of each battle is still to be looked at (*open*).
