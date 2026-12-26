# Share A, played by the slow mouse hand: Chhatrapati Shivaji Maharaj (17) and Maharana Pratap (7)

26 December 2026. Base: `claude/wizardly-curie-rkbddg` with `04_mend4_2.patch` and the seven wide patches. Standard, window 1440 x 810.
Mends: `tools/jobs/mends/`, one patch for each battle. **Put `00_small_map.patch` in first**, then the others in any order: together they were checked on the base.

**How it was played.** `tools/tests/hand/slow.cjs` clicks on the real page with the real mouse, one click in 1.5 seconds of the battle. Each order costs two to four clicks: look, choose, order. The clock of the battle stands still between two clicks, so a slow machine changes nothing.
**What this does not show.** The hand knows the plan (it asks the practice player what to do, and that one sees through the fog). It shows whether a slow person CAN do it with the mouse, not whether a newcomer finds the plan. A newcomer who reads and thinks will also need longer than the times below. Clarity was judged by reading the first two minutes of messages and looking at the pictures, not by watching a person.
"Fast copy" is `slow_sim.mjs`: the same hand without the page, for many seeds. It only helped to find numbers.

## Worst first

| Battle | Slow mouse: tries, result, time | What was wrong or unclear | What was mended |
|---|---|---|---|
| **Out of Panhala** | before: could not be won. After: 2 of 2, 3:30 and 3:09 | **No person could win it.** A palanquin could be chosen, but took no order: `js/input.js` leaves out whoever is unarmed and marked as fled, and both palanquins are. The practice player does not use the mouse and never saw it. | The palanquin obeys; the Army button leaves it where it is. The false trail holds longer, and the Maharaj is caught only after 6 seconds alone among them (was 3). |
| **Salher** (report only) | 0 of 1, 15:00, no food left; fast copy 0 of 5, beaten at 4 to 7 minutes | Far too hard for a slow hand. Both armies must arrive together, and the slow hand does not manage it. | Nothing: in work elsewhere. |
| **Dewair** (report only) | 1 of 1, 6:33 | With no order at all the battle never ends (3 of 3 seeds still open after 30 minutes). | Nothing: in work elsewhere. |
| **Chittor** (report only) | 1 of 1, 10:20 | **Doing nothing wins** on 1 of 3 seeds. | Nothing: in work elsewhere. |
| **Gogunda** | 1 of 1 before with heavy losses, fast copy 2 of 5. After: 3 of 3, 8:32 each time | An order from one crossing to the next led along the town wall, straight past the garrison, without a warning. Most men were lost there. | On such an order the men go round the town by the hidden path, and a message says so. Numbers unchanged. |
| **The Last Ride** | before 0 of 1. After: 2 of 2, 8:43 and 11:19 | Dead end: everybody stood six steps from the gate of Patta, the gate counted only five, and nothing happened any more. One guard alone never finished packing a load. | Both. Eight riders more, Sidhoji holds longer, the ring closes later (not on Hard). |
| **Sinhagad** | 2 of 2 after, 3:07 and 2:57 | The battle ended one second after "They turn round", with 38 men standing and no word why. "The last 21 give up" could not come true. **Still too short.** The rope still has no picture. | A message, then seven seconds, when nobody is left on the rock. The line in the panel is true now. The guards look longer before they cry out. |
| **Kolhapur** | before 1 of 1 with 62 lost, fast copy 1 of 5. After: 2 of 2, 4:44 and 4:55 | Riders at rest charged the centre of their own accord, although the panel says to keep away from it, and were worn down there. | Without an order they keep clear of the centre, and after a wing falls back they turn away by themselves. |
| **Pratapgad** | before 0 of 4. After: 2 of 2, 4:25 and 4:24 | 48 seconds of surprise are about ten orders of a slow hand. Then the rest of the camp overran everybody by 1:30. | 80 seconds of surprise; the reserve from Wai comes later. On Standard it was stronger than on Hard; now it is not. |
| **A Night in Pune** | before 0 of 2 (one more game was spoilt by my script). After: 2 of 3, 5:09 and 4:27 (lost 3:58 with too few men left) | Half a minute from breaking in to Shaista Khan's escape. Nobody said that all three bands should be there first. | More time, a message to wait for all three bands, late bands count too, 10 men must come home (was 13). |
| **Sixty Men** | before 0 of 1. After: 3 of 3, 5:50 to 6:07 | Five seconds in the light of a guard and the whole surprise was gone, while the slow hand was still leading the men one by one. | On Standard a guard looks for 10 seconds before he cries out (was 3.5), only the nearest houses wake, and later, and without their commander they count us later (not on Hard). |
| **The Lake and the Seven** | before 0 of 1. After: 2 of 3, 9:54 and 10:04 (lost at 9:35) | The second part broke the army although the first was won. | Fewer enemies, more time between the last bodies. Hambirrao Mohite's call gives more courage and silence costs more, so the plan without the call still loses. |
| **The Road from Surat** | before 1 of 4. After: 2 of 3, 9:32 and 8:13 (lost at 8:12) | New bands came faster than a slow hand can turn round. | Smaller bands, a little later; five seconds alone with a load instead of three. |
| **Ponda** | before 0 of 1. After: 2 of 3, 8:56 and 8:25 (lost at 8:10) | Too few men left before the wall was taken. | Smaller garrison, the trees on the road hold longer, but Bahlol Khan starts sooner, so that ladders alone still lose. |
| **The Last Hunt** | 1 of 2, 7:23 | The first loss came from my script, which could not click the tent behind the riders. **A person can have the same trouble:** the roof must be clicked. | - |
| **Purandar** | 1 of 1, 3:50 | Too short. | - |
| **Umberkhind** | 1 of 1, 4:22 | Too short. | - |
| **The Pass** | 1 of 1, 5:06 | The clock of the battle is five minutes: too short. | - |
| **Haldighati** | 1 of 1, 6:37 | A little short. | - |
| **Mohi** | 1 of 1, 6:24 | A little short. | - |
| **Chakan** | 1 of 1, 8:00 | - | - |
| **Purandar Again** | 1 of 1, 9:00 | - | - |
| **Kumbhalgarh** | 1 of 1, 9:19 | - | - |
| **Vellore** | 1 of 1, 10:02 | - | - |

