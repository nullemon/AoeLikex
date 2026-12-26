# Campaigns: the plan

One campaign, or several, for each legend, from the first battle to the last. This file says which legends, which battles, what is known about them, and what makes each chapter a different game. How a chapter is built in code is in `HANDOFF.md`, "Campaigns".

Contents: 1 Rules. 2 How sure we are. 3 Which first. 4 The legends in order of time. 5 Maharana Pratap. 6 Shivaji. 7 Prithviraj, Hammira, Rana Sanga, Durgavati, Chand Bibi, Lachit, Bajirao, Marthanda Varma. 8 All others in outline. 9 Added, dropped, for the owner. 10 Check for fairness. 11 All chapters on one page.

The texts under **Opening** and **What happened** are meant for the game as they stand (`story` and `truth` in the code).

## 1. Rules for every chapter

1. **The side.** Against a force from outside India you are the Indian side. When both sides are Indian, you are the legend. **New, 25 December 2026 (owner):** every Indian kingdom gets a campaign in time, the Mughals from Akbar on included, so the same battle may be played from the other side in the other kingdom's campaign. See section 4a.
2. **You fight to win.** Every chapter can be won, also the ones that were lost. After it, won or lost, the player reads "What happened in ...": who really won, who fell, what followed, what is doubtful. That text never changes with the result.
3. **Three words for doubt.** "According to tradition" for ballads and late stories. "Reported" for numbers from one side. "Nobody knows" when nobody knows.
4. **Not in the game:** attacks on temples, mosques, churches or monasteries; harm to unarmed people; the burning of the women at a fallen fort (told in one plain sentence, never shown); beheadings; religious teachers.
5. **Unarmed people.** Where villagers or servants stand on the field they belong to nobody, the enemy does not hunt them, and the chapter is lost if your men kill one.
6. **Nobody is simply the villain.** Each enemy commander gets one true sentence that shows a person.
7. **Religion is not the cause** unless a source of the time says so, and then we say whose words they are. Rajputs fought for Akbar, Afghans for Pratap, Muslim officers for Shivaji. The player should meet them.
8. **The Mughals after about 1560 are not "foreigners"** in our texts. Their armies, generals and officials were largely Indian. We call them the Mughal army or the emperor's army. Alexander, the Ghurids, Babur in 1526 to 1527, the Dutch and the East India Company are forces from outside.
9. **Names of the ages:** Gram, Nagar, Kila, Shahi. Campaigns after 1707 use the Shahi buildings too, because the owner's list has four ages.

## 2. How sure we are

Read this before trusting a number.

- **Wikipedia** was read as full pages, in December 2026, except where a line says otherwise.
- **The second source** could in most cases only be seen as an extract in a web search, not as a full page, because most libraries and archives cannot be reached from here (archive.org, Gutenberg, Wikisource, JSTOR). Links marked **(x)** are of that kind. Someone should open them once before the texts are final.
- "Sarkar" is Jadunath Sarkar, *Shivaji and His Times*, seen as (x) extracts of a copy of Wikisource. The number is the page of the scan. Sarkar is a hundred years old, and Marathi historians have corrected him in places.
- These pages no longer exist on the English Wikipedia: battles of Salher, Umberkhind, Sangamner, Vani-Dindori; Siddi Jauhar; Chandrarao More; Jagannath Kachhwaha; Mughal conquest of Mewar. The battles of Kolhapur and Dewair (1582) only lead to a list or to a longer article.
- Wikipedia stopped answering us near the end. The pages for Mysore, Velu Nachiyar, Malik Ambar, Banda Singh, Kili, Amroha, Rana Sanga, Khatoli and Palkhed were therefore seen only as extracts (x). A second look is needed before those chapters are built.
- **(m)** means written from memory and not checked. **One source** and **ballad** mean what they say.

## 3. Which first

**The first new campaign should be Maharana Pratap.** The owner names him, he has only seven chapters, and Haldighati, Gogunda, Mohi and Dewair need just one new soldier, the matchlock man, who already has his numbers in `js/data.js`.

| Step | What | Why now | New pictures or rules |
|---|---|---|---|
| 1 | Pratap 2, 3, 4, 6 | The owner's wish; mostly soldiers we have | Matchlock man, beacon, supply cart, "umbrella" rule |
| 2 | Prithviraj 1, 2, 4. **Made** | Finishes a campaign that is begun, no new pictures at all | Tiredness bar |
| 3 | Naiki Devi, Pulakeshin 1, 3 and 4, Samudragupta, Yashodharman | Also no new pictures. Good practice for short chapters | None |
| 4 | Pratap 1, 5, 7; Hammira; Rana Sanga | Need sieges with guns or stone throwers | Cannon in battle, trench, breach that is repaired by night, stone thrower, ramp |
| 5 | Shivaji, Campaigns 1 and 2 | The largest campaign, and the best known | Mavala foot, Maratha light horse, narrow pass, litter, mine |
| 6 | Shivaji, Campaign 3; Durgavati; Chand Bibi | Same sets, more of them | Cliff with ropes, camel gun, pack oxen |
| 7 | Lachit; Khanderi; Rajendra's fleet | All need boats, so build boats once | River boats, then sea boats |
| 8 | Bajirao; Marthanda Varma; Hyder Ali and Tipu Sultan | 18th century | European foot soldier, sepoy, rockets, drilled fire |

`js/campaigns.js` opens a chapter when the one before it is won, or when it was won itself. So Pratap 1 can be put in front later without locking anybody out.

**Rules worth building once, because many chapters use them:** night with lamps; a store that runs empty (Gogunda, Kumbhalgarh, Bhopal, Colachel); a breach that can be repaired (Chittor, Ahmednagar, Chakan); a hero who gives up his umbrella (Haldighati, Khanwa); an enemy who asks for terms (Umberkhind, Umrani, Palkhed).

## 4. The legends in order of time

"Real end" tells how the campaign's last battle ended in history. Chapters in brackets are made already.

| Legend | Age | Chapters | Why | Real end | New |
|---|---|---|---|---|---|
| Porus | Gram | 1 (1) | First great battle with an eyewitness report | Lost, kept his kingdom | None |
| Chandragupta Maurya | Nagar | 3 | First empire; stood against Seleucus | Treaty in his favour | None |
| Ashoka | Nagar | 1 (1) | Won, and was sorry for it | Won | None |
| Samudragupta | Nagar | 3 | Greatest campaign of the Guptas, on one pillar | Won | Forest |
| Skandagupta | Nagar | 2 | Held off the Hunas | Won, at great cost | Huna horse archer |
| Yashodharman | Nagar | 2 | Broke Mihirakula | Won | Huna horse archer |
| Pulakeshin II | Kila | 4 | Stopped Harsha; then lost his own capital | Lost | One chapter with boats |
| Narasimhavarman | Kila | 3 | The other side of that same story | Won | One chapter with boats |
| The Shield of the West | Kila | 3 | Four or five houses against the governors of Sindh | Won | Arab horseman |
| Rajaraja Chola | Kila | 3 | The rise of the Cholas | Won | One chapter with boats |
| Rajendra Chola | Kila | 3 | The Ganges and the sea | Won | Fleet |
| Naiki Devi | Kila | 1 | A regent beats Muhammad of Ghor | Won | None |
| Prithviraj | Kila | 4 (4) | Made | Lost | Tiredness, trust, villages |
| Rudrama Devi | Kila to Shahi | 3 | Ruled as a king in her own right | Killed in the war | None |
| Hammira | Shahi | 4 | Died for his guests | Lost | Stone thrower, ramp |
| *Delhi against the Mongols* | Shahi | 3 | **Added**, see section 9 | Won | Mongol horse archer |
| Krishnadevaraya | Shahi | 4 | Height of Vijayanagara | Won | Cannon, matchlock |
| Rana Sanga | Shahi | 5 | Worked out below | Lost | Matchlock, cannon, wagons |
| Hemu | Shahi | 3 | From market to throne in a year | Lost | Cannon |
| Rani Durgavati | Shahi | 3 | Worked out below | Lost | Cannon |
| Maharana Pratap | Shahi | 7 | Worked out below | Won most of Mewar back | Beacon, matchlock, cannon |
| Chand Bibi | Shahi | 2 | Worked out below | Lost three years later | Mine, breach |
| *Malik Ambar* | Shahi | 2 | **Added**, see section 9 | Won | Dam and flood |
| Lachit Borphukan | Shahi | 4 | Worked out below | Won | River boats |
| Shivaji | Shahi | 18 | Four campaigns, worked out below | Won | See section 6 |
| Sambhaji | Shahi | 3 | Nine years against the whole empire | Captured and put to death | Cannon, cliff |
| Tarabai and the long war | Shahi | 5 | Rajaram's captains, then the queen | Outlasted Aurangzeb | Cannon |
| Bajirao | Shahi, 18th century | 4 | Worked out below | Won | Light horse, cannon |
| Marthanda Varma | Shahi, 18th century | 3 | Worked out below | Won | Musketeer |
| Hyder Ali and Tipu Sultan | Shahi, 18th century | 6 | Rockets, and four wars with the Company | Lost | Rockets, sepoys |
| *Velu Nachiyar* | Shahi, 18th century | 2 | **Added**, see section 9 | Won | Sepoys |

That is 31 legends or groups and 114 chapters, 3 of them made. Nobody has to build them all.

## 4a. The other side: campaigns that use battles we already have

The owner's wish. Lands, buildings and many figures exist, so such a campaign costs much less than a new one. What is needed: a story of its own, new aims, the computer leading the side the player had before, and a fair ending.

- Both campaigns tell the same facts. What changes is who speaks, what he knew and what he wanted. No campaign makes the other side the villain, and none takes back respect already given: Maharana Pratap stays Maharana Pratap when you fight against him.
- The first campaign of a battle is never changed for it. The chapter gets an id of its own (`haldighati_amber`), its own balance and its own test.
- Against a force from outside (Alexander, Muizz ad-Din, Timur, the Companies) you stay the Indian side.
- Not played by the attacker: Chittor 1568, where thousands of country people were killed after the fall. It is told in words.

First of this kind, **Jalaluddin Muhammad Akbar** (born 15 October 1542 at Umarkot in Sindh, died 27 October 1605). Checked on 25 December 2026, mostly in Wikipedia; books of the time were not opened. What stays open is said so.

| Chapter | You | Land | Known | Open or disputed | What is new |
|---|---|---|---|---|---|
| 1. Panipat, 5 November 1556 | Ali Quli Khan, who led the army; Akbar (13) and Bairam Khan stood about eight miles behind | new | Hemu's guns were taken before the battle; a deep ravine saved the centre; an arrow in the eye felled Hemu | 500 elephants (Sarkar), not 1,500; the Mughal number is unclear (10,000 or 30,000). Who killed the wounded Hemu is told in two ways | elephants stopped at the ravine |
| 2. Ranthambore, 8 February to 21 March 1569 | Akbar | exists | covered ways, guns on the rocks facing the fort; ended by treaty with Rao Surjan Hada of Bundi | Wikipedia's page says 1568, but then Akbar was still before Chittor; army numbers contradict each other | a siege that is won by terms; animals are not shown dragging guns under fire |
| 3. The Ride to Gujarat, 2 September 1573 | Akbar | new | about 600 miles to besieged Ahmedabad, outnumbered; Muhammad Husain Mirza and Ikhtiyar-ul-Mulk fell | nine days or eleven; from Agra or Fatehpur Sikri; 3,000 riders: one extract only | a very fast march, small force |
| 4. Haldighati, 18 June 1576 (`haldighati_amber`) | Man Singh of Amber, aged 25 | exists | wings broken, reserve under Madho Singh, Mihtar Khan's drums and false rumour; Maharana Pratap got away and was not pursued | Badauni has 21 June; about 10,000 men (Badauni), 5,000 to 10,000 (Chandra) | hold the first charge until the rear guard comes |
| 5. Gogunda, from 23 June 1576 | Man Singh | exists | barricades, little grain; Pratap soon back | Akbar's anger at Man Singh is told, its length is not known; mangoes and meat not confirmed | the winner is the hungry one |
| 6. Ahmednagar, 1595 to 1596 | Prince Murad | exists | the breach was closed overnight; Berar was ceded | see docs/places/ahmednagar.md | the good end is the treaty |

Where sources differ (the day of Haldighati, the 3,000 riders, who killed Hemu) the story says so. Hemu, Rao Surjan Hada and Sultana Chand Bibi get the same courtesy as everyone else.

