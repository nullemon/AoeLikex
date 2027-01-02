# Trailer 8, part A: the real game (2 January 2027)

Order: `docs/next-work-33-trailer-8.md`. Clips: `docs/trailers/drum/v8/`, each with a sheet of nine pictures. Scripts: `tools/film/drum/v8/`.
Every clip: 1920x1080, 24 pictures a second, H.264 crf 10, bt709, no sound, 12 pictures of handle before and after.
**Pictures are counted from 0 in the file; picture 12 is second 0 of the shot.**

| Clip | Length + handles | Pictures | What falls where |
|---|---|---|---|
| `a1_tree` | 3 s | 96 | axe lands at pictures 24 and 48; with the second blow the tree gives way, it strikes the ground at 84 |
| `a2_stone` | 2 s | 72 | no stroke; he is at the steps of the storehouse at the end |
| `a3_farm` | 2.5 s | 84 | hoe of the nearer farmer lands at 24, 48, 72 |
| `a4_dawn` | 5 s | 144 | quiet, no stroke. Its last 12 pictures already are the beginning of a5 (one take) |
| `a5_grow` | 7 s | 192 | strokes at 12, 60 and 108; each change has run out after about 12 pictures. Picture 0 to 11 are the end of a4, the same camera |
| `a6_1` gathering | 1.5 s | 60 | tree begins to fall at 6, strikes the ground at about 42 |
| `a6_2` building | 1.5 s | 60 | finished house rises over its scaffold from 23 to 43 |
| `a6_3` new age | 1.5 s | 60 | begins at the hall at 14, strongest at 20 to 24, has reached the edge at about 44 |
| `a6_4` barracks | 1.5 s | 60 | an even march, no hit |
| `a6_5` riders | 1.5 s | 60 | first riders strike at about 18, then one after the other |
| `a6_6` elephants | 1.5 s | 60 | first men are thrown at 24 to 26, then all along the line |
| `a6_7` great gun | 1.5 s | 60 | shot at 13 to 16, the wall gives way at 24 |
| `a6_8` widest battle | 1.5 s | 60 | the fronts touch at about 12 |
| `a7_ashoka` | 2.5 s | 84 | Kalinga |
| `a7_krishna` | 2.5 s | 84 | Raichur |
| `a7_pratap` | 2.5 s | 84 | Haldighati |
| `a7_shivaji` | 2.5 s | 84 | the gate of Vajragad beside Purandar |
| `a7_bajirao` | 2.5 s | 84 | riders |
| `a8_play` | 5 s | 144 | picture full of smoke from 5 to about 42 (lay the end of B over it); two guns fire at about 65 and 73; the panel slides in from 84 to 97 |
| `a9_haldighati` | 4 s | 120 | camera opens from 19 to 94 |
| `a10_order` | 8 s | 216 | up from the wall until 60, panel slides in 43 to 57; box: button down 72, up 88 (the three guns are chosen); right click on the cracked wall: down 102, the order is given at 105; shots from about 109; the wall breaks at 120 and lies flat at about 142; riders set off at about 124, the first are at the breach at about 158, all inside at about 200 |
| `a11_justme` | 9 s | 240 | click on the villager: down 36, ring and panel at 39; the view flies 45 to 74; right click before the gate: down 82, the mark of the order 84 to 98; back 95 to 120; he stops at 120, looks at the fort at 134, at us at 155, at the fort again at 168, sets off at 179 |

## How
- `film24.cjs NAME` films, `--at 0,1.2` makes stills; `clip.sh NAME ...` films, copies and makes the sheet; `run.sh` makes stills side by side (at most four).
- a4 and a5 are one take (`a5_grow.js`, seconds -5 to 7); `split.sh` cuts it.
- `look.js`: light, air, mist, dust at the feet, buildings that rise (`K.born`, `K.turn`), tools on the beat (`K.works`), ways (`K.walks`).
- Nothing of the game and no older film was changed.

- `hand.js` (`hand: true` in a shot): a player's hand. Every click goes through the game's own `js/input.js`, so box, rings, orders and marks are the game's; the pointer is the game's own picture, drawn 1.9 times as large so that it is seen in a film. `K.panels` changes the panel with the choice, the small map is live.
- `K.clock` (in `a10`: 358) lets the clock of the top bar run from that second of the match; the bar is drawn over the film, the match itself stands at 0:15. It shows 5:59 when the panel comes, 6:00 from picture 60, 6:06 at the end.
- In `a10` the riders go by themselves when the wall is down; the player orders only the guns.

## Good to know
- The dark ovals on the ground behind elephants are the game's own footprints.
- The axe is down 0.70 s after the beginning of its loop of 1.1 s in the pictures (the chips fly at 0.636).

## Left for the lead to judge
- `a6_2` shows a temple being built (the game's great building of the third age); nothing is attacked.
- `a6_6`, `a6_8`: men are about 130 and 65 points high; `a6_8` is a picture for the mass, not for the single man.
- `a8_play`: the smoke is closed for 1.3 s; if B already ends in full smoke, cut in later (picture 30 or so).
- `a1` to `a3`: the nearest the painted figures allow (man about 170 points high); nearer they turn soft.
