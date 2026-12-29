# Hindi texts for Age of India

All texts of the game in simple Hindi (Devanagari), for the people who build it into the code. **Nothing here has been put into the code.**

- **Taken from:** branch `claude/wizardly-curie-rkbddg`, commit `8705377`, 24 December 2026. Checked again at commit `483de22`: no text of the game had changed. Texts written later are missing.
- **Curly brackets** are filled in by the game: `{n}` is a number, `{name}` a name. The Hindi may place them in another order than the English.
- **A slash** between two sentences shows two forms of the same text; the game picks one.
- `<b>…</b>` is bold type and stays as it is.
- The player is addressed as आप, in short orders only, and never is the king or hero: the stories speak about them (वे थे). The player's kings and heroes take the respectful form (हैं, उन्हें).
- Dates and numbers are written with 1, 2, 3, as is usual in Hindi today.
- **Not checked:** I (Claude) wrote this list. No Hindi speaker has read it. Please let one read it before it goes in the game, first the long history texts and the short words on buttons. Whether each text fits its button was not tested.
- **Mended on 26 December 2026 after the second reader (`docs/writing/REVIEW-texts.md`):** nobody is told as fallen (घायल हैं, उन्हें रणभूमि से ले जाया गया), and the legends carry their titles (सम्राट अशोक, राजा पोरस, महाराणा प्रताप, महाराणा साँगा, रानी दुर्गावती, पेशवा बाजीराव). Only the rows the reader named and their like were changed. The lists still follow an older English text: before any Hindi goes into the game, make it again from the English of that day.
- **Grammar the code must handle:** Hindi words change with gender (लकड़ी सस्ती, लोहा सस्ता) and before पर, में, को (रास्ता, रास्ते पर). Where this matters, the note says so.


## Words used everywhere

| English | Hindi | Note |
|---|---|---|
| Food | अन्न |  |
| Wood | लकड़ी |  |
| Stone | पत्थर |  |
| Gold | सोना | the fourth resource; it was called Iron until 26 December. Iron as a metal in names and stories (Iron Axe, iron helmet) stays लोहा |
| People | प्रजा |  |
| Gram Age | ग्राम युग |  |
| Nagar Age | नगर युग |  |
| Kila Age | क़िला युग |  |
| Shahi Age | शाही युग |  |
| Gram | ग्राम | button |
| Nagar | नगर | button |
| Kila | क़िला | button |
| Magadha | मगध | kingdom |
| Kosala | कोसल | kingdom |
| Maurya / Kalinga / Chola / Chalukya / Amber | मौर्य / कलिंग / चोल / चालुक्य / आमेर | realms of an open match in later ages (REALMS in js/data.js) |
| Vermilion | सिंदूरी | colour |
| Indigo | नीला | colour; the plain word for blue, everybody knows it |
| Turmeric | हल्दी पीला | colour |
| Leaf | पत्ती हरा | colour |
| Jasmine | चमेली सफ़ेद | colour |
| Plum | जामुनी | colour |
| Peacock | मोर नीला | colour |
| Marigold | गेंदा नारंगी | colour |
| Brick, tile and polished stone: all buildings stand a quarter stronger. Brings the Guardsman and the Tower Elephant. | ईंट, खपरैल और चमकाया हुआ पत्थर: सब इमारतें एक चौथाई ज़्यादा मज़बूत। राजरक्षक और हौदे वाला हाथी मिलते हैं। |  |
| The town is built anew in brick, tile and stone. | नगर ईंट, खपरैल और पत्थर से नया बन गया है। |  |
| Carved granite and sandstone: all buildings stand stronger again. Brings the Rajput Horseman and the Chola Guard. | तराशा हुआ ग्रेनाइट और बलुआ पत्थर: सब इमारतें और भी मज़बूत। राजपूत घुड़सवार और चोल रक्षक मिलते हैं। |  |
| Stonecutters raise the town again in carved granite. | संगतराश नगर को तराशे हुए ग्रेनाइट में फिर से खड़ा कर रहे हैं। |  |
| Red sandstone and white marble: all buildings stand nearly twice as strong as at first. Brings the Matchlock Man, the Armoured Savar and the Bronze Cannon. | लाल बलुआ पत्थर और सफ़ेद संगमरमर: सब इमारतें शुरू के मुक़ाबले लगभग दुगनी मज़बूत। बंदूक़ची, बख़्तरबंद सवार और काँसे की तोप मिलते हैं। |  |
| Domes and kiosks of red sandstone and marble rise over the town. | नगर के ऊपर लाल पत्थर और संगमरमर के गुंबद और छतरियाँ उठ खड़ी हुई हैं। |  |

## Units

| English | Hindi | Note |
|---|---|---|
| Villager | ग्रामीण |  |
| Gathers food, wood, stone and gold. Builds and repairs. | अन्न, लकड़ी, पत्थर और सोना जुटाता है। इमारतें बनाता और सुधारता है। |  |
| Spearman | भालाधारी |  |
| Cheap infantry. Strong against horses, chariots and elephants. | सस्ता पैदल सैनिक। घोड़ों, रथों और हाथियों के सामने मज़बूत। |  |
| Swordsman | तलवारबाज़ |  |
| Iron broadsword. Strong in close combat. | लोहे की चौड़ी तलवार। पास की लड़ाई में मज़बूत। |  |
| Archer | धनुर्धर |  |
| Bamboo bow as tall as the archer. Long range, weak up close. | धनुर्धर जितना ऊँचा बाँस का धनुष। दूर तक मार, पास में कमज़ोर। |  |
| Horseman | घुड़सवार |  |
| Fast raider. Runs down archers. | तेज़ हमलावर। धनुर्धरों को दौड़ाकर मारता है। |  |
| War Chariot | युद्ध रथ |  |
| Two-horse chariot carrying an archer. Fast and ranged. | दो घोड़ों का रथ, जिस पर धनुर्धर सवार है। तेज़, और दूर से वार करता है। |  |
| War Elephant | युद्ध हाथी |  |
| Tramples infantry and batters walls. Slow and costly. | पैदल सेना को कुचलता और दीवारें तोड़ता है। धीमा और महँगा। |  |
| Royal Guard | राजरक्षक |  |
| The empire’s standing army: iron helmet, laced armour, broadsword and a shield nearly as tall as he is. | साम्राज्य की स्थायी सेना: लोहे का टोप, कसा हुआ कवच, चौड़ी तलवार और लगभग उसके क़द जितनी ढाल। |  |
| Elephant Archers | हाथी पर सवार धनुर्धर |  |
| Archers behind a parapet on the elephant’s back. Hard to stop, best kept behind a line of infantry. | हाथी की पीठ पर ओट के पीछे धनुर्धर। इसे रोकना कठिन है। इसे पैदल सेना के पीछे रखना अच्छा है। |  |
| Rajput Horseman | राजपूत घुड़सवार |  |
| Mail coat, straight sword and a horse trained for the charge. Breaks archers and swordsmen, fears spears. | कड़ियों का कवच, सीधी तलवार और धावे के लिए सधा हुआ घोड़ा। धनुर्धरों और तलवारबाज़ों को तोड़ देता है, भालों से डरता है। |  |
| Chola Spearman | चोल भालाधारी |  |
| Foot soldier of the king’s own regiments. The best answer to horses and elephants. | राजा की अपनी टुकड़ियों का पैदल सैनिक। घोड़ों और हाथियों का सबसे अच्छा जवाब। |  |
| Matchlock Man | बंदूक़ची |  |
| Banduqchi with a long matchlock on a forked rest. One heavy shot that no mail stops, then a long time to load. | टेक पर रखी लंबी तोड़ेदार बंदूक़ वाला सैनिक। एक भारी गोली, जिसे कोई कवच नहीं रोकता, फिर भरने में देर। |  |
| Armoured Savar | बख़्तरबंद सवार |  |
| Man and horse in plate and mail, with lance and sabre. Shrugs off arrows and rides down gunners. | कवच में घोड़ा और सवार, भाले और तलवार के साथ। तीरों की परवाह नहीं करता और बंदूक़चियों को रौंद देता है। |  |
| Bronze Cannon | काँसे की तोप |  |
| Field gun drawn by oxen, with a crew of three. Breaks walls and crowds from afar; helpless once the enemy is upon it. | बैलों से खिंची तोप, तीन तोपचियों के साथ। दूर से दीवारें और भीड़ तोड़ती है। शत्रु पास आ जाए तो बेबस। |  |
| Pikeman of the Phalanx | फ़ैलैंक्स का भालाधारी | "phalanx": the Greek close battle line; explain it where it first appears |
| Macedonian infantry with a pike several times a man’s height. Deadly from the front, slow, helpless against arrows. | मकदूनिया का पैदल सैनिक, आदमी से कई गुना लंबे भाले के साथ। सामने से घातक, धीमा, तीरों के आगे बेबस। |  |
| Companion Horseman | साथी घुड़सवार | "Companions": Alexander's own cavalry |
| Alexander’s best riders. Meet them with spears and elephants. | सिकंदर के सबसे अच्छे सवार। भालों और हाथियों से उनका सामना करें। |  |
| King Alexander | राजा सिकंदर |  |
| King of Macedon, on his black horse Bucephalas. | मकदूनिया का राजा, अपने काले घोड़े ब्यूसेफ़ेलस पर। |  |
| King Porus | राजा पोरस | also पुरु in many schoolbooks |
| The king. If he is carried from the field, the battle is lost. His wounds heal slowly when he is out of the fight. | राजा। अगर उन्हें रणभूमि से ले जाना पड़ा, तो युद्ध हाथ से गया। लड़ाई से दूर उनके घाव धीरे-धीरे भरते हैं। |  |
| Son of King Porus | राजा पोरस के पुत्र |  |
| Leads the chariots that watch the upper ford. His name is not recorded. | ऊपर के घाट की रखवाली करने वाले रथों के नायक। उनका नाम कहीं लिखा नहीं मिलता। |  |
| Samrat Ashoka | सम्राट अशोक |  |
| The Samrat, in the eighth year of his reign. If he is carried from the field, the war is lost. Wounds heal slowly away from the fight. | सम्राट, अपने शासन के आठवें वर्ष में। अगर उन्हें रणभूमि से ले जाना पड़ा, तो युद्ध हाथ से गया। लड़ाई से दूर घाव धीरे-धीरे भरते हैं। |  |
| King of Kalinga | कलिंग का राजा |  |
| He defends his own city. No source has kept his name. | वह अपने ही नगर की रक्षा कर रहा है। उसका नाम किसी स्रोत में नहीं बचा। |  |
| Ghurid Horse Archer | ग़ोरी घुड़सवार धनुर्धर |  |
| Shoots from the saddle and rides off before you reach him. Corner him, or answer with your own archers. | घोड़े पर से तीर चलाता है और आपके पहुँचने से पहले निकल जाता है। उसे घेर लें, या अपने धनुर्धरों से जवाब दें। |  |
| Ghurid Lancer | ग़ोरी भाला-सवार |  |
| Armoured horseman from the hills of Ghor. Meet him with spears. | ग़ोर की पहाड़ियों का कवचधारी सवार। भालों से उसका सामना करें। |  |
| Muhammad of Ghor | मुहम्मद ग़ोरी | his own name was मुइज़्ज़ुद्दीन |
| Ruler of the Ghurids at Ghazni. When he is wounded, his army will break. | ग़ज़नी में ग़ोरियों का शासक। उसके घायल होते ही उसकी सेना टूट जाएगी। |  |
| Prithviraj Chauhan | पृथ्वीराज चौहान |  |
| King of the Chauhans, with his bow. If he is carried from the field, the battle is lost. When he rests, his wounds heal slowly. | चौहानों के राजा, हाथ में धनुष लिए। अगर उन्हें रणभूमि से ले जाना पड़ा, तो युद्ध हाथ से गया। आराम करने पर उनके घाव धीरे-धीरे भरते हैं। |  |
| Govind Rai of Delhi | दिल्ली के गोविंद राय |  |
| Leads your van from the back of his elephant. | अपने हाथी की पीठ से आपके अगले दस्ते की अगुवाई करते हैं। |  |
| Maharana Pratap | महाराणा प्रताप |  |
| Maharana of Mewar, lance in hand. If he is carried from the field, all is lost. Wounds heal slowly away from the fight. | मेवाड़ के महाराणा, हाथ में भाला लिए। अगर उन्हें रणभूमि से ले जाना पड़ा, तो सब कुछ गया। लड़ाई से दूर घाव धीरे-धीरे भरते हैं। |  |
| Hakim Khan Sur | हकीम ख़ाँ सूर |  |
| An Afghan of the house of Sur. He leads your first line against the Mughals. | सूर घराने के अफ़ग़ान। मुग़लों के सामने आपकी पहली पंक्ति के नायक। |  |
| Ramshah Tomar | रामशाह तोमर |  |
| Heir to the lost throne of Gwalior, long a guest of Mewar. He leads the right wing, with his three sons. | ग्वालियर की खोई हुई गद्दी के वारिस, लंबे समय से मेवाड़ के मेहमान। अपने तीन बेटों के साथ दाहिने बाज़ू के नायक। |  |
| The Jhala Chief | झाला सरदार |  |
| Leads the left wing. Some books call him Bida, others Man Singh. | बाएँ बाज़ू के नायक। कुछ किताबों में उनका नाम बीदा है, कुछ में मान सिंह। |  |
| Rana Punja | राणा पूंजा |  |
| Chief of Panarwa in the hills. The Bhil bowmen follow him. | पहाड़ों में पानरवा के सरदार। भील धनुर्धर उनके पीछे चलते हैं। |  |
| Prince Amar Singh | कुँवर अमर सिंह |  |
| Eldest son of Maharana Pratap. If he is carried from the field, the battle is lost. | महाराणा प्रताप के सबसे बड़े पुत्र। अगर उन्हें रणभूमि से ले जाना पड़ा, तो युद्ध हाथ से गया। |  |
| Bhamashah | भामाशाह |  |
| Minister of Mewar, a Jain. He gave his fortune for a new army, and he fights in it. | मेवाड़ के मंत्री, जैन। नई सेना के लिए उन्होंने अपना धन दे दिया, और वे ख़ुद भी उसमें लड़ते हैं। |  |
| Man Singh of Amber | आमेर के मान सिंह |  |
| A Rajput prince and Padshah Akbar’s general, 25 years old. He knows how the men of Mewar fight. | राजपूत राजकुमार और पादशाह अकबर के सेनापति, उम्र 25 वर्ष। वे जानते हैं कि मेवाड़ के सैनिक कैसे लड़ते हैं। |  |
| Mujahid Beg | मुजाहिद बेग |  |
| Officer of the post at Mohi. The emperor trusted him with the plain. | मोही की चौकी का अफ़सर। बादशाह ने मैदान उसके भरोसे छोड़ा है। |  |
| Bhil Archer | भील धनुर्धर |  |
| Man of the hills, quick on his feet. He knows every path and every tree. | पहाड़ों का आदमी, पाँव का तेज़। वह हर पगडंडी और हर पेड़ को जानता है। |  |
| Imperial Horseman | शाही घुड़सवार |  |
| Horseman of the emperor’s army, well armed and well paid. | बादशाह की सेना का सवार, अच्छे हथियार, अच्छा वेतन। |  |
| Imperial Horse Archer | शाही घुड़सवार धनुर्धर |  |
| Shoots from the saddle. Ride him down. | घोड़े पर से तीर चलाता है। उसे दौड़ाकर पकड़ें। |  |
| Enemy Grain Cart | शत्रु की अनाज गाड़ी |  |
| Grain for the camp. Beat its guards and ride up to it: the driver runs, the oxen run off, and the sacks are yours. | छावनी के लिए अनाज। पहरेदारों को हराएँ और गाड़ी तक पहुँचें: गाड़ीवान भाग जाता है, बैल भाग जाते हैं, और बोरे आपके। |  |
| Cart Driver | गाड़ीवान |  |
| Unarmed. He is paid to drive, not to die. Let him run. | निहत्था। उसे गाड़ी चलाने का पैसा मिलता है, मरने का नहीं। उसे जाने दें। |  |

