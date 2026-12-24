# Sound work: list

Everything from the task sheet: Task 1, 22 pieces of music; Task 2, 72 sounds with three takes each (216 files); Task 3, the Hindi texts in `HINDI.md`.

## Please listen first: what could not be checked by ear

I (Claude) cannot hear. Everything was checked by measuring, by looking at spectrograms and with a sound recognition model (CLAP), not by ear. **Every file needs a human ear before it goes in the game.** Look at these first:

- **Calculated animals:** `deer` (chital), `kite`, `elephant_trumpet` and `elephant_rumble`. No free recording was found. The model recognised `elephant_rumble` well and `elephant_trumpet` only weakly.
- **Stand-ins from other animals:** `langur`, `bulbul`, `dove`, `egret`, `buffalo`. The model did not recognise `egret` at all and was unsure about `bulbul`.
- `crow`, `charge`, `creak`, `tusk`, `elephantfall`, `village`, `alarm`, `night_forest` (heard mainly as frogs): the model was unsure about these. It was also unsure about `peacock` and `parakeet`, although both are the real birds.
- From the first delivery: `cut`, `arrowground`, `pluck`, `hoe`, `arrowhit` were recognised weakly; the whine of `ricochet` is calculated; `cannon` is partly a modern gun, slowed down.
- **Music:** judge whether bansuri, sarangi, shehnai, nagaswaram and tutari are convincing. They are recorded Western instruments (see below), not Indian players. `gram_1`, `battle_1` and `rajput` are unchanged since the first delivery.
- The tunes were written for this game and not copied from any song, but nobody has compared them with existing tunes. If one reminds you of a known tune, say so and it will be changed.
- `market` and `village` hold recorded voices of passers-by, far off and mixed over each other. Listen whether a word can still be understood.

## Music

MP3, 44.1 kHz, stereo, 128 kbit/s, about -18 LUFS.

| File | What it is | Length | Loop |
|---|---|---|---|
| `music/gram_1.mp3` | Village age. Bansuri tune in the major five-note scale S R G P D, slow six-beat swing (dadra), tanpura, soft hand drum, two-string dotara answering in the pauses | 90.000 s (3969000 samples) | yes |
| `music/gram_2.mp3` | Village age. Bansuri again, another tune in S R m P D, eight-beat swing, tanpura, soft hand drum; the dotara takes one line alone | 90.000 s (3969000 samples) | yes |
| `music/nagar_1.mp3` | City age. Veena tune in S R G P N, tanpura, hand drum; the flute answers once in the middle | 90.000 s (3969000 samples) | yes |
| `music/nagar_2.mp3` | City age. Veena tune in S R g m D, seven beats, tanpura on S and m; a quiet flute lies behind the second half | 90.000 s (3969000 samples) | yes |
| `music/kila_1.mp3` | Fort age. Slow shehnai far away in a stone hall, deep veena, tanpura, single soft kettle drum strokes | 90.000 s (3969000 samples) | yes |
| `music/kila_2.mp3` | Fort age. Dark sarangi tune in S R G m P d n, veena bass, slow drum; a shehnai answers once from afar | 90.000 s (3969000 samples) | yes |
| `music/shahi_1.mp3` | Royal age. Sarod tune in S R G M P D N, evening mood, tanpura, soft tabla | 90.000 s (3969000 samples) | yes |
| `music/shahi_2.mp3` | Royal age. Sarod and sarangi take turns in S R g m P D n, six beats, soft tabla | 90.000 s (3969000 samples) | yes |
| `music/battle_1.mp3` | Fighting. Shehnai tune in S g m d n, sarangi joins an octave lower, conch at the beginning and in the middle, nagara and dhol, sarod figure below. 160 beats a minute | 60.000 s (2646000 samples) | yes |
| `music/battle_2.mp3` | Fighting. Shehnai in S R g P D, 168 beats a minute, sarangi an octave below, nagara, dhol, driving sarod figure, conch | 60.000 s (2646000 samples) | yes |
| `music/rajput.mp3` | Campaign of Maharana Pratap. Sarangi tune in S R g m P D n, proud walking pace, dholak, nagara, wooden clappers; the sarod takes the tune once. 128 beats a minute | 75.000 s (3307500 samples) | yes |
| `music/maratha.mp3` | Campaign of Shivaji. Fast shehnai tune in S R m P n, 160 beats a minute, dholki, nagara, plucked rabab figure, calls of the tutari | 75.000 s (3307500 samples) | yes |
| `music/south.mp3` | Campaigns of the south. Nagaswaram tune in S R G m P D N with strong shakes, mridangam with one short solo, veena bass | 75.000 s (3307500 samples) | yes |
| `music/intro.mp3` | Opening film. 0 to 8 s flute at dawn; 8 to 16 s veena and drum; 16 to 24 s shehnai, drum rolls; 24 to 32 s sarod; 32 to 40 s drums, conch, shehnai and sarangi together; 40 to 45 s the great ending | 45.000 s (1984500 samples) | no |
| `music/credits.mp3` | End titles. Quiet flute, then sarod, then flute again; tanpura, veena, hardly any drum; fades out at the end | 150.000 s (6615000 samples) | no |
| `music/story_sad.mp3` | For the sad true stories. Sarangi alone over tanpura, two deep veena notes | 45.000 s (1984500 samples) | yes |
| `music/story_calm.mp3` | For the calm true stories. Flute over tanpura, a few veena notes | 45.000 s (1984500 samples) | yes |
| `music/age_nagar.mp3` | A new age: the city. Veena run, flute, drums | 5.000 s (220500 samples) | no |
| `music/age_kila.mp3` | A new age: the fort. Conch, drums, shehnai and sarangi | 5.000 s (220500 samples) | no |
| `music/age_shahi.mp3` | A new age: the court. Sarod and shehnai, drums | 5.000 s (220500 samples) | no |
| `music/chapter_won.mp3` | Chapter won. Shehnai and sarangi rise, drums, conch | 6.000 s (264600 samples) | no |
| `music/chapter_lost.mp3` | Chapter lost. Sarangi sinks, two soft drum strokes | 6.000 s (264600 samples) | no |

