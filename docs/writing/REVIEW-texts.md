# Review: every text on the screen against the three rules

Read on 26 December 2026: the game as it stood at `4dee542` on `claude/wizardly-curie-rkbddg`. All line numbers are from that version. If the game has moved on, search for the words, not the number.

**The three rules.** (a) Nobody *is* the legend. Stories tell about the person, in the third person and the past, and never say "you" to the listener. Orders to the player ("Hold the gate") are fine in goals, hints and messages. (b) Full respectful titles every time. (c) No legend is told as fallen or dead in a title, goal or message: "wounded and carried away".

**How it was done.** A script took every text out of the game with its line number. The texts were then read, not only searched: 4,554 pieces of text from the `js` files (all 41 battle files, cards, menus, open match) and `index.html`. The 1,433 sentences on the story pages in `assets/story/` were compared with them by script, and what differs was read. A second script then checked that each line named below really holds the words quoted: 311 places, all right.

## The short answer

1. **The big mistakes of the last review are gone.** No title, goal or message in the game says "has fallen" of a legend any more, with one exception below. "You are …" is gone from every text on the screen.
2. **One hero is still told as fallen:** Murarbaji Deshpande in "Purandar Again" (`shivaji_storm.js` 100). Five more messages or endings say it with other words, about Shivaji Maharaj, Maharana Pratap, Tanaji Malusare and Prataprao Gujar. 6 places, and 4 softer.
3. **The game makes nobody the person any more.** The story and truth texts never say "you" to the listener. **10 endings still do** ("12 of your men are dead").
4. **Titles are missing in 5 texts, and on nearly every hero's button.** The small army buttons keep only the last word of a long name. Maharana Pratap reads "Pratap", Chhatrapati Shivaji Maharaj reads "Maharaj", Pulakeshin II reads "II", and Rani Naiki Devi reads "king". This is one rule in one line (`js/ui.js` 18), so one repair mends them all.
5. **"Chhatrapati" before 6 June 1674 is mended** in every text of the game.
6. **Texts not yet in the game** have 10 breaches of their own, the Hindi lists 21, and seven old voice sentences still say "You are Lachit" or "You are Marthanda Varma". Mend them before they are used. The shop page is the most public one.

---

# Part 1. In the game now, worst first

## 1. A legend or hero told as fallen (c)

| File: line | Text now | Rule | Better |
| --- | --- | --- | --- |
| `js/missions/shivaji_storm.js` 100 | "Murarbaji Deshpande has fallen. Nobody opens the gate. The soldiers of the fort fight on without him." | (c) hero | "Murarbaji Deshpande is wounded and carried inside. Nobody opens the gate. The soldiers of the fort fight on without him." |
| `js/missions/shivaji_pune.js` 168 | "The Maharaj is hit, and the men who carry him do not get past the last lamp." | (c) legend | Title: "Shivaji Maharaj is wounded and carried away". Text: "His men carried him out through the lanes of his childhood. The Khan was still in Pune." |
| `js/missions/pratap.js` 143 | "His horse carries him off the yellow earth, but he will not lead an army again." | (c) legend; and untrue, he led armies for years | "His horse carried him off the yellow earth. Without him the army of Mewar went back into the hills." |
| `js/missions/shivaji_umrani.js` 182 | "Seven saddles were empty that night." | (c) hero (Prataprao Gujar is one of the seven) | "The army stood, and Bahlol Khan turned back." The true part tells the rest |
| `js/missions/shivaji_umrani.js` 120 | "All seven are down. The army is losing courage." | (c) hero | "All seven are wounded and carried away. The army is losing courage." |
| `js/missions/shivaji_sinha.js` 99 | "Tanaji Malusare is down." | (c) hero, softer (three forms of the text in this line) | "Tanaji Malusare is wounded and carried back. His men look at the ropes …" |

Murarbaji Deshpande: the same battle says it rightly twice, on lines 117 and 123 ("is wounded", "had been carried in wounded"). Only the message is wrong.

**Softer, but worth changing with the others**

