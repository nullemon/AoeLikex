# Sound work: list

First delivery: Task 2, the rows Weapons, Gunpowder and Work (26 sounds, three takes each), and the first three music pieces of Task 1. The other pieces wait until the owner has heard these three.

## Please listen first: what could not be checked by ear

I (Claude) cannot hear. Everything was checked by measuring, by looking at spectrograms and with a sound recognition model (CLAP), not by ear. **Every file needs a human ear before it goes in the game.** Look at these first:

- `cut`, `arrowground`, `pluck`, `hoe`, `arrowhit`: the recognition model was least sure about these. `cut` and `arrowground` even scored slightly lower than the game's present sounds. The other 15 of the 17 sounds that the game already has scored higher than its present ones.
- `ricochet`: the whine is made by calculation, because no free recording was found. Only the strike on stone is recorded.
- `cannon`: partly a modern gun, slowed down, mixed with a musket slowed to half speed. Judge whether it sounds old enough.
- Music: judge whether bansuri, sarangi and shehnai are convincing. They are recorded Western instruments (see below), not Indian players. In `gram_1` the model still heard something of a synthesizer.
- The tunes were written for this game and not copied from any song, but nobody has compared them with existing tunes. If one reminds you of a known tune, say so and it will be changed.

## Music

MP3, 44.1 kHz, stereo, 128 kbit/s, about -18 LUFS. All three are loops.

| File | What it is | Loop length |
|---|---|---|
| `music/gram_1.mp3` | Village age. Bansuri tune in the major five-note scale S R G P D, slow six-beat swing (dadra), tanpura, soft hand drum, two-string dotara answering in the pauses | 90.000 s (3969000 samples) |
| `music/battle_1.mp3` | Fighting. Shehnai tune in S g m d n, sarangi joins an octave lower, conch at the beginning and in the middle, nagara and dhol, sarod figure below. 160 beats a minute | 60.000 s (2646000 samples) |
| `music/rajput.mp3` | Campaign of Maharana Pratap. Sarangi tune in S R g m P D n, proud walking pace, dholak, nagara, wooden clappers; the sarod takes the tune once. 128 beats a minute | 75.000 s (3307500 samples) |

**How it was made.** Tunes written by hand as sargam and played by a program written for this work. No existing tune, no loops, no artificial intelligence music generator.

- Bansuri, sarangi, shehnai and conch: single recorded notes of flute, violin, oboe and French horn, bent without steps, so that slides and ornaments are possible; breath, bow scrape and sympathetic strings added by calculation.
- Nagara: recorded kettle drum strokes, shortened and tuned to Sa. Clappers in `rajput`: recorded wooden hits.
- Tanpura, sarod, dotara, dhol, dholak and hand drum: fully calculated (models of a string and of a drum skin).

**For the programmer.** Decode with `decodeAudioData` and play with `loop = true`; tested in Chromium, where the length is exact to the sample. An `<audio loop>` element can leave a short gap. The files carry a mark that tells the player what to cut at both ends, so do not encode them again. Safari and Firefox were not tested.

| File | Recordings used (numbers: see Sources) |
|---|---|
| `gram_1` | flute: 373270, 373286, 373288 |
| `battle_1` | oboe (shehnai), violin (sarangi), French horn (conch), kettle drums (nagara): 373261, 373648, 373651, 373653, 373654, 373915, 373916, 373929, 373930, 55885, 55892, 55907 |
| `rajput` | violin (sarangi), kettle drums (nagara), wooden hits (clappers): 373915, 373916, 373929, 373930, 406271, 406272, 55873, 55874, 55885, 55891, 55904, 55906, 55907 |

## Effects

MP3, 44.1 kHz, mono, each under 40 KB, no silence at the start. All sounds of one row of the task list have the same loudness, so quiet ones (`pluck`, `arrowground`) must be turned down in the game, as it already does with its own volumes.

**How they were made.** Each sound is put together from two to ten public domain recordings: cut, slowed or sped up, filtered, layered, with a little open-air echo. The three takes use other strikes or other speeds. Only the whine in `ricochet` is calculated.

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

## Sources