**How it was made.** Tunes written by hand as sargam and played by a program written for this work. No existing tune, no loops, no artificial intelligence music generator.

- Bansuri, sarangi, shehnai, nagaswaram, tutari and conch: single recorded notes of Western instruments (flute, violin, oboe, trumpet or horn), bent without steps, so that slides and ornaments are possible; breath, bow scrape and sympathetic strings added by calculation.
- Nagara: recorded kettle drum strokes, shortened and tuned to Sa. Clappers in `rajput`: recorded wooden hits.
- Tanpura, sarod, rabab, veena, dotara, dhol, dholak, dholki, mridangam and tabla: fully calculated (models of a string and of a drum skin).

**For the programmer.** Decode with `decodeAudioData` and play with `loop = true`; tested in Chromium, where the length is exact to the sample. An `<audio loop>` element can leave a short gap. The loops carry a mark that tells the player what to cut at both ends, so do not encode them again. Safari and Firefox were not tested. The same holds for the background loops.

| File | Recordings used (numbers: see Sources) |
|---|---|
| `gram_1` | flute: 373270, 373286, 373288 |
| `gram_2` | flute: 373270, 373286, 373288 |
| `nagar_1` | flute: 373270, 373286, 373288 |
| `nagar_2` | flute: 373270, 373286 |
| `kila_1` | kettle drum, oboe: 373648, 373653, 373915, 373916, 373929, 373930 |
| `kila_2` | kettle drum, oboe, violin: 373654, 373915, 373916, 373929, 373930, 55873, 55885, 55891, 55906, 55907 |
| `shahi_1` | none, fully calculated |
| `shahi_2` | violin: 55873, 55885, 55891, 55906, 55907 |
| `battle_1` | French horn, kettle drum, oboe, violin: 373261, 373648, 373651, 373653, 373654, 373915, 373916, 373929, 373930, 55885, 55892, 55907 |
| `battle_2` | French horn, kettle drum, oboe, violin: 373261, 373648, 373651, 373653, 373915, 373916, 373929, 373930, 55889, 55891, 55906, 55907 |
| `rajput` | kettle drum, violin, wooden hits: 373915, 373916, 373929, 373930, 406271, 406272, 55873, 55874, 55885, 55891, 55904, 55906, 55907 |
| `maratha` | kettle drum, oboe, other, violin: 373648, 373653, 373654, 373915, 373916, 373929, 373930, 374039, 55885, 55889, 55891, 55892, 55907 |
| `south` | kettle drum, oboe: 373648, 373653, 373654, 373915, 373916, 373929, 373930 |
| `intro` | French horn, flute, kettle drum, oboe, violin: 373261, 373270, 373648, 373653, 373654, 373915, 373916, 373929, 373930, 55874, 55885, 55892, 55907 |
| `credits` | flute: 373270 |
| `story_sad` | violin: 55873, 55891, 55906 |
| `story_calm` | flute: 373270, 373286 |
| `age_nagar` | flute, kettle drum: 373286, 373915, 373916, 373929, 373930 |
| `age_kila` | French horn, kettle drum, oboe, violin: 373261, 373648, 373915, 373916, 373929, 373930, 55906 |
| `age_shahi` | kettle drum, oboe: 373648, 373653, 373654, 373915, 373916, 373929, 373930 |
| `chapter_won` | French horn, kettle drum, oboe, violin: 373261, 373648, 373654, 373915, 373916, 373929, 373930, 55885, 55906 |
| `chapter_lost` | kettle drum, violin: 373915, 373916, 373929, 373930, 55891 |

## Effects

MP3, 44.1 kHz, mono, no silence at the start. Each is under 40 KB, except the 20 second background loops (about 160 KB). All sounds of one group have the same loudness, so quiet ones (`pluck`, `arrowground`) must be turned down in the game, and `alarm` perhaps up. `thunder` stands alone and is about as loud as the background group allows without vanishing.

**How they were made.** Each sound is put together from public domain recordings: cut, slowed or sped up, filtered, layered, with a little open-air echo. What is calculated is named in the table. The three takes use other recordings, other strikes or other speeds.

### Weapons