## Buildings

| English | Hindi | Note |
|---|---|---|
| Royal Hall | राजभवन |  |
| Heart of the kingdom. Trains villagers and stores all resources. | राज्य का हृदय। ग्रामीण तैयार करता है और सब सामान रखता है। |  |
| House | घर |  |
| Supports 5 more people. | 5 और लोगों के लिए जगह। |  |
| Storehouse | भंडार |  |
| Villagers drop resources here. Build near forests and mines. | ग्रामीण यहाँ सामान जमा करते हैं। जंगल और खदान के पास बनाएँ। |  |
| Rice Field | धान का खेत |  |
| Rice field. One villager harvests it until the soil is spent. | धान का खेत। एक ग्रामीण इसे तब तक काटता है जब तक मिट्टी थक न जाए। |  |
| Barracks | सैनिक छावनी |  |
| Trains the infantry. | पैदल सेना तैयार करती है। |  |
| Archery Yard | तीरंदाज़ी का मैदान |  |
| Trains longbowmen. | धनुर्धर तैयार करता है। |  |
| Stable | अस्तबल |  |
| Trains horsemen and war chariots. | घुड़सवार और युद्ध रथ तैयार करता है। |  |
| Elephant Yard | हाथीशाला |  |
| Siege Yard | यंत्रशाला |  |
| Trains war elephants; later its beasts and drivers also bring up the guns. | युद्ध हाथी तैयार करती है। आगे चलकर यही जानवर और महावत तोपें भी लाते हैं। |  |
| Market | बाज़ार |  |
| Village Market | गाँव का हाट |  |
| Stone Bazaar | पत्थर का बाज़ार |  |
| Royal Bazaar | शाही बाज़ार |  |
| Sell what you have too much of and buy what you lack. | जो बहुत है उसे बेचें, जो कम है उसे ख़रीदें। |  |
| Archer Tower | धनुर्धरों की मीनार | the tower that shoots (type `tower`); it was called Watchtower until 26 December |
| Shoots arrows at enemies in range. | पास आए शत्रुओं पर तीर चलाती है। |  |
| Watchtower | पहरे की मचान | the new one that only sees (type `lookout`); मचान for the bamboo stand of the first age, in later ages पहरे की मीनार also fits |
| Sees far and warns you. It cannot shoot. | दूर तक देखती है और आपको सचेत करती है। यह तीर नहीं चला सकती। |  |
| A watchtower sees enemy soldiers | पहरे की मचान से शत्रु सैनिक दिखे हैं |  |
| Great Capital | महानगर |  |
| No room for more people. Build houses. | और लोगों के लिए जगह नहीं। घर बनाइए। |  |
| The {age} can hold {n} people. The next age holds more. | {age} में {n} लोग रह सकते हैं। अगले युग में और अधिक। |  |
| Built in {time}, {n} workers | {time} में तैयार, {n} कारीगर |  |
| Wall | परकोटा |  |
| Palisade | लकड़ी का बाड़ा |  |
| Granite Wall | ग्रेनाइट का परकोटा |  |
| Red Fort Wall | लाल क़िले की दीवार | a red wall in the style of a fort, not the Red Fort of Delhi; "लाल पत्थर की दीवार" avoids the mix-up |
| Choose where it begins and where it ends, and your villagers build it piece by piece. Elephants and swords can break it. | चुनें कि यह कहाँ से शुरू हो और कहाँ ख़त्म। आपके ग्रामीण इसे टुकड़ा-टुकड़ा बनाते हैं। हाथी और तलवारें इसे तोड़ सकते हैं। |  |
| City Gate | नगर द्वार |  |
| Bamboo Gate | बाँस का द्वार |  |
| Granite Gate | ग्रेनाइट का द्वार |  |
| Red Fort Gate | लाल क़िले का द्वार | see Red Fort Wall |
| Opens for your own people and stays shut for the enemy until it is broken. Can take the place of a stretch of wall. | अपने लोगों के लिए खुलता है। शत्रु के लिए तब तक बंद रहता है जब तक टूट न जाए। दीवार के एक हिस्से की जगह ले सकता है। |  |
| Beacon | संकेत की आग | the fire that warns; also मशाल चौकी |
| Dry wood on a stone platform. Once it burns, everyone within a day’s ride knows. | पत्थर के चबूतरे पर सूखी लकड़ी। जलते ही एक दिन की दूरी तक सबको पता चल जाता है। |  |
| Great Stupa | महास्तूप |  |
| Great Temple | महामंदिर |  |
| Garden Palace | बाग़ महल |  |
| A wonder of its age. Once finished it must stand for eight minutes, and the match is yours. Nobody can harm it, but enemy soldiers holding the ground around it stop the count. | अपने युग का अजूबा। बन जाने के बाद इसे आठ मिनट टिकना है, फिर जीत आपकी। कोई इसे नुक़सान नहीं पहुँचा सकता, पर इसके आसपास खड़े शत्रु सैनिक गिनती रोक देते हैं। |  |
| Sal Tree | साल का पेड़ |  |
| Fruit Grove | फलों का बाग़ |  |
| Stone Quarry | पत्थर की खदान |  |
| Gold Rock | सोने की चट्टान |  |
| Chital Stag | चीतल (नर) |  |
| Chital Hind | चीतल (मादा) |  |
| Sheep | भेड़ |  |
| Ram | मेढ़ा |  |
| Shy: it runs from people. Villagers hunt it with the bow and carry the food home. | शर्मीला: लोगों से भागता है। ग्रामीण धनुष से इसका शिकार करते हैं और मांस घर लाते हैं। |  |
| Follows whoever finds it to his Royal Hall, where villagers can use it for food. | जो इसे ढूँढ़ ले, उसके पीछे राजभवन तक चला आता है। वहाँ ग्रामीण इससे भोजन पाते हैं। |  |

## Command panel and messages (js/ui.js)