All recordings are from Freesound and are marked CC0 (public domain dedication). They were taken from FSD50K, the research collection published by the makers of Freesound (https://zenodo.org/records/4060432), which records the licence of every clip. No credit is required; it is given here so that every sound can be traced. The licence comes from that collection's list; the Freesound pages were not opened one by one.

Clips that said they were made from other uploads of unknown origin were not used. 161342 and 187767 are, according to their uploader, cut from US government films, which are in the public domain.

| Number | Title | Recorded or uploaded by | Page |
|---|---|---|---|
| 34708 | 44_black_powder.wav | Jon285 | https://freesound.org/s/34708/ |
| 55873 | violin arco non vib A#2.aif | ldk1609 | https://freesound.org/s/55873/ |
| 55874 | violin arco non vib A#3.aif | ldk1609 | https://freesound.org/s/55874/ |
| 55885 | violin arco non vib C#3.aif | ldk1609 | https://freesound.org/s/55885/ |
| 55891 | violin arco non vib D#3.aif | ldk1609 | https://freesound.org/s/55891/ |
| 55892 | violin arco non vib D#4.aif | ldk1609 | https://freesound.org/s/55892/ |
| 55904 | violin arco non vib F4.aif | ldk1609 | https://freesound.org/s/55904/ |
| 55906 | violin arco non vib G#2.aif | ldk1609 | https://freesound.org/s/55906/ |
| 55907 | violin arco non vib G#3.aif | ldk1609 | https://freesound.org/s/55907/ |
| 70883 | dropChisel2.wav | spukkin | https://freesound.org/s/70883/ |
| 70884 | dropChisel3.wav | spukkin | https://freesound.org/s/70884/ |
| 82801 | snapping ruler vibration.aif | payattention | https://freesound.org/s/82801/ |
| 106130 | leafpilehit.wav | j1987 | https://freesound.org/s/106130/ |
| 109359 | wood breaking.aiff | SoundCollectah | https://freesound.org/s/109359/ |
| 148972 | Squelch_4.wav | Adam_N | https://freesound.org/s/148972/ |
| 159663 | Watermelon_Splat3.wav | lolamadeus | https://freesound.org/s/159663/ |
| 161342 | Howitzer Artillery Gun Shot Sound Effect 02 | qubodup | https://freesound.org/s/161342/ |
| 172624 | RippingCloth2.wav | FrogPrince79 | https://freesound.org/s/172624/ |
| 176227 | Clank2.wav | markgia | https://freesound.org/s/176227/ |
| 177045 | Log Split | Veridiansunrise | https://freesound.org/s/177045/ |
| 187767 | Cannon Shot | qubodup | https://freesound.org/s/187767/ |
| 219627 | anvil1.wav | andrescompovigo | https://freesound.org/s/219627/ |
| 249158 | SplittingWood.wav | MHockett | https://freesound.org/s/249158/ |
| 319231 | Stick Snap 1.wav | worthahep88 | https://freesound.org/s/319231/ |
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
| 346694 | Body fall_02.wav | Adam_N | https://freesound.org/s/346694/ |
| 347647 | musket.wav | fennelliott | https://freesound.org/s/347647/ |
| 353799 | Footsteps_6_Dirt_shoe.wav | monte32 | https://freesound.org/s/353799/ |
| 354104 | splitting an old tree trunk, close up, one single crack, H6.wav | Bini_trns | https://freesound.org/s/354104/ |
| 368805 | Gunshot open area .wav | BlacklightKabuki | https://freesound.org/s/368805/ |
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
| 378292 | destruction of tree branch.wav | 13GPanska_Langerova_Lucie | https://freesound.org/s/378292/ |
| 380488 | Sword Swipes | Pinball_Wiz | https://freesound.org/s/380488/ |
| 386007 | Rabbit Thump on Soil | kessir | https://freesound.org/s/386007/ |
| 386100 | Anvil - Lokomo A 100 kg - Hammer on back 1 time short | ldezem | https://freesound.org/s/386100/ |
| 386222 | Wood - Chopping 4 | ldezem | https://freesound.org/s/386222/ |
| 386224 | Wood - Chopping 1 snappy | ldezem | https://freesound.org/s/386224/ |
| 386226 | Wood - Steel on Wood 1 | ldezem | https://freesound.org/s/386226/ |
| 389692 | Tiny Hammer on Stone.wav | meggiepie | https://freesound.org/s/389692/ |
| 394178 | Longbow Release 1.wav | saturdaysoundguy | https://freesound.org/s/394178/ |
| 394180 | Arrow Loose and Flyby | saturdaysoundguy | https://freesound.org/s/394180/ |
| 394185 | Arrow  Loose.wav | saturdaysoundguy | https://freesound.org/s/394185/ |
| 394877 | Single Clean Light Sword Whoosh | deleted_user_6479820 | https://freesound.org/s/394877/ |
| 395264 | Sword Movement Single 3 | deleted_user_6479820 | https://freesound.org/s/395264/ |
| 398778 | footsteps - gravel 01.wav | Anthousai | https://freesound.org/s/398778/ |
| 406271 | hit - wooden 03.wav | Anthousai | https://freesound.org/s/406271/ |
| 406272 | hit - wooden 02.wav | Anthousai | https://freesound.org/s/406272/ |
| 406273 | hit - wooden 01.wav | Anthousai | https://freesound.org/s/406273/ |
| 406274 | hit - wooden 08.wav | Anthousai | https://freesound.org/s/406274/ |
| 406275 | hit - wooden 07.wav | Anthousai | https://freesound.org/s/406275/ |
| 408763 | Hammer sound4.wav | OldSchool_ | https://freesound.org/s/408763/ |
| 411743 | Knife Stab.wav | neilsher | https://freesound.org/s/411743/ |
| 414848 | metal bang.mp3 | Link-Boy | https://freesound.org/s/414848/ |
| 419928 | Chopping wood.wav | 14FPanskaSilovsky_Petr | https://freesound.org/s/419928/ |
| 419931 | Walk on a gravel.wav | 14FPanskaSilovsky_Petr | https://freesound.org/s/419931/ |
| 420105 | 01_hammering_the_nail.wav | 14F_Panska_Dittrichova_Diana | https://freesound.org/s/420105/ |
| 422743 | Footsteps_Gravel_1.wav | KieranKeegan | https://freesound.org/s/422743/ |
