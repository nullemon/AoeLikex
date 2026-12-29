# Every sentence that speaks of losing (Version 94, part 10, point 1)

## The rule, as the code has it

`js/missions/goon.js` (`carried`, `fallen`, `nobody`, `goOn`, `only`), `js/missions/village.js` (`settle`, `final`), `js/missions/kit.js` (`signs`, `mortal`).

- **Battle with a village.** A leader who is badly wounded is carried home, lies there for 60, 75 or 100 seconds (Easy, Medium, Hard) and comes out again. The battle is lost only when the Royal Hall has fallen **and** a leader is down, or when hall, people and leaders are all gone. Where the army begins with a tent, the tent counts as the hall until a Royal Hall has stood in the war for the camps.
- Every other reason (few men, a clock, a place that is lost) ends only the plan of that battle. The fight goes on for the camps.
- **Two battles have one final end of their own:** Panhala (the palanquin of Shivaji Maharaj is taken) and Sinhagad (both brothers are badly wounded).
- **Raid without a village** (`only`): lost when the leader is badly wounded or nobody is left. **None of the 69 battles is a raid any more**: each one has a village. The rule stays for the lesson and for saved games of old versions, and its words stay too.
- **Open match:** lost when no building and nobody is left, or when the other side finishes a wonder. There is no leader.

The table is made by `node tools/tests/losing.mjs table`, which begins each battle and asks it.

| Battle | Kind | Leaders who count | Its own final end | Lost when |
|---|---|---|---|---|
| The Hydaspes (`hydaspes`) | village | King Porus | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| The Hot Dish (`hotdish`) | village | Chandragupta Maurya | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| From the Edge (`pataliputra`) | village | Chandragupta Maurya | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Five Hundred Elephants (`seleucus`) | village | Samrat Chandragupta Maurya | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Kalinga (`kalinga`) | village | Samrat Ashoka | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Three Kings (`threekings`) | village | Samrat Samudragupta | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| The Kings of the Forest (`forestkings`) | village | Samrat Samudragupta | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| Kanchi (`kanchi`) | village | Samrat Samudragupta | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| The Uncle (`uncle`) | village | Pulakeshin II | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Puri of the Western Sea (`puri`) | village | Pulakeshin II | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| The Narmada (`narmada`) | village | Pulakeshin II | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Vatapi (`vatapi`) | village | Pulakeshin II | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Kasahrada (`kasahrada`) | village | Rani Naiki Devi | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| The Cousin (`gudapura`) | village | Prithviraj Chauhan | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Mahoba (`mahoba`) | village | Prithviraj Chauhan | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| First Tarain (`tarain`) | village | Prithviraj Chauhan | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Second Tarain (`tarain2`) | village | Prithviraj Chauhan | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| The First Siege (`ranthambore`) | village | Hammir Dev Chauhan | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| The Guests (`hinduvat`) | village | Muhammad Shah and Prince Virama | - | Royal Hall fallen and one of the two badly wounded, or nobody left |
| The Stone (`stone`) | village | Hammir Dev Chauhan | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| The Last Gate (`lastgate`) | village | Hammir Dev Chauhan | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| The First Year (`diwani`) | village | Emperor Krishnadevaraya | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| The Road Up the Rock (`udayagiri`) | village | Emperor Krishnadevaraya | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| The Eastern Gate (`kondavidu`) | village | Emperor Krishnadevaraya | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| Raichur (`raichur`) | village | Emperor Krishnadevaraya | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| Khatoli (`khatoli`) | village | Maharana Sanga | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Dholpur (`dholpur`) | village | Maharana Sanga | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Gagron (`gagron`) | village | Maharana Sanga | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Bayana (`bayana`) | village | Maharana Sanga | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Khanwa (`khanwa`) | village | Maharana Sanga | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Sultan Baz Bahadur (`bazbahadur`) | village | Rani Durgavati | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Narrai (`narrai`) | village | Rani Durgavati | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| The Second Day (`narrai2`) | village | Rani Durgavati | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Chittor (`chittor`) | village | - | - | Royal Hall fallen and nobody left |
| Haldighati (`haldighati`) | village | Maharana Pratap | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Gogunda (`gogunda`) | village | Maharana Pratap | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Mohi (`mohi`) | village | Maharana Pratap | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Kumbhalgarh (`kumbhalgarh`) | village | Maharana Pratap | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Dewair (`dewair`) | village | Maharana Pratap and Prince Amar Singh | - | Royal Hall fallen and one of the two badly wounded, or nobody left |
| The Last Hunt (`lasthunt`) | village | Maharana Pratap | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Purandar (`purandar`) | village | Shivaji Maharaj | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Pratapgad (`pratapgad`) | village | Shivaji Maharaj | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Kolhapur (`kolhapur`) | village | Shivaji Maharaj | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Out of Panhala (`panhala`) | village | - | the palanquin of Shivaji Maharaj is taken on the night of the escape | Royal Hall fallen and nobody left |
| The Pass (`pavankhind`) | village | Bajiprabhu Deshpande | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Chakan (`chakan`) | village | Firangoji Narsala | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Umberkhind (`umberkhind`) | village | Shivaji Maharaj | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| A Night in Pune (`pune`) | village | Shivaji Maharaj | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Purandar Again (`purandar1665`) | village | - | - | Royal Hall fallen and nobody left |
| Sinhagad (`sinhagad`) | village | - | both brothers are badly wounded in the night of the climb | Royal Hall fallen and nobody left |
| The Road from Surat (`dindori`) | village | Shivaji Maharaj | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Salher (`salher`) | village | Prataprao Gujar and Moropant Pingle | - | Royal Hall fallen and one of the two badly wounded, or nobody left |
| Sixty Men (`panhala1673`) | village | Kondaji Farzand | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| The Lake and the Seven (`umrani`) | village | Prataprao Gujar | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Ponda (`ponda`) | village | Chhatrapati Shivaji Maharaj | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Vellore (`vellore`) | village | Narahari Rudra | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| The Last Ride (`lastride`) | village | Chhatrapati Shivaji Maharaj | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Palkhed (`palkhed`) | village | Peshwa Bajirao | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| The Ring Around the Ring (`jaitpur`) | village | Peshwa Bajirao | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| Before Delhi (`delhi`) | village | Peshwa Bajirao | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| Bhopal (`bhopal`) | village | Peshwa Bajirao | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| The Gap in the Wall (`ahmednagar`) | village | Sultana Chand Bibi | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Sonpet (`sonpet`) | village | Suhail Khan | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| Panipat: The Vanguard (`panipat_vanguard`) | village | Ali Quli Khan | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| Ranthambore: The Guns of Ran (`ranthambore_akbar`) | village | Padshah Akbar | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| The Ride to Gujarat (`ahmedabad_akbar`) | village | Padshah Akbar | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| Haldighati: Kunwar Man Singh (`haldighati_amber`) | village | Kunwar Man Singh | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |
| Gogunda: The Hungry Winner (`gogunda_amber`) | village | Kunwar Man Singh | - | Royal Hall fallen and the leader badly wounded, or nobody left |
| Ahmadnagar: Prince Murad (`ahmednagar_murad`) | village | Prince Murad | - | camp or Royal Hall fallen and the leader badly wounded, or nobody left |