Sources: [Second Battle of Panipat](https://en.wikipedia.org/wiki/Second_Battle_of_Panipat), [Akbar](https://en.wikipedia.org/wiki/Akbar), [Gujarat under Akbar](https://en.wikipedia.org/wiki/Gujarat_under_Akbar), [Battle of Haldighati](https://en.wikipedia.org/wiki/Battle_of_Haldighati), [Man Singh I](https://en.wikipedia.org/wiki/Man_Singh_I), [Siege of Ranthambore](https://en.wikipedia.org/wiki/Siege_of_Ranthambore_(1568)); 3,000 riders: extract of a web search (x).

**Built: `panipat_vanguard`** (js/missions/akbar.js; ground: docs/places/panipat1556.md). You are Ali Quli Khan Shaibani with 58 riders. In the first 78 seconds the four guns of Samrat Hemchandra Vikramaditya (Hemu) can be taken; the gunners run and the oxen are led away. Then his two wings, with elephants, come round the ends of a ravine, one after the other. For 26 seconds the elephants are too strong for anybody; after that they are out of breath. Last he leads the centre himself. He cannot be defeated: whoever keeps eight riders at his back for 28 seconds sees the arrow. He sinks down, his army turns, and Bairam Khan and the boy Akbar arrive. If he gets round the ravine to the northern road, he has won. His death is not shown and is no goal; the afterword says it in one sentence, with both reports of the time. Told in the sources: the guns taken before the battle, the elephants on both wings, the ravine, the ride round, his counterattacks, the arrow. Ours: the place of the ravine, the times, that the guns are taken on the same morning.

**Built: `ranthambore_akbar`** (js/missions/akbar.js; ground: docs/places/lastgate.md, without the ramp of 1301). Four blocked places on the way up the hill of Ran have to be cleared by men on foot, while riders come out of the gorge. Three guns follow. As soon as an enemy is near, a gun halts and the oxen are led away: no animal is ever shot at. At the edge the guns wear down the heart of Rao Surjan Hada, and the fort answers where many men stand close together. Then his sons Duda and Bhoj ride out, and to receive them as guests is the victory; to let them wait is a defeat. Only walls and towers are shot at, never a temple, and nobody storms anything. Told in the sources: the dates, covered ways, guns on the rocks facing the fort, the treaty. From a web search on 25 December 2026 (extracts only): Surjan first sent his sons Duda and Bhoj (Akbarnama, as reported by [bharatnotes.com](https://bharatnotes.com/ras/history-art-culture-rajasthan/resistance-and-collaboration-with-central-power/)); Duda later sided with Maharana Pratap and Bhoj ruled Bundi ([Rao Surjan Singh](https://en.wikipedia.org/wiki/Rao_Surjan_Singh)). Tradition only: the conditions of the singers of Bundi. Our inventions: the blocked way, every sally, the nails in the guns, the numbers. Chittor and the massacre there are named in the story and in the true account.

**Built: `ahmedabad_akbar`** (js/missions/akbar.js; ground: docs/places/ahmedabad1573.md). Akbar stands on the bank of the Sabarmati with fifteen riders, and forty more come in groups during the first 66 seconds. Whoever waits for all of them is seen after 92 seconds and meets men in good order. Whoever crosses early finds the besiegers without order for 36 seconds. The trumpets can be blown once: they bring Mirza Aziz Koka out of the Delhi Gate, but on the empty bank they only wake the camps. Then Muhammad Husain Mirza rides at the umbrella, the Fuladi Afghans come from the east, and last Ikhtiyar-ul-Mulk from the far side of the city. Told in the sources: the ride, the surprise, that he was outnumbered, the names, the horse that lay down. Ours: all numbers of men, the trumpets as a signal, the order of the fight. Sarnal (1572) is only told in the story: we found too little about it for a chapter.

**Built: `haldighati_amber`** (js/missions/akbar.js, story in docs/writing/akbar.json). The army first wades through the Banas from its camp at Molela, while riders from the pass disturb it twice; the great charge comes after that. You give ground from the broken land below the pass to the plain of Rakt Talai. The first charge has a strength that wears off, quicker on the plain. Your badly wounded run for the river, theirs gather at the pass and come again. The drums of the rear guard work once, and only when the charge is tired: then your men come back and theirs stay away. Maharana Pratap cannot be killed or caught; wounded, he leaves, a Jhala chief takes the umbrella, gathers the rest before the pass for a last stand, and nobody pursues. Length: a little over four minutes. Told in the sources: Hakim Khan Sur drove the skirmishers back, and fleeing men of the emperor crossed the Banas. Our inventions: the two raids during the crossing, the last stand as a fight of its own, that the moment of the drums was a choice of Man Singh, that the wounded of Mewar came back, the number of men, the shapes of the bodies, Madho Singh and Mihtar Khan without figures of their own. Left out: the horse of the Maharana by name, prisoners, the officers' quarrel over whom to shoot at.

**Built: `gogunda_amber`** (same file, same switch). You hold the town with 67 men and the store empties every second. Six carts come on the three roads; riders and Bhils of Mewar fall on each of them outside the wall. While men are out at a cart, others try the barricades: with fewer than fourteen guards inside they reach the store. Whoever stays long in the hills is surrounded. With an empty store the men go home one by one. After 3:52 the emperor's order comes; Man Singh and four fifths of the men have to reach the northern road. Maharana Pratap is seen on the ridge, cannot be attacked, and rides down to his town when you leave. Told in the sources: the barricades, the want of grain, that the army left and the Maharana came back. Our inventions: every single fight for a cart, the raid on the store, the attack on the rear guard, the numbers, and that the order came on one day. The stockade is a wall of the game, because there is no picture of a barricade. Left out: mangoes and meat (not confirmed), the officers' quarrels.

**Built: `ahmednagar_murad`** (same file, same switch). Four tunnel mouths lie between the ditch and the stream; three tunnels must be dug while riders disturb the diggers. The fort finds the first two, the third brings down the gap. The fort cannot be taken: a storm makes an impression for 24 seconds, after that fresh guards come out, and only rest in the camp heals. After about four storms Sultana Chand Bibi offers Berar, and to accept is the victory. Whoever refuses is still there when the allies come. She stands in the gap, cannot be attacked, and is shown with courtesy; the masons are never touched. Told in the sources (docs/places/ahmednagar.md): five mines, two emptied, one blown; the prince did not wait for his generals; hunger on both sides; Berar. Our inventions: four mouths instead of five and their places, the riders against the diggers, several storms with rests between them, the numbers, that the offer came in the same night (in truth the talks came afterwards), and that a refusal would have brought the allies. The robbing of the town is only told in words.

Next candidates, all with lands we have: Alauddin Khalji's Delhi against the Mongols; Harsha at the Narmada against Pulakeshin II; Raja Jai Singh of Amber at Purandar 1665, which ends in a treaty.

## 5. Maharana Pratap (Mewar, 1540 to 1597)

**Life in five lines.** Born 1540 at Kumbhalgarh. Crowned at Gogunda in 1572. Refused to bow to Akbar at court, fought in 1576 at Haldighati, lost the field and nearly all his forts, lived in the hills, and won most of Mewar back after 1582. Died in January 1597 at Chavand, reportedly after a hunting injury. Chittor he never regained.

**Early battles.** We searched for battles he fought as a prince and found none that we could check. The campaign therefore opens with the fall of Chittor, where he was not present, because everything after it follows from it.

**Fairness.** The field commander against him was a Rajput, Man Singh of Amber. The leader of Pratap's own first line was an Afghan, Hakim Khan Sur. Both must be seen and named in Chapter 2.

**Flag.** See the flag file of the project; Mewar's sun is well known, but we did not check its age.

**Sources for the whole life:** [Maharana Pratap](https://en.wikipedia.org/wiki/Maharana_Pratap), [Mewar and other battles in Rajasthan](https://en.wikipedia.org/wiki/List_of_battles_in_Rajasthan).

### Campaign 1: The Pass

#### 1. Chittor (23 October 1567 to 23 February 1568)
- **Known:** Akbar besieged the great fort. Udai Singh II, Pratap's father, had gone to the hills on the advice of his council. Jaimal Rathore and Patta Chundawat held it with 7,000 to 8,000 men; the besiegers are given as 80,000 or more, a reported number. Long steep hill, one wall around it. Two mines, one covered trench (sabat) and three batteries; about 5,000 builders. The mines were ready after 58 days; one breach was closed again at once. On the night of 22 February Jaimal was directing repairs by torchlight when Akbar shot him; the last sortie was next morning. Sources: [Siege of Chittorgarh](https://en.wikipedia.org/wiki/Siege_of_Chittorgarh_(1567–1568)), [Fall of Chitor, EBSCO](https://ebsco.com/research-starters/history/fall-chitor) (x).
- **Checked again, December 2026:** the shot fell at night, not by day: the torches showed Jaimal to Akbar. The records of the court and others say that he died at once; some ballads, and the historian Ojha, that he was wounded in the leg and carried into the last fight. One trench is recorded, the game has two. The statues at Agra are read as an honour by some and as an insult by others. We found no source that places Prince Pratap in the fort. Akbar himself told, by his chronicle, how Patta ended: struck down by an elephant and brought to him still breathing ([Akbarnama, vol. 2](https://archive.org/details/in.ernet.dli.2015.189290), pages 473 to 475). [Akbar](https://en.wikipedia.org/wiki/Akbar) on Wikipedia now calls it a legend that the statues at Agra showed Jaimal and Patta.
- **Game (built):** You have the long plateau with its wall and gates, Jaimal, Patta, swordsmen, archers, a few matchlock men and six masons. Five days and nights. By day three guns break the wall, two storming parties come, and two covered trenches grow; a trench that reaches the wall sets off a mine every day. By night all that rests, and the masons close every gap by themselves. Whoever breaks the head of a trench by night wins time. Each morning four men of the fort join. A captain who falls comes back once, the next morning. Win: hold for five nights. Lose: both captains fall, or the enemy stands alone at the hall.
- **Not solved:** an army that simply stands at the hall also wins. Three rules against it were tried in December 2026 and taken out, because they hurt the men at the gaps more. Ideas left: put the hall further from the gaps, or give the men in a gap cover behind the broken wall.
- **Idea: day and night.** By day the enemy breaks the wall, by night you mend it, by torchlight. But a captain who stands beside a gap in that light is shot by a marksman whom you cannot reach.
- **Heroes:** Jaimal, Patta. **Pictures:** covered trench, tent camp, siege gun.

> **Opening.** It is the winter of 1567. The emperor Akbar has come to Chittor with guns, miners and a very large army. Prince Pratap, the future Maharana, is not here. His father the Rana has gone to the hills, so that Mewar will still have a king if the fort falls. The fort is left to two captains, Jaimal and Patta. By day the guns open the wall. By night you can close it again. Hold Chittor.

> **What happened at Chittor:** the fort held for four months, from October 1567 to February 1568. The miners opened the wall, and the defenders closed it again. On the evening of 22 February Jaimal was seeing to the repairs by torchlight when Akbar himself, by the account of his own court, shot him from a trench. Some say that he died at once, others that he was carried into the last fight next morning. The women of the fort chose death by fire. In that fight an elephant struck Patta down, and he was brought to Akbar still breathing. He died soon after. Then about 30,000 people were killed, most of them not soldiers. It was told later that Akbar set up statues of Jaimal and Patta at Agra. Some call this an honour, others an insult, and some doubt that the statues showed these two. Where Prince Pratap was during the siege, we could not find out. Four years later he became Rana of a Mewar without Chittor.

#### 2. Haldighati (18 June 1576)
- **Known:** Narrow pass with yellow soil near Khamnor, then open ground. Numbers: Mewar 3,000 horse and about 400 Bhil archers; Man Singh about 10,000, of whom some 4,000 were his own Rajputs. Tradition says 20,000 against 80,000. Both sides had elephants. The Mughals had muskets but no wheeled guns; Mewar had no firearms. Pratap's charge broke both wings. Then the rear guard came up with drums, and the rumour ran that Akbar himself had arrived. Pratap was wounded. A Jhala chief took the royal emblems on himself and died, and Pratap got away. Badayuni, who was there, gives 21 June and about 500 dead; Abul Fazl gives 150 and 500; the Mewar side about 1,600. Sources: [Haldighati](https://en.wikipedia.org/wiki/Battle_of_Haldighati), [Hakim Khan Suri](https://en.wikipedia.org/wiki/Hakim_Khan_Suri), [Chronicles of Valour, Pragyata](https://pragyata.com/chronicles-of-valour-the-battle-of-haldighati/) (x, on Pratap's side).
- **Checked again, December 2026:** the Bhil archers stood in the rear, not on the slopes. That Hakim Khan Sur had a few guns is said on one page only. Writers of the time do not name Pratap's horse; the name Chetak comes from poems of the 17th and 18th centuries. Whether Rana Punja of Panarwa was a Bhil or a Rajput chief is disputed; the game says only that the Bhil bowmen follow him. The story of the Jhala and the emblems is a tradition of Mewar; Badayuni, who was there, does not tell it, and he says only that Hakim Khan fell back on the Rana, not that he died ([Badayuni, vol. 2, Lowe](https://archive.org/details/11540762bsb), pages 236 to 239).
- **Game (built):** You come out of the pass with Pratap (centre), Hakim Khan Sur (van), Ramshah Tomar (right), the Jhala chief (left), Rajput horse, two elephants, and Rana Punja's Bhil archers behind. Three bodies stand in front of Man Singh's centre. When the third is broken the drums sound: the broken men turn round, and rear guard, reserve and centre come one after another. The wounded rest in the pass. Win: drive Man Singh from the field. Second rank: Pratap reaches the end of the pass. Lose: Pratap is struck down; his horse carries him off, and neither is shown dying.
- **Idea: the umbrella.** Pratap rides under the royal umbrella and the enemy goes for it. When he is badly hurt you can give it to the Jhala. From then on everyone hunts the Jhala, and Pratap must reach the pass alive. That is a win of the second rank: "Pratap lives".
- **Heroes:** Pratap, Hakim Khan Sur, Ramshah Tomar, the Jhala chief (sources call him Bida or Man Singh), Rana Punja. Opponent: Man Singh on an elephant. **Needs:** matchlock man. Everything else exists.

> **Opening.** You are Pratap, Rana of Mewar. Four embassies have come from the emperor Akbar, and four times you have refused to stand before his throne. Now his general Man Singh of Amber waits beyond the pass of Haldighati. He is a Rajput like you. Your first line is led by Hakim Khan Sur, an Afghan who will not serve the Mughals. The Bhil archers wait among the rocks. Man Singh has more men. You have the first charge.

> **What happened on 18 June 1576:** the first charge shook the Mughal army badly, but the field remained with Man Singh. When his rear guard came up with drums, the rumour ran that Akbar himself had arrived. Pratap was wounded, and got away. Mewar tells that a Jhala chief took the royal emblems, drew the enemy upon himself and died in his place. Ramshah Tomar fell there, and, it is said, Hakim Khan Sur too. Badayuni, who fought on the Mughal side, counts about 500 dead; other numbers differ. The victory brought little: Man Singh did not pursue, Pratap was not caught, and Akbar kept Man Singh away from court for a time. No writer of the time names Pratap’s horse. That he was called Chetak and carried his wounded master to safety is told in later poems of Mewar. Some people today claim a victory for Pratap. Most historians do not accept it.

#### 3. Gogunda (summer 1576)
- **Known:** Man Singh took Gogunda, Pratap's seat, on about 23 June; some twenty guards died there. The army then sat in the town behind barricades, afraid of a night attack and short of grain, because the roads were cut. Pratap was back in Gogunda within months; the exact date rests on weak sources. Sources: [Haldighati](https://en.wikipedia.org/wiki/Battle_of_Haldighati), [Revisiting Haldighati](https://cshc.substack.com/p/revisiting-haldighati-examining-the) (x, on Pratap's side, quoting Badayuni). Badayuni's meat and mangoes could not be confirmed and are left out of the game.
- **Game:** The enemy sits in the town, far too strong to storm. You have the forest, twelve riders, Bhil archers, and no town. Supply carts come along three roads. Win: the camp marches off when its store is empty. Lose: Pratap falls, or eight carts get through.
- **Idea: hunger.** A bar shows the grain in the enemy's camp. You never need to touch the wall. Each cart you take feeds your own men. Cart drivers are unarmed: beat the escort and they run away.
- **Heroes:** Pratap, Rana Punja. **Needs:** ox cart that walks a road; the picture of the trader's cart can serve.

> **Opening.** The field is lost, and strangers sit in your house at Gogunda. They have put barricades across the streets, for fear that you will come by night. Let them wait. There is little grain in the town, and every sack must come over the hills. You know each path, and the Bhils know each tree. Do not attack the town. Take the roads away from it, and the army will have to leave.

> **What happened in the summer of 1576:** Man Singh took Gogunda within a week of the battle at Haldighati. His army was the winner, and yet it sat behind barricades and ran short of grain, because the roads were not safe. So we are told by later writers, who quote Badayuni, a man of that army. It soon left, and Pratap returned; the usual date is July 1576, but it is poorly recorded. In October Akbar set out for Mewar himself with a much larger army. Gogunda, Udaipur and Kumbhalgarh passed into Mughal hands for a time, and Pratap went deeper into the hills. From now on he avoided big battles.

#### 4. Mohi (1577)
- **Known:** Akbar left Ajmer for Gogunda on 11 October 1576. On the way he placed Mujahid Beg, Ghazi Khan Badakhshi and Sharif Khan Atka with 3,000 horse at Mohi. When the armies of Man Singh and his colleagues had been withdrawn, Pratap's men attacked and Mujahid Beg was killed. The same account dates the taking of Mohi to September 1577. (An earlier version of this plan had the winter of 1576 and the emperor's own army leaving.) Shahbaz Khan was sent a month later, in October 1577. **One source** for the fight: [List of battles in Rajasthan](https://en.wikipedia.org/wiki/List_of_battles_in_Rajasthan). The wider setting: [Maharana Pratap](https://en.wikipedia.org/wiki/Maharana_Pratap).
- **Game (built):** Four columns stand on the plain and leave one after another. The post at Mohi has half a stockade and builds the rest while you wait. Patrols caught quietly give you their horses. If the alarm fire burns while a column is near, the column comes and a bar fills; when it is full, all is lost. Win: Mujahid Beg falls and the stockade is empty. Lose: Pratap is struck down, the column returns, or a new army arrives seven minutes after the last column has gone.
- **Idea: patience.** The whole art is when to strike. Too early and the last column turns back. Too late and the post has finished its walls.
- **Heroes:** Pratap. **Needs:** alarm fire. All soldiers exist.

> **Opening.** The emperor himself came to look for you, and he did not find you. He has gone on, for his empire is large. Now the armies that he left in Mewar are called away too, one column after another. Three thousand horsemen stay behind at Mohi to guard the plain, under an officer named Mujahid Beg. If you strike while the columns are near, they will turn round. If you wait too long, Mohi will have walls. Choose your hour well.

> **What happened at Mohi:** in October 1576 Akbar came to Mewar himself, and on his way he left officers with 3,000 horsemen at Mohi. While other armies stood near, nothing happened. When Man Singh and his colleagues had been withdrawn, Pratap’s men attacked, and Mujahid Beg was killed. One history of Mewar says that the place was taken in September 1577. We found no second account, and nobody tells how many fell. It did not free Mewar: that same autumn Akbar sent Shahbaz Khan, one of his most stubborn generals. But the pattern was now clear to both sides. The emperor’s army could take any place in Mewar, and could not keep it once it left.

### Campaign 2: The Hills

#### 5. Kumbhalgarh (October 1577 to 3 April 1578)
- **Known:** Shahbaz Khan besieged Pratap's birthplace for about six months. High ridge, very long wall. Drinking water ran short. The fort fell; Pratap had already gone. A large gun burst inside the fort ([Akbarnama, vol. 3](https://archive.org/details/in.ernet.dli.2015.55650), page 340). That a chief named Bhan held it to the end is told in Rajasthan **(m)**; we could not confirm it. Sources: [Kumbhalgarh](https://en.wikipedia.org/wiki/Kumbhalgarh), [Shahbaz Khan Kamboh](https://en.wikipedia.org/wiki/Shahbaz_Khan_Kamboh), [Kumbhalgarh, ancient-history-sites](https://www.ancient-history-sites.com/sites/kumbhalgarh/) (x).
- **Checked again, December 2026:** the shortage of water is given in one source only. How Pratap left is told only by a much later Mughal book, the Maasir: in the dress of a holy man. The translator of the Akbarnama doubts it (note on page 340). The fires on the wall, the pickets in the forest and the Bhils who climb up by night are our invention. The recovery is given as 1583 or a few years later.
- **Game (built):** You hold the fort with about thirty men and one cistern. A bar shows whether the enemy believes that you will stay: it needs about nine men on the eastern and southern walls by day and night, and it falls when men are seen going west. While it is high, one of the four pickets in the western forest is called away each morning. Then you leave by night through the western gate; once you can light fires on the wall, which stand in for the men for a while. Win: Pratap and ten men reach the western hills. Lose: Pratap falls, or too few are left. When the bar is empty they know, and horsemen ride after you.
- **Idea: water, and being seen.** The cistern sinks minute by minute, faster with more men inside. When it is dry, the men grow weaker. Go early and the forest is still watched; go late and there is nobody left to go.
- **Heroes:** Pratap. **Pictures:** cistern, full and dry; siege gun; tent camp.

> **Opening.** You were born behind these walls. Now Shahbaz Khan lies before them, and he does not go home when the season turns, as others did. The wall is good. The cistern is not. Every man you keep here drinks from it. Mewar can live without Kumbhalgarh; it cannot live without its Rana. Hold the wall long enough to be believed. Then take the forest path in the west by night, and take with you whom you can.

> **What happened at Kumbhalgarh:** Shahbaz Khan laid siege to it in October 1577. The fort fell on 3 April 1578, after about six months. A shortage of water is given as one reason; Akbar’s chronicle tells of a large gun that burst inside the fort. Shahbaz Khan found the fort, but not Pratap: he had already got away. A Mughal book written much later says that he went dressed as a holy man, but nobody knows for certain. The fires on the wall are our invention. Gogunda and Udaipur were taken too, and Shahbaz Khan came back to Mewar more than once in the following years. Pratap was driven from refuge to refuge. Later Mewar told that he lived on bread made of grass seed; that is legend. It is better attested that his minister Bhamashah, a Jain, gave him money at the worst time. Some years later, most say in 1583, Kumbhalgarh was Pratap’s again.

#### 6. Dewair (autumn 1582)
- **Known:** Pratap's men stormed a Mughal post at the pass of Dewair, about 40 km north-east of Kumbhalgarh, and many other posts were then given up. Dates range from September 1582 to 1583. **Very doubtful:** the officer Sultan Khan, killed by the spear of the young prince Amar Singh. The same story with the same names is told of another [battle of Dewair in 1606](https://en.wikipedia.org/wiki/Battle_of_Dewair_(1606)). "36,000 men surrendered" has no support. Sources: [Maharana Pratap](https://en.wikipedia.org/wiki/Maharana_Pratap), [Bharatpedia](https://en.bharatpedia.org/wiki/Battle_of_Dewair_(1582)) (x, itself marked as unproven), James Tod, who called it Mewar's Marathon, known to us only through others.
- **Checked again, December 2026:** we found no report from the emperor's side. That Amar Singh rode with his father here for the first time has no support and is gone from the text. The recovery of Kumbhalgarh soon after is Mewar's tradition.
- **Game (built):** A chain of four posts along a valley, each with a beacon. You have Pratap, Amar Singh, horse and Bhils; Bhamashah comes with a new company. After the fourth post you hold the place until evening against horsemen from the plain; the more beacons burned, the more come. Lose: Pratap or Amar Singh is struck down.
- **Idea: the chain.** A post whose beacon burns warns the next one, which then calls in more men. Take a post before its rider or its beacon gets away, and the next still sleeps. Men who lay down their arms are let go, and each group let go makes the next post more ready to leave without a fight.
- **Heroes:** Pratap, Amar Singh, Bhamashah. **Needs:** beacon.

> **Opening.** For four years you have been the hunted one. Now Akbar’s eyes are on Bengal and the Punjab, and his posts in Mewar are far from help. Bhamashah has opened his treasure, and there is an army again. At Dewair the road runs through a long valley, with post after post, and at each a beacon to call for aid. Your son Amar Singh rides beside you. Go quickly from one to the next. Let nobody light the fires.

> **What happened at Dewair:** we know little. By the accounts we have, all from Mewar’s side or later, Pratap’s men stormed the Mughal post at the pass of Dewair in the autumn of 1582, and many other posts were then given up. Some put it a year later. Tradition gives Prince Amar Singh the deed of the day, a spear thrust that went through the Mughal commander. But the same deed is told of a battle at the same place in 1606, and one of the two stories has probably borrowed from the other. Tradition also gives great numbers of dead and prisoners. They cannot be trusted. What is certain is the end: by the time he died in 1597, Pratap had most of Mewar back, but neither Chittor nor Mandalgarh.

#### 7. The Last Hunt (1584 to 1586)
- **Known:** In 1584 Akbar sent Jagannath Kachhwaha, another Rajput of Amber. He searched for Pratap and did not catch him. From 1585 Akbar lived in Lahore. Pratap regained Udaipur, Gogunda, Mohi, Mandal, Pandwara and more, and made Chavand his capital. Sources: [Maharana Pratap](https://en.wikipedia.org/wiki/Maharana_Pratap), [List of battles in Rajasthan](https://en.wikipedia.org/wiki/List_of_battles_in_Rajasthan). The two pages may go back to the same books, so count them as one.
- **Checked again, December 2026:** the year is given as 1584 or 1585. One page says that Mewar beat Jagannath and drove him back; we found nothing from the time that bears it out. The number of posts recovered is given as thirty-six and as eighty-six. There is one short account from the time, in the [Akbarnama, vol. 3](https://archive.org/details/in.ernet.dli.2015.55650), December 1584: Pratap came out by another valley, Sayyid Raju went after him, Jagannath attacked his home, and "there was no victory".
- **Game (built):** The hills between Gogunda, Udaipur and Chavand, a whole country at about 800 m to a tile. Six camps (Awargarh, Ubeshwar, Girwa, Dhebar, Chavand, Parsad) are joined by valleys that meet at Zawar. Your tents stand in one; its people gather food by themselves, and food raises Bhil archers and riders. Three search columns go from camp to camp. Time, and every camp they find empty after they saw smoke there, wear down the patience of Jagannath; a beaten column costs him a little too, but a stronger one follows. As long as he sees the smoke of your camp, his patience does not shrink. When his patience is gone he goes home, and you take back Udaipur and Gogunda. Lose: Pratap falls, or the camp is taken three times.
- **Idea: a capital that moves.** One button packs the camp into carts and sends it to the next camp. The longer it stays, the higher its smoke, and the sooner it is found.
- **Heroes:** Pratap, Amar Singh. **Pictures:** tent camp; the supply cart exists.

> **Opening.** Once more an army comes for you, and once more a Rajput leads it: Jagannath Kachhwaha of Amber. He has three columns and good guides, and Udaipur and Gogunda are in Mughal hands. You have a camp in the hills between there and Chavand, some families who trust you, and the art of not being there. Light your fires, gather your grain, and move before the smoke betrays you. If he goes home without you, nobody else will be sent. Then both towns can be yours again.

> **What happened from 1584 to 1586:** Akbar sent Jagannath Kachhwaha of Amber against Mewar; most books say in 1584, some in 1585. He did not catch Pratap. Akbar’s chronicle has only a few lines on it: the army marched on Pratap’s home, he came out by another valley, and there was no victory. Later writers of Mewar even speak of a victory of their own. From 1585 Akbar lived in Lahore and looked to the north-west, and no other great army came in Pratap’s lifetime. He took back Udaipur, Gogunda, Mohi, Mandal and many smaller posts; one count is thirty-six, another eighty-six. He ruled from Chavand in the southern hills, and painters worked there, one of them called Nasiruddin. Chittor and Mandalgarh he never regained. He died on 19 January 1597, as is reported after an injury while hunting. His son Amar Singh fought on until 1615 and then made peace, on terms that spared the Ranas from standing at court. So in the end Mewar did yield, but not in Pratap’s time.

**Told between chapters, not played.** Prince Amar Singh is said to have captured the women of Khan-i-Khanan Rahim's household, and Pratap to have sent them back with honour. An inscription of Mewar from the next century tells it. Date and place are unsure. It is a good short scene between Chapters 5 and 6, "according to Mewar's own tradition".

## 6. Shivaji (Maratha, 1630 to 1680)

**Life in five lines.** Took his first hill forts as a boy of about sixteen, against the Sultan of Bijapur. Beat Bijapur's armies in 1659, slipped out of Panhala in 1660, struck the Mughal governor in his own house in 1663. Forced to yield 23 forts in 1665, held at Agra in 1666, escaped. Took it all back from 1670 and was crowned at Raigad in 1674. Conquered in the far south, built a fleet, and died in April 1680.

**Fairness.** Shivaji's admirals Darya Sarang and Daulat Khan were Muslims, and Siddi Hilal fought for him in 1660. Marathas served Bijapur and the Mughals, among them Shivaji's own father and, for a year, his own son. Jai Singh and Uday Bhan, who fought him, were Rajputs. The word "Maratha" should therefore never simply mean "Hindu", nor "Mughal" simply "Muslim".

**Sources for the whole life:** [Shivaji](https://en.wikipedia.org/wiki/Shivaji), [Early life of Shivaji](https://en.wikipedia.org/wiki/Early_life_of_Shivaji), Sarkar.

### Not played, but told honestly between chapters

| Event | Why it is told and not played |
|---|---|
| First forts: Torna, Rajgad, Kondhana, 1645 to 1647 | Won by bribery, a trick or a treaty, not by battle |
| Javli, 1656 | Its lord Chandrarao More was killed, by Sarkar's account through treachery. Then the fort was taken in some six hours. We do not make a game of that. Say it plainly before Chapter 2, because Pratapgad stands on that land |
| Junnar and Ahmednagar, 1657 | Raids on Mughal towns; the second was beaten off |
| **Surat, January 1664 and October 1670** | An open city was plundered, houses burnt, people tortured for their money, prisoners killed. Never playable. It is told before Chapters 9 and 11 |
| Basrur, 1665 | A sea raid on a trading town |
| Panhala and Ponda, 1666 | Two failures, the first of them in Mughal service |
| Agra, May to August 1666 | No battle. The escape in baskets of sweets is not in the oldest reports; the historian Stewart Gordon thinks of bribed guards |
| Fight with his half-brother's army, November 1677 | His captains won it after he had gone home |
| Bhupalgarh, April 1679 | Dilir Khan took the fort with Shivaji's own son Sambhaji beside him. Hundreds of prisoners lost a hand |

### Campaign 1: The Hills

#### 1. Purandar (1648)
- **Known:** While Shivaji's father sat in prison in Bijapur, the Sultan sent troops to win back Purandar. They could not. Details, such as the commander Fateh Khan and a camp near Belsar, come from Marathi tradition. Hill fort 20 miles or so from Pune. No numbers worth giving. Sources: [Early life of Shivaji](https://en.wikipedia.org/wiki/Early_life_of_Shivaji), [katha.vkendra.org](https://katha.vkendra.org/2019/03/) (x, a tale, not a history).
- **Game:** The first lesson. A small fort, forty men, a path with three bends. Win: beat back three attacks and then burn the camp at the foot of the hill. Lose: the enemy holds the fort.
- **Idea: stones.** You have no guns and few bows. Rock piles stand above each bend of the path; send a man to push one, once each.
- **Heroes:** the young Shivaji. **Needs:** stone pile. Slope is suggested by walls and rock.

> **Opening.** You are eighteen, and you have taken forts that belong to the Sultan of Bijapur. Now your father sits in his prison, and his soldiers climb towards you at Purandar. You have few men. They are farmers of these hills, called Mavale, and they know how to walk on rock. The path has three bends. Above each lies a heap of stones. Do not go down to meet them. Let them come up tired.

> **What happened.** The army of Bijapur failed to take Purandar. That much is recorded. How the fight went is told only in later Marathi tales, with names and brave deeds that we cannot check. It was not the end of the matter: Shivaji's father was still a prisoner. He was set free in the next year, and for some years afterwards the son kept quiet. The boy with a few forts had shown one thing. A small garrison on a good hill can wear out a larger army.

#### 2. Pratapgad (10 November 1659)
- **Known:** Forest valley below a new hill fort. Afzal Khan of Bijapur came with about 10,000 men by an English letter of the time and a chronicle of Bijapur; the box of the Wikipedia page has 12,000 horse, 10,000 foot, 1,500 musketeers, 85 elephants, 80 to 90 guns and a reserve of 5,000 at Wai. Marathas: about 6,000 horse under Netaji Palkar, 3,000 foot under Moropant Pingle, more under Kanhoji Jedhe. The two leaders met below the fort. Afzal Khan was killed. Who struck first is known mainly from the Maratha side. A gun was fired as a signal, and the men hidden in the forest fell on the waiting army. More than 3,000 of Bijapur died. Prisoners were given money and food and sent home. Marathas fought on both sides. Bijapur had ordered Kanhoji Jedhe by letter to join Afzal Khan; he gave up his land and stayed with Shivaji. The Maratha texts say that Afzal Khan stabbed first, Khafi Khan that Shivaji did. Sources: [Battle of Pratapgarh](https://en.wikipedia.org/wiki/Battle_of_Pratapgarh), [Afzal Khan](https://en.wikipedia.org/wiki/Afzal_Khan_(general)), Sarkar [84](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/84), [86](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/86), [93](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/93) (x).
- **Game:** Begins after the meeting. You stand with Shivaji and ten men halfway up the hill. The camp of Bijapur lies in the valley, unaware. Your men are hidden in five places in the forest. Win: the enemy army breaks and its elephants are taken. Lose: Shivaji falls.
- **Idea: the signal gun.** You place your five hidden bands before the fight, on spots you choose. Then you fire the gun, once. After a minute the enemy forms up, and surprise is over. Enemies who throw down their arms are let through; each one counts for you.
- **Heroes:** Shivaji, Netaji Palkar, Kanhoji Jedhe, Moropant Pingle. **Needs:** Mavala foot, light horse, gun.

> **Opening.** Afzal Khan, the best general of Bijapur, came to these hills to end your small kingdom. You asked to meet him under the fort, and both of you brought hidden steel. Now he is dead, and you are not. Down in the valley his army is resting. It has heard nothing yet. Your men lie in the forest, so still that the birds sing over them. They wait for one gun from the fort. Choose your places, then give the sign.

> **What happened.** The army of Bijapur was surprised and broken. More than 3,000 men died, and the Marathas took horses, elephants, guns and treasure. Those who gave up were fed, paid and sent home. What was done at the meeting itself is still argued about. The Maratha accounts say that Afzal Khan attacked first and that Shivaji wore hidden armour. Accounts from the other side differ. There were Marathas in both armies: one of the dead on Afzal Khan's side was Mambaji Bhonsle, of Shivaji's own family.

#### 3. Kolhapur (28 December 1659)
- **Known:** Open country. Rustam Zaman and Fazl Khan, Afzal's son, with about 10,000 men; Shivaji with 3,500 to 5,000 light horse. He struck the wings, and by afternoon the centre fled. Losses given are not sourced. Sources: [Shivaji](https://en.wikipedia.org/wiki/Shivaji), [Vajiram](https://vajiramandravi.com/current-affairs/battle-of-kolhapur/) (x, weak). We found no good second source.
- **Game:** The first open battle. Enemy: slow, heavy, in three blocks with elephants in front. You: fast horse in four bands. Win: Rustam Zaman leaves the field. Lose: Shivaji falls or half your horse is gone.
- **As built:** a beaten wing falls back once, forms again after a minute and must be struck a second time; the last squadron then rides at the player; small horses run out of breath and must ride clear.
- **Idea: do not touch the middle.** The three blocks only stand firm while both wings stand. A wing that is hit from the side breaks quickly; from the front it does not.
- **Heroes:** Shivaji, Netaji Palkar. **Needs:** light horse.

> **Opening.** Seven weeks ago Afzal Khan stood at your door. Eighteen days later Panhala was yours, and the south of Bijapur's land lay open. But here is a second army, in the open, with elephants in front. Fazl Khan rides in it; it was his father who died at Pratapgad. You have no forest and no wall today. You have horses that are faster than theirs. Leave the centre alone. Take the wings, and the centre will look behind it.

> **What happened.** Shivaji won, and by the afternoon Rustam Zaman had left the field. Afterwards Maratha riders went deep into the land of Bijapur. Rustam Zaman and Shivaji are said to have been on good terms in secret, and some have doubted how hard he fought. We have no reliable count of the dead. The figures in modern books, 7,000 against 2,000, come without a source. The Sultan did not give in. In the next spring he sent a better general.

#### 4. Out of Panhala (summer 1660)
- **Known:** Siddi Jauhar shut Shivaji in at Panhala with 10,000 to 15,000 horse and much infantry. English gunners from Rajapur helped him under their company's flag. Netaji Palkar failed to break the ring; Siddi Hilal fought there for Shivaji. Then Shivaji came out by night. Tradition: 13 July, in the rain. The Wikipedia pages now give 28 November 1659 for the taking of Panhala, 2 March to 22 September 1660 for the siege, and about 25 August or September for the escape; Siddi Jauhar there was lord of Kurnool and won favour at Bijapur afterwards. The English gunners and the suspicion against Jauhar rest on Sarkar alone, so the chapter leaves them out. Sarkar puts the loss of the fort before 25 August, Wikipedia on 22 September. Sarkar also reports that Jauhar had come to a private understanding with Shivaji. The barber Shiva Kashid, who went out in a second litter dressed as the king and was killed, is **tradition**. Sources: [Siege of Panhala](https://en.wikipedia.org/wiki/Siege_of_Panhala_(1660)), Sarkar [103](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/103), [104](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/104) (x).
- **Game:** Night and storm. Shivaji and up to 600 men (about 25 in the game) must cross the ring. Win: Shivaji leaves the map in the west. Lose: he is caught.
- **Idea: two litters.** You send out two. The enemy sees only a litter and a light. Whichever is found first draws all the riders for one minute. You decide which one carries the king.
- **Heroes:** Shivaji, Baji Prabhu, Siddi Hilal, Shiva Kashid ("according to tradition"). **Needs:** litter; storm darkness exists.

> **Opening.** For months Siddi Jauhar has sat around Panhala, and he is not a man who sleeps. The English have sent him gunners. Netaji tried to break in and could not. Tonight it rains so hard that a sentry cannot see his own spear. Two litters stand ready at the gate. One will carry you. In the other sits Shiva Kashid, a barber who looks like you and who has asked to go. Reach the road to Vishalgad before morning.

> **What happened.** Shivaji got out of Panhala by night and left the fort to be given up later. He had about 600 men with him by the usual account, but Sarkar speaks of several thousand. Tradition remembers Shiva Kashid, who let himself be caught as Shivaji and was killed when the mistake was found. We cannot prove him from papers of the time, but his memorial stands at Panhala. Jauhar was suspected at Bijapur of having let the king go, and he fell from favour. The pursuit was already on the road.

#### 5. The Pass (the next morning)
- **Known:** Narrow pass on the way to Vishalgad, called Ghod Khind, later Pavan Khind; the Jedhe chronicle speaks of the pass of Gajapur. Baji Prabhu Deshpande held it with 300 men by tradition while Shivaji went on; Sarkar has about 700 dead. The Wikipedia page now has September 1660 and names Siddi Masud and Fazl Khan as leaders of the pursuit. The enemy came three times. Cannon from the fort told them that the king was safe. Sources: [Pavan Khind](https://en.wikipedia.org/wiki/Battle_of_Pavan_Khind), [Baji Prabhu Deshpande](https://en.wikipedia.org/wiki/Baji_Prabhu_Deshpande), Sarkar [104](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/104) (x).
- **Game:** You are Baji Prabhu. The pass is six tiles wide. Behind you, off the map, a line shows how far Shivaji still has to go. Win: the guns sound. Lose: ten enemies get past you.
- **Idea: win by staying.** You cannot win by killing: there is always another wave. The clock runs only while the pass is yours. After the guns you may stay or go; Baji Prabhu stays until then, however badly he is hurt.
- **Heroes:** Baji Prabhu. **Needs:** narrow pass (rock walls). All soldiers exist.

> **Opening.** You are Baji Prabhu Deshpande. Your king has ridden all night, and the horsemen of Bijapur are an hour behind. Here the road goes between two walls of rock, so narrow that five men can close it. Shivaji did not want to leave you. You told him to go. When he is safe in Vishalgad, the guns of the fort will fire. Until then nobody passes. There will be more of them than you can count. You need not count them.

> **What happened.** Baji Prabhu and most of his men died in the pass, and Shivaji reached Vishalgad. By tradition Baji Prabhu fell only when he had heard the guns. The number of 300 is traditional, and Sarkar gives a heavier loss. The day is usually given as 13 July 1660, though Sarkar's dates do not fit it well. In arms it was a victory for Bijapur, which gained the road and soon Panhala as well. What it wanted was the king, and he was gone. The pass was named Pavan Khind, the holy pass.

#### 6. Chakan (23 June to 14 August 1660)
- **Known:** At the same time a Mughal army of about 20,000 under Shaista Khan, the emperor's uncle, came to Pune. The small mud and stone fort of Chakan on the plain, held by Firangoji Narsala, kept it busy for some 55 days. Rain spoiled powder and trenches. A mine tore a tower open; the fight in the gap lasted two days. The Mughals lost 268 killed and 600 wounded. Sources: [Battle of Chakan](https://en.wikipedia.org/wiki/Battle_of_Chakan), Sarkar [109](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/109), [110](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/110) (x). The garrison is given as 320 or 600. The Wikipedia page speaks of four months, not two, and of a massacre of most of the garrison at the end; Sarkar has Firangoji leave with honour. This needs a third source.
- **Game:** You are Firangoji. A small square fort with a wet ditch. Win: hold for twelve minutes, then march out with at least a third of your men. Lose: Firangoji falls.
- **Idea: listen for the mine.** Dust rises from the ground where they dig. Send men to dig against them, or build a second wall behind the tower before it goes up. Heavy rain comes and goes: while it lasts, no gun fires on either side.
- **Heroes:** Firangoji Narsala. Opponent: Shaista Khan. **Needs:** cannon, matchlock, mine.

> **Opening.** While your king is shut in at Panhala, a second enemy has come from the north. The emperor's uncle, Shaista Khan, holds Pune, and on his way lies Chakan: a small fort on flat ground, with a ditch, a wall and you. You are Firangoji Narsala. You have a few hundred men, and he has twenty thousand. It is the rainy season, and wet powder does not burn. Nobody expects you to win. Make every day cost him something.

> **What happened.** Chakan held for nearly two months. Then a mine opened a tower, and after two days of fighting in the gap Firangoji gave up the fort. Shaista Khan had lost almost nine hundred men killed and wounded before one small place on the plain. Many of the garrison died in the last assault. By Sarkar's account the Khan honoured Firangoji and offered him a post in the emperor's army; he declined and was let go. Shaista Khan took no more forts that way for a time, and settled in Pune, in the house where Shivaji had grown up.

### Figures to be made (Campaign 1)

What is known of dress is little. A writer in the [Indian Antiquary, vol. 50](https://jainqq.org/explore/032542/282) says that we do not know what uniform Shivaji's foot wore, or whether they had one (x: read only in a search result; the site is blocked here). Portraits of Shivaji of about 1680 are in the [Rijksmuseum, RP-T-1972-25](https://www.rijksmuseum.nl/en/collection/object/RP-T-1972-25--2057e6862ac56723692de9508306979d), and in the [British Museum, 1974,0617,0.11.12](https://www.britishmuseum.org/collection/object/A_1974-0617-0-11-12) (x: museum pages not opened; look at the pictures before modelling). Grant Duff, *History of the Mahrattas* (1826), ch. 7, describes the foot soldier in short drawers half way down the thigh, a long narrow band tight round the loins, a turban, sometimes a cotton frock, with sword, shield and matchlock; and the horseman in tight breeches over the knee, a turban often tied under the chin, a quilted cotton frock, a waist cloth and the spear (x: a search excerpt; written about 150 years later). The figures follow him where the table says less. Weapons: [Maratha Army](https://en.wikipedia.org/wiki/Maratha_Army) names matchlocks, straight firangi swords, clubs, bows, spears and daggers. "Ours" below means imagined.

| Figure (key in `js/data.js`) | Chapters | From sources | Ours |
|---|---|---|---|
| Shivaji (`shivaji`) on foot; mounted for Kolhapur | 1 to 4 | Slim, pointed beard, turban with a jewelled crest, by the portraits of about 1680, when he was about fifty. In 1648 he was about eighteen, in 1659 not yet thirty | Younger face, short beard; long white coat, sash, straight sword, small round shield. Not the crown or royal parasol: he was crowned only in 1674. A second picture as a boy without a beard only if cheap |
| Mavala (`mavala`), the most needed | 1 to 6 | Foot soldier of the hill valleys of western Maharashtra; sword, spear | No uniform: undyed or earth-coloured cloth in several shades, short coat or bare chest, knee-length cloth, close turban, bare feet or sandals, small round shield, straight sword. No armour |
| Maratha light horseman (`marathahorse`) | 2, 3 | State horse (bargir) and men with their own horse (shiledar) | Small lean horse, lance and sword, turban, no armour, a rolled blanket and a bag behind the saddle |
| Horseman of Bijapur (`bijapurhorse`) | 2 to 5 | Bijapur's horse, thousands strong | May go on wearing the armoured `savar` |
| Baji Prabhu (`bajiprabhu`) | 4, 5 | Born about 1615, so about 45; served the Bandal family of Rohida before Shivaji | Broad, grey in the moustache. Tradition gives him a sword in each hand |
| Netaji Palkar (`netaji`), Kanhoji Jedhe (`kanhoji`), Moropant Pingle (`moropant`), Firangoji Narsala (`firangoji`) | 2; 2; 2; 6 | Offices only; no portrait of the time found | Stand-ins are good enough at first |
| Rustam Zaman (`rustamzaman`), Fazl Khan (`fazlkhan`) | 3; 2, 3 | Officers of Bijapur | Mounted, long coat, mail, conical helmet or Deccan turban. Dignified |
| Litter with two bearers (`litter`) | 4 | A litter belongs to the tradition of the escape from Panhala | Closed box on a pole, curtains, one lantern |
| Heap of stones ready to be rolled (`stoneheap`, building of one tile) | 1 | None that we could read; the stones are ours | Boulders held by two logs |

### Figures to be made (Campaign 2)

| Figure (key in `js/data.js`) | Chapter | From sources | Ours |
|---|---|---|---|
| Murar Baji (`murarbaji`), on foot | Purandar 1665 | Commander of the fort, of a family of clerks and officers (Deshpande) from Mahad; killed in the sortie. No portrait of the time found; the statue in the fort is modern | A man of about forty, lean and quick, so that nobody takes him for Baji Prabhu, who is broad and grey. Black moustache, close turban in deep red with a loose end down the neck, long white cotton coat tucked up at the waist for climbing, dark sash, tight breeches to the knee, bare calves, sandals. Straight sword in the right hand, small round black shield on the left arm, dagger in the sash. No armour, no jewel. Death: he sinks on one knee and falls forward, no arrow shown |
| Diler Khan (`dilerkhan`), mounted archer | Purandar 1665 | Afghan (Daudzai) from near Peshawar, a general of the emperor; a portrait of about 1686 is on his page (x: not opened) | May go on wearing the horse archer. If made: strong build, full beard, long coat over mail, turban, bow in hand, quiver at the belt, bay horse |
| Shaista Khan (`shaistakhan`), on foot | Pune 1663 | Born 1600, so past sixty; uncle of the emperor, one of the richest men of the empire. Portraits of the time exist (his page shows one; not opened) | Wears the guardsman for now. An old man out of bed: white beard, thin white night coat to the calf, small cap instead of a turban, barefoot, a sword snatched up; no armour, no jewels |
| Prataprao Gujar (`prataprao`), mounted | Surat road 1670, Salher 1672, Umrani and Nesari | General of the horse; killed at Nesari on 24 February 1674. No portrait or description of his dress found | Orange quilted coat, white turban with a white plume, big moustache, dark horse, spear and sabre |
| Daud Khan Qureshi (`daudkhan`), mounted | Surat road 1670 | A general of the emperor. No portrait found | An older man: full grey beard, red-brown coat with steel plates, cream turban with a black plume, mace, armoured grey horse |
| Ikhlas Khan (`ikhlaskhan`), mounted | Surat road 1670, Salher 1672 | A young officer who led the van in 1670 and was wounded; captured at Salher. No portrait found | Pale turquoise coat, mail, spiked helmet, lance with a flag, chestnut horse |
| Suryaji Kakde (`suryajikakde`), on foot | Salher 1672 | One of Shivaji's captains, killed at Salher. No portrait found | Brick-red padded coat, spear and shield |
| Kondaji Farzand (`kondaji`), on foot | Panhala 1673 | Took the fort with about sixty men and trumpets, by the Maratha accounts | Short night-blue coat, straight sword, shield, a brass trumpet on his back |
| Annaji Datto (`annajidatto`), on foot | Panhala 1673 | A minister of Shivaji; his part in winning the fort rests on the same weak sources as the chapter. No portrait found | Long mustard coat, shawl, white turban, grey moustache, sabre, account books in the sash |
| Commander of Panhala (`killedar`), on foot | Panhala 1673 | Killed in the fight; his name is not told | Mail over a long ivory coat with a red border, gilded helmet with a spike, dark beard, sabre, round shield |
| Bahlol Khan (`bahlolkhan`), mounted | Umrani and Nesari, Ponda | An Afghan general of Bijapur, met in both battles. No portrait found | About 46, broad, full black beard; plum coat under gilded mail, sand-coloured turban, lance with a flag, dark shield, chestnut horse |
| Hambirrao Mohite (`hambirrao`), mounted | Umrani and Nesari | Followed Prataprao as general of the horse. No portrait of his time found | About 42, broad, big moustache; ivory coat with a crimson border under mail, saffron turban with a white plume, straight sword, dappled grey horse |
| Anandrao (`anandrao`), mounted | Umrani and Nesari | Rode at Prataprao's side and kept the army together. No portrait found | About 30, slim; blue quilted coat, ochre turban, spear and sabre, dark bay horse |
| Chhatrapati Shivaji Maharaj as crowned king (`shivajiraja`), on foot | Ponda 1675 | Face and turban as `shivaji`, after the portrait in the British Museum | Cloth of gold with a wine-red border, gold plate with stones and pearls on the turban. No crown from another land, no sacred sign |
| Muhammad Khan (`muhammadkhan`), on foot | Ponda 1675 | Held Ponda for Bijapur and was spared. No portrait found | About 56, grey beard; dark green quilted coat, pale turban, steel on the forearms, sabre, the keys of the fort at his belt |
| Man with an axe (`axeman`) | Ponda 1675 | Trees were felled across the mountain road | Short olive coat, turban of the owner's colour, axe, a coil of rope |
| Miner (`miner`) | Ponda 1675 | That the walls were mined is told | Bare breast, earth-coloured hip cloth, turban of the owner's colour, pick, a basket on his back |
| Trumpeter (`trumpeter`) | Panhala 1673 | Trumpets on all sides; the tutari ([Sringa](https://en.wikipedia.org/wiki/Sringa)) is an old horn of war | A Mavala in an ochre coat with a brass horn bent like a C. His blow is the call |
| Camel gun (`camelgun`) | Salher 1672 | A small gun hinged on a metal fork on the saddle; the camel was put on its knees to fire ([Zamburak](https://en.wikipedia.org/wiki/Zamburak)) | Shape of saddle and gun, the gunner's dark blue coat. When the gun is lost the camel kneels down and rests; it is never hurt |
| Pack ox (`packload`) | Surat road 1670 | Oxen carried goods in trains; the loads of 1670 are not described | Grey ox, two side bales and one on top, a cloth of the owner's colour, a bell. It is never harmed |

### Campaign 2: The Storm

#### 7. Umberkhind (early February 1661)
- **Known:** Kartalab Khan marched down to the coast through a forest pass with a column given as 20,000 men, a number to doubt. Shivaji had about 1,000 above and before him. No water in the pass. Rai Bagan, a noblewoman of Berar who commanded troops for the Mughals, advised Kartalab Khan to give up, and the column was let go against its baggage. Date 2 or 3 February in most accounts, mid-January in one chronicle. The Wikipedia page is gone; sources: [Shivaji](https://en.wikipedia.org/wiki/Shivaji), [Rai Bagan](https://en.wikipedia.org/wiki/Rai_Bagan), [Chanakya Forum](https://chanakyaforum.com/a-guerilla-victory-at-umberkhind) (x), [maayboli](https://www.maayboli.com/arch/1/shivaji/umberkhind.shtml) (x).
- **Game:** A long column winds through the forest. You have few men and cannot beat it. Win: Kartalab Khan asks for terms. Lose: Shivaji falls, or the head of the column gets out at the far end.
- **Idea: win without a massacre.** The enemy has a bar of courage. Blocking both ends, holding the only spring and striking from many sides lower it; dead men lower it only a little. At zero Rai Bagan rides out and asks for terms. If you accept, the chapter ends in your best result.
- **Heroes:** Shivaji. Opponents: Kartalab Khan, Rai Bagan (never killed; she cannot be harmed). **Needs:** Mavala foot, spring.

- **As built** (`js/missions/shivaji_umber.js`): the column walks into the gorge in five parts; the player gives the sign. Barrier, pool and way back, each held by five men, wear down its courage; carts taken and blows from many sides help. A sign given too early slows everything, because help is near. At zero Rai Bagan rides out and the player accepts her terms. Ten soldiers out at the lower end, or three quarters of the own men lost, or eleven minutes: lost. Kartalab Khan and she cannot be killed.

> **Opening.** Kartalab Khan wants to surprise you on the coast. So he has taken the short road, a path under old trees where two men can hardly walk side by side. He has many thousands in there, with carts and treasure, and no water. You have about a thousand, and you were here first. With him rides Rai Bagan, a lady who commands her own soldiers and who warned him. Close both ends of the path. Then wait until he listens to her.

> **What happened.** Kartalab Khan was caught in the pass and could go neither on nor back. On the advice of Rai Bagan he asked for terms. Shivaji let the army go, against its goods and treasure. How many died is not known. The numbers in modern accounts, twenty or thirty thousand against one thousand, come from the winning side. A poem from Shivaji's own court praises Rai Bagan, his enemy, as a royal tigress. It was among the cheapest victories of his life, and one of the most complete.

#### 8. The House in Pune (night of 5 April 1663)
- **Known:** Shaista Khan lived in the Lal Mahal in Pune inside a great camp. Shivaji entered with a few hundred men, broke through a kitchen wall and reached his rooms. Shaista Khan lost fingers and escaped; his son Abul Fath was killed. **Women and servants of the house were killed too**, in the dark. Jaswant Singh of Marwar, a Rajput ally of the Mughals, lay nearby and was suspected. Sources: [Shivaji](https://en.wikipedia.org/wiki/Shivaji), Sarkar [112](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/112), [114](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/114), [115](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/115) (x).
- **Game:** Twelve men, a dark town, no building. Win: reach Shaista Khan's room, drive him out, and leave by the south road with Shivaji and four men. Lose: Shivaji falls, or an unarmed person is killed.
- **Idea: quiet.** Guards see in a circle of lamplight. Lamps can be put out. After the first shout the whole camp wakes in ninety seconds. On your way out, torches tied to the horns of oxen can lead the pursuit up the wrong hill; that trick is **tradition (m)**.
- **Heroes:** Shivaji, Chimnaji Bapuji. **Needs:** lamp light; night exists. In our chapter the servants have left the rooms before the fight, and the ending says that the truth was worse.

> **Opening.** For three years Shaista Khan has lived in your own house in Pune, with a great army around it. You know every door there. Tonight there is a feast, and people come and go. Four hundred of your men have walked into the town in small groups. You take a few of them to the kitchen wall. Look out for the lamps. Touch nobody who carries no weapon. Find the Khan, frighten him out of the Deccan, and be gone before the camp wakes.

> **What happened.** Shivaji reached the Khan's rooms. Shaista Khan escaped through the dark with the loss of some fingers, but his son Abul Fath was killed. So were guards, and in the confusion also women and servants of the household. Our battle leaves them out; the real night did not. The Marathas got away with small losses. The emperor was ashamed and angry, and moved his uncle to Bengal. In January 1664 Shivaji plundered the port of Surat, where many townspeople suffered badly. Aurangzeb now sent his best general.
- **As built** (js/missions/shivaji_pune.js, `pune`; ground and town: docs/places/pune.md): the wedding walks to the square with its lamps, and the first band walks along unasked; two more bands come through dark lanes. At midnight the lamps go home. A watchman sees six tiles where there is light and under three in the dark, never through a house; after some seconds he cries out. Three men open the bricked window in 15 s. The servants run out when they are told to; if nobody tells them, they run between the blades and the night is lost. The Khan is up after about 20 s and makes for the window; struck once hard, he is gone. Riders shut the main street in the west. Win: the Khan is hit, Shivaji and 10, 12 or 14 men are out. The game is lost if he reaches his camp unhurt, at an unarmed person's harm, or if Shivaji falls.
- **Free:** the bands' numbers, the rounds, lamps that can be put out, the riders. **Wordings re-read:** [Shivaji](https://en.wikipedia.org/wiki/Shivaji) (400 men, three fingers, son, several wives, servants and soldiers killed), [Shaista Khan](https://en.wikipedia.org/wiki/Shaista_Khan) (wedding procession, labourers, soldiers of Maratha generals), [Lal Mahal](https://en.wikipedia.org/wiki/Lal_Mahal) (four fingers; the exact place unknown).

#### 9. Purandar again (31 March to 11 June 1665)
- **Known:** Jai Singh of Amber with 12,000 to 15,000 men, and Dilir Khan. They took the lower fort Vajragad first, then the outer towers of Purandar. Murar Baji went out with 700 men straight at Dilir Khan, who offered him his life; he refused and was killed. The garrison still held. Shivaji came to terms on 11 June: 23 forts given up, 12 kept. Sources: [Siege of Purandar](https://en.wikipedia.org/wiki/Battle_of_Purandar), [Treaty of Purandar](https://en.wikipedia.org/wiki/Treaty_of_Purandar_(1665)), Sarkar [155](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/155), [161](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/161) (x).
- **Read again in December 2026 (raw pages):** [Battle of Purandar](https://en.wikipedia.org/wiki/Battle_of_Purandar): 31 March to 11 June, 12,000 men, all attempts to relieve the fort beaten off, Kirat Singh and Diler Khan told to attack while Shivaji was in the camp. [Jai Singh I](https://en.wikipedia.org/wiki/Jai_Singh_I): 14,000 men; spared prisoners and rewarded the brave (after Sarkar). [Diler Khan](https://en.wikipedia.org/wiki/Diler_Khan): Vajragad taken 13 April, Murar Baji killed 16 May by Diler Khan's arrow. [Murarbaji](https://en.wikipedia.org/wiki/Murarbaji): 700 Mavale against Diler Khan (after Sarkar). [Treaty](https://en.wikipedia.org/wiki/Treaty_of_Purandar_(1665)): 7,000 people came out, 4,000 of them soldiers. Not on these pages: that Diler Khan offered Murar Baji his life. The chapter leaves it out.
- **As built** (js/missions/shivaji_storm.js, `purandar1665`): 73 days in nine minutes. Vajragad first, then three guns before the wall; one great sortie that dazes the guards for 15 s; two men nail a gun up in 4 s, silent for 110 s; two dumb guns put off the next storm; the more wall has fallen, the more men come. If Murar Baji falls, the garrison fights on.
- **Game:** You are Murar Baji. A twin fort: Vajragad below, Purandar above. If Vajragad falls, guns are brought up there. Win: the upper fort still stands after fifteen minutes. Lose: the upper fort falls.
- **Idea: what is your sally worth?** Once, you can lead the great sortie. It stops all enemy work for three minutes, and Murar Baji will hardly come back. Too early, and the enemy recovers. Never, and the towers fall. The same hill as in Chapter 1, so that the player sees what guns have changed.
- **Heroes:** Murar Baji. Opponents: Jai Singh, Dilir Khan. **Needs:** cannon, matchlocks, wooden siege tower.

> **Opening.** This is the hill where it began. Then, a few stones were enough. Now Jai Singh of Amber has come, an old and clever Rajput who has never lost patience in his life, and beside him Dilir Khan with his Afghans and the heavy guns. They want the small fort first. From there they can reach the great one. You are Murar Baji, and the garrison is yours. Your king is talking to Jai Singh. Every day you hold makes his words weigh more.

> **What happened.** This was a defeat. Vajragad fell, then the outer towers. Murar Baji led 700 men out against Dilir Khan's camp. Dilir Khan admired him and offered him his life. He went on and was killed by an arrow, and the garrison fought on without him. To save his people from more ruin Shivaji came to Jai Singh and gave up 23 forts. He went to Agra in 1666, was held there, and escaped. Jai Singh, who had promised his safety, lost the emperor's trust. He died in 1667.

### Campaign 3: The Crown

#### 10. Sinhagad (night of 4 February 1670)
- **Known:** The fort Kondhana above a cliff, held for the Mughals by Uday Bhan, a Rajput. Tanaji Malusare climbed in by night with rope ladders and about 300 men **(m)**; others say 1,000. Both commanders were killed in the fight; Tanaji's brother Suryaji finished it. The best-known details come from a **ballad** of uncertain date. The climbing lizard is legend, and the name Sinhagad is older than the battle. Sources: [Battle of Sinhagad](https://en.wikipedia.org/wiki/Battle_of_Sinhagad), [Tanaji Malusare](https://en.wikipedia.org/wiki/Tanaji_Malusare), [index of Sarkar's book](https://ir.nbu.ac.in/bitstream/123456789/2357/1/24726.pdf) (x).
- **Game:** Night. A cliff on the west side, gate on the east. Tanaji climbs with a dozen men; Suryaji waits outside with sixty. Win: the fort is yours. Lose: both brothers fall.
- **Idea: open the gate from inside.** You begin with two forces that cannot reach each other. The ropes carry one man every few seconds and break once. If Tanaji falls, your men waver; bring Suryaji to them and they stand again.
- **Heroes:** Tanaji, Suryaji. Opponent: Uday Bhan. **Needs:** cliff with ropes.

- **As built** (`js/missions/shivaji_sinha.js`): one man goes up the rope every two seconds, and it breaks at the sixteenth for forty seconds. A watch with lamps sees whoever comes too near; then the garrison wakes, one man after the other. Three men or more at the gate, and more than the enemy has there, open it for Suryaji. If Tanaji falls, his men waver until his brother stands among them. When the gate is open, the rest of the garrison falls back to the hall: a pause to draw breath and to wait for the men at the rope, then the last stand of Uday Bhan. While his men stand before him few blows reach him; wounded, he steps back to the door and the last men of his house come out. Won when the gate is open, Uday Bhan has fallen and less than a third of the garrison is left: the rest lay down their arms.

> **Opening.** You are Tanaji Malusare, a friend of the king since you were boys. He has decided to take back what the treaty cost him, and he begins with Kondhana, the strongest. On three sides the rock falls straight down. That is why nobody watches it. Uday Bhan commands inside, a Rajput who has never been surprised. You will go up by rope in the dark. Your brother Suryaji waits below the gate with the rest. Get to the gate and let him in.

> **What happened.** The fort was taken that night, and both commanders were killed. When the news came, Shivaji is said to have spoken of the fort that was won and the lion that was lost. That sentence and most of what everybody knows about the night come from a ballad sung later. That Tanaji and Uday Bhan both died there is not in doubt. In the months that followed, Shivaji's men won back most of the forts given up in 1665. In October he plundered Surat a second time.

#### 11. The Road from Surat (October 1670)
- **Known:** Shivaji came back with the loot of the second Surat raid. Daud Khan Qureshi barred the road between Vani and Dindori. He had fewer than 2,000 men with him, by the eyewitness Bhimsen, and the Marathas many more. His young officer Ikhlas Khan charged before the line was formed and was wounded. Mughal guns saved them. The Marathas got home with their goods. 17 October 1670 by the Jedhe chronology and Sarkar's edition of 1929. The figure of 3,000 Mughal dead is unproven. Sources: [Shivaji](https://en.wikipedia.org/wiki/Shivaji), Sarkar [225](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/225), [227](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/227) (x).
- **Game:** A train of thirty pack oxen must cross the map from north to south. Small enemy bodies come one after another as they arrive. Win: twenty oxen reach the pass. Lose: Shivaji falls, or eleven are lost.
- **Idea: the slow train and the fast army.** Your riders can fight only within a short way of the oxen, or the train stops. The enemy has a small gun camp: leave it alone, and it will not move.
- **Heroes:** Shivaji, Prataprao Gujar. **Needs:** light horse, pack oxen. Never show the loot as a joke: the opening says where it comes from.

- **As built** (`js/missions/shivaji_road.js`, December 2026): thirty loads in three parts, one behind the other. A part goes on only while four riders are beside it and nobody attacks it; riders who stand idle beside it ride along by themselves, and those who are hurt recover there. All fifty riders begin at the head, so whoever does nothing loses the rest of the train. Bands of tired horsemen come one after another, each at another part, from the east or from behind. Whoever stands alone with a load for three seconds leads it away; it comes back when its thief is beaten. A band that has lost more than half turns round. Daud Khan stands with two guns beside the road. The second half begins at the pass: it is narrow, the loads go through two by two, and after thirteen of them Daud Khan comes himself with all he has left, as at noon in Bhimsen's account; the riders who took the first loads home come back to help. The guns do not move. Win: no load is left on the road and at least twenty are in the hills. Lose: Shivaji Maharaj falls, eleven loads are lost, or evening comes (17 minutes). About nine minutes at Standard.

> **Opening.** You come from Surat. The merchants there will not forget it, and it is nothing to be proud of; but the treasure will pay for your forts. Now it moves on the backs of oxen, slowly, through open country. Daud Khan has marched all night and stands across your road near Dindori. He is brave, and he has guns, but his men are tired and strung out for miles. You do not have to destroy him. Keep him busy until the last ox is in the hills.

> **What happened.** The convoy came home. Daud Khan's men fought hard, his guns kept the Marathas at a distance, and he drew back to Nasik the next day. The Mughal officer Bhimsen was there and wrote it down. By his account the emperor's side was badly outnumbered. Later Maratha accounts turn it round. It was one of Shivaji's few successes in open battle against a Mughal field army. The plunder that he protected had been taken from ordinary traders and townspeople, and that belongs to the story as well.

#### 12. Salher (early 1672)
- **Known:** A Mughal army under Ikhlas Khan and others besieged the fort of Salher in Baglan. Moropant Pingle came with infantry, Prataprao Gujar with horse. The besiegers' camp was overrun and commanders captured. Suryaji Kakde fell. Numbers from 12,000 to 40,000 on each side, and 10,000 dead on each side, are all doubtful. That the horse pretended to flee comes from Maratha accounts. The Wikipedia page is gone; sources: [Prataprao Gujar](https://en.wikipedia.org/wiki/Prataprao_Gujar), [Moropant Pingle](https://en.wikipedia.org/wiki/Moropant_Trimbak_Pingle), Sarkar [236](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/236), [237](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/237) (x), [Vajiram](https://vajiramandravi.com/current-affairs/battle-of-salher/) (x).
- **Game:** The fort is yours and hungry. Two armies come to help from two sides: horse from the west, foot from the east. Win: the siege camp is taken. Lose: the fort falls, or either captain.
- **Idea: two armies, one minute.** Let the horse ride up, fight and turn away, and the enemy's horse will follow. When it is gone, the foot must reach the camp before it returns. If both of your armies strike within one minute of each other, the enemy breaks.
- **Heroes:** Moropant Pingle, Prataprao Gujar, Suryaji Kakde. **Needs:** cannon, camel gun, light horse.

- **As built** (`js/missions/shivaji_salher.js`, December 2026): Prataprao Gujar with 26 riders in the west, Moropant Pingle and Suryaji Kakde with 36 on foot in the eastern woods. The enemy's horse stands in three bodies on three sides of the camp. A body that sees four riders gives chase; far from the camp its horses are tired and it rests for a while (140 seconds at Standard). When all three are away, both armies strike; within a minute of each other means that the guard loses heart. Then the second half: the camp must be held while rice is loaded, and the beaten riders come back five times, at the end from two sides. Then the post at the foot of the fort's path must fall, the garrison comes down to help, and four of six carts must reach the gate. Lose: hunger in the fort (15 minutes at Standard), Prataprao or Moropant falls, or fewer than twelve are left. Eight to nine minutes at Standard for a practised player.

> **Opening.** Salher is the highest fort you own, and a large Mughal army lies around it. Your king has written to two men. Prataprao comes from the west with the horse. Moropant comes from the east with the foot, and he is a minister as well as a soldier. Neither is strong enough alone. The enemy has fine cavalry that cannot bear to see anyone run away. Let Prataprao run away. Then come together at the camp, both at the same moment.

> **What happened.** The besieging army was beaten and several of its leaders were captured. Historians see in it a turning point: Shivaji's men had beaten a large Mughal army in the open field. Suryaji Kakde, one of his captains, was killed by the shot of a camel gun. How large the armies were, we do not know. The numbers given are round and large and come from the victors. Even the date shifts between January and February. Mulher, the neighbouring fort, fell soon after. The Mughals did not come back in such strength while Shivaji lived.

#### 13. Sixty Men (night of 6 March 1673)
- **Known:** Panhala, lost in 1660, was taken back by Kondaji Farzand with about sixty men, who climbed the rock and blew trumpets on all sides. The garrison thought an army was inside. Shivaji came on 9 March. Sources: [draft on the siege](https://wiki.riteme.site/wiki/Draft:Siege_of_Panhala_(1673)) (x), [Sahasa](https://sahasa.in/2021/07/09/on-the-history-trail-fort-of-panhala-retaken-by-chhatrapati-shivaji-maharaj) (x). No standing Wikipedia page. **Weak.**
- **Game:** Very short, about six minutes. Night, a large fort, a garrison of a hundred, and your sixty (fifteen in the game). Win: the commander falls or the garrison runs. Lose: Kondaji falls.
- **Idea: sound.** Four trumpeters. Each trumpet makes all guards in its circle believe that they are surrounded, so they run towards the gate. Two at the same spot do nothing. It is a puzzle of places, not of strength.
- **Heroes:** Kondaji Farzand, Annaji Datto. **Needs:** trumpeter, cliff with ropes.

- **As built** (`js/missions/shivaji_sixty.js`, December 2026): Kondaji Farzand, sixteen men and four trumpeters go up the eastern cliff one by one. Six groups of houses hold the garrison, three pairs with lamps go round. A button sounds all trumpets at once. At least three must stand apart from one another (9 tiles), and none may sound twice from the same spot. Whoever sleeps within 12 tiles of a good trumpet runs to the gate; the rest wake up and come together with swords. The frightened crowd stays at the gate for a while (75 seconds at Standard) and then begins to count; each new sounding near it drives a part of it out of the narrow gate. The commander comes out after the first sounding and looks for Kondaji. Win: the commander has fallen and few are left; then the signal burns and Annaji Datto comes in. Lose: Kondaji falls, fewer than four are left, or morning comes (12 minutes). About five minutes for a practised player.

> **Opening.** Panhala. You left it once by night, in the rain, with half an army behind you. Kondaji Farzand has asked for it. You offered him as many men as he liked. He said that sixty would do, and four trumpets. The garrison is much larger, but it is asleep, and in the dark no one can count. When the trumpets sound on every side at once, a man in his bed hears ten thousand soldiers. Go up by the steep side.

> **What happened.** Kondaji Farzand took Panhala with a handful of men. The commander was killed in the fight, and the garrison fled or gave in. So the story is told in the Maratha accounts, and nothing in them is impossible, but no witness from the other side is known to us. Shivaji came a few days later to see his fort. Bijapur could not leave the matter there. It sent Bahlol Khan, a general of Afghan family, to win Panhala back. What came of that is the next chapter.

#### 14. The Lake and the Seven (April 1673 and 24 February 1674)
- **Known:** At Umrani, Prataprao Gujar with 10,000 to 15,000 horse cut Bahlol Khan's 12,000 off from the water in the April heat. He let him go against a promise. Shivaji reproached him sharply. In February 1674 at Nesari, Prataprao rode at the same enemy with six companions, and all seven died. Sarkar wonders whether the first fight was not later in 1673, and doubts the place of the second. That it was exactly seven has one letter of the time behind it, and tradition. Sources: [Battle of Umrani](https://en.wikipedia.org/wiki/Battle_of_Umrani), [Prataprao Gujar](https://en.wikipedia.org/wiki/Prataprao_Gujar), Sarkar [249](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/249), [250](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/250), [251](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/251) (x).
- **Game:** Two parts. *The lake:* hold the only water for eight minutes; the enemy grows weaker and in the end offers a truce. You may take it or refuse. *The seven:* Prataprao rides out whatever you do. You take over his army as Hambirrao, with shaken men, and must keep it together. Win: Bahlol Khan's advance is stopped. Lose: your army runs.
- **Idea: the choice does not save him.** Whether you took the truce changes how strong Bahlol Khan is in the second part. It does not change the ride. The player can only decide what follows from it.
- **As built** (`js/missions/shivaji_umrani.js`, `umrani`, December 2026; ground: docs/places/umrani.md): three waters in a dry stream. Ten bodies of the enemy ride for one of them, often for the one that is watched least, and each is weaker than the last because the sun is on them; when 18 of them have drunk (Easy 26, Hard 15) the day is lost. The player's own horses get thirsty too, in less than three minutes, and lose strength; a button sends the thirsty to the nearest water and back to their place. In the evening the truce, by button. Whoever refuses it must stand against a breakout at sunset, and Bahlol Khan comes back weaker by every man he lost there. At Nesari Prataprao rides out by himself. Then every man has courage of his own: it sinks where the enemy is and rises near Hambirrao Mohite; without any he runs for the road to Panhala and turns round only when Hambirrao rides up or calls (button, every 26 s). Five bodies come, the last three also round the western hill. Practice player: Standard 7 of 8, Easy 3 of 3, Hard 3 of 6, about ten minutes; idle, charging the camp, or staying behind and silent lose.
- **Heroes:** Prataprao, then Hambirrao Mohite. **Needs:** light horse; water that belongs to a side.

> **Opening.** You are Prataprao Gujar, first general of the king. Bahlol Khan has marched all day in the April sun with twelve thousand men, and the only lake for miles lies behind your horses. You do not need to charge him. The sun will do it. Stand between him and the water. By evening he will send someone to talk. Think well about what you answer. Your king is not a gentle reader of letters, and you will have to write to him.

> **What happened.** Prataprao let Bahlol Khan go, and Bahlol Khan came back. Shivaji's letter was so bitter that in February 1674 Prataprao charged the enemy with six horsemen, without waiting for his army. All seven were killed. The Marathas have remembered them ever since. As a soldier he had thrown away his own life and six others. Shivaji grieved, cared for the family and married his son to Prataprao's daughter. Hambirrao Mohite took over the army. On 6 June 1674 Shivaji was crowned at Raigad.

### Campaign 4: The Far Roads

#### 15. Ponda (April and May 1675)
- **Known:** Bijapur's fort near Goa, held by Muhammad Khan. Shivaji came with 2,000 horse and 7,000 foot. 500 ladders, and gold bracelets for the first men up, are told as legend and partly by Sarkar. Trees were felled across the mountain road, so that Bahlol Khan's relief came no farther than Miraj. The fort fell on 6 or about 16 May. **Most of the garrison was killed.** Sources: [Siege of Ponda](https://en.wikipedia.org/wiki/Siege_of_Ponda_(1675)), Sarkar [308](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/308), [310](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/310) (x).
- **Game:** For once you are the besieger. Win: take the fort within fifteen minutes. Lose: the relief army arrives, or Shivaji falls.
- **Idea: two clocks.** Woodcutters fell trees across the road and buy time. Ladder makers cost the same wood. Every tree you put on the road is a ladder you do not have.
- **Heroes:** Shivaji. Opponent: Muhammad Khan. **Needs:** ladders, felled trees on a road. Enemies who give up are spared in the game; the ending says that it was otherwise.

> **Opening.** You are a crowned king now, and for the first time you come to a siege with everything a siege needs. Ponda guards the road to Goa. Muhammad Khan commands there and has food for months. You have ladders, miners, and a goldsmith's box: five hundred bracelets for the first men on the wall, so people say. Bahlol Khan is coming over the mountains to help the fort. There are many trees along his road, and you have axes. Do not run out of wood.

> **What happened.** Ponda fell in May 1675 after about a month, and the coast down to the south became Shivaji's. The relief army never crossed the hills, because the road was blocked with felled trees. The end was ugly. When the walls were taken, most of the garrison was put to the sword. Only a few, among them Muhammad Khan, were spared. In our battle men who yielded lived. During the siege Maratha riders also robbed villages in Portuguese Goa, and the Portuguese quietly tried to supply the fort.

#### 16. Vellore (May 1677 to August 1678)
- **Known:** In 1677 Shivaji went far south, allied with Golconda, with perhaps 30,000 horse and 40,000 foot. Jinji opened its gates. Sher Khan Lodi was beaten. Vellore, with a deep wet ditch, was held by Abdullah Khan for 14 months; the Marathas built two small forts on a hill beside it and shot down into it. It gave up in August 1678, when Shivaji had long gone home. Sources: [Sajra and Gojra Forts](https://en.wikipedia.org/wiki/Sajra_and_Gojra_Forts) (x), Sarkar [360](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/360), [362](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/362), [368](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/368) (x).
- **Game:** You command the siege for the absent king. The ditch cannot be crossed. Win: Abdullah Khan gives up. Lose: your camp is destroyed, or your food is gone.
- **Idea: build your own fort against theirs.** You must feed an army for a long time in a strange land, with farms and carts, and raise two small forts on the hill, tower by tower, under fire. The real fight is to keep the camp alive.
- **Heroes:** none famous; Shivaji appears in the first scene. **Needs:** cannon, hill, wet ditch.

> **Opening.** You are a thousand kilometres from home. The great fort of Jinji has opened its gates, and the king rides on. He leaves you the hard one. Vellore stands in a ditch full of deep water, and Abdullah Khan does not mean to give it back. You cannot climb it. But there is a hill beside it, and from the hill one can look over the wall. Build there. Plant fields as well. This will take longer than one harvest.

> **What happened.** Vellore held out for fourteen months. Abdullah Khan gave it up only in August 1678, when no help came from anywhere. Jinji and Vellore proved their worth twelve years later: when the Mughals had taken nearly all of Shivaji's country, his son Rajaram found shelter in Jinji and held out there for years. The southern war had cost the local people dearly, for the army lived on what it took from them. Shivaji himself had left in November 1677.

#### 17. Khanderi (August 1679 to January 1680)
- **Known:** Shivaji's men under Maynak Bhandari landed on the small island of Khanderi off Bombay and built a fort. The English sent ships; on 19 September they lost men in an attack, on 18 October their larger ships drove back the many small Maratha boats. The Siddi of Janjira came too and fortified the next island. The English gave up in January 1680. The admiral was Daulat Khan. Sources: [Khanderi](https://en.wikipedia.org/wiki/Khanderi), Sarkar [334](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/334), [336](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/336), [339](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/339) (x).
- **Game:** An island with half a wall. Boats bring stone and food from the shore each night. Win: the wall is finished and stands for three minutes. Lose: the island is taken, or no boat can come any more.
- **Idea: many small, few large.** English ships shoot far, but need wind and deep water. Your boats are weak, fast and can row in the calm. Each few minutes the wind falls: that is your time to cross.
- **Heroes:** Maynak Bhandari, Daulat Khan. **Needs:** boats, sea, ships' guns. Last to be built.

> **Opening.** Off Bombay lies a rock called Khanderi, with nothing on it but bushes. Whoever holds it can see every ship that goes in or out. The English say that it is theirs. You are Maynak Bhandari, and you have landed with a few hundred men, some small guns and a great deal of stone. By day the English ships lie around you. Daulat Khan's boats must reach you over a mile of water. Build the wall before they learn how to stop them.

> **What happened.** The island stayed in Maratha hands. The English lost their first attack in September 1679. In October their ship Revenge and a few others scattered a far larger number of small boats, but they could not stop the supplies for long. The Siddi of Janjira, an old enemy of Shivaji, then came to besiege the island as well, and the English found him as awkward as the Marathas. In January 1680 they made peace over it. A fort still stands on Khanderi, with a lighthouse.

#### 18. The Last Ride (November 1679)
- **Known:** Coming back from a raid on Jalna with a large train, Shivaji was caught near Sangamner by Ranmast Khan. Sidhoji Nimbalkar held the rear with 5,000 men and died with some 2,000. More Mughals came. Shivaji got away by hill paths known to his chief scout Bahirji Naik, with about 500 men; most of the goods were lost. **Nearly one source:** Sarkar [398](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/398), [399](https://kwx.liehendr.com/content/wikisource_en_all_maxi_2022-09/A/Page%3AShivaji_and_His_Times.djvu/399) (x); short mention in [Shivaji](https://en.wikipedia.org/wiki/Shivaji). Bahirji's part is tradition.
- **Game:** The map is dark except where your men stand. Win: Shivaji and ten men reach the fort of Pattagad. Lose: he falls.
- **Idea: what can you leave behind?** The train slows you down. You can drop it piece by piece; each load holds up the pursuers for a while. Bahirji sees farther than all the others and finds the paths. The rear guard can win time, but it does not come back.
- **Heroes:** Shivaji, Sidhoji Nimbalkar, Bahirji Naik. **Needs:** light horse, fog of night.

> **Opening.** You are nearly fifty, and you have been in the saddle for thirty-five years. This time it has gone wrong. The oxen are too slow, and Ranmast Khan has come up with your rear. Sidhoji Nimbalkar has turned his men round to face him, without waiting to be asked. More horsemen are on their way from Aurangabad. Bahirji Naik, who has been your eyes since you were young, knows a path. It is not a path for oxen. Decide what you can do without.

> **What happened.** Sidhoji Nimbalkar held for some days and was killed with about 2,000 men. Shivaji reached safety with a few hundred riders and lost most of what he had taken at Jalna. It was his last campaign. He died at Raigad in early April 1680, about fifty years old, of an illness; rumours of poison have never been proven. He left a kingdom, some hundreds of forts, a fleet, and two sons with quarrelling friends. In 1681 Aurangzeb came south with his whole army. He never went home.

## 7. Other campaigns worked out chapter by chapter

Shorter than the two above. Each chapter still has its idea, its opening and its true ending. The same source notes hold.

### Prithviraj (Chauhan of Ajmer, died 1192). Kila Age

**All four chapters are made** (`js/missions/prithviraj.js`, `prithviraj_early.js`, `prithviraj_last.js`; tests `tools/tests/prithviraj*`, chapter 3 `tarain.mjs`). Much of what India tells of him (the elopement with Samyogita, seventeen victories, the blind archer who shoots Ghori) comes from the *Prithviraj Raso*, a poem written down centuries later. None of that enters the game as fact. Read again on 24 December 2026: Wikipedia on [Prithviraj Chauhan](https://en.wikipedia.org/wiki/Prithviraj_Chauhan), [Paramardi](https://en.wikipedia.org/wiki/Paramardi), [Alha](https://en.wikipedia.org/wiki/Alha), [First](https://en.wikipedia.org/wiki/First_Battle_of_Tarain) and [Second Battle of Tarain](https://en.wikipedia.org/wiki/Second_Battle_of_Tarain); [Skanda](https://en.wikipedia.org/wiki/Skanda_(general)) only as an extract (x). The books they name (D. Sharma, C. Talbot, K. A. Nizami and others) were not seen by us.

Not played: the war with Gujarat before 1187, of which only a treaty is sure, and a night attack on Abu that failed by the account of his enemy's court.

#### 1. The Cousin (about 1180), `gudapura`
- **Known:** His cousin Nagarjuna rebelled and took the fort of Gudapura (possibly Gurgaon). Prithviraj besieged it with foot, camels, horse and elephants. Nagarjuna fled; Devabhata, possibly his general, held on and lost. Nagarjuna's wife, mother and followers were captured. **One source**, *Prithviraja Vijaya*, a praise poem of his own court, which boasts of a garland of heads at the gate of Ajmer. He became king in 1177 at about 11 (born about 1166, by calculation), under his mother and her council. Kadambavasa was his first minister and credited with the early victories; Bhuvanaikamalla, his mother's uncle, was a general "proficient in subduing *naga*", read by a 15th-century writer as elephants.
- **Game:** Three commanders with their own men obey only inside a circle round Prithviraj. Fighting beside him wins their trust, being left alone loses it; at full trust a commander follows any order and calls up more men, at none he goes home. The cousin watches the king and sends his sorties at the commander farthest from him. Outside the walls lie a granary and a horse yard. After ten minutes hired riders come from the north. Win: Devabhata lays down his sword. Lose: Prithviraj falls, or all three commanders are gone.
- **Ours, not known:** that these three commanded here (Skanda is named in other sources, as a general), that they had to be won over, the works outside the walls, the hired riders, the plan of the fort. The families in the hall are not a target.

#### 2. Mahoba (about 1182), `mahoba`
- **Known:** The Madanpur inscriptions of 1182-83 say that he laid the Chandela land waste. Paramardi went on ruling until about 1202. The heroes Alha and Udal belong to a **ballad**.
- **Game:** A raid with a way home, on the real ground of Mahoba ([places/mahoba.md](places/mahoba.md)). The men arrive hungry, at little more than half their strength. Two roads lead round a wood and Gokhar hill, each through two villages. Grain can be bought (little silver), taken, or left alone. Udal charges first; then the men drink at Kirat Sagar while a second column catches up and Udal comes again; then Alha's foot, a pause, and Alha himself. After the victory night falls: robbed villages close their road and light a beacon; paid ones give water and mislead the pursuit. Paramardi's silver can pay back one robbed village. Win: Prithviraj and a third of the men home in the west. Lose: he falls, or too few are left.
- **Ours, not known:** the course of the raid, the silver, both roads. Semra, Ichhawar, Pachar and Charkhari are places where inscriptions of Paramardi were found (1165 to 1178); they did not lie in this order. Alha on an elephant is our choice, so that the brothers are told apart. The lakes, the ridge and the hill are real, the shape of the walls is not known. Nobody in the villages can be hurt; the true text says that the real raid was worse.

#### 3. First Tarain (1191), `tarain`. Made first.

#### 4. Second Tarain (1192), `tarain2`
- **Known:** Same field. Prithviraj offered a free retreat; the Ghurid ruler answered that he must ask his brother, left fires burning in his camp (Aufi), and attacked before sunrise. Four bodies of mounted archers, 10,000 in all (Minhaj), shot and gave way until the Indian army was tired. Then 12,000 fresh horse charged. That the men had not eaten is a point made by Jadunath Sarkar. Govind Rai was killed (Hasan Nizami). Skanda was busy with another campaign (x). Numbers of 300,000 and 120,000 are not to be believed.
- **Game:** It begins in the dark: ride from tent to tent and wake the camp. Every man has breath; riding and fighting use it up, rest and food bring it back, and tired men are slow and strike weakly. **Do not chase.** Near Prithviraj the men hold their places, far from him the chiefs ride out after the archers. In the pauses there is time to eat. In the afternoon the fresh riders charge. Win: hold until evening, or wound Muizz ad-Din. Lose: Prithviraj falls, or fewer than one man in seven still stands.
- **Ours, not known:** the plan of the camp, and the pauses.

### Hammira (Chauhan of Ranthambore, died 1301). Shahi Age (early)

The best story of all for the rule "religion was not the cause": a Hindu king goes to war rather than give up Muslim refugees, and they die for him. Sources: [Hammiradeva](https://en.wikipedia.org/wiki/Hammiradeva), [Conquest of Ranthambore](https://en.wikipedia.org/wiki/Siege_of_Ranthambore_(1301)); second: [notesonindianhistory](https://notesonindianhistory.com/2018/04/hammira-warrior-king-of-ranthambore.html) (x). Most details come from the *Hammira Mahakavya*, a Jain poem written about a century later, and from Amir Khusrau, who was on the other side. The poem also tells of cruel punishments by Hammira and of captured women. The endings must not hide that.

#### 1. The First Siege (1290 to 1291)
- **Known:** Jalaluddin Khalji beat Hammira's general Gurdan Saini, who fell, took Jhain, and besieged Ranthambore with stone throwers. He gave up and went home. **Game:** Defence of a hill fort. Win: three stone throwers burnt. Lose: the hall falls. **Idea:** the only gate path is so steep that a stone thrower takes four minutes to come up; sallies must burn it on the way. **Needs:** stone thrower.
- **Built (`ranthambore`):** Three machines leave the camp in the south one after the other. In the valley they are quick, on the steep path they creep, and only while at least two men push. Two of your men with torches need five quiet breaths beside one. Riders wait in the valley and come thirteen seconds after the first blow, again and again for whoever stays out. A machine that reaches the top breaks the gate, one bend farther it reaches the hall. After each fire some people of Jhain take up arms. The two lower gates of the path are left out: they would have barred it for both sides.

> **Opening.** Your fort of Ranthambore stands on a rock in the middle of a forest full of tigers. The Sultan of Delhi, Jalaluddin, has beaten your general Gurdan Saini in the open and is coming up the path with wooden machines that throw stones as large as a man. The path is steep, and the machines are heavy. On the wall you can only wait for them. Outside the gate you can burn them. He is an old man, and he counts his dead. Make him count.

> **What happened.** Jalaluddin gave up the siege and went back to Delhi. Hammira had held his rock, although he had lost a battle and the town of Jhain below it. A few years later the old Sultan was murdered by his nephew and son-in-law Alauddin, who took the throne. Alauddin was a far harder enemy. He had beaten off the Mongols and conquered Gujarat. It was from his army that some Mongol soldiers ran away in 1299, and looked for a king who would take them in.

#### 2. The Guests (1300)
- **Known:** Hammira refused to hand over the Mongol officers Muhammad Shah and Kabhru. At the pass of Hinduvat his generals and the Mongols together beat Ulugh Khan. **Game:** Hold a pass, then attack. Win: Ulugh Khan leaves. Lose: Muhammad Shah or Hammira's brother Virama falls. **Idea:** last time the general Bhimasimha left the height and died for it. On the height your men are strong, below it weak; and the enemy will run away on purpose to bring you down. **Needs:** Mongol horse archer (pictures of the Ghurid horse archer can serve).
- **Built (`hinduvat`):** The saddle and its two shoulders make your men stronger (rings on the ground). Three storms; twice the enemy runs away on purpose, and whoever goes down after him meets fresh riders from two side valleys. After the third his horses are tired and his camp badly guarded: then the whole army comes down. Whoever waits longer than two minutes has a fresh army against him, and then a new chance. Hammira himself is not there. The place of the pass is our guess (docs/places/hinduvat.md).

> **Opening.** Two men stand before you, Muhammad Shah and his brother. They are Mongols and Muslims, and they have run away from the Sultan of Delhi. The Sultan's brother Ulugh Khan asks you to kill them, as one friend asks another. Your ministers think that the kingdom is worth more than two strangers. You have said that they are your guests. So now there is war. Hold the pass of Hinduvat with them. Your last general left the height to chase the enemy, and he is dead.

> **What happened.** Hammira's army and the Mongols won at the pass and took much of the enemy's gear. So says the poem written in Hammira's honour; the writers of Delhi pass over it quickly. The poem also says, with pride, that captured women were made to sell buttermilk in the villages. Hammira was no saint to his own side either: he had a minister blinded, then took him back, and let him squeeze the people with taxes. Next year two of the Sultan's generals came together.

#### 3. The Stone (spring 1301)
- **Known:** Nusrat Khan came too close and was struck by a stone from the fort; he died after two or three days. Hammira came out and drove Ulugh Khan back to Jhain. **Game:** You have stone throwers yourself now. Win: hit the commander, then attack in the hour of mourning. Lose: the hall falls. **Idea:** the commander rides his round of the camp on a fixed path; you must aim at the place where he will be. **Needs:** stone thrower.
- **Built (`stone`):** An order to one of your three stone throwers is a place to aim at. A stone is about two seconds in the air, falls up to one tile beside the mark, and loading takes 13 to 19 seconds. Nusrat Khan rides camp, mound, dead tree and back; while your men are in the gorge he stays at home. The western thrower also reaches the mound: when it is finished, men climb over the wall. When he is hit both camps mourn for less than two minutes: that is the hour for the sally. Before it, Ulugh Khan gets help whenever he is in danger.

> **Opening.** Two armies lie before the walls, one under Ulugh Khan and one under Nusrat Khan. Their messenger offers you peace if you pay with gold, with elephants, with your daughter, or with your guests. You have sent him back with an answer that he will not forget. Now look down. Every morning Nusrat Khan rides along the ditch to see how the work goes on. He is a brave man, and he comes too close. Your stone throwers need a long time to load. Aim well.

> **What happened.** Nusrat Khan was hit by a stone from the fort and died a few days later. While his army mourned, Hammira came out of the gates and drove the besiegers back to Jhain. The number of 200,000 men that one later writer gives him is impossible; another has fewer than 12,000 horsemen. It was his greatest success and it did not help him, for now Alauddin himself came. He was not a man who went home. When a nephew tried to murder him on the way, and Delhi rose behind him, he still stayed.

#### 4. The Last Gate (July 1301)
- **Known:** The besiegers sewed cloth bags, filled them with earth and built a ramp. The defenders burnt it more than once. Grain was sold for its weight in gold. Two generals went over to the enemy. Women burnt themselves. Hammira fell on about 10 July. **Game:** Win: destroy the ramp three times and hold until the rains. Lose: Hammira falls. **Idea:** two bars, the ramp outside and the grain inside. And two of your generals will change sides on the day when the grain is gone, with all the men you have given them. **Heroes:** Hammira, Muhammad Shah, Jaja, Virama. **Needs:** ramp.
- **Built (`lastgate`):** The ramp grows by the men who carry bags; stones on it cost it some height and them their lives. From two thirds of the height on, five men at the western tower can set it on fire in six seconds, if nobody disturbs them; Delhi’s stone throwers on the edge of Ran aim at them. Meanwhile there are attacks on the gate and a tunnel in the south. The grain lasts about four minutes, a raid on the lower camp brings more. When it is gone, Ratipala and Ranamalla leave with their men and with everybody who stands inside their red rings, and come back as enemies. After the third fire the clouds come; hold until the rain.

> **Opening.** The Sultan himself has come. His men are filling bags with earth and laying them one upon another, up and up, until they can walk to your wall. You have burnt the ramp, and they have begun again. Inside there is water but little grain. Some of your officers have begun to visit his camp. You have offered your Mongol guests an escort to a safe place. Muhammad Shah has refused. He eats what you eat. Hold until the great rains come.

> **What happened.** Ranthambore fell in July 1301. Betrayed by two generals and without food, Hammira led the last men out and was killed. The women of the fort had chosen death by fire. Alauddin found Muhammad Shah wounded among the dead, and asked him what he would do if he were healed. He would kill you, he said, and make Hammira's son king. He was put to death, and then buried with honour. Later poets made Hammira a hero of faith. He died for two guests who did not share it.

### Rana Sanga (Mewar, died 1528). Shahi Age

Sources: [Rana Sanga](https://en.wikipedia.org/wiki/Rana_Sanga) (x), [Khatoli](https://en.wikipedia.org/wiki/Battle_of_Khatoli) (x), [Dholpur](https://en.wikipedia.org/wiki/Battle_of_Dholpur), [Gagron](https://en.wikipedia.org/wiki/Battle_of_Gagron), [Bayana](https://en.wikipedia.org/wiki/Battle_of_Bayana), [Khanwa](https://en.wikipedia.org/wiki/Battle_of_Khanwa); second for Khanwa: [historyofwar.org](https://www.historyofwar.org/articles/battles_khanua.html) (x). Against the Lodis and Malwa the enemy is Indian; against Babur he is from outside. **One rule for the whole campaign:** the wounds stay. What Sanga loses in one battle he is without in the next.

#### 1. Khatoli (1517)
- **Known:** Beat Ibrahim Lodi in about five hours, lost an arm by a sword and was lamed by an arrow. That Ibrahim himself, or a prince, was captured is told in different ways. Place disputed. **Game:** open battle, horse against horse. Win: Ibrahim leaves the field. Lose: Sanga falls. **Idea:** whenever Sanga is badly hurt he does not fall, but loses something for good (an arm: weaker blow; a leg: must stay mounted), and his men fight harder for a minute. **Needs:** nothing new.
- **Built (`khatoli`):** see "In the game" in docs/places/khatoli.md.

> **Opening.** Sultan Ibrahim Lodi has been on the throne of Delhi for a few months, and he wants to show his nobles what he is worth. You are Sanga, Rana of Mewar. You lost an eye long ago, in a quarrel with your own brothers. That was the price of the throne, and you have never been sorry for yourself. His horsemen are many, and they are Afghans, good riders. Meet them in the open. It will be over before noon, one way or the other.

> **What happened.** Sanga won at Khatoli. He lost an arm there and limped for the rest of his life. The rest is uncertain: sources place the battle in different spots, and some say that the Sultan himself, or a prince, was captured and set free for money. We could not confirm that. A rule said that a maimed man could not be king. It is told that Sanga offered to step down and that his chiefs would not hear of it. That story is tradition.

#### 2. Dholpur (1518 or 1519)
- **Known:** Ibrahim's second army, divided by jealous commanders, was beaten and chased toward Bayana. Thin sources. **Game:** Win: break three enemy bodies one by one. Lose: Sanga falls. **Idea:** the enemy commanders distrust each other: attack one, and the next waits sixty seconds before he helps. **Needs:** nothing new.
- **Built (`dholpur`):** see "In the game" in docs/places/dholpur.md.

> **Opening.** The Sultan wants his revenge and has sent everybody he has. That is his mistake. His old nobles hate his new ones, and he has put both into the same army. Look at their camps: far apart, each with its own drum. When one is attacked, the other will first ask himself whether he is sorry. You have fewer men, one arm and one good leg. But all your men want the same thing. Strike the nearest camp, and be quick about it.

> **What happened.** The army of Delhi was beaten again, and Mewar's border moved close to Agra. We know the battle mostly from the winning side and in few words, and even the year is given as 1518 or 1519. Ibrahim Lodi trusted his nobles still less after it. Several of them were put in prison or rebelled. One, Daulat Khan in the Punjab, looked for help outside India and wrote to the ruler of Kabul. His name was Babur.

#### 3. Gagron (1519)
- **Known:** Sanga beat Mahmud Khalji II of Malwa and his Gujarat allies. Mahmud was wounded and captured. Sanga had him nursed, kept him at Chittor for some months and sent him home. **Game:** Win: capture Mahmud alive. Lose: Mahmud dies, or Sanga falls. **Idea:** a chapter in which the enemy king must not be killed. Beat down his guard, then bring Sanga himself to him. **Heroes:** Sanga, Medini Rai, Viramdev of Merta. **Needs:** nothing new.
- **Built (`gagron`):** see "In the game" in docs/places/gagron.md.

> **Opening.** Mahmud, Sultan of Malwa, was saved from his enemies by the Rajput chief Medini Rai. Then he became afraid of him and drove him out, and Medini Rai has come to you. Now Mahmud marches against you both, with horsemen from Gujarat. They have ridden all day and mean to rest. Do not give them time. But remember: Mahmud fights in the front line, and he is braver than he is wise. A dead sultan is a feud for ever. A living one is a neighbour.

> **What happened.** Sanga won, and Mahmud was taken with several wounds. The Rana had him cared for, held him at Chittor for about six months, and then let him go home with honour. He kept one of his sons as a hostage and a good part of his land as the price. Later writers on both sides praised him for it. In these years Sanga was the strongest king in northern India. In 1526 Babur came down from Kabul and killed Ibrahim Lodi at Panipat.

#### 4. Bayana (February 1527)
- **Known:** Sanga besieged Bayana, beat a sally and then a relief force sent by Babur under Abdul Aziz. **Game:** Win: the fort gives in and the relief is beaten. Lose: the relief joins the garrison. **Idea:** two enemies who must not meet. Four divisions, four roads; you see only dust from afar. **Needs:** nothing new.
- **Built (`bayana`):** see "In the game" in docs/places/bayana.md.

> **Opening.** Everyone expected that the man from Kabul would take his gold and go home, as others had done. Babur is staying. So the fight for Hindustan is between him and you. Hasan Khan of Mewat has come to you, and Prince Mahmud Lodi, brother of the dead Sultan: Afghans and Rajputs in one camp. Bayana guards the road to Agra. Babur has sent riders to save it. Keep them away from the walls, and the fort will open its gate.

> **What happened.** Bayana fell, and the riders that Babur had sent were beaten badly. Those who came back to Agra talked of nothing but how the Rajputs fight. Babur writes in his own memoirs that fear went through his camp, and that an astrologer made it worse. He then broke his wine cups, gave up drinking, and spoke to his officers of holy war to give them heart. Sanga did not march on Agra at once. Babur used the weeks to chain his wagons together.

#### 5. Khanwa (March 1527)
- **Known:** 16 or 17 March. Babur: wagons chained in line, matchlocks, field guns, bodies of horse that swing round the wings. Sanga charged the wings for hours, was hit and carried off. The chief Silhadi is said to have changed sides; some historians doubt it. Numbers wide apart. **Game:** Win: break one wing and take the guns from behind, or make Babur leave. Lose: Sanga falls. **Idea:** the wagon line cannot be charged from the front. If Sanga is hit, a noble takes his umbrella and the fight goes on for five minutes. Silhadi's troop stands on your right and hesitates; the player reads in the text that nobody knows. **Heroes:** Sanga, Hasan Khan Mewati, Mahmud Lodi; against them Babur, Humayun. **Needs:** matchlock man, cannon, wagon line.
- **Built (`khanwa`):** see "In the game" in docs/places/khanwa.md.

> **Opening.** There they are, behind their wagons. Babur has tied carts together with iron chains, as he did at Panipat, and between the carts stand men with guns. You have never lost a great battle. You have one eye, one arm and eighty scars, and behind you stands the largest army that Rajasthan has ever sent out, with Hasan Khan's Mewatis and the Afghans of Mahmud Lodi. Do not ride against the wagons. Break his wings, and come to the guns from behind.

> **What happened.** Khanwa was lost. Guns and matchlocks shot down the charging horsemen for hours. Sanga was hit and carried away unconscious, Hasan Khan was killed, and the line broke. Babur took the title Ghazi and had a tower built from the skulls of the dead. Whether Silhadi changed sides in the battle is disputed. Sanga swore not to enter Chittor before he had beaten Babur. He died early in 1528, poisoned, it is said, by his own nobles, who wanted no more war. His grandson was Pratap.

### Rani Durgavati (Garha, died 1564). Shahi Age

Sources: [Rani Durgavati](https://en.wikipedia.org/wiki/Rani_Durgavati), [Mughal conquest of Garha](https://en.wikipedia.org/wiki/Mughal_conquest_of_Garha); second: [V&A, picture from the Akbarnama](https://collections.vam.ac.uk/item/O9723/rani-durgavati-painting-kesav) (x), [Encyclopedia.com](https://www.encyclopedia.com/women/encyclopedias-almanacs-transcripts-and-maps/durgawati-d-1564) (x). A Chandela princess by birth, regent of a Gond kingdom. Nearly all we know comes from Abul Fazl, the court writer of the emperor who conquered her, and he admired her.

#### 1. Baz Bahadur (between 1555 and 1560)
- **Known:** She beat back the attacks of Baz Bahadur of Malwa. No details. **Game:** forest defence. Win: three attacks beaten with less than half your men lost. **Idea:** gathering an army: villages send men only when you visit them on your elephant. **Needs:** heroine on elephant.

> **Opening.** Your husband is dead, and your son is a small boy. You rule for him over forest, hills and many thousand villages, most of them Gond. Baz Bahadur, the new Sultan of Malwa, thinks that a widow will be easy. He is young and plays music very well. Your soldiers live in their villages and will not come because of a letter. They will come if they see you. Go to them on your elephant Sarman, and bring them to the border in time.

> **What happened.** Durgavati beat Baz Bahadur back more than once. How and where, nobody wrote down. We know that she ruled for about fifteen years, moved her court to the strong fort of Chauragarh, and had great water tanks dug at Jabalpur, which are still there. She was a fine shot with bow and gun. Baz Bahadur lost Malwa to Akbar's army in 1561 and 1562. From then on the most powerful state in India was her neighbour, and she was rich.

#### 2. Narrai (23 June 1564)
- **Known:** Asaf Khan came with 10,000 horse (50,000 in some books) and guns. Abul Fazl gives her 20,000 horse and 1,000 elephants on paper. Many of her men had gone. She chose a valley between hills and the rivers Gaur and Narmada, and won the first day. One gap, south of Barha, fits the Akbarnama and Sleeman's twelve miles. The real valley is more open than Abul Fazl says: a mission that wants one door must guard the way round in the west and the saddle in the east. The council on that evening is from Abul Fazl, here from memory **(m)**. **Game:** Win: throw the enemy out of the valley. Lose: she falls. **Idea:** the mouth of a valley, and the enemy's guns are still on the road. They arrive at a fixed time, whatever you do, and you can see their bullocks coming on the map. **Heroes:** Durgavati, Vir Narayan. **Needs:** cannon.

> **Opening.** Asaf Khan, the emperor's governor, has come with ten thousand horsemen. Your minister says that you have too few men, and it is true. You have answered that it is better to die with honour than to live without it. Here at Narrai the hills stand on one side and two rivers on the other. The horsemen must come in through one narrow gap. His guns are still on the road behind him. Today he has none. Use today.

> **What happened.** On the first day Durgavati threw the Mughal troops back out of the valley, by Abul Fazl's account riding her elephant into the pursuit. In the evening she wanted to attack their camp at once, before the guns arrived. Her officers would not agree. During the night the guns came up. That council of war is the point at which the battle was lost. It is told by a writer of the other side, who had no reason to make her look wiser than her captains.

#### 3. The Second Day (24 June 1564)
- **Known:** The guns held the pass. Her son was wounded and taken to safety, and many men went with him. She was hit by two arrows and killed herself with a dagger rather than be captured. Vir Narayan died later defending Chauragarh, where the women burnt themselves. **Game:** starts with an answer to the council. Attack by night, as she wished (hard, but no guns), or fight by day, as it was (guns). Win: Asaf Khan leaves. Lose: she falls. **Idea:** the real quarrel of that evening is the player's choice. **Needs:** cannon.

> **Opening.** It is evening. Yesterday's friends of caution are speaking again: the men are tired, a night attack is not proper, let us wait for the morning. You know what the morning will bring. One can already hear the guns on the road. If you go now, you go in the dark, with those who will follow. If you wait, you will have all your men, and he will have his cannon at the mouth of the valley. You are the Rani. Decide.

> **What happened.** They waited, and the guns closed the valley. The young king was wounded and led away. Durgavati fought on from her elephant with a few hundred men. Two arrows struck her. When she saw that she would be captured, she took a dagger and killed herself. Her son died soon after in the defence of Chauragarh. Asaf Khan kept most of the treasure for himself and had to answer to Akbar for it. The kingdom was later given back, smaller, to a prince of her husband's family.

### Chand Bibi (Ahmednagar, died about 1600). Shahi Age

Sources: [Chand Bibi](https://en.wikipedia.org/wiki/Chand_Bibi) (partly marked as unreliable); second: [Indian Antiquary](https://jainqq.org/pagetext/Indian_Antiquary_Vol_27/032519/293) (x). Regent, Muslim queen, with Deccani, African and Maratha soldiers.

#### 1. The Breach (December 1595 to February 1596)
- **Known:** Prince Murad's army, led in fact by several quarrelling commanders, dug mines. One blew down about 80 feet of the fort's wall, dated 17 or 20 February 1596. The city itself had no wall then. She stood in the gap, and by morning the wall was up again. That she wore a veil, a sword and armour, and that silver was shot when lead ran out, is **tradition**. Peace: Berar was given up. How she died in 1599 or 1600 is told in Chapter 2 from memory **(m)**. **Game:** Win: the breach is closed at dawn. Lose: the enemy holds it, or she falls. **Idea:** one long night in real time: a hole of eight tiles, builders behind, fighters in front, and the more fighters stand there, the less room there is to build. Earlier: find two of three mines before they go off. **Heroes:** Chand Bibi. **Needs:** mine, breach, matchlock, cannon.
- **Built (`ahmednagar`):** see "In the game" in docs/places/ahmednagar.md.

> **Opening.** Four parties in Ahmednagar have each chosen a different child to be king, and one of them has called in the Mughals. Now their army lies around the fort, and it is sorry that it was so easy. You are Chand Bibi. You were regent of Bijapur, you speak five languages, and you are the only one here to whom all of them listen. The miners are digging under your wall. Listen for them. When the wall falls, somebody must stand in the gap.

> **What happened.** A mine blew a wide hole in the wall. Chand Bibi came to the gap herself, and the attacks failed. By next morning the wall was closed again, high enough to defend. Both armies were hungry. In the peace that followed she gave up the province of Berar and kept Ahmednagar. Writers of both sides admired her. Later tales gave her a veil and a drawn sword, and silver coins for bullets. They may be true. The fort was still hers, but only as long as the court stayed united.

#### 2. Sonpet (8 and 9 February 1597)
- **Known:** Suhail Khan led Bijapur, Golconda and Ahmednagar, up to 60,000 in Mughal books, against Khan-i-Khanan Rahim near the Godavari. First day even or better for the Deccan; in the dark both sides lost their way; next morning the Mughals won. The night and the numbers are from memory **(m)**. **Game:** Win: still hold the field at sunrise and break Rahim's centre. Lose: Suhail Khan falls. **Idea:** night between two halves: in the dark nobody knows whose drums are near; gather your scattered men by torch before the other side does. **Heroes:** Suhail Khan; against him Rahim, soldier and poet. **Needs:** cannon.
- **Built (`sonpet`):** see "In the game" in docs/places/sonpet.md.

> **Opening.** Chand Bibi has written to Bijapur and Golconda: today it is Ahmednagar, tomorrow it is you. For once they have listened. You are Suhail Khan, and three kingdoms have given you their armies. Across the river stands Rahim, the Khan-i-Khanan, who writes verses that every village in Hindustan sings, and who is a dangerous soldier. The battle will last longer than the light. When the sun goes down, do not let your men run after plunder. Whoever still has an army at dawn will have won.

> **What happened.** By evening Suhail Khan seemed to have won, and many of the Mughals had fled. In the dark both armies broke up. In the morning Rahim attacked with those he had gathered, and Suhail Khan was wounded and driven off. Rahim was too weak to follow. Ahmednagar had three more years. In 1600 Chand Bibi wanted to make terms once more, and a crowd of soldiers, told that she was a traitor, killed her. Soon afterwards the fort was taken.

### Lachit Borphukan (Ahom, died 1672). Shahi Age

Sources: [Lachit Borphukan](https://en.wikipedia.org/wiki/Lachit_Borphukan), [Saraighat](https://en.wikipedia.org/wiki/Battle_of_Saraighat), [Alaboi](https://en.wikipedia.org/wiki/Battle_of_Alaboi) (its accuracy is disputed); second: [Kamrup district](https://kamrup.assam.gov.in/about-us/battle-alaboi-and-saraighat) (x), [Indian Culture](https://indianculture.gov.in/stories/battle-saraighat) (x). The Mughal general was the Rajput Ram Singh of Amber, son of the Jai Singh of Purandar. **Needs for the campaign:** river boats. Small touches in the openings (the sword, the father who rose from bondage, the princess sent to Delhi) are tradition or memory **(m)** and need one check.

#### 1. Itakhuli (August to November 1667)
- **Known:** Guwahati was retaken in a string of fights; the hill fort of Itakhuli fell in November. Bagh Hazarika, a Muslim officer, is said to have poured water on the guns by night. **Game:** Win: take the fort before the relief fleet. Lose: Lachit falls. **Idea:** a small band goes in by night and wets the powder; every gun you reach is silent next day. **Heroes:** Lachit, Bagh Hazarika ("according to tradition"). **Needs:** cannon.

> **Opening.** Five years ago the Mughals took Guwahati and made your king send his own daughter to Delhi. He died of it, people say. The new king has made you Borphukan, his governor of the west, and has given you a sword with a golden hilt. You are the son of a man who began life as a bondsman. On the hill of Itakhuli stand the guns that rule the river. Bagh Hazarika knows a way up in the dark. All that he needs is water.

> **What happened.** The Ahoms took Itakhuli in November 1667, and with it Guwahati. The Mughal commander Firuz Khan was captured. The story of Bagh Hazarika, a Muslim of Assam who climbed the wall by night and spoiled the powder, is told in Assam with pride. We could not find it in a source of the time. The emperor Aurangzeb heard the news in December and gave the task to Ram Singh of Amber, who was in disgrace, because Shivaji had escaped from Agra while in his care.

#### 2. The Wall of Earth (1669)
- **Known:** Lachit gave up the open country and made Guwahati one great line of earth banks between hills and river. He made sham talks to win time. That he killed his own uncle for neglecting the wall is **tradition**. **Game:** Build against the clock. Win: the line is closed when Ram Singh arrives, and holds two attacks. **Idea:** talks. Three times you may send a letter; each wins two minutes, and each is believed less. **Needs:** earth bank (picture of a low wall).

> **Opening.** Ram Singh is coming up the river with horsemen, guns, and twenty-one Rajput chiefs. In the open his cavalry will ride over you. So there must be no open field. Between the hills and the Brahmaputra you will build a bank of earth so long that he finds no way round it. You need more days than you have. Write to him. Ask him politely what he wants, and whether he slept well. While he reads, your people carry baskets.

> **What happened.** The bank was finished, and Ram Singh stood before it for more than a year. He complained that his enemies fought like thieves, always at night. There is a story that Lachit cut off his own uncle's head because the work had stopped, and said that his uncle was not greater than his country. Assam tells it to every child, but no paper of the time has it. What is recorded is an order that whoever neglected his duty would be beheaded.

#### 3. Alaboi (5 August 1669)
- **Known:** The king ordered a battle in the open against Lachit's advice. Rajput horse broke the Ahom army; 10,000 dead is the usual, unproven number. A woman or a man in woman's dress called Madanavati led the first Mughal charge, by the Assamese chronicles only. **Game:** Lachit knows that it will go wrong. Win: bring sixty men in a hundred back behind the bank, or beat the horse. Lose: fewer return. **Idea:** the best general is he who loses least. Trenches dug beforehand stop horses once. **Needs:** nothing new.

> **Opening.** The king is far away and has lost patience. He has sent you an order: fight in the open, now, or your captains will be punished. You have told him what horsemen can do on a plain. He has read it and has repeated the order. So today you will fight at Alaboi, on ground that Ram Singh would have chosen for you. There are a few hours left to dig. Think of your trenches, and think of the road back.

> **What happened.** Alaboi was a disaster. The first Mughal line was stopped at the trenches. Then Ram Singh let loose his Rajput horsemen, and thousands of Assamese were killed in an afternoon; most books say ten thousand. Lachit was not blamed, for he had warned the king. He kept the rest of the army together and went back behind his bank. Ram Singh wrote with respect of his enemies. He offered money for Guwahati, and some of the Assamese captains wanted to accept it.

#### 4. Saraighat (March 1671)
- **Known:** Ram Singh's fleet of about 40 large boats with up to 16 guns came up the Brahmaputra where it is only a kilometre wide. Lachit lay ill. His boats gave way. He had himself carried to a boat and rowed at the enemy with six others. Small boats swarmed around the big ones. The admiral Munnawar Khan was shot. The day in March is unknown; some give 5 April. **Game:** Win: the admiral's ship is taken. Lose: the enemy lands at Andharubali. **Idea:** Lachit lies ill and does nothing until your line breaks. Put him in a boat too soon and he cannot stand it for long. When he goes, every boat turns round. **Needs:** Ahom war boat, Mughal gunboat, river.

> **Opening.** The Mughal ships have come to the narrow place. They are large and full of guns. Yours are small and quick, and there are many of them. You have a fever, and you cannot stand. From your bed you can hear that something is wrong: the oars are going the wrong way. Your boats are falling back. If the enemy lands at Andharubali, the bank that you built with so many hands is worth nothing. Seven boats lie at the steps. Somebody must carry you down.

> **What happened.** Lachit was carried to his boat and told his men that they might run, but he would stay and do the king's work. They turned round. The big ships could not turn in the narrow river. Admiral Munnawar Khan was shot, and the fleet was driven away. Lachit forbade his men to fall upon the retreating army. In April Ram Singh left Assam. Lachit died a year later. In 1679 his own brother gave Guwahati to the Mughals; in 1682 the Ahoms took it back for good.

### Bajirao (Peshwa of the Marathas, 1700 to 1740). Shahi buildings, 18th century

A general who hardly ever stormed anything. His whole campaign can be a game of movement. Sources: [Bajirao I](https://en.wikipedia.org/wiki/Bajirao_I), [Bhopal](https://en.wikipedia.org/wiki/Battle_of_Bhopal), [Dabhoi](https://en.wikipedia.org/wiki/Battle_of_Dabhoi); second: [The Week on Palkhed](https://www.theweek.in/news/defence/2026/03/28/february-28-1728-the-battle-of-manoeuvre-the-battle-of-palkhed.amp.html) (x), [Indian Culture on Bhopal](https://indianculture.gov.in/iconic-battles-of-india/echoes-of-the-battlefield) (x). All his enemies here were Indian powers.

Not played: Balapur 1720 (he was on the losing side), Janjira 1733 to 1736 (his captains), his last war with Nasir Jang in 1740 (sources contradict each other). Told honestly: his army lived by plunder, and the villages paid.

#### 1. Palkhed (February 1728)
- **Known:** The Nizam held Pune. Bajirao rode away from him, through Berar, Khandesh and Gujarat, and threatened Burhanpur. The Nizam followed, left his heavy guns behind, and was shut in near Palkhed without water on 25 February (28 in some books). This is the village by Vaijapur, not the one with the dam near Nashik; the ground is low and open, not hilly. Treaty of Mungi Shevgaon, 6 March. **Game:** Win: the Nizam's army sits on the dry plain for three minutes and asks for terms. Lose: Bajirao falls, or your army is caught by the guns. **Idea:** a chase in which you are the prey and the hunter: you lead the enemy from place to place, and each forced march leaves some of his guns behind. **Heroes:** Bajirao, Malhar Rao Holkar, Ranoji Shinde. **Needs:** light horse, cannon.

> **Opening.** The Nizam sits in your own town, Pune, with the finest guns in India. You will not go there. You will go to all the places that he loves. Your men have no tents and no wagons: each has a horse, a spear, and some grain in a bag. When he hears where you are, he will come running, and guns do not run. Near Palkhed the land is dry and open, with only one stream. Bring him there without his cannon, and be there first.

> **What happened.** Bajirao drew the Nizam after him for months, until the old man hurried ahead of his artillery. At Palkhed the Marathas closed around him and cut him off from water and food. There was hardly a battle. On 6 March 1728 he signed a treaty and recognised Shahu as king of the Marathas, with the right to a part of the taxes of the Deccan. Soldiers still study the campaign. The villagers of Khandesh and Berar, whose fields had fed both armies, had no part in the treaty.

#### 2. Bundelkhand (spring 1729)
- **Known:** Chhatrasal, nearly eighty, was shut in by Muhammad Khan Bangash and wrote to Bajirao for help. Bajirao came through Gondwana and besieged the besieger at Jaitpur until he had to leave **(m)**. Chhatrasal gave him land and his daughter Mastani. **Game:** Win: Chhatrasal is freed. Lose: he falls before you come. **Idea:** besiege the besieger: a ring outside a ring. Bangash's son brings relief from outside at a fixed time. **Heroes:** Bajirao, Chhatrasal. **Needs:** light horse. **One source** at present.

> **Opening.** An old man has written to you. Chhatrasal fought the emperors for fifty years and made Bundelkhand free. Now Muhammad Khan Bangash has shut him in with his family. He writes that he is like the elephant king whom the crocodile has caught by the leg, and that he has only you to call. It is far, and there is no road. You have told your men that they will need no road. Close a ring around Bangash, who is looking the other way.

> **What happened.** Bajirao came so quickly that Bangash learnt of it too late, and the besieger was now besieged. After some months he was allowed to go, against a promise not to attack Bundelkhand again. Chhatrasal thanked Bajirao with a large part of his lands. Bajirao also married Mastani, by most accounts Chhatrasal's daughter by a Muslim wife. His family in Pune never accepted her. Their son Shamsher Bahadur and his line served the Marathas, and Shamsher died of his wounds after Panipat in 1761.

#### 3. Delhi (28 to 30 March 1737, old calendar)
- **Known:** While three Mughal armies looked for him near Mathura, Bajirao rode round them and stood before Delhi on 28 or 29 March. A force under Mir Hasan Koka came out and was beaten at Rikabganj on the 30th. He did not enter the city. **Game:** Win: beat the force that comes out, frighten the court, be gone before the armies close. Lose: Bajirao is caught, or one of your men enters the city gate. **Idea:** the great prize is one that you must not take. **Needs:** light horse, cannon for the walls. The city and its people are never a target.

> **Opening.** Three armies are looking for you, and their generals are sitting at a feast because they have heard that you ran away. You have ridden round them. In front of you, in the morning sun, lies Delhi. No army of the south has ever stood here like this. You could take the city. You will not: a burnt Delhi is worth nothing, and a frightened one is worth Malwa. Beat whatever comes out of the gate. Then ride, before the feast is over.

> **What happened.** The force that came out against him was beaten, and the city was in panic. Bajirao did not go in, although he could have done so. He left after a few days and slipped past the returning armies. Delhi was not hurt by him. But everyone in Asia had now seen how weak the emperor was. Two years later Nader Shah came from Persia and did what Bajirao had left undone: he had the people of Delhi killed in the streets.

#### 4. Bhopal (December 1737)
- **Known:** The Nizam came with 30,000 men (70,000 in some lists) and strong guns, and went into Bhopal, with the Upper Lake at his back. The Lower Lake was made only about 1794; in 1737 a stream ran there. Bajirao, with up to 80,000 horse, starved him; his brother Chimaji kept help away in the south. Wikipedia says that the Marathas poisoned the water; we would not put that into the game, but the ending may mention it. Treaty at Doraha, 7 January 1738. **Game:** Win: the Nizam asks for terms. Lose: the guns break out. **Idea:** the enemy moves in a square with guns on every side, too strong to touch, one step at a time. Take away the grass, the grain and the road. That slow march in a square is from memory **(m)**. **Needs:** cannon, camel gun.

> **Opening.** The emperor has called the only man who has ever worried you. The old Nizam is back, with fresh troops and more guns than at any time before. He has learnt from Palkhed: he will not leave his cannon again. So let him keep them. He has gone behind the walls of Bhopal, with the lake behind him, and feels safe there. Your brother Chimaji stands in the south and lets nobody through. You have only to wait, and to keep every sack of grain out of that town.

> **What happened.** Hunger decided it. The Nizam could neither fight nor be relieved, and gave up. On 7 January 1738 at Doraha he promised Malwa and a large sum of money. Some accounts say that the Marathas spoiled the wells. It was Bajirao's greatest success. He died in April 1740 on the Narmada, not yet forty, of a fever, on campaign. In twenty years he had made the Marathas the first power in India, and had left them deep in debt.

### Marthanda Varma (Travancore, ruled 1729 to 1758). Shahi buildings, 18th century

**Corrected on 25 December 2026, here and in the plan below** (the final texts are in docs/writing/marthanda.json, the land in docs/places/): the fort of Colachel was of earth, brick and palm trunks; its commander was Rijtel, not De Lannoy; the powder blew up on 9 August 1741 and the Dutch signed on 12 August; Kollam fell in 1747, not 1746.

Sources: [Marthanda Varma](https://en.wikipedia.org/wiki/Marthanda_Varma), [Travancore-Dutch War](https://en.wikipedia.org/wiki/Travancore–Dutch_War), [Colachel](https://en.wikipedia.org/wiki/Battle_of_Colachel); second: [Open magazine](https://openthemagazine.com/cover-stories/the-heroes-of-colachel/) (x), [a Leiden thesis of 2023](https://studenttheses.universiteitleiden.nl/access/item%3A4010660/view) (x). The king conquered his neighbours, and the Dutch came to defend their pepper. **Needs for the campaign:** European soldier with musket, cannon, sailing ship as scenery, palms (exist).

#### 1. The Lost Winter (November 1739 to February 1740)
- **Known:** Dutch from Ceylon under Captain Hackert, with Kollam and Kayamkulam, pushed Travancore back from Kollam to Attingal; a grenade blew up its powder. Meanwhile Chanda Sahib came from the east. **Game:** Win: hold the stockade of Varkala with half your men while the other half goes and comes back. Lose: both fronts break. **Idea:** one army, two borders. **Needs:** musketeer.

> **Opening.** The Dutch buy pepper on this coast, and they tell kings what it may cost. You have stopped listening to them, and you have taken the lands of three of their friends. Their governor has threatened you with invasion. You answered that you were thinking of invading Europe. Now they have landed, with Kollam and Kayamkulam beside them. On the same day word comes that Chanda Sahib's horsemen are at the eastern gate. You have one army. Divide it well.

> **What happened.** It went badly at first. A grenade set fire to the powder store near Kollam, and the Travancore army fell back. Then the Dutch waited for more men from Ceylon, who came in small numbers and late, because the Company was fighting a war in Java. That pause saved Marthanda Varma. His own wars had been hard: he had broken the great Nair families of his country, executing their leaders, and had taken his neighbours' kingdoms one by one. Those neighbours stood on the Dutch side for good reasons.

#### 2. Colachel (June to August 1741)
- **Known:** The Dutch, under Commander Rijtel, held a fort of earth, brick and palm trunks on the beach. The fishermen of the coast, Mukkuvars, many of them Christians, refused their money, and upset a mail boat. On 9 August a shot blew up the powder, and the rice burnt. The Dutch signed on 12 August by their own papers; 10 August (31 July old style) in most books. The Dutch had been promised a free march to Kanyakumari, and were imprisoned all the same. Oars set up on the beach to look like guns: **tradition**. **Game:** Win: the fort gives up. Lose: the Dutch reach Padmanabhapuram, or are supplied from the sea. **Idea:** the store. You need not storm. Find out from the fishermen which roof covers the rice. **Heroes:** Marthanda Varma, Ramayyan Dalawa; against them Rijtel. De Lannoy had deserted on 2 August, says the book from the Dutch papers; most books have him surrender here. **Needs:** as above, fishing boat. The church on the beach stays out of the field of fire.

> **Opening.** At Colachel, where the fishing boats lie, stands a fort of earth, brick and palm trunks with a Dutch flag over it. Commander Rijtel holds it. He needs hands to dig and has offered the fishermen pots of money, and not one of them has come. Ships from Ceylon bring him food when the sea allows it. Now the monsoon is on the sea, and no ship can land. Close the beach. Ask the fishermen what they have seen inside. One good shot can be worth a hundred soldiers.

> **What happened.** The powder blew up on 9 August 1741, and the Dutch signed on the 12th by their own papers; India remembers 10 August. They had been told that they could leave with their weapons, and that promise was broken. Most books count Eustachius De Lannoy among the prisoners; by the Dutch papers he had come over some days before. He served Travancore for over thirty years, trained its army and built its forts, and lies buried at Udayagiri. The Dutch Company was not finished on this coast, but it never frightened anyone here again.

#### 3. Kayamkulam (1742 to 1747)
- **Known:** Failed siege of Kollam in 1742, treaty of Mannar, war again, victory near Purakkad in 1746. Kollam fell in 1747. Achyuta Wariyar led the defenders. **Game:** You besiege Kollam and are thrown back (scripted), then win the open battle. Win: Kayamkulam yields. Lose: Marthanda Varma falls. **Idea:** De Lannoy, your former enemy, trains your men: each group that he drills for two minutes fires in volleys. **Needs:** musketeer in Indian dress. Thin sources.

> **Opening.** The Dutch are quiet. The little kings to the north are not. Kayamkulam has signed a treaty and broken it, and its people fight for their house as yours fight for you. Your old way of war, sword and shield and each man for his own glory, will not be enough. In the yard a tall foreigner is shouting. It is De Lannoy, and he is teaching your Nairs to load on one word and to fire on the next. Give him time. Then go north.

> **What happened.** Kayamkulam was beaten in 1746, Kollam fell in 1747, both became part of Travancore, and others followed. In 1753 the Dutch promised to help none of the king's enemies any more, and to sell him weapons. By 1756 his land reached almost to Cochin. He had made one state out of many small ones. It was done with force, with bribes and with prisons, and the old families paid for it. In 1750 he laid his kingdom at the feet of the family god and ruled from then on as his servant.

## 8. Campaigns in outline

Enough to decide and to begin. Openings and endings are still to be written, in the form of sections 5 to 7. W, L and ? say how it really ended for the player's side.

### Porus (Paurava). Made
The Hydaspes, 326 BCE, L. Nothing else is recorded well enough for a battle. One chapter is honest. The real ground: [docs/places/hydaspes.md](places/hydaspes.md). [Porus](https://en.wikipedia.org/wiki/Porus)

### Chandragupta Maurya. Nagar Age
Sources: [Conquest of the Nanda Empire](https://en.wikipedia.org/wiki/Conquest_of_the_Nanda_Empire), [Seleucid-Mauryan War](https://en.wikipedia.org/wiki/Seleucid–Mauryan_War), [Chandragupta Maurya](https://en.wikipedia.org/wiki/Chandragupta_Maurya). The Nanda war is known from legends and a much later play.

| Chapter | Known | Idea |
|---|---|---|
| 1. Straight at the heart (c. 322 BCE), L | Legend: he attacked the centre first and failed | You cannot win at Pataliputra yet: get away with your men. The lesson, eat from the edge of the hot dish, is told as legend |
| 2. Pataliputra (c. 321 BCE), W | He overthrew the Nandas. A general Bhaddasala is named by one late text | Take the villages first; each one takes grain and men from the city |
| 3. Seleucus (305 to 303 BCE), W by treaty | No battle is proven. Land against 500 elephants and a marriage | Show your strength on three river crossings until he prefers to talk |

**Chapter 1 is built** as `hotdish` in `js/missions/chandragupta.js`; the ground: [places/hotdish.md](places/hotdish.md). Rules: nobody can win at the gate; half of the men, Chandragupta Maurya and Chanakya must reach the hills. The first two minutes are quiet, unless somebody goes on past the first woods. Three roads, on each three woods. A wood hides 34, 28 or 26 men (easy, standard, hard). Two troops of chariots hunt for a minute and a half wherever they see men in the open, both on one road only when most of the army is there, and never among the trees. Then their horses drink for three quarters of a minute: that is the time to go on. Men on foot tire after half a minute of walking and get their breath back in a wood. Once in every hunt trackers look into the fullest wood. Behind them all comes the slow host, and it does go into the woods, so nobody can stay. Chanakya falls behind; a rider must fetch him. Practice players: `tools/tests/pulakeshin.mjs hotdish` (`three` is the good way).

> **Opening.** You are Chandragupta Maurya. You are young, and nobody can say for certain where you come from. Your teacher Chanakya believes that you can bring down the Nanda king, the richest man in the world. You have gathered soldiers, forest people and men who once fought against Alexander. And because you are young, you have marched straight at the capital. In front of you is Pataliputra. Now the gates open, and the army that comes out does not end. Today you cannot win. You can still lose everything.

> **What happened.** What happened about 322 BCE: we do not know. No one who was there has left a word. The first defeat is a legend, written down many centuries later. It says that Chandragupta Maurya, on the run, heard a woman scold her child. The child had burnt its fingers in the middle of a hot dish. “You are like the king,” she said. “Eat from the edge!” So he began again, at the borders. It is a good story, and it may even be true. That he was young, that he had little and that he won is told by Greek and Roman writers as well.

Sources: [Nanda–Mauryan War](https://en.wikipedia.org/wiki/Nanda–Mauryan_War), [Dhana Nanda](https://en.wikipedia.org/wiki/Dhana_Nanda) (first army beaten and scattered, the second begins at the border villages), [Chandragupta Maurya](https://en.wikipedia.org/wiki/Chandragupta_Maurya); the woman and the hot dish in [Live History India](https://www.livehistoryindia.com/story/people/chandragupta-maurya-emperor-to-ascetic-324-297-bce), seen only as an extract in a search engine. Our own: the woods, the roads, the chariots, Chanakya falling behind.

**Chapter 2 is built** as `pataliputra` in the same file; the ground: [places/pataliputra.md](places/pataliputra.md). Rules: six villages send carts of grain to the city. When the soldiers in a village are beaten, six of your men must stay and talk for half a minute before it turns. From then on it sends its grain to your camp, where it heals and brings men. While there is bread in the city, the army of Bhaddasala is filled up again; when it runs low, his men leave. His troops go for the village with the fewest guards; whoever loses five villages again (six on easy, four on hard) has lost. After the fourth village half of his army comes out. When all six are held and the city is hungry, or when nothing happens for four minutes, he comes with all he has. Practice players: `tools/tests/pulakeshin.mjs pataliputra` (`edge` is the good way, `bare` leaves no guards).

> **Opening.** This time you begin at the edge. You are Chandragupta Maurya, and you do not even look at the great city. You take a village, and leave people there who hold it. Then you take the next one. Every village that turns to you sends its grain to your camp and not to King Dhana Nanda. His taxes were high, and few people, we are told, are sorry. In Pataliputra his general Bhaddasala still has the bigger army. But an army has to eat, every day.

> **What happened.** What happened at Pataliputra: Samrat Chandragupta Maurya overthrew the Nandas and founded the house of the Mauryas. That much is sure. How he did it is not. A Buddhist book names the general Bhaddasala and counts the dead in numbers that no field could hold. A stage play, written some eight hundred years later, is full of spies, forged letters and poison girls. It has shaped the story ever since. Greek writers say that the last Nanda was not loved, and that people spoke badly of his family. We hear that only from people who had no reason to speak for him.

Sources: [Nanda–Mauryan War](https://en.wikipedia.org/wiki/Nanda–Mauryan_War) (Bhaddasala in the Milindapanha, the numbers, guards left in the countries), [Dhana Nanda](https://en.wikipedia.org/wiki/Dhana_Nanda), [Pataliputra](https://en.wikipedia.org/wiki/Pataliputra). Our own: the six villages, the grain, that Bhaddasala lives.

**Chapter 3 is built** as `seleucus` in the same file; the ground: [places/seleucus.md](places/seleucus.md). Rules: after more than a minute of quiet, seven times columns come to three crossings, one, two or three at once. Where they see enough for fifteen seconds (an elephant counts 4, a tired one 2, a man a half, the Samrat 6) they turn back without a blow. Where they see too little they come over. Elephants tire on the march and rest where they stand, so it matters where they wait. Some columns turn to another crossing at the last moment; the ferrymen give them away: such a column has left its baggage in the camp. Every dead man on either side, and every man of yours on his bank, adds bitterness; at a hundred nobody will talk. A crossing held by him for 25 seconds is lost (62 at the first try). At the end the Samrat rides to the tent, and at most six soldiers may stand near it. Practice players: `tools/tests/pulakeshin.mjs seleucus` (`show` is the good way, `chase` runs after every report).

> **Opening.** Seleucus was one of Alexander’s generals. Now he calls himself king, and he wants back what Alexander once held on the Indus. You are Samrat Chandragupta Maurya, and now it is yours. He has crossed the river with soldiers who have marched through half the world. But he has another enemy at home in the west, and he cannot stay long. Every week costs him more than it costs you. Do not destroy him. Show him at three crossings that you are too strong, and then have a tent put up.

> **What happened.** What happened on the Indus: there was a war, and it ended with a treaty. Whether there was a great battle nobody knows. Greek writers say that Seleucus gave up lands in the west and that the families were joined by a marriage. Who married whom they do not tell. In return he received five hundred elephants, and they helped him to win his great battle at home two years later. His envoy Megasthenes lived at Pataliputra and wrote a book about India. Only pieces of it are left. No Indian source mentions the war at all.

Sources: [Seleucid–Mauryan War](https://en.wikipedia.org/wiki/Seleucid–Mauryan_War), [Chandragupta Maurya](https://en.wikipedia.org/wiki/Chandragupta_Maurya). Our own: the crossings, the feint, the tent, that the two kings met.

### Ashoka. Made
Kalinga, about 261 BCE, W. Stories of a revolt at Taxila and of a war between brothers are legend; leave it at one chapter. The real ground: [docs/places/kalinga.md](places/kalinga.md). [Ashoka](https://en.wikipedia.org/wiki/Ashoka)

### Samudragupta. Nagar Age
Nearly everything stands in one praise poem on the [Allahabad pillar](https://en.wikipedia.org/wiki/Allahabad_Pillar). **One source, his own.** [Samudragupta](https://en.wikipedia.org/wiki/Samudragupta)

| Chapter | Known | Idea |
|---|---|---|
| 1. Three kings of the plain, W | Achyuta, Nagasena and Ganapatinaga "uprooted" | They come from three sides; beat each before they join |
| 2. The forest kings, W | Made his servants | Win them: whoever loses to you once then fights for you |
| 3. Kanchi, W | Twelve southern kings captured and set free, among them Vishnugopa | You must not keep what you win. Every king set free sends tribute, every one kept starts a revolt behind you |

**Chapter 1 is built** as `threekings` in `js/missions/samudragupta.js`; the ground: [places/kaushambi.md](places/kaushambi.md). Rules: three armies come one after another by three roads and want to join on a field west of the city; whoever is beaten alone goes home; when all who are left stand on the field, they storm the city. With each army a band of riders tries a gate, so the watch must stay. Inside the walls the wounded recover. Practice players: `tools/tests/pulakeshin.mjs threekings`.

> **Opening.** You are Samudragupta. Your father chose you before all others, and not everyone was glad. Now he is dead, and three kings of the plain think that you are weak: Achyuta, Nagasena and Ganapati. Each has an army about half as large as yours, or larger. Together they are too many. They come to Kaushambi by three roads, and not on the same day. Meet the first before the second is there.

> **What happened.** What happened about 340: A poem cut into a stone pillar says that he uprooted these kings alone, and in a moment. It was written by Harishena, a man of his own court, so it praises him. It does not say where they fought. That it was Kaushambi, and that they came by three roads, is a guess. The size of the armies is ours too. The same poem says that his body was covered with the scars of a hundred wounds, and calls him a poet and a musician. The pillar is Ashoka’s, six centuries older than the poem. Most think that it first stood in Kaushambi. Today it stands at Prayagraj.

Sources: [Allahabad pillar](https://en.wikipedia.org/wiki/Allahabad_Pillar), Bhandarkar's translation: verse 4 (his father embraced him; "looked up with sad faces by others of equal birth"), verse 7 ("having singly and in a moment uprooted Achyuta and Nāgāsēna and Gaṇapati"), lines 17 to 18 (the scars), lines 27 to 28 (music, "King of Poets"). [Samudragupta](https://en.wikipedia.org/wiki/Samudragupta): the third name is restored, the stone is broken there; his reign begins between about 319 and 350. Kaushambi as the field was K. P. Jayaswal's idea; later historians reject much of what he wrote on the Nagas. We know him and his critics only from extracts in a search engine. Our own: the year 340, the armies, the roads, the riders.

**Chapter 2 is built** as `forestkings` in `js/missions/samudragupta_far.js`; the ground: [places/khoh.md](places/khoh.md). Rules: five valleys, a king in each. His men stand on the road before the village, he stands behind them, and a second path leads to his back. Whoever wounds the king wins all his men who are still alive. If half of them fall first, the king goes to the great king in the long valley and is lost. Every king who joins brings 48 seconds of grain; without grain the army goes home. When the great king is attacked, all who are still free come to help him. Practice players: `tools/tests/pulakeshin.mjs forestkings` (`paths` is the good way).

> **Opening.** You are Samrat Samudragupta. The great plain is yours, but south of it the hills begin, and in every valley of the hills rules another king. The forest kings pay nobody, and no army has ever counted them. You could fight them one by one until the valleys are empty. But then you would rule over trees. You need these men. They know the paths to the south, and you want to go there. So win them. Every one of them stands behind his warriors, and to every one there is a second path.

> **What happened.** What happened about 345: The poem on the pillar has only a few words about it: he made all the kings of the forest his servants. It does not say how, and it gives no names. The kings in this game, their names and their valleys are ours. The hills are real. A hundred and thirty years later lords who served the Guptas ruled here. They wrote on copper plates that they held Dabhala together with the eighteen kingdoms of the forest. Some of these plates were found at Khoh, where your camp stands. We know the forest kings only from the words of those who conquered them. What they themselves thought about it nobody wrote down.

Sources: [Campaigns of Samudragupta](https://en.wikipedia.org/wiki/Campaigns_of_Samudragupta) (the forest kings became servants; Dabhala near Jabalpur; eighteen forest kingdoms in later inscriptions; the page asks for better references there), [Samudragupta](https://en.wikipedia.org/wiki/Samudragupta), [Parivrajaka dynasty](https://en.wikipedia.org/wiki/Parivrajaka_dynasty) (Hastin from about 475, plates found at Khoh, the eighteen forest kingdoms). Our own: the year 345, five kings, their names, their valleys, the grain.

**Chapter 3 is built** as `kanchi` in `js/missions/samudragupta_far.js`; the ground: [places/kanchi.md](places/kanchi.md). Rules: three kings camp around Kanchi. Each is taken alive, and then the player has 25 seconds to decide. Set free, he goes home and sends rice and six men. Kept, his treasure pays sixteen men at once, but every 46 seconds his people come to the camp to fetch him, each time more. If all three were set free, Vishnugopa opens his gate and fights in the open; otherwise he stays behind the wall with more men. Whoever goes to the gate first has the kings behind him and the city before him. After about six minutes the rains come and the way home is shut. Practice players: `tools/tests/pulakeshin.mjs kanchi` (`mercy` is the good way, `one` keeps the first king).

> **Opening.** You are Samrat Samudragupta. For months you have marched along the eastern coast, and king after king has bowed. Now you stand before Kanchi, more than a thousand kilometres from home. Prince Vishnugopa holds the city for his young nephew. Three kings have come to help him, and each has his camp outside the walls. Take them alive. Then you must decide what to do with them. A prisoner’s treasure pays for many swords. But his people will want him back, and your road home is long.

> **What happened.** What happened about 350: The poem on the pillar names twelve kings of the south. It says that Samudragupta captured them and then showed them the favour of setting them free. The kings of this battle are among them: Vishnugopa of Kanchi, Ugrasena of Palakka, Hastivarman of Vengi and Nilaraja of Avamukta. He could not have ruled lands so far away, and most historians think that the kings kept their thrones and sent him gifts. Some think that the southern kings stood together against him, and even that he turned back early and his poet covered it up. For this there is no proof. Nobody wrote down where they fought. That all of them met at Kanchi, on one day, is ours. The Pallavas ruled in Kanchi for more than five hundred years after him.

Sources: [Samudragupta](https://en.wikipedia.org/wiki/Samudragupta) (the twelve kings, where their lands may have been, capture and release; the idea of a league of the southern kings and of a retreat is Jouveau-Dubreuil's, and Agrawal sees no proof), [Campaigns of Samudragupta](https://en.wikipedia.org/wiki/Campaigns_of_Samudragupta) (Vishnugopa may have ruled for his nephew Skandavarman). Our own: that four of the kings stood at Kanchi together, the camps, the treasure, the revolts, the rains.

### Skandagupta. Nagar Age
[Skandagupta](https://en.wikipedia.org/wiki/Skandagupta), from the Bhitari and Junagadh inscriptions. **The pillar speaks about him; he had it set up himself.** The name Pushyamitra is a disputed reading.

| Chapter | Known | Idea |
|---|---|---|
| 1. A night on the bare earth, W | A dangerous enemy had shaken the dynasty; he slept on the ground | You begin with a beaten army at night, and must gather it by campfires |
| 2. The Hunas (about 455), W | Victory claimed, place unknown | Horse archers that burn farms. Keep the empire's granaries, not the ground |

### Yashodharman (Aulikara of Mandsaur). Nagar Age
[Yashodharman](https://en.wikipedia.org/wiki/Yashodharman), [Battle of Sondani](https://en.wikipedia.org/wiki/Battle_of_Sondani). **His own pillars.** Whether Narasimhagupta took part is doubtful.

| Chapter | Known | Idea |
|---|---|---|
| 1. Risthal (before 515), W | Prakashadharma beat Toramana | Take the enemy king's elephants alive |
| 2. Sondani (528), W | Mihirakula had to bow | An alliance: each ally has his own wish, and leaves if it is not kept |

### Pulakeshin II (Chalukya). Kila Age
[Pulakeshin II](https://en.wikipedia.org/wiki/Pulakeshin_II), [Narmada](https://en.wikipedia.org/wiki/Battle_of_Narmada), [Vatapi](https://en.wikipedia.org/wiki/Battle_of_Vatapi). From the Aihole poem of his own court, and from the traveller Xuanzang.

| Chapter | Known | Idea |
|---|---|---|
| 1. The uncle (about 610), W | Civil war against Mangalesha | Two halls with the same flag; people choose the one that feeds them |
| 2. Puri of the western sea, W | An island town of the Konkan Mauryas attacked by ships | First boats. Date unknown |
| 3. Narmada (winter 618 to 619, or about 612), W | Harsha was turned back; elephants fell | Hold several passes with few men and move them faster than he moves |
| 4. Vatapi (642), L | The Pallavas took the capital; he is presumed killed | Your last stand; the same map is Chapter 2 of the next campaign from the other side |

**Chapter 1 is built** as `uncle` in `js/missions/pulakeshin_early.js`; the ground: [places/uncle.md](places/uncle.md). Rules: carts bring grain from your store to seven villages; a fed village sends men; the uncle's riders fetch grain from the same villages, and without it his great army goes home man by man. A cart that is caught loses only its grain. After about five and a half minutes he marches on your store with what he has left. Practice players: `tools/tests/pulakeshin.mjs`.

> **Opening.** You are Pulakeshin. When your father died you were a child, and his brother Mangalesha took the throne. Only until you are grown, people said. Now you are grown, and he wants to give it to his own son. So you left Vatapi with a few friends. Your uncle has the great army, and it carries your own flag. But an army must eat, and his men take their grain from the villages. You have a store of grain and a few carts. The villages will follow the one who feeds them.

> **What happened.** What happened about 610: Pulakeshin came back from exile, and Mangalesha lost, as the poem at Aihole says, his kingdom and his life. The poem was written by Pulakeshin’s own poet, so we hear only one side. Kings of a later house wrote that the uncle had only kept the throne for him and gave it back in peace. Most historians believe the older poem. Mangalesha had been a strong king, and he had the great third cave of Badami made when he was still a prince. Where they fought is not certain: a stone at Peddavaduguru tells of a victory over a “Ranavikrama”, and that was a title of Mangalesha, but some think another king was meant. When it was over, two more lords, Appayika and Govinda, came against the young king from beyond the river Bhima. He won one of them as a friend and beat the other. The grain and the villages in this game are ours.

Sources: [Mangalesha](https://en.wikipedia.org/wiki/Mangalesha), [Pulakeshin II](https://en.wikipedia.org/wiki/Pulakeshin_II) (after Dikshit 1980, Nilakanta Sastri 1960, Ramesh 1984), [Aihole inscription](https://en.wikipedia.org/wiki/Aihole_inscription) (verses 13 to 18). The sources disagree on Mangalesha: his own nephew's poem says that he lost his life; the kings of Kalyani wrote that he gave the throne back.

**Chapter 2 is built** as `puri` in `js/missions/pulakeshin_puri.js`; the ground: [places/rajapuri.md](places/rajapuri.md). Rules: a tidal creek cuts the headland of Puri off. Low water lasts 44 seconds, high water 50. At low water three fords can be waded; whoever is still in the creek when the sea comes back is swept to the bank and loses nearly half his strength. The ships are not seen: wherever the player has held a quay for seven seconds, they land men. When the water has risen behind him, the town comes out. Boats bring new men into the harbour until it is taken. Won when the lord of Puri is wounded and the harbour is held; after six minutes the wind turns. Practice players: `tools/tests/pulakeshin.mjs puri` (`ebb` is the good way).

> **Opening.** You are Pulakeshin, king of the Chalukyas. While you and your uncle fought over the throne, the lords of the coast stopped sending tribute. They are the Mauryas of the Konkan, and they carry the name of a very old and very great house. Their town is Puri, and people call it the Fortune of the western sea. It lies on a headland. Behind it is the sea, and before it is a creek that fills and empties twice a day. Your ships already wait off the coast. But a ship needs a landing place, and the landing places belong to Puri.

> **What happened.** What happened about 615: The poem at Aihole says that Pulakeshin besieged Puri with hundreds of ships, and that the sea looked like the sky and the sky like the sea. It was written by his own poet. After that nobody hears of the Mauryas of the Konkan as kings again. The year is not known. Nor is the place: many think that Puri was the island of Elephanta near Mumbai, others look for it on Salsette or here, at Rajapuri. We chose Rajapuri because an army can get there on foot. Whether these Mauryas really came from the family of Samrat Ashoka nobody can prove. The creek and the hills are real. That the headland was cut off at high water, and the march over the fords, are ours. You have to imagine the ships.

Sources: [Aihole inscription](https://en.wikipedia.org/wiki/Aihole_inscription) (verses 19 to 22, Kielhorn's translation), [Mauryas of Puri](https://en.wikipedia.org/wiki/Mauryas_of_Puri) (Elephanta, Salsette or Rajapuri; hundreds of ships; whether they were Mauryas at all is doubted by some), [Pulakeshin II](https://en.wikipedia.org/wiki/Pulakeshin_II). Our own: the year 615, the choice of Rajapuri, the tidal creek around the headland, the quays, the march on foot.

**Chapter 3 is built** as `narmada` in `js/missions/pulakeshin.js`; the ground and the choice of the place: [places/narmada.md](places/narmada.md). Rules: dust rises over a pass before anybody comes; a man near the pass sees whether it is an army or a trick; elephants are clumsy on the steep paths. Practice players: `tools/tests/pulakeshin.mjs`.

> **Opening.** You are Pulakeshin, king of the Chalukyas and lord of the Deccan. North of you rules Harsha. Many kings have bowed to him, and now he comes for the south. Between his army and yours stand the Vindhya hills, and three passes lead through them down to the river Narmada. He has more men than you, and he can choose his road. But whoever comes down from the hills comes in a thin line, and elephants do not like steep paths. Leave a few men at every pass, and keep the rest together where they can reach all three. And do not believe every cloud of dust.

> **What happened.** Harsha, the most powerful king of the north, came as far as the river and had to turn back. Pulakeshin’s own poet Ravikirti wrote it on a wall at Aihole: Harsha’s elephants fell, and his joy melted away in fear. It is a play on words, for the name Harsha means joy. That is the poem of a winner. But the pilgrim Xuanzang, who was Harsha’s guest and admired him, also writes that he could not subdue the people of Maharashtra. Harsha’s own poet says nothing of it. Where on the river it happened nobody knows, and the year is disputed: some say the winter of 618, others about 612. The poem can also be read to say that Pulakeshin then tried to cross the hills himself, and could not. One reading of the pilgrim’s words even has Harsha win a second battle. In the end the river stayed the border between them. The place at Maheshwar and the three passes are ours.

**Chapter 4 is built** as `vatapi` in the same file; the ground: [places/vatapi.md](places/vatapi.md). Rules: archers on a hill shoot much further and harder, for both sides; each hill can be climbed from the town and from behind; both hills lost, or the town, is the end. By day the whole army stands behind the camp, so nobody can win there. After dark Paranjothi comes to the tents, and his men sleep. Two fires watch the road: whoever is seen there wakes them all; whoever goes by the southern hill finds them asleep. When it gets light, new men have come.

> **Opening.** You are Pulakeshin, and you have been king for more than thirty years. You once humbled the Pallavas before Kanchi. Then you marched there again, and three times they threw you back. Now they have followed you home. Their general Paranjothi stands on the plain before Vatapi, your capital, with more men than you have left. The town lies at the mouth of a ravine between two rocky hills, and behind it is the lake. Whoever holds the hills looks down into the streets. Hold both hills and the town until dark. At night your men know the paths, and his do not.

> **What happened.** What happened in 642: Vatapi fell. The Pallava king Narasimha took the name “Taker of Vatapi”, and an inscription of his is still to be seen in the town. Pulakeshin is not heard of again. He is presumed to have died in the battle, but no record of the time that we know tells how. Later tales say that the town was burnt to the ground; we do not know. The Pallavas held it for about twelve years. Then Pulakeshin’s son Vikramaditya won it back, and the house of the Chalukyas ruled for about a century more, until 753. Both houses fought each other for generations, and both were great builders: the caves of Badami are the work of the Chalukyas, and the stone monuments of Mamallapuram that of the Pallavas. In his first war before Kanchi both sides claimed the victory. The night attack in this game is ours.

Sources: [Battle of Vatapi](https://en.wikipedia.org/wiki/Battle_of_Vatapi), [Pulakeshin II](https://en.wikipedia.org/wiki/Pulakeshin_II) (Pullalur is claimed by both sides), [Narasimhavarman I](https://en.wikipedia.org/wiki/Narasimhavarman_I) (says plainly that Pulakeshin was killed), [Chalukya dynasty](https://en.wikipedia.org/wiki/Chalukya_dynasty) (end in 753).

### Narasimhavarman (Pallava). Kila Age
[Narasimhavarman I](https://en.wikipedia.org/wiki/Narasimhavarman_I), [Manimangala](https://en.wikipedia.org/wiki/Battle_of_Manimangala). Pallava grants.

| Chapter | Known | Idea |
|---|---|---|
| 1. Manimangala, W | Pulakeshin beaten near Kanchi, also at Pariyala and Suramara | The enemy is already in your suburbs. Three small fights in one long day |
| 2. Vatapi (642), W | Under the general Paranjothi | A long march: whoever you leave to guard the road is missing at the wall. **No temple is attacked** |
| 3. Manavarman's ships, W on the second try | He helped a prince of Lanka to his throne | The first fleet fails. Know the wind. Needs boats |

### The Shield of the West. Kila Age
Not one hero but several: [Nagabhata I](https://en.wikipedia.org/wiki/Nagabhata_I), [Pulakeshin of Navsari](https://en.wikipedia.org/wiki/Avanijanashraya_Pulakeshin), [Umayyad campaigns](https://en.wikipedia.org/wiki/Umayyad_campaigns_in_India), [Navsari](https://en.wikipedia.org/wiki/Battle_of_Navsari). **Bappa Rawal** is half legend and stays out as a playable hero. The Arabs were governors at the edge of a far empire, with local soldiers beside them.

| Chapter | Known | Idea |
|---|---|---|
| 1. Ujjain (about 725 to 730), W | Nagabhata I turned an army back; dates uncertain | Fast raiders with full saddlebags: catch them on the way home |
| 2. Valabhi (about 736), W | Jayabhata IV, by his own grant | You are the small ally who holds until the great one arrives |
| 3. Navsari (738 or 739), W | Avanijanashraya Pulakeshin, by his own grant; the king gave him four titles | A foot army against horse in the open: find ground that they dislike |

### Rajaraja Chola. Kila Age
[Rajaraja I](https://en.wikipedia.org/wiki/Rajaraja_I). His own inscriptions. **Lanka in 993 is not played:** the old city of Anuradhapura was ruined in that war, monasteries included. Tell it.

| Chapter | Known | Idea |
|---|---|---|
| 1. Kandalur Salai (about 988), W | He "destroyed the ships" there; who was the enemy is uncertain | Burn the boats on the beach before they can put to sea |
| 2. Vengi (about 1000), W | Against Jata Choda Bhima | Bring an exiled king home, alive |
| 3. Satyashraya (about 1003 to 1008), W | War with the Western Chalukyas; their records speak of great cruelty by the Chola army | Elephants against spears, and a river to get back over |

### Rajendra Chola. Kila Age
[Rajendra I](https://en.wikipedia.org/wiki/Rajendra_I), [Ganges](https://en.wikipedia.org/wiki/Chola_Expedition_of_the_Ganges), [Srivijaya](https://en.wikipedia.org/wiki/Chola_invasion_of_Srivijaya). The 900,000 men that Wikipedia gives him at Maski are impossible.

| Chapter | Known | Idea |
|---|---|---|
| 1. Maski (1020 or 1021), W | Jayasimha II "turned his back" | Two fronts: one general in the north-east, you in the west, and one reserve |
| 2. To the Ganges (about 1022), W | Led by his generals, not by him. A raid, not a conquest | A line of march as long as India: bring one jar of water home |
| 3. The ships (1025), W | Took the king of Srivijaya; a raid over the sea; why, is unclear | Sail with the wind and come from the side where nobody watches. **Here the Indian side is the attacker.** Say so. The player takes the war gate, not the monasteries |

### Naiki Devi (Chaulukya of Gujarat). Kila Age
- **Known:** 1178, near Mount Abu. Muhammad of Ghor's army, tired by the desert, was beaten. The king was the child Mularaja II. That his mother Naiki Devi led the army with the boy in her lap is told by Merutunga about 130 years later, an author whom modern scholars call unreliable; an older poem says that she gave her son the army. Persian writers name Bhima II. Kirtipala of Jalor and Kelhana of Nadol claim a share. Sources: [Kasahrada](https://en.wikipedia.org/wiki/Battle_of_Kasahrada), [Naiki Devi](https://en.wikipedia.org/wiki/Naiki_Devi).
- **Game:** Win: Muhammad leaves the field. Lose: the queen or the boy falls. **Idea:** the enemy arrives thirsty, and the only water lies behind you. Your allies come one by one, but only as long as they can see the child king's elephant; so he must be seen, and must be safe. **Needs:** heroine on elephant. The Ghurids exist.

> **Opening.** Your husband the king is dead, and the new king is your son Mularaja, a child. You are Naiki Devi, and you rule Gujarat for him. From Ghazni comes Muhammad of Ghor. He has crossed the desert and taken Nadol on his way. His men and horses are thirsty, and he believes that a child cannot defend a kingdom. North of you his road runs through a narrow way between Mount Abu and the hills. Behind you is the river, and there is no other water for so many. The lords of Nadol and Jalor wait with their riders. The lord of Abu lies hidden in the woods above the narrow way. Take your son up on the elephant, and let them see their king.

> **What happened.** The army of Ghor was beaten so badly that Muhammad never again came by this road. That is sure: the writers of his own side say it. An inscription of the Chauhans praises Kirtipala for beating the Turks at Kasahrada, and one of the next king says that even a woman could defeat them. It is also sure that the king was a child. Whether his mother led the battle herself we do not know. The tale of the queen with her son in her lap was written down more than a century later. So was the tale that the lord of Abu let the enemy into a pass and closed it behind him. But she was regent, and somebody made the decisions. Some historians place the battle a little later, under his brother Bhima, because the writers of Ghor name him. Mularaja died soon afterwards, still young, and what became of her nobody has written down. Muhammad turned north instead, to the Punjab, and from there to Tarain. In 1197 his general Aybak won a battle near the same place and plundered the capital of Gujarat.

**Built** as `kasahrada` in `js/missions/naiki.js`; the ground and the choice of the place: [places/kasahrada.md](places/kasahrada.md). Rules: two lords join only when they have seen the child king; the thirst of the whole enemy army grows slowly, and fast once the narrow way is shut behind all of it; thirsty men are slow and weak; whoever of them reaches the river unhindered drinks for all. Shut too early, the rear guard is still outside and breaks the bolt; never shut, new riders bring water. Practice players: `tools/tests/naiki.mjs`.

### Rudrama Devi (Kakatiya of Warangal). Kila to Shahi Age
[Rudrama Devi](https://en.wikipedia.org/wiki/Rudrama_Devi). Inscriptions, and the *Pratapa-charitra*, a book of the 17th century.

| Chapter | Known | Idea |
|---|---|---|
| 1. The lords who would not (1260s), W | A revolt; that two half-brothers took Warangal stands only in the late book | Loyal chiefs declare for you one by one as you show yourself before their halls |
| 2. Mahadeva at Warangal (about 1268 to 1270), W | She beat off the Yadava king; both sides claim the victory | Fifteen days of siege, then a chase. Two walls and a wet ditch, which she built herself |
| 3. Ambadeva (1289), L | She was killed, with her general Mallikarjuna, probably in the war against her vassal Ambadeva. She was about seventy **(m)** | An old queen: weak in body, but no man near her runs away |

### Krishnadevaraya (Vijayanagara). Shahi Age
[Krishnadevaraya](https://en.wikipedia.org/wiki/Krishnadevaraya), [Raichur](https://en.wikipedia.org/wiki/Battle_of_Raichur), [Eaton on Raichur](https://www.cambridge.org/core/journals/modern-asian-studies/article/kiss-my-foot-said-the-king-firearms-diplomacy-and-the-battle-for-raichur-1520/C1119D2078354BEEC93D5F35517A700F) (x). Muslims served in his army, Hindus in Bijapur's; historians reject the picture of a war of religions.

| Chapter | Known | Idea |
|---|---|---|
| 1. The first year (1509), W | The Bahmani Sultan and his lords beaten; the wounded Sultan later put back on his throne | Win against five allies by making one of them your friend |
| 2. Udayagiri (1512 or 1513 to 1514), W | A hill fort starved out after a year or more | Cut a road up the mountain, tile by tile |
| 3. Kondavidu (1515), W | Hard siege; the minister Timmarasu; the Gajapati king later gave a daughter in marriage | Timmarasu buys knowledge: gold shows you the hidden gate |
| 4. Raichur (May 1520), W | Bijapur had far better guns. The first line broke; the king rode in himself. Portuguese musketeers under Figueiredo shot the defenders off the wall. 16,000 of his own dead are reported | Guns fire one great volley and are then silent for long: whoever stands the first volley, wins |

**Chapter 1 is built** as `diwani` in `js/missions/krishnadevaraya.js`; the ground: [places/diwani.md](places/diwani.md). Rules: five camps lie far from each other. Whoever is attacked sends riders with letters along the roads to his neighbours; a lord who reads one calls in eighteen more men (easy three), thinks for twelve seconds and then sends more than half of his men, if the fight still lasts; and the lords agree sooner. Three of your men beside a rider stop him. When a camp has fallen the others are on their guard for eighty seconds: whoever attacks then has all of them against him. After that they quarrel, and if nothing happens for a little more than two minutes they agree and ride to one place, and that is the end. When two are beaten, one packs and goes home; let him. The Sultan rides out when his camp is attacked. At half his strength he falls, and those who do not take their men back from him kill him, which loses the battle. Then the rest stand before Kovilkonda, where the fort sends them men, twice at most. Lords do not die here, they go home; what became of Yusuf Adil Khan is open, and the true story says so. Practice players: `node tools/tests/pulakeshin.mjs diwani standard good 1`. The names of the lords: [the expedition of 1509](https://en.wikipedia.org/wiki/Krishnadevaraya%27s_Bahmani_expedition), after Sarma 1992; which camp stood where is invented.

### Hemu. Shahi Age
[Hemu](https://en.wikipedia.org/wiki/Hemu), [Tughlaqabad](https://en.wikipedia.org/wiki/Battle_of_Tughlaqabad), [Second Panipat](https://en.wikipedia.org/wiki/Second_Battle_of_Panipat), [panipat.gov.in](https://panipat.gov.in/second-battle/) (x). A Hindu merchant's son at the head of a mostly Afghan army. "22 victories" is a reported number.

| Chapter | Known | Idea |
|---|---|---|
| 1. Chunar and the east (1553 to 1555), W | Beat rebels for Adil Shah; thinly described | You are a minister: buy food and pay before you fight |
| 2. Delhi (7 October 1556), W | The Mughal wings chased too far; he struck with 300 elephants held back | Hold a reserve that you may use once, at the right moment |
| 3. Panipat (5 November 1556), L | His guns had been captured before the battle. A ditch stopped the elephants. An arrow hit his eye | First save your guns on the road. Then Hemu must stay visible high on his elephant, which makes him the easiest target. In the ending: he was beheaded as a prisoner. That young Akbar refused to strike is probably a later story |

### Sambhaji. Shahi Age
[Sambhaji](https://en.wikipedia.org/wiki/Sambhaji), [Wai](https://en.wikipedia.org/wiki/Battle_of_Wai), [Execution](https://en.wikipedia.org/wiki/Execution_of_Sambhaji). **Burhanpur 1681 is not played:** the city was plundered and its people were abused. The ending of Chapter 1 says so.

| Chapter | Known | Idea |
|---|---|---|
| 1. Ramsej (1682 onwards), W | A small fort held for years; from memory **(m)**, our Wikipedia page did not have it. A wooden cannon is tradition | Sham: painted guns and sham men on the wall keep the enemy away, until he sees through them |
| 2. Wai (December 1687), W | Won, but the general Hambirrao was killed by a cannonball | You win only if you win early; every minute the guns come closer to Hambirrao |
| 3. Sangameshwar (February 1689), L | Captured by Muqarrab Khan. Later tortured and put to death; how he bore it is told most fully in later books | Get the king out by the river with a handful of men. **The execution is told in one sentence, without pictures** |

### Tarabai and the long war. Shahi Age
[Rajaram I](https://en.wikipedia.org/wiki/Rajaram_I), [Santaji Ghorpade](https://en.wikipedia.org/wiki/Santaji_Ghorpade), [Siege of Jinji](https://en.wikipedia.org/wiki/Siege_of_Jinji), [Tarabai](https://en.wikipedia.org/wiki/Tarabai), [Satara](https://en.wikipedia.org/wiki/Battle_of_Satara) (x), [Panhala 1701](https://en.wikipedia.org/wiki/Siege_of_Panhala_(1701)) (x).

| Chapter | Known | Idea |
|---|---|---|
| 1. The way to Jinji (1689), W | Rajaram escaped in disguise; Queen Chennamma of Keladi let him through | Eight hundred kilometres in disguise: whoever draws his sword is recognised |
| 2. Dodderi (November 1695), W | Santaji trapped Qasim Khan, who died there | Burn the baggage, shut the small fort, and let hunger do the rest |
| 3. Satara (December 1699 to April 1700), L | Aurangzeb himself came. A mine buried many of his own men. The king died in March, and his widow took command | Hold until the message arrives that the king is dead; then the garrison must choose anew to fight |
| 4. Panhala (1701), L | Given up for money in May | **Sell the fort.** You will lose it in any case: hold it so long that he pays the highest price, and get everybody out. This was her policy in many forts |
| 5. Over the Narmada (1705 to 1706), W | Raids into Malwa and Gujarat; Dhanaji at Ratanpur | While he besieges your hills, you go to his provinces. Two maps, one army |

### Hyder Ali and Tipu Sultan (Mysore). Shahi buildings, 18th century
Seen only as extracts, because Wikipedia stopped answering us: [Anglo-Mysore Wars](https://en.wikipedia.org/wiki/Anglo-Mysore_Wars) (x), [Pollilur](https://en.wikipedia.org/wiki/Battle_of_Pollilur_(1780)) (x), [Seringapatam 1799](https://en.wikipedia.org/wiki/Siege_of_Seringapatam_(1799)) (x), [World History Encyclopedia](https://www.worldhistory.org/Anglo-Mysore_Wars) (x), [History Today](https://www.historytoday.com/archive/months-past/tipu-sultan-killed-seringapatam) (x). Outside force: the Company; but Hyderabad, the Marathas and Travancore often stood on its side. **Tipu is judged very differently in Karnataka, Kerala and Coorg**, because of forced removals and conversions there. The endings must say that these are recorded. His attack on Travancore in 1789 and 1790 is told, not played.

| Chapter | Known | Idea |
|---|---|---|
| 1. Tiruvannamalai (1767), L | Hyder and the Nizam against Colonel Smith | Your ally may leave you; keep your guns moving backwards |
| 2. Pollilur (10 September 1780), W | Baillie's 3,800 or so were destroyed; two ammunition carts blew up in their square | Rockets frighten more than they kill. Keep Munro, a day away, from coming |
| 3. Porto Novo (1 July 1781), L | Coote beat Hyder by the sea | Break him before his ships come close enough to fire |
| 4. Annagudi (18 February 1782), W | Tipu took Braithwaite's force; place also given as Kumbakonam | Three days round a square that must not break out |
| 5. Mangalore (May 1783 to January 1784), W by treaty | A long siege; a peace on equal terms | Rain, hunger and a truce that both sides bend |
| 6. Srirangapatna (April to 4 May 1799), L | Stormed. Tipu died at the gate, sword in hand. That Mir Sadiq was bribed is an accusation. The town was plundered by the victors | Last stand in rings: river, outer wall, inner wall. A part of the garrison is called away to be paid, on the worst day |

## 9. Added, dropped, and left for the owner

**Added**
- **Delhi against the Mongols** (3 chapters: Kili 1299 W; Siri 1303 W **(m)**; Amroha 20 December 1305 W). By the owner's own rule the Indian side here is Alauddin Khalji's Delhi. It also shows the man who destroyed Hammira as a defender of the country. [Kili](https://en.wikipedia.org/wiki/Battle_of_Kili), [Amroha](https://en.wikipedia.org/wiki/Battle_of_Amroha) (x), [historyofwar.org](https://www.historyofwar.org/articles/battles_kili.html) (x). Idea for Kili: Zafar Khan charges too far, and you must choose between saving him and holding the line. In history nobody helped him.
- **Malik Ambar** (2 chapters: the harassing of a Mughal army on the march, W **(m)**; Bhatvadi 1624, W). An Ethiopian who was sold as a slave and came to rule Ahmednagar. Shivaji's grandfather and father served him. At Bhatvadi he opened a dam and drowned the roads around the enemy camp: an idea that no other chapter has. [Bhatvadi](https://en.wikipedia.org/wiki/Battle_of_Bhatvadi) (x), [Sahapedia](https://www.sahapedia.org/looking-ambars-khadki-ethiopians-odyssey-deccan) (x).
- **Velu Nachiyar** (2 chapters: Kalaiyarkoil 1772, L; Sivaganga 1780, W). Queen who took her land back with Hyder Ali's help. That Kuyili burnt herself in the powder store is **tradition**; do not turn it into something the player orders. [Velu Nachiyar](https://en.wikipedia.org/wiki/Velu_Nachiyar) (x), [Live History India](https://livehistoryindia.com/story/herstory/velu-nachiyar) (x).

**Dropped or postponed**
- **Lalitaditya of Kashmir.** Only his victory over Yashovarman of Kannauj, and fights beside the Tang against the Tibetans, are credible. The great conquests come from a book written 400 years later. Later, perhaps, as two chapters under the words "Kashmir tells". [Lalitaditya](https://en.wikipedia.org/wiki/Lalitaditya_Muktapida)
- **Bappa Rawal, Suhaldev, Agnivansha heroes:** legend, or nearly so.
- **Gautamiputra Satakarni, Kharavela, Harsha, Mihira Bhoja:** we know that they won, not how. Fine as opponents or free matches.
- **Third Panipat (1761):** a single battle without a campaign, but a great one, Marathas under Sadashivrao with the Muslim gunner Ibrahim Khan Gardi against Ahmad Shah Durrani, from outside. Worth one chapter of its own after Bajirao.

**Banda Singh Bahadur: not for now.** Reasons for him: he was a soldier and commander, not a Guru; he won at Chappar Chiri on 12 May 1710, gave land to those who tilled it, and held out for months at Gurdas Nangal in 1715. Reasons against: after Chappar Chiri the town of Sirhind was sacked, and sources quarrel about how its people were treated; his young son was killed before his eyes; and part of the Sikh community honours him almost as a religious figure. His campaign cannot be told without the killing of the young sons of Guru Gobind Singh. We could make it respectfully only with Sikh readers beside us. Ask them first. Until then he can be named in Bajirao's time, not drawn. [Chappar Chiri](https://en.wikipedia.org/wiki/Battle_of_Chappar_Chiri) (x), [Siege of Sirhind](https://en.wikipedia.org/wiki/Siege_of_Sirhind) (x).

**For the owner to decide**
1. Should an Indian ruler who fought other Indians, such as Akbar, Sher Shah or Raziya, have a campaign too? By the rule it would be allowed. `docs/characters.md` has them as heroes. It would be the clearest sign that nobody is the villain.
2. Tipu Sultan: play him with an honest text, or play only Hyder Ali? Some players will object either way.
3. Marathas after 1720 against Bengal and Rajasthan: we suggest no campaign, because those were mostly raids on villages.

## 10. Check for fairness

| Question | Answer |
|---|---|
| Does any chapter ask the player to attack a sacred building? | No. Places at risk: Vatapi, Kanchi, Srivijaya, Colachel (a church by the beach), Hampi and Goa. If such a building stands on the map it is a Wonder in the rules and cannot be harmed |
| Does any chapter reward harm to unarmed people? | No. Surat, Burhanpur, Lanka 993 and Javli are told, not played. Pune 1663 and Gogunda are lost if an unarmed person is killed by your side. At Mahoba nobody unarmed can be hurt, and robbing a village costs you the road |
| Where was the truth worse than our game? | Pune 1663, Ponda 1675, Chittor 1568, Mahoba 1182, Srirangapatna 1799. The ending says so each time |
| Is anyone simply the villain? | No. Man Singh, Shaista Khan, Dilir Khan, Rahim, Rai Bagan, Ram Singh, De Lannoy and Alauddin each have a human sentence. Aurangzeb still needs one when Tarabai's texts are written |
| Is religion made the cause? | Only as quoted: Akbar's letter after Chittor and Babur before Khanwa. Against that stand Hakim Khan Sur, Hasan Khan Mewati, Hammira's guests, Siddi Hilal, Daulat Khan, Bagh Hazarika, and the Rajputs with Akbar and Aurangzeb |
| Are defeats told as defeats? | Yes: Chittor, Haldighati, Kumbhalgarh, Purandar, Second Tarain, Ranthambore, Khanwa, Narrai, Sonpet, Alaboi, Vatapi, Porto Novo, Srirangapatna |
| Death by fire of the women | One plain sentence in the ending, with no praise and no picture |
| Execution of prisoners | One sentence, no picture: Prithviraj, Hemu, Sambhaji, Muhammad Shah |

## 11. All chapters on one page

W won, L lost, T treaty or draw, in history, seen from the player's side. **Bold:** made. *Italic:* weak sources.

| Legend | Chapters |
|---|---|
| Porus | **Hydaspes 326 BCE L** |
| Chandragupta | *Pataliputra I L*, *Pataliputra II W*, Seleucus 305 BCE T |
| Ashoka | **Kalinga c. 261 BCE W** |
| Samudragupta | *Three kings W*, *Forest kings W*, *Kanchi W* |
| Skandagupta | *Bare earth W*, *Hunas c. 455 W* |
| Yashodharman | *Risthal W*, Sondani 528 W |
| Pulakeshin II | The uncle c. 610 W, *Puri W*, Narmada c. 618 W, Vatapi 642 L |
| Narasimhavarman | Manimangala W, Vatapi 642 W, *Lanka W* |
| Shield of the West | *Ujjain c. 725 W*, *Valabhi 736 W*, Navsari 738 W |
| Rajaraja | *Kandalur c. 988 W*, Vengi c. 1000 W, Satyashraya c. 1005 W |
| Rajendra | Maski c. 1020 W, Ganges c. 1022 W, Srivijaya 1025 W |
| Naiki Devi | Kasahrada 1178 W |
| Prithviraj | **The Cousin c. 1180 W**, **Mahoba 1182 W**, **First Tarain 1191 W**, **Second Tarain 1192 L** |
| Rudrama Devi | *Revolt W*, Warangal c. 1270 W, Ambadeva 1289 L |
| Hammira | First siege 1291 W, *The Guests 1300 W*, The Stone 1301 W, Last Gate 1301 L |
| Delhi against the Mongols | Kili 1299 W, Siri 1303 W, Amroha 1305 W |
| Krishnadevaraya | 1509 W, Udayagiri 1514 W, Kondavidu 1515 W, Raichur 1520 W |
| Rana Sanga | Khatoli 1517 W, *Dholpur 1518 W*, Gagron 1519 W, Bayana 1527 W, Khanwa 1527 L |
| Hemu | *The east 1555 W*, Delhi 1556 W, Panipat 1556 L |
| Durgavati | *Baz Bahadur W*, Narrai, first day 1564 W, second day L |
| Pratap 1 | Chittor 1568 L, Haldighati 1576 L, *Gogunda 1576 W*, *Mohi 1576 W* |
| Pratap 2 | Kumbhalgarh 1578 L, *Dewair 1582 W*, The Last Hunt 1585 W |
| Chand Bibi | Ahmednagar 1596 T, Sonpet 1597 L |
| Malik Ambar | *On the march W*, Bhatvadi 1624 W |
| Lachit | Itakhuli 1667 W, Wall of Earth 1669 W, Alaboi 1669 L, Saraighat 1671 W |
| Shivaji 1 | *Purandar 1648 W*, Pratapgad 1659 W, *Kolhapur 1659 W*, Panhala 1660 (fort L, escape W), The Pass 1660 (field L, king saved), Chakan 1660 L |
| Shivaji 2 | *Umberkhind 1661 W*, Pune 1663 W, Purandar 1665 L |
| Shivaji 3 | Sinhagad 1670 W, Vani-Dindori 1670 W, Salher 1672 W, *Panhala 1673 W*, Umrani and Nesari 1673 to 1674 W and L |
| Shivaji 4 | Ponda 1675 W, Vellore 1678 W, Khanderi 1679 W, *Sangamner 1679 L, king saved* |
| Sambhaji | *Ramsej 1682 W*, Wai 1687 W, Sangameshwar 1689 L |
| Tarabai | Way to Jinji 1689 W, Dodderi 1695 W, Satara 1700 L, Panhala 1701 L, Over the Narmada 1706 W |
| Bajirao | Palkhed 1728 W, *Bundelkhand 1729 W*, Delhi 1737 W, Bhopal 1737 W |
| Marthanda Varma | Lost Winter 1740 L, Colachel 1741 W, *Kayamkulam 1746 W* |
| Hyder and Tipu | Tiruvannamalai 1767 L, Pollilur 1780 W, Porto Novo 1781 L, Annagudi 1782 W, Mangalore 1784 T, Srirangapatna 1799 L |
| Velu Nachiyar | Kalaiyarkoil 1772 L, Sivaganga 1780 W |
