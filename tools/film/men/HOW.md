# The new kind of film figure: how he is made, and how to make others

Bodies are no longer built from simple shapes. A true human base (MakeHuman, CC0) gives body, face, hands and bones; everything he wears and all his hair is ours, made by these scripts.

## Files
- `face.png`, `full.png`, `side.jpg`: the pictures. `other_faces.png`: three other men from the same scripts (heads only). `other_man_elder.png`: one of them dressed and aiming, a quick draft (12 samples) made with exactly these delivered scripts.
- `gunner.blend`: the finished man with all gear, skin pictures packed. No light or camera inside: `render.py` adds sun, haze, ground, row of comrades and camera.
- `gunner_rig_and_cloth.blend`: the same man with bones and the live cloth simulation, before hair and gear.
- `scripts/`, `base/` (only the base files that are used), `licences/`.

## Run it
Needs `bpy` (5.x; made and tested with 5.3.1 on Linux) with `scipy` and `pillow`:  `pip install bpy scipy pillow`. Inside a normal Blender: install scipy and pillow into Blender's own Python, then `blender -b -P scripts/stage1.py -- gunner` (this way, Windows and the NVIDIA card are written for but not tested).

    cd scripts
    python stage1.py gunner                    # body, pose, cloth simulation   (4 to 5 min on 3 slow cores; the processor does it, not the card)
    python stage2.py gunner                    # skin, eyes, hair, turban, seams, belt, horn, gun   (10 s)
    python render.py gunner face 1920 128 face.png
    python pack.py gunner some_folder          # self-contained .blend files
Working files go to `../work` (or the folder in `HERO_TMP`). An NVIDIA card is used by itself if it is there; `HERO_GPU=0` turns that off. `ALONE=1` leaves out the comrades. Views: face, face2, three, full, prof, old, hands, waist, eyes, feet, back. To add one, add a line to `V` in render.py.
Quick looks: `python look_head.py elder e 16` (head only, no cloth, a minute) and `python look_pose.py R L U` (pose and grip in clay).

## Which script does what (each part is separate)
| script | part |
|---|---|
| `men.py` | **one entry per man: all differences stand here** |
| `mh.py`, `body.py` | reads the base, shapes body and face, bones, places of redness, beard shadow, fine lines |
| `pose.py` | `aim()` stance and head, `hold()` hands on the gun |
| `cloth.py` | cuts coat, skirt of the coat and trousers from the body's surface and simulates them |
| `fabric.py` | cotton, printed patterns, turban, sash, borders, seams, stitches |
| `gun.py` | matchlock, fork rest, wood, iron, brass, leather, cord |
| `hair.py`, `skin.py` | strands; skin, eyes, sweat |
| `world.py`, `render.py` | sun, haze, ground, trees, cameras, the row |

## Ten different men
Copy an entry in `men.py` with `like('gunner', ...)` (three examples: elder, youth, scarred) and change:
1. **Face:** `shape.targets`: names are the files in `base/mpfb_data/targets` (nose, cheek, chin, eyes, mouth, head, asym ...), strength 0 to 1. `*eyes/eye-bag-incr` means both sides. Always give two or three `asym/...`: a crooked nose or jaw makes him real. `race` is the mix of MakeHuman's three neutral average heads, a starting point only.
2. **Age, build:** `age` 0 (25 years) to 1 (old), `muscle`, `weight` 0 to 1.
3. **Height:** `height` -1 to 1. For the row the empties also scale a man by 0.95 to 1.05; keep within 0.94 to 1.06.
4. **Hair:** `beard` (length at chin and side, curl, cheek line, or None), `moustache` (length, `up`, `twist`), `grey` 0 to 1, brows.
5. **Skin:** `tone`, `dark`, `oil`, `lines`, `dust`.
6. **Coat:** `pattern` = stripes, dots, flowers, chevron or plain, with colours; `coat_col`, `trim_col`, `sash_col`, `turban_col`; length of the skirt `skirt.hem` (height of the hem above the ground in metres), `flutes`, `flare`; sleeve width and folds in `coat` (`sleeve`, `long`, `crumple`); `turban` (seed, thick, n windings).
7. **Stance:** `pose` (`yaw` turn of the body, `tilt` of the head to the stock, `pitch`). Then one stage1 run for each man, because the cloth must fall anew.
For a deep row: 4 to 6 truly different men near the camera, behind them collection instances in other colours. Colours of instances are properties on the empty (`dyek`, `dye_c`, `dye_t`; see the end of render.py): no memory, no new simulation.

## A spearman (not built yet; the plan)
New pose functions next to `aim()`/`hold()` using the same tools (`limb`, `hand`, `curl`). Quilted coat: `coat_top` with `torso` about .025, stiffer cloth (`stuff=dict(bend=3)`), stitched squares as bump. Mail: the same coat mesh with rings as instances near the camera, as bump far away. Helmet, round shield and spear: rigid, made with `gun.loft` and fixed to the head and forearm bones.

