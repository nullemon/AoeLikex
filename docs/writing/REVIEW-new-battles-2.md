# Review: the new battles, second look

26 December 2026. Nothing was merged and no builder’s file was changed.

- **Part 1:** the battles played by hand. *Being played now; each campaign is added as soon as it is finished.*
- **Part 2:** which earlier findings are still open.
- **Part 3:** Colachel and Kayamkulam, history and texts.

# Part 2. Were the earlier findings taken?

Checked on 26 December 2026 by searching every criticised sentence of `REVIEW-new-battles.md` and `REVIEW-tipu.md` in `claude/build-rudrama` (`584c20f`), `claude/build-chola` (`4da5fd4`), `claude/build-lachit` (`e548d55`) and `docs/writing/tipu` on `claude/wizardly-curie-rkbddg` (`e682170`).

**Nearly everything was taken, and taken well.** Chandupatla stands on the right ground now, no ending of the new battles that the game shows tells a legend as fallen, and the hard sentences about Tipu Sultan have their other side beside them. Only the points below are still open.

## Tipu Sultan (`docs/writing/tipu/`)

| Where | It says now | What is wrong | Better |
|---|---|---|---|
| `tipu.json:281`, goal of Sathyamangalam | “Take four of his **six** guns before General Medows arrives” | He had eleven and lost six. The truth text of the same battle says so: the game contradicts itself | “Take four of his guns before General Medows arrives” |
| `tipu.json:227`, `won` of The River in Flood | “The river had not stopped him, and by morning the allied camp was empty.” | The truth text now says rightly that six weeks lay between. Here it is still one night | “The river had not stopped him. Six weeks later the allies’ camp stood empty one morning, and Savanur opened its gates.” |
| The same battle, truth | – | Nobody tells the player that the game joins the two nights | Add: “The game puts into one night what took six weeks.” |
| `tipu.json:427`, message of The Bound Hedge | “The western column has lost its way among the ravines.” | It lost its way in the dark, through a muddled order | “The western column has lost its way in the dark.” |
| `campaign.md:157`, also `doubts.md:25` and `:100` | Annagudi at 11.00 N, 79.40 E, “a guess” | The place was found | 11.035 N, 79.427 E (Anaikudi) |
| `campaign.md:20` and `:155`, `doubts.md:24` and `:121` | “16 to 18 February 1782” | `tipu.json` already has the 17th and 18th | “17 and 18 February 1782” |
| `pronunciation.md:84` | Annagudi: “UN-nuh-goo-dee” | The village is called Anaikudi today | AA-nai-koo-dee; ask a Tamil speaker |
| `pronunciation.md:116` | Cheyur: “CHAY-yoor” | Today’s Sevur | SAY-voor; ask a Tamil speaker |
| `figures.md:45` | Monsieur Lally, “an officer from Savoy” | Not found in any book | “a French officer” |
| `campaign.md:287` and `:306` | the drawbridge that he had raised | No old book tells it. The truth text left it out; the plan should too | cut |
| `campaign.md:44` | “take four of his six guns” | as above | “take four of his guns” |
| `bednore.json:29` (spare battle) | General Matthews “met it on open ground before the town and lost about 500 of his 1,600 men within minutes” | The books put the fight at the long outer lines of the town | “The Company’s men stood behind the long outer lines of the town. These were stormed, and they went back to the fort with heavy loss.” |

The two sentences of `tipu.json` that speak of guns are worth mending first: they are spoken.

## Rani Rudrama Devi, Samrat Skandagupta, King Yashodharman (`claude/build-rudrama`)

| Where | It says now | Better |
|---|---|---|
| `js/missions/yashodharman.js:315`, `yashodharman.json:149`, goal line | “Drive Mihirakula away (100%)” | Drive King Mihirakula away |
| `js/missions/yashodharman.js:177`, goal line | “Drive Toramana away” | Drive King Toramana away |
| `js/missions/yashodharman.js:82`, `:145`, `:155`, `:156`, `:161`, `:190`, `:192`, messages and endings | “Toramana” alone | King Toramana |
| `js/missions/yashodharman.js:298` and `:321` | “Mihirakula is bowing his head”, “Mihirakula bows” | King Mihirakula … |
| `js/missions/skandagupta.js:142`, `skandagupta.json:61` | “… and the prince had too few men.” | … and Prince Skandagupta had too few men. |
| `docs/places/orugallu.md:11` | “Janniga-deva, chief of the Kayasthas until 1272” | until about 1270. Line 39 of the same file has it right |
| `docs/campaigns.md:922` | “about 1268 to 1270” | “the 1260s”, as in the game |
| `docs/campaigns.md:923` | “Ambadeva”, “about seventy” | “Amba-deva”, “about eighty” (after the historian Sastry) |

