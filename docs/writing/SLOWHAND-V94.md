# Every battle with a slow hand, Medium (Version 94 in the making)

**A practice player is not a person.** The slow hand is a program: the good plan of each battle, but one order every 4 to 5 seconds, whatever is going on (`slowly` in `tools/tests/village_play.mjs`). It knows the battle from the start, which a newcomer does not; and it trains one man with one order, so its army comes back more slowly than that of somebody who clicks five times. Each battle was played once with seed 1; one game says little about luck.

**All 69 battles are village battles.** The night raids have villages now, too (`tools/tests/goon.mjs` looks at every one), there is no raid left that would be judged by won or lost alone. So the same measure holds for all: 40 to 60 minutes. A round cannot be won before about minute 46 to 48 (`LONG` and `LATE` in `js/missions/goon.js`).

How it was played: Medium, 1/30 second a step, "The army is ready" after 6 minutes, at most two hours of the game (four for nine battles in which the player who gives no order was still standing). "Not one order" waits until the battle begins by itself after 20 minutes.

**So far**: slow hand won 69, lost 0, not run 0. Not one order: lost 69, won 0, not finished 0, not run 0.
- Lost: none
- Won in less than 40 minutes: none
- Longer than 70 minutes: none. The longest is Khatoli with 65.9. (A second round with another seed stands at the end of this page.)
- No battle was lost, so no second or third try was needed. Easy, Hard and other seeds were not played.

**What made rounds long.** Two things. The practice player itself was at fault: when only a few soldiers were left it went on sending one man after the other to the towers of a camp, for up to 45 minutes, with 5000 food in store. Now it goes home below eight men and comes again with many, as its own description always said. All numbers here are from the mended player. And in some battles the guard of the main camp stays strong for 40 minutes after the first battle. There the enemy runs short of men sooner now (`war: { tire: seconds }`, last column; the usual figure is 2400). Panhala 1673 ("Sixty Men"), "The Eastern Gate" and Vellore have a few more figures of the war. Nothing else in them was changed. A figure counts only once the player has struck at a camp, so whoever only waits is not helped. After an hour and a half of war against somebody who never does, every attack is larger than the last, so that such a round ends as well.

Do it again: `node tools/tests/slowhand.mjs <file> <slow|idle> <seed> standard [battle ...]`, one line for each game, written at once. Started again it goes on where it stopped.