| English | Hindi | Note |
|---|---|---|
| Chola | चोल | short name on a button |
| Swords | तलवारें | short name |
| Stores | भंडार | short name |
| Tower | मीनार | short name |
| Guard | रक्षक | short name |
| Savar | सवार | short name |
| Elephants | हाथी | short name |
| Archery | तीरंदाज़ी | short name |
| Bow Eleph. | धनुर्धर हाथी | short name |
| Rajput | राजपूत | short name |
| Prithviraj | पृथ्वीराज | short name |
| Govind Rai | गोविंद राय | short name |
| Age {n} | युग {n} |  |
| {number} {resource} | {संख्या} {सामान} | the number stands before the thing, as in English |
| {name} needs {things} more | {नाम} के लिए {सामान} और चाहिए | the list comes before "और चाहिए"; join two things with "और" |
| {wonder} of {kingdom} | {राज्य} का {अजूबा} | order turns round: the kingdom comes first; का/की follows the building (महास्तूप, महामंदिर, बाग़ महल: का) |
| Stopped at {time}: your / enemy soldiers hold the ground | {समय} पर रुका: ज़मीन पर आपके सैनिक खड़े हैं / ज़मीन पर शत्रु सैनिक खड़े हैं | two forms |
| {realm} wins in {time} / You win in {time} | {समय} में {राज्य} की जीत / {समय} में आपकी जीत | two forms; the realm is Kosala, Kalinga, Chalukya, Amber … |
| Tap where the {name} ends, or drag either end. Then Build here. | जहाँ {नाम} ख़त्म हो वहाँ छुएँ, या कोई सिरा खींचें। फिर “यहाँ बनाएँ” दबाएँ। |  |
| Tap where the {name} begins. | जहाँ {नाम} शुरू हो वहाँ छुएँ। |  |
| Click where the {name} ends. Right-click starts over. | जहाँ {नाम} ख़त्म हो वहाँ क्लिक करें। राइट क्लिक से फिर शुरू करें। |  |
| Click where the {name} begins, or press and drag along the row. Right-click when you are done. | जहाँ {नाम} शुरू हो वहाँ क्लिक करें, या दबाकर क़तार में खींचें। काम पूरा होने पर राइट क्लिक करें। |  |
| Choose where to build the {name} | {नाम} कहाँ बनाना है, चुनें | put the building's name first |
| : tap the map, then Build here. | : नक़्शे पर छुएँ, फिर “यहाँ बनाएँ” दबाएँ। |  |
| : click the map. Right-click cancels. | : नक़्शे पर क्लिक करें। राइट क्लिक से रद्द। |  |
|  R turns it. | R से घुमाएँ। |  |
| Build here | यहाँ बनाएँ | button |
| Build the {name} at the marked spot | चुनी हुई जगह पर {नाम} बनाएँ | one sentence in Hindi for both halves |
|  at the marked spot | (ऊपर की पंक्ति देखें) | second half of the sentence above |
| Turn | घुमाएँ | button |
| Turn the gate the other way (R) | द्वार को दूसरी ओर घुमाएँ (R) |  |
| Done | हो गया | button |
| Cancel | रद्द करें | button |
| Stop placing this building | यह इमारत बनाना छोड़ें |  |
| {name} ({cost} for each piece). {description} | {नाम} ({क़ीमत}, हर टुकड़े के लिए)। {विवरण} | the words after the comma only for walls |
| Villagers: pick a building, or send them to trees, groves and mines. | ग्रामीण: कोई इमारत चुनें, या उन्हें पेड़ों, बाग़ों और खदानों पर भेजें। |  |
| Attack-move | लड़ते हुए बढ़ें | button |
| March to a point and fight everything on the way (Q) | किसी जगह तक बढ़ें और रास्ते में सबसे लड़ें (Q) |  |
| Attack-move: choose where to march. | लड़ते हुए बढ़ें: कहाँ जाना है, चुनें। |  |
| Soldiers: choose where to march, or an enemy to attack. | सैनिक: कहाँ जाना है चुनें, या हमले के लिए शत्रु चुनें। |  |
| Stop | रुकें | button |
| Stop what they are doing (X) | जो कर रहे हैं उसे रोकें (X) |  |
| Dismiss | विदा करें | button |
| Remove the selected units (Delete) | चुने हुए लोगों को हटाएँ (Delete) |  |
| {name} ({cost}). {description} | {नाम} ({क़ीमत})। {विवरण} |  |
| Enter the {age} ({cost}). {description} / First build a Barracks and one more building that trains soldiers. | {युग} में प्रवेश करें ({क़ीमत})। {विवरण} / पहले एक सैनिक छावनी और सैनिक तैयार करने वाली एक और इमारत बनाएँ। | two forms; the ages end in युग, so "ग्राम युग में प्रवेश करें" |
| Point at the map to set where new units gather. | नए लोग कहाँ इकट्ठा हों, नक़्शे पर दिखाएँ। |  |
| Cancel {name} | {नाम} रद्द करें |  |
| Build houses: no room for more people | घर बनाएँ: और लोगों के लिए जगह नहीं है |  |
| Gather point | मिलने की जगह | button |
| Sell / Buy | बेचें / ख़रीदें | two buttons |
| Sell {n} {name} for the panas shown. Each sale makes {name} cheaper for a while. / Buy {n} {name} for the panas shown. Each purchase makes {name} dearer for a while. | बेचने पर: दिखाए गए पणों में {मात्रा} {नाम} बेचें। हर बिक्री से {नाम} कुछ समय के लिए सस्ता हो जाता है। / ख़रीदने पर: दिखाए गए पणों में {मात्रा} {नाम} ख़रीदें। हर ख़रीद से {नाम} कुछ समय के लिए महँगा हो जाता है। | लकड़ी is feminine: सस्ती हो जाती है, महँगी हो जाती है |
| Panas | पण | the old silver coin; same form in singular and plural |
| Sell goods for panas, silver coins, and buy other goods with them. The dealers keep {n} in a hundred. | सामान बेचकर पण, यानी चाँदी के सिक्के, पाएँ और उनसे दूसरा सामान ख़रीदें। व्यापारी सौ में से {n} रखते हैं। |  |
| Demolish | गिरा दें | button |
| Tear down this building (Delete) | इस इमारत को गिरा दें (Delete) |  |
| Building | निर्माण में | heading for villagers who are building |
| at a building site | जो इमारत बना रहे हैं | used in "Select the villagers …" |
| On the way | रास्ते में |  |
| on the move | जो चल रहे हैं | used in "Select the villagers …" |
| Select the villagers {at work} / Select every {name} | {काम} ग्रामीण चुनें / सब {नाम} चुनें | two forms, e.g. "जो चल रहे हैं वे ग्रामीण चुनें" |
| {n} {name}(s) | {n} {नाम} | plural: ग्रामीण, सैनिक, घुड़सवार, हाथी, घर stay the same; रथ too; दीवार becomes दीवारें |
| Go to the Royal Hall / Select the king | राजभवन पर जाएँ / राजा को चुनें | two forms |
| Keep only {name} | सिर्फ़ {नाम} चुने रखें |  |
| {n} selected | {n} चुने हुए |  |
| {n} food / {n} food left | {n} अन्न / {n} अन्न बाक़ी | two forms |
| Spoils slowly | धीरे-धीरे ख़राब होता है | food lying in the open |
| Wild | जंगली |  |
| Yours | आपका | आपकी for sheep and buildings that are feminine |
| Follows {kingdom} | {राज्य} के पीछे चलता है |  |
| Stray | भटका हुआ | animal without owner; भटकी हुई for sheep |
| {n} {resource} left | {n} {सामान} बाक़ी |  |
| {n} / {n} health | {n} / {n} सेहत | for buildings मज़बूती is better |
| Attack | हमला | number |
| Armour | कवच | number |
| Range | मार की दूरी | number |
| Carrying {n} {resource} | {n} {सामान} ढो रहा है |  |
| Under construction: {n}% | बन रहा है: {n}% |  |
| Keep enemies away. It cannot be harmed. | शत्रुओं को दूर रखें। इसे नुक़सान नहीं पहुँचाया जा सकता। |  |
| Opens for your own people | आपके अपने लोगों के लिए खुलता है |  |
| Shut to you until it is broken | जब तक टूटे नहीं, आपके लिए बंद |  |
| {n} food left before reseeding | {n} अन्न बाक़ी, फिर नई बुवाई |  |
| Purse: {n} panas | थैली: {n} पण |  |
| Supports {n} people | {n} लोगों के लिए जगह |  |

## Start screen, pause and end (index.html, js/main.js, js/title.js, js/save.js, js/market.js)

| English | Hindi | Note |
|---|---|---|
| Age of India | एज ऑफ़ इंडिया | name of the game; a Hindi title could be भारत युग, the owner must decide |
| Loading | लोड हो रहा है |  |
| Classic | मुक्त खेल | the free match against the computer |
| Open match | खुला मुक़ाबला |  |
| Build up and conquer | बसाओ और जीतो | short call |
| Ganges plain, 600 BCE | गंगा का मैदान, 600 ईसा पूर्व |  |
| Sixteen kingdoms want this plain. You play | इस मैदान को सोलह राज्य चाहते हैं। आपका राज्य है | the name मगध follows; the 16 are the महाजनपद |
| . Across the river, | । नदी के पार, | the name कोसल follows |
| is arming. | हथियार जुटा रहा है। | follows the name कोसल |
| Easy | आसान |  |
| Medium | मध्यम | the middle level; its key in code is still `standard` |
| Hard | कठिन |  |
| Begin | शुरू करें |  |
| Back | वापस |  |
| Menu | मेनू |  |
| Home | घर | button that goes to the Royal Hall; राजभवन is clearer |
| Main screen | मुख्य पर्दा |  |
| Paused | खेल रुका है |  |
| Resume | खेल जारी रखें |  |
| Save or open | सहेजें या खोलें | button in the pause menu |
| Save here | यहाँ सहेजें |  |
| Open | खोलें |  |
| Delete | मिटाएँ |  |
| Place {n}: empty | स्थान {n}: खाली |  |
| Last game | पिछला खेल | the game that is saved by itself |
| The one before | उससे पहले का | the match before the last one, saved by itself |
| Choose a place, then save or open. | स्थान चुनें, फिर सहेजें या खोलें। |  |
| Choose a saved game, then open it. | सहेजा हुआ खेल चुनें, फिर खोलें। |  |
| Save over it | इसकी जगह सहेजें | the old game is lost |
| Start again | फिर से शुरू करें |  |
| Again | फिर से |  |
| Victory | विजय |  |
| Next chapter | अगला अध्याय |  |
| Look of the land | ज़मीन का रूप |  |
| Controls | नियंत्रण |  |
| Army | सेना | button |
| Idle | ख़ाली | button for villagers without work |
| Select | चुनें |  |
| Tap | छुएँ |  |
| Tap twice | दो बार छुएँ |  |
| Drag, pinch | खींचें, चुटकी से ज़ूम |  |
| Select, then drag | “चुनें” दबाकर खींचें |  |
| Left click | बायाँ क्लिक |  |
| Left button held, drag | बायाँ बटन दबाकर खींचें |  |
| move over the land | नक़्शे पर घूमें |  |
| Right button held, drag | दायाँ बटन दबाकर खींचें |  |
| draw a box: select everyone in it | घेरा खींचें: उसमें आए सब लोग चुने जाएँगे |  |
| Right click | दायाँ क्लिक |  |
| Wheel, W A S D | माउस का पहिया, W A S D |  |
| Q, X, H | Q, X, H | keys stay |
| Ctrl+1 to 9, then 1 to 9 | Ctrl+1 से 9, फिर 1 से 9 |  |
| attack-move, stop, home | लड़ते हुए बढ़ना, रुकना, राजभवन |  |
| look around, zoom | चारों ओर देखना, ज़ूम |  |
| zoom, look around | ज़ूम, चारों ओर देखना |  |
| move, gather, build, attack | चलना, जुटाना, बनाना, हमला |  |
| pick a group | टुकड़ी चुनना |  |
| save and recall a group | टुकड़ी सहेजना और बुलाना |  |
| save and recall a group; twice: go there; with Shift: add | टुकड़ी सहेजना और बुलाना; दो बार: वहाँ जाना; Shift के साथ: जोड़ना |  |
| Click twice, or Ctrl+click | दो बार क्लिक, या Ctrl+क्लिक |  |
| next Barracks, Stable or other place that trains | अगली छावनी, अस्तबल या सिखाने की दूसरी जगह |  |
| Keep only {name}. With Shift: leave them out | सिर्फ़ {नाम} चुने रखें। Shift के साथ: इन्हें छोड़ दें | tooltip |
| Group {n}: {number} | टुकड़ी {n}: {संख्या} |  |
| You have no building that trains yet | अभी सिखाने की कोई इमारत नहीं है |  |
| select all of a kind | एक जैसे सब चुनना |  |
| select; tap the map to send them | चुनना; भेजने के लिए नक़्शे पर छुएँ |  |
| select | चुनना |  |
| Small land | छोटी ज़मीन |  |
| Middling land | मझोली ज़मीन |  |
| Wide land | बड़ी ज़मीन |  |
| Small land: quick games | छोटी ज़मीन: छोटे खेल |  |
| Wide land: long games | बड़ी ज़मीन: लंबे खेल |  |
| Age to start in | किस युग से शुरू करें | for screen readers |
| Chosen game | चुना हुआ खेल | for screen readers |
| Commands | आदेश | for screen readers |
| Controls and look | नियंत्रण और रूप | for screen readers |
| Earlier | पिछले | for screen readers |
| Later | अगले | for screen readers |
| Game map | खेल का नक़्शा | for screen readers |
| Map overview | पूरे नक़्शे की झलक | for screen readers |
| Next look | अगला रूप | for screen readers |
| Previous look | पिछला रूप | for screen readers |
| Selection | चुने हुए | for screen readers |
| Shortcuts | शॉर्टकट | for screen readers |
| Size of the land | ज़मीन का आकार | for screen readers |
| Strength of the enemy | शत्रु की ताक़त | for screen readers |
| What to play | क्या खेलें | for screen readers |
| Your colour | आपका रंग | for screen readers |
| Zoom | ज़ूम | for screen readers |
| Zoom in | पास से देखें |  |
| Zoom out | दूर से देखें |  |
| Zoom in (+ or mouse wheel) | पास से देखें (+ या माउस का पहिया) |  |
| Zoom out (- or mouse wheel) | दूर से देखें (- या माउस का पहिया) |  |
| Drag a box to select several units | कई लोगों को चुनने के लिए घेरा खींचें |  |
| Food: from groves and farms | अन्न: बाग़ों और खेतों से |  |
| Wood: from trees | लकड़ी: पेड़ों से |  |
| Stone: from pale rocks | पत्थर: हल्के रंग की चट्टानों से |  |
| Gold: from rocks with yellow veins | सोना: पीली धारियों वाली चट्टानों से |  |
| People and the room you have for them. Houses make room. | प्रजा और उसके लिए जगह। घर बनाने से जगह बढ़ती है। |  |
| Go to the Royal Hall (H) | राजभवन पर जाएँ (H) |  |
| Next idle villager (.) | अगला ख़ाली ग्रामीण (.) |  |
| Select all soldiers (,) | सब सैनिक चुनें (,) |  |
| Time played | खेल का समय |  |
| Welcome back. The game goes on where you left it. | फिर से स्वागत है। खेल वहीं से चलता है जहाँ आपने छोड़ा था। |  |
| Gather food and wood, build houses, then raise an army. Kosala lies across the river. | अन्न और लकड़ी जुटाएँ, घर बनाएँ, फिर सेना खड़ी करें। कोसल नदी के पार है। |  |
| No idle villagers | कोई ग्रामीण ख़ाली नहीं है |  |
| You have no soldiers yet. Build a Barracks. | अभी आपके पास सैनिक नहीं हैं। सैनिक छावनी बनाएँ। |  |
| A new age begins: {age}. {news} | नया युग शुरू हुआ: {युग}। {समाचार} |  |
| {kingdom} has entered the {age}. | {राज्य} {युग} में पहुँच गया है। | |
| A farm is spent and there is no wood to reseed it | एक खेत थक गया है और नई बुवाई के लिए लकड़ी नहीं है |  |
| Your buildings are under attack | आपकी इमारतों पर हमला हो रहा है |  |
| Your people are under attack | आपके लोगों पर हमला हो रहा है |  |
| Kosala has fallen | कोसल हार गया |  |
| Magadha has fallen | मगध हार गया |  |
| Every Kosalan stronghold is in ruins. Magadha now commands both banks of the river. | कोसल का हर गढ़ खंडहर है। अब नदी के दोनों किनारे मगध के हैं। |  |
| Your last building has been destroyed. Kosala rules the plain, for now. | आपकी आख़िरी इमारत गिर गई। फ़िलहाल मैदान पर कोसल का राज है। |  |
| Time played · Enemies defeated | खेल का समय · हराए गए शत्रु | two labels |
| Units lost · Buildings destroyed | खोए हुए लोग · गिराई गई इमारतें | two labels |
| Your wonder stands | आपका अजूबा खड़ा है |  |
| The wonder of Kosala stands | कोसल का अजूबा खड़ा है |  |
| Eight minutes, and nobody could take the ground around it. Kosala lays down its arms before a work that will outlast you both. | आठ मिनट, और कोई उसके आसपास की ज़मीन नहीं ले सका। कोसल उस रचना के आगे हथियार डालता है जो आप दोनों के बाद भी रहेगी। |  |
| Its count ran out before you could take the ground around it. The plain belongs to Kosala. | आप उसके आसपास की ज़मीन ले पाते, उससे पहले गिनती पूरी हो गई। मैदान कोसल का है। |  |
| Calling the army… | सेना बुलाई जा रही है… |  |
| Not found. Try again | नहीं मिला। फिर कोशिश करें |  |
| Sorry, your saved game does not fit this version of the game any more, so a new match has begun. | माफ़ कीजिए, आपका सहेजा हुआ खेल इस नए संस्करण में नहीं चलता, इसलिए नया मुक़ाबला शुरू हुआ है। |  |
| Continue: {chapter} / Magadha and Kosala, {time} played | जारी रखें: {अध्याय} / मगध और कोसल, {समय} खेला |  |
| Your last game is from an older version | आपका पिछला खेल पुराने संस्करण का है |  |
| The game has changed since you saved it, so that match can no longer be opened. Please begin a new one. | आपके सहेजने के बाद खेल बदल गया है, इसलिए वह मुक़ाबला अब नहीं खुल सकता। कृपया नया शुरू करें। |  |
| Saved | सहेज लिया |  |
| This browser does not let games be saved | इस ब्राउज़र में खेल सहेजे नहीं जा सकते |  |
| Sound: off | ध्वनि: बंद |  |
| Sound: on | ध्वनि: चालू |  |
| Music: off | संगीत: बंद |  |
| Music: on | संगीत: चालू |  |
| The artwork could not be loaded ( | चित्र लोड नहीं हो सके ( | the reason follows |
| ). Reload the page to try again. | )। फिर कोशिश के लिए पन्ना दोबारा खोलें। |  |
| {name}, {time} | {नाम}, {समय} |  |
| Continue | जारी रखें |  |
| Selling needs {n} {resource} | बेचने के लिए {n} {सामान} चाहिए |  |
| You need {n} more panas: sell something first | आपको {n} पण और चाहिए: पहले कुछ बेचें |  |
| made by another version of the game | खेल के दूसरे संस्करण का बना है | part of an error message |
| holds something this version does not know:  | इसमें कुछ ऐसा है जिसे यह संस्करण नहीं जानता: | part of an error message |