| File: line | Text now | Rule | Better |
| --- | --- | --- | --- |
| `js/missions/pratap_sieges.js` 417 | "His men bring him away under the trees. The long hunt is over." | (c) sounds like the end of him | "His men brought him away under the trees. The hunters had the valley." |
| `js/missions/pulakeshin.js` 242 | "More than thirty years he was king. Without him the town cannot hold." | (c) sounds like an obituary | "He had been king for more than thirty years. Without him the town could not hold." |
| `js/data.js` 764 | "If he falls his men lose courage" | (c) card of Tanaji Malusare | "If he is carried away, his men lose courage" |
| `js/missions/akbar.js` 89 | "If he falls, the army breaks." | (c) card of Man Singh | "If he is carried from the field, the army breaks." |

## 2. "You" in an ending (a)

The endings are part of the story, so the rule holds there.

| File: line | Text now | Rule | Better |
| --- | --- | --- | --- |
| `js/missions/prithviraj.js` 126 | "of your men and … of theirs are dead." | (a) | "{n} men of Ajmer and {n} of theirs were dead." |
| `js/missions/pratap.js` 144 | "of your men are dead. The hills hide the others." | (a) | "{n} men of Mewar were dead. The hills hid the others." |
| `js/missions/shivaji_hills.js` 93 | "of your men are dead. The others are carrying new stones up the hill." | (a) | "{n} of the Maharaj’s men were dead. The others carried new stones up the hill." |
| `js/missions/shivaji_hills.js` 94 | "Too few of your men are left to close it." | (a) | "Too few men were left to close it." |
| `js/missions/shivaji_hills.js` 188 | "of your riders are dead. The others ask where they will ride next." | (a) | "{n} riders were dead. The others asked where they would ride next." |
| `js/missions/shivaji_rain.js` 160 | "of your men can still stand." | (a) | "{n} men could still stand." |
| `js/missions/prithviraj_early.js` 330 | "of your … men came back." | (a) | "{n} of the {n} men came back." |
| `js/missions/samudragupta_far.js` 96 | "The forest closes behind your men." | (a) | "The forest closed behind his men." |
| `js/missions/chandragupta.js` 269 | "Hold what is won before you take more." | (a) advice | leave out, or give it as a hint under the ending |
| `js/missions/krishnadevaraya_sieges.js` 133 | "Give them shields before you give them orders." | (a) advice | leave out, or give it as a hint under the ending |

The player as the person: **found nowhere on the screen**. "You play <b>Magadha</b>" in the open match (`js/data.js` 44) names a kingdom, not a person. That is fine.

## 3. Titles missing or wrong (b)

| File: line | Text now | Rule | Better |
| --- | --- | --- | --- |
| `js/data.js` 284 | "Teacher of Chandragupta. Never leave him behind." | (b) | "Teacher of Samrat Chandragupta Maurya. Never leave him behind." |
| `js/data.js` 285 | "Teacher of Chandragupta, also called Kautilya." | (b) | "Teacher of Samrat Chandragupta Maurya, also called Kautilya." |
| `js/data.js` 455 | "Uncle of Pulakeshin, king of the Chalukyas for many years" | (b) | "Uncle of Pulakeshin II, king of the Chalukyas for many years" |
| `js/data.js` 770 | "The brother of Tanaji." | (b) | "The brother of Tanaji Malusare." |
| `js/missions/pulakeshin_early.js` 21 | "So Pulakeshin left Vatapi … Pulakeshin’s own flag … Pulakeshin had a store of grain" | (b), three times | "Pulakeshin II" or "the young king" each time |

**The small army buttons.** Seen on the screen in the play report (its point S4), and still the same in the code:

| File: line | Text now | Rule | Better |
| --- | --- | --- | --- |
| `js/ui.js` 18 | "name.length > 10 ? name.split(' ').pop() : name" | (b) | see below |
| `js/ui.js` 16 | "'Prithviraj Chauhan': 'Prithviraj'" | (b) | see below |

What the rule makes of the names:

| Full name (`js/data.js`) | On the button |
| --- | --- |
| Maharana Pratap (600) | **Pratap** |
| Shivaji Maharaj (696) | **Maharaj** |
| Chhatrapati Shivaji Maharaj (858) | **Maharaj** |
| Samrat Ashoka (185) | **Ashoka** |
| Chandragupta Maurya (276) | **Maurya** |
| Samrat Chandragupta Maurya (294) | **Maurya** |
| Samrat Samudragupta (270) | **Samudragupta** |
| Pulakeshin II (440) | **II** |
| Rani Naiki Devi and the child king (465) | **king** |
| Prithviraj Chauhan (215) | **Prithviraj** |
| Hammir Dev Chauhan (1032) | **Chauhan** |
| Emperor Krishnadevaraya (313) | **Krishnadevaraya** |
| Maharana Sanga (1104) | **Sanga** |
| Rani Durgavati (539) | **Durgavati** |
| Padshah Akbar (1256) | **Akbar** |
| Padshah Akbar, fourteen years old (1280) | **old** |
| Peshwa Bajirao (472) | **Bajirao** |
| Sultana Chand Bibi (1232) | **Bibi** |
| Son of King Porus (179) | **Porus** |
| Tanaji Malusare (761) | **Malusare** |
| Suryaji Malusare (767) | **Malusare** |
| Bajiprabhu Deshpande (731) | **Deshpande** |
| The Jhala Chief (618) | **Chief** |
| Muhammad Shah (1056) | **Shah** |

The two brothers at Sinhagad both read "Malusare", so nobody can tell them apart. Better: give every hero a short name of his own beside the full one, with the title in it ("Mah. Pratap" is not nice; two lines, "Maharana / Pratap", would be). If there is no room, keep the title and let the letters be smaller. King Porus is right already, because his name is short enough.

---

# Part 2. Softer cases, grouped

## 4. Short titles in headings, and "the king" for the Chhatrapati (b)

In running text "the Maharana" after the full name is good English. In a heading it stands alone, so the full name is better.

| File: line | Text now | Rule | Better |
| --- | --- | --- | --- |
| `js/missions/krishnadevaraya.js` 158 | "The Emperor is wounded and carried away" | (b) heading | "Emperor Krishnadevaraya is wounded and carried away" |
| `js/missions/krishnadevaraya_sieges.js` 135, 271, 406 | "The Emperor is wounded and carried away" | (b) heading | the same |
| `js/missions/sanga.js` 103, 192, 283, 381 | "The Maharana is wounded and carried away" | (b) heading | "Maharana Sanga is wounded and carried away" |
| `js/missions/chandragupta.js` 383 | "The Samrat is wounded and carried away" | (b) heading | "Samrat Chandragupta Maurya is wounded and carried away" |
| `js/missions/durgavati.js` 126, 230, 376 | "The Rani must leave the field" | (b) heading | "Rani Durgavati must leave the field" |
| `js/missions/bajirao.js` 127, 241, 363, 474 | "The Peshwa must leave the field" | (b) heading | "Peshwa Bajirao must leave the field" |
| `js/missions/shivaji_vellore.js` 24 | "and the king rode on" | (b) | "and the Maharaj rode on" |
| `js/missions/shivaji_vellore.js` 44 | "The king has gone south." | (b) | "The Maharaj has gone south." |
| `js/missions/shivaji_vellore.js` 107 | "the king called his men home" | (b) | "the Maharaj called his men home" |
| `js/missions/shivaji_last.js` 112 | "There were not ten riders left around the king" | (b) | "… around the Maharaj" |
| `js/data.js` 860 | "The crowned king." | (b) card | "The crowned Chhatrapati." |
| `js/data.js` 861 | "A crowned king since last summer." | (b) card | "Chhatrapati since last summer." |
| `js/data.js` 890, 891 | "The king on horseback" | (b) card | "The Maharaj on horseback" |

**"Samrat" for Chandragupta Maurya.** In his first two battles he is called "Chandragupta Maurya" without "Samrat", because he was not crowned yet (`chandragupta.js` 43, 59, 141, 143, 147, 148, 150, 177, 197, 259, 264, 268, 269, and the card, `js/data.js` 276). From the third battle on he is "Samrat". This follows history, like "Shivaji Maharaj" before 1674. **You decide** whether you want "Samrat" from the start.