## The Chola battles (`claude/build-chola`)

| Where | It says now | Better |
|---|---|---|
| `rajendra.json:44` | “The emperor has fallen” | Take it out. The game itself shows “Emperor Rajendra Chola is wounded”; the old line would be recorded by mistake |
| `rajendra.json:247` | “The commander has fallen” | The same |
| `rajaraja.json:234`, “unsure” | “the inscription names Rajendra as the leader” | “The inscription gives a row of titles. The first translator took them for Emperor Rajaraja Chola, others for Prince Rajendra Chola.” |

This branch is older than the others: it does not have the repair of the frozen picture (`a78c69a` on the main branch), nor the new mouse, nor `tools/serve.py`. It should be brought up to date before anybody judges it again.

## Lachit Borphukan and Varkala (`claude/build-lachit`)

All points of history and all endings are mended. One is left and is known to the builder: the bank of earth is still called “Palisade” in the game (`docs/places/earthwall.md:87`). This branch, too, does not have the repair of the frozen picture yet, and walls are hit in all these battles.

---

# Part 3. Colachel and Kayamkulam

Read on 26 December 2026 in `claude/build-lachit` at `e548d55`: story, hint, goals, messages, endings, truth, the cards in `js/data.js` and the two place files. Compared above all with Mark de Lannoy’s book of 1997, which the builder used too. It was searched, and its passages about both sieges were read again. **Neither battle was played by me.**

## The short answer

1. **Two corners of the fort did not fall “when their own guns fired”.** They fell under the **weight** of nine guns that had just been put on them. The story is spoken: mend it before recording.
2. **The open battle of Kayamkulam is invented, and the player is not told.** The place file says that “the chapter’s text” says so. It does not: only the list “unsure” does, and no player sees that.
3. **The card of De Lannoy says that he “was taken at Colachel”. The truth text says that he was not.**
4. **“Its people belonged to Travancore”** is the wrong word for people, and what was done to them is left out.
5. The player is never the person, nobody lies dead, the titles are right, and the church is treated with great care.

## Colachel (`colachel`)