| Files | What it is | Length of takes 1, 2, 3 | Recordings used |
|---|---|---|---|
| `effects/sword_1.mp3`, `sword_2`, `sword_3` | two blades clash, steel rings | 0.70, 0.73, 0.66 s | 176227, 326782, 326838, 326848, 326851, 386226 |
| `effects/spear_1.mp3`, `spear_2`, `spear_3` | spear point and wooden shaft strike | 0.30, 0.36, 0.37 s | 326800, 326841, 326851, 386226, 394877, 406271, 406272, 406273 |
| `effects/sabre_1.mp3`, `sabre_2`, `sabre_3` | fast sweep, blade sings after it | 0.50, 0.47, 0.60 s | 326795, 326838, 326850, 380488, 394877 |
| `effects/cut_1.mp3`, `cut_2`, `cut_3` | blade sweep, then cut into flesh (a melon was cut) | 0.38, 0.40, 0.38 s | 172624, 346694, 380488, 395264, 411743 |
| `effects/stab_1.mp3`, `stab_2`, `stab_3` | thrust into flesh, dull and wet | 0.35, 0.37, 0.31 s | 148972, 159663, 346694, 411743 |
| `effects/shield_1.mp3`, `shield_2`, `shield_3` | heavy blow on a wooden shield with iron rim | 0.39, 0.43, 0.37 s | 340583, 346694, 386226, 408763 |
| `effects/shoot_1.mp3`, `shoot_2`, `shoot_3` | longbow is let go | 0.39, 0.48, 0.59 s | 394178, 394180, 394185, 394877 |
| `effects/arrowhit_1.mp3`, `arrowhit_2`, `arrowhit_3` | arrow strikes a body | 0.20, 0.20, 0.18 s | 346694, 406274, 411743, 82801 |
| `effects/arrowshield_1.mp3`, `arrowshield_2`, `arrowshield_3` | arrow sticks in wood, shaft quivers | 0.24, 0.25, 0.22 s | 177045, 249158, 386224, 406275, 82801 |
| `effects/arrowwall_1.mp3`, `arrowwall_2`, `arrowwall_3` | arrow strikes stone, shaft breaks and falls | 0.45, 0.56, 0.42 s | 319231, 389692, 406271, 406273 |
| `effects/arrowground_1.mp3`, `arrowground_2`, `arrowground_3` | arrow sticks in soil | 0.29, 0.33, 0.28 s | 353799, 386007, 406274, 82801 |

### Gunpowder

| Files | What it is | Length of takes 1, 2, 3 | Recordings used |
|---|---|---|---|
| `effects/matchlock_1.mp3`, `matchlock_2`, `matchlock_3` | musket shot with black powder, open air | 1.66, 1.79, 1.47 s | 34708, 347647, 368805 |
| `effects/cannon_1.mp3`, `cannon_2`, `cannon_3` | large cannon, long low roll after it | 2.90, 2.90, 2.90 s | 161342, 187767, 346694, 347647 |
| `effects/ballstone_1.mp3`, `ballstone_2`, `ballstone_3` | ball smashes into a stone wall, pieces fall | 1.70, 1.70, 1.56 s | 321143, 346694, 386226, 389692, 398778 |
| `effects/ballearth_1.mp3`, `ballearth_2`, `ballearth_3` | ball strikes earth, soil falls back | 1.14, 1.30, 1.02 s | 346694, 353799, 386007, 398778, 422743 |
| `effects/ricochet_1.mp3`, `ricochet_2`, `ricochet_3` | ball glances off stone and whines away | 0.99, 1.06, 0.87 s | 386100, 389692 |
| `effects/ramrod_1.mp3`, `ramrod_2`, `ramrod_3` | iron rod slides down the barrel and stops | 1.03, 1.08, 1.13 s | 336587, 336589, 386100, 406274 |
| `effects/ramming_1.mp3`, `ramming_2`, `ramming_3` | charge is rammed in the cannon barrel | 0.56, 0.61, 0.50 s | 346694, 353799, 386100, 386226 |
| `effects/gunfall_1.mp3`, `gunfall_2`, `gunfall_3` | gun carriage breaks: crack, wheel and barrel fall | 1.31, 1.32, 1.39 s | 109359, 340579, 346694, 354104, 386226, 406274, 408763, 414848, 419928 |

### Work

| Files | What it is | Length of takes 1, 2, 3 | Recordings used |
|---|---|---|---|
| `effects/chop_1.mp3`, `chop_2`, `chop_3` | axe in wood | 0.49, 0.46, 0.50 s | 346694, 386222, 386224 |
| `effects/pick_1.mp3`, `pick_2`, `pick_3` | pick on stone, grit falls | 0.54, 0.63, 0.48 s | 386007, 389692, 398778, 70883, 70884 |
| `effects/pickiron_1.mp3`, `pickiron_2`, `pickiron_3` | pick on iron ore, it rings | 0.46, 0.50, 0.42 s | 219627, 386007, 389692, 398778 |
| `effects/hoe_1.mp3`, `hoe_2`, `hoe_3` | hoe goes in the soil and pulls it | 0.56, 0.63, 0.56 s | 386007, 386100, 419931 |
| `effects/hammer_1.mp3`, `hammer_2`, `hammer_3` | mallet on a wooden peg | 0.28, 0.31, 0.29 s | 346694, 386226, 406275, 420105 |
| `effects/pluck_1.mp3`, `pluck_2`, `pluck_3` | berry is pulled off, leaves move | 0.37, 0.40, 0.36 s | 106130, 319231, 378292 |
| `effects/built_1.mp3`, `built_2`, `built_3` | two hammer strokes, last beam falls in place, one soft kettle drum stroke | 1.82, 1.79, 1.84 s | 346694, 373915, 373919, 386224, 386226, 406275, 408763 |

### Heavy

