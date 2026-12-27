# Where the figures stand (branch claude/figures-2)

The owner has put the new campaigns on "Coming soon". This list says what is done and what is open, so that the work can go on later without searching.
Dress, sources and what is guessed: `NOTES.md` here and the head of each script. Nothing below has been tried in the running game.

## Done before: the campaigns of Lachit Borphukan and Maharaja Marthanda Varma, the field works, the Chola buildings and carts
All sheets are packed and pushed. See the tables in `NOTES.md`.

## The Last Ride (1679)
`ranmastkhan` and `tiredrider`: rendered here in all directions, from the dress and code of figure maker 1 (`vellore.py`, `heroes.py` on `claude/figures-1`, commit b37f46a), unchanged; their rows in `NOTES.md` are on that branch too. `ranmastkhan` never falls (`die` shows `hurt`). `tiredrider` is a common rider: alive his horse is tired but unhurt; when he is struck down he falls with his horse, as `marathahorse` does. Confirmed by the owner on 26 December 2026: the horse falls with him.

## Tipu Sultan's campaign (group D)

### Done: sheet, manifest entry, proof `docs/figures/<key>.png`
| key | what | script |
|---|---|---|
| `rocketman` | idle, walk, attack (16 pictures; the rocket leaves in picture 9), hurt, die, rot | `footheroes.py`, dress in `mysore.py` |
| `tipu` | Tipu Sultan 1783 to 1792, green turban, padded coat, grey horse; never falls | `heroes.py`, dress in `mysore.py` |
| `rocket`, `rocket_bound`, `rocket_shadow` | the rocket in flight, skipping, its shadow (group `effects`; how to draw them is in `NOTES.md`) | `mysore2.py` |
| `rocketstore`, `redoubt`, `battery`, `battery_y`, `rainhut` | with damage and fall; `rainhut` also with its building stages | `mysore2.py` |
| `powdercart` | stands unyoked, has a fall and no damage pictures, on purpose | `mysore2.py` |
| `wall_a11`, `wall_a12` (with `wall_end_`, hurt and fall) | the bound hedge and the field hedge, wall styles 11 and 12; no `_b`/`_c` variants, no gate; shadow values for `js/wallshade.js` are in `NOTES.md` | `works2.py` |
| `haidarali` | Haidar Ali, about 60, seated on an elephant under a sunshade, unarmed; he points while the elephant thrusts; never falls | `heroes.py` (with his dress) |

### Open, modelled: only the full render is missing
Each of these builds, takes every pose and was looked at in one or two directions only.
| key | what |
|---|---|
| `tipuyoung` | Tipu Sultan in 1780 and 1782: dark red turban, white coat, lean |
| `kushunfoot`, `sepoy`, `redcoat`, `lallyman` | Mysore foot (green turban, bare legs), Company sepoy (blue cap-turban), Company European foot (round hat), Lally's men (white coat, cocked hat) |
| `frenchgunner` | with a linstock; he has no attack, he serves a gun |
| `lally`, `baillie`, `campbell` | officers on foot; they never fall |
| `mysorehorse`, `dragoon`, `harkara` | common riders, with fall |
| `burhanuddin`, `haripant`, `cornwallis`, `medows`, `braithwaite`, `floyd` | leaders on horseback; they never fall |
| `basketboat`, `raft` | tested in one direction. Look first whether the front man's pole crosses the gun on the raft |

How to finish one of them (eight directions; a rider takes an hour or more on four cores, a man on foot about half an hour):

    cd tools/blender
    python3 footheroes.py <out> sepoy:0      # to sepoy:7; the riders with heroes.py, the boats with mysore2.py
    python3 footheroes.py <out> sheet:sepoy  # packs assets/sprites and the manifest entry
    cd ../..; python3 tools/figure_sheet.py sepoy swordsman      # the proof; for the boats: mysore2.py <out> proof:raft
    python3 tools/manifest_check.py          # every sheet named must be in git

Give each group an `<out>` folder of its own. Look at the proof in all eight directions before it is pushed: no crossed belts, poles or swords.

### What I would do better
- `rocketman`: the smoke of the start is a string of puffs, not a cloud.
- `tipu`: his green turban is brighter than the notes ask; the horse wears the rich trappings of our other kings.
- `redoubt`: the ground under it ends in a hard square; too much timber in its wreck.
- `rocketstore`: the last heap is too tall.

### Boats and Boat Yard, 26 December 2026
- `rivghurab` complete, sheets in `assets/sprites`.
- Complete, sheets and entries in `assets/sprites`: `galbat` (splashes redrawn), `galbat_h`, `bachari_hurt`, `galbat_hurt`, `rivghurab_hurt` (proof `boathurt.png`).
- Boat Yard complete in all 16 pictures: standing, rising, falling, damaged with flame places, wet (proof `dock-hurt-wet.png`: damaged, badly damaged, wet).
- `tools/fireplaces.py` puts one flame of `dock_a4_u` and `dock_a4_r` on the unburnt marble dome; those two were taken out of the manifest by hand. A new run of the tool brings them back.
- Modelled and tried, waiting for the full render (patch and lines in `docs/figures/patches`): `fisher`, `fisher_laden`, `fisher_hurt`, `shoal`, `shoal_low`.