| | Battle | Slow hand, seed 1 | Minutes | First battle | Camps broken | Halls lost | Not one order | Number changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | King Porus: The Hydaspes | won | 50.8 | won at 17.2 | 10 of 10 | 0 | lost at 74.3 |  |
| 2 | Samrat Chandragupta Maurya: The Hot Dish | won | 54.4 | setback at 12.7 | 3 of 3 | 1 | lost at 69.3 |  |
| 3 | Samrat Chandragupta Maurya: From the Edge | won | 52.0 | won at 22.9 | 5 of 5 | 0 | lost at 54.6 |  |
| 4 | Samrat Chandragupta Maurya: Five Hundred Elephants | won | 49.3 | won at 20.4 | 7 of 7 | 0 | lost at 49.9 |  |
| 5 | Samrat Ashoka: Kalinga | won | 48.4 | won at 12.3 | 6 of 6 | 0 | lost at 60.3 |  |
| 6 | Samrat Samudragupta: Three Kings | won | 61.6 | won at 11.2 | 7 of 7 | 0 | lost at 108.9 |  |
| 7 | Samrat Samudragupta: The Kings of the Forest | won | 50.7 | won at 13.5 | 8 of 8 | 0 | lost at 57.0 |  |
| 8 | Samrat Samudragupta: Kanchi | won | 54.4 | won at 13.5 | 9 of 9 | 0 | lost at 76.6 |  |
| 9 | Pulakeshin II: The Uncle | won | 50.2 | won at 12.7 | 4 of 4 | 0 | lost at 82.0 | tire: 700 (before: won at 75.1) |
| 10 | Pulakeshin II: Puri of the Western Sea | won | 49.8 | setback at 17.0 | 7 of 7 | 0 | lost at 69.0 |  |
| 11 | Pulakeshin II: The Narmada | won | 60.8 | won at 13.4 | 3 of 3 | 0 | lost at 67.2 |  |
| 12 | Pulakeshin II: Vatapi | won | 56.8 | won at 14.1 | 3 of 3 | 0 | lost at 69.0 | tire: 700 (before: won at 81.1) |
| 13 | Rani Naiki Devi: Kasahrada | won | 61.3 | won at 14.4 | 5 of 5 | 0 | lost at 58.4 |  |
| 14 | Prithviraj Chauhan: The Cousin | won | 53.6 | won at 10.9 | 5 of 5 | 0 | lost at 110.4 | tire: 1100 (before: won at 71.2) |
| 15 | Prithviraj Chauhan: Mahoba | won | 51.7 | won at 13.0 | 3 of 3 | 0 | lost at 112.4 |  |
| 16 | Prithviraj Chauhan: First Tarain | won | 51.7 | won at 13.7 | 4 of 4 | 0 | lost at 65.8 |  |
| 17 | Prithviraj Chauhan: Second Tarain | won | 53.5 | won at 14.6 | 6 of 6 | 0 | lost at 152.7 | tire: 1100 (before: won at 69.3) |
| 18 | Hammir Dev Chauhan: The First Siege | won | 48.1 | won at 11.1 | 4 of 4 | 0 | lost at 50.9 |  |
| 19 | Hammir Dev Chauhan: The Guests | won | 52.1 | won at 14.4 | 3 of 3 | 0 | lost at 161.2 | tire: 1100 (before: won at 72.2) |
| 20 | Hammir Dev Chauhan: The Stone | won | 53.1 | won at 19.2 | 4 of 4 | 0 | lost at 151.6 |  |
| 21 | Hammir Dev Chauhan: The Last Gate | won | 49.3 | won at 12.0 | 4 of 4 | 0 | lost at 141.8 |  |
| 22 | Emperor Krishnadevaraya: The First Year | won | 57.1 | won at 15.8 | 3 of 3 | 0 | lost at 87.0 | tire: 700 (before: won at 75.5) |
| 23 | Emperor Krishnadevaraya: The Road Up the Rock | won | 60.9 | won at 17.0 | 5 of 5 | 0 | lost at 57.0 |  |
| 24 | Emperor Krishnadevaraya: The Eastern Gate | won | 55.1 | won at 13.7 | 3 of 3 | 0 | lost at 43.0 | tire: 700, camp: 0.17 (before: won at 80.4) |
| 25 | Emperor Krishnadevaraya: Raichur | won | 65.2 | won at 16.0 | 5 of 5 | 0 | lost at 38.8 | tire: 700 (before: won at 77.1) |
| 26 | Maharana Sanga: Khatoli | won | 65.9 | won at 15.7 | 5 of 5 | 0 | lost at 64.0 |  |
| 27 | Maharana Sanga: Dholpur | won | 53.3 | won at 15.1 | 3 of 3 | 0 | lost at 54.6 |  |
| 28 | Maharana Sanga: Gagron | won | 54.4 | won at 11.5 | 5 of 5 | 0 | lost at 77.4 |  |
| 29 | Maharana Sanga: Bayana | won | 53.0 | won at 14.4 | 5 of 5 | 0 | lost at 76.4 | tire: 1100 (before: won at 68.7) |
| 30 | Maharana Sanga: Khanwa | won | 54.2 | won at 15.2 | 3 of 3 | 0 | lost at 33.3 |  |
| 31 | Rani Durgavati: Sultan Baz Bahadur | won | 54.3 | won at 15.2 | 9 of 9 | 0 | lost at 127.2 | tire: 1100 (before: won at 74.2) |
| 32 | Rani Durgavati: Narrai | won | 52.7 | won at 10.6 | 10 of 10 | 0 | lost at 121.4 |  |
| 33 | Rani Durgavati: The Second Day | won | 49.4 | won at 14.2 | 6 of 6 | 0 | lost at 101.9 |  |
| 34 | Maharana Pratap: Chittor | won | 49.4 | won at 16.5 | 3 of 3 | 0 | lost at 52.2 |  |
| 35 | Maharana Pratap: Haldighati | won | 56.0 | won at 14.6 | 5 of 5 | 0 | lost at 66.8 |  |
| 36 | Maharana Pratap: Gogunda | won | 52.3 | won at 14.7 | 3 of 3 | 0 | lost at 68.6 | tire: 700 (before: won at 85.4) |
| 37 | Maharana Pratap: Mohi | won | 55.2 | won at 12.7 | 5 of 5 | 0 | lost at 64.1 |  |
| 38 | Maharana Pratap: Kumbhalgarh | won | 53.4 | won at 13.6 | 7 of 7 | 0 | lost at 52.1 | tire: 1100 (before: won at 69.3) |
| 39 | Maharana Pratap: Dewair | won | 51.6 | won at 14.9 | 5 of 5 | 0 | lost at 57.6 |  |
| 40 | Maharana Pratap: The Last Hunt | won | 63.0 | won at 15.7 | 5 of 5 | 0 | lost at 25.2 | tire: 700 (before: won at 82.4) |
| 41 | Chhatrapati Shivaji Maharaj: Purandar | won | 63.8 | won at 13.3 | 5 of 5 | 0 | lost at 62.9 | tire: 700 (before: won at 70.9) |
| 42 | Chhatrapati Shivaji Maharaj: Pratapgad | won | 54.7 | won at 13.1 | 5 of 5 | 0 | lost at 81.8 | tire: 700 (not measured again) |
| 43 | Chhatrapati Shivaji Maharaj: Kolhapur | won | 63.9 | won at 11.0 | 5 of 5 | 0 | lost at 111.6 |  |
| 44 | Chhatrapati Shivaji Maharaj: Out of Panhala | won | 50.0 | won at 17.1 | 3 of 3 | 0 | lost at 129.0 |  |
| 45 | Chhatrapati Shivaji Maharaj: The Pass | won | 60.3 | won at 17.3 | 3 of 3 | 0 | lost at 134.7 |  |
| 46 | Chhatrapati Shivaji Maharaj: Chakan | won | 49.3 | won at 14.2 | 4 of 4 | 0 | lost at 46.6 | tire: 700 (before: won at 80.9) |
| 47 | Chhatrapati Shivaji Maharaj: Umberkhind | won | 59.3 | won at 12.5 | 5 of 5 | 0 | lost at 71.5 |  |
| 48 | Chhatrapati Shivaji Maharaj: A Night in Pune | won | 52.2 | won at 12.5 | 4 of 4 | 0 | lost at 61.5 | tire: 700 (before: won at 73.7) |
| 49 | Chhatrapati Shivaji Maharaj: Purandar Again | won | 56.5 | won at 15.2 | 3 of 3 | 0 | lost at 52.6 | tire: 700 (before: won at 85.9) |
| 50 | Chhatrapati Shivaji Maharaj: Sinhagad | won | 57.0 | won at 15.2 | 5 of 5 | 0 | lost at 98.4 |  |
| 51 | Chhatrapati Shivaji Maharaj: The Road from Surat | won | 49.4 | won at 15.9 | 5 of 5 | 0 | lost at 43.3 | tire: 1100 (before: won at 68.6) |
| 52 | Chhatrapati Shivaji Maharaj: Salher | won | 49.1 | won at 14.8 | 5 of 5 | 0 | lost at 54.5 | tire: 700 (before: won at 81.5) |
| 53 | Chhatrapati Shivaji Maharaj: Sixty Men | won | 47.0 | setback at 18.2 | 4 of 4 | 0 | lost at 100.1 | men: 4, part: 0.11, more: 0.3, most: 18, camp: 0.17, gift: 1.7, tire: 700 (before: won at 91.0) |
| 54 | Chhatrapati Shivaji Maharaj: The Lake and the Seven | won | 50.3 | won at 17.9 | 5 of 5 | 0 | lost at 71.0 |  |
| 55 | Chhatrapati Shivaji Maharaj: Ponda | won | 61.5 | won at 14.1 | 5 of 5 | 0 | lost at 52.5 |  |
| 56 | Chhatrapati Shivaji Maharaj: Vellore | won | 53.4 | setback at 21.2 | 3 of 3 | 0 | lost at 107.9 | tire: 1100 (beside its older figures) (before: won at 69.6) |
| 57 | Chhatrapati Shivaji Maharaj: The Last Ride | won | 49.4 | won at 14.9 | 5 of 5 | 0 | lost at 89.1 |  |
| 58 | Peshwa Bajirao: Palkhed | won | 49.4 | won at 12.1 | 4 of 4 | 1 | lost at 33.4 |  |
| 59 | Peshwa Bajirao: The Ring Around the Ring | won | 60.8 | setback at 16.2 | 3 of 3 | 0 | lost at 58.4 |  |
| 60 | Peshwa Bajirao: Before Delhi | won | 64.7 | won at 13.9 | 3 of 3 | 0 | lost at 58.2 |  |
| 61 | Peshwa Bajirao: Bhopal | won | 53.6 | won at 11.1 | 3 of 3 | 0 | lost at 35.7 |  |
| 62 | Sultana Chand Bibi: The Gap in the Wall | won | 64.0 | won at 14.6 | 5 of 5 | 0 | lost at 66.8 |  |
| 63 | Sultana Chand Bibi: Sonpet | won | 51.7 | won at 13.7 | 8 of 8 | 0 | lost at 38.6 |  |
| 64 | Padshah Akbar: Panipat: The Vanguard | won | 41.6 | setback at 11.4 | 11 of 11 | 0 | lost at 33.4 |  |
| 65 | Padshah Akbar: Ranthambore: The Guns of Ran | won | 49.9 | won at 15.4 | 10 of 10 | 0 | lost at 41.0 |  |
| 66 | Padshah Akbar: The Ride to Gujarat | won | 48.1 | won at 14.3 | 11 of 11 | 0 | lost at 29.6 |  |
| 67 | Padshah Akbar: Haldighati: Kunwar Man Singh | won | 43.7 | won at 12.1 | 11 of 11 | 0 | lost at 38.4 |  |
| 68 | Padshah Akbar: Gogunda: The Hungry Winner | won | 48.1 | won at 14.0 | 10 of 10 | 0 | lost at 104.0 |  |
| 69 | Padshah Akbar: Ahmadnagar: Prince Murad | won | 48.7 | won at 14.5 | 11 of 11 | 0 | lost at 32.3 |  |

