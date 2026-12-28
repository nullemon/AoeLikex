# Report on the writing work

## Eighth list: sources, places, language (25 December 2026)

The list itself changed only `docs/`. Afterwards the owner decided to record the two wrong sentences again: `chakan_truth` and `umberkhind_truth` have new words and new recordings (`js/missions`, `assets/voice/stories`, `assets/story/voice`), same narrator. Nothing else in the game was changed.

1. **Sources** (`FACTS.md`): 452 facts of the 13 legends that can be played. 407 were right, 40 disputed, 3 not found, 2 wrong. The two are corrected now.
   - **Chakan:** the digging against the enemy's mine is our idea; the second wall is recorded. Now: "Digging against the mine is ours; the second wall is recorded."
   - **Umberkhind:** only the first edition of Jadunath Sarkar's book is silent about the battle. Now: "The first edition of Jadunath Sarkar's great book does not mention the battle; a later one does."
   - Both sentences belong to Chhatrapati Shivaji Maharaj. In the other twelve legends nothing was found to be wrong.
   - `sources` and `unsure` in `shivaji.json` now fit the words of the game for the ten chapters from Purandar to Sinhagad.
2. **Gujarat 1573** (`docs/places/gujarat1573.md`): the ride to Ahmedabad and the fight at Sarnal, with two plans. Known: the river, the season, the roads, the walls and gates in outline. Guessed: the exact field of both fights. Places of worship are never a target.
3. **Respect and language** (`LANGUAGE.md`): 310 places with a better sentence each. 190 are only names without the full title, most of them in the chronicle. 18 are unkind to one side, 23 could hurt a religion or a community, 79 are hard English.

**Decisions for the owner**
- Shall more spoken sentences be made again? `LANGUAGE.md` names the few that matter most.
- Are the stories of the later legends (not in `narration-script.md`) recorded already? If not, their better sentences cost nothing.
- May the free texts (shop page, chronicle, messages) be changed as proposed?

**Weak points:** the facts were checked mostly with Wikipedia, and with books where they could be read online. The Hindi texts were not judged. Two proposals are marked CHECK and need a second look.

## Seventh list (25 December 2026)

### Three small things for Rani Durgavati

- **Baz Bahadur, Easy, staying away from the pass:** now 0 of 4 won (was 4 of 4). When the Rani does not come, her men leave the pass one by one and go home. The good way still wins: Easy 4 of 4, Standard 4 of 4, Hard 4 of 4.
- **Narrai, Easy, hurrying back at once:** now 0 of 4 won (was 3 of 3). The riders who stayed outside bring others with them. The good way: Easy 4 of 4, Standard 3 of 4, Hard 2 of 4.
- **The second day, the crowded gorge:** the gorge is already as wide as the real one (about 400 m, 7 tiles), so the ground stays. Instead there are about a quarter fewer men on both sides by day, and the cannon stand farther apart. Good way by day: Easy 4 of 4, Standard 4 of 4, Hard 3 of 4. Straight at the cannon on Easy: 1 of 4 (was 2 of 4). When a player sends everybody to one cannon at once, it is still a crowd.

The tables in the sixth list below are from before these changes.

### Peshwa Bajirao 1: Palkhed

**The idea:** an army without water needs no battle. Ride near before the Nizam and he hurries, so his cannon stay behind; ride far before him and they keep up. Then, for three minutes, let no man with a water bag come home.

| Way of playing | Easy | Standard | Hard |
|---|---|---|---|
| Lure him, then a troop at each water place (good) | 5 of 5 | 4 of 4 | 3 of 4 |
| Ride too far ahead, he turns to the river | 0 of 3 | 0 of 3 | 0 of 3 |
| Attack his army at once | 0 of 2 | 0 of 2 | 0 of 2 |
| Everybody at one ford | 0 of 2 | 0 of 2 | 0 of 2 |
| Do nothing | 0 of 2 | 0 of 2 | 0 of 2 |

It lasts about four and a half minutes. Saving in the middle, `campaign.mjs`, `land.mjs palkhed` and the browser are well.

**Invented:** the two wells and two fords as the four water places, the numbers of men, the parties with water bags, and that the captains Malhar Rao Holkar and Ranoji Shinde arrive when the Nizam pitches his tents. The long ride through Berar, Khandesh and Gujarat is only told; here you ride its last hour.

**Not happy with:** all Maratha riders look alike (no pictures of their own yet).

### Peshwa Bajirao 2: Jaitpur, The Ring Around the Ring

**The idea:** four roads feed the camp of Bangash. A road is shut while five men stand on it. But the same men are needed before the fort of Maharaja Chhatrasal, and then against the son who comes from the north. The battle is the question of who stays and who goes.

| Way of playing | Easy | Standard | Hard |
|---|---|---|---|
| Six men to each road, the rest frees the fort, then meets the son (good) | 4 of 4 | 3 of 4 | 3 of 4 |
| All together from place to place | 0 of 2 | 0 of 2 | not played |
| All to the roads, nobody to the fort | 0 of 2 | 0 of 2 | not played |
| Nobody turns against the son | 0 of 2 | 0 of 2 | not played |
| Storm the camp; do nothing | 0 of 2 each | 0 of 2 each | not played |

It lasts about four to four and a half minutes. Other tests are well.

**Invented:** the four posts, the sorties, and that twelve guardsmen and twelve archers of Bundelkhand come out with the Maharaja. As the story says, in truth he had already got out of Jaitpur when the Peshwa came.

**Not happy with:** the ring stands much closer to the camp than it would have in life, so that a player can see it. Maharaja Chhatrasal, Muhammad Khan Bangash and Qaim Khan wear borrowed figures.

### Peshwa Bajirao 3: Before Delhi

**The idea:** the force of the city is strong beside its cannon and weak far away from them. Show your banner before the wall, let them come out, fall back, and press "Give the sign to turn" when they are far from their guns. Then ride south before the armies are there. The second force is wiser: it follows only if you stay close.

| Way of playing | Easy | Standard | Hard |
|---|---|---|---|
| Fall back, give the sign, ride away (good) | 4 of 4 | 4 of 4 | 2 of 4 (3 of 5 before the last change) |
| Fight beside their cannon | 0 of 3 | 0 of 3 | not played |
| Give the sign at once | 0 of 3 | 0 of 3 | not played |
| Stand still and fight without the sign | 0 of 3 | 0 of 3 | not played |
| Follow them to the gate | 0 of 3 | 0 of 3 | not played |
| Stay before Delhi; do nothing | 0 of 3 each | 0 of 3 each | not played |

It lasts about four minutes. No man can enter the city: whoever comes to the gate loses the battle. Other tests are well.

**Invented:** the three places where the banner is shown, two forces instead of one, the button, and that riders of the Wazir stand on the road at Badshahpur just then. The robbery at the festival is only told, not played, as you wished.

**Not happy with:** the great mosque, the observatory of Jai Singh and the garden of Talkatora have no picture, so they are missing. The inside of Delhi is a plain town of our Mughal houses.

### Peshwa Bajirao 4: Bhopal

**The idea:** the best guns in India are beaten by leaving them alone. First stop the grain carts on three roads and carry off the grass. Then the Nizam marches out slowly in a square with a cannon at each corner. Stay round him, just out of reach, and he turns back. Ride at the guns and his men take courage.

| Way of playing | Easy | Standard | Hard |
|---|---|---|---|
| A troop on each road, the grass, then round the square (good) | 5 of 5 | 5 of 5 | 5 of 5 |
| Ride at the square | 0 of 3 | 0 of 3 | not played |
| Let the square go | 0 of 2 | 0 of 2 | not played |
| Attack the town; leave the carts alone; do nothing | 0 of 2 each | 0 of 2 each | not played |

It lasts a little over four minutes.

**Invented:** the three stacks of grass, the captains who make the men near them stronger, and the exact way of the march. The order of what happened is as in the books: hunger, a sharp fight, a slow march, and back again. That the water was spoiled is not shown.

**Not happy with:** there are no guns on camels, for they have no picture. The palace on the dam is missing too. On Hard the good way wins every time; it may be a little easy there. In all four battles the Peshwa now sees very far, so that you can always watch the enemy, and he does not run after anybody by himself.

### The drawings of the stories

`docs/writing/drawings.json`: 23 legends, 82 chapters, 551 paragraphs, and for each one ink drawing with `see`, `who`, `far` and `like`. `node tools/tests/drawings.mjs` compares every word with the stories and finds no fault.

- For Maharana Pratap, Samrat Ashoka, King Porus, Prithviraj Chauhan, Samrat Samudragupta, Pulakeshin II and Rani Naiki Devi the words are those of the game (`js/missions`); for the others those of `docs/writing`. The field `from` says which.
- **Old pictures (`like`):** 393 drawings name one. "Catalogue" means that we read the entry of the museum or a page about it. "From memory" means that nobody has checked it yet: do that before you draw. 158 say honestly that we know none.
- We have not looked at the pictures themselves, only at their entries. Whether a photograph of a picture may be used must be asked for each museum.
- **Hard passages:** where the text tells of death by fire, killed people or a dying hero, the drawing shows the moment before, an empty saddle or the people who stay behind. Travelling monks, teachers of faith and gods are not shown.
- **Not happy with:** nearly all faces before 1550 are guessed. Many small people (a cook, a farmer, a mason) are our idea to carry a paragraph that only explains; they are marked as guessed or have no name.

### The texts now say what the game says

The words of `js/missions` are recorded, so `docs/writing` follows them. Nothing in `js/missions` was changed.