**No title at all:** Prithviraj Chauhan, Hammir Dev Chauhan, Pulakeshin II. This is so everywhere, on purpose it seems. If you want one, "Samrat Prithviraj Chauhan" and "Samrat Pulakeshin II" are used today; "Maharaja" would fit Hammir Dev Chauhan. You decide.

## 5. Companions and opponents with half a name (b)

| File: line | Text now | Rule | Better |
| --- | --- | --- | --- |
| `js/missions/shivaji_salher.js` 21 | "Let Prataprao turn away." | companion | Prataprao Gujar |
| `js/missions/shivaji_salher.js` 22 | "Let Prataprao draw the enemy riders away" | companion | Prataprao Gujar |
| `js/missions/shivaji_salher.js` 88 | "Moropant’s foot soldiers are in the trees." | companion | Moropant Pingle’s |
| `js/missions/shivaji_salher.js` 121 | "Riders following Prataprao" | companion | a counter with little room; leave it |
| `js/missions/shivaji_umrani.js` 183 | "Prataprao is wounded and carried away" | **hero of the battle**, heading | "Prataprao Gujar is wounded and carried away" |
| `js/missions/shivaji_sixty.js` 28 | "Kondaji killed the commander" | **hero of the battle** | Kondaji Farzand |
| `js/missions/shivaji_sixty.js` 106 | "Light the signal for Annaji." | companion | Annaji Datto |
| `js/missions/shivaji_last.js` 112 | "Bahirji searched the hills until morning." | companion | Bahirji Naik |
| `js/data.js` 848, 849 | "Leads the riders at Prataprao’s side." | companion | Prataprao Gujar’s |
| `js/missions/bajirao.js` 283 | "Let Holkar and Shinde charge!" | companions | fine as a short order |
| `js/missions/pulakeshin.js` 42 | "Many kings had bowed to Harsha" | opponent, first named in full | "to him" |
| `js/missions/pulakeshin.js` 102 | "Turn Harsha back" | opponent, goal | "Turn Samrat Harsha back" |
| `js/missions/pulakeshin.js` 110 | "Harsha turns back" | opponent, heading | "Samrat Harsha turns back" |

"Emperor Babur" is the name on his card, and the Khanwa and Bayana texts say only "Babur" (`sanga.js` 297, 380, 394, 473). He is the opponent, so this is a matter of taste.

## 6. Companions and opponents told as fallen (c)

The rule speaks of legends. These are others. You decide whether it should hold for them too.

| File: line | Text now | Rule | Better |
| --- | --- | --- | --- |
| `js/missions/porus.js` 107 | "The prince has fallen beside his chariot." | companion, his son | "The prince is wounded and carried from his chariot." |
| `js/missions/pratap.js` 112 | "The Jhala chief has fallen under the umbrella." | companion | "The Jhala chief is struck down under the umbrella." or as it is: the sacrifice is the point of this battle. You decide |
| `js/missions/durgavati.js` 160 | "Arjun Das has fallen there." | companion | "Arjun Das is wounded and carried away." |
| `js/missions/shivaji_salher.js` 55 | "Suryaji Kakde has fallen." | companion, two forms | "Suryaji Kakde is wounded and carried away." |
| `js/missions/shivaji_rain.js` 95 | "Shiva Kashid did not come back." | companion | quiet and true. Leave it |
| `js/missions/hammir.js` 157 | "had left the height to fight below, and he was dead." | companion, story | history. Leave it |
| `js/missions/hammir.js` 206 | "That was the trap in which Bhimasimha died." | companion, message | "That was the trap that caught Bhimasimha." |
| `js/missions/pratap.js` 310 | "Mujahid Beg has fallen." | opponent | "Mujahid Beg is wounded and carried away." |
| `js/missions/shivaji_sinha.js` 110 | "Uday Bhan has fallen, sword in hand." | opponent | "Uday Bhan is wounded, sword in hand, and carried away." |
| `js/missions/akbar.js` 716 | "Ikhtiyar-ul-Mulk has fallen." | opponent | "Ikhtiyar-ul-Mulk is wounded and carried away." |
| `js/missions/shivaji.js` 80 | "Afzal Khan is dead!" | opponent | history, and the start of this battle. Leave it |
| `js/missions/shivaji.js` 47 | "Now Afzal Khan was dead" | opponent, story | history. Leave it |
| `js/missions/hammir.js` 388 | "Nusrat Khan was dead" | opponent, ending | history. Leave it |
| `js/missions/krishnadevaraya.js` 116 | "or he will die!" | the Sultan, message | "Take the men back from him, or he is lost!" |
| `js/missions/krishnadevaraya.js` 41 | "do not let the Sultan be killed" | the Sultan, hint | "and keep the Sultan alive" |