## Moving him (honest state: he has only been made as a still)
- The simulation already runs over a movement (the legs step out, frames 1 to 26, then it settles). For film: put keys on the bones in `gunner_rig_and_cloth.blend` or in stage1.py (`pose.key`), let the cloth start about 30 frames earlier, then simulate the whole shot.
- Turban, eyes and hair move with the head: parent them to the bone `head` (they are built in its place; not tried yet; the jaw must stay still). Gun and rest: key them.
- Belt, sash, strap, borders and stitches are laid on the finished cloth of one frame. For small movements (aiming, recoil) bind them with a Surface Deform modifier to coat or skirt. For walking they must be made again for each frame (stage2 is fast) or simulated. **This is not tested.**

## Times (this machine: 3 processor threads, no card)
stage1 4 to 5 min, stage2 10 s. face.png 1920x1080: the delivered picture (72 samples) took 42 min while others used the machine heavily; an earlier one with 96 samples took 25 min. full.png with 36 samples 11 min. Memory about 3.5 GB. Not measured on the laptop's card.

## The woman commander (`queen/`, scripts `q_*.py`)
`queen/queen_face.png` head to mid-chest, `queen/queen.png` from the belt up, `queen/queen_a.png` the earlier version, `queen/queen.blend` the finished figure (posed, skin pictures packed; no light, no bones).

    python q_stage1.py                         # body, stance, falling of coat, mail skirt and the helmet's mail curtain (5 min)
    python q_stage2.py                         # everything else (15 s)
    python q_render.py close 1920 120 face.png # views: close, half, fc (face alone), hand, sleeve, neck, blade
    python q_head.py fe 12                     # her bare head, a quick look
- `q_who.py`: face, age, skin, brows, colours. A changed face, helmet edge or head pose needs q_stage1 again only if the head moves or changes size; small face changes need q_stage2 only.
- `q_pose.py`: stance and hands; `q_helm.py`: seat of the helmet; `q_hair.py`: parting, combed hair, knot; `q_parts.py`: mail, steel, quilting (materials) and straps; `q_riders.py`: riders in the mist.
- Mail is drawn in the material, no single rings: quick, but not for a picture nearer than her face picture.
- `CROP=left,top,right,bottom` renders only a piece of the picture. Both final pictures were rendered whole.
- The small light in her eyes is a tiny bright bead laid on each eye in `q_render.py` (`CATCH=0` takes it away); it is not in `queen.blend`.
- Spearman: mail, helmet, curtain, arm guards and plates in `q_parts.py`/`q_stage2.py` can be used for him.
- Not moved yet: she is a still. For film, plates, guards, helmet and sword can hang on bones; the mail curtain is already a cloth simulation; braid and straps need binding.

## Weak points to mend next (gunman)
- Shoes: made from the foot's surface, so toes show through, and too shiny. Need a real shoe shape.
- Right elbow: the sleeve crumples into a hard-edged patch. Trouser legs show ring-like bulges. Upper sleeve too smooth.
- The tucked turban end on the side looks stuck on.
- Left hand of the elder: check the grip near the camera, his arms are shorter (`python look_pose.py`, or view `hands`).
- The row is one man in other colours. Simulate 4 to 6 men before filming it.

## Licences
| what | from | author | licence |
|---|---|---|---|
| base mesh, shape targets, bones, weights (`base/mpfb_data`) | https://github.com/makehumancommunity/mpfb2 , commit 894957c40086d0751655c05fd75554014d186503, `src/mpfb/data` | MakeHuman team | CC0 1.0. LICENSE.md: "These assets have been released under CC0 1.0 Universal ... anyone can do whatever they want with it." The program code of MPFB is GPL and is **not** used here. |
| skin pictures `skin_old_asian_male.jpg`, `skin_middleage_african_male.jpg` (others only for more men); for the woman `skin_middleage_asian_female.jpg`, `skin_middleage_african_female.jpg` | npm package `ara3d-data` 1.4.0, https://www.npmjs.com/package/ara3d-data , folder assets/textures | MakeHuman team (Data Collection AB, Joel Palmius, Jonas Hauquier) | CC0 1.0. The package says CC0-1.0, its LICENSE.txt names MakeHuman's CC0 release of September 2020, and the pictures themselves carry the public domain mark and "makehuman.org". MakeHuman's own download page was not reachable from here, so this copy was not compared with the original. |
| everything else: scripts, cloth, hair, turban, gun, patterns, ground | made here | ours | ours |

The same npm package also holds movement data with a different licence (CMU): **not used and not copied.** The faces are mixed from sliders and are nobody in particular. The full licence texts are in `licences/`.
