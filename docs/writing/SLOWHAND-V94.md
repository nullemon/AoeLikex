# Every battle with a slow hand, Medium (Version 94 in the making)

**A practice player is not a person.** The slow hand is a program: the good plan of each battle, but one order every 4 to 5 seconds, whatever is going on (`slowly` in `tools/tests/village_play.mjs`). It knows the battle from the start, which a newcomer does not; and it trains one man with one order, so its army comes back more slowly than that of somebody who clicks five times. Each battle was played once with seed 1; one game says little about luck.

**All 69 battles are village battles.** The night raids have villages now, too (`tools/tests/goon.mjs` looks at every one), there is no raid left that would be judged by won or lost alone. So the same measure holds for all: 40 to 60 minutes. A round cannot be won before about minute 46 to 48 (`LONG` and `LATE` in `js/missions/goon.js`).

How it was played: Medium, 1/30 second a step, "The army is ready" after 6 minutes, at most two hours of the game. "Not one order" waits until the battle begins by itself after 20 minutes.

**So far**: slow hand won 35, lost 0, not run 34. Not one order: lost 4, won 0, not finished 0, not run 65.
- Lost: none
- Won in less than 40 minutes: none
- Longer than 70 minutes: Kasahrada (81.1), The Cousin (77.7), Second Tarain (81.4), The First Year (82.4), The Eastern Gate (80.7), Raichur (83.5), Khanwa (70.4), Sultan Baz Bahadur (72.0)

**What makes a round long.** The slow hand loses its army at a camp, and its new men walk to the camp one by one. The enemy began to run short of men only 40 minutes after the first battle. In the battles with a number in the last column he does so sooner (`war: { tire: seconds }`; the usual figure is 2400). Nothing else in them was changed.

Do it again: `node tools/tests/slowhand.mjs <file> <slow|idle> <seed> standard [battle ...]`, one line for each game, written at once. Started again it goes on where it stopped.