Places that "have fallen" are fine: Kalinga (`ashoka.js` 128), Purandar (`shivaji_storm.js` 124), Jaitpur (`bajirao.js` 241), a kingdom in the open match (`js/main.js` 253).

## 7. Stories that slip into the present (a)

One sentence each. The rest of the story is in the past.

| File: line | Text now | Rule | Better |
| --- | --- | --- | --- |
| `js/missions/chandragupta.js` 43 | "This battle cannot be won. Everything can still be lost." | (a) past tense | "This battle could not be won. Everything could still be lost." |
| `js/missions/krishnadevaraya_sieges.js` 296 | "The guns will speak first. After that, they are silent for a long time." | (a) | "The guns would speak first. After that they would be silent for a long time." |
| `js/missions/samudragupta_far.js` 31 | "Every king stands behind his warriors, and a second path leads to every king." | (a) | "Every king stood behind his warriors, and a second path led to each of them." |
| `js/missions/pulakeshin.js` 148 | "At night the men of Vatapi know the paths, and his do not." | (a) | "At night the men of Vatapi knew the paths, and his did not." |
| `js/missions/pulakeshin_early.js` 21 | "The villages will follow the one who feeds them." | (a) | "The villages would follow the one who fed them." |
| `js/missions/prithviraj_early.js` 30 | "Keep him near them, and they will fight." | (a) | "If he stayed near them, they would fight." |
| `js/missions/prithviraj_early.js` 189 | "There are two roads round the hill and the wood" | (a) | "There were two roads …" |
| `js/missions/prithviraj_last.js` 39 | "They want to be followed." | (a) | "They wanted to be followed." |
| `js/missions/akbar.js` 181 | "They want to be followed." | (a) | "They wanted to be followed." |
| `js/missions/akbar.js` 422 | "And if Rao Surjan wants to talk, let there be peace." | (a) | move to the hint |
| `js/missions/shivaji_rain.js` 115 | "Until then nobody passes. There will be more of them than anyone can count." | (a) | "Until then nobody was to pass." |
| `js/missions/shivaji_vellore.js` 24 | "This will take more than a year." | (a) | "It would take more than a year." |
| `js/missions/chandbibi.js` 141 | "When it is dark, do not let the men run away to rob the carts." | (a) | move to the hint |

Many stories also end with an order to the player ("Hold both hills and the town until dark"). There is no "you" in it, and the player needs it. It would be cleaner in the hint.

## 8. Endings told in the present (a)

68 lines. Others (most of Maharana Sanga, Rani Durgavati, Peshwa Bajirao, Ponda, Vellore, The Last Ride) are in the past, so the game mixes both. If you want one way, it is the past.

`ashoka.js` 128, 129 · `porus.js` 129 · `samudragupta.js` 118, 119 · `samudragupta_far.js` 96, 193, 194 · `pulakeshin.js` 110, 111, 242 · `pulakeshin_early.js` 108, 109 · `pulakeshin_puri.js` 99, 100 · `naiki.js` 123, 124 · `prithviraj.js` 126 · `prithviraj_early.js` 166, 167, 330, 331 · `prithviraj_last.js` 164 · `hammir.js` 141, 245, 525 · `pratap.js` 143, 144, 243, 330, 331, 332, 425, 426 · `pratap_sieges.js` 153, 282, 283, 417 · `shivaji.js` 142, 143 · `shivaji_hills.js` 93, 94, 188, 189 · `shivaji_road.js` 129 · `shivaji_rain.js` 95, 96, 160, 161, 251, 252 · `shivaji_umber.js` 118, 119 · `shivaji_pune.js` 167, 168 · `shivaji_sinha.js` 131 · `shivaji_salher.js` 128 · `shivaji_umrani.js` 183 · `akbar.js` 162, 298, 407, 517, 633, 634, 741, 742 · `sanga.js` 192, 381