| Files | What it is | Length of takes 1, 2, 3 | Recordings used |
|---|---|---|---|
| `effects/tusk_1.mp3`, `tusk_2`, `tusk_3` | elephant drives its tusks into a body | 0.49, 0.54, 0.45 s | 346694, 365134, 386226, 406271, 411743 |
| `effects/ram_1.mp3`, `ram_2`, `ram_3` | elephant strikes a wooden gate | 0.68, 0.73, 0.64 s | 109359, 354104, 386226, 400997, 402465 |
| `effects/charge_1.mp3`, `charge_2`, `charge_3` | horses at the gallop | 2.31, 2.35, 2.30 s | 165532, 386226, 392236 |
| `effects/horsefall_1.mp3`, `horsefall_2`, `horsefall_3` | horse stumbles and falls, last snort | 1.19, 1.13, 1.25 s | 165532, 340579, 346694, 386226, 400702, 422963 |
| `effects/elephantfall_1.mp3`, `elephantfall_2`, `elephantfall_3` | elephant falls, ground shakes, low groan | 2.06, 2.28, 1.88 s | 169127, 245674, 346694, 386226, 401126, 410343 |
| `effects/collapse_1.mp3`, `collapse_2`, `collapse_3` | building falls, stones roll after it | 2.60, 2.60, 2.60 s | 169127, 321143, 354104, 386226, 389692, 414848 |
| `effects/treefall_1.mp3`, `treefall_2`, `treefall_3` | tree cracks, falls through branches and hits the ground | 3.20, 3.20, 3.20 s | 169127, 354104, 386226, 419928, 422963 |
| `effects/creak_1.mp3`, `creak_2`, `creak_3` | trunk creaks before it falls | 2.55, 2.17, 2.46 s | 13837, 354104, 390124, 402464 |

### Animals

| Files | What it is | Length of takes 1, 2, 3 | Recordings used |
|---|---|---|---|
| `effects/cow_1.mp3`, `cow_2`, `cow_3` | cow calls | 1.49, 1.70, 1.54 s | 177253 |
| `effects/buffalo_1.mp3`, `buffalo_2`, `buffalo_3` | water buffalo, deeper and rougher (cows, slowed) | 1.91, 2.15, 2.26 s | 177253, 365134, 410343, 59245 |
| `effects/goat_1.mp3`, `goat_2`, `goat_3` | goat bleats | 1.11, 0.80, 0.92 s | 188182, 273911 |
| `effects/sheep_1.mp3`, `sheep_2`, `sheep_3` | sheep bleats | 1.16, 1.22, 1.06 s | 362283, 428103 |
| `effects/deer_1.mp3`, `deer_2`, `deer_3` | alarm call of the chital (calculated, with a trace of a dog bark) | 0.40, 0.37, 1.03 s | 170015 |
| `effects/peacock_1.mp3`, `peacock_2`, `peacock_3` | real Indian peafowl calls | 0.92, 0.88, 0.85 s | peafowl |
| `effects/hen_1.mp3`, `hen_2`, `hen_3` | hen clucks | 0.96, 0.85, 0.74 s | 316921 |
| `effects/cock_1.mp3`, `cock_2`, `cock_3` | cock crows (take 1 from Bali) | 1.64, 2.31, 1.96 s | 200339, 371881, 429706 |
| `effects/bark_1.mp3`, `bark_2`, `bark_3` | dog barks | 0.40, 0.34, 0.48 s | 155312, 413544, 418155 |
| `effects/langur_1.mp3`, `langur_2`, `langur_3` | langur: hoarse bark and whoop (dog bark and a man imitating a monkey) | 1.38, 1.37, 1.30 s | 392030, 418156 |
| `effects/parakeet_1.mp3`, `parakeet_2`, `parakeet_3` | real ring-necked parakeets, recorded in London | 0.78, 0.73, 0.92 s | 395617 |
| `effects/crow_1.mp3`, `crow_2`, `crow_3` | crow caws | 0.97, 0.81, 0.78 s | 391841 |
| `effects/koel_1.mp3`, `koel_2`, `koel_3` | real koel, recorded in Vietnam, where it is called tu hú | 1.46, 2.15, 1.60 s | 398080, 418337 |
| `effects/bulbul_1.mp3`, `bulbul_2`, `bulbul_3` | bulbul (short phrases of a European blackbird, a little higher) | 0.97, 0.92, 1.18 s | 189540, 189551 |
| `effects/dove_1.mp3`, `dove_2`, `dove_3` | dove coos (wood pigeon, a little higher) | 0.93, 0.94, 1.04 s | 319512 |
| `effects/egret_1.mp3`, `egret_2`, `egret_3` | egret croaks (crow and goose, slowed) | 1.00, 0.98, 0.79 s | 233106, 391841 |
| `effects/kite_1.mp3`, `kite_2`, `kite_3` | black kite: thin falling whistle with a trill (calculated) | 1.41, 1.60, 1.27 s | none, calculated |
| `effects/frog_1.mp3`, `frog_2`, `frog_3` | frog croaks | 0.64, 0.59, 0.57 s | 149092 |

### Horse and elephant

| Files | What it is | Length of takes 1, 2, 3 | Recordings used |
|---|---|---|---|
| `effects/horse_snort_1.mp3`, `horse_snort_2`, `horse_snort_3` | horse snorts | 0.61, 0.58, 1.04 s | 400702 |
| `effects/horse_neigh_1.mp3`, `horse_neigh_2`, `horse_neigh_3` | horse neighs; take 3 is a soft nicker | 2.01, 1.91, 2.01 s | 347036, 385947, 398091 |
| `effects/elephant_trumpet_1.mp3`, `elephant_trumpet_2`, `elephant_trumpet_3` | elephant trumpets (calculated, with cow and horn below it) | 1.52, 1.87, 1.23 s | 350417, 365134 |
| `effects/elephant_rumble_1.mp3`, `elephant_rumble_2`, `elephant_rumble_3` | elephant rumbles deep in its throat (calculated, with a lion-like roar and a cow, both slowed) | 2.77, 3.08, 2.56 s | 410343, 59245 |

### Interface