## Old and new

### Descriptions of the leaders (`js/data.js`)

These stood in the panel whenever a leader was chosen, and were the main fault.

| Who | Text | Old | New |
|---|---|---|---|
| King Porus | short | If he is carried from the field, the battle is lost. | Wounded, he gets well at home. |
| King Porus | long | If he is carried from the field, the battle is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Samrat Ashoka | short | If he is carried from the field, the war is lost. | Wounded, he gets well at home. |
| Samrat Ashoka | long | If he is carried from the field, the war is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Prithviraj Chauhan | short | He must live to win. | Keep him out of danger. |
| Prithviraj Chauhan | long | If he is carried from the field, the battle is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Samrat Samudragupta | short | Keep him alive. | Keep him out of danger. |
| Samrat Samudragupta | long | If he is carried from the field, all is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Chandragupta Maurya | short | Keep him alive. | Keep him out of danger. |
| Chandragupta Maurya | long | If he is carried from the field, all is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Emperor Krishnadevaraya | short | Keep him alive. | Keep him out of danger. |
| Emperor Krishnadevaraya | long | If he is carried from the field, all is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Emperor Krishnadevaraya | short | Keep him alive. | Keep him out of danger. |
| Emperor Krishnadevaraya | long | If he is carried from the field, all is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Pulakeshin II | short | He must live to win. | Keep him out of danger. |
| Pulakeshin II | long | If he is carried from the field, all is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Rani Naiki Devi and the child king | long | If she must flee, all is lost. | Badly wounded, she gets well at home while the Royal Hall stands. |
| Peshwa Bajirao | short | If he must flee, all is lost. | Wounded, he gets well at home. |
| Peshwa Bajirao | long | If he must leave the field, all is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Rani Durgavati | short | If she leaves, all is lost. | Wounded, she gets well at home. |
| Rani Durgavati | long | If she must leave the field, all is lost. | Badly wounded, she gets well at home while the Royal Hall stands. |
| Maharana Pratap | short | He must live to win. | Keep him out of danger. |
| Maharana Pratap | long | If he is carried from the field, all is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Prince Amar Singh | short | Keep him alive. | Keep him out of danger. |
| Prince Amar Singh | long | If he is carried from the field, the battle is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Shivaji Maharaj | short | If he is carried from the field, all is lost. | Wounded, he gets well at home. |
| Shivaji Maharaj | long | If he is carried from the field, all is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Shivaji Maharaj | long | If he is carried from the field, all is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Kondaji Farzand | long | If he is carried from the field, the night is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Chhatrapati Shivaji Maharaj | short | If he is carried from the field, all is lost. | Wounded, he gets well at home. |
| Chhatrapati Shivaji Maharaj | long | If he is carried from the field, all is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Narahari Rudra | long | If he is carried from the field, the siege is over. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Chhatrapati Shivaji Maharaj | short | If he is carried from the field, all is lost. | Wounded, he gets well at home. |
| Chhatrapati Shivaji Maharaj | long | If he is carried from the field, all is lost. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Hammir Dev Chauhan | short | If he is carried from the field, all is over. | Wounded, he gets well at home. |
| Hammir Dev Chauhan | long | If he is carried from the field, all is over. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Maharana Sanga | short | If he is carried from the field, all is over. | Wounded, he gets well at home. |
| Maharana Sanga | long | If he is carried from the field, all is over. | Badly wounded, he gets well at home while the Royal Hall stands. |
| Maharana Sanga | short | If he is carried from the field, all is over. | Wounded, he gets well at home. |
| Maharana Sanga | long | If he is carried from the field, all is over. | Badly wounded, he gets well at home while the Royal Hall stands. |