## The land

- **A dark box on the small map**, in about 16 of the 24 battles: the new country was known from the start, but hills nobody can climb were left dark, so the straight edges of the old field showed. Mended in one place for all legends (`00_small_map.patch`: `know()` in `js/missions/pratap_land.js`). Land that a battle keeps dark on purpose now stays dark beyond the old field too. The small maps of nine battles were looked at again.
- Otherwise the country looks right all round. 24 whole-land pictures, and pictures at the start and after two minutes of every battle, were looked at: no hard edges, no holes.

## Page and checks

- No page error and no missing picture in any mouse game.
- With nobody giving an order, before the mends, three seeds each: 68 of 72 games were lost, Dewair never ended (3), and Chittor was won once.
- After the mends: the project's checks campaign, people, quiet, siege and texts are well. In the mended battles all 30 bad plans (one seed each) lose on Standard.
- Hard is all but untouched: a few seconds more at Pratapgad, Pune, Sixty Men and Out of Panhala, and the faults mended. The practice player loses Ponda ("both") and one of two seeds of Sixty Men and of The Last Ride on Hard, exactly as it did before the mends.

## Open: too short

The goal is 8 to 25 minutes. Won by the slow hand in less: Sinhagad 3, Panhala 3:30, Purandar 3:50, Umberkhind 4:22, Pratapgad 4:25, Kolhapur 4:45, Pune 5, The Pass 5, Mohi and Haldighati 6:30, Sixty Men 6, The Last Hunt 7:23, Dewair 6:33.
A person will take longer, but Sinhagad, Panhala, Purandar and Umberkhind will hardly reach eight minutes. Longer clocks alone would only add waiting; they need one more stage each. That is more than a small mend, so it was left for a decision.