| Files | What it is | Length of takes 1, 2, 3 | Recordings used |
|---|---|---|---|
| `effects/click_1.mp3`, `click_2`, `click_3` | small tap of stone on stone | 0.12, 0.12, 0.11 s | 386226, 389692 |
| `effects/error_1.mp3`, `error_2`, `error_3` | two dull knocks, going down | 0.29, 0.29, 0.29 s | 386226, 408763 |
| `effects/trained_1.mp3`, `trained_2`, `trained_3` | short signal on war drums | 1.36, 1.36, 1.39 s | 340579, 373915, 373916, 373929, 373930 |
| `effects/alarm_1.mp3`, `alarm_2`, `alarm_3` | war drums and horn | 2.43, 2.39, 2.32 s | 373261, 373915, 373916, 373929, 373930 |
| `effects/coins_1.mp3`, `coins_2`, `coins_3` | a few coins fall | 0.71, 0.73, 0.81 s | 400113, 400115, 400116 |
| `effects/gate_open_1.mp3`, `gate_open_2`, `gate_open_3` | heavy wooden gate swings open | 2.56, 2.59, 2.64 s | 386226, 390124, 398746, 401198, 402464 |
| `effects/gate_close_1.mp3`, `gate_close_2`, `gate_close_3` | gate swings shut and strikes the frame | 1.30, 1.29, 1.33 s | 340579, 390124, 398746, 400997, 401041, 402464, 402465 |

### Background

Loops of exactly 20.000 seconds (882000 samples), very soft (about -32 LUFS). `thunder` is a single sound and does not loop.

| Files | What it is | Length of takes 1, 2, 3 | Recordings used |
|---|---|---|---|
| `effects/wind_1.mp3`, `wind_2`, `wind_3` | wind over open land | 20.00, 20.00, 20.00 s | 393004, 420321, 420322, 69509 |
| `effects/river_1.mp3`, `river_2`, `river_3` | river close by | 20.00, 20.00, 20.00 s | 395417, 411844, 412748, 420482 |
| `effects/crickets_1.mp3`, `crickets_2`, `crickets_3` | crickets in the evening | 20.00, 20.00, 20.00 s | 164482, 164485, 248103, 268958, 395222 |
| `effects/rain_1.mp3`, `rain_2`, `rain_3` | steady rain | 20.00, 20.00, 20.00 s | 387225, 431603 |
| `effects/fire_1.mp3`, `fire_2`, `fire_3` | fire burns and crackles | 20.00, 20.00, 20.00 s | 394754, 400407, 400409 |
| `effects/night_forest_1.mp3`, `night_forest_2`, `night_forest_3` | night in the forest: insects, frogs, an owl far off | 20.00, 20.00, 20.00 s | 149092, 248103, 370864, 395222, 398734, 69509 |
| `effects/village_1.mp3`, `village_2`, `village_3` | village at work, far off: mallet, axe, cock, goat, dog, a few voices | 20.00, 20.00, 20.00 s | 177253, 200339, 260121, 273911, 316921, 346694, 413544, 419928, 69509, 84359 |
| `effects/market_1.mp3`, `market_2`, `market_3` | market: many voices, coins, goats, hammering; no word can be made out by design | 20.00, 20.00, 20.00 s | 244947, 260123, 316921, 340928, 360702, 385913, 400113, 400115, 400116, 408763 |
| `effects/thunder_1.mp3`, `thunder_2`, `thunder_3` | one clap or roll of thunder, dying away | 6.39, 5.22, 4.73 s | 394071, 414064, 424136 |

## Sources