| | Battle | Slow hand, seed 1 | Minutes | First battle | Camps broken | Halls lost | Not one order | Number changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | King Porus: The Hydaspes | won | 52.9 | won at 17.2 | 7 of 7 | 0 | not run |  |
| 2 | Samrat Chandragupta Maurya: The Hot Dish | won | 48.7 | setback at 12.7 | 3 of 3 | 1 | not run |  |
| 3 | Samrat Chandragupta Maurya: From the Edge | won | 54.0 | won at 22.9 | 5 of 5 | 0 | not run |  |
| 4 | Samrat Chandragupta Maurya: Five Hundred Elephants | won | 53.1 | won at 20.4 | 8 of 8 | 0 | not run |  |
| 5 | Samrat Ashoka: Kalinga | won | 62.5 | won at 12.3 | 7 of 7 | 0 | not run |  |
| 6 | Samrat Samudragupta: Three Kings | won | 58.9 | won at 11.2 | 7 of 7 | 0 | not run |  |
| 7 | Samrat Samudragupta: The Kings of the Forest | won | 48.3 | won at 13.5 | 7 of 7 | 0 | not run |  |
| 8 | Samrat Samudragupta: Kanchi | won | 50.7 | won at 13.5 | 8 of 8 | 0 | not run |  |
| 9 | Pulakeshin II: The Uncle | won | 55.0 | won at 12.7 | 3 of 3 | 0 | not run | tire: 1300 (before: won at 70.0) |
| 10 | Pulakeshin II: Puri of the Western Sea | won | 48.6 | setback at 17.0 | 7 of 7 | 1 | not run |  |
| 11 | Pulakeshin II: The Narmada | won | 65.7 | won at 13.4 | 3 of 3 | 0 | not run | tire: 1300 (before: won at 76.5) |
| 12 | Pulakeshin II: Vatapi | won | 68.7 | won at 14.1 | 3 of 3 | 0 | not run | tire: 1300 (before: won at 87.1) |
| 13 | Rani Naiki Devi: Kasahrada | won | 81.1 | won at 14.4 | 5 of 5 | 0 | not run | tire: 1300 (before: won at 71.1) |
| 14 | Prithviraj Chauhan: The Cousin | won | 77.7 | won at 10.9 | 5 of 5 | 0 | not run | tire: 1300 (before: won at 77.8) |
| 15 | Prithviraj Chauhan: Mahoba | won | 53.7 | won at 13.0 | 3 of 3 | 1 | not run |  |
| 16 | Prithviraj Chauhan: First Tarain | won | 66.3 | won at 13.7 | 5 of 5 | 0 | not run |  |
| 17 | Prithviraj Chauhan: Second Tarain | won | 81.4 | won at 14.6 | 5 of 5 | 0 | not run | tire: 900 (before: won at 88.1) |
| 18 | Hammir Dev Chauhan: The First Siege | won | 53.4 | won at 11.3 | 3 of 3 | 0 | lost at 50.9 |  |
| 19 | Hammir Dev Chauhan: The Guests | won | 61.9 | won at 14.4 | 3 of 3 | 0 | not run |  |
| 20 | Hammir Dev Chauhan: The Stone | won | 54.5 | won at 19.2 | 3 of 3 | 0 | not run |  |
| 21 | Hammir Dev Chauhan: The Last Gate | won | 61.8 | won at 12.4 | 5 of 5 | 0 | not run |  |
| 22 | Emperor Krishnadevaraya: The First Year | won | 82.4 | won at 15.8 | 3 of 3 | 0 | not run | tire: 900 (before: won at 82.0) |
| 23 | Emperor Krishnadevaraya: The Road Up the Rock | won | 65.7 | won at 17.0 | 5 of 5 | 0 | not run |  |
| 24 | Emperor Krishnadevaraya: The Eastern Gate | won | 80.7 | won at 13.7 | 3 of 3 | 0 | not run | tire: 900 (before: won at 80.5) |
| 25 | Emperor Krishnadevaraya: Raichur | won | 83.5 | won at 16.0 | 5 of 5 | 0 | not run | tire: 900 (before: won at 82.7) |
| 26 | Maharana Sanga: Khatoli | won | 58.6 | won at 15.7 | 5 of 5 | 0 | not run | tire: 1300 (before: won at 75.6) |
| 27 | Maharana Sanga: Dholpur | won | 57.1 | won at 15.1 | 3 of 3 | 0 | not run |  |
| 28 | Maharana Sanga: Gagron | won | 57.2 | won at 11.5 | 5 of 5 | 0 | not run |  |
| 29 | Maharana Sanga: Bayana | won | 61.7 | won at 14.4 | 3 of 3 | 0 | not run |  |
| 30 | Maharana Sanga: Khanwa | won | 70.4 | won at 15.2 | 3 of 3 | 0 | not run |  |
| 31 | Rani Durgavati: Sultan Baz Bahadur | won | 72.0 | won at 15.2 | 9 of 9 | 0 | not run |  |
| 32 | Rani Durgavati: Narrai | won | 50.3 | won at 10.6 | 9 of 9 | 0 | not run |  |
| 33 | Rani Durgavati: The Second Day | won | 64.2 | won at 14.2 | 7 of 7 | 0 | not run |  |
| 34 | Maharana Pratap: Chittor | won | 66.4 | won at 16.5 | 5 of 5 | 0 | lost at 52.2 |  |
| 35 | Maharana Pratap: Haldighati | won | 51.6 | won at 14.6 | 6 of 6 | 0 | lost at 66.8 |  |
| 36 | Maharana Pratap: Gogunda | not run | - | - | - | - | not run |  |
| 37 | Maharana Pratap: Mohi | not run | - | - | - | - | not run |  |
| 38 | Maharana Pratap: Kumbhalgarh | not run | - | - | - | - | not run |  |
| 39 | Maharana Pratap: Dewair | not run | - | - | - | - | not run |  |
| 40 | Maharana Pratap: The Last Hunt | not run | - | - | - | - | not run |  |
| 41 | Chhatrapati Shivaji Maharaj: Purandar | not run | - | - | - | - | not run |  |
| 42 | Chhatrapati Shivaji Maharaj: Pratapgad | not run | - | - | - | - | not run |  |
| 43 | Chhatrapati Shivaji Maharaj: Kolhapur | not run | - | - | - | - | not run |  |
| 44 | Chhatrapati Shivaji Maharaj: Out of Panhala | not run | - | - | - | - | not run |  |
| 45 | Chhatrapati Shivaji Maharaj: The Pass | not run | - | - | - | - | not run |  |
| 46 | Chhatrapati Shivaji Maharaj: Chakan | not run | - | - | - | - | not run |  |
| 47 | Chhatrapati Shivaji Maharaj: Umberkhind | not run | - | - | - | - | not run |  |
| 48 | Chhatrapati Shivaji Maharaj: A Night in Pune | not run | - | - | - | - | not run |  |
| 49 | Chhatrapati Shivaji Maharaj: Purandar Again | not run | - | - | - | - | not run |  |
| 50 | Chhatrapati Shivaji Maharaj: Sinhagad | not run | - | - | - | - | not run |  |
| 51 | Chhatrapati Shivaji Maharaj: The Road from Surat | not run | - | - | - | - | not run |  |
| 52 | Chhatrapati Shivaji Maharaj: Salher | not run | - | - | - | - | not run |  |
| 53 | Chhatrapati Shivaji Maharaj: Sixty Men | not run | - | - | - | - | not run |  |
| 54 | Chhatrapati Shivaji Maharaj: The Lake and the Seven | not run | - | - | - | - | not run |  |
| 55 | Chhatrapati Shivaji Maharaj: Ponda | not run | - | - | - | - | not run |  |
| 56 | Chhatrapati Shivaji Maharaj: Vellore | not run | - | - | - | - | not run |  |
| 57 | Chhatrapati Shivaji Maharaj: The Last Ride | not run | - | - | - | - | not run |  |
| 58 | Peshwa Bajirao: Palkhed | not run | - | - | - | - | lost at 33.4 |  |
| 59 | Peshwa Bajirao: The Ring Around the Ring | not run | - | - | - | - | not run |  |
| 60 | Peshwa Bajirao: Before Delhi | not run | - | - | - | - | not run |  |
| 61 | Peshwa Bajirao: Bhopal | not run | - | - | - | - | not run |  |
| 62 | Sultana Chand Bibi: The Gap in the Wall | not run | - | - | - | - | not run |  |
| 63 | Sultana Chand Bibi: Sonpet | not run | - | - | - | - | not run |  |
| 64 | Padshah Akbar: Panipat: The Vanguard | not run | - | - | - | - | not run |  |
| 65 | Padshah Akbar: Ranthambore: The Guns of Ran | not run | - | - | - | - | not run |  |
| 66 | Padshah Akbar: The Ride to Gujarat | not run | - | - | - | - | not run |  |
| 67 | Padshah Akbar: Haldighati: Raja Man Singh | not run | - | - | - | - | not run |  |
| 68 | Padshah Akbar: Gogunda: The Hungry Winner | not run | - | - | - | - | not run |  |
| 69 | Padshah Akbar: Ahmadnagar: Prince Murad | not run | - | - | - | - | not run |  |