## Messages during play (js/game.js, js/input.js)

| English | Hindi | Note |
|---|---|---|
| Cannot build there | वहाँ नहीं बना सकते |  |
| Not enough | काफ़ी नहीं है: | then the resource |
| Not built yet | अभी बना नहीं है |  |
| Queue is full | क़तार भरी है |  |
| Only from the {age} | सिर्फ़ {युग} से | the age stands inside the sentence |
| That age has already come | वह युग आ चुका है |  |
| The new age is already on its way | नया युग आने ही वाला है |  |
| First build a Barracks and one more building that trains soldiers | पहले एक सैनिक छावनी और सैनिक तैयार करने वाली एक और इमारत बनाएँ |  |
| Not in this battle | इस युद्ध में नहीं |  |
| You already have a wonder | आपके पास पहले से एक अजूबा है |  |
| Build a market first | पहले बाज़ार बनाएँ |  |
| Work on the {wonder} has begun. Kosala will hear of it, so keep soldiers near. | {अजूबे} का काम शुरू हो गया है। कोसल तक ख़बर पहुँचेगी, इसलिए सैनिक पास रखें। | names in -आ change: अजूबा, अजूबे; महास्तूप, महामंदिर, बाग़ महल do not change |
| {kingdom} has begun to build a {wonder}. | {राज्य} ने {अजूबा} बनाना शुरू कर दिया है। |  |
| The {wonder} is finished. Guard the ground around it for {n} minutes and the match is yours. | {अजूबा} बन गया है। उसके आसपास की ज़मीन {n} मिनट बचाए रखें, और जीत आपकी। |  |
| {kingdom} has finished its {wonder}. Hold the ground around it within {n} minutes, or {kingdom} wins. | {राज्य} का {अजूबा} बन गया है। {n} मिनट के अंदर उसके आसपास की ज़मीन पर क़ब्ज़ा करें, नहीं तो जीत {राज्य} की। |  |
| Enemy soldiers hold the ground around the {wonder}. The count has stopped: drive them off. | {अजूबे} के आसपास शत्रु सैनिक खड़े हैं। गिनती रुक गई है: उन्हें भगाएँ। |  |
| Your soldiers hold the ground around the {wonder}. The count has stopped. | {अजूबे} के आसपास आपके सैनिक खड़े हैं। गिनती रुक गई है। |  |
| The ground around the {wonder} is free again, and the count goes on. | {अजूबे} के आसपास की ज़मीन फिर ख़ाली है, और गिनती चल रही है। |  |
| {n} more minute(s) for the {wonder}. Hold on. | {अजूबे} के लिए {n} मिनट और। डटे रहें। |  |
| Only {n} minute(s) left before {kingdom} wins with its {wonder}. | सिर्फ़ {n} मिनट बचे हैं, फिर {राज्य} अपने {अजूबे} से जीत जाएगा। |  |
| First choose where the wall begins | पहले चुनें कि दीवार कहाँ से शुरू हो |  |

## List of campaigns (js/campaigns.js, js/chapters.js)

| English | Hindi | Note |
|---|---|---|
| King Porus | राजा पोरस | also पुरु |
| Paurava | पौरव |  |
| The Hydaspes | झेलम का युद्ध | Hydaspes is the Greek name of the Jhelum (Sanskrit वितस्ता) |
| Punjab | पंजाब |  |
| May 326 BCE | मई 326 ईसा पूर्व |  |
| Maurya | मौर्य |  |
| Kalinga | कलिंग |  |
| Odisha | ओडिशा |  |
| about 261 BCE | लगभग 261 ईसा पूर्व |  |
| Chauhan | चौहान |  |
| First Tarain | तराइन का पहला युद्ध |  |
| Haryana | हरियाणा |  |
| Mewar | मेवाड़ |  |
| Haldighati | हल्दीघाटी |  |
| Rajasthan | राजस्थान |  |
| 18 June 1576 | 18 जून 1576 |  |
| The Pass | दर्रा | chapter part |
| Gogunda | गोगुंदा |  |
| summer 1576 | 1576 की गर्मियाँ |  |
| Mohi | मोही |  |
| Dewair | दिवेर | usual spelling दिवेर |
| autumn 1582 | 1582 की शरद ऋतु |  |
| The Hills | पहाड़ | chapter part |
| Campaign {n}, chapter {n} · {place}, {year} | अभियान {n}, अध्याय {n} · {जगह}, {वर्ष} | or only "अध्याय {n}" |
| This battle could not be fetched. Is the connection gone? Choose it again to try once more. | यह युद्ध लाया नहीं जा सका। क्या इंटरनेट बंद है? फिर कोशिश के लिए इसे दोबारा चुनें। |  |
| {a} to {b} of {n} | {n} में से {a} से {b} |  |
| {age}, {w} of {n} won / {n} battles | {युग}, {n} में से {w} जीते / {n} युद्ध | युद्ध is the same in singular and plural |
| All legends | सब गाथाएँ |  |
| Closed | बंद | chapter not open yet |
| . First win chapter {n} | । पहले अध्याय {n} जीतें |  |
| {year}, won | {वर्ष}, जीता हुआ |  |
| One moment… | एक पल… |  |
| Not found. Try again | नहीं मिला। फिर कोशिश करें |  |
| Next chapter | अगला अध्याय |  |
| Point at the map to set where new units gather. | नए लोग कहाँ इकट्ठा हों, नक़्शे पर दिखाएँ। |  |
| Calling the army… | सेना बुलाई जा रही है… |  |

## Ashoka: Kalinga (js/missions/ashoka.js)

| English | Hindi | Note |
|---|---|---|
| The empire of the Mauryas reached from the Hindu Kush to the Bay of Bengal, but the coast of <b>Kalinga</b> had kept its freedom. <b>Samrat Ashoka</b> had come to take it, in the eighth year of his reign. The army camped by the Daya river. Behind the wall on the far bank, a whole people was waiting for him. No writer of the time says where the battle was. This is the land around Dhauli, where the Samrat’s words were later cut into the rock, and the old city whose walls still stand near it. | मौर्यों का साम्राज्य हिंदूकुश से बंगाल की खाड़ी तक फैला था, पर <b>कलिंग</b> के समुद्र तट ने अपनी आज़ादी बचाए रखी थी। <b>सम्राट अशोक</b> अपने शासन के आठवें वर्ष में इसे जीतने आए थे। सेना दया नदी के पास डेरा डाले हुए थी। दूसरे किनारे पर, दीवार के पीछे, एक पूरी प्रजा उनका सामना करने को तैयार खड़ी थी। उस समय के किसी लेखक ने नहीं लिखा कि युद्ध कहाँ हुआ। यह धौली के आसपास की ज़मीन है, जहाँ बाद में सम्राट के शब्द चट्टान पर खोदे गए, और पास का वह पुराना नगर जिसकी दीवारें आज भी खड़ी हैं। | दया is the name of the river |
| Cross the river, break into the city and bring down the Royal Hall. | नदी पार करें, नगर में घुसें और राजभवन गिराएँ। |  |
| Kalinga lies across the river, to the north. Its rampart has two gates in every side. | कलिंग नदी के पार, उत्तर में है। उसके परकोटे में हर ओर दो द्वार हैं। |  |
| The gates are guarded. Go in where the guard is thin, or let elephants and swordsmen break the rampart. | द्वारों पर पहरा है। वहाँ से घुसें जहाँ पहरा कम हो, या हाथियों और तलवारबाज़ों से परकोटा तुड़वाएँ। |  |
| Your men are inside the walls. There are no more lines here, only streets and people. | आपके सैनिक दीवारों के अंदर हैं। यहाँ अब कोई पंक्ति नहीं, सिर्फ़ गलियाँ और लोग। |  |
| The men of Kalinga are coming out against the camp! | कलिंग के सैनिक डेरे पर हमला करने निकल रहे हैं! |  |
| The king of Kalinga is wounded, and his men lead his elephant away through the streets. | कलिंग का राजा घायल है, और उसके सैनिक उसके हाथी को गलियों से दूर ले जा रहे हैं। |  |
| Samrat Ashoka is badly wounded. Pull him out of the fight! | सम्राट अशोक बुरी तरह घायल हैं। उन्हें लड़ाई से बाहर निकालें! | kings of the player take the respectful form (हैं, उन्हें) |
| Bring down the Royal Hall of Kalinga ({n}%) | कलिंग का राजभवन गिराएँ ({n}%) |  |
| Keep Samrat Ashoka alive ({n}%) | सम्राट अशोक को जीवित रखें ({n}%) |  |
| The dead on both sides: {n} | दोनों ओर के मृतक: {n} |  |
| <b>What happened about 261 BCE:</b> Samrat Ashoka conquered Kalinga. In his 13th rock edict he had the cost cut into stone: 150,000 people carried off, 100,000 killed, and many more who died afterwards. Such round figures are disputed. What followed is rarer in a king’s inscription: “Beloved-of-the-Gods”, as he calls himself, “feels deep remorse for having conquered the Kalingas.” After it the empire stopped growing by war, though he kept a large army. The battlefield is presumed, not proven, to lie by the Daya river near Dhauli. | <b>लगभग 261 ईसा पूर्व में क्या हुआ:</b> सम्राट अशोक ने कलिंग को जीत लिया। अपने 13वें शिलालेख में उन्होंने इसकी क़ीमत पत्थर पर खुदवाई: डेढ़ लाख लोग ले जाए गए, एक लाख मारे गए, और बहुत से बाद में मरे। ऐसी गोल संख्याओं पर विवाद है। इसके बाद जो लिखा है वह किसी राजा के लेख में कम ही मिलता है: “देवानांप्रिय”, जैसा वे ख़ुद को कहते हैं, “को कलिंग जीतने का गहरा पछतावा है।” इसके बाद साम्राज्य युद्ध से नहीं बढ़ा, हालाँकि उन्होंने बड़ी सेना रखी। माना जाता है कि रणभूमि धौली के पास दया नदी के किनारे थी, पर यह सिद्ध नहीं है। | the quotation is a new, simple translation of the English, not a published Hindi edition |
| Kalinga has fallen | कलिंग हार गया |  |
| The hall is burning and the streets are quiet. In your fight {n} lie dead. The man who won the real one had his regret carved into rock, where it can still be read. | राजभवन जल रहा है और गलियाँ शांत हैं। आपकी इस लड़ाई में {n} लोग मरे पड़े हैं। जिस राजा ने असली युद्ध जीता, उसने अपना पछतावा चट्टान पर खुदवाया, जहाँ उसे आज भी पढ़ा जा सकता है। |  |
| The camp is lost | डेरा छिन गया |  |
| Kalinga’s soldiers stand among the tents, and the army of the Mauryas goes home. | कलिंग के सैनिक तंबुओं के बीच खड़े हैं, और मौर्य सेना घर लौट रही है। |  |
| Samrat Ashoka is wounded and carried away | सम्राट अशोक घायल हैं, उन्हें रणभूमि से ले जाया गया |  |
| The white umbrella goes down, and with it the war. | सफ़ेद छत्र गिर गया, और उसके साथ युद्ध भी। |  |

