# Sound work for a second helper

"Age of India" is a real-time strategy game about Indian history, from ancient times to the 18th century. It runs in the browser. This page can be given to somebody who works on sound apart from the main work. Nothing here needs the game's code.

## Rules for everything
- **Make it yourself**, or use recordings that are in the public domain (CC0). Write down where each recording comes from. Nothing from other games, films or songs, and no imitation of a known tune.
- **No religious music:** no prayer, mantra, hymn, temple bell ritual or call to prayer, and no god's name.
- **Do not change the game's code**, and do not touch voices or the soldiers' shouts. Others are working on those.
- Deliver only new files: `sound-work/music/`, `sound-work/effects/` and a list `sound-work/LIST.md` (file, what it is, length, how it was made, source).
- With access to the repository: work on your own branch, never on the main work's branch. Without access: deliver one ZIP file.
- Say plainly what you could not check by ear.

## Task 1: music
**Style:** ancient India. One tune over a drone (tanpura). Bansuri, veena or sarod, sarangi, shehnai or nagaswaram, dhol, pakhawaj, mridangam, nagara, conch as a signal of war. Slides and ornaments between the notes. No chords, no Western film harmony, no synthesizer pads. Drums stay soft and the tune is always in front. The owner likes music that feels nostalgic and strong, like the great strategy games of the 1990s, but Indian.

**Form:** MP3, 44.1 kHz, stereo, about 96 to 128 kbit/s, about -18 LUFS. Pieces marked "loop" join end to start without a gap or click; give the exact loop length in seconds.

| File | Length | For |
|---|---|---|
| `gram_1`, `gram_2` | 90 s, loop | Village age: flute, small drum, morning, calm |
| `nagar_1`, `nagar_2` | 90 s, loop | City age: veena, busy but gentle |
| `kila_1`, `kila_2` | 90 s, loop | Fort age: deeper, stone and rain, nagaswaram or shehnai far away |
| `shahi_1`, `shahi_2` | 90 s, loop | Royal age: sarod or rabab, evening court |
| `battle_1`, `battle_2` | 60 s, loop | Fighting: driving, but the tune still leads |
| `rajput` | 75 s, loop | Campaign of Maharana Pratap: proud, desert, sarangi |
| `maratha` | 75 s, loop | Campaign of Shivaji: fast, hills at night, tutari horn |
| `south` | 75 s, loop | Campaigns of the Cholas and Vijayanagara: nagaswaram, mridangam |
| `intro` | 45 s, no loop | Opening film: 0 to 8 s dawn on a river; 8 to 16 s busy city; 16 to 24 s storm and fort; 24 to 32 s golden palace; 32 to 40 s armies gather; 40 to 45 s one great ending as the title appears |
| `credits` | 150 s | Quiet, warm, night by the river |
| `story_sad`, `story_calm` | 45 s, loop | While the player reads what really happened |
| `age_nagar`, `age_kila`, `age_shahi` | 5 s | The realm enters a new age |
| `chapter_won`, `chapter_lost` | 6 s | End of a chapter |

Make `gram_1`, `battle_1` and `rajput` first and let the owner hear them before making the rest.

## Task 2: sound effects
The game's present effects are made by formulas in code and sound a little thin. Wanted: natural ones with body, as if recorded.

**Form:** MP3, 44.1 kHz, mono, no silence at the start, no clicks, natural end. **Three takes of each**, slightly different: `sword_1`, `sword_2`, `sword_3`. Under 40 KB each if possible. Same loudness within each group.

| Group | Names |
|---|---|
| Weapons | `sword`, `spear`, `sabre`, `cut`, `stab`, `shield`, `shoot` (bow), `arrowhit`, `arrowshield`, `arrowwall`, `arrowground` |
| Gunpowder | `matchlock`, `cannon`, `ballstone` (ball strikes stone), `ballearth`, `ricochet`, `ramrod`, `ramming`, `gunfall` (gun carriage breaks) |
| Heavy | `tusk`, `ram` (elephant strikes wood), `charge` (hooves), `horsefall`, `elephantfall`, `collapse` (building falls), `treefall`, `creak` (tree before it falls) |
| Work | `chop`, `pick` (stone), `pickiron`, `hoe`, `hammer`, `pluck` (berries), `built` (building finished) |
| Animals, soft | `cow`, `buffalo`, `goat`, `sheep`, `deer` (alarm call of the chital), `peacock`, `hen`, `cock`, `bark`, `langur`, `parakeet`, `crow`, `koel`, `bulbul`, `dove`, `egret`, `kite`, `frog` |
| Horse and elephant | `horse_snort`, `horse_neigh`, `elephant_trumpet`, `elephant_rumble` |
| Background, 20 s loops, very soft | `wind`, `river`, `crickets`, `rain`, `thunder` (single), `village` (distant people at work), `market`, `fire`, `night_forest` |
| Interface, short and quiet | `click` (stone), `error`, `trained`, `alarm` (war drum and horn), `coins`, `gate_open`, `gate_close` |

Do weapons, work and gunpowder first.

## Task 3, if there is time left: Hindi
A list of all texts of the game in simple, natural Hindi (Devanagari), as a table: English, Hindi, note. The texts are in `index.html`, `js/data.js`, `js/ui.js`, `js/campaigns.js` and `js/missions/`. Names of kings and places in their usual Hindi spelling. Do not put them into the code.