## 9. Endings that give advice (a)

"Ride further next time, and turn later." There is no "you" in them, and a player who has lost wants to know why. But they stand inside the story. Better: a line of its own under the ending, "Next time: …". 30 lines:

`chandragupta.js` 148, 149, 150, 269, 381, 382, 383 · `krishnadevaraya.js` 155, 156, 157, 158 · `krishnadevaraya_sieges.js` 132, 133, 134, 135, 267, 268, 269, 270, 271, 404, 405, 406, 407 · `bajirao.js` 127, 241, 363, 474 · `shivaji_road.js` 129 · `shivaji_sixty.js` 133

---

# Part 3. History: you decide

The true parts ("What happened …") tell how people died. The rule leaves this open. They are told calmly, and I would keep them, except where noted.

| File: line | Text now | Who | Kind |
| --- | --- | --- | --- |
| `js/missions/pulakeshin.js` 238 | "He is presumed to have died in the battle" | Pulakeshin II | legend |
| `js/missions/prithviraj_early.js` 327 | "ten years after Prithviraj Chauhan was dead" | Prithviraj Chauhan | legend, and easy to avoid: "ten years later" |
| `js/missions/prithviraj_last.js` 161 | "Prithviraj Chauhan was caught as he tried to get away" | Prithviraj Chauhan | legend; goes on to his death |
| `js/missions/hammir.js` 522 | "Hammir Dev Chauhan led his last few men out and died" | Hammir Dev Chauhan | legend |
| `js/missions/sanga.js` 473 | "Maharana" | Maharana Sanga (1528, said to be poisoned) | legend |
| `js/missions/durgavati.js` 373 | "died by her own dagger rather than be captured" | Rani Durgavati | legend; the hardest one for children |
| `js/missions/pratap_sieges.js` 414 | "He died on 19 January 1597" | Maharana Pratap | legend, told quietly |
| `js/missions/pratap_sieges.js` 150 | "He died soon after." | Jaimal Rathore and Patta Chundawat | heroes of the battle |
| `js/missions/bajirao.js` 471 | "The Peshwa died on 28 April 1740" | Peshwa Bajirao | legend |
| `js/missions/chandbibi.js` 221 | "Sultana Chand Bibi" | Sultana Chand Bibi (killed in 1600) | legend |
| `js/missions/shivaji_last.js` 29 | "He died of an illness at Raigad in early April 1680." | Chhatrapati Shivaji Maharaj | legend, told quietly |
| `js/missions/shivaji_rain.js` 93 | "was killed when they saw their mistake" | Shiva Kashid | companion |
| `js/missions/shivaji_rain.js` 157 | "held it and was killed" | Bajiprabhu Deshpande | hero of the battle |
| `js/missions/shivaji_storm.js` 22 | "led 700 men out against Diler Khan and was killed" | Murarbaji Deshpande | hero of the battle |
| `js/missions/shivaji_sinha.js` 25 | "met in the fight, and both died" | Tanaji Malusare and Uday Bhan | hero and opponent |
| `js/missions/shivaji_umrani.js` 28 | "with only six riders, and the seven died" | Prataprao Gujar | hero of the battle |
| `js/missions/shivaji_last.js` 29 | "held him for three days and was killed" | Sidhoji Nimbalkar | companion |
| `js/missions/porus.js` 126 | "His son was among the dead" | the son of King Porus | companion |
| `js/missions/shivaji.js` 139 | "Afzal Khan was killed" | Afzal Khan | opponent |
| `js/missions/akbar.js` 630 | "He was captured, unconscious, and put to death." | Samrat Hemu | opponent |
| `js/missions/hammir.js` 386 | "he died two or three days later" | Nusrat Khan | opponent |

The story pages with drawings tell the same in `assets/story/` in their own words: `chittor.json`, `dewair.json`, `mahoba.json`, `tarain2.json`, and of companions `hydaspes.json` and `haldighati.json`.