## Used in several battles (js/missions/kit.js)

| English | Hindi | Note |
|---|---|---|
| {name} is badly wounded. Out of the fight, quickly! | {नाम} बुरी तरह घायल हैं। जल्दी लड़ाई से बाहर निकालें! |  |

## Porus: the Hydaspes (js/missions/porus.js)

| English | Hindi | Note |
|---|---|---|
| Horsemen on our bank! Alexander has crossed upstream in the storm. The prince and his chariots are nearest. | हमारे किनारे पर घुड़सवार! सिकंदर तूफ़ान में ऊपर की ओर नदी पार कर आया है। राजकुमार और उनके रथ सबसे पास हैं। |  |
| Alexander himself is ashore with his Companions and the long pikes. Draw up the elephants. | सिकंदर ख़ुद अपने साथी घुड़सवारों और लंबे भालों के साथ किनारे पर है। हाथियों को सजाएँ। |  |
| Ambhi of Taxila has sided with Alexander. His archers and spearmen are at the ford before the camp. | तक्षशिला का आंभी सिकंदर से मिल गया है। उसके धनुर्धर और भालाधारी डेरे के सामने घाट पर हैं। |  |
| The phalanx is coming along the bank. Do not meet the pikes head on with elephants alone. | फ़ैलैंक्स किनारे-किनारे आ रहा है। सिर्फ़ हाथियों से लंबे भालों का सीधा सामना न करें। |  |
| Craterus is crossing with everything they held back. This is their last throw. | क्रेटरस बची हुई सारी सेना लेकर नदी पार कर रहा है। यह उनका आख़िरी दाँव है। |  |
| Macedon | मकदूनिया |  |
| Alexander of Macedon had come over the mountains, and most kings on his road had bowed. <b>King Porus</b> of the Pauravas did not. He held the east bank of the Hydaspes, today’s Jhelum, with elephants and chariots. The river was high and a storm was breaking. Alexander’s camp fires burned on the other bank, but a night’s march upstream the river bends round a wooded headland, with an island before it. Nobody knows today exactly where this was: the land here is the one around Jalalpur and Haranpur, which many hold to be the place and others doubt. | मकदूनिया के सिकंदर पहाड़ पार करके आए थे, और उनके रास्ते के ज़्यादातर राजा झुक चुके थे। पौरवों के <b>राजा पोरस</b> नहीं झुके। हाथियों और रथों के साथ वे झेलम नदी का पूर्वी किनारा थामे हुए थे। नदी चढ़ी हुई थी, और तूफ़ान टूट पड़ा था। सिकंदर के डेरे की आग दूसरे किनारे पर जल रही थी, पर नदी के ऊपर की ओर, एक रात के सफ़र पर नदी जंगल से ढकी एक ऊँची नोक के पास मुड़ती है, और उसके सामने एक टापू है। आज कोई ठीक से नहीं जानता कि यह जगह कहाँ थी: यहाँ की ज़मीन जलालपुर और हरनपुर के आसपास की है, जिसे बहुत से लोग वही जगह मानते हैं और दूसरे नहीं मानते। | "Hydaspes, today’s Jhelum" is simply झेलम in Hindi |
| Hold the camp and keep King Porus alive. | डेरे की रक्षा करें और राजा पोरस को जीवित रखें। |  |
| Rain and thunder hide every sound from the river. The king’s son watches the upper ford with the chariots. | बारिश और बादलों की गरज में नदी की हर आवाज़ दब गई है। राजा के पुत्र रथों के साथ ऊपर के घाट पर पहरा दे रहे हैं। |  |
| Alexander is wounded! His Companions close around him and pull him back to the ford. | सिकंदर घायल है! उसके साथी घुड़सवार उसे घेरकर घाट की ओर वापस ले जा रहे हैं। |  |
| Alexander is back across the river. He will come again with the next crossing. | सिकंदर नदी के पार लौट गया है। वह अगली बार पार करने वालों के साथ फिर आएगा। |  |
| Alexander has been carried back across the river. | सिकंदर को नदी के पार वापस ले जाया गया है। |  |
| King Porus is badly wounded. Pull him out of the fight! | राजा पोरस बुरी तरह घायल हैं। उन्हें लड़ाई से बाहर निकालें! |  |
| The prince is wounded and carried from his chariot. | राजकुमार घायल हैं, उन्हें रथ से उठाकर ले जाया गया। |  |
| Keep King Porus alive ({n}%) | राजा पोरस को जीवित रखें ({n}%) |  |
| Hold the Royal Hall | राजभवन की रक्षा करें |  |
| Next crossing in {time} | अगली बार नदी पार होने में {समय} |  |
| Break the last attack: {n} left | आख़िरी हमला तोड़ें: {n} बाक़ी |  |
| <b>What happened in 326 BCE:</b> King Porus lost the battle, but not his kingdom. His son was among the dead, his chariots bogged down in the wet clay. He himself fought on from his elephant until he was wounded in the shoulder. Asked how he wished to be treated, he answered: in a kingly way. Alexander gave him back his realm and added a larger country to it. The Greek writers who tell us this wrote centuries later, and their numbers disagree. | <b>326 ईसा पूर्व में क्या हुआ:</b> राजा पोरस युद्ध हार गए, पर अपना राज्य नहीं। उनका पुत्र मारा गया, और उनके रथ गीली मिट्टी में धँस गए। वे ख़ुद अपने हाथी पर से लड़ते रहे, जब तक कंधे में घाव न लगा। पूछा गया कि उनके साथ कैसा व्यवहार हो, तो उन्होंने कहा: जैसा एक राजा के साथ होता है। सिकंदर ने उनका राज्य लौटा दिया और उसमें एक उससे भी बड़ा इलाक़ा जोड़ दिया। यह बताने वाले यूनानी लेखकों ने सदियों बाद लिखा, और उनकी संख्याएँ आपस में नहीं मिलतीं। |  |
| The bank is held | किनारा बच गया |  |
| Alexander’s last crossing has failed, and he sends to ask for terms, one king to another. | सिकंदर की आख़िरी कोशिश नाकाम रही, और वह संधि की शर्तें पूछने को दूत भेजता है, एक राजा दूसरे राजा को। |  |
| The camp is lost | डेरा छिन गया |  |
| Macedonian pikes stand around the Royal Hall. | राजभवन के चारों ओर मकदूनिया के भाले खड़े हैं। |  |
| King Porus is wounded and carried away | राजा पोरस घायल हैं, उन्हें रणभूमि से ले जाया गया |  |
| The great elephant sinks to its knees, and the line breaks. | विशाल हाथी घुटनों पर बैठ जाता है, और पंक्ति टूट जाती है। |  |

## Maharana Pratap: Haldighati (js/missions/pratap.js)

| English | Hindi | Note |
|---|---|---|
| Mughals | मुग़ल |  |
| {name} is wounded and is led away. | {नाम} घायल हैं और उन्हें बाहर ले जाया जा रहा है। |  |
| their left wing | उनका बायाँ बाज़ू | goes into "You have broken …" |
| their right wing | उनका दाहिना बाज़ू | goes into "You have broken …" |
| Kettle-drums! “The emperor himself is coming!” It is not true, but the broken men turn round, and the rear guard rides up. | नगाड़े! “बादशाह ख़ुद आ रहे हैं!” यह सच नहीं है, पर भागते सैनिक पलट पड़ते हैं, और पिछली टुकड़ी आगे बढ़ आती है। |  |
| Madho Singh brings up the reserve of Amber. Rajput rides against Rajput. | माधो सिंह आमेर की बचाकर रखी टुकड़ी ला रहे हैं। राजपूत के सामने राजपूत। |  |
| Now Man Singh himself comes forward on his elephant, with the whole centre. | अब मान सिंह ख़ुद अपने हाथी पर, पूरी बीच की सेना के साथ, आगे आ रहे हैं। |  |
| <b>Maharana Pratap</b> was the ruler of Mewar. Four times messengers had come from Padshah Akbar, the Mughal emperor, and four times he had refused to stand before the emperor’s throne. Now the emperor’s general Man Singh of Amber waited beyond the pass of Haldighati. He was a Rajput like the Maharana. The Maharana’s first line was led by Hakim Khan Sur, an Afghan who would not serve the Mughals. The Bhil archers waited among the rocks. Man Singh had more men. The Maharana had the first charge. | <b>महाराणा प्रताप</b> मेवाड़ के शासक थे। मुग़ल पादशाह अकबर की ओर से चार बार दूत आए थे, और चारों बार उन्होंने बादशाह के दरबार में खड़े होने से मना कर दिया था। अब बादशाह के सेनापति, आमेर के मान सिंह, हल्दीघाटी के दर्रे के पार खड़े थे। वे भी महाराणा की तरह राजपूत थे। महाराणा की पहली पंक्ति के नायक हकीम ख़ाँ सूर थे, एक अफ़ग़ान, जो मुग़लों की सेवा नहीं करना चाहते थे। भील धनुर्धर चट्टानों में तैयार थे। मान सिंह के पास ज़्यादा सैनिक थे। पहला धावा महाराणा का था। |  |
| Gather, build and train soldiers first. Break their wings, then drive Kunwar Man Singh from the field. Keep Maharana Pratap safe. | पहले अन्न और लकड़ी जुटाएँ, इमारतें बनाएँ और सैनिक तैयार करें। उनके दोनों बाज़ू तोड़ें, फिर कुँवर मान सिंह को मैदान से भगाएँ। महाराणा प्रताप को सुरक्षित रखें। |  |
| Maharana Pratap | महाराणा प्रताप | speaker or short name |
| Man Singh’s army stands in several bodies on the plain. Strike one at a time. The wounded can rest in the pass behind you. | मान सिंह की सेना मैदान में कई टुकड़ियों में खड़ी है। एक बार में एक पर वार करें। घायल आपके पीछे दर्रे में आराम कर सकते हैं। |  |
| The men of Mewar have broken {body}! What is left of it runs. | मेवाड़ के सैनिकों ने {टुकड़ी} को तोड़ दिया! बचे हुए भाग रहे हैं। | second sentence only if some are left |
| Their whole front is running! Gather your men while there is time. | उनका पूरा अगला हिस्सा भाग रहा है! समय रहते अपने सैनिकों को इकट्ठा करें। |  |
| Rana Punja’s last men come down from the rocks to stand with the Maharana. | राणा पूंजा के आख़िरी साथी महाराणा का साथ देने चट्टानों से उतर आए हैं। |  |
| His guard leads Man Singh’s elephant back. He will come again, with fresh men. | मान सिंह के रक्षक उनके हाथी को पीछे ले जा रहे हैं। वे ताज़ा सैनिकों के साथ फिर आएँगे। |  |
| His guard closes round Man Singh’s elephant. Thin out his army first. | रक्षकों ने मान सिंह के हाथी को घेर लिया है। पहले उनकी सेना को कम करें। |  |
| His guard is spent. Now go for Man Singh’s elephant! | उनके रक्षक थक चुके हैं। अब मान सिंह के हाथी पर हमला करें! |  |
| Man Singh turns his elephant. His army is leaving the field! | मान सिंह ने हाथी मोड़ लिया। उनकी सेना मैदान छोड़ रही है! |  |
| The enemy follows the Maharana’s umbrella. Give it to the Jhala chief, and they will hunt him instead of the Maharana. | शत्रु महाराणा के छत्र का पीछा कर रहे हैं। छत्र झाला सरदार को दे दें, तो वे महाराणा की जगह झाला सरदार का पीछा करेंगे। |  |
| The Jhala chief is wounded under the umbrella. Do not waste it: ride for the pass! | झाला सरदार छत्र के नीचे घायल हुए हैं। उनका बलिदान बेकार न जाने दें: दर्रे की ओर निकलें! |  |
| If you cannot win, bring Maharana Pratap back through the pass. Mewar still needs him. | अगर जीत न हो सके, तो महाराणा प्रताप को दर्रे से वापस ले जाएँ। मेवाड़ को अभी उनकी ज़रूरत है। |  |
| Give the Jhala chief the umbrella | झाला सरदार को छत्र दे दें | button |
| The Jhala chief rides off under the umbrella, and the whole army follows him. Now take Maharana Pratap back through the pass. | झाला सरदार छत्र लेकर निकल पड़े, और पूरी सेना उनके पीछे है। अब महाराणा प्रताप को दर्रे से वापस ले जाएँ। |  |
| Man Singh is leaving the field | मान सिंह मैदान छोड़ रहे हैं |  |
| Drive Man Singh from the field | मान सिंह को मैदान से भगाएँ |  |
| Break their front: {n} of 3 bodies | उनकी अगली पंक्ति तोड़ें: 3 में से {n} टुकड़ियाँ |  |
| Or bring Maharana Pratap home through the pass: {n} steps | या महाराणा प्रताप को दर्रे से घर ले जाएँ: {n} क़दम |  |
| Keep Maharana Pratap alive ({n}%) | महाराणा प्रताप को जीवित रखें ({n}%) |  |
| The Jhala chief has the umbrella ({n}%) | छत्र झाला सरदार के पास है ({n}%) |  |
| The Jhala chief is wounded and carried away | झाला सरदार घायल हैं, उन्हें रणभूमि से ले जाया गया |  |
| <b>What happened on 18 June 1576:</b> the first charge shook the Mughal army badly, but the field remained with Man Singh. When his rear guard came up with drums, the rumour ran that Padshah Akbar himself had arrived. Maharana Pratap was wounded, and got away. Mewar tells that a Jhala chief took the signs of the king, drew the enemy upon himself and died in his place. Ramshah Tomar fell there, and, it is said, Hakim Khan Sur too. Badayuni, who fought on the Mughal side, counts about 500 dead; other numbers differ. The victory brought little: Man Singh did not pursue, the Maharana was not caught, and the Padshah kept Man Singh away from court for a time. No writer of the time names the Maharana’s horse. That he was called Chetak and carried his wounded master to safety is told in later poems of Mewar. Some people today claim a victory for the Maharana. Most historians do not accept it. | <b>18 जून 1576 को क्या हुआ:</b> पहले धावे ने मुग़ल सेना को बुरी तरह हिला दिया, पर मैदान मान सिंह के हाथ रहा। जब उनकी पिछली टुकड़ी नगाड़ों के साथ आगे आई, तो अफ़वाह फैली कि पादशाह अकबर ख़ुद आ पहुँचे हैं। महाराणा प्रताप घायल हुए, और बचकर निकल गए। मेवाड़ में कहा जाता है कि एक झाला सरदार ने राजा के चिह्न ले लिए, शत्रु को अपनी ओर खींचा और उनकी जगह प्राण दिए। रामशाह तोमर वहीं मारे गए, और कहते हैं कि हकीम ख़ाँ सूर भी। बदायूँनी, जो मुग़लों की ओर से लड़े थे, लगभग 500 मृतक गिनते हैं; दूसरी संख्याएँ अलग हैं। जीत से ज़्यादा कुछ नहीं मिला: मान सिंह ने पीछा नहीं किया, महाराणा पकड़े नहीं गए, और पादशाह ने मान सिंह को कुछ समय दरबार से दूर रखा। उस समय का कोई लेखक महाराणा के घोड़े का नाम नहीं बताता। उसका नाम चेतक था और वह अपने घायल स्वामी को बचा ले गया, यह मेवाड़ की बाद की कविताओं में कहा गया है। आज कुछ लोग महाराणा की जीत बताते हैं। ज़्यादातर इतिहासकार इसे नहीं मानते। |  |
| Maharana Pratap is wounded and carried away | महाराणा प्रताप घायल हैं, उन्हें रणभूमि से ले जाया गया |  |
| His horse carries him off the yellow earth, but he will not lead an army again. | उनका घोड़ा उन्हें पीली मिट्टी से दूर ले जाता है, पर वे फिर कभी सेना का नेतृत्व नहीं करेंगे। |  |
| Maharana Pratap lives | महाराणा प्रताप जीवित हैं |  |
| Man Singh has the field, but not the Maharana. {n} of your men are dead. The hills hide the others. | मैदान मान सिंह का है, पर महाराणा उन्हें नहीं मिले। {n} सैनिक मारे गए। बाक़ी को पहाड़ों ने छिपा लिया। |  |
| The field is won | मैदान जीत लिया गया |  |
| Man Singh’s army goes back the way it came. {n} of your men and {n} of his lie on the plain of Khamnor. | मान सिंह की सेना उसी रास्ते लौट रही है जिससे आई थी। आपके {n} और उनके {n} सैनिक खमनोर के मैदान में पड़े हैं। |  |