## A second round with another seed (29 December 2026)

The slow hand once more, Medium, seed 2, on the rules as they stood when the first table was finished. **68 of 69 won.** Half of them took less than 54 minutes; 62 took 40 to 70. Longer were Narmada (70.5), Khanwa (70.5), Gogunda (73.4), Dholpur (79.2), Panhala (83.6) and Purandar (84.0); with seed 1 they took 50 to 66. That is luck, so no number was changed for it.

**One battle had no end: The Last Ride.** All riders around the Maharaj had fallen before Patta, but sixty soldiers in the village still counted as his, so it was neither won nor lost. Mended: only soldiers beside him count, the game asks for soldiers to be sent, and after four minutes without ten men the ride is a setback and the war goes on (`js/missions/shivaji_last.js`, `tools/tests/alone.mjs`). Played again after that: the slow hand won with seeds 1, 2 and 3 (52.7, 52.4 and 48.5 minutes); without an order it is lost at 89.1.

**Seven battles whose later camps were moved** away from the old hall of the fort (see `../handover10/played.md`), played again with seed 1. All won by the slow hand, all lost without an order:

| Battle | Slow hand, minutes | Not one order: lost at |
|---|---|---|
| Kanchi | 50.9 | 88.2 |
| Mahoba | 48.8 | 107.5 |
| The Cousin | 49.4 | 98.1 |
| Bayana | 52.3 | 73.2 |
| Vellore | 52.2 | 105.5 |
| Bhopal | 54.0 | 42.8 |
| Before Delhi | 70.5 | 58.2 |