- **Taken from the game:** `story`, `truth` and `hint` of ten chapters of Shivaji Maharaj (Purandar to Sinhagad) and three of Prithviraj Chauhan, and one `hint` each of Hammir Dev Chauhan and Maharana Sanga. The other chapters already agreed.
- **Drawings:** the paragraphs of those ten chapters of Shivaji Maharaj were cut anew and their drawings described anew or fitted to the new words. In the other changed chapters only names were different, so the drawings stay. New: seven drawings for "Haldighati: Man Singh" (`akbar.json`), which had none.
- **The check is stricter:** `node tools/tests/drawings.mjs` now also compares every chapter in `docs/writing` with the game. It shows 0 faults.
- **Not changed:** `goals`, `messages`, `won`, `lost`, `sources` and `unsure` in the text files. For the ten chapters of Shivaji Maharaj the sources still belong to the older words, so some facts in the game's words have no source listed there.

## Sixth list: whole legends (25 December 2026)

**Respect in every name:** every text in docs/writing now gives people their title ("Rani Durgavati", "Peshwa Bajirao", "Maharaja Chhatrasal"). Some stories are 1 to 7 words longer than our own limit because of it.

### Rani Durgavati, 1: Baz Bahadur (`js/missions/durgavati.js`, practice player `tools/tests/durgavati_play.mjs`)

**Idea:** your men live at home. Ride to the villages so that they see you, and be back at the pass in time. While the Rani stands with them, the men on the height are stronger; without her they lose heart.

| How it was played | Easy | Standard | Hard |
|---|---|---|---|
| Good way: villages between the attacks, back in time | 6 of 6 won | 6 of 6 | 5 of 6 |
| Never leaving the pass | 0 of 3 | 0 of 3 | not played |
| All villages, never back at the pass | **4 of 4** | 0 of 4 | 0 of 4 |
| Straight to the enemy camp | 0 of 3 | 0 of 3 | not played |
| Doing nothing | 0 of 3 | 0 of 3 | not played |

A won game lasts about 6 minutes. These are games of a practice player, no person has played it yet.

**Invented:** three attacks with fixed times, the path of some riders round the ridge, the numbers of men, the names and number of villages apart from Singrampur, the men who come out of the woods behind the enemy. The rest is in docs/places/bazbahadur.md.

**Not happy with:** on Easy the Rani can stay away from the pass and still win. At the third attack about 110 men stand in the pass; on a phone the ones at the back are close together. The small villages have only 3 to 8 houses because the forest is close.

### Rani Durgavati, 2: Narrai

**Idea:** you are the bait. The riders follow into the gorge only while they see the Rani. Lead them slowly to the end of the village, and there your hidden men come from four sides. Then take back the mouth and hold it until evening.

| How it was played | Easy | Standard | Hard |
|---|---|---|---|
| Good way: lead them slowly, then the sign | 4 of 4 won | 5 of 6 | 4 of 6 |
| Riding back at once, so that most stay outside | **3 of 3** | 0 of 3 | not played |
| Everybody to the mouth at once | 0 of 3 | 0 of 3 | not played |
| The Rani stands still before the riders | 0 of 3 | 0 of 3 | not played |
| Doing nothing | 0 of 3 | 0 of 3 | not played |

A won game lasts a little over 4 minutes. Easy was played before the last rush was made smaller.

**Invented:** that the Rani herself leads the riders in (Abul Fazl only says that she let them come), the men on foot who are sent to hold the mouth, the two attacks before evening, all numbers. The cannon and the mouth are from the source.

**Not happy with:** on Easy hurrying back also wins. The village houses hide some of the fight. The cannon stop for the night when the mouth is yours; the source only says that they came the next morning.

### Rani Durgavati, 3: The Second Day

**Idea:** the player decides in the council. By night the three cannon come along the road one after the other: fall on each from the wood and be gone before the riders come. By day they stand in the gorge, but they cannot shoot while their own men run back past them: follow at their heels. Cannon lost in the night are missing in the morning. Behind the village the river rises, and after that nobody comes over the ford.

| How it was played | Easy | Standard | Hard |
|---|---|---|---|
| Good way 1: by night on the road | 6 of 6 won | 6 of 6 | 6 of 6 |
| Good way 2: by day, at their heels | 4 of 4 | 3 of 4 | 4 of 4 |
| By day straight at the cannon | **2 of 4** | 0 of 3 | 0 of 3 |
| By night straight into the enemy camp | 0 of 3 | 0 of 3 | not played |
| By day, never leaving the village | 0 of 3 | 0 of 3 | not played |
| Doing nothing | 0 of 3 | 0 of 3 | not played |

A won game lasts between 3 and a quarter and 6 minutes. When all three cannon are lost in the night, it is over in about 3 and a half minutes, a little shorter than asked. After the games by day the Rani got three more spearmen; those games were not played again.

**Invented:** the night attack (she wanted it, her officers refused), the cannon coming one after the other, that guns are silent while their own men run past them, all numbers and times. The three attacks, the wound of Prince Bir Narayan and the men who left with him are from Abul Fazl. The rising river is only told by Sleeman, 270 years later. Her end is told in the text after the battle and never shown: in the game she is led from the field.

**Not happy with:** the river does not look higher when it has risen, because the engine cannot draw that; there is rain, a message, and the ford is closed. In the gorge the men stand very close together. The drawing of the cannon is the one of the ox cart, so three guns look alike.

**About all three:** `saved in the middle and loaded` goes on the same; in a few games the test found a difference in the last decimal of a waiting time (-0.0010000000000000009 becomes -0.001), which comes from the rounding when saving. `tools/tests/pulakeshin.mjs` now also plays these chapters.

## Fifth list of small jobs (25 December 2026)
- Skandagupta and Yashodharman: menu lines in both languages, fifteen names, three and four figures. Not sure how to say: Bhitari, Risthal, Sondani, Mihirakula.
- `plainer.md`, part 1: 205 plainer texts for the battles in the game, old and new side by side. The old texts were compared with the files by a program. None of it was tried in the game.
- `plainer.md`, part 2: names and descriptions of units, buildings and improvements, and what does not fit its time. That part rests on the notes in `docs/` and on memory, not on new reading.
- `shivaji.json`: palanquin instead of litter and carried chair, in the story too. The recorded story in the game still says litter.

## Fourth list of small jobs (25 December 2026)
- `menu.json` and `docs/pronunciation.md`: Rudrama Devi, Rajaraja and Chandragupta added. Not sure how to say: Rudrama, Warangal, Chandupatla, Kandalur Salai, Jata Choda, Bhaddasala.
- `figures-needed.md`: the five newest legends, six figures each. There are no picture pages for them, so most looks are guessed, and several sources are named from memory: look first.
- Goals, hints and messages of all legends read as a player of twelve would: about 45 made plainer, none longer than 110 letters, Hindi to match. `story` and `truth` were not touched. A chapter that is already in `js/missions` keeps its own copy: the changes in `shivaji.json` and `prithviraj.json` have to be carried over there where they apply.
- Texts only, two chapters each: `skandagupta.json` (`bareearth`, `granaries`) and `yashodharman.json` (`risthal`, `sondani`). In `risthal` the player is King Prakashadharma. Only a few inscriptions tell of these wars; `unsure` says what is not known. No menu lines, names, Hindi, land or figures for them yet.

## Third list of small jobs (25 December 2026)
- `docs/campaigns.md`: old dates and places corrected (Colachel, Kollam, Palkhed, Delhi 1737, Bhopal, Ahmednagar, Narrai).
- `docs/writing/menu.json`: Krishnadevaraya and Rajendra added, English and Hindi.
- `docs/pronunciation.md`: 43 names from their seven chapters. Not sure: Timmarasu, Diwani, Nuniz, Araiyan Rajarajan, Thiruvalangadu, Palembang, Barus. "Muslims" is now said like "Muslim" in the list; because of that `tell.py check` names `hinduvat_story` as out of date.
- Texts only, three chapters each: `rudrama.json` (`orugallu`, `warangal`, `chandupatla`), `rajaraja.json` (`kandalur`, `saktivarman`, `satyashraya`), `chandragupta.json` (`hotdish`, `pataliputra`, `seleucus`). No land, pages, Hindi, menu texts or names in the pronunciation list yet.
- These three legends rest almost only on Wikipedia, and a few points on memory. For Rudrama Devi much stands only in a book of the 17th century; for Chandragupta hardly more than the result is known. The texts say so, and `unsure` lists it.

## Second list of small jobs (25 December 2026)
- `docs/writing/figures-needed.md`: who has to be modelled for the seven coming legends, most important first, with a stand-in from the game.
- `docs/writing/menu.json`: one short sentence for every legend and chapter, English (`en`) and Hindi (`hi`).
- `docs/hindi-legends.md`: goals, hints and messages read again. One form of address everywhere (करें, not कीजिए), and the Nizam is spoken of with respect in the short texts of Palkhed too. The long texts of Palkhed (story, truth, pages) still say वह for him. No Hindi speaker has read it yet.
- `docs/writing/krishnadevaraya.json` (`diwani`, `udayagiri`, `kondavidu`, `raichur`) and `docs/writing/rajendra.json` (`maski`, `ganges`, `srivijaya`): texts only. No land, pages, recordings or Hindi yet. Read from few sources: Wikipedia and, for Krishnadevaraya, Sewell's *A Forgotten Empire* with the chronicle of Nuniz. What is doubtful stands under `unsure`.
- For the owner: in `srivijaya` the player is the attacker, and the text says so plainly.

## 25 December 2026: the real places of 25 battles, narrator, picture pages, Hindi
For Hammira (4 chapters), Rana Sanga (5), Durgavati (3), Chand Bibi (2), Lachit (4), Bajirao (4) and Marthanda Varma (3). Every chapter in `docs/writing/<legend>.json` now has an `id`; all files of a chapter carry that name.