**Freesound recordings.** All are marked CC0 (public domain dedication). They were taken from FSD50K, the research collection published by the makers of Freesound (https://zenodo.org/records/4060432), which records the licence of every clip. No credit is required; it is given here so that every sound can be traced. The licence comes from that collection's list; the Freesound pages were not opened one by one.

**Peafowl.** "Pavo cristatus (call).ogg" from Wikimedia Commons, marked there as public domain: https://commons.wikimedia.org/wiki/File:Pavo_cristatus_(call).ogg . The site gave that mark in its search results; its page with the name of the recordist could not be opened, because the site limited my requests. Please look at it once before the game is published.

Clips that said they were made from other uploads of unknown origin were not used. 161342 and 187767 are, according to their uploader, cut from US government films, which are in the public domain.

| Number | Title | Recorded or uploaded by | Page |
|---|---|---|---|
| 13837 | 4.wav | adcbicycle | https://freesound.org/s/13837/ |
| 34708 | 44_black_powder.wav | Jon285 | https://freesound.org/s/34708/ |
| 55873 | violin arco non vib A#2.aif | ldk1609 | https://freesound.org/s/55873/ |
| 55874 | violin arco non vib A#3.aif | ldk1609 | https://freesound.org/s/55874/ |
| 55885 | violin arco non vib C#3.aif | ldk1609 | https://freesound.org/s/55885/ |
| 55889 | violin arco non vib C4.aif | ldk1609 | https://freesound.org/s/55889/ |
| 55891 | violin arco non vib D#3.aif | ldk1609 | https://freesound.org/s/55891/ |
| 55892 | violin arco non vib D#4.aif | ldk1609 | https://freesound.org/s/55892/ |
| 55904 | violin arco non vib F4.aif | ldk1609 | https://freesound.org/s/55904/ |
| 55906 | violin arco non vib G#2.aif | ldk1609 | https://freesound.org/s/55906/ |
| 55907 | violin arco non vib G#3.aif | ldk1609 | https://freesound.org/s/55907/ |
| 59245 | z-moo01.wav | Zozzy | https://freesound.org/s/59245/ |
| 69509 | ruin wind.wav | Zixem | https://freesound.org/s/69509/ |
| 70883 | dropChisel2.wav | spukkin | https://freesound.org/s/70883/ |
| 70884 | dropChisel3.wav | spukkin | https://freesound.org/s/70884/ |
| 82801 | snapping ruler vibration.aif | payattention | https://freesound.org/s/82801/ |
| 84359 | children distant.wav | cognito perceptu | https://freesound.org/s/84359/ |
| 106130 | leafpilehit.wav | j1987 | https://freesound.org/s/106130/ |
| 109359 | wood breaking.aiff | SoundCollectah | https://freesound.org/s/109359/ |
| 148972 | Squelch_4.wav | Adam_N | https://freesound.org/s/148972/ |
| 149092 | Frogs | lepolainyann | https://freesound.org/s/149092/ |
| 155312 | Dog Barking | Jace | https://freesound.org/s/155312/ |
| 159663 | Watermelon_Splat3.wav | lolamadeus | https://freesound.org/s/159663/ |
| 161342 | Howitzer Artillery Gun Shot Sound Effect 02 | qubodup | https://freesound.org/s/161342/ |
| 164482 | Cricket 1.wav | Adam_N | https://freesound.org/s/164482/ |
| 164485 | Cricket 2.wav | Adam_N | https://freesound.org/s/164485/ |
| 165532 | SRS_Foley_Horse_Galloping.wav | StephenSaldanha | https://freesound.org/s/165532/ |
| 169127 | cutting_tree.wav | fkurz | https://freesound.org/s/169127/ |
| 170015 | one bark of a poodle dog | fabiopx | https://freesound.org/s/170015/ |
| 172624 | RippingCloth2.wav | FrogPrince79 | https://freesound.org/s/172624/ |
| 176227 | Clank2.wav | markgia | https://freesound.org/s/176227/ |
| 177045 | Log Split | Veridiansunrise | https://freesound.org/s/177045/ |
| 177253 | Cow moos | josephsardin | https://freesound.org/s/177253/ |
| 187767 | Cannon Shot | qubodup | https://freesound.org/s/187767/ |
| 188182 | Goat Sound 2.wav | Erokia | https://freesound.org/s/188182/ |
| 189540 | Turdus_merula_25.wav | tinga | https://freesound.org/s/189540/ |
| 189551 | Turdus_merula_31.wav | tinga | https://freesound.org/s/189551/ |
| 200339 | Rooster crow | jsbarrett | https://freesound.org/s/200339/ |
| 219627 | anvil1.wav | andrescompovigo | https://freesound.org/s/219627/ |
| 233106 | Goose - Gobble 1 - 96kHz.wav | JarredGibb | https://freesound.org/s/233106/ |
| 244947 | People  02.wav | VKProduktion | https://freesound.org/s/244947/ |
| 245674 | Pebbles On The Beach 01.aif | TicAshfield | https://freesound.org/s/245674/ |
| 248103 | Night Ambiance - 44.1k, 16-Bit Depth.aif | DidntGoToFilmSchool | https://freesound.org/s/248103/ |
| 249158 | SplittingWood.wav | MHockett | https://freesound.org/s/249158/ |
| 260121 | Indoor adult murmur, small group.wav | SpliceSound | https://freesound.org/s/260121/ |
| 260123 | Indoor adult murmur, large group.wav | SpliceSound | https://freesound.org/s/260123/ |
| 268958 | Cicada Insects 8_26_13 8_01 AM.wav | harryScary | https://freesound.org/s/268958/ |
| 273911 | goat.aif | beskhu | https://freesound.org/s/273911/ |
| 316921 | Chicken Alarm Call full with Occasional bird sound | Rudmer_Rotteveel | https://freesound.org/s/316921/ |
| 319231 | Stick Snap 1.wav | worthahep88 | https://freesound.org/s/319231/ |
| 319512 | pigeon.wav | squashy555 | https://freesound.org/s/319512/ |
| 321143 | Concrete and Glass breaking in dumpster | rodincoil | https://freesound.org/s/321143/ |
| 326782 | Sword_Clash (12).wav | JohnBuhr | https://freesound.org/s/326782/ |
| 326795 | Sword_Clash (46).wav | JohnBuhr | https://freesound.org/s/326795/ |
| 326800 | Sword_Clash (50).wav | JohnBuhr | https://freesound.org/s/326800/ |
| 326838 | Sword_Clash (22).wav | JohnBuhr | https://freesound.org/s/326838/ |
| 326841 | Sword_Clash (2).wav | JohnBuhr | https://freesound.org/s/326841/ |
| 326848 | Sword_Clash (40).wav | JohnBuhr | https://freesound.org/s/326848/ |
| 326850 | Sword_Clash (39).wav | JohnBuhr | https://freesound.org/s/326850/ |
| 326851 | Sword_Clash (38).wav | JohnBuhr | https://freesound.org/s/326851/ |
| 336587 | knife sharpen - slow 03.wav | Anthousai | https://freesound.org/s/336587/ |
| 336589 | knife sharpen - slow 01.wav | Anthousai | https://freesound.org/s/336589/ |
| 340579 | Scrap_Metal_Rummaging_4.wav | mickyman5000 | https://freesound.org/s/340579/ |
| 340583 | Steel_Disk_Bang_Multiple.wav | mickyman5000 | https://freesound.org/s/340583/ |
| 340928 | Generic Crowd Noise | SoundsAreGr8 | https://freesound.org/s/340928/ |
| 346694 | Body fall_02.wav | Adam_N | https://freesound.org/s/346694/ |
| 347036 | horse's whinny | Kubuzz | https://freesound.org/s/347036/ |
| 347647 | musket.wav | fennelliott | https://freesound.org/s/347647/ |
| 350417 | Rhinoceros Trumpet Expressive 1 | benjaminharveydesign | https://freesound.org/s/350417/ |
| 353799 | Footsteps_6_Dirt_shoe.wav | monte32 | https://freesound.org/s/353799/ |
| 354104 | splitting an old tree trunk, close up, one single crack, H6.wav | Bini_trns | https://freesound.org/s/354104/ |
| 360702 | Large_crowd_far_away_stereo.wav | eguobyte | https://freesound.org/s/360702/ |
| 362283 | Sheep bleating | zaem | https://freesound.org/s/362283/ |
| 365134 | Cow Scream | gibarroule | https://freesound.org/s/365134/ |
| 368805 | Gunshot open area .wav | BlacklightKabuki | https://freesound.org/s/368805/ |
| 370864 | Field-recording at night at Brazil Thick vegetation.wav | Mrthenoronha | https://freesound.org/s/370864/ |
| 371881 | 161229-Four-Rooster-Calls-Bali.mp3 | Oxlaey | https://freesound.org/s/371881/ |
| 373261 | F Horn - sustain - A3 (MOHorn_sus_A2_v3_1.wav) | Samulis | https://freesound.org/s/373261/ |
| 373270 | Flute - non-vibrato sustain - A4 (LDFlute_susNV_A3_v1_1.wav) | Samulis | https://freesound.org/s/373270/ |
| 373286 | Flute - non-vibrato sustain - C5 (LDFlute_susNV_C4_v3_1.wav) | Samulis | https://freesound.org/s/373286/ |
| 373288 | Flute - non-vibrato sustain - E5 (LDFlute_susNV_E4_v3_1.wav) | Samulis | https://freesound.org/s/373288/ |
| 373648 | Oboe - sustain - A#4 (Oboe_Sus_A#3_v3_Main.wav) | Samulis | https://freesound.org/s/373648/ |
| 373651 | Oboe - sustain - D5 (Oboe_Sus_D4_v3_Main.wav) | Samulis | https://freesound.org/s/373651/ |
| 373653 | Oboe - sustain - E#4 (Oboe_Sus_F3_v3_Main.wav) | Samulis | https://freesound.org/s/373653/ |
| 373654 | Oboe - sustain - E#5 (Oboe_Sus_F4_v3_Main.wav) | Samulis | https://freesound.org/s/373654/ |
| 373915 | Timpani - A#2 (Timpani2_Hit_v3_rr1_Sum.wav) | Samulis | https://freesound.org/s/373915/ |
| 373916 | Timpani - C#3 (Timpani3_Hit_v3_rr1_Sum.wav) | Samulis | https://freesound.org/s/373916/ |
| 373919 | Timpani - A#2 (Timpani2_Hit_v4_rr1_Sum.wav) | Samulis | https://freesound.org/s/373919/ |
| 373929 | Timpani - A#2 (Timpani2_Hit_v3_rr2_Sum.wav) | Samulis | https://freesound.org/s/373929/ |
| 373930 | Timpani - C#3 (Timpani3_Hit_v3_rr2_Sum.wav) | Samulis | https://freesound.org/s/373930/ |
| 374039 | Tenor Trombone - vibrato sustain - D4 (tenortbn_vib_D3_v1_1.wav) | Samulis | https://freesound.org/s/374039/ |
| 378292 | destruction of tree branch.wav | 13GPanska_Langerova_Lucie | https://freesound.org/s/378292/ |
| 380488 | Sword Swipes | Pinball_Wiz | https://freesound.org/s/380488/ |
| 385913 | S034_Goat_Bleeting_Mono.wav | Pól | https://freesound.org/s/385913/ |
| 385947 | Horse neigh | felix.blume | https://freesound.org/s/385947/ |
| 386007 | Rabbit Thump on Soil | kessir | https://freesound.org/s/386007/ |
| 386100 | Anvil - Lokomo A 100 kg - Hammer on back 1 time short | ldezem | https://freesound.org/s/386100/ |
| 386222 | Wood - Chopping 4 | ldezem | https://freesound.org/s/386222/ |
| 386224 | Wood - Chopping 1 snappy | ldezem | https://freesound.org/s/386224/ |
| 386226 | Wood - Steel on Wood 1 | ldezem | https://freesound.org/s/386226/ |
| 387225 | Rainy Woods Ambience.wav | morganpurkis | https://freesound.org/s/387225/ |
| 389692 | Tiny Hammer on Stone.wav | meggiepie | https://freesound.org/s/389692/ |
| 390124 | Door Creak 01 | XPLOman | https://freesound.org/s/390124/ |
| 391841 | crows squawking | LimitSnap_Creations | https://freesound.org/s/391841/ |
| 392030 | Macaco.wav | rafaelpicoli | https://freesound.org/s/392030/ |
| 392236 | Horse Galopp horse-racing Pferderennen 03 .mp3 | taddeo67 | https://freesound.org/s/392236/ |
| 393004 | Viento noche.wav | josecruz98 | https://freesound.org/s/393004/ |
| 394071 | thunder1.aif | sophoclesarvanitis | https://freesound.org/s/394071/ |
| 394178 | Longbow Release 1.wav | saturdaysoundguy | https://freesound.org/s/394178/ |
| 394180 | Arrow Loose and Flyby | saturdaysoundguy | https://freesound.org/s/394180/ |
| 394185 | Arrow  Loose.wav | saturdaysoundguy | https://freesound.org/s/394185/ |
| 394754 | Fireplace.wav | jovanovich | https://freesound.org/s/394754/ |
| 394877 | Single Clean Light Sword Whoosh | deleted_user_6479820 | https://freesound.org/s/394877/ |
| 395222 | crickets2.wav | AGC66 | https://freesound.org/s/395222/ |
| 395264 | Sword Movement Single 3 | deleted_user_6479820 | https://freesound.org/s/395264/ |
| 395417 | Small creek.wav | mosvane | https://freesound.org/s/395417/ |
| 395617 | Parakeets.wav | BeeProductive | https://freesound.org/s/395617/ |
| 398080 | TuHú2.wav | SieuAmThanh | https://freesound.org/s/398080/ |
| 398091 | ponies.wav.wav | gipsi | https://freesound.org/s/398091/ |
| 398734 | owl.wav | Anthousai | https://freesound.org/s/398734/ |
| 398746 | creak - front door 03.wav | Anthousai | https://freesound.org/s/398746/ |
| 398778 | footsteps - gravel 01.wav | Anthousai | https://freesound.org/s/398778/ |
| 400113 | Natural Metal Coin Sound 3.wav | shnur_ | https://freesound.org/s/400113/ |
| 400115 | Natural Metal Coin Sound 1.wav | shnur_ | https://freesound.org/s/400115/ |
| 400116 | Natural Metal Coin Sound 5.wav | shnur_ | https://freesound.org/s/400116/ |
| 400407 | oheň_v_lese_v_noci-flame_in_night_in_woods.wav | speedyrce | https://freesound.org/s/400407/ |
| 400409 | oheň_v_lese_v_noci-flame_in_night_in_woods2.wav | speedyrce | https://freesound.org/s/400409/ |
| 400702 | HORSE BLOWS FARM AMBIANCE.wav | ohmypro | https://freesound.org/s/400702/ |
| 400997 | Deep Thumps.wav | eardeer | https://freesound.org/s/400997/ |
| 401041 | GateShutThumps.wav | eardeer | https://freesound.org/s/401041/ |
| 401126 | AlmostThereThumps.wav | eardeer | https://freesound.org/s/401126/ |
| 401198 | GettingCloserThumps.wav | eardeer | https://freesound.org/s/401198/ |
| 402464 | Door Open Close Heavy Wooden Medium Creak Seal Theatre | LampEight | https://freesound.org/s/402464/ |
| 402465 | Door Open Close Heavy Wooden Hard Loud Creak Seal Theatre | LampEight | https://freesound.org/s/402465/ |
| 406271 | hit - wooden 03.wav | Anthousai | https://freesound.org/s/406271/ |
| 406272 | hit - wooden 02.wav | Anthousai | https://freesound.org/s/406272/ |
| 406273 | hit - wooden 01.wav | Anthousai | https://freesound.org/s/406273/ |
| 406274 | hit - wooden 08.wav | Anthousai | https://freesound.org/s/406274/ |
| 406275 | hit - wooden 07.wav | Anthousai | https://freesound.org/s/406275/ |
| 408763 | Hammer sound4.wav | OldSchool_ | https://freesound.org/s/408763/ |
| 410343 | Roar.wav | waxsocks | https://freesound.org/s/410343/ |
| 411743 | Knife Stab.wav | neilsher | https://freesound.org/s/411743/ |
| 411844 | RIVER | SamuelGremaud | https://freesound.org/s/411844/ |
| 412748 | creek.MP3 | imagiatv | https://freesound.org/s/412748/ |
| 413544 | Dog bark.wav | tec studios | https://freesound.org/s/413544/ |
| 414064 | Distant Thunder isolated.wav | dr19 | https://freesound.org/s/414064/ |
| 414848 | metal bang.mp3 | Link-Boy | https://freesound.org/s/414848/ |
| 418155 | Barking m dog.wav | 14FPanskaZummer_Jakub | https://freesound.org/s/418155/ |
| 418156 | 01_Barking b dog.wav | 14FPanskaZummer_Jakub | https://freesound.org/s/418156/ |
| 418337 | Tu Hú 1.wav | SieuAmThanh | https://freesound.org/s/418337/ |
| 419928 | Chopping wood.wav | 14FPanskaSilovsky_Petr | https://freesound.org/s/419928/ |
| 419931 | Walk on a gravel.wav | 14FPanskaSilovsky_Petr | https://freesound.org/s/419931/ |
| 420105 | 01_hammering_the_nail.wav | 14F_Panska_Dittrichova_Diana | https://freesound.org/s/420105/ |
| 420321 | wind27.m4a | tonik-95 | https://freesound.org/s/420321/ |
| 420322 | wind26.m4a | tonik-95 | https://freesound.org/s/420322/ |
| 420482 | river_01.WAV | isaacpauls | https://freesound.org/s/420482/ |
| 422743 | Footsteps_Gravel_1.wav | KieranKeegan | https://freesound.org/s/422743/ |
| 422963 | SFXFallingLeaves.wav | dkiller2204 | https://freesound.org/s/422963/ |
| 424136 | BIG THUNDER recorded in stereo with rain fall and lightning | rcroller | https://freesound.org/s/424136/ |
| 428103 | sheep bleat sound | Garuda1982 | https://freesound.org/s/428103/ |
| 429706 | Cockcrow - Hahnenschrei - Animal - Tiere | IchBinChrist | https://freesound.org/s/429706/ |
| 431603 | short Rain | WebLines | https://freesound.org/s/431603/ |
