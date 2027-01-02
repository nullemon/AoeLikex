# Where the sounds and the music come from

Written from the list that came with the recordings (December 2026). The older pieces of music (`banners`, `ganga`, `tuskers`, `evening`, `court`, `ages`, `start`, `middle`, `tension`, `battle`, `last`, `victory`, `defeat`) are made by `tools/music/compose.py` alone, the voices by `tools/voice/shout.py`.

## Licences
- **Recordings from Freesound (162):** the list that came with them marks every one as CC0 (given to the public domain: no name asked, may be sold). It was taken from FSD50K, a research collection by the makers of Freesound (https://zenodo.org/records/4060432), which notes the licence of every clip; it also holds clips under CC BY, CC BY-NC and Sampling Plus, so the list matters. How far this could be checked stands under "Check of 25 December 2026".
- **Peafowl:** https://commons.wikimedia.org/wiki/File:Pavo_cristatus_(call).ogg . Its page was opened on 24 December 2026: "I, the copyright holder of this work, release this work into the public domain."
- **161342 and 187767** are cut from films of the government of the United States (161342: the US Army), which are in the public domain; their pages say so and are marked CC0. The uploader once took other sounds out of the same series because somebody claimed they came from a library (note on opengameart.org, "Tiny Naval Battle Sounds Set"); these two are still there.
- **The conch of the attack alarm** is calculated from nothing by `tools/sound/conch.py` (27 December 2026). The version before it rested on "Conch shell.ogg" by David Bolton (CC BY 2.5): copies of the game and films made before that day still hold it and must name him.
- **The stroke of the great drum** at the beginning of a match (`greatdrum_1`) is calculated from nothing by `tools/sound/beginning.py` (1 January 2027).
- **The tunes** were written for this game; no loops, no music generator. Nobody has compared them with existing tunes.

### Check of 25 December 2026
Freesound, Zenodo and Hugging Face cannot be opened from the machine the game is made on. The licences were therefore read from what a web search shows of the Freesound pages. That is not the same as opening the page.

- **CC0 seen on the recording's own page (29):** 59245, 69509, 84359, 155312, 161342, 169127, 177253, 187767, 188182, 244947, 248103, 273911, 316921, 319512, 326851, 340583, 347036, 347647, 362283, 365134, 373929, 389692, 394180, 402465, 408763, 410343, 411743, 414848, 429706.
- **CC0 seen only on other recordings by the same person, or in what the maker says of the whole series (83):** 13837, 55873, 55874, 55885, 55889, 55891, 55892, 55904, 55906, 55907, 70883, 70884, 106130, 109359, 148972, 149092, 159663, 164482, 164485, 219627, 233106, 260121, 260123, 319231, 326782, 326795, 326800, 326838, 326841, 326848, 326850, 336587, 336589, 340579, 340928, 346694, 350417, 360702, 371881, 373261, 373270, 373286, 373288, 373648, 373651, 373653, 373654, 373915, 373916, 373919, 373930, 374039, 378292, 385947, 386100, 386222, 386224, 386226, 387225, 391841, 393004, 394178, 394185, 394754, 395264, 395417, 395617, 398080, 398734, 398746, 398778, 400702, 402464, 406271, 406272, 406273, 406274, 406275, 411844, 418337, 420321, 420322, 422963. All orchestra notes belong here: flute, oboe, horn, trombone and kettle drums are from VSCO 2 Community Edition, which its publisher Versilian Studios gives out as CC0; the violin (55873 to 55907) is by ldk1609, whose other notes are marked CC0, while a page of 2014 about an instrument built from them still names CC BY.
- **Nothing found, neither for nor against (38), and no longer in the game:** 34708, 170015, 172624, 176227, 189540, 189551, 200339, 245674, 249158, 268958, 321143, 353799, 354104, 368805, 370864, 380488, 385913, 390124, 392030, 392236, 394071, 394877, 395222, 398091, 400407, 400409, 412748, 413544, 414064, 418155, 418156, 419928, 419931, 420105, 420482, 422743, 424136, 431603. On 29 December 2026 the 28 sounds that held them (71 files; `cock_1` and `cock_2` could stay, 69 are new) were made anew by `tools/sound/clean/more_sounds.py`: calculated, and from sounds of the game whose recordings stand in the two CC0 lists above. Which cock is which was found by comparing the waves: the cock in the old `village`, for which only 200339 was named, was `cock_3` (likeness 0.83; the other two 0.40 and 0.22, which is chance), take 1 is the one from Bali (371881), so take 2 is 429706. Copies of the game, the opening film, the trailer and the other films made before that day still hold the old sounds. The numbers stay in the list of recordings below as a record.
- **Doubtful (12), and no longer in the game:** 82801, 165532, 177045, 386007, 400113, 400115, 400116, 400997, 401041, 401126, 401198, 428103. Something spoke against the list for each of them (another licence on the profile or on other sounds of the same person). On 28 December 2026 the 16 sounds that held them (`arrowhit`, `arrowshield`, `arrowground`, `ballearth`, `charge`, `coins`, `elephantfall`, `gate_open`, `gate_close`, `hoe`, `horsefall`, `market`, `pick`, `pickiron`, `ram`, `sheep`, 47 files) were made anew by `tools/sound/clean/clean_sounds.py`: calculated, and from sounds of the game whose recordings stand in the two CC0 lists above. Copies of the game and films made before that day still hold the old ones. The numbers stay in the list of recordings below as a record.

A page is https://freesound.org/s/NUMBER/ ; the licence stands below the download button. CC0 cannot be taken back: if a page now shows something else, the entry in FSD50K (`dev_clips_info_FSD50K.json` or `eval_clips_info_FSD50K.json`) decides what held when it was copied; keep a copy of it.

The opening film is mixed from the same files (`tools/blender/opening_cut.py`): if one of them is replaced, mix the film again. It uses none of the 16 sounds made anew on 28 December, but these of 29 December: `cock_1` (unchanged), `creak_1`, `creak_2`, `fire_1`, `rain_hush_1`, `rain_patter_1`, `river_1`, `thunder_near_1`. Until it is mixed again it holds the old ones.

`tools/sound/install.py` and `tools/sound/rain.py` put the old sounds back if they are run with the folder that came with the recordings: afterwards copy the files of `tools/sound/clean/clean_sounds.py` and `more_sounds.py` over them (sounds and lines of `js/takes.js`). The calculated layers of `rain_hush` and `rain_patter` are the very same as in the version the owner chose; only the recordings under them were replaced.

## Music
Tanpura, sarod, rabab, veena, dotara and the hand drums are calculated. Bansuri, sarangi, shehnai, nagaswaram, tutari and conch are single recorded notes of Western instruments (flute, violin, oboe, trombone, horn), bent and shaped; nagara are kettle drums, the clappers wooden hits.

| Piece (`assets/music`) | What it is | Length | Goes round | Recordings |
|---|---|---|---|---|
| `gram_1` | Village age. Bansuri tune in the major five-note scale S R G P D, slow six-beat swing (dadra), tanpura, soft hand drum, two-string dotara answering in the pauses | 90.000 s | yes | flute: 373270, 373286, 373288 |
| `gram_2` | Village age. Bansuri again, another tune in S R m P D, eight-beat swing, tanpura, soft hand drum; the dotara takes one line alone | 90.000 s | yes | flute: 373270, 373286, 373288 |
| `nagar_1` | City age. Veena tune in S R G P N, tanpura, hand drum; the flute answers once in the middle | 90.000 s | yes | flute: 373270, 373286, 373288 |
| `nagar_2` | City age. Veena tune in S R g m D, seven beats, tanpura on S and m; a quiet flute lies behind the second half | 90.000 s | yes | flute: 373270, 373286 |
| `kila_1` | Fort age. Slow shehnai far away in a stone hall, deep veena, tanpura, single soft kettle drum strokes | 90.000 s | yes | kettle drum, oboe: 373648, 373653, 373915, 373916, 373929, 373930 |
| `kila_2` | Fort age. Dark sarangi tune in S R G m P d n, veena bass, slow drum; a shehnai answers once from afar | 90.000 s | yes | kettle drum, oboe, violin: 373654, 373915, 373916, 373929, 373930, 55873, 55885, 55891, 55906, 55907 |
| `shahi_1` | Royal age. Sarod tune in S R G M P D N, evening mood, tanpura, soft tabla | 90.000 s | yes | none, fully calculated |
| `shahi_2` | Royal age. Sarod and sarangi take turns in S R g m P D n, six beats, soft tabla | 90.000 s | yes | violin: 55873, 55885, 55891, 55906, 55907 |
| `battle_1` | Fighting. Shehnai tune in S g m d n, sarangi joins an octave lower, conch at the beginning and in the middle, nagara and dhol, sarod figure below. 160 beats a minute | 60.000 s | yes | French horn, kettle drum, oboe, violin: 373261, 373648, 373651, 373653, 373654, 373915, 373916, 373929, 373930, 55885, 55892, 55907 |
| `battle_2` | Fighting. Shehnai in S R g P D, 168 beats a minute, sarangi an octave below, nagara, dhol, driving sarod figure, conch | 60.000 s | yes | French horn, kettle drum, oboe, violin: 373261, 373648, 373651, 373653, 373915, 373916, 373929, 373930, 55889, 55891, 55906, 55907 |
| `rajput` | Campaign of Maharana Pratap. Sarangi tune in S R g m P D n, proud walking pace, dholak, nagara, wooden clappers; the sarod takes the tune once. 128 beats a minute | 75.000 s | yes | kettle drum, violin, wooden hits: 373915, 373916, 373929, 373930, 406271, 406272, 55873, 55874, 55885, 55891, 55904, 55906, 55907 |
| `maratha` | Campaign of Shivaji. Fast shehnai tune in S R m P n, 160 beats a minute, dholki, nagara, plucked rabab figure, calls of the tutari | 75.000 s | yes | kettle drum, oboe, other, violin: 373648, 373653, 373654, 373915, 373916, 373929, 373930, 374039, 55885, 55889, 55891, 55892, 55907 |
| `south` | Campaigns of the south. Nagaswaram tune in S R G m P D N with strong shakes, mridangam with one short solo, veena bass | 75.000 s | yes | kettle drum, oboe: 373648, 373653, 373654, 373915, 373916, 373929, 373930 |
| `intro` | Opening film. 0 to 8 s flute at dawn; 8 to 16 s veena and drum; 16 to 24 s shehnai, drum rolls; 24 to 32 s sarod; 32 to 40 s drums, conch, shehnai and sarangi together; 40 to 45 s the great ending | 45.000 s | no | French horn, flute, kettle drum, oboe, violin: 373261, 373270, 373648, 373653, 373654, 373915, 373916, 373929, 373930, 55874, 55885, 55892, 55907 |
| `credits` | End titles. Quiet flute, then sarod, then flute again; tanpura, veena, hardly any drum; fades out at the end | 150.000 s | no | flute: 373270 |
| `story_sad` | For the sad true stories. Sarangi alone over tanpura, two deep veena notes | 45.000 s | yes | violin: 55873, 55891, 55906 |
| `story_calm` | For the calm true stories. Flute over tanpura, a few veena notes | 45.000 s | yes | flute: 373270, 373286 |
| `age_nagar` | A new age: the city. Veena run, flute, drums | 5.000 s | no | flute, kettle drum: 373286, 373915, 373916, 373929, 373930 |
| `age_kila` | A new age: the fort. Conch, drums, shehnai and sarangi | 5.000 s | no | French horn, kettle drum, oboe, violin: 373261, 373648, 373915, 373916, 373929, 373930, 55906 |
| `age_shahi` | A new age: the court. Sarod and shehnai, drums | 5.000 s | no | kettle drum, oboe: 373648, 373653, 373654, 373915, 373916, 373929, 373930 |
| `chapter_won` | Chapter won. Shehnai and sarangi rise, drums, conch | 6.000 s | no | French horn, kettle drum, oboe, violin: 373261, 373648, 373654, 373915, 373916, 373929, 373930, 55885, 55906 |
| `chapter_lost` | Chapter lost. Sarangi sinks, two soft drum strokes | 6.000 s | no | kettle drum, violin: 373915, 373916, 373929, 373930, 55891 |

## Effects
Each is put together from the recordings named: cut, slowed or sped up, filtered, layered. "Takes" are the numbers in the list that came with them; in `assets/sound` they are counted from 1 without gaps. `tools/sound/install.py` says which were left out and why, and which three were changed.

| Sound (`assets/sound`) | What it is | Takes used | Recordings |
|---|---|---|---|
| `sword` | two blades clash, steel rings | 1, 2, 3 | 336587, 336589, 340583, 346694, 386100, 386226, 389692, 406274, 408763 (made anew on 29 December 2026; calculated: two blades (bars of steel with their bending and twisting swings), sliding edge) |
| `spear` | spear point and wooden shaft strike | 1, 2, 3 | 319231, 336587, 336589, 346694, 386100, 386222, 386224, 389692, 406271, 406273, 406274 (made anew on 29 December 2026; calculated: steel point, shaft, short rush of air) |
| `sabre` | fast sweep, blade sings after it | 1, 2, 3 | 336587, 336589, 386100, 406274 (made anew on 29 December 2026; calculated: sweep through the air, singing blade) |
| `cut` | blade sweep, then cut into flesh (a melon was cut) | 1, 2, 3 | 106130, 148972, 159663, 319231, 346694, 378292, 411743 (made anew on 29 December 2026; calculated: sweep through the air, small tears) |
| `stab` | thrust into flesh, dull and wet | 1, 2, 3 | 148972, 159663, 346694, 411743 |
| `shield` | heavy blow on a wooden shield with iron rim | 1, 2, 3 | 340583, 346694, 386226, 408763 |
| `shoot` | longbow is let go | 1, 2, 3 | 106130, 319231, 346694, 378292, 386222, 386224, 386226, 389692, 408763 (made anew on 29 December 2026; calculated: string, limbs of the bow, arrow that rushes off) |
| `arrowhit` | arrow strikes a body | 1, 2, 3 | 106130, 148972, 159663, 319231, 346694, 378292, 411743 (made anew on 28 December 2026; calculated: quivering shaft) |
| `arrowshield` | arrow sticks in wood, shaft quivers | 1, 2, 3 | 340583, 346694, 386222, 386224, 386226, 408763 (made anew on 28 December 2026; calculated: board, quivering shaft, splinters) |
| `arrowwall` | arrow strikes stone, shaft breaks and falls | 1, 2, 3 | 319231, 389692, 406271, 406273 |
| `arrowground` | arrow sticks in soil | 1, 2, 3 | 386226, 389692, 408763 (made anew on 28 December 2026; calculated: push into the earth, crumbs of soil, quivering shaft) |
| `matchlock` | musket shot with black powder, open air | 1, 2, 3 | 161342, 187767, 346694, 347647 (made anew on 29 December 2026; calculated: crack, fire and push of the powder, echo of the woods) |
| `cannon` | large cannon, long low roll after it | 1, 2, 3 | 161342, 187767, 346694, 347647 |
| `ballstone` | ball smashes into a stone wall, pieces fall | 1, 2, 3 | 161342, 187767, 319231, 346694, 347647, 365134, 373915, 373919, 386224, 386226, 389692, 406271, 406273, 406275, 408763, 411743 (made anew on 29 December 2026; calculated: thump, stones that jump, dust, grit) |
| `ballearth` | ball strikes earth, soil falls back | 1, 2, 3 | 346694, 365134, 373915, 373919, 386224, 386226, 406271, 406275, 408763, 411743 (made anew on 28 December 2026; calculated: thump, spray of soil, clods that fall back) |
| `ricochet` | ball glances off stone and whines away | 1, 2, 3 | 386100, 389692 |
| `ramrod` | iron rod slides down the barrel and stops | 1, 2, 3 | 336587, 336589, 386100, 406274 |
| `ramming` | charge is rammed in the cannon barrel | 1, 2, 3 | 336587, 336589, 340583, 346694, 365134, 386100, 386226, 406271, 406274, 408763, 411743 (made anew on 29 December 2026; calculated: tube of bronze, thump) |
| `gunfall` | gun carriage breaks: crack, wheel and barrel fall | 1, 2, 3 | 319231, 336587, 336589, 340583, 346694, 365134, 373915, 373919, 386100, 386222, 386224, 386226, 389692, 406271, 406273, 406274, 406275, 408763, 411743 (made anew on 29 December 2026; calculated: splitting wood, thump, dust, splinters) |
| `chop` | axe in wood | 1, 2, 3 | 346694, 386222, 386224 |
| `pick` | pick on stone, grit falls | 1, 2, 3 | 319231, 386226, 389692, 406271, 406273 (made anew on 28 December 2026; calculated: iron of the pick, grit) |
| `pickiron` | pick on iron ore, it rings | 1, 2, 3 | 319231, 386226, 389692, 406271, 406273 (made anew on 28 December 2026; calculated: ringing ore and iron, grit) |
| `hoe` | hoe goes in the soil and pulls it | 1, 2, 3 | 386226, 389692, 408763 (made anew on 28 December 2026; calculated: blade, soil drawn) |
| `hammer` | mallet on a wooden peg | 1, 2, 3 | 346694, 373915, 373919, 386222, 386224, 386226, 406275, 408763 (made anew on 29 December 2026; calculated: peg and beam) |
| `pluck` | berry is pulled off, leaves move | 1, 2, 3 | 106130, 319231, 378292 |
| `built` | two hammer strokes, last beam falls in place, one soft kettle drum stroke | 1, 2, 3 | 346694, 373915, 373919, 386224, 386226, 406275, 408763 |
| `tusk` | elephant drives its tusks into a body | 1, 2, 3 | 346694, 365134, 386226, 406271, 411743 |
| `ram` | elephant strikes a wooden gate | 1, 2, 3 | 319231, 340583, 346694, 365134, 386226, 389692, 406271, 406273, 408763, 411743 (made anew on 28 December 2026; calculated: gate leaf, thump, iron fittings, splinters) |
| `charge` | horses at the gallop | 1, 2, 3 | 346694, 365134, 386226, 400702, 406271, 408763, 411743 (made anew on 28 December 2026; calculated: push into the earth, crumbs, bits and buckles, rush) |
| `horsefall` | horse stumbles and falls, last snort | 1, 2, 3 | 148972, 159663, 346694, 365134, 373915, 373919, 386224, 386226, 400702, 406271, 406275, 408763, 411743 (made anew on 28 December 2026; calculated: thump, soil, buckles, rush) |
| `elephantfall` | elephant falls, ground shakes, low groan | 1, 2, 3 | 177253, 346694, 365134, 373915, 373919, 386224, 386226, 406271, 406275, 408763, 410343, 411743, 59245 (made anew on 28 December 2026; calculated: thump, soil, trembling ground) |
| `collapse` | building falls, stones roll after it | 1, 2, 3 | 59245, 161342, 177253, 187767, 319231, 340583, 346694, 347647, 365134, 373915, 373919, 386222, 386224, 386226, 389692, 406271, 406273, 406275, 408763, 410343, 411743 (made anew on 29 December 2026; calculated: splitting wood, 75 rolling stones, dust, grit) |
| `treefall` | tree cracks, falls through branches and hits the ground | 1, 2, 3 | 59245, 106130, 177253, 319231, 340583, 346694, 365134, 373915, 373919, 378292, 386222, 386224, 386226, 389692, 406271, 406273, 406275, 408763, 410343, 411743 (made anew on 29 December 2026; calculated: tearing fibres, groan of the trunk, rush of the crown, thump, splinters) |
| `creak` | trunk creaks before it falls | 1, 2 | 319231, 346694, 386222, 386224, 389692, 406271, 406273 (made anew on 29 December 2026; calculated: wood that sticks and slips, tearing fibres, low groan) |
| `cow` | cow calls | 1, 2, 3 | 177253 |
| `buffalo` | water buffalo, deeper and rougher (cows, slowed) | 1, 3 | 177253, 365134, 410343, 59245 |
| `goat` | goat bleats | 1, 2, 3 | 188182, 273911 |
| `sheep` | sheep bleats | 1, 2, 3 | 188182, 273911 (made anew on 28 December 2026; calculated: pitch, throat and shake of the voice (WORLD vocoder)) |
| `deer` | alarm call of the chital (calculated) | 1 | none: (made anew on 29 December 2026; calculated: a throat) |
| `peacock` | real Indian peafowl calls | 1, 2, 3 | Pavo cristatus (call).ogg |
| `hen` | hen clucks | 1, 2, 3 | 316921 |
| `cock` | cock crows (take 1 from Bali; take 3 made of take 2, a larger bird) | 1, 2, 3 | 371881, 429706 (take 3 made anew on 29 December 2026 from take 2: pitch, throat and pace changed (WORLD vocoder)) |
| `bark` | dog barks (calculated) | 1 | none: (made anew on 29 December 2026; calculated: a throat) |
| `langur` | langur: hoarse cough and three whoops (calculated) | 1 | none: (made anew on 29 December 2026; calculated: a throat) |
| `parakeet` | real ring-necked parakeets, recorded in London | 1, 2, 3 | 395617 |
| `crow` | crow caws | 1, 2, 3 | 391841 |
| `koel` | real koel, recorded in Vietnam, where it is called tu hú | 1, 2, 3 | 398080, 418337 |
| `bulbul` | bulbul: short whistled phrases (calculated) | 1 | none: (made anew on 29 December 2026; calculated: whistles) |
| `dove` | dove coos (wood pigeon, a little higher) | 1, 2, 3 | 319512 |
| `egret` | egret croaks (crow and goose, slowed) | none: the sound made in code is used | 233106, 391841 |
| `kite` | black kite: thin falling whistle with a trill (calculated) | none: the sound made in code is used | none, calculated |
| `frog` | frog croaks | 1, 2, 3 | 149092 |
| `horse_snort` | horse snorts | 1, 2, 3 | 400702 |
| `horse_neigh` | horse neighs, with the snort of a real horse at the end (calculated, with the breath of a real horse) | 1 | 400702 (made anew on 29 December 2026; calculated: a throat with two voices) |
| `elephant_trumpet` | elephant trumpets (calculated, with cow and horn below it) | 1, 2, 3 | 350417, 365134 |
| `elephant_rumble` | elephant rumbles deep in its throat (calculated, with a lion-like roar and a cow, both slowed) | 1, 2, 3 | 410343, 59245 |
| `click` | small tap of stone on stone | 1, 2, 3 | 386226, 389692 |
| `error` | two dull knocks, going down | 1, 2, 3 | 386226, 408763 |
| `trained` | short signal on war drums | 1, 2, 3 | 340579, 373915, 373916, 373929, 373930 |
| `alarm` | our people are attacked: one long call of a conch that begins low, leaps up an octave and swells (the owner's choice; it must not be changed). Made by `tools/sound/conch.py`; the delivered takes 1, 2, 3 (war drums and horn) are not used | 1 (own) | none: calculated |
| `tutari` | the trumpets of Sixty Men at Panhala: four calls of a long curved brass horn, dry and far away in the night. Made by `tools/sound/tutari.py` | 1, 2, 3, 4 (own) | none: calculated from sums of overtones |
| `coins` | a few coins fall | 1, 2, 3 | 386226, 389692 (made anew on 28 December 2026; calculated: every coin (disc with split tones) and its jumps) |
| `gate_open` | the gate is drawn up on its chain | 1, 2, 3 | 340583, 346694, 365134, 373915, 373919, 386222, 386224, 386226, 406271, 406275, 408763, 411743 (made anew on 28 December 2026; calculated: chain over a beam, jolt, archway) |
| `gate_close` | the gate drops and strikes the ground | 1, 2, 3 | 340583, 346694, 365134, 373915, 373919, 386222, 386224, 386226, 406271, 406275, 408763, 411743 (made anew on 28 December 2026; calculated: chain over a beam, iron bar, thump, archway) |
| `wind` | wind over open land | 2, 3 | 393004, 420321, 420322, 69509 |
| `river` | river close by | 1, 3 | none: (made anew on 29 December 2026; calculated: flow, lapping, 30000 bubbles) |
| `crickets` | crickets in the evening | 1, 2 | none: (made anew on 29 December 2026; calculated: 19 crickets and the shimmer of a meadow) |
| `rain_hush` | far, even rushing of rain, 43 s (calculated) | 1 | none: (made anew on 29 December 2026; calculated: rushing, drops) |
| `rain_patter` | fine drops on leaves and earth, 31 s (calculated) | 1 | none: (made anew on 29 December 2026; calculated: drops on leaves and earth, rushing) |
| `rain_drops` | drops from thatch and into puddles, 37 s | 1 | calculated by `tools/sound/rain.py` |
| `rain_gust` | wind in the rain, 29 s | 1 | calculated by `tools/sound/rain.py` |
| `fire` | fire burns and crackles | 2, 3 | none: (made anew on 29 December 2026; calculated: flames, hissing gas, crackling) |
| `night_forest` | night in the forest: insects, frogs, an owl far off | 2, 3 | 69509, 149092, 393004, 420321, 420322 (made anew on 29 December 2026; calculated: insects, owl) |
| `village` | village at work, far off: mallet, axe, cock, goat, dog, a few voices | 1, 2 | 69509, 177253, 188182, 273911, 316921, 346694, 371881, 373915, 373919, 386222, 386224, 386226, 393004, 406275, 408763, 420321, 420322, 429706 (made anew on 29 December 2026; calculated: echo of the place, the game's own computed voices) |
| `market` | market: many voices, coins, goats, hammering; no word can be made out by design | 1, 2 | 177253, 188182, 273911, 316921, 346694, 386222, 386224, 386226, 389692 (made anew on 28 December 2026; calculated: air, coins, echo of the walls) |
| `thunder` | far, rolling thunder (calculated) | 1, 2 | none: (made anew on 29 December 2026; calculated: a flash kilometres long whose every piece is heard at its own time, echo) |
| `thunder` | far, rolling thunder | 3, 4 | calculated by `tools/sound/rain.py` |
| `thunder_near` | nearer thunder without a crack (calculated) | 1, 2 | none: (made anew on 29 December 2026; calculated: a flash kilometres long whose every piece is heard at its own time, echo) |

## The recordings
| Number | Title | Page |
|---|---|---|
| 13837 | 4.wav | https://freesound.org/s/13837/ |
| 34708 | 44_black_powder.wav | https://freesound.org/s/34708/ |
| 55873 | violin arco non vib A#2.aif | https://freesound.org/s/55873/ |
| 55874 | violin arco non vib A#3.aif | https://freesound.org/s/55874/ |
| 55885 | violin arco non vib C#3.aif | https://freesound.org/s/55885/ |
| 55889 | violin arco non vib C4.aif | https://freesound.org/s/55889/ |
| 55891 | violin arco non vib D#3.aif | https://freesound.org/s/55891/ |
| 55892 | violin arco non vib D#4.aif | https://freesound.org/s/55892/ |
| 55904 | violin arco non vib F4.aif | https://freesound.org/s/55904/ |
| 55906 | violin arco non vib G#2.aif | https://freesound.org/s/55906/ |
| 55907 | violin arco non vib G#3.aif | https://freesound.org/s/55907/ |
| 59245 | z-moo01.wav | https://freesound.org/s/59245/ |
| 69509 | ruin wind.wav | https://freesound.org/s/69509/ |
| 70883 | dropChisel2.wav | https://freesound.org/s/70883/ |
| 70884 | dropChisel3.wav | https://freesound.org/s/70884/ |
| 82801 | snapping ruler vibration.aif | https://freesound.org/s/82801/ |
| 84359 | children distant.wav | https://freesound.org/s/84359/ |
| 106130 | leafpilehit.wav | https://freesound.org/s/106130/ |
| 109359 | wood breaking.aiff | https://freesound.org/s/109359/ |
| 148972 | Squelch_4.wav | https://freesound.org/s/148972/ |
| 149092 | Frogs | https://freesound.org/s/149092/ |
| 155312 | Dog Barking | https://freesound.org/s/155312/ |
| 159663 | Watermelon_Splat3.wav | https://freesound.org/s/159663/ |
| 161342 | Howitzer Artillery Gun Shot Sound Effect 02 | https://freesound.org/s/161342/ |
| 164482 | Cricket 1.wav | https://freesound.org/s/164482/ |
| 164485 | Cricket 2.wav | https://freesound.org/s/164485/ |
| 165532 | SRS_Foley_Horse_Galloping.wav | https://freesound.org/s/165532/ |
| 169127 | cutting_tree.wav | https://freesound.org/s/169127/ |
| 170015 | one bark of a poodle dog | https://freesound.org/s/170015/ |
| 172624 | RippingCloth2.wav | https://freesound.org/s/172624/ |
| 176227 | Clank2.wav | https://freesound.org/s/176227/ |
| 177045 | Log Split | https://freesound.org/s/177045/ |
| 177253 | Cow moos | https://freesound.org/s/177253/ |
| 187767 | Cannon Shot | https://freesound.org/s/187767/ |
| 188182 | Goat Sound 2.wav | https://freesound.org/s/188182/ |
| 189540 | Turdus_merula_25.wav | https://freesound.org/s/189540/ |
| 189551 | Turdus_merula_31.wav | https://freesound.org/s/189551/ |
| 200339 | Rooster crow | https://freesound.org/s/200339/ |
| 219627 | anvil1.wav | https://freesound.org/s/219627/ |
| 233106 | Goose - Gobble 1 - 96kHz.wav | https://freesound.org/s/233106/ |
| 244947 | People  02.wav | https://freesound.org/s/244947/ |
| 245674 | Pebbles On The Beach 01.aif | https://freesound.org/s/245674/ |
| 248103 | Night Ambiance - 44.1k, 16-Bit Depth.aif | https://freesound.org/s/248103/ |
| 249158 | SplittingWood.wav | https://freesound.org/s/249158/ |
| 260121 | Indoor adult murmur, small group.wav | https://freesound.org/s/260121/ |
| 260123 | Indoor adult murmur, large group.wav | https://freesound.org/s/260123/ |
| 268958 | Cicada Insects 8_26_13 8_01 AM.wav | https://freesound.org/s/268958/ |
| 273911 | goat.aif | https://freesound.org/s/273911/ |
| 316921 | Chicken Alarm Call full with Occasional bird sound | https://freesound.org/s/316921/ |
| 319231 | Stick Snap 1.wav | https://freesound.org/s/319231/ |
| 319512 | pigeon.wav | https://freesound.org/s/319512/ |
| 321143 | Concrete and Glass breaking in dumpster | https://freesound.org/s/321143/ |
| 326782 | Sword_Clash (12).wav | https://freesound.org/s/326782/ |
| 326795 | Sword_Clash (46).wav | https://freesound.org/s/326795/ |
| 326800 | Sword_Clash (50).wav | https://freesound.org/s/326800/ |
| 326838 | Sword_Clash (22).wav | https://freesound.org/s/326838/ |
| 326841 | Sword_Clash (2).wav | https://freesound.org/s/326841/ |
| 326848 | Sword_Clash (40).wav | https://freesound.org/s/326848/ |
| 326850 | Sword_Clash (39).wav | https://freesound.org/s/326850/ |
| 326851 | Sword_Clash (38).wav | https://freesound.org/s/326851/ |
| 336587 | knife sharpen - slow 03.wav | https://freesound.org/s/336587/ |
| 336589 | knife sharpen - slow 01.wav | https://freesound.org/s/336589/ |
| 340579 | Scrap_Metal_Rummaging_4.wav | https://freesound.org/s/340579/ |
| 340583 | Steel_Disk_Bang_Multiple.wav | https://freesound.org/s/340583/ |
| 340928 | Generic Crowd Noise | https://freesound.org/s/340928/ |
| 346694 | Body fall_02.wav | https://freesound.org/s/346694/ |
| 347036 | horse's whinny | https://freesound.org/s/347036/ |
| 347647 | musket.wav | https://freesound.org/s/347647/ |
| 350417 | Rhinoceros Trumpet Expressive 1 | https://freesound.org/s/350417/ |
| 353799 | Footsteps_6_Dirt_shoe.wav | https://freesound.org/s/353799/ |
| 354104 | splitting an old tree trunk, close up, one single crack, H6.wav | https://freesound.org/s/354104/ |
| 360702 | Large_crowd_far_away_stereo.wav | https://freesound.org/s/360702/ |
| 362283 | Sheep bleating | https://freesound.org/s/362283/ |
| 365134 | Cow Scream | https://freesound.org/s/365134/ |
| 368805 | Gunshot open area .wav | https://freesound.org/s/368805/ |
| 370864 | Field-recording at night at Brazil Thick vegetation.wav | https://freesound.org/s/370864/ |
| 371881 | 161229-Four-Rooster-Calls-Bali.mp3 | https://freesound.org/s/371881/ |
| 373261 | F Horn - sustain - A3 (MOHorn_sus_A2_v3_1.wav) | https://freesound.org/s/373261/ |
| 373270 | Flute - non-vibrato sustain - A4 (LDFlute_susNV_A3_v1_1.wav) | https://freesound.org/s/373270/ |
| 373286 | Flute - non-vibrato sustain - C5 (LDFlute_susNV_C4_v3_1.wav) | https://freesound.org/s/373286/ |
| 373288 | Flute - non-vibrato sustain - E5 (LDFlute_susNV_E4_v3_1.wav) | https://freesound.org/s/373288/ |
| 373648 | Oboe - sustain - A#4 (Oboe_Sus_A#3_v3_Main.wav) | https://freesound.org/s/373648/ |
| 373651 | Oboe - sustain - D5 (Oboe_Sus_D4_v3_Main.wav) | https://freesound.org/s/373651/ |
| 373653 | Oboe - sustain - E#4 (Oboe_Sus_F3_v3_Main.wav) | https://freesound.org/s/373653/ |
| 373654 | Oboe - sustain - E#5 (Oboe_Sus_F4_v3_Main.wav) | https://freesound.org/s/373654/ |
| 373915 | Timpani - A#2 (Timpani2_Hit_v3_rr1_Sum.wav) | https://freesound.org/s/373915/ |
| 373916 | Timpani - C#3 (Timpani3_Hit_v3_rr1_Sum.wav) | https://freesound.org/s/373916/ |
| 373919 | Timpani - A#2 (Timpani2_Hit_v4_rr1_Sum.wav) | https://freesound.org/s/373919/ |
| 373929 | Timpani - A#2 (Timpani2_Hit_v3_rr2_Sum.wav) | https://freesound.org/s/373929/ |
| 373930 | Timpani - C#3 (Timpani3_Hit_v3_rr2_Sum.wav) | https://freesound.org/s/373930/ |
| 374039 | Tenor Trombone - vibrato sustain - D4 (tenortbn_vib_D3_v1_1.wav) | https://freesound.org/s/374039/ |
| 378292 | destruction of tree branch.wav | https://freesound.org/s/378292/ |
| 380488 | Sword Swipes | https://freesound.org/s/380488/ |
| 385913 | S034_Goat_Bleeting_Mono.wav | https://freesound.org/s/385913/ |
| 385947 | Horse neigh | https://freesound.org/s/385947/ |
| 386007 | Rabbit Thump on Soil | https://freesound.org/s/386007/ |
| 386100 | Anvil - Lokomo A 100 kg - Hammer on back 1 time short | https://freesound.org/s/386100/ |
| 386222 | Wood - Chopping 4 | https://freesound.org/s/386222/ |
| 386224 | Wood - Chopping 1 snappy | https://freesound.org/s/386224/ |
| 386226 | Wood - Steel on Wood 1 | https://freesound.org/s/386226/ |
| 387225 | Rainy Woods Ambience.wav | https://freesound.org/s/387225/ |
| 389692 | Tiny Hammer on Stone.wav | https://freesound.org/s/389692/ |
| 390124 | Door Creak 01 | https://freesound.org/s/390124/ |
| 391841 | crows squawking | https://freesound.org/s/391841/ |
| 392030 | Macaco.wav | https://freesound.org/s/392030/ |
| 392236 | Horse Galopp horse-racing Pferderennen 03 .mp3 | https://freesound.org/s/392236/ |
| 393004 | Viento noche.wav | https://freesound.org/s/393004/ |
| 394071 | thunder1.aif | https://freesound.org/s/394071/ |
| 394178 | Longbow Release 1.wav | https://freesound.org/s/394178/ |
| 394180 | Arrow Loose and Flyby | https://freesound.org/s/394180/ |
| 394185 | Arrow  Loose.wav | https://freesound.org/s/394185/ |
| 394754 | Fireplace.wav | https://freesound.org/s/394754/ |
| 394877 | Single Clean Light Sword Whoosh | https://freesound.org/s/394877/ |
| 395222 | crickets2.wav | https://freesound.org/s/395222/ |
| 395264 | Sword Movement Single 3 | https://freesound.org/s/395264/ |
| 395417 | Small creek.wav | https://freesound.org/s/395417/ |
| 395617 | Parakeets.wav | https://freesound.org/s/395617/ |
| 398080 | TuHú2.wav | https://freesound.org/s/398080/ |
| 398091 | ponies.wav.wav | https://freesound.org/s/398091/ |
| 398734 | owl.wav | https://freesound.org/s/398734/ |
| 398746 | creak - front door 03.wav | https://freesound.org/s/398746/ |
| 398778 | footsteps - gravel 01.wav | https://freesound.org/s/398778/ |
| 400113 | Natural Metal Coin Sound 3.wav | https://freesound.org/s/400113/ |
| 400115 | Natural Metal Coin Sound 1.wav | https://freesound.org/s/400115/ |
| 400116 | Natural Metal Coin Sound 5.wav | https://freesound.org/s/400116/ |
| 400407 | oheň_v_lese_v_noci-flame_in_night_in_woods.wav | https://freesound.org/s/400407/ |
| 400409 | oheň_v_lese_v_noci-flame_in_night_in_woods2.wav | https://freesound.org/s/400409/ |
| 400702 | HORSE BLOWS FARM AMBIANCE.wav | https://freesound.org/s/400702/ |
| 400997 | Deep Thumps.wav | https://freesound.org/s/400997/ |
| 401041 | GateShutThumps.wav | https://freesound.org/s/401041/ |
| 401126 | AlmostThereThumps.wav | https://freesound.org/s/401126/ |
| 401198 | GettingCloserThumps.wav | https://freesound.org/s/401198/ |
| 402464 | Door Open Close Heavy Wooden Medium Creak Seal Theatre | https://freesound.org/s/402464/ |
| 402465 | Door Open Close Heavy Wooden Hard Loud Creak Seal Theatre | https://freesound.org/s/402465/ |
| 406271 | hit - wooden 03.wav | https://freesound.org/s/406271/ |
| 406272 | hit - wooden 02.wav | https://freesound.org/s/406272/ |
| 406273 | hit - wooden 01.wav | https://freesound.org/s/406273/ |
| 406274 | hit - wooden 08.wav | https://freesound.org/s/406274/ |
| 406275 | hit - wooden 07.wav | https://freesound.org/s/406275/ |
| 408763 | Hammer sound4.wav | https://freesound.org/s/408763/ |
| 410343 | Roar.wav | https://freesound.org/s/410343/ |
| 411743 | Knife Stab.wav | https://freesound.org/s/411743/ |
| 411844 | RIVER | https://freesound.org/s/411844/ |
| 412748 | creek.MP3 | https://freesound.org/s/412748/ |
| 413544 | Dog bark.wav | https://freesound.org/s/413544/ |
| 414064 | Distant Thunder isolated.wav | https://freesound.org/s/414064/ |
| 414848 | metal bang.mp3 | https://freesound.org/s/414848/ |
| 418155 | Barking m dog.wav | https://freesound.org/s/418155/ |
| 418156 | 01_Barking b dog.wav | https://freesound.org/s/418156/ |
| 418337 | Tu Hú 1.wav | https://freesound.org/s/418337/ |
| 419928 | Chopping wood.wav | https://freesound.org/s/419928/ |
| 419931 | Walk on a gravel.wav | https://freesound.org/s/419931/ |
| 420105 | 01_hammering_the_nail.wav | https://freesound.org/s/420105/ |
| 420321 | wind27.m4a | https://freesound.org/s/420321/ |
| 420322 | wind26.m4a | https://freesound.org/s/420322/ |
| 420482 | river_01.WAV | https://freesound.org/s/420482/ |
| 422743 | Footsteps_Gravel_1.wav | https://freesound.org/s/422743/ |
| 422963 | SFXFallingLeaves.wav | https://freesound.org/s/422963/ |
| 424136 | BIG THUNDER recorded in stereo with rain fall and lightning | https://freesound.org/s/424136/ |
| 428103 | sheep bleat sound | https://freesound.org/s/428103/ |
| 429706 | Cockcrow - Hahnenschrei - Animal - Tiere | https://freesound.org/s/429706/ |
| 431603 | short Rain | https://freesound.org/s/431603/ |

On 29 December 2026 the owner listened to the calculated animals and chose one take of each: horse 1, langur 1, dog 1, chital 2 (now take 1), bulbul 1. The other takes are no longer in the game.

Since 29 December 2026 none of the 38 recordings that could not be checked is left in `assets/sound`: all 28 sounds that used them were made anew (table above, `tools/sound/clean/more_sounds.py`).

## The second set (31 December 2026)
The files in `assets/sound/new` are made by `tools/sound/forge.py`: calculated (struck wood, steel, stone, skins, plucked strings, powder, soil, grit), with takes of the same name from `assets/sound` laid under them where there is one. So they rest on the same recordings as those rows above and on no others. Nothing was downloaded.