| What | Where |
|---|---|
| Recipe of the land | `tools/geo/places/<id>.json` |
| The land for the mission | `js/lands/<id>.js` (all 25 pass `node tools/tests/land.mjs <id>`) |
| What is measured, known and guessed, and the list from which it can be built | `docs/places/<id>.md` and `.jpg` |
| Picture pages with a description for the artist | `docs/writing/pages/<id>.json` (3 or 4 each) |
| Narrator, story and truth | `assets/voice/stories/<id>_story.mp3`, `<id>_truth.mp3` (50 recordings) |
| Names for the narrator | `docs/pronunciation.md` |
| Hindi | `docs/hindi-legends.md` |

| Legend | Ids |
|---|---|
| Hammira | `ranthambore`, `hinduvat`, `stone`, `lastgate` |
| Rana Sanga | `khatoli`, `dholpur`, `gagron`, `bayana`, `khanwa` |
| Durgavati | `bazbahadur`, `narrai`, `narrai2` |
| Chand Bibi | `ahmednagar`, `sonpet` |
| Lachit | `itakhuli`, `earthwall`, `alaboi`, `saraighat` |
| Bajirao | `palkhed`, `jaitpur`, `delhi`, `bhopal` |
| Marthanda Varma | `varkala`, `colachel`, `kayamkulam` |

The narrator's tool reads `docs/writing/<legend>.json` too. Once a chapter is in `js/missions`, the text there counts. **If a text changes, its recording must be made again.**

### For the owner to decide
1. **Khatoli:** which village of this name was the place is disputed. **Decided by the owner, 25 December 2026: the one by Lakheri**, as the land is made. The one by the Parbati in Kota is just as possible; the text after the battle need not change.
2. **Colachel:** by Dutch papers the powder that blew up lay in the church. The text after the battle says so. On the map the powder has its own roof, and the church is no target.
3. **Lachit's name:** the narrator says LAA-sit, as in Assam. In Hindi it is LAA-chit.
4. **Delhi:** the fight was near Rikabganj, a holy place of the Sikhs. It is named, nothing is built there, and the fight lies beside it.
5. **Narrai:** one page tells the death of Durgavati in one sentence. The picture shows only the moment before.
6. **Jaitpur:** in truth Chhatrasal was already free and Bangash was shut in. The game turns this round, and the text says so.
7. The burning of the women at Ranthambore and Chauragarh is told in one quiet sentence and never shown.

### What we learnt from the places
- **Colachel:** the fort was of earth, brick and palm trunks. The powder blew up on 9 August 1741, the Dutch signed on 12 August. **Kollam** fell in 1747, not 1746. `docs/campaigns.md` is corrected too.
- **Palkhed** is the village by Vaijapur, not the one with the dam near Nashik. The ground is low and open, not hilly.
- **Delhi 1737:** Bajirao came on 28 or 29 March, the fight was on the 30th (old calendar).
- **Bhopal:** the Lower Lake was made about 1794. In 1737 a stream ran there.
- **Ahmednagar:** the city had no wall in 1596.
- **Narrai:** one gap, south of Barha, fits the Akbarnama and Sleeman's twelve miles. The valley is more open than Abul Fazl says; a mission that wants one door must guard the way round in the west and the saddle in the east.

### What is guessed
- Not known at all: the places of `hinduvat` and `bazbahadur`; we chose fitting passes nearby and say so. Disputed: `khatoli`, `sonpet`, `alaboi`.
- In every battle nearly all camps, batteries, fords and roads; the outline of the forts at Itakhuli, Singorgarh, Colachel and Varkala; the lines of Kollam; the wall of Bhopal; the bastion of the breach at Ahmednagar; the course of the Yamuna in 1737 between the known points.
- Bigger than in truth, so that it can be played: the forts of Gagron, Jaitpur and Colachel. Squeezed: 26 km between Kollam and Kayamkulam to 13 tiles.

### For whoever builds the missions
- `lastgate`: the way of the ramp is open ground in the land file. Close it until the bags lie there.
- `saraighat`: the river is open from the left edge to a "bridge of boats" at the right edge. It is a ford in the land file, because the test wants the two banks joined.
- `earthwall`: the way round the ridge in the north is shut.
- The three lands by the sea have the sea at the bottom of the screen. The painter's water flows as the rivers do; look at the sea once in the game.
- Palkhed has east at the top of the screen, Delhi has north at the upper left.

### Not done, not sure
- No speaker of Hindi, Marathi, Assamese or Malayalam has checked the names or the Hindi.
- Many old pictures named for clothing and boats were known only from descriptions; each page says so. Before Blender work the artist should look at them, above all Ahom boats and Maratha riders.
- The building dates of the temples Umananda, Doul Govinda, Rudreswar and Aswakranta are not checked.
- Some pages of Wikipedia were closed to us for too many requests; what was seen only in a search result is marked **(x)** in the place files.

### The narrator: words to listen to
50 recordings, all at the same loudness (four measured: −18.5 LUFS). A speech recogniser heard each one and was compared with the text. English words came through almost everywhere. It does not know Indian names, so a misheard name proves little; but nobody has listened with human ears yet. Please listen to these first:

| Word | Recordings | Heard as |
|---|---|---|
| Lachit | the four of Lachit | “lasset”, “loss it”: said LAA-sit on purpose, see above |
| Jhain | `ranthambore`, `stone` | “chain”, “jharnin” |
| Ulugh Khan, Alauddin | `hinduvat`, `stone`, `lastgate` | “uluk”, “aloudin” |
| Kollam, Kayamkulam | `kayamkulam`, `varkala` | “colum”, “chaimkulam” |
| Achyuta Variyar | `kayamkulam` | “atuta barier” |
| Colachel, De Lannoy, Rijtel | `colachel` | “colochul”, “l’anoi”, “rital” |
| Singorgarh, Chauragarh, Garha | `bazbahadur`, `narrai2` | “sengorgar”, “choraga”, “gurha” |
| Khanwa, Bayana, Khatoli | Rana Sanga | “kanva”, “bheana”, “kartoli” |
| Ahmadnagar, Chand Bibi | `ahmednagar`, `sonpet` | “ahmaudniger”, “charmed beebe” |
| Palkhed, Badshahpur, Rikabganj | `palkhed`, `delhi` | “palcade”, “bajjapur”, “khabganj” |
| Atan Burhagohain, Madanavati | `alaboi` | “arthan buragohai”, “modernavity” |
| lamed | `khatoli_truth` | “named” |
| tore | `sonpet_truth` | “draw” |
| store | `varkala_truth` | “star” |

## What is done
| File | Content |
|---|---|
| `shivaji.json` | 18 chapters |
| `chronicle.json` | 148 pages: all 64 entries of `names.md`, the 4 ages, 80 heroes |
| `prithviraj.json` | chapters 1, 2 and 4 (3 was already made) |
| `hammir.json`, `sanga.json`, `durgavati.json`, `chandbibi.json` | 4, 5, 3 and 2 chapters |
| `lachit.json`, `bajirao.json`, `marthanda.json` | 4, 4 and 3 chapters |
| `didyouknow.json` | 120 facts, 30 for each age |
| `shop.md` | the shop page |

Heroes who are already in `names.md` (such as Ashoka or Prithviraj) have one page, under the id of `names.md`. Muhammad of Ghor is `muizz`. Harihara and Bukka share the page `harihara_bukka`. The ages are `age_gram`, `age_nagar`, `age_kila`, `age_shahi`. Some texts have `<b>` marks, as in the finished chapters.

## What was checked
- Every JSON file opens. Keys, word counts, letters per message, number of goals and messages, dashes and quote marks were checked by a script: no problems left.
- Every text was compared with its sources while it was written, and then read once more as a whole. About twenty surprising facts were looked up a second time in the sources named, and all agreed. This was a sample, not all.
- All 328 addresses outside Wikipedia were called once. 324 answered. Two pages of Wikisource were busy, twocircles.net did not answer, and the study of the Dutch papers (vliz.be) was down that day; its text had been read earlier. That an address answers does not prove that every sentence was compared again.

## What you should know about the sources
- Wikipedia limited our reading, so most of its pages were read in its official copy of **November 2023**. Later changes there are not seen. Some pages were missing in the copy; they are named below.
- Old books on archive.org were read as machine-read text, with some reading errors.
- Many small facts of `didyouknow.json` rest on one source each.
- Everything doubtful stands in `unsure`, page by page.

## Please look at these first: chapters that are already in the game
**Update, 25 December 2026: points 1 to 4 are corrected in the game texts, the picture pages, the Hindi list and the narrator's voice.** Points 5 and 6 are for the owner. A gun that burst inside Kumbhalgarh, which the game called doubtful, is confirmed by the Akbarnama (vol. 3, page 340) and corrected too.

1. **Kumbhalgarh**: the chapter says that no source tells how Pratap got away. A later Mughal book, quoted by the translator of the Akbarnama (vol. 3, p. 340), says that he left dressed as a holy man. The translator doubts it.
2. **The Last Hunt**: the chapter says that no account from the time was found. There is a short one, Akbarnama vol. 3, December 1584: "though there was no victory".
3. **Chittor**: Patta was struck down by an elephant and brought to Akbar still breathing. The chapter only says that he died in the last sortie. The statues at Agra are given as fact; Wikipedia's page on Akbar now calls the story a legend.
4. **Haldighati**: the exchange of the royal emblems is a tradition of Mewar; the eyewitness Badayuni does not tell it. Nor does he say that Hakim Khan died there.
5. **Colachel** (for the hero list): De Lannoy did not command the Dutch, by a study of their own papers. He was a common soldier who deserted. The commander was Rijtel.
6. **Pictures**: Ranjit Singh was blind in the left eye. The Shore Temple is later than Narasimhavarman I. Rajendra on a ship is a guess.