Not yet in the game, the same question: Rani Rudrama Devi (her third battle), Lachit Borphukan (Saraighat), Tipu Sultan (the last battle), and the drafts for Rani Durgavati's second day and Hammir Dev Chauhan's last gate in `docs/writing/pages/`.

---

# Part 4. Texts that are not on the screen yet

**No file in `docs/` is loaded by the game.** The battle drafts there were the source of the texts in `js/`. Not yet in the game: Lachit Borphukan, Maharaja Marthanda Varma, Samrat Rajaraja Chola, Samrat Rajendra Chola, Rani Rudrama Devi, Samrat Skandagupta, Yashodharman, Tipu Sultan, the Chronicle, "Did you know", the menu lines, the shop page and all Hindi.

## 10. English drafts

| File: line | Text now | Rule | Better |
| --- | --- | --- | --- |
| `docs/writing/shop.md` 17 | "Hold the river as King Porus. March on Kalinga as Samrat Ashoka, and learn what the victory cost. Face the horsemen of Ghor as Prithviraj Chauhan." | (a) the buyer is made the person | "Hold the river beside King Porus. March on Kalinga with Samrat Ashoka … Face the horsemen of Ghor beside Prithviraj Chauhan." |
| `docs/writing/shop.md` 17 | "In the campaigns you stand where the people of history stood." | (a) near it | "In the campaigns you fight beside the people of history." |
| `docs/writing/shivaji.json` 346 | "Our captain is dead. We are as brave as he was. Hold!" | (c) Murarbaji Deshpande | "Our captain is wounded. We are as brave as he is. Hold!" |
| `docs/writing/rudrama.json` 88 | "Mallikarjuna has fallen. The men are looking at the Rani." | (c) companion | "Mallikarjuna is wounded and carried away. …" |
| `docs/writing/chronicle.json` 1510, 1511 | "Samrat Krishnadevaraya" | (b) | Emperor Krishnadevaraya, as in the game |
| `docs/writing/chronicle.json` 788 | "When the emperor Akbar travelled" | (b) | "When Padshah Akbar travelled" |
| `docs/writing/didyouknow.json` 173 | "The emperor Samudragupta" | (b) | Samrat Samudragupta |
| `docs/writing/didyouknow.json` 408, 418 | "King Harsha" | (b) | Samrat Harsha |

The Chronicle calls Prithviraj Chauhan, Maharana Pratap, Rani Lakshmibai and nearly all others by their full names. In its texts Harsha and Chandragupta II often stand without "Samrat". It tells how nearly every person died; it is a reference book, so I would leave that.

## 11. Hindi lists

They follow an older English text, so the old mistakes live on in them. Nobody is the hero in them any more: the notes say so, and I found no such row.

| File: line | English in the row | Rule, and the Hindi now | Better |
| --- | --- | --- | --- |
| `docs/hindi.md` 514 | "Ashoka has fallen" | (c) (b) अशोक गिर पड़े | सम्राट अशोक घायल हैं, और उन्हें ले जाया जाता है |
| `docs/hindi.md` 550 | "Porus has fallen" | (c) (b) पोरस गिर पड़े | राजा पोरस घायल हैं, और … |
| `docs/hindi.md` 588 | "Maharana Pratap is struck down" | (c) महाराणा प्रताप गिर पड़े | महाराणा प्रताप घायल हैं, और … |
| `docs/hindi.md` 719 | "Prithviraj Chauhan has fallen" | (c) पृथ्वीराज चौहान गिर पड़े | पृथ्वीराज चौहान घायल हैं, और … |
| `docs/hindi.md` 684 | "Prince Amar Singh is struck down" | (c) companion | the same way |
| `docs/hindi.md` 586 | "The Jhala chief has fallen" | (c) companion | the same way |
| `docs/hindi-legends.md` 785 | "Hammir Dev Chauhan had fallen on the ramp" | (c) वीरगति को प्राप्त हुए थे, "died a hero" | the new English says he is wounded and carried away |
| `docs/hindi-legends.md` 789 | "The Maharana had fallen, and Mewar’s horsemen scattered." | (c) महाराणा नहीं रहे थे, "was no more" | the same |
| `docs/hindi-legends.md` 130, 153, 177, 201, 225 | "Sanga must live" | (b) साँगा alone | महाराणा साँगा, as in the row 788 of the same file |
| `docs/hindi-legends.md` 276, 302 | "Durgavati must live" | (b) दुर्गावती alone | रानी दुर्गावती |
| `docs/hindi-legends.md` 521, 585, 611 | "Keep Bajirao alive" | (b) बाजीराव alone | पेशवा बाजीराव |
| `docs/hindi.md` 507 | "Keep Ashoka alive" | (b) अशोक alone | सम्राट अशोक |
| `docs/hindi.md` 541 | "Keep Porus alive" | (b) पोरस alone | राजा पोरस |
| `docs/hindi.md` 116 | "Eldest son of Pratap." | (b) प्रताप alone | महाराणा प्रताप |