## Maharana Pratap: Gogunda

| English | Hindi | Note |
|---|---|---|
| The field was lost, and strangers sat in the house of Maharana Pratap at Gogunda. They had closed the streets with carts and beams, for fear that he would come by night. Let them wait. There was little grain in the town, and every sack had to come over the hills. The Maharana knew each path, and the Bhils knew each tree. Do not attack the town. Take the roads away from it, and the army will have to leave. | मैदान हाथ से निकल गया था, और गोगुंदा में महाराणा प्रताप के घर में पराए लोग बैठे थे। उन्होंने गाड़ियों और शहतीरों से गलियाँ बंद कर दी थीं, इस डर से कि महाराणा रात में आएँगे। उन पराए लोगों को राह देखने दें। नगर में अनाज कम था, और हर बोरा पहाड़ों से होकर आता था। महाराणा हर पगडंडी जानते थे, और भील हर पेड़। नगर पर हमला न करें। उससे रास्ते छीन लें, तो सेना को जाना ही पड़ेगा। |  |
| Gather, build and train soldiers in the glade first. Take the supply carts on the three roads. Do not go near the town. | पहले पेड़ों के बीच खुली जगह में अन्न और लकड़ी जुटाएँ, इमारतें बनाएँ और सैनिक तैयार करें। तीनों रास्तों पर रसद गाड़ियाँ पकड़ें। नगर के पास न जाएँ। |  |
| The hidden path crosses all three roads to the town. Wait at the crossings and take the carts there. | छिपी पगडंडी नगर के तीनों रास्तों को काटती है। जहाँ वे मिलते हैं वहाँ ठहरें, और गाड़ियाँ वहीं पकड़ें। |  |
| The men in the town are down to half their grain. Deserters say that nobody dares to go out for more. | नगर के सैनिकों के पास आधा अनाज बचा है। भागकर आए लोग कहते हैं कि और लाने के लिए बाहर जाने की किसी की हिम्मत नहीं। |  |
| Dust over the hills: carts are coming on the {name} road. | पहाड़ों पर धूल: {नाम} रास्ते पर गाड़ियाँ आ रही हैं। | the road names stand in the code in small letters; see the end of this list |
| The cart is ours. The oxen are unharmed. The men eat well, and new men join them. | गाड़ी हमारी है। बैलों को कोई चोट नहीं आई। सैनिक पेट भर खाते हैं, और नए लोग उनसे आ मिलते हैं। | second sentence only at the first cart; last part only if men join |
| A cart has reached the town: {n} of {n}. It must not happen again! | एक गाड़ी नगर पहुँच गई: {n} में से {n}। ऐसा दोबारा नहीं होना चाहिए! | second sentence only near the end |
| Too close! The town is full of soldiers and has towers. Stay among the trees. | बहुत पास! नगर सैनिकों से भरा है और उसमें मीनारें हैं। पेड़ों के बीच रहें। |  |
| Their store is empty. The gates open, and the army marches off along the northern road! | उनका भंडार ख़ाली है। द्वार खुलते हैं, और सेना उत्तर के रास्ते से चली जा रही है! |  |
| The army is leaving Gogunda | सेना गोगुंदा छोड़ रही है |  |
| Grain left in the town: {n}% | नगर में बचा अनाज: {n}% |  |
| Carts now on: {names} road | अभी गाड़ियाँ यहाँ हैं: {नाम} रास्ता |  |
| Next cart: {name} road, {time} | अगली गाड़ी: {नाम} रास्ता, {समय} |  |
| Got through: {n} of {n}. Taken: {n} | पहुँच गईं: {n} में से {n}। पकड़ी गईं: {n} | here the whole comes first: "8 में से 2" |
| Keep Maharana Pratap alive ({n}%) | महाराणा प्रताप को जीवित रखें ({n}%) |  |
| <b>What happened in the summer of 1576:</b> Man Singh took Gogunda within a week of the battle at Haldighati. His army was the winner, and yet it sat behind barriers and had too little grain, because the roads were not safe. So we are told by later writers, who quote Badayuni, a man of that army. It soon left, and Maharana Pratap returned; the usual date is July 1576, but it is poorly recorded. In October Padshah Akbar set out for Mewar himself with a much larger army. Gogunda, Udaipur and Kumbhalgarh passed into Mughal hands for a time, and the Maharana went deeper into the hills. From now on he avoided big battles. | <b>1576 की गर्मियों में क्या हुआ:</b> हल्दीघाटी के युद्ध के एक हफ़्ते के अंदर मान सिंह ने गोगुंदा ले लिया। उनकी सेना जीती हुई थी, फिर भी वह रोक के पीछे बैठी रही और उसके पास बहुत कम अनाज था, क्योंकि रास्ते सुरक्षित नहीं थे। यह हमें बाद के लेखक बताते हैं, जो उसी सेना के एक आदमी, बदायूँनी, का हवाला देते हैं। सेना जल्दी ही चली गई, और महाराणा प्रताप लौट आए; आम तौर पर जुलाई 1576 बताया जाता है, पर इसके प्रमाण कम हैं। अक्टूबर में पादशाह अकबर ख़ुद बहुत बड़ी सेना लेकर मेवाड़ की ओर चले। गोगुंदा, उदयपुर और कुंभलगढ़ कुछ समय के लिए मुग़लों के हाथ में चले गए, और महाराणा पहाड़ों में और अंदर चले गए। अब से उन्होंने बड़े युद्धों से बचना शुरू किया। |  |
| Gogunda is free again | गोगुंदा फिर आज़ाद है |  |
| They held every street and had nothing to eat. The Maharana’s men took {n} carts and never touched the wall. | हर गली उनके हाथ में थी, और खाने को कुछ नहीं। महाराणा के सैनिकों ने {n} गाड़ियाँ पकड़ीं और दीवार को छुआ तक नहीं। |  |
| The town is fed | नगर को अनाज मिल गया |  |
| Eight carts have come through. With full stores the army can stay as long as it likes. | आठ गाड़ियाँ पहुँच गई हैं। भरे भंडार के साथ सेना जब तक चाहे रह सकती है। |  |
| His men carry him away through the trees. Without him, nobody holds the roads. | उनके साथी उन्हें पेड़ों के बीच से ले जाते हैं। उनके बिना रास्तों को कोई नहीं थाम सकता। |  |

## Maharana Pratap: Mohi