## Decisions for the owner
- `gate_x` and `gate_y` are the same thing in the game, and so are `trench_x` and `trench_y`. Each has its own page. If you show only one, take `gate_x` and `trench_x`.
- `eras.md` begins Age 4 in 1206, `flags.md` in 1200, and `eras.md` still lists a fifth age. The texts use four ages and "about 1200".
- Hammira: old writers report that temples were destroyed at Jhain and Ranthambore. The chapters do not mention it; this report does, so that you can decide.
- Cruel details were told briefly or left out, because children play.
- `shop.md` marks what is **[not finished]** and what you should **[check]**. The limits of the shops for text length were not looked up.

## The weakest points
- Umberkhind (Shivaji 7), Shiva Kashid (Shivaji 4), and the taking of Panhala in 1673, which rests on one historian.
- The dates of the kings of Age 1, which all hang on the disputed date of the Buddha.
- Velu Nachiyar: popular pages or Wikipedia only. (Colachel's powder is now confirmed by Dutch papers.)
- Fights that we had to imagine are named as invented in `truth` or `unsure`, such as the last battle of Kayamkulam.

# Details, part by part
"Plan" means the files in `reading/`.

## Shivaji, chapters 1 to 9

S = Sarkar, Shivaji and His Times, 2nd edition 1920, full text now read: https://archive.org/download/shivajihistimes00sarkrich/shivajihistimes00sarkrich_djvu.txt
J = Jedhe chronology and Jedhe Kareena in Shivaji Souvenir: https://archive.org/download/ShivajiSouvenir/ShivajiSouvenir_djvu.txt
H = Sarkar, House of Shivaji: https://archive.org/download/house-of-shivaji-jadunath-sarkar/House%20of%20Shivaji%20%28Jadunath%20Sarkar%29_djvu.txt

**Mistakes found in the plan**

- Ch. 1: the plan says that only later tales tell of the fight. Shivaji's court poet (summary in H) and the Jedhe family record (J) both tell of it. J names Fatehkhan and Belsar, and a sortie that was driven back.
- Ch. 1: the plan leaves out the price: by H and J the fort of Kondhana was given back when the father was freed. Purandar is 18 miles from Pune, not 20 (S). The reason for the father's arrest is disputed (S).
- Ch. 2: "both of you brought hidden steel" is not in the sources. Afzal Khan wore a sword openly; the hidden arms were Shivaji's (S, Wikipedia).
- Ch. 2: Mambaji Bhonsle "among the dead" stands only on Wikipedia; S has a Lambaji Bhonsla among the prisoners. Left out.
- Ch. 3: "Eighteen days ago" is wrong. From 10 November to 28 December are 48 days; eighteen days is the time to the capture of Panhala (https://en.wikipedia.org/wiki/Siege_of_Panhala_(1660)). S puts the battle at the end of January 1660.
- Ch. 3: there is a good second source: an English letter from Rajapur of 4 February 1660, in S. Fazl Khan did the real fighting; Rustam Zaman "made a mere show".
- Ch. 4: S has 5,000 to 6,000 men with Shivaji, Wikipedia's Panhala Fort about 1,000. The 600 of the plan was not found. Shivaji had visited Jauhar by night before.
- Ch. 5: S gives 5,000 men in the pass and 700 dead, not 300. S has the escape late in August.
- Ch. 6: the fort fell on 15 August, not 14 (the mine went up on the 14th). Siege from 21 June (S). The defenders had raised a bank of earth behind the tower: the plan's second wall is history.
- Ch. 7: S does not mention Umberkhind at all; the plan should not lean on him. The name Rai Bagan (royal tigress) was a title from Aurangzeb by https://en.wikipedia.org/wiki/Rai_Bagan; that a poem of Shivaji's court gave the praise was not found. The chronicle of Sabhasad puts a fight with her at Umberkhind after 1670: https://archive.org/download/sivachhatrapatib00sensuoft/sivachhatrapatib00sensuoft_djvu.txt
- Ch. 8: no "feast tonight" in the best account. It was the month of Ramadan and the household slept after the evening meal (S). Six women of the house were killed and eight wounded.
- Ch. 8: the torches on the horns of oxen were not found. J has a better trick for the game: small bands with horns and drums in many places, sounding at once. It also spares the oxen.
- Ch. 9: by S Murar Baji fell early in the siege, before the five towers were lost, not after them. The Mughals reached the hill on 30 March; the garrison left on 12 June. On 11 June, while Shivaji sat in Jai Singh's tent, one more assault was made to press him (S).
- Ch. 9: J speaks of 27 forts, all others of 23. "Old" Jai Singh was dropped.

**Could not be checked**

- Umberkhind: no source of the time could be read. The numbers, the lack of water and the exact day rest on popular pages.
- Shiva Kashid: only Wikipedia (Panhala Fort) and popular pages. S, J, Takakhav and Kincaid do not name him.
- Kolhapur: the attack on the wings and the size of the armies.
- Chakan: the size of the garrison.
- Sarkar is the main source for the English letters, for the dates of the Purandar siege, and for the Mughal losses at Chakan (Takakhav, after Khafi Khan, gives 300 dead). Chapters 2 to 6, 8 and 9 have a second old history or record beside him, but these books partly use the same chronicles.

**Pages that could not be opened**

- The copy of Wikipedia of November 2023 has no page for Battle of Kolhapur, Battle of Umberkhind, Treaty of Purandar (1665), Baji Prabhu Deshpande, Firangoji Narsala. Battle of Chakan is there only as one empty line, the fuller page was seen as a search extract.
- https://chanakyaforum.com/a-guerilla-victory-at-umberkhind (404)
- https://kwx.liehendr.com (the plan's Sarkar pages: password wanted); replaced by the full book on archive.org.
- Jedhe chronology for 1649 to 1661: the page is missing in the three scans we opened.

## Shivaji, chapters 10 to 18

Main sources, all read as full text on archive.org: Jadunath Sarkar, Shivaji and His Times (1929 edition, some places also in the 2nd edition); Sabhasad's chronicle in S. N. Sen's translation; Keluskar and Takakhav; Kincaid volumes 1 and 2; Rawlinson; English Records on Shivaji. The addresses are in the JSON file. The English Records, volume VI, cited below: https://archive.org/download/in.ernet.dli.2015.63051/2015.63051.English-Records-On-Shivaji-Vol-Vi_djvu.txt
"Sarkar" below: https://archive.org/download/in.ernet.dli.2015.526911/2015.526911.Shivaji-And_djvu.txt
"Sabhasad" below: https://archive.org/download/sivachhatrapatib00sensuoft/sivachhatrapatib00sensuoft_djvu.txt

**Mistakes found in the plan**

- 10 Sinhagad: the plan gives Shivaji's saying about the fort and the lion only to the later ballad. An early form is already in Sabhasad: "One fort has been taken, but another fort is gone." The number 300 is no longer from memory: Sabhasad and Sarkar both have it for the men who climbed in.
- 10 Sinhagad: the plan puts the climb on a sheer cliff far from the gate. Sarkar has it on the less steep side near the Kalyan gate.
- 11 Dindori: the plan says Sarkar has late October. His 1929 edition has 17 October 1670.
- 12 Salher: the plan says the Mughals did not come back in such strength while Shivaji lived. We found no source for this and left it out. "January or February" is, in Sarkar, the end of January and the first week of February 1672.
- 12 Salher: the plan has the horse from the west and the foot from the east. Only Kincaid says so. Sabhasad brings the foot up from the Konkan, which lies west.
- 13 Panhala: the plan says that Shivaji came on 9 March. By Sarkar he left Raigad on 9 March and reached Panhala about the 16th. The plan also has ropes; Sarkar says the men pulled one another up by the hand. The number of trumpets is not recorded. The Jedhe chronology says part of the garrison had been won over.
- 14 Umrani: the plan has Bahlol Khan marching all day to a lake. In Sarkar the Marathas rode for two nights, surrounded his camp and cut it off from water. A lake is named only by Wikipedia (https://en.wikipedia.org/wiki/Shivaji). The title is kept, but our story says "the water".
- 14 Nesari: the plan lets Hambirrao take over the army at once. The letter of 4 April 1674 from Raigad (English Records) names Anandrao; Hambirrao was made commander on 8 April 1674 (Sarkar). The game may keep Hambirrao; our text says that it brings him in early.
- 15 Ponda: the plan calls the 500 ladders and gold bracelets partly legend. The English Records support Sarkar on the siege: the reward in gold, the mines, the Portuguese boats and the felled trees. The plan's sentence about Maratha riders robbing villages in Portuguese Goa was not found and is left out.
- 16 Vellore: the plan says "Heroes: none famous". The commander is known: Narahari Rudra (Sarkar) or Narhari Ballal (Takakhav). He is now the person the player plays. Abdullah Khan did not simply give up: he was promised money and land. The fort fell in July or August 1678.
- 16 Vellore: the plan says Shivaji left in November 1677. That is when he left the southern plains; he left the siege already about 20 June 1677 (Sarkar).
- 17 Khanderi: on 18 October 1679 the English did not only win. They lost the ship Dover, and nearly all their other vessels fled (Sarkar). In January 1680 they withdrew; that peace had been made is reported on 8 April 1680 (English Records).
- 18 Last Ride: the plan calls it nearly one source and Bahirji's part tradition. Sabhasad, the oldest Maratha chronicle, also tells the fight and names Bahirji as the guide. English letters report the defeat. The 2,000 dead with Sidhoji stand only in Wikipedia (https://en.wikipedia.org/wiki/Battle_of_Sangamner); Sarkar gives 4,000 horsemen lost in all.
- 18 Last Ride: the plan leaves out Kesari Singh, who by Sabhasad and Sarkar warned Shivaji secretly from the emperor's side.

**Could not be checked**

- 11: how the Surat treasure was carried; pack oxen are not mentioned in what we read. Our text says "loads" and "pack train".
- 12: the camel gun that killed Suryaji Kakde (only in Wikipedia, https://en.wikipedia.org/wiki/Moropant_Trimbak_Pingle; Sabhasad has a cannon ball, Takakhav chain shot); the size of the armies.
- 13: a second full account of the taking of Panhala. Sarkar is the only one we could open.
- 14: why Prataprao let Bahlol Khan go; the exact place of Nesari.
- 15: the exact day of the fall of Ponda, and the number of the dead.
- 16: whether two small forts were built on Sajra and Gojra during the siege (Wikipedia) or only gun batteries (Sarkar).
- 18: the month and the place of the fight (November or December 1679; Sangamner is named by Grant Duff and Kincaid).

**Pages that could not be opened**

- Wikipedia: read partly live, partly in the copy of November 2023. The pages Battle of Umrani, Battle of Nesari and Kondaji Farzand are not in it. Battle of Salher and Battle of Sangamner are.
- kwx.liehendr.com, the plan's copy of Sarkar: asks for a password (401).
- en.wikisource.org: opened once, then refused us for too many requests; archive.org used instead.
- sahasa.in (Panhala, Salher, Umrani): no answer (503).
- ancient-history-sites.com and durgbharari.in (Khanderi): refuse us.
- whc.unesco.org: gave no readable text.

## Prithviraj and Hammira

**Mistakes found in the plan**

- Prithviraj 1: "not yet twenty". By the date historians calculate (born 1166) he was about fourteen in 1180. We write "still very young". https://en.wikipedia.org/wiki/Prithviraj_Chauhan
- Prithviraj 2: "Paramardi was still king ten years after Prithviraj was dead". His last inscription is of 1201, nine years after. Wikipedia: "nearly a decade". https://en.wikipedia.org/wiki/Paramardi
- Prithviraj 2: the inscriptions at Madanpur name the Chandela country, not Mahoba. That he reached the city comes from the ballads (Dasharatha Sharma, Early Chauhan Dynasties, p. 83).
- Prithviraj 4: "most writers say at Ajmer some time later". True, but Minhaj, of the 13th century, tells only of capture and death. The dispute is in `unsure`.
- Prithviraj 4: "10,000 archers in all" is one version. A note in Raverty's translation of Minhaj has four bands of 10,000 each.
- Hammira 1: dated 1290 to 1291 and called a siege. Barani: the Sultan ordered machines, looked at the fort for one day and went home. Amir Khusrau's date is March to June 1291 (K. S. Lal, History of the Khaljis, pp. 33 to 36; Elliot and Dowson, vol. 3, pp. 146 to 147).
- Hammira 1: left out in the plan: Hammira took Jhain back, and the Sultan came again in 1292 without success. https://en.wikipedia.org/wiki/Hammiradeva
- Hammira 2: by the poem the victory was an attack on the enemy's camp from eight sides, not the holding of a pass. The chapter now does both, first hold, then attack.
- Hammira 2: "the writers of Delhi pass over it quickly". Barani, as far as we could read him, does not mention it at all.
- Hammira, introduction: that the guests were the cause of the war is what the poem and some later writers say. K. S. Lal says that no writer of the time gives it as a cause, but his own note says that Isami, about fifty years later, supports it. The doubt is now in the `truth` of chapter 2.
- Hammira 3: "Every morning Nusrat Khan rides along the ditch" is not in any source. Barani tells of one day. The text names it as our invention.
- Hammira 3: "fewer than 12,000 horsemen" is Yahya's figure; Amir Khusrau has about 10,000. We use Khusrau, who lived then.
- Hammira 4: "sold for its weight in gold" should be one grain of rice for two grains of gold.
- Hammira 4: "Inside there is water". Amir Khusrau also speaks of a lack of water (Wikipedia on the conquest). Left out.
- Hammira 4: "Later poets made Hammira a hero of faith": no source found, left out.
- Hammira 4: the guests were at least four Mongol leaders with their men, not two.

**Could not be checked**

- The Prithviraja Vijaya, the Madanpur inscriptions and Persian texts were not read in the original, only in translations or summaries.
- Whether any record of the time names Alha and Udal.
- The exact dates of Hinduvat and of Nusrat Khan's death.
- The river crossing in Mahoba: the Betwa is named only in the ballads.

**For the owner to know**

- Hammira 1: Amir Khusrau says that the Sultan had temples and the palace at Jhain destroyed; the text says only "the place". After the fall of Ranthambore temples there were destroyed too; that is not in the text.
- Hammira 4: the poem says that Muhammad Shah killed his own wife and children before the last fight. Not in the text, because children play.
- Second Tarain uses the name Muizz ad-Din, as the finished chapter First Tarain does, and explains once that he is also called Muhammad of Ghor.
- Invented and named as such in the texts: the three chiefs, the villages that open or close the road, the sally with torches, the daily round of Nusrat Khan.

**Pages that could not be opened**

- Wikipedia "Alha": no answer in time. "Muhammad of Ghor": the same. Neither is listed as a source.
- Scanned books from archive.org were read as machine text with reading errors in it.

## Rana Sanga, Rani Durgavati, Chand Bibi

Short names: FERISHTA = Briggs’s translation, volumes 2 to 4; BABUR = Beveridge’s translation, https://www.gutenberg.org/ebooks/44608.txt.utf-8 ; AKBARNAMA = Beveridge’s translation of Abul Fazl, volumes 2 and 3; SARDA = Maharana Sanga, 1918. Their full addresses are in the `sources` of the chapters.

**Mistakes found in the plan**

- Durgavati 1. Plan: how and where she beat Baz Bahadur, "nobody wrote down". FERISHTA volume 4 tells it: Gond foot soldiers on a pass, an ambush, his army surrounded, he escaped alone. https://archive.org/download/in.ernet.dli.2015.533858/2015.533858.history-of_djvu.txt
- Bayana. Plan: Abdul Aziz led the force sent to save Bayana. BABUR: his 1,000 to 1,500 men were on scouting duty from Sikri and were surprised near Khanwa, after the garrison’s sally had been beaten. Wikipedia itself mixes the two events.
- Bayana. Plan: "Bayana fell". Wikipedia and SARDA say so; Tod says that Sanga raised the siege; BABUR only says that he called the garrison to join him. The text leaves it open.
- Chand Bibi 1. Plan: the veil and the drawn sword are later tales. FERISHTA, who lived in the Deccan then, already has veil, armour and naked sword. Only the coins used as shot are late tradition. https://archive.org/download/historyofriseofm03feri_0/historyofriseofm03feri_0_djvu.txt
- Chand Bibi 1. Plan: four parties each chose "a different child". One candidate, Shah Ali, was over seventy years old (FERISHTA, volume 3).
- Gagron. Plan: about six months at Chittor. Wikipedia has six, SARDA three. The text says three or six.
- Khatoli. Plan: an arrow lamed him. So SARDA and Wikipedia; Tod says a cannonball in another battle. The "Sultan captured" story stands only on a modern page (rajras.in); Tod and SARDA have a prince.
- Khanwa. Plan: a tower built "from the skulls". BABUR says that he ordered a pillar of heads. That is what the text says.
- Khanwa. More reason to doubt Silhadi’s treason: Babur’s own victory report counts Silhadi’s son Bhupat among the dead on Sanga’s side, and historyofwar.org calls the story almost certainly false.
- Narrai. Plan: "too few men" and one gap. AKBARNAMA gives the numbers: 500 at the first news, then 2,000, then about 5,000. The enemy first took the mouth of the gorge, and she let them come in on purpose.
- Sonpet. The points marked (m) in the plan are now confirmed: the night, both sides scattered, the numbers (FERISHTA volumes 2 and 3; AKBARNAMA volume 3). Abul Fazl calls the place Ashti.
- Chand Bibi’s death. Plan: "a crowd of soldiers". FERISHTA: Hamid Khan and Deccani soldiers; AKBARNAMA: Jita Khan and others. The translator’s note there gives about 3 July 1600, Wikipedia 1599 in its first line. The fort fell in August 1600.
- Source list. There is now no Wikipedia page "Battle of Khatoli" or "Mughal conquest of Garha". Used instead: Rana Sanga, Garha Kingdom, Rani Durgavati.

**Could not be checked**

- The great water tanks of Durgavati at Jabalpur: seen only in search extracts, so left out.
- "Eighty scars" and "eighteen battles" come from the annals of Mewar through Tod.
- The story of the maimed king who sat on the floor: only in SARDA, marked as tradition.
- The Afghan histories on Dholpur were read only through SARDA.
- The shot made of coins or precious metal: only in a modern book extract (manuspillai.com) and in search extracts.
- The old translations were read as machine-read text of scans. Some figures are damaged there; "300 men" with Durgavati is confirmed by encyclopedia.com.
- Dates differ for: Khatoli (1517 or 1518), Dholpur (1518 or 1519), Khanwa (16 or 17 March), the breach at Ahmadnagar (17 or 20 February), Sonpet (8 and 9 February 1597, or earlier).

**Pages that could not be opened**

- https://www.wikiwand.com/en/articles/Battle_of_Khatoli (refused)
- https://www.infinite-women.com/women/chand-bibi/ (refused)
- https://www.thenewsminute.com/features/chand-bibi-queen-multi-ethnic-medieval-deccan-155956 (refused)

**Invented for the game, and named as such where a player might be misled**

- Dholpur: three separate camps. Baz Bahadur: the ride through the villages and the three attacks.
- Messages during the fights are invented, but Arjun Das, Bir Narayan, Sarman and the ten last riders of Mahmud stand in the sources.

## Lachit, Bajirao, Marthanda Varma

archive.org can be reached, so older history books were read in the original scans (machine-read text), not as search extracts.

**Mistakes found in the plan**

**Lachit**

- Plan: the story of the wet guns is in no source of the time. S. K. Bhuyan cites an old handwritten chronicle: spies had put water in the muzzles before the attack. Only the name of Bagh Hazarika is missing. https://archive.org/download/in.ernet.dli.2015.528968/2015.528968.lachit-barphukan_djvu.txt
- Plan: Firuz Khan was captured with Itakhuli. He was captured later, at the Manas river. https://en.wikipedia.org/wiki/Battle_of_Saraighat
- Plan: "Five years ago" for the loss of Guwahati. The treaty was in January 1663, so a little over four years.
- Plan: Lachit was not blamed for Alaboi. Edward Gait says that the king censured him severely for a defeat of that year. https://archive.org/download/historyofassam00gait/historyofassam00gait_djvu.txt
- Plan: the first Mughal line was stopped at the trenches. More exact: Madanavati broke three or four Ahom lines first; the trenches then turned the fight, and the Mughal commander Mir Nawab was captured before Ram Singh struck back. (Bhuyan)
- Plan: Madanavati wore woman's dress. The chronicles say that she wore a man's armour. (Bhuyan)
- Plan: the uncle's story is in no paper of the time. Bhuyan prints an extract from an old chronicle of unknown age where Lachit says that he beheaded his uncle. Still told as tradition.
- Plan: the admiral is Munnawar Khan. Bhuyan calls the man who was shot Raship Khan.
**Bajirao**

- Plan: Chhatrasal was shut in until Bajirao came. Jaitpur fell to Bangash in December 1728; Chhatrasal got out and met Bajirao on 13 March 1729. Bangash was then besieged in Jaitpur. https://archive.org/download/in.ernet.dli.2015.32142/2015.32142.New-History-Of-The-Marathas-Vol2_djvu.txt
- Plan: Bajirao made Bangash leave. Bajirao went home in May 1729; Chhatrasal finished the siege in August. https://archive.org/download/latermughals02irviuoft/latermughals02irviuoft_djvu.txt
- Plan: "Delhi was not hurt by him." His men robbed a festival crowd outside the city (his own letter, in Sardesai); a Mughal history says that they also killed (Irvine).
- Plan: "No army of the south has ever stood here like this." Bajirao himself had come with his father and a Maratha army in 1719. https://en.wikipedia.org/wiki/Bajirao_I
- Plan: 28 March 1737 for the fight. By Bajirao's letter he arrived on the 28th and fought about two days later (old calendar).
- Plan: he slipped past the armies. There was a clash with the Wazir at Badshahpur.
- Plan: the march in a square is from memory. A slow retreat of about three miles a day under the cover of guns is confirmed (Irvine, Sardesai); a square is not.
- Plan: the emperor's generals had three armies "near Mathura": confirmed. Wikipedia's page on Bhopal wrongly names Jai Singh as the signer of the peace; it was the Nizam.
**Marthanda Varma**

- Plan and Wikipedia: Captain De Lannoy commanded at Colachel and surrendered there. Mark de Lannoy, from the papers of the Dutch Company: the commander was Jan Christiaan Rijtel, who fell on 2 August; De Lannoy was a common soldier who deserted at Kanyakumari (Cape Comorin) on 2 August 1741. The story therefore names Rijtel. The game's hero list should not show De Lannoy as the enemy commander. https://www.vliz.be/imisdocs/publications/ocrd/288723.pdf
- Plan: the king gave him his sword back. Not found in this form; left out.
- Plan: Chanda Sahib came from the east. He came in the south, at Thovalai. https://en.wikipedia.org/wiki/Travancore–Dutch_War
- Plan: victory near Purakkad in 1746. Wikipedia puts the battle at Purakkad in 1755, against another ruler. Kayamkulam was taken in 1746, by Mark de Lannoy in October 1747.
- Plan: "Surrender on 7 August by Dutch papers." Mark de Lannoy, also from Dutch papers, has 9 and 11 to 12 August.

**Could not be checked**

- The handwritten Assamese chronicles, the Marathi letters and the Dutch papers were read only through the books named above.
- The powder barrel, the burnt rice and the mail boat at Colachel: Wikipedia only.
- Poisoned water at Bhopal: Wikipedia only.
- A big open battle at Kayamkulam in 1746: no account found; named as invented in the chapter's list of doubts.
- The Wikipedia pages on Lachit, Alaboi, Saraighat, Bajirao and Bhopal were read live; the others in the copy of November 2023.

**Pages that could not be opened**

- https://studenttheses.universiteitleiden.nl/access/item%3A4010660/view (only an empty shell of a page)
- https://indianculture.gov.in/stories/battle-saraighat and https://indianculture.gov.in/iconic-battles-of-india/echoes-of-the-battlefield (need a browser with scripts)
- https://kamrup.assam.gov.in/about-us/battle-alaboi-and-saraighat (no answer)
- https://www.vifindia.org/sites/default/files/The-Ahom-Mughal-Conflict.pdf (refused)

## Chronicle: people and beasts, first half

**Mistakes found in the plan**

- Prince: the plan calls him simply the son of Porus. Arrian himself reports two versions, and Curtius says a brother of Porus (Hages) led the chariots. https://en.wikisource.org/wiki/The_Anabasis_of_Alexander/Book_V/Chapter_XIV and McCrindle, The Invasion of India by Alexander the Great, https://archive.org/details/invasionofindiab00mccr
- Chariot: the plan has two horses and one archer. For Porus, Curtius gives four horses and six men (same book). Megasthenes gives a driver and two fighters. The text says that the game shows the light kind.
- Rajput horseman: the plan makes cavalry the elite of the 12th century. Dasharatha Sharma, Early Chauhan Dynasties, says that elephants were the most valued part of the Chauhan army. https://archive.org/details/early-chauhan-dynasties-dashrath-sharma
- Royal Guardsman: nothing that we read supports the iron helmet and laced armour. The tall shield is supported by Arrian. https://sourcebooks.fordham.edu/ancient/arrian-bookVIII-India.asp
- Spearman: Greek reports give the foot soldiers bows or javelins, not a long spear (same page).
- Ghurid lancer: the plan speaks of men from Ghor only. Tabaqat-i Nasiri, as told by Wikipedia, names Afghans, Tajiks and Turks. https://en.wikipedia.org/wiki/Prithviraj_Chauhan
- Ashoka and Porus: no mistake found.
**Could not be checked**

- Whether a Kalinga king is named anywhere; none is named in the edict or the pages read.
- How many Mughal riders had horse armour; the size of a gun crew; whether mail stopped a matchlock ball.
- Pliny on Kalinga: some readings refer the 60,000 men to the Gangarides.
- Scanned books from archive.org were read as machine-made text, so single letters may be wrong; numbers used were compared with the sense of the passage.
**Pages that could not be opened**

- metmuseum.org (429), worldhistory.org (403), louvreabudhabi.ae (403), fitzmuseum.cam.ac.uk (503), numista.com (403), penelope.uchicago.edu (no answer).
- The copy of Wikipedia has no page under these titles: Battle of the Hydaspes, Muhammad of Ghor, Companion cavalry, Rajput, Chariotry in ancient India. Other pages and older books were used in their place.

## Chronicle: people and beasts, second half

**Mistakes found in the plan**

- Chittor, how Patta died. Plan: "Patta died in the last sortie". The Akbarnama (vol. 2, Beveridge, pp. 473 to 475) says he was struck down by an elephant in the last fight inside the fort, brought to Akbar still breathing, and died soon after. https://archive.org/download/in.ernet.dli.2015.189290/2015.189290.The-Akbarnama-Of-Abul-Fazl--Vol-2_djvu.txt
- Kumbhalgarh, the burst gun. The plan marks it "from memory, could not confirm". It is confirmed: "a large gun inside the fort burst" (Akbarnama vol. 3, p. 340). https://archive.org/download/in.ernet.dli.2015.55650/2015.55650.The-Akbarnama-Of-Abul-Fazl--Vol-3_djvu.txt
- Kumbhalgarh, the escape. The finished chapter says no source we could read tells how Pratap got away. The translator's note on the same page quotes the Maasir: he left in the dress of a sannyasi (the translator doubts it). The Akbarnama itself puts his flight right after the gun burst.
- Gogunda, mangoes. The plan says Badayuni's mangoes could not be confirmed and left them out. They are in Lowe's translation, p. 241: the soldiers lived on mangoes and many fell ill. https://archive.org/download/11540762bsb/11540762bsb_djvu.txt
- The Last Hunt. The finished chapter says "we found no account from the time of how the search went". There is one: Akbarnama vol. 3, chapter with December 1584. The Rana came out by another valley, Sayyid Raju followed him, Jagannath attacked his residence, and "though there was no victory, yet the oppressed were delivered". It also places the sending in December 1584.
- Haldighati, Hakim Khan Sur "died there". Badayuni, an eyewitness, only says he fell back on the Rana. His death is told by modern books only.
- Haldighati, the Jhala. Neither Badayuni nor Abul Fazl tells of the exchanged emblems; it is Mewar's tradition (Tod). The finished chapter tells it as plain fact.
- Haldighati, Bhils. The number 400 under Rana Punja is credited to Badayuni by Wikipedia, but it is not in Lowe's English text, which has only 3,000 horsemen.
- Mohi. The plan has one source. The Akbarnama (vol. 3) is a second one for the officers left at Mohi, Mujahid among them, but not for the fight.
- Unit text of `patta`, "the young lord": tradition says 16, but he left two sons (note in Tod's Annals, ed. Crooke, p. 380). "Young" is safe, sixteen is not.
- Unit text of `ramshah`, "long a guest of Mewar": Wikipedia says Mewar was his mother's home; how long he stayed we did not find.
**Could not be checked**

- Mujahid Beg's death (one account only); whether Mujahid Beg and the Mujahid Khan of the Akbarnama are one man.
- Size and origin of Bhamashah's treasure. Rana Punja's descent. Which of two Jhala chiefs did the deed.
- That Chittor's defenders ever spiked a gun, or that its crews slept at night: game ideas, said so in the text.
- The old books were read as machine-read scans with spelling errors.
**Pages that could not be opened**

- India Today on Rana Punja (pressreader.com): opened empty. ancient-history-sites.com: refused. Wikipedia has no page "Rana Punja" or "Patta Sisodia" in the copy.

## Chronicle: buildings and ages

**Mistakes found in the plan**

- names.md, `trench_x` and `trench_y`: "no arrow reaches them". The covered way (sabat) was built against gunfire, and Mughal chroniclers report a hundred or more workers killed each day at Chittor. Source: Tarikh-i Alfi and Tabakat-i Akbari in Elliot and Dowson, vol. 5, https://archive.org/stream/cu31924073036752/cu31924073036752_djvu.txt
- names.md, same entries: the covered way and the mine are one thing. At Chittor they were two separate works. The text says so. Same source.
- names.md, `town`: a hall that is the king's centre. The hall of eighty pillars at Patna, the obvious model for the Nagar Age, stood outside the city wall and was probably not the palace. Source: https://en.wikipedia.org/wiki/Kumhrar
- eras.md gives Age 4 as 1206 to 1707, flags.md as 1200 to 1707. The text says "from about 1200".
- campaigns.md uses the Shahi buildings after 1707 because there are four ages, while eras.md still lists a fifth age. The text follows the four ages.

**Same thing twice**

- `gate_x` and `gate_y` are one gate facing two ways, `trench_x` and `trench_y` one trench. Each has its own page with other facts. The game may show just one of each pair.
- gate_x: beams against elephants, Golconda. gate_y: Sisupalgarh and Talapada (fits the Kalinga mission). trench_x: Chittor 1567 (fits the Chittor mission). trench_y: Golconda 1687, which was a tunnel and not a covered way. If only one trench page is shown, take trench_x.

**Could not be checked**

- Who worked out the figures for the water of Chittor (84 ponds, 50,000 men for four years).
- The length of the wall of Kumbhalgarh (36 km): a tourist office figure, no measured source found.
- Whether the echo at Golconda was planned as an alarm.
- A model for the stone platform of the beacon, the barracks and the archery yard: none found, the texts call them our own design or a guess.
- Taming of elephants "took a long time": general knowledge, no source opened.
- "Gram", "Nagar", "Kila", "Shahi" as village, city, fort, royal: general knowledge of the words, no dictionary opened.
- The Arthashastra gives rules, not reports. Whether they were followed is unknown. It is used in eleven pages because it speaks of exactly these buildings.

**Pages that could not be opened**

- UNESCO World Heritage pages (403), Metropolitan Museum (429), Smarthistory (403), NCERT and eGyanKosh (no answer), LacusCurtius (no answer), Archaeological Survey pages for Agra (406).
- Wikipedia was read from the copy of November 2023, a few pages live.
- Elliot and Dowson, the Ain-i Akbari, Strabo, Arrian, Faxian and the Arthashastra were read as full texts in English translation.

## Chronicle: heroes of ages 1 and 2

**Mistakes found in the plan**

- Bindusara: the plan says that he "extended the empire south". Only a Tibetan author of the 16th century says something like it, and historians disagree; some say he only kept what he inherited. https://en.wikipedia.org/wiki/Bindusara , https://jainqq.org/pagetext/Political_History_Of_Ancient_India/032292/326
- Menander: the plan says "c. 150 BCE". Wikipedia gives about 155 to 130 BCE. https://en.wikipedia.org/wiki/Menander_I
- Chetaka: he was the elected head of a council, not a king like his neighbours. https://en.wikipedia.org/wiki/Chetaka
- Bimbisara: "late 6th century BCE" is only the older dating; others place him about eighty years later. https://en.wikipedia.org/wiki/Bimbisara
- Samudragupta: "c. 335 to 375 CE" is one estimate; his first year is put anywhere from about 319 to 350 CE. https://en.wikipedia.org/wiki/Samudragupta
- Karikala and the dam: the old plates speak of river banks, not of the Kallanai dam. https://en.wikipedia.org/wiki/Karikala
- Ajatashatru: the scythed chariot and stone-thrower are weapons of Jain legend, not known history. https://en.wikipedia.org/wiki/Ajatashatru
**Could not be checked**

- Exact dates of all heroes of Age 1; they hang on the disputed date of the Buddha.
- Whether Karikala built the Kallanai; whether Kanishka or Menander became Buddhists; who wrote the Arthashastra.
- Second source: for most people it is one older history (Raychaudhuri, Political History of Ancient India) read page by page as scanned text, some of it superseded; dates follow Wikipedia.
- Wikipedia: Ajatashatru, Bimbisara and Kharavela were read live in December 2026, the other pages in the copy of November 2023.
- The Hathigumpha inscription was read in B. M. Barua's translation of 1929; other scholars read many lines differently.
**Pages that could not be opened**

- sacred-texts.com (Questions of King Milinda; read on wisdomlib.org instead), worldhistory.org, iranicaonline.org, britishmuseum.org, medium.com (article on the Kallanai), livius.org pages on Taxiles and Chandragupta (not found).

## Chronicle: heroes from Harsha to Humayun

**Mistakes found in the plan**

- Narasimhavarman I, picture "shore temple behind": the Shore Temple was built later, under Narasimhavarman II Rajasimha. For Mamalla use rock-cut caves and reliefs. https://whc.unesco.org/en/list/249 , https://en.wikipedia.org/wiki/Shore_Temple
- Sher Shah "built the trunk road": he renewed and re-routed a much older road. https://en.wikipedia.org/wiki/Grand_Trunk_Road
- Alauddin "campaigned deep into the south": the far southern marches were led by his general Malik Kafur. https://en.wikipedia.org/wiki/Alauddin_Khalji
- Naiki Devi "defeated Muhammad of Ghor": the victory of 1178 is certain, her command in the field is told only by later Gujarati writers. https://en.wikipedia.org/wiki/Battle_of_Kasahrada
- Lalitaditya "campaigned far beyond the valley": most of this is told only by Kalhana, 400 years later, and is widely doubted; the victory over Kannauj is accepted. https://en.wikipedia.org/wiki/Lalitaditya_Muktapida
- Govinda III "to the far south" and Dharmapala "to Kannauj": true only for a time; both withdrew or lost control. https://en.banglapedia.org/index.php/Dharmapala
- Didda "late 10th century": she ruled as regent from 958 and in her own name from 980 to 1003. https://en.wikipedia.org/wiki/Didda
- Rajendra "King on a ship's deck": no source we read says that he sailed himself. The text says so.
- Not in the plan, but wrong on the Wikipedia page of Rana Sanga: it can be read as if Sanga broke the wine cups before Khanwa. It was Babur, by his own memoirs. https://www.gutenberg.org/files/44608/44608-0.txt

**Could not be checked**

- Whether Kumbha wrote the Sangitaraja himself.
- Whether Rajendra sailed with his fleet, and why he attacked Srivijaya.
- The inscription about "even a woman" (Naiki Devi) in its own edition; seen only through Wikipedia.
- How far Bhoja, Harsha and Amoghavarsha wrote the books under their names.
- The exact borders of Mihira Bhoja's empire; the Arab account does not name him.
- The exact birth year of Sher Shah and the death days of Sanga and Humayun.

**Pages that could not be opened**

- The Wikipedia pages on Humayun, Sher Shah Suri and Mahmud of Ghazni are missing from the copy. Encyclopaedia Iranica, Banglapedia, New World Encyclopedia and the old histories in Elliot and Dowson were used instead.
- Most other Wikipedia pages were read in a copy of November 2023.
- worldhistory.org and smarthistory.org refused us.
- The old books on archive.org were read as machine-read text, which has spelling errors.

## Chronicle: heroes from Akbar to Velu Nachiyar

**Mistakes found in the plan**

- Tanaji. Plan (roster): "Captured Sinhagad and died there". He fell before the fort was won; his brother Suryaji finished it. https://ibiblio.org/britishraj/Duff1/chapter08.html
- Tanaji. The fort was not renamed after him: an old chronicle has the name Sinhagad already for 1647. https://livehistoryindia.com/story/monuments/sinhagad-fort-the-lion-still-roars
- Ahilyabai. Plan: "Ruled Indore". She ruled the Holkar lands from Maheshwar. https://en.wikipedia.org/wiki/Ahilyabai_Holkar
- Chand Bibi. Plan: "queen" (look) and veil and sword as later tales. She was regent, and Ferishta, who lived then, already tells of armour, veil and sword. https://archive.org/download/historyofriseofm03feri_0/historyofriseofm03feri_0_djvu.txt
- Velu Nachiyar. Plan: "won back her kingdom from the Company". It had been taken for the Nawab of Arcot with Company soldiers, and she made terms with the Nawab. https://livehistoryindia.com/story/people/velu-nachiyar
- Marthanda Varma. Plan: De Lannoy commanded at Colachel. By the Dutch papers he was a common soldier who deserted. https://www.vliz.be/imisdocs/publications/ocrd/288723.pdf
- Siraj. Plan: the commander "changed sides". Mir Jafar was present with his troops and did not take part. https://en.wikisource.org/wiki/1911_Encyclop%C3%A6dia_Britannica/Suraj-ud-Dowlah
- Akbar (finished chapter "chittor"): the statues of Jaimal and Patta at Agra are given as fact. Wikipedia now calls this a legend. https://en.wikipedia.org/wiki/Akbar

**Could not be checked**

- Tipu Sultan: the Wikipedia page on Tipu Sultan was not to be had.
- Velu Nachiyar: only popular pages; the story of Kuyili is oral tradition.
- The Budhbhushan as a work of Sambhaji: Wikipedia only.
- Ahilyabai and the property of childless widows: Wikipedia only.
- Rana Khan the water carrier and other side stories were left out or kept short.
- Most Wikipedia pages were read in the copy of November 2023; Akbar, Shah Jahan and Aurangzeb live.

**Pages that could not be opened**

- https://www.metmuseum.org/articles/habshi-and-sidi (refused)
- https://www.historytoday.com/archive/months-past/death-philosopher-queen (refused)
- https://kamrup.assam.gov.in/about-us/battle-alaboi-and-saraighat and https://jorhat.assam.gov.in/tourist-place-detail/271 (no answer)
- https://indianculture.gov.in/stories/battle-saraighat (empty without scripts)
- https://www.theweek.in/news/defence/2026/03/28/february-28-1728-the-battle-of-manoeuvre-the-battle-of-palkhed.amp.html (empty)
- https://theprint.in/theprint-profile/sambhaji-protected-his-father-shivajis-legacy-while-mughals-portuguese-eyed-maratha-kingdom/1573603 (security check)

## Chronicle: later heroes

**Mistakes found in the plan**

- No plain error of fact in the 13 rows. Things to sharpen:
- Ranjit Singh: he took Lahore in 1799, but was crowned and began to rule as Maharaja in 1801. https://en.wikipedia.org/wiki/Ranjit_Singh
- Ranjit Singh, "one-eyed": he lost the sight of his left eye through smallpox. Show the left eye. https://en.wikipedia.org/wiki/Ranjit_Singh
- Tatya Tope, "kept fighting by fast marches": true for 1858 and 1859; before that he fought large battles at Kanpur and Gwalior. https://en.wikipedia.org/wiki/Tatya_Tope
- Bahadur Shah, pen and paper: he was an Urdu poet and calligrapher, so this fits. https://en.wikipedia.org/wiki/Bahadur_Shah_Zafar
- Rani Lakshmibai: her last fight was near Gwalior, not at Jhansi. https://en.wikipedia.org/wiki/Rani_of_Jhansi

**Could not be checked**

- Picture notes: Ranjit Singh's long white beard, Nader Shah's four-pointed hat, Wellesley's plain blue coat at Assaye, Ahmad Shah's fur-lined coat.
- Kunwar Singh's cut-off arm, Lakshmibai's leap and Nalwa's tiger are told everywhere, but we found no eyewitness.
- Numbers of troops at Kittur in 1824.
- Second source for Chennamma and Kunwar Singh is only a school page each.
- Wikipedia: Ranjit Singh and Nalwa read live, all others in the copy of November 2023. It has no page "Arthur Wellesley, 1st Duke of Wellington"; the Assaye page and the page on his military career were used.

**Pages that could not be opened**

- iranicaonline.org (Afsharid relations, Ahmad Shah), blog.oup.com, worldhistory.org, wiki.fibis.org, theprint.in, dawn.com, deccanherald.com, rct.uk, irrawaddy.com, wzcc.nvli.in, smithsonianmag.com: refused or no answer.
- nitandhra.ac.in (Kunwar Singh, PDF): came, but as unreadable data.

## Did you know, ages 1 and 2

60 entries: 30 with age 1, 30 with age 2. Wikipedia pages were read in the copy of November 2023.

**Mistakes found in the plan**

None. The plan gives no facts for this task.

**Where sources disagree**

- Teeth of Mehrgarh: treatment, decoration or something else is open; four of the eleven teeth showed decay. The entry says that nobody is sure why.
- Kalibangan: called the earliest ploughed field ever excavated by its excavators. We say "one of the oldest".
- Dholavira "stadium" is the excavator's word (Bisht); the use of the ground is not proven. The place of the signboard above the gate is his conclusion too.
- Mohenjo-daro: 700 wells is, as we remember it and did not check, an estimate from the part dug up. One page says one well for every three houses, another says that most houses had one.
- Pepper of Ramesses II: the way to Egypt is unknown.
- Panini: 3,996 rules in one source, "just under 4,000" in another. His century is disputed (7th to 4th BCE), so the entry gives no date.
- Indian silver coins: the beginning is put between the 6th and the 4th century BCE. The entry gives no date.
- Zebu: one source dates the taming 6,000 to 7,000 years ago, others 8,000. The entry gives no date.
- Sinauli: chariots (excavator) or carts (others). The entry says so.
- Porus: 85 to 100 elephants in one source, other numbers elsewhere. The entry gives none.
- Arthashastra: tradition gives it to Chanakya, about 300 BCE; many scholars date the present text between the 2nd century BCE and the 3rd century CE. Its rules show what the book asks for, not what was always done. All four entries speak of the book only.
- Registration of births, the theft figure, the armoury, the farmers and the walls of Pataliputra come from Megasthenes, whose book is lost; Strabo and Arrian quote him, or Greek writers in general. The entries say "reported".
- Kallanai: about 150 CE is the usual date; from memory, not checked, King Karikala’s dates are uncertain, so "probably". The dam was changed much in the 19th century.
- Karla: some of the wooden ribs were replaced in modern times, so "some of its original".
- Iron pillar: several theories why it does not rust. The entry says so.
- Aryabhata: pi and the turning Earth are certain in his book; the time in hours is a modern conversion of his numbers.
- Sushruta Samhita: grew over centuries, final form perhaps 3rd to 4th century CE or later. The entry gives no date.
- 500 elephants: the number is from Greek and Roman writers; some modern scholars doubted it (from memory, not checked).

**Could not be checked**

- The report on the silk of Harappa was read only through Wikipedia, not in the original.
- The original papyrus of the Hermapollon was not seen. Its value is as Wikipedia gives it.

**Pages that could not be opened**

- harappa.com, whc.unesco.org and the British Museum refused us (403). nature.com answered 503, the Metropolitan Museum 429.
- Three research papers were therefore read through the open text service of Europe PMC. Those addresses show plain XML; for readers, the same papers are on nature.com.

## Did you know, ages 3 and 4

60 entries, 30 for age 3 and 30 for age 4.
Age 3: building 4, water 4, trade 5, science 4, animals 3, armies 5, daily life 5.
Age 4: building 4, water 4, trade 4, science 6, animals 4, armies 4, daily life 4.

**Mistakes found in the plan**

None. The plan gives no facts for this part.

**Entries where sources disagree**

- Kailasa temple: 200,000 tonnes is an estimate that is often repeated. Some scholars think the work took longer than one reign.
- Thanjavur granite: distances from 45 to 80 km are given. We follow Sahapedia (45 km, by water). The weight is an estimate.
- Khajuraho: UNESCO says 22 temples are left, the Archaeological Survey 25. The 85 is local tradition, and the text says so.
- Chand Baori: dated to the 8th, 9th or 10th century. The text gives no date. The 5 to 6 degrees are a rough figure.
- Suyya and the coins: told by Kalhana about 200 years later. The text says that a chronicle tells it.
- Varahamihira: usually 505 to 587, so he stands at the very start of age 3 (550). Could also go to age 2.
- Sugar makers to China: sources name different years between 643 and 648. The text says the 640s.
- Tirumukkudal hospital: 1067 or 1069. The text says 11th century.
- Temple women of Thanjavur: 400 in the edition, 407 in one other source.
- Uttaramerur: other sources say different people drew the leaves. We follow the translation of the inscription: a young boy.
- Chola envoy of 1077: some think that the envoy came from Srivijaya. The Chinese history says Chola.
- Chola fleet of 1025: some date it to 1023, some to 1025 and 1026.
- Chess: older mentions than the book about Harsha have been claimed. The text does not say it is the first.
- Fibonacci numbers: Virahanka and Gopala were earlier than Hemachandra. The text does not call him the first.
- Bara Imambara: begun in 1780 or 1784. The text gives no date.
- Gol Gumbaz echo: 5, 7 or 10 times are told. The text says about ten.
- Burhanpur: other pages give other numbers of shafts. We follow the UNESCO page (103 shafts, 3.9 km).
- Rajsamand poem: some say 27 slabs. The Epigraphia Indica counts 25.
- Adalaj: begun 1498 or 1499.
- Dhaka muslin: 800 to 1,200 threads is given by the Smithsonian magazine. A Dhaka newspaper says no more than 450 was wanted. The text says "is said to".
- Zawar zinc: the beginning is dated from about 1,000 years ago to the 12th century. The work went on to about 1812, so it fits age 4.
- Jaipur sundial: designed for two seconds, but the shadow edge is soft, so real readings are less exact. The text says "designed to".
- Giraffe: many sources call it a gift of the king of Bengal, others a gift of Malindi in East Africa, by way of Bengal. The text follows the second.
- Elephant armour: dated to about 1600, or 17th to 18th century. The text gives no date.
- Madhava's pi: known only from later writers, who credit him.

**Numbers reported by one side or one writer**

- Army figures for Harsha (Xuanzang) and the 10,000 to 15,000 cloth cleaners (Arab book of 851) are hearsay. The texts say "reported" or "reports".
- Four entries rest on the Arab book of 851 (Gutenberg, French translation by Ferrand).
- The words about the Banjaras were written by Fitzclarence in the early 19th century, just after age 4, and are quoted by Irvine. The text says "a later officer".

**Could not be checked**

- For most entries only one page was opened in full. Second sources were mostly seen only as search extracts.
- Left out for lack of an opened page: Kollam copper plates, Tamil merchants at Barus, the hero stone for the hound Kali, Mansur's dodo, Gautama Siddha in China.

**Pages that could not be opened**

- Wikipedia: it was so busy that no page came through. No entry uses Wikipedia.
- metmuseum.org, smarthistory.org, worldhistory.org, sciencenews.org, historytoday.com, theweek.in, history.rcp.ac.uk, smartify.org and the Royal Armouries record of the elephant armour.