| Claim | Verdict | What the book says |
|---|---|---|
| “two corners fell down when their own guns fired” (story) | **Wrong** | 18 April: “when nine pieces of artillery were put on them, they collapsed … under the weight of the artillery”. The place file has it right |
| A fort of earth, brick and palm trunks; no lock on the gate | Right | Three bastions of mud, one of brick; no lock to be had in April |
| Commander Rijtel with three hundred men | Right | 250 Europeans and 50 lascorins |
| The fishermen were asked, and at first nobody came | Right | They feared the king’s anger. Later the Dutch decided to hire 400 |
| The monsoon, and the big ships gone | Right | Captain Hackert sailed on 3 May with nearly all the rice and powder |
| Batteries on the beach, south and east | Right | Letter of 25 June |
| “A mail boat! The fishermen have tipped it over.” | **Better than the builder claims** | After 15 July the postal boat with the interpreter was “wrecked on the beach because of treason of the mukkuvas”, the fishermen. This is recorded, not legend |
| The siege cost Travancore thousands of men | Right as reported | Say “by a Dutch letter” |
| Rijtel died on 2 August | Right, nearly | Wounded on the 2nd, died shortly afterwards |
| On the 9th a shot hit the powder in the church; the food burnt | Right | Between four and five in the afternoon |
| On the 12th the Dutch signed; promised a free march, and made prisoners | Right | |
| De Lannoy had deserted at Kanyakumari on 2 August and called on the fort to give up | Right | |
| He died in 1777 | Right | 1 June 1777 |
| “India remembers the 10th” | Right | [Wikipedia](https://en.wikipedia.org/wiki/Eustachius_De_Lannoy) gives 10 August for the new calendar and 31 July for the old one. So Menon’s “31 July” in the place file is **the same tradition**, not another date |
| The Dutch march out towards Padmanabhapuram | **Ours, and not said** | They were shut in. What did happen: on 7 August about 400 Dutch soldiers came from Kanyakumari, broke through the lines near Cobolon and turned back |
| Boats with rice all through the siege | **Ours, and not said** | The headman of the boats refused to sail for any money |
| Left out | – | A German officer, Duijvenschot, and 22 other deserters helped the besiegers; smallpox was in the camp |

| Where | It says | Better |
|---|---|---|
| Story | “two corners fell down when their own guns fired” | two corners fell down under the weight of their own guns |
| Truth, one sentence to add | – | “The boats and the marches out of the gate are ours. The mail boat is not: the fishermen did let it run ashore.” |
| `js/data.js`, De Lannoy | “was taken at Colachel and stayed” | came over from the Dutch in 1741 and stayed |
| Message | “The church on the beach belongs to the fishermen.” | The church inside the fort belongs to the fishermen. (On the map, and on its own card, it stands inside the works) |
| Message | “Too many are through.” | Too many Dutch soldiers are through. |
| Message | “A few more on the road, and nothing stands between them and Padmanabhapuram.” | If a few more get through, the road to Padmanabhapuram is open. |
| Message | “Without guns the long roof stands for ever.” | Without guns nobody can hit the long roof. |
| Message | “The others hold the trench” | Good, keep |
| Hint | “ask the fishermen which roof covers the powder” | Good, keep |

**Places.** Colachel town on OpenStreetMap lies at 8.1753 N, 77.2519 E, inside the ground of the fort: good. That the fort’s exact spot is a guess is said openly.

**Holy ground.** The church cannot be aimed at, no way leads past it, and the place file tells honestly that the powder really lay in it and that the Dutch had shot at it. This is the best handling of a holy place in all the battles that I have read.

## Kayamkulam (`kayamkulam`)

| Claim | Verdict | What the book says |
|---|---|---|
| Achyuta Variyar held Kollam | Right | With 3,000 men, “valiantly” |
| The attack failed, and Travancore reportedly lost 6,000 men | Right | June and July 1742 |
| Peace in September 1742, with a promise of money | Right | 25 September: 60,000 Quilon panam and an elephant |
| De Lannoy drilled the guard | Right, with the doubt that “unsure” names | From the end of 1742, in three months. Before him Duijvenschot had drilled a thousand |
| In 1747 he brought guns; the lines fell on 10 October after half a year; Achyuta Variyar died | Right | |
| In 1753 the Dutch promised to help none of the Maharaja’s enemies | Right | Treaty of Mavelikara, 15 August 1753 |
| In 1750 he dedicated his kingdom to Padmanabha | Right | January 1750 |
| One great open battle against three lines | **Ours, and not said to the player** | A siege ended the war |
| The Raja watches and offers peace | **Ours, and not said** | He fled by night, twice. His name in the book is only that of his house, Desinganadu |
| “by force, bribes and prisons” | Right, but too short | In May 1742 all churches, temples and palaces in Kayamkulam were burnt and the trees cut down. In 1746 temples were plundered, and the people drove the Maharaja’s general back. The place file tells it; the player does not hear it |
| The drilled men are bare-chested Nairs (place file, list for the figures) | **Not so by the book** | The guard was “dressed and armed like Europeans”, later in **red uniforms**, and many were small farmers, not Nairs. Tell the figure artist |

| Where | It says | Better |
|---|---|---|
| Truth, to add near the start | – | “The open battle in the game is ours: the war ended with a siege.” |
| Truth, to add after “made peace …” | – | “In that war the Maharaja’s soldiers burnt temples, churches and palaces in Kayamkulam, and its people fled.” |
| `won` | “Now its people belonged to Travancore, and they had to be treated well.” | Now the Maharaja ruled its people too, and he owed them the same care as his own. |
| `lost`, the second one | “The men met the lines scattered, and too few stood together …” | The men were scattered when they met the lines, and too few stood together … |
| Message | “Stand twelve Nair swordsmen in the drill yard and leave them there.” | Put twelve Nair swordsmen in the drill yard and leave them there. |
| Message | “It stands in three lines before Krishnapuram and will not wait for ever.” | Kayamkulam’s army stands in three lines before Krishnapuram. It will soon march. |
| Message | “Nobody gets in today. The men are called back to save them.” | Nobody gets in today. The men are called back before more are hurt. |
| Heading | “The day is lost” | Good, keep |
| `docs/places/kayamkulam.md`, “Ours or guessed” | “The open battle is invented (as the chapter’s text says)” | True only after the truth text is mended |

**Places.** Krishnapuram palace is right to 10 m (OpenStreetMap 9.1503, 76.5088). The place file says clearly that 26 km are drawn on 13 tiles; the player is not told, and that is fine.

**Holy ground.** The temple of Krishnapuram and that of Oachira are named as no targets, not built, and no route passes there. Good.

## Could not be checked

- The Dutch papers themselves: I read what the book quotes.
- The course of the lines of Kollam, and the exact ground of the fort at Colachel.
- The local tale of the oars on the beach: I found no old source, and the text rightly calls it a tale.

## Sources

- Mark de Lannoy, *The Kulasekhara Perumals of Travancore* (1997), pages 86 to 104, 112 to 115, 121 to 125, 157 to 169: https://archive.org/details/2348448920908238
- V. Nagam Aiya, *Travancore State Manual* 1 (only searched): https://archive.org/details/travancorestate00aiyagoog
- https://en.wikipedia.org/wiki/Eustachius_De_Lannoy
- https://www.openstreetmap.org
- For part 2: the sources of `REVIEW-new-battles.md` and `REVIEW-tipu.md`; no new ones.