| English | Hindi | Note |
|---|---|---|
| Padshah Akbar himself had come to look for Maharana Pratap, and he did not find him. He went on, for his empire was large. Now the armies that he had left in Mewar were called away too, one column after another. Three thousand horsemen stayed behind at Mohi to guard the plain, under an officer named Mujahid Beg. If you strike while the columns are near, they will turn round. If you wait too long, Mohi will have walls. Choose the hour well. | पादशाह अकबर ख़ुद महाराणा प्रताप को ढूँढ़ने आए थे, और महाराणा उन्हें नहीं मिले। वे आगे बढ़ गए, क्योंकि उनका साम्राज्य बड़ा था। अब मेवाड़ में छोड़ी हुई सेनाएँ भी एक-एक करके वापस बुलाई जा रही थीं। मैदान की रखवाली के लिए मोही में तीन हज़ार घुड़सवार पीछे रह गए थे, मुजाहिद बेग नाम के अफ़सर के अधीन। अगर सेनाओं के पास रहते वार करेंगे, तो वे पलट आएँगी। अगर बहुत देर करेंगे, तो मोही के चारों ओर दीवार होगी। सही समय सोच-समझकर चुनें। |  |
| Gather, build and train soldiers first. Stay hidden and count the columns. When the last one has gone, strike Mohi. | पहले अन्न और लकड़ी जुटाएँ, इमारतें बनाएँ और सैनिक तैयार करें। छिपे रहें और टुकड़ियाँ गिनें। जब आख़िरी चली जाए, तब मोही पर वार करें। |  |
| Four columns stand on the plain. Stay among the trees until they have gone. Small patrols you may catch, far from the others and quietly. | मैदान में चार टुकड़ियाँ खड़ी हैं। उनके जाने तक पेड़ों के बीच रहें। छोटे गश्ती दल आप पकड़ सकते हैं, दूसरों से दूर और चुपचाप। |  |
| Column {n} of 4 marches off to the east. | 4 में से टुकड़ी {n} पूर्व की ओर कूच कर गई। |  |
| The last column is leaving. Let it get out of hearing. | आख़िरी टुकड़ी जा रही है। उसे इतनी दूर जाने दें कि कुछ सुनाई न दे। |  |
| They are gone. Nobody will hear Mohi now. Strike, before the stockade is closed and a new army comes! | वे चले गए। अब मोही की आवाज़ कोई नहीं सुनेगा। वार करें, इससे पहले कि बाड़ा बंद हो और नई सेना आ जाए! |  |
| A patrol is caught: {n} of {n}. Three of your men ride its horses now, and nobody at Mohi knows of it. | एक गश्ती दल पकड़ा गया: {n} में से {n}। अब आपके तीन सैनिक उसके घोड़ों पर हैं, और मोही में किसी को पता नहीं। |  |
| The stockade of Mohi is closed. You will have to break it now. | मोही का बाड़ा बंद हो गया है। अब उसे तोड़ना पड़ेगा। |  |
| The alarm fire of Mohi is burning, and a column is still near. Get away, before it turns round! | मोही की संकेत की आग जल रही है, और एक टुकड़ी अभी पास है। उसके पलटने से पहले निकल जाएँ! |  |
| The alarm fire is burning, but nobody is left to see it. | संकेत की आग जल रही है, पर उसे देखने वाला कोई नहीं बचा। |  |
| Mujahid Beg is wounded and carried away. Drive the last of them out of the stockade. | मुजाहिद बेग घायल हैं, उन्हें ले जाया गया। बचे हुए सैनिकों को बाड़े से निकालें। |  |
| Defeat Mujahid Beg ({n}%) | मुजाहिद बेग को हराएँ ({n}%) |  |
| Clear the stockade: {n} left | बाड़ा ख़ाली कराएँ: {n} बाक़ी |  |
| Wait. Columns gone: {n} of 4. Next in {time} | ठहरें। गई हुई टुकड़ियाँ: 4 में से {n}। अगली {समय} में |  |
| Wait until the last column is out of sight | आख़िरी टुकड़ी के आँखों से ओझल होने तक ठहरें |  |
| Catch patrols far from the others: {n} of {n} | दूसरों से दूर गश्ती दल पकड़ें: {n} में से {n} |  |
| The column hears the alarm | टुकड़ी को ख़तरे की ख़बर लग गई |  |
| A new army is on the road: {time} | एक नई सेना रास्ते में है: {समय} |  |
| Their stockade | उनका बाड़ा |  |
| Their stockade is closed | उनका बाड़ा बंद हो गया है |  |
| Keep Maharana Pratap alive ({n}%) | महाराणा प्रताप को जीवित रखें ({n}%) |  |
| <b>What happened at Mohi:</b> in October 1576 Padshah Akbar came to Mewar himself, and on his way he left officers with 3,000 horsemen at Mohi. While other armies stood near, nothing happened. When Man Singh and his colleagues had been withdrawn, Maharana Pratap’s men attacked, and Mujahid Beg was killed. One history of Mewar says that the place was taken in September 1577. We found no second account, and nobody tells how many fell. It did not free Mewar: that same autumn the Padshah sent Shahbaz Khan, one of his most stubborn generals. But the pattern was now clear to both sides. The emperor’s army could take any place in Mewar, and could not keep it once it left. | <b>मोही में क्या हुआ:</b> अक्टूबर 1576 में पादशाह अकबर ख़ुद मेवाड़ आए, और रास्ते में मोही में 3,000 घुड़सवारों के साथ अफ़सर छोड़ गए। जब तक दूसरी सेनाएँ पास थीं, कुछ नहीं हुआ। जब मान सिंह और उनके साथी वापस बुला लिए गए, तब महाराणा प्रताप के सैनिकों ने हमला किया, और मुजाहिद बेग मारा गया। मेवाड़ का एक इतिहास कहता है कि यह जगह सितंबर 1577 में ली गई। हमें दूसरा कोई विवरण नहीं मिला, और कोई नहीं बताता कि कितने मरे। इससे मेवाड़ आज़ाद नहीं हुआ: उसी शरद ऋतु में पादशाह ने शाहबाज़ ख़ाँ को भेजा, जो उनके सबसे अड़ियल सेनापतियों में से था। पर अब दोनों ओर बात साफ़ थी। बादशाह की सेना मेवाड़ में कोई भी जगह ले सकती थी, पर जाने के बाद उसे रख नहीं सकती थी। |  |
| Mohi is empty | मोही ख़ाली है |  |
| When they hear of it, the Maharana is back in the hills. The emperor rules only where his army stands. | जब तक उन्हें ख़बर मिलती है, महाराणा पहाड़ों में लौट चुके हैं। बादशाह का राज वहीं है जहाँ उनकी सेना खड़ी है। |  |
| Mohi holds out | मोही डटा रहा |  |
| Too few men are left, or it took too long. A new army is coming. Back to the hills! | बहुत कम साथी बचे हैं, या बहुत समय निकल गया। नई सेना आ रही है। पहाड़ों में लौटें! |  |
| The column has turned round | टुकड़ी पलट आई |  |
| The attack came too early. The plain is full of horsemen, and there is nowhere to hide on it. | हमला बहुत जल्दी हुआ। मैदान घुड़सवारों से भरा है, और छिपने की कोई जगह नहीं। |  |
| His horse brings him out of the fight, but the plain gives no cover, and the attack is over. | उनका घोड़ा उन्हें लड़ाई से निकाल लाता है, पर मैदान में कोई ओट नहीं, और हमला ख़त्म हो गया। |  |

## Maharana Pratap: Dewair

| English | Hindi | Note |
|---|---|---|
| For four years they had hunted Maharana Pratap. Now Padshah Akbar’s eyes were on Bengal and the Punjab, and his posts in Mewar were far from help. Bhamashah had opened his treasure, and there was an army again. At Dewair the road ran through a long valley, with post after post, and at each a beacon, an alarm fire, to call for help. The Maharana’s son, Prince Amar Singh, rode beside him. Go quickly from one to the next. Let nobody light the fires. | चार साल से मुग़ल महाराणा प्रताप का पीछा कर रहे थे। अब पादशाह अकबर की नज़र बंगाल और पंजाब पर थी, और मेवाड़ में उनकी चौकियाँ मदद से दूर थीं। भामाशाह ने अपना ख़ज़ाना खोल दिया था, और फिर से एक सेना थी। दिवेर में रास्ता एक लंबी घाटी से गुज़रता था। वहाँ एक के बाद एक चौकी थी, और हर चौकी पर मदद बुलाने के लिए संकेत की आग। महाराणा के पुत्र कुँवर अमर सिंह उनके साथ थे। जल्दी-जल्दी एक से दूसरी तक बढ़ें। किसी को आग न जलाने दें। |  |
| Gather, build and train soldiers first. Take the four posts. Send riders to each beacon first, so that nobody can light it. | पहले अन्न और लकड़ी जुटाएँ, इमारतें बनाएँ और सैनिक तैयार करें। चारों चौकियाँ जीतें। पहले हर संकेत की आग तक सवार भेजें, ताकि उसे कोई न जला सके। |  |
| Prince Amar Singh | कुँवर अमर सिंह |  |
| The first post is asleep. Its beacon stands beside it: put riders there, and nobody can light it. | पहली चौकी सो रही है। उसकी संकेत की आग पास ही है: वहाँ सवार खड़े कर दें, तो उसे कोई नहीं जला सकेगा। |  |
| Post {n} is awake. A man runs to the beacon! | चौकी {n} जाग गई है। एक आदमी संकेत की आग की ओर दौड़ रहा है! |  |
| The beacon of post {n} is burning! The next post will have twice the men. | चौकी {n} की संकेत की आग जल रही है! अगली चौकी पर दुगने सैनिक होंगे। |  |
| The last beacon is burning, and help is coming down the valley! | आख़िरी संकेत की आग जल रही है, और घाटी से मदद आ रही है! |  |
| A rider breaks away to warn the next post. Catch him! | एक सवार अगली चौकी को ख़बर देने निकल भागा है। उसे पकड़ें! |  |
| They lay down their arms. Let them go home: the others will hear of it, and give up sooner. | वे हथियार डाल रहे हैं। उन्हें घर जाने दें: दूसरे यह सुनेंगे, और जल्दी हार मान लेंगे। |  |
| One man lays / {n} men lay down their arms and may go home. | एक सैनिक हथियार डालता है और घर जा सकता है। / {n} सैनिक हथियार डालते हैं और घर जा सकते हैं। | two forms |
| Post {n} is taken, and no fire was lit. Three riders of the valley join us. On to the next! | चौकी {n} जीत ली गई, और कोई आग नहीं जली। घाटी के तीन सवार हमसे आ मिलते हैं। अब अगली की ओर! | "और कोई आग नहीं जली" only if that is so |
| Bhamashah is here with the company that his treasure has raised. | भामाशाह उस टुकड़ी के साथ आ पहुँचे हैं जो उनके ख़ज़ाने से खड़ी हुई है। |  |
| All four posts are taken, but {n} fires were seen. Horsemen are coming. Hold the last post until evening! | चारों चौकियाँ जीत ली गईं, पर {n} जगह आग दिखाई दी। घुड़सवार आ रहे हैं। शाम तक आख़िरी चौकी थामे रखें! | for one fire: एक आग |
| All four posts are taken, and nobody saw a fire. Few enemies come. Hold the last post until evening! | चारों चौकियाँ जीत ली गईं, और किसी ने आग नहीं देखी। थोड़े ही शत्रु आ रहे हैं। शाम तक आख़िरी चौकी थामे रखें! |  |
| Posts taken: {n} of 4 | जीती हुई चौकियाँ: 4 में से {n} |  |
| Hold the last post until evening: {time} | शाम तक आख़िरी चौकी थामे रखें: {समय} |  |
| Troops from the plain: {n} of 4 have come | मैदान की टुकड़ियाँ: 4 में से {n} आ चुकी हैं |  |
| Catch the rider before he warns the next post | सवार को अगली चौकी तक ख़बर पहुँचाने से पहले पकड़ें |  |
| They are lighting the beacon of post {n} | वे चौकी {n} की संकेत की आग जला रहे हैं |  |
| Post {n}: the beacon burns / warned, twice the men / awake / asleep | चौकी {n}: आग जल रही है / ख़बर मिल चुकी, दुगने सैनिक / जाग रही है / सो रही है | four forms |
| Keep Maharana Pratap ({n}%) and Prince Amar Singh ({n}%) alive | महाराणा प्रताप ({n}%) और कुँवर अमर सिंह ({n}%) को जीवित रखें |  |
| <b>What happened at Dewair:</b> we know little. By the accounts we have, all from Mewar’s side or later, Maharana Pratap’s men stormed the Mughal post at the pass of Dewair in the autumn of 1582, and many other posts were then given up. Some put it a year later. Tradition gives Prince Amar Singh the deed of the day, a spear thrust that went through the Mughal commander. But the same deed is told of a battle at the same place in 1606, and one of the two stories has probably borrowed from the other. Tradition also gives great numbers of dead and prisoners. They cannot be trusted. What is certain is the end: by the time he died in 1597, the Maharana had most of Mewar back, but neither Chittor nor Mandalgarh. | <b>दिवेर में क्या हुआ:</b> हम कम ही जानते हैं। जो विवरण हैं, वे सब मेवाड़ की ओर के या बाद के हैं। उनके अनुसार महाराणा प्रताप के सैनिकों ने 1582 की शरद ऋतु में दिवेर के दर्रे की मुग़ल चौकी पर धावा बोलकर उसे जीत लिया, और उसके बाद कई दूसरी चौकियाँ छोड़ दी गईं। कुछ लोग इसे एक साल बाद का बताते हैं। परंपरा इस दिन का सबसे बड़ा काम कुँवर अमर सिंह का बताती है, भाले का एक वार जो मुग़ल सेनानायक के आर-पार हो गया। पर यही काम उसी जगह 1606 के एक युद्ध के बारे में भी सुनाया जाता है, और शायद एक कहानी ने दूसरी से लिया है। परंपरा मृतकों और बंदियों की बड़ी संख्याएँ भी बताती है। उन पर भरोसा नहीं किया जा सकता। अंत निश्चित है: 1597 में अपनी मृत्यु तक महाराणा मेवाड़ का ज़्यादातर हिस्सा वापस पा चुके थे, पर चित्तौड़ और मांडलगढ़ नहीं। |  |
| The valley is free | घाटी आज़ाद है |  |
| Four posts, and not one fire was lit. The garrisons further on hear of it, and pack. | चार चौकियाँ, और एक भी आग नहीं जली। आगे की चौकियाँ यह सुनकर अपना सामान बाँध रही हैं। |  |
| Four posts have fallen, one after another. The garrisons further on hear of it, and pack. | चारों चौकियाँ एक के बाद एक जीत ली गईं। आगे की चौकियाँ यह सुनकर अपना सामान बाँध रही हैं। |  |
| Prince Amar Singh is wounded and carried away | कुँवर अमर सिंह घायल हैं, उन्हें रणभूमि से ले जाया गया |  |
| His father breaks off the attack to bring him home. The posts of Dewair remain. | उनके पिता उन्हें घर ले जाने के लिए हमला रोक देते हैं। दिवेर की चौकियाँ बनी रहती हैं। |  |
| His son leads him out of the valley. The posts of Dewair remain. | उनके पुत्र उन्हें घाटी से बाहर ले जाते हैं। दिवेर की चौकियाँ बनी रहती हैं। |  |
| Post {n} has been warned and calls in more men. | चौकी {n} को ख़बर मिल गई है और वह और सैनिक बुला रही है। |  |