More rows with the name alone: `docs/hindi.md` 91, 457, 505, 509, 534, 539, 545. `docs/hindi-legends.md` line 110 has the same वीरगति as 785. It is best to make the Hindi again from the English of the day it goes in.

## 12. Old voice recordings

Heard, not shown, and these battles are not in the game yet. The drafts are already mended, only the recordings are old. Noted here so that they are not used by mistake; I touched nothing.

| File: line | Text now | Rule | Better |
| --- | --- | --- | --- |
| `assets/voice/stories/stories.json` 174, 858, 1604, 3357 | "You are Lachit" | (a) (b) | "Lachit Borphukan was …" as in the draft text now |
| `assets/voice/stories/stories.json` 581, 1934, 3975 | "You are Marthanda Varma" | (a) (b) | "Maharaja Marthanda Varma was …" as in the draft text now |
| `assets/voice/stories/stories.json` 1636 | "Shivaji had escaped from Agra" | (b) | "Shivaji Maharaj had escaped from Agra" |

---

# Part 5. The old list in PLAYED.md: what is mended

**Mended, now "is wounded and carried away" or the like:** `prithviraj.js` 126 · `prithviraj_early.js` 167, 331 · `prithviraj_last.js` 164 · `sanga.js` 103, 192, 283, 381 · `hammir.js` 142, 389, 525 · `pulakeshin.js` 111, 242 · `pulakeshin_early.js` 109 · `pulakeshin_puri.js` 100 · `samudragupta.js` 119 · `samudragupta_far.js` 96, 194 · `chandragupta.js` 148, 269, 383 · `ashoka.js` 129 · `porus.js` 129 · `krishnadevaraya.js` 158 · `krishnadevaraya_sieges.js` 135, 271, 406 · `chandbibi.js` 125 · `shivaji_sinha.js` 125, 131 · `shivaji_rain.js` 161, 252 · `shivaji_sixty.js` 133 · `pratap_sieges.js` 145, 153 · `shivaji_storm.js` 117. That is every title in the old list that named a legend, and Bajiprabhu Deshpande, Firangoji Narsala, Kondaji Farzand, Tanaji Malusare and the two captains of Chittor too.

**Also mended:** "You won a throne and lost it", "You had ruled for only a few months", the hero cards that said "You are …", and "Chhatrapati" before 1674.

**Not mended:** `shivaji_storm.js` 100 (Murarbaji Deshpande), the companions and opponents in point 6, and the short names on the army buttons.

# Part 6. What I did not read or cannot say

- I read the texts in the files. I did not play for this review, so I did not see each one on the screen. The button names come from the rule in the code and one earlier look while playing.
- Of the story pages, the voice list, the reading script and the drafts, sentences that are word for word the same as in the game were skipped by the script. Only what differs was read.
- `docs/writing/drawings.json` and the picture descriptions in `docs/writing/pages/` are orders for the painter, not texts for the player. I did not check them. They often say "Lachit" or "Chand Bibi" alone.
- The licence list, the villagers’ short cries and the land files (names of places) were only skimmed.
- Hindi was searched for bare names and for words of falling and dying, and those rows were read. The long Hindi texts were not read in full. A Hindi speaker should read them.
- Texts inside pictures were not checked, and neither were the names of places on the maps, except for titles.
- Whether a text is true was not the question here. See the other reviews for that.