| Battle, seed 2 | Slow hand | Minutes | First battle |
|---|---|---|---|
| The Hydaspes (`hydaspes`) | won | 48.1 | won (-) at 17.2 |
| The Hot Dish (`hotdish`) | won | 53.0 | setback (men) at 11.9 |
| Five Hundred Elephants (`seleucus`) | won | 50.3 | won (won) at 19.7 |
| From the Edge (`pataliputra`) | won | 48.1 | won (won) at 22.5 |
| Kalinga (`kalinga`) | won | 58.8 | won (-) at 13.4 |
| Three Kings (`threekings`) | won | 55.1 | won (won) at 11.4 |
| The Kings of the Forest (`forestkings`) | won | 49.7 | won (won) at 13.3 |
| Kanchi (`kanchi`) | won | 47.7 | won (won) at 11.7 |
| The Uncle (`uncle`) | won | 48.5 | won (won) at 12.7 |
| Puri of the Western Sea (`puri`) | won | 48.0 | setback (sail) at 14.8 |
| Vatapi (`vatapi`) | won | 49.5 | won (night) at 15.6 |
| The Narmada (`narmada`) | won | 70.5 | won (turned) at 13.5 |
| The Cousin (`gudapura`) | won | 51.4 | won (-) at 15.7 |
| Kasahrada (`kasahrada`) | won | 59.3 | won (broken) at 14.4 |
| First Tarain (`tarain`) | won | 50.8 | won (-) at 13.7 |
| Mahoba (`mahoba`) | won | 58.0 | won (-) at 15.0 |
| Second Tarain (`tarain2`) | won | 58.3 | won (-) at 13.9 |
| The First Siege (`ranthambore`) | won | 47.6 | won (won) at 11.1 |
| The Guests (`hinduvat`) | won | 52.3 | won (won) at 14.5 |
| The Stone (`stone`) | won | 56.8 | won (won) at 14.6 |
| The Last Gate (`lastgate`) | won | 62.3 | won (won) at 12.1 |
| The First Year (`diwani`) | won | 51.7 | won (home) at 14.7 |
| The Eastern Gate (`kondavidu`) | won | 56.6 | won (prince) at 13.7 |
| The Road Up the Rock (`udayagiri`) | won | 66.9 | won (gate) at 18.1 |
| Raichur (`raichur`) | won | 56.0 | won (flag) at 15.3 |
| Khatoli (`khatoli`) | won | 60.5 | won (won) at 17.1 |
| Gagron (`gagron`) | won | 49.1 | won (won) at 12.2 |
| Dholpur (`dholpur`) | won | 79.2 | won (won) at 16.4 |
| Bayana (`bayana`) | won | 52.1 | won (won) at 14.5 |
| Khanwa (`khanwa`) | won | 70.5 | won (won) at 15.5 |
| Sultan Baz Bahadur (`bazbahadur`) | won | 58.2 | won (won) at 15.2 |
| Narrai (`narrai`) | won | 65.0 | won (won) at 10.4 |
| The Second Day (`narrai2`) | won | 50.9 | won (night) at 14.4 |
| Chittor (`chittor`) | won | 55.1 | won (-) at 16.5 |
| Haldighati (`haldighati`) | won | 66.6 | won (field) at 14.4 |
| Mohi (`mohi`) | won | 51.6 | won (-) at 12.5 |
| Gogunda (`gogunda`) | won | 73.4 | won (-) at 14.7 |
| Kumbhalgarh (`kumbhalgarh`) | won | 59.1 | won (-) at 13.4 |
| Dewair (`dewair`) | won | 65.0 | won (-) at 14.8 |
| The Last Hunt (`lasthunt`) | won | 50.0 | won (-) at 14.2 |
| Purandar (`purandar`) | won | 84.0 | won (burnt) at 13.3 |
| Pratapgad (`pratapgad`) | won | 48.0 | won (broken) at 13.0 |
| Kolhapur (`kolhapur`) | won | 52.3 | won (broken) at 11.3 |
| The Pass (`pavankhind`) | won | 53.6 | won (guns) at 17.3 |
| Out of Panhala (`panhala`) | won | 83.6 | won (out) at 16.9 |
| Chakan (`chakan`) | won | 48.2 | won (held) at 14.2 |
| Umberkhind (`umberkhind`) | won | 53.7 | won (terms) at 12.5 |
| A Night in Pune (`pune`) | won | 55.1 | won (home) at 12.1 |
| Purandar Again (`purandar1665`) | won | 58.4 | won (terms) at 15.2 |
| Sinhagad (`sinhagad`) | won | 54.1 | setback (dawn) at 26.2 |
| The Road from Surat (`dindori`) | won | 48.7 | won (-) at 15.1 |
| Salher (`salher`) | won | 50.7 | won (-) at 14.3 |
| Sixty Men (`panhala1673`) | won | 54.6 | setback (dawn) at 18.2 |
| The Lake and the Seven (`umrani`) | won | 52.2 | won (-) at 17.9 |
| Ponda (`ponda`) | won | 65.3 | won (-) at 14.0 |
| Vellore (`vellore`) | won | 59.3 | setback (long) at 21.2 |
| Palkhed (`palkhed`) | won | 66.2 | won (won) at 12.2 |
| The Ring Around the Ring (`jaitpur`) | won | 53.4 | won (won) at 10.6 |
| The Last Ride (`lastride`) | no end, see below | 120.0 | - |
| Before Delhi (`delhi`) | won | 55.5 | won (won) at 13.1 |
| Bhopal (`bhopal`) | won | 52.3 | won (won) at 10.2 |
| The Gap in the Wall (`ahmednagar`) | won | 51.9 | won (won) at 14.2 |
| Sonpet (`sonpet`) | won | 49.6 | won (won) at 13.6 |
| Panipat: The Vanguard (`panipat_vanguard`) | won | 41.4 | won (arrow) at 10.9 |
| Ranthambore: The Guns of Ran (`ranthambore_akbar`) | won | 49.3 | won (peace) at 15.8 |
| The Ride to Gujarat (`ahmedabad_akbar`) | won | 48.3 | won (field) at 14.7 |
| Haldighati: Kunwar Man Singh (`haldighati_amber`) | won | 46.7 | won (field) at 12.0 |
| Gogunda: The Hungry Winner (`gogunda_amber`) | won | 62.7 | won (out) at 14.0 |
| Ahmadnagar: Prince Murad (`ahmednagar_murad`) | won | 45.3 | won (peace) at 12.2 |