### Messages, goals, last pages

| Where | Old | New |
|---|---|---|
| Kunwar Man Singh at Haldighati (`akbar.js`) | If he is carried from the field, the army breaks. | Badly wounded, he is carried home and comes back while the camp or the Royal Hall stands. |
| Warning at 30 of 100 (`kit.js`), battles that begin with a tent | ... Bring the Samrat out of the fight at once, or the battle is lost. | ... Bring the Samrat out of the fight at once! |
| The same warning at Sinhagad, when only one brother is left (there it is true) | ... out of the fight at once! | ... out of the fight at once, or the battle is lost. |
| Plate of the last brother at Sinhagad (`leader.js`) | carried home when badly wounded. The battle is lost only when the Royal Hall has fallen too. | if badly wounded, the battle is lost. |
| Goal in the war for the camps (`goon.js`), only a tent yet | Lost only when the Royal Hall has fallen and ... is badly wounded | Lost only when the camp has fallen and ... is badly wounded |
| Last page, hall and leader gone before the first battle was decided (`village.js`) | the words of the battle's own plan, for example: King Porus is wounded and carried away. The great elephant sank to its knees ... and the line broke. | The Royal Hall (or: The camp) has fallen, and King Porus is badly wounded. Without a home and without a leader the army did not fight on. |
| "Next time" on that page (`nexttime.js`) | the tip against the wound alone: keep King Porus behind the elephants ... | keep King Porus beside the Royal Hall or inside it, and guard the hall itself with ten soldiers and an Archer Tower. While one of the two stands, nothing is lost. |
| Last page after a victory while the leader still lies wounded (`endpage.js`) | Badly wounded and carried away | Badly wounded, and getting well at home |
| Second Tarain, goal | Men: 20. With fewer than 6 you lose | Men: 20. With fewer than 6 the line breaks |
| Chakan, goal | Your men: 20. With fewer than 6 you lose the fort | Your men: 20. With fewer than 6 the fort is given up |
| Chittor, fourth morning | If nobody mends it this evening, the fort is lost. | If nobody mends it this evening, the wall is lost. |
| Gagron | Attack them, or the day is lost! | Attack them, or Sultan Mahmud keeps the field! |
| How to Play, Your first match (`index.html`) | nothing about it | There a leader who is badly wounded is carried home and gets well: nothing is lost while the Royal Hall stands. |

## Read and left as it is

- "... is wounded and carried away" as the title of an end. In a battle with a village it is only said together with "But the war is not lost: the fight goes on."
- "Keep ... safe" and "At least 6 must live" in the goals: orders of the battle's own plan, and they say nothing of the end.
- Titles such as "Purandar is lost" or "The pass is lost": they speak of a place, and the same words about the war follow.
- Murarbaji Deshpande and Tanaji Malusare: their descriptions tell what truly follows.
- "Or the raid is over!" at Mahoba: the raid is over then, not the game.
- The second sentences of the old ends stay in the code for saved games from before the villages.

## Recorded lines that no longer fit

They stay as they were spoken. In no recorded line does a leader's wound end a battle. These sentences only fit the game less well since every battle begins with a village:

- First Tarain, story: "There was no town here to fall back on." There is a village with a Royal Hall now.
- Mahoba, story: "It was a raid, and a raid is won only when the men are home again." After it comes the war for the camps.
- The Hot Dish, story: "Everything can still be lost." True only with hall and leader.

## Seen beside it

- Open matches: `js/tidings.js` says of the last houses of the rival "When they fall too, the match is won." Before minute 48 that is not so: a prince founds a new town (`js/again.js`). It speaks of winning, so it was left.
- `js/levels.js`, `js/ai.js` and `js/rivals.js`: no wrong sentence about losing in them.