## Prithviraj: First Tarain (js/missions/prithviraj.js)

| English | Hindi | Note |
|---|---|---|
| Chauhans | चौहान |  |
| Ghurids | ग़ोरी |  |
| Horsemen from the hills of Ghor had taken the fort of Tabarhind. Their ruler, Muhammad of Ghor, had told <b>Prithviraj Chauhan</b> to bow to him, and he refused. The king of the Chauhans had come with elephants and horsemen to meet him on the plain of Tarain. There was no town here to fall back on. Where exactly the field lay is still debated. | ग़ोर की पहाड़ियों के घुड़सवारों ने तबरहिंद का क़िला ले लिया था। उनके शासक मुहम्मद ग़ोरी ने <b>पृथ्वीराज चौहान</b> से झुकने को कहा था, और उन्होंने मना कर दिया। चौहानों के राजा हाथियों और घुड़सवारों के साथ तराइन के मैदान में उनका सामना करने आए थे। यहाँ पीछे लौटने के लिए कोई नगर नहीं था। मैदान ठीक कहाँ था, इस पर आज भी बहस है। | तबरहिंद is usually taken to be today's बठिंडा |
| Gather, build and train soldiers first. Break the Ghurid army and wound its ruler. Keep Prithviraj Chauhan safe. | पहले अन्न और लकड़ी जुटाएँ, इमारतें बनाएँ और सैनिक तैयार करें। ग़ोरी सेना को तोड़ें और उसके शासक को घायल करें। पृथ्वीराज चौहान को सुरक्षित रखें। |  |
| There they are, beyond the dry stream bed. Hold your ground with spears and elephants. When their lancers charge, send your wings round them. | वे रहे, सूखी नदी के पार। भालों और हाथियों के साथ अपनी जगह डटे रहें। जब उनके भाला-सवार धावा बोलें, तो अपने दोनों बाज़ू उनके चारों ओर भेजें। |  |
| A second line of Ghurid horsemen is coming down from the north! | ग़ोरी घुड़सवारों की दूसरी पंक्ति उत्तर से उतर रही है! |  |
| The line went forward too early! The other clans are not here yet, and the enemy comes from both sides. | पंक्ति बहुत जल्दी आगे बढ़ गई! दूसरे सामंत अभी पहुँचे नहीं, और शत्रु दोनों ओर से आ रहे हैं। | clans: here the allied chiefs with their men, सामंत |
| Horns behind you: the last of the clans have reached the field. | पीछे से रणसिंगे: बाक़ी सामंत मैदान में पहुँच गए हैं। |  |
| Their horse archers are coming. They will not wait for our swords. | उनके घुड़सवार धनुर्धर आ रहे हैं। वे हमारी तलवारों के पास आने तक नहीं रुकेंगे। |  |
| Now the lancers of their left wing charge! | अब उनके बाएँ बाज़ू के भाला-सवार धावा बोल रहे हैं! |  |
| And here comes the other wing. | और यह रहा दूसरा बाज़ू। |  |
| Muhammad of Ghor himself rides at Govind Rai. Wound him, and his army will break. | मुहम्मद ग़ोरी ख़ुद गोविंद राय पर चढ़ा आ रहा है। उसे घायल करें, और उसकी सेना टूट जाएगी। |  |
| Muhammad of Ghor himself is charging. Wound him, and his army will break. | मुहम्मद ग़ोरी ख़ुद धावा बोल रहा है। उसे घायल करें, और उसकी सेना टूट जाएगी। |  |
| His guard closes around Muhammad of Ghor. Thin out his army first. | रक्षकों ने मुहम्मद ग़ोरी को घेर लिया है। पहले उसकी सेना को कम करें। |  |
| His guard is beaten. Now go for Muhammad of Ghor! | उसके रक्षक हार चुके हैं। अब मुहम्मद ग़ोरी पर हमला करें! |  |
| Muhammad of Ghor rides back over the stream to gather his men. After him with your riders, before new ones reach him! | मुहम्मद ग़ोरी अपने सैनिकों को इकट्ठा करने धारा के पार लौट रहा है। नए सवार पहुँचने से पहले अपने घुड़सवारों को उसके पीछे भेजें! |  |
| Nobody has disturbed him, and new riders have come. Now they all charge again! | किसी ने उसे नहीं रोका, और नए सवार आ गए हैं। अब वे सब फिर धावा बोल रहे हैं! |  |
| Govind Rai is struck in the face by a lance! His driver turns the elephant away. | गोविंद राय के चेहरे पर भाला लगा! उनका महावत हाथी को मोड़ ले जाता है। |  |
| Muhammad of Ghor is wounded in the arm! A young soldier leads him away. The Ghurids are running! | मुहम्मद ग़ोरी की बाँह में घाव लगा! एक जवान सैनिक उसे दूर ले जा रहा है। ग़ोरी भाग रहे हैं! |  |
| Prithviraj Chauhan is badly wounded. Pull him out of the fight! | पृथ्वीराज चौहान बुरी तरह घायल हैं। उन्हें लड़ाई से बाहर निकालें! |  |
| The Ghurids are fleeing | ग़ोरी भाग रहे हैं |  |
| Wound Muhammad of Ghor ({n}%) | मुहम्मद ग़ोरी को घायल करें ({n}%) |  |
| Keep Prithviraj Chauhan alive ({n}%) | पृथ्वीराज चौहान को जीवित रखें ({n}%) |  |
| Ghurids left on the field: {n} | मैदान में बचे ग़ोरी: {n} |  |
| <b>What happened in 1191:</b> the Ghurid horsemen were driven back on three sides. The chronicler Minhaj writes that their ruler broke two of Govind Rai’s teeth with a lance and was badly wounded in the arm by a javelin in return. A young soldier led his horse away, or he would have been taken. Prithviraj Chauhan did not ride after him. He turned to win back the fort of Tabarhind instead. A year later Muhammad of Ghor came again with a larger army and won on the same field, and the Chauhan kingdom fell. No reliable numbers survive from either battle. | <b>1191 में क्या हुआ:</b> ग़ोरी घुड़सवार तीन ओर से पीछे धकेल दिए गए। इतिहास लिखने वाले मिनहाज के अनुसार उनके शासक ने भाले से गोविंद राय के दो दाँत तोड़ दिए, और बदले में उसकी बाँह में बरछी का गहरा घाव लगा। एक जवान सैनिक उसका घोड़ा दूर ले गया, नहीं तो वह पकड़ा जाता। पृथ्वीराज चौहान उसके पीछे नहीं गए। वे तबरहिंद का क़िला वापस लेने मुड़ गए। एक साल बाद मुहम्मद ग़ोरी बड़ी सेना लेकर फिर आया और उसी मैदान में जीता, और चौहान राज्य गिर गया। दोनों युद्धों की कोई भरोसेमंद संख्या नहीं बची। |  |
| The Ghurids ride for the hills. {n} of your men and {n} of theirs stay behind on the plain. | ग़ोरी पहाड़ों की ओर भाग रहे हैं। आपके {n} और उनके {n} सैनिक मैदान में पीछे रह गए। |  |
| Prithviraj Chauhan is wounded and carried away | पृथ्वीराज चौहान घायल हैं, उन्हें रणभूमि से ले जाया गया |  |
| Without its king the Rajput line comes apart, clan by clan. | राजा के बिना राजपूत पंक्ति टूट जाती है, एक-एक सामंत करके। |  |

## Small words inside other sentences

| English | Hindi | Note |
|---|---|---|
| food | अन्न | small word in "120 food left", "40 more food" |
| wood | लकड़ी | small word |
| stone | पत्थर | small word |
| gold | सोना | small word |
| gathering food | जो अन्न जुटा रहे हैं | used in "Select the villagers …" |
| cutting wood | जो लकड़ी काट रहे हैं | used in "Select the villagers …" |
| breaking stone | जो पत्थर तोड़ रहे हैं | used in "Select the villagers …" |
| digging gold | जो सोना खोद रहे हैं | used in "Select the villagers …" |
| their van | उनका अगला दस्ता | goes into "You have broken …"; after "आपने" write उनके अगले दस्ते को |
| their centre | उनकी बीच की सेना | goes into "You have broken …"; after "आपने" write उनकी बीच की सेना को |
| northern | उत्तर का | road to Gogunda: उत्तर का रास्ता; "पर" makes it उत्तर के रास्ते पर |
| eastern | पूर्व का | road to Gogunda, same rule |
| southern | दक्षिण का | road to Gogunda, same rule |
| enemy / your | शत्रु / आपका |  |

## Corrections, second reading (26 December 2026)

**Applied on 26 December 2026:** all rows of the table below were changed above as proposed (the first one in all four rows that had the words). Three more rows above were changed with their English after the review of the stories: the Maharana’s umbrella (महाराणा के छत्र), “elephants and horsemen” at Tarain (घुड़सवारों), and the English of “A second line of Ghurid horsemen”. No Hindi speaker has read any of it yet.


The 34 rows with new English were read again beside it. 14 need a change; the other 20 are good. No row above was changed. Titles are right in all 34. Claude read them too; a Hindi speaker should still look.

| Row begins | Hindi now | Better | Why |
|---|---|---|---|
| The king. If he falls, the battle is lost. His wounds heal … | तो युद्ध हार गए | तो युद्ध हाथ से गया | nobody “loses” in the old sentence; same words in rows 2 and 3 |
| Maharana of Mewar, lance in hand. If he falls, all is lost. … | तो सब कुछ हार गए | तो सब कुछ गया | the same |
| The Samrat, in the eighth year of his reign. If he falls, … | अपने राज्य के आठवें वर्ष में | अपने शासन के आठवें वर्ष में | reign is शासन; राज्य is the land |
| The empire of the Mauryas reached from the Hindu Kush to … | अपने राज्य के आठवें वर्ष में | अपने शासन के आठवें वर्ष में | the same |
| The empire of the Mauryas reached from the Hindu Kush to … | एक पूरी प्रजा उनकी राह देख रही थी | एक पूरी प्रजा उनका सामना करने को तैयार खड़ी थी | राह देखना is said of a guest, not of an enemy |
| Alexander of Macedon had come over the mountains, and most … | तूफ़ान आने ही वाला था | तूफ़ान टूट पड़ा था | the English says that the storm had begun |
| Alexander of Macedon had come over the mountains, and most … | ऊपर की ओर एक रात की दूरी पर | नदी के ऊपर की ओर, एक रात के सफ़र पर | clearer |
| Maharana Pratap was the ruler of Mewar. Four times … | मुग़ल बादशाह, पादशाह अकबर, की ओर से | मुग़ल पादशाह अकबर की ओर से | बादशाह and पादशाह are one word, said twice |
| The men of Mewar have broken {body}! What is left of it … | ने {टुकड़ी} तोड़ दिया | ने {टुकड़ी} को तोड़ दिया | with को the verb is right for every name |
| The enemy follows the king’s umbrella. Give it to the Jhala … | तो वे महाराणा की जगह उनके पीछे जाएँगे | तो वे महाराणा की जगह झाला सरदार का पीछा करेंगे | “उनके” was not clear |
| The field was lost, and strangers sat in the house of … | मैदान हाथ से गया था | मैदान हाथ से निकल गया था | natural Hindi |
| The field was lost, and strangers sat in the house of … | उन्हें राह देखने दें | उन पराए लोगों को राह देखने दें | “उन्हें” sounded like the Maharana |
| Padshah Akbar himself had come to look for Maharana Pratap, … | घड़ी सोच-समझकर चुनें | सही समय सोच-समझकर चुनें | घड़ी is first of all a clock |
| For four years they had hunted Maharana Pratap. Now Padshah … | चार साल से वे महाराणा प्रताप का पीछा कर रहे थे | चार साल से मुग़ल महाराणा प्रताप का पीछा कर रहे थे | “वे” had nobody to point to |
| All four posts are taken, but {n} fires were seen. Horsemen … | पर {n} आग दिखाई दी | पर {n} जगह आग दिखाई दी | आग is not counted; this also fits for one |
| Their horse archers are coming. They will not wait for our … | वे हमारी तलवारों की राह नहीं देखेंगे | वे हमारी तलवारों के पास आने तक नहीं रुकेंगे | natural Hindi |

In row 1 the same change is needed in the two rows “The Samrat, in the eighth year …” and “King of the Chauhans …”.

**New names in the game:** पहरे की मीनार (Watchtower) still fits, because the new Watchtower only watches. The Archer Tower needs a new row: धनुर्धर मीनार, short मीनार.
